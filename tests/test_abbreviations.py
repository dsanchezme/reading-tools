"""Abbreviations, titles and Bible citations are read in full; unknown ones are reported."""

from collections import Counter

import pytest

from readaloud.document import PARAGRAPH, Block, Book, Chapter
from readaloud.lang import get_language
from readaloud.prosody import Planner
from readaloud.report import unknown_abbreviations


@pytest.mark.parametrize("text, spoken", [
    ("Traductor: Pbro. Mario Rojas Sánchez", "Traductor: presbítero Mario Rojas Sánchez"),
    ("Ntra. Sra. de Guadalupe y el Card. Rivera", "Nuestra Señora de Guadalupe y el cardenal Rivera"),
    ("Mis hnos. y el Sgto. Pérez", "Mis hermanos y el sargento Pérez"),
    ("Como dice Jn 3,16 y 1 Co 13, 4-7.", "Como dice Juan tres, dieciséis y primera a los Corintios trece, cuatro al siete."),
    ("Lo dice Mt 5.", "Lo dice Mateo cinco."),
    ("Si 3 vienen, ha 2 veces.", "Si tres vienen, ha dos veces."),  # not citations
    ("Cap. 3, pág. 5 (cf. vol. 2)", "capítulo tres, página cinco (confróntese volumen dos)"),
])
def test_spanish_abbreviations(text, spoken):
    assert get_language("es").normalize(text, Counter()) == spoken


def test_english_citation_before_mount():
    en = get_language("en")
    assert en.normalize("As in Jn 3:16 and Mt. 5. Climb Mt. Everest.", Counter()) == \
        "As in John three, sixteen and Matthew five. Climb Mount Everest."


def test_an_abbreviation_does_not_end_the_sentence():
    planner = Planner(get_language("es"))
    planner.style = "dash"
    utts = planner.plan_chapter(Chapter("", [Block(PARAGRAPH, "Lo tradujo el Pbro. Mario Rojas en México.")]))
    assert [u.text for u in utts] == ["Lo tradujo el presbítero Mario Rojas en México."]


def test_unknown_abbreviations_are_reported():
    text = ("Lo dijo el Xbro. Mario Rojas y el Mgr. Ruiz. Vino la Ctra. de la ciudad. Era el fin. "
            "Luego fue a casa. La casa era grande. El Pbro. vino.")
    book = Book("t", "a", "es", [Chapter("c", [Block(PARAGRAPH, text)])])
    found = [w for w, _ in unknown_abbreviations(book, get_language("es"))]
    assert set(found) == {"Xbro.", "Mgr.", "Ctra."}  # "fin.", "casa." are words; "Pbro." is known
