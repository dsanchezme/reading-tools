"""Synthetic PDFs that are not books: a two-column article, a long document with no
headings, and a scan (pages that are only pictures). Each builder returns the source
paragraphs, so tests can check that every one comes out whole and in order."""

import random

import pymupdf

WORDS = ("el la de que y en los se del las un por con no una su para es al lo como mas pero sus le ya o "
         "sistema datos lectura modelo resultado analisis texto pagina estudio metodo proceso valor").split()


class _Writer:
    def __init__(self, seed: int):
        self.rand = random.Random(seed)
        self.paras: list[str] = []

    def para(self) -> str:
        sents = []
        for _ in range(self.rand.randint(3, 6)):
            s = " ".join(self.rand.choice(WORDS) for _ in range(self.rand.randint(8, 18)))
            sents.append(s[0].upper() + s[1:] + ".")
        self.paras.append(" ".join(sents))
        return self.paras[-1]


def _wrap(text, width, size, indent):
    out, cur = [], ""
    for w in text.split():
        cand = (cur + " " + w).strip()
        if pymupdf.get_text_length(cand, "helv", size) <= width - (indent if not out else 0):
            cur = cand
        else:
            out.append(cur)
            cur = w
    return out + [cur] if cur else out


def _flow(doc, items, cols, top=72, W=595, H=842, size=10, lead=12.5, indent=12):
    """Typeset ("h", text) and ("p", text) items into `cols` columns, ragged right."""
    gap, margin = 20, 54
    cw = (W - 2 * margin - gap * (cols - 1)) / cols
    page = doc.new_page(width=W, height=H)
    state = {"col": 0, "y": top, "page": page}

    def next_col():  # the first page's columns start below its title
        state["col"] += 1
        state["y"] = top if len(doc) == 1 else 72
        if state["col"] >= cols:
            state["page"] = doc.new_page(width=W, height=H)
            state["col"] = 0
            state["y"] = 72

    for kind, text in items:
        x = lambda: margin + state["col"] * (cw + gap)  # noqa: E731
        if kind == "h":
            if state["y"] > H - 100:
                next_col()
            state["y"] += 6
            state["page"].insert_text((x(), state["y"]), text, fontname="hebo", fontsize=12)
            state["y"] += 18
            continue
        for i, ln in enumerate(_wrap(text, cw, size, indent)):
            if state["y"] > H - 72:
                next_col()
            state["page"].insert_text((x() + (indent if i == 0 else 0), state["y"]), ln,
                                      fontname="helv", fontsize=size)
            state["y"] += lead
        state["y"] += 2


def article(path: str) -> list[str]:
    """A two-column paper: full-width title and authors, numbered section headings, page numbers."""
    w = _Writer(1)
    items = [("h", "1 Introduccion")] + [("p", w.para()) for _ in range(4)]
    items += [("h", "2 Metodo")] + [("p", w.para()) for _ in range(6)]
    items += [("h", "3 Resultados")] + [("p", w.para()) for _ in range(6)]
    doc = pymupdf.open()
    _flow(doc, items, 2, top=150)
    doc[0].insert_text((120, 80), "Un estudio sobre la lectura en voz alta", fontname="hebo", fontsize=18)
    doc[0].insert_text((230, 105), "A. Autor, B. Autora", fontname="helv", fontsize=11)
    for i, p in enumerate(doc):
        p.insert_text((290, 815), str(i + 1), fontname="helv", fontsize=9)
    doc.save(path)
    return w.paras


def report(path: str, paragraphs: int = 160) -> list[str]:
    """A long single-column document with no headings at all."""
    w = _Writer(2)
    doc = pymupdf.open()
    _flow(doc, [("p", w.para()) for _ in range(paragraphs)], 1)
    doc.save(path)
    return w.paras


def scan(path: str) -> None:
    """Pages that are only pictures of text (no text layer)."""
    w = _Writer(3)
    src = pymupdf.open()
    _flow(src, [("p", w.para()) for _ in range(40)], 1)
    doc = pymupdf.open()
    for p in src:
        page = doc.new_page(width=p.rect.width, height=p.rect.height)
        page.insert_image(page.rect, pixmap=p.get_pixmap(dpi=72))
    doc.save(path)
