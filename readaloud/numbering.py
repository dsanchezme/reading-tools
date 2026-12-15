"""Numbered paragraphs: texts divided into numbered verses or items ("1. Diez años
después…", "2. así como brotó…"), as in scripture, catechisms, statutes or the
Nican Mopohua.

The numbers help to cite a passage but interrupt reading straight through, and
the numbering often cuts a sentence in two. A chapter counts as numbered only when
its paragraphs open with numbers that run in sequence (1, 2, 3…), so a paragraph
that merely starts with a year or a quantity is left alone.

Modes:
- "skip": the numbers are left out and the pieces of a sentence that the numbering
  had split are joined again, so it reads as continuous prose (the default);
- "read": the paragraphs stay as printed, each with its number, which is read aloud.
"""

from __future__ import annotations

import re

from .document import PARAGRAPH, QUOTE, Block, Book, Chapter

MODES = ("skip", "read")
_NUMBER_RE = re.compile(r"^\(?(\d{1,4})[.)]\s+(?=\S)")
# a piece that ends like this closes its sentence; anything else continues in the next one
_SENTENCE_END_RE = re.compile(r"[.!?…][\"'”’»)\]]*$")


def _number(b: Block) -> int | None:
    if b.kind not in (PARAGRAPH, QUOTE):
        return None
    m = _NUMBER_RE.match(b.text)
    return int(m.group(1)) if m else None


def is_numbered(ch: Chapter) -> bool:
    """Most paragraphs open with a number, and the numbers follow each other (a restart at 1 is fine)."""
    nums = [n for n in (_number(b) for b in ch.blocks) if n is not None]
    paras = sum(1 for b in ch.blocks if b.kind in (PARAGRAPH, QUOTE))
    if len(nums) < 5 or len(nums) < 0.3 * paras:
        return False
    steps = sum(1 for a, b in zip(nums, nums[1:]) if b == a + 1 or b == 1)
    return steps >= 0.7 * (len(nums) - 1)


def has_numbering(book: Book) -> bool:
    return any(is_numbered(ch) for ch in book.chapters)


def apply(book: Book, mode: str = "skip") -> Book:
    """Apply the numbering mode to every numbered chapter, in place."""
    if mode not in MODES:
        raise ValueError(f"unknown numbering mode: {mode} (expected one of {', '.join(MODES)})")
    if mode == "read":
        return book
    for ch in book.chapters:
        if not is_numbered(ch):
            continue
        out: list[Block] = []
        joinable = False  # the previous block is a numbered piece whose sentence goes on
        for b in ch.blocks:
            m = _NUMBER_RE.match(b.text) if _number(b) is not None else None
            if m is None:
                out.append(b)
                joinable = False
                continue
            text = b.text[m.end():]
            if joinable and out[-1].kind == b.kind:
                prev = out[-1]
                prev.text = f"{prev.text} {text}"
                prev.notes += b.notes
                prev.emphasis += b.emphasis
            else:
                out.append(Block(b.kind, text, b.level, list(b.notes), list(b.emphasis)))
            joinable = not _SENTENCE_END_RE.search(out[-1].text.rstrip())
        ch.blocks = out
    return book
