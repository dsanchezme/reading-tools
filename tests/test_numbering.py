"""Numbered paragraphs (verses, items): continuous reading or read as printed."""

import pytest

from readaloud import numbering
from readaloud.document import HEADING, PARAGRAPH, Block, Book, Chapter
from readaloud.names import find_names


def _book(*texts):
    blocks = [Block(HEADING, "Relato", level=1)] + [Block(PARAGRAPH, t) for t in texts]
    return Book("t", "a", "es", [Chapter("Relato", blocks)])


VERSES = ["1. Diez años después, cuando había paz en los pueblos,",
          "2. así como brotó la fe.",
          "3. En aquella sazón, sucedió que había un indito,",
          "4. su nombre era Juan Diego,",
          "5. y en las cosas de Dios pertenecía a Tlatilolco.",
          "6. Era sábado, muy de madrugada."]


def test_numbered_chapter_is_detected_from_the_sequence():
    assert numbering.has_numbering(_book(*VERSES))
    # paragraphs that open with a year or a quantity are not a numbering
    assert not numbering.has_numbering(_book("1531. Fue el año del milagro.", "12. No, doce eran.",
                                             "3. Y nada más.", "1990. Otro año.", "40. Cuarenta.",
                                             "7. Siete."))
    assert not numbering.has_numbering(_book(*VERSES[:3]))  # too few to tell


def test_skip_leaves_out_numbers_and_joins_split_sentences():
    book = numbering.apply(_book(*VERSES), "skip")
    assert [b.text for b in book.chapters[0].blocks[1:]] == [
        "Diez años después, cuando había paz en los pueblos, así como brotó la fe.",
        "En aquella sazón, sucedió que había un indito, su nombre era Juan Diego, "
        "y en las cosas de Dios pertenecía a Tlatilolco.",
        "Era sábado, muy de madrugada.",
    ]


def test_read_keeps_every_numbered_paragraph():
    book = numbering.apply(_book(*VERSES), "read")
    assert [b.text for b in book.chapters[0].blocks[1:]] == VERSES
    with pytest.raises(ValueError):
        numbering.apply(_book(*VERSES), "hide")


def test_spanish_titles_are_not_foreign_names():
    book = _book("Llegó Fray Juan con el obispo.", "Después Fray Juan volvió.", "Y Sor Juana escribió.",
                 "Habló Sor Juana otra vez.")
    assert "Fray" not in find_names(book) and "Sor" not in find_names(book)
