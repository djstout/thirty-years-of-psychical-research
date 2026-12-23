"""The reconciled text, page by page, with the corrections in scripts/proofreading.py applied.

    import text; pages = text.load()      # {PDF page: text, one printed line to a line}
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from proofreading import PROOFREADING  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RECONCILED = ROOT / "proofreading" / "reconciled.md"


THOUSANDS = re.compile(r"(?<![\d.])(?<!\. )(?<!\d, )(\d{1,2}|\d{3}(?=, 000))((?:, \d{3})+)(?![\d-])")
DECIMAL = re.compile(r"(?<![\d.])(\d{1,3})\. (\d{2})(?![\d,-])")


def numbers(t):
    """The readings set a space after the comma of a number in thousands (1, 132) and after the point of a decimal or
    a time (108. 42, 10. 30): the book sets none. A figure of one digit after a point is a note mark, left alone (the
    few such decimals are in proofreading.py), as are lists of pages (pp. 122, 282)."""
    t = THOUSANDS.sub(lambda m: m.group(1) + m.group(2).replace(", ", ","), t)
    t = DECIMAL.sub(r"\1.\2", t)
    t = re.sub(r"\b(\d{1,3})\. (\d\d)\b(?=[,;])", r"\1.\2", t)        # a time or a decimal: 10. 30, 108. 42
    return re.sub(r"(?<=\d) ?: ?(?=\d)", " : ", t)          # a ratio, set 1 : 6 as the book sets it


CONTRACTION = re.compile(r"(?<=[A-Za-z.])’ (?=(?:s|t|ll|re|ve|d|m|clock)\b)")
ELISION = re.compile(r"\b([dlLDjJnNsScCmMtTO]|[Qq]u|aujourd|[Jj]usqu|[Ll]orsqu|[Pp]uisqu)’ (?=[A-Za-zÀ-ÿ])")
# the readings also take the apostrophe of a French elision for an opening quotation mark, often with a space before
ELISION_OPEN = re.compile(r"\b([dlLDjJnNcC]|[Qq]u) ?‘ ?(?=[A-Za-zÀ-ÿœŒæÆ])")

# a possessive after an initial: the readings set A. ‘s, the book A.’s
INITIAL_S = re.compile(r"\b([A-Z][a-z]?\.) ?[‘’] ?s\b")


def apostrophes(t):
    """The readings set a space after an apostrophe: o’ clock, G.’ s, d’ Arc. The book sets none, after an English
    contraction or a French elision. A closing quotation mark keeps its space."""
    t = CLOCK.sub("o’clock", OER.sub("o’er", t))                    # o ‘clock, ơ ‘clock, ơ’ clock; ơ ‘er
    t = INITIAL_S.sub(r"\1’s", t)                                  # A. ‘s vision: A.’s
    return ELISION_OPEN.sub(r"\1’", ELISION.sub(r"\1’", CONTRACTION.sub("’", t)))


OER = re.compile(r"ơ ?‘er\b")
CLOCK = re.compile(r"[oơ] ?[‘’] ?clock")


ROMAN = re.compile(r"\b[I1](?=[xvi]*[xv])([xvi]+)\b")


def roman(t):
    """The book's case numbers are small roman numerals (case lxxvii); the readings take the l for I or 1."""
    return ROMAN.sub(r"l\1", t)


# Cyrillic letters the readings put for their Latin look-alikes (S. Р., p. м.): the book prints no Cyrillic
CYRILLIC = str.maketrans("АВЕКМНОРСТХаеорсхум", "ABEKMHOPCTXaeopcxym")


def load():
    pages = {int(n): x for n, x in re.findall(r"<!-- Page (\d+) -->\n\n(.*?)\n\n---\n",
                                               RECONCILED.read_text(encoding="utf-8"), re.S)}
    pages = {p: roman(apostrophes(numbers(x.translate(CYRILLIC)))) for p, x in pages.items()}
    for p, old, new in PROOFREADING:
        n = pages.get(p, "").count(old)
        if n != 1:
            sys.exit(f"proofreading.py: page {p}: {old!r} found {n} times")
        pages[p] = pages[p].replace(old, new)
    for p in pages:
        pages[p] = pages[p].replace("‘‘", "“")       # the book's opening double quote, which every reading split
    return pages
