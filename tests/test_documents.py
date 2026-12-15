"""pdf2epub on PDFs that are not books: multi-column articles, documents without
headings, and scans. The phone reader converts whatever PDF it is given with this."""

import html
import re
import subprocess
import sys
import zipfile

import pytest

from pdf2epub.convert import NoTextError, convert
from pdf2epub.extract import extract, find_columns
from readaloud.sources.epub import read_epub

import make_documents


def _paragraphs(epub) -> list[str]:
    out = []
    with zipfile.ZipFile(epub) as z:
        for name in sorted(n for n in z.namelist() if n.startswith("OEBPS/text/ch")):
            for p in re.findall(r"<p[^>]*>(.*?)</p>", z.read(name).decode("utf-8"), re.S):
                out.append(re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", p))).strip())
    return out


def test_two_columns_are_read_one_after_the_other(tmp_path):
    pdf, epub = tmp_path / "article.pdf", tmp_path / "article.epub"
    source = make_documents.article(str(pdf))
    pages, _ = extract(str(pdf))
    assert len(find_columns(pages[0].lines)) == 2
    convert(str(pdf), str(epub), {}, None)
    # every paragraph whole and in order: no line of one column glued to the other
    assert _paragraphs(epub) == source
    book = read_epub(str(epub))
    assert [c.title for c in book.chapters][1:] == ["2 Metodo", "3 Resultados"]
    assert "1 Introduccion" in book.chapters[0].title


def test_single_column_text_is_not_split_into_columns(tmp_path):
    """A table of contents (titles on the left, page numbers on the right) is one column."""
    import pymupdf

    doc = pymupdf.open()
    page = doc.new_page(width=420, height=595)
    for i in range(20):
        page.insert_text((50, 80 + i * 20), f"Capítulo {i + 1}. Un título bastante largo", fontname="helv",
                         fontsize=11)
        page.insert_text((350, 80 + i * 20), str(10 + i * 12), fontname="helv", fontsize=11)
    doc.save(tmp_path / "toc.pdf")
    pages, _ = extract(str(tmp_path / "toc.pdf"))
    assert len(find_columns(pages[0].lines)) == 1
    assert pages[0].lines[0].text.endswith("10")


def test_document_without_headings_is_split_by_pages(tmp_path):
    pdf, epub = tmp_path / "report.pdf", tmp_path / "report.epub"
    source = make_documents.report(str(pdf))
    rep = convert(str(pdf), str(epub), {"metadata": {"language": "en"}}, None)
    assert _paragraphs(epub) == source
    titles = [c.title for c in read_epub(str(epub)).chapters]
    assert len(titles) >= 3 and all(re.fullmatch(r"Pages \d+–\d+|Page \d+", t) for t in titles)
    assert titles[0].startswith("Pages 1–")
    assert any(i["code"] == "no-headings" for i in rep["issues"])


def test_short_document_stays_whole(tmp_path):
    pdf, epub = tmp_path / "letter.pdf", tmp_path / "letter.epub"
    make_documents.report(str(pdf), paragraphs=6)
    convert(str(pdf), str(epub), {}, None)
    assert len(read_epub(str(epub)).chapters) == 1


def test_scanned_pdf_is_refused_with_a_clear_message(tmp_path):
    pdf = tmp_path / "scan.pdf"
    make_documents.scan(str(pdf))
    with pytest.raises(NoTextError, match="OCR"):
        convert(str(pdf), str(tmp_path / "scan.epub"), {}, None)
    run = subprocess.run([sys.executable, "-m", "pdf2epub", str(pdf), "-o", str(tmp_path / "x.epub")],
                         capture_output=True, text=True)
    assert run.returncode == 2 and "OCR" in run.stderr


def test_numbered_verses_with_hanging_indent(tmp_path):
    """Word's numbered paragraphs: the number in the margin and the text on a tab stop. The next lines
    of a verse line up with its text, so they continue the verse instead of starting paragraphs."""
    pdf, epub = tmp_path / "verses.pdf", tmp_path / "verses.epub"
    items = make_documents.numbered_list(str(pdf))
    convert(str(pdf), str(epub), {}, None)
    book = read_epub(str(epub))
    texts = [b.text for b in book.chapters[0].blocks]
    assert texts == ["Nican Mopohua"] + [f"{i}. {t}" for i, t in enumerate(items, 1)]
    # the logo printed on every page is page furniture, and Word's file name is not the title
    with zipfile.ZipFile(epub) as z:
        assert not [n for n in z.namelist() if "/images/" in n]
    assert book.title == "Nican Mopohua"


def test_word_spacing_runs_become_one_space():
    from pdf2epub.extract import _clean_spaces

    assert _clean_spaces("Diez\t\r  años\t\r   después") == "Diez años después"
    assert _clean_spaces("« texte »") == "« texte »"  # a lone no-break space is kept
