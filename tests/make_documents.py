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


ITEMS = [
    "Diez años después de conquistada la ciudad, cuando ya estaban depuestas las flechas y los escudos, "
    "cuando por todas partes había paz en los pueblos,",
    "así como brotó, ya verdece, ya abre su corola la fe, el conocimiento de Aquél por quien se vive.",
    "En aquella sazón, el año 1531, a los pocos días del mes de diciembre, sucedió que había un indito, "
    "un pobre hombre del pueblo,",
    "su nombre era Juan Diego, según se dice, vecino de Cuauhtitlán,",
    "y en las cosas de Dios, en todo pertenecía a Tlatilolco.",
    "Era sábado, muy de madrugada, venía en pos de Dios y de sus mandatos.",
    "Y al llegar cerca del cerrito llamado Tepeyac ya amanecía, y oyó cantar sobre el cerrito como el "
    "canto de muchos pájaros finos, y al cesar sus voces parecía que el cerro les respondía.",
    "Se detuvo a ver Fray Juan. Se dijo: ¿por ventura soy digno de lo que oigo?",
]


def numbered_list(path: str, title: str = "Microsoft Word - 21 de junio TEXTO.doc") -> list[str]:
    """A Word document of numbered verses set with a hanging indent: the number out in the margin, the
    text on a tab stop and its next lines aligned with the text (not with the number); a verse often
    ends mid-sentence. Words are separated by " \\u00a0 " runs, there is a logo at the top of
    every page and the PDF's title is Word's file name."""
    logo = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 60, 30), 0)
    logo.set_rect(logo.irect, (30, 90, 160))
    doc = pymupdf.open()
    W, H, num_x, text_x, right, size, lead = 612, 792, 72, 99, 540, 12, 14.5
    page, y = None, 0

    def new_page():
        nonlocal page, y
        page = doc.new_page(width=W, height=H)
        page.insert_image(pymupdf.Rect(420, 20, 580, 90), pixmap=logo)
        y = 110

    new_page()
    page.insert_text((72, y), "Nican Mopohua", fontname="hebo", fontsize=24)
    y += 40
    items = ITEMS * 8
    for i, text in enumerate(items, 1):
        lines, cur = [], ""
        for w in text.split():  # wrap as Word did, with its wide word separators
            cand = (cur + " " + w).strip()
            if pymupdf.get_text_length(cand.replace(" ", " \u00a0 "), "helv", size) <= right - text_x:
                cur = cand
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
        if y + lead * len(lines) > H - 72:
            new_page()
        page.insert_text((num_x, y), f"{i}.", fontname="helv", fontsize=size)
        for ln in lines:
            page.insert_text((text_x, y), ln.replace(" ", " \u00a0 "), fontname="helv", fontsize=size)
            y += lead
        y += 10
    doc.set_metadata({"title": title})
    doc.save(path)
    return items
