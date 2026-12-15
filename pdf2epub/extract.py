"""Low-level extraction: turn a PDF into pages of styled lines and images."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import pymupdf

# PyMuPDF span flags
FLAG_SUPERSCRIPT = 1
FLAG_ITALIC = 2
FLAG_BOLD = 16


@dataclass
class Span:
    text: str
    font: str
    size: float
    flags: int
    x0: float
    y0: float
    x1: float
    y1: float
    baseline: float

    @property
    def bold(self) -> bool:
        f = self.font.lower()
        return bool(self.flags & FLAG_BOLD) or "bold" in f or "black" in f or "heavy" in f

    @property
    def italic(self) -> bool:
        f = self.font.lower()
        return bool(self.flags & FLAG_ITALIC) or "italic" in f or "oblique" in f

    @property
    def superscript(self) -> bool:
        return bool(self.flags & FLAG_SUPERSCRIPT)


@dataclass
class Line:
    page: int
    spans: list[Span]
    x0: float
    y0: float
    x1: float
    y1: float
    # filled in by analysis
    role: str = "body"
    marker_spans: set[int] = field(default_factory=set)
    # multi-column pages: the column's (left, right) edges, and the line's place in reading order
    col: tuple[float, float] | None = None
    order: tuple = ()

    @property
    def text(self) -> str:
        return "".join(s.text for s in self.spans)

    @property
    def baseline(self) -> float:
        return max(s.baseline for s in self.spans)

    def main_spans(self) -> list[Span]:
        """Spans that carry real text (ignores whitespace and tiny markers)."""
        out = [s for i, s in enumerate(self.spans) if s.text.strip() and i not in self.marker_spans]
        return out or [s for s in self.spans if s.text.strip()] or self.spans

    @property
    def size(self) -> float:
        """Dominant font size of the line, weighted by characters."""
        weights: dict[float, int] = {}
        for s in self.main_spans():
            k = round(s.size, 1)
            weights[k] = weights.get(k, 0) + len(s.text.strip())
        return max(weights, key=weights.get) if weights else 0.0

    @property
    def all_bold(self) -> bool:
        spans = self.main_spans()
        return bool(spans) and all(s.bold for s in spans)

    @property
    def all_italic(self) -> bool:
        spans = self.main_spans()
        return bool(spans) and all(s.italic for s in spans)

    def style_key(self) -> str:
        bold = "B" if self.all_bold else ""
        ital = "I" if self.all_italic else ""
        return f"{self.size:.1f}{bold}{ital}"


@dataclass
class Image:
    page: int
    bbox: tuple[float, float, float, float]
    data: bytes
    ext: str
    width: int
    height: int
    order: tuple = ()


@dataclass
class Page:
    number: int  # 0-based
    width: float
    height: float
    lines: list[Line]
    images: list[Image]
    kind: str = "content"  # content | cover | front | toc | skip




_SPACE_RUN = re.compile(r"(?:[ \t\r\n\v\f]+\u00a0*|\u00a0+[ \t\r\n\v\f]+)+")


def _clean_spaces(text: str) -> str:
    """Some producers (Word on macOS) separate words with runs like "\t\r \u00a0": one space.
    A lone no-break space (as in "« texte »") is kept."""
    return _SPACE_RUN.sub(" ", text)


def extract(pdf_path: str) -> tuple[list[Page], dict]:
    doc = pymupdf.open(pdf_path)
    pages: list[Page] = []
    for pno in range(len(doc)):
        page = doc[pno]
        raw = page.get_text("dict", sort=True)
        lines: list[Line] = []
        images: list[Image] = []
        for block in raw["blocks"]:
            if block["type"] == 1:
                data = block.get("image")
                if not data:
                    continue
                images.append(Image(pno, tuple(block["bbox"]), data, block.get("ext", "png"),
                                    block.get("width", 0), block.get("height", 0)))
                continue
            for ln in block.get("lines", []):
                # ignore rotated text (watermarks, spine text)
                dx, dy = ln.get("dir", (1, 0))
                if abs(dy) > 0.1:
                    continue
                spans = []
                for s in ln["spans"]:
                    t = _clean_spaces(s["text"])
                    if not t:
                        continue
                    x0, y0, x1, y1 = s["bbox"]
                    spans.append(Span(t, s["font"], s["size"], s["flags"], x0, y0, x1, y1, s["origin"][1]))
                if not spans or not "".join(sp.text for sp in spans).strip():
                    continue
                xs0 = min(sp.x0 for sp in spans if sp.text.strip())
                xs1 = max(sp.x1 for sp in spans if sp.text.strip())
                lines.append(Line(pno, spans, xs0, min(sp.y0 for sp in spans), xs1, max(sp.y1 for sp in spans)))
        lines = _reading_order(lines, images)
        for ln in lines:
            _space_gaps(ln)
        pages.append(Page(pno, page.rect.width, page.rect.height, lines, images))
    meta = dict(doc.metadata or {})
    doc.close()
    return pages, meta


# ------------------------------------------------------------------ columns
def find_columns(lines: list[Line]) -> list[tuple[float, float]]:
    """The text columns of a page, left to right: one (x0, x1) span per column, or a single one.

    A gutter is a vertical strip that no narrow line crosses (lines spanning the
    columns, like a title or an abstract, are left out of the count), with enough
    lines filling the space on each side of it. Works for 2 or more columns."""
    if len(lines) < 10:
        return [(min((l.x0 for l in lines), default=0.0), max((l.x1 for l in lines), default=0.0))]
    lo, hi = min(l.x0 for l in lines), max(l.x1 for l in lines)
    extent = hi - lo
    narrow = [l for l in lines if l.x1 - l.x0 < 0.6 * extent]
    if len(narrow) < 10:
        return [(lo, hi)]
    n = int(extent) + 1
    cover = [0] * n
    for l in narrow:
        for x in range(max(0, int(l.x0 - lo)), min(n, int(l.x1 - lo) + 1)):
            cover[x] += 1
    limit = max(2, len(narrow) // 25)  # a few lines may stick out into the gutter
    gutters, start = [], None
    for x in range(n + 1):
        empty = x < n and cover[x] <= limit
        if empty and start is None:
            start = x
        elif not empty and start is not None:
            if start > 0 and x < n and x - start >= 6:
                gutters.append((lo + start, lo + x))
            start = None
    while gutters:
        edges = [lo] + [g for gut in gutters for g in gut] + [hi]
        cols = [(edges[i], edges[i + 1]) for i in range(0, len(edges), 2)]
        # columns of running text: each a real share of the width (not a list of page numbers)
        if all(b - a >= 0.18 * extent and _is_column((a, b), narrow) for a, b in cols):
            # snap each column to the lines it holds
            out = []
            for a, b in cols:
                inside = [l for l in narrow if l.x0 >= a - 1 and l.x1 <= b + 1]
                out.append((min(l.x0 for l in inside), max(l.x1 for l in inside)))
            return out
        gutters.remove(min(gutters, key=lambda g: g[1] - g[0]))
    return [(lo, hi)]


def _is_column(col: tuple[float, float], lines: list[Line]) -> bool:
    """Enough lines that fill most of the column's width (running text, not a few stray labels)."""
    a, b = col
    inside = [l for l in lines if l.x0 >= a - 1 and l.x1 <= b + 1]
    if len(inside) < 5 or len(inside) < 0.12 * len(lines):
        return False
    full = [l for l in inside if l.x1 - l.x0 >= 0.6 * (b - a)]
    return len(full) >= 0.4 * len(inside)


def _column_of(x0: float, x1: float, cols: list[tuple[float, float]]) -> int | None:
    """The column a box sits in, or None when it spans several (or sits in a gutter)."""
    hits = [i for i, (a, b) in enumerate(cols) if x0 < b - 2 and x1 > a + 2]
    if len(hits) == 1:
        a, b = cols[hits[0]]
        if x0 >= a - 0.25 * (b - a) and x1 <= b + 0.25 * (b - a):
            return hits[0]
    return None


def _reading_order(lines: list[Line], images: list[Image]) -> list[Line]:
    """Rebuild visual rows and put lines (and images) in reading order.

    On a multi-column page, lines that span the columns (a title, an abstract, a
    wide figure) cut the page into bands; within each band the columns are read
    one after another, left to right."""
    cols = find_columns(lines)
    if len(cols) == 1:
        rows = _merge_same_baseline(lines)
        for i, ln in enumerate(rows):
            ln.order = (0, 0, ln.baseline, i)
        for im in images:
            im.order = (0, 0, im.bbox[1], -1)
        return rows
    groups: dict[int | None, list[Line]] = {}
    for ln in lines:
        groups.setdefault(_column_of(ln.x0, ln.x1, cols), []).append(ln)
    spanning = _merge_same_baseline(groups.pop(None, []))
    cuts = sorted(ln.y1 for ln in spanning)

    def band(y: float) -> int:
        return sum(1 for c in cuts if c <= y + 1)

    rows: list[Line] = []
    for i, ln in enumerate(sorted(spanning, key=lambda l: l.y0)):
        ln.order = (band(ln.y0), len(cols), ln.y0, 0)
        rows.append(ln)
    for c, group in groups.items():
        for ln in _merge_same_baseline(group):
            ln.col = cols[c]
            ln.order = (band(ln.y0), c, ln.y0, 0)
            rows.append(ln)
    for im in images:
        c = _column_of(im.bbox[0], im.bbox[2], cols)
        im.order = (band(im.bbox[1]), len(cols) if c is None else c, im.bbox[1], -1)
    rows.sort(key=lambda l: l.order)
    return rows


def _space_gaps(ln: Line) -> None:
    """Pieces of a line set apart by a visible gap but no space character (a list number and
    its text on a tab stop, "1.     Diez años") are separate words: give them a space."""
    for a, b in zip(ln.spans, ln.spans[1:]):
        if (a.text and b.text and not a.text[-1].isspace() and not b.text[0].isspace()
                and b.x0 - a.x1 > 0.2 * max(a.size, b.size)):
            a.text += " "


def _merge_same_baseline(lines: list[Line]) -> list[Line]:
    """PDF producers often split one visual line into several pieces (style
    changes, superscripts, small caps). Re-assemble visual rows: pieces that
    overlap vertically and do not overlap horizontally belong to the same row."""
    if not lines:
        return lines
    rows: list[Line] = []
    for ln in sorted(lines, key=lambda l: (l.y0 + l.y1) / 2):
        target = None
        for row in reversed(rows[-4:]):
            ov = min(row.y1, ln.y1) - max(row.y0, ln.y0)
            h = min(row.y1 - row.y0, ln.y1 - ln.y0) or 1
            if ov >= 0.5 * h and (not _x_overlap(row, ln) or _is_small_piece(row, ln)):
                target = row
                break
        if target is None:
            rows.append(Line(ln.page, list(ln.spans), ln.x0, ln.y0, ln.x1, ln.y1))
            continue
        target.spans.extend(ln.spans)
        target.spans.sort(key=lambda s: s.x0)
        target.x0 = min(target.x0, ln.x0)
        target.x1 = max(target.x1, ln.x1)
        target.y0 = min(target.y0, ln.y0)
        target.y1 = max(target.y1, ln.y1)
    rows.sort(key=lambda l: (round(l.baseline), l.x0))
    return rows


def _is_small_piece(row: Line, ln: Line) -> bool:
    """A superscript/note marker hugging a word: small type, few characters,
    and it starts at the very end of an existing text run or ends at its start."""
    sizes = [s.size for s in row.spans if s.text.strip()]
    first = next((s for s in ln.spans if s.text.strip()), None)
    if not sizes or first is None:
        return False
    if first.size < 0.8 * max(sizes) and len(first.text.strip()) <= 3:
        return first.x0 >= row.x1 - 0.6 * first.size * 3 or first.x1 <= row.x0 + 2
    return False


def _x_overlap(a: Line, b: Line) -> bool:
    for s in b.spans:
        if not s.text.strip():
            continue
        for t in a.spans:
            narrow = min(s.x1 - s.x0, t.x1 - t.x0)
            # glyph boxes of neighbouring pieces often overlap a little; only a
            # substantial overlap means two different rows
            if t.text.strip() and min(s.x1, t.x1) - max(s.x0, t.x0) > max(1.0, 0.5 * narrow):
                return True
    return False
