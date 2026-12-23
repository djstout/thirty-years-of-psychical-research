#!/usr/bin/env python3
"""Build the Anamnesis Edition EPUB of *Thirty Years of Psychical Research* (Charles Richet, translated from the
French by Stanley De Brath; The Macmillan Company, New York, 1923).

    python3 scripts/build_epub.py      # writes build/Thirty Years of Psychical Research.epub

Sources, all made from free readings of the scan and settled on the scan itself:
  proofreading/text-final.md   the text, page by page (scripts/layout.py, notes.py, find_italics.py); its markup is
                               described in scripts/layout.py
  scripts/contents.py          the printed Contents, entry by entry
  proofreading/index.md        the index, line by line (when it is ready)
  proofreading/about.html      the note on the text
  artwork/figure-ID.jpg        the figures, cut from the scan (scripts/figures.py)

Page numbers: the `<!-- Page N -->` markers are pages of the scan PDF. The printed page is N - 20 from the half-title
(scan 21, p. 1) to the end of the index (scan 666, p. 646); the half-title to the Contents (scans 5-20) are pp. i-xvi.
"""
import difflib
import html
import re
import sys
import unicodedata
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contents as printed  # noqa: E402
import figures  # noqa: E402
import layout  # noqa: E402
import text as page_text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TEXT = ROOT / "proofreading" / "text-final.md"
INDEX_MD = ROOT / "proofreading" / "index.md"
ABOUT = ROOT / "proofreading" / "about.html"
COVER = ROOT / "artwork" / "cover.jpg"
CSS = Path(__file__).resolve().parent / "book.css"
TITLE = "Thirty Years of Psychical Research"
OUT = ROOT / "build" / f"{TITLE}.epub"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "reader-edition/thirty-years-of-psychical-research/1923"))

# The Anamnesis Edition: its number (raise it for each release) and who prepared it
EDITION, EDITION_YEAR, EDITOR = "1.0", "2026", "Daniel Stout II"
REPO = "https://github.com/djstout/thirty-years-of-psychical-research"
SCAN = "https://archive.org/details/b30010135"

ROMAN = ["", "i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii", "xiv", "xv", "xvi"]
INDEX_PAGES = range(647, 667)          # the index's half-title and its blank (pp. 627-628), the index (pp. 629-646)
FIGURES = ROOT / "artwork"
BLANK = {14, 16, 21, 22, 67, 68, 417, 418}     # blank pages and half-titles within the text: their numbers only
TRAILING = {16}                                # a blank page that closes the piece before it (after the Translator's Note)
MOVED_NOTE = "Note.—For the bibliography"      # printed at the foot of the Preface (p. viii); the text keeps it on p. xi


def page_label(pdf):
    if 5 <= pdf <= 20:
        return ROMAN[pdf - 4]
    if 21 <= pdf <= 666:
        return str(pdf - 20)
    return None


def roman_value(r):
    v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    return sum(-v[a] if i + 1 < len(r) and v[a] < v[r[i + 1]] else v[a] for i, a in enumerate(r))


# ---------------------------------------------------------------------------------------------------------------
# The figures
# ---------------------------------------------------------------------------------------------------------------

COLUMN = 2000          # the text's width on the scan, in pixels: a figure is set at its printed share of it
# A figure drawn over several pages is one figure of several images
FIGURE_IMAGES = {"23": ["23a", "23b", "23c", "23d"]}
FIGURE_ALT = {
    "1": "Fig. 1: three pairs of drawings, Mr. Guthrie's originals on the left and Miss Edwards's reproductions on the "
         "right: a goblet on a stem, a circle beneath a cross, and a chair",
    "2": "Fig. 2: a rough pen sketch of a tall clock case with a carved, peaked top and a round dial",
    "3": "Fig. 3: a sketch of a clock with a peaked top and an oval dial",
    "4-5": "Figs. 4 and 5: on the left, a square frame drawn with a small square at each corner; on the right, a drawing "
           "of a soldier in uniform with a kepi, holding a sword, signed Poyet",
    "6-7": "Figs. 6 and 7: two sketches of a circle ringed with rays like a sun; the first stands on a stem with feet",
    "8": "Fig. 8: a drawing of a bunch of grapes hanging from a vine stem with its leaves",
    "9": "Fig. 9: Alice's drawing: a cloud-like outline on a stem that divides into three roots",
    "10": "Fig. 10: a white-on-black drawing of a séance room: three sitters, E, D and C, at a tilting table on the left, "
          "their backs to A and B, who sit at another table with an alphabet before them",
    "11": "Figs. 11 and 11a: two photographs of Stanislawa Tomczyk, eyes closed, her hands held apart above a pair of "
          "scissors and a box of matches that hang in the air between them",
    "12": "Fig. 12: a photograph of Stanislawa Tomczyk seated, eyes lowered, holding her hands on either side of a small "
          "ball that hangs between them",
    "13": "Fig. 13: an enlargement of the ball of Fig. 12, a pale sphere between dark, blurred fingers",
    "14-16": "Figs. 14, 15 and 16: three diagrams, each of a chair on a weighing platform beside a table, with dotted "
             "lines from the chair to the table for the ectoplasmic cantilever, marked P, R and R′, and in Fig. 16 the "
             "distances 7 cm and 10 cm",
    "17": "Fig. 17: a photograph of the medium Linda Gazzera seated, eyes closed, between two men; a hand appears high "
          "in the curtain behind her; written below, Paris, 19 avril 1909, Cl. 1687, G. de Fontenay",
    "18": "Fig. 18: a photograph of a standing figure in white robes and a white head-dress against a dark background",
    "19": "Fig. 19: a photograph taken in the dark: a man's head on the left, Eusapia Paladino's face beside it, and a "
          "hand raised above her head",
    "20": "Fig. 20: a diagram of a right-angled triangle, A at the left, C and B at the right; along the slanting line "
          "from A to B, the points O, M, N and X",
    "21": "Fig. 21: a photograph of a bearded figure draped in white, with a helmet, standing before a seated woman",
    "22": "Fig. 22: an enlarged photograph of Marthe's head in profile, with a pale, veil-like substance hanging from "
          "her hair and neck",
    "23a": "Fig. 23, drawings 1 to 8: a thin cord-like form, growing from a small hook into a long looped strand",
    "23b": "Fig. 23, drawings 9 and 9a: a long cord with a rounded end, bent at a right angle; and a standing woman "
           "with a cord across her",
    "23c": "Fig. 23, drawings 10 to 13: rounded forms on stems, the later ones shaped like hands",
    "23d": "Fig. 23, drawings 14 to 17: a rounded form on a long stem, growing into a hand with fingers",
    "24": "Fig. 24: a photograph of a tall figure draped in white veils, with a skull-like face, standing in a doorway",
    "25": "Fig. 25: handwriting: Burnier salut; a boxed signature, pour acquit Burnier; the number 38; Le Syndic, "
          "Chaumontet; and Chaumontet Syndic",
}


def figure_width(img):
    """An image's width as a share of the text's, as printed."""
    kind, boxes, turns, _ = figures.FIGURES[img]
    if turns:
        return 100                      # printed sideways, across the page
    w = sum(b[2] - b[0] for _, b in boxes) + 80 * (len(boxes) - 1)
    return min(100, round(100 * w / COLUMN))


# ---------------------------------------------------------------------------------------------------------------
# Typesetting
# ---------------------------------------------------------------------------------------------------------------

PB_OPEN, PB_CLOSE = "\x03", "\x04"
NOTE_LINE = layout.NOTE_LINE
AM_PM = re.compile(r"(?<!furt )\b([AaPp])\. ?([Mm])\.")      # not Franckfurt A. M. (am Main)
NBSP = "\u00a0"


def pb(label):
    return (f'<span class="pb" id="p{label}" epub:type="pagebreak" role="doc-pagebreak" '
            f'aria-label="Page {label}" title="Page {label}"></span>')


def small_caps(s):
    """Words the book sets in capitals (PYTHAGORAS, TRANSL.) as small capitals."""
    def sc(m):
        w = m.group(0)
        if re.fullmatch(r"[IVXLC]+", w):
            return w                                         # a numeral: XI, LXX
        return f'<span class="sc">{w[0] + w[1:].lower()}</span>'
    return re.sub(r"(?<![\w&;])[A-ZÄÖÜ][A-ZÄÖÜ’]*[A-ZÄÖÜ](?![\w’])", sc, s)


def typeset(s, refs=None):
    """Escape, then italics (*...*), capitals, the hours (A.M., P.M., in small capitals), page markers and note
    references ([^n])."""
    if s.count("*") % 2:
        sys.exit(f"unbalanced italics: {s[:120]!r}")
    s = html.escape(s, quote=False)
    s = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)
    s = small_caps(s)
    s = AM_PM.sub(lambda m: f'<span class="sc">{m.group(1).lower()}.{m.group(2).lower()}.</span>', s)
    s = s.replace(". . .", f".{NBSP}.{NBSP}.")
    s = re.sub(r"[ \t]{2,}", " ", s).strip()
    s = re.sub(PB_OPEN + r"([^" + PB_CLOSE + r"]+)" + PB_CLOSE, lambda m: pb(m.group(1)), s)
    s = re.sub(r"\[\^(\d+)\]", (lambda m: refs(int(m.group(1)))) if refs else (lambda m: ""), s)
    return s


def unmarked(s):
    """A heading without its page markers and note references, its italics kept."""
    return re.sub(r"\[\^\d+\]|" + PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", s)


def plain(s):
    """A heading for the contents and the tab: no marks, notes or asterisks."""
    return unmarked(s).replace("*", "")


# ---------------------------------------------------------------------------------------------------------------
# The text: sections and their blocks
# ---------------------------------------------------------------------------------------------------------------

class Section:
    def __init__(self, kind, first, title, file, kicker=None, book=None):
        self.kind, self.first, self.title, self.file, self.kicker, self.book = kind, first, title, file, kicker, book
        self.marks = ""
        self.blocks = []          # [kind, ...]
        self.id = None


class Heading:
    """A heading of the text, as the Contents list them: level 1 a Book, 2 a chapter, 3-5 the sections within."""
    def __init__(self, level, title, pdf, file, hid):
        self.level, self.title, self.pdf, self.file, self.id = level, title, pdf, file, hid


USED = []
ALL_NOTES = {}    # n: (text, pdf); each section takes those it refers to
HEADINGS = []


def load_pages():
    t = TEXT.read_text(encoding="utf-8")
    return {int(n): [x for x in b.split("\n") if x.strip()]
            for n, b in re.findall(r"<!-- Page (\d+) -->\n(.*?)(?=<!-- Page |\Z)", t, re.S)}


def heading_text(s):
    """A heading's words: the book sets its headings in italic or small capitals throughout, which the style sheet
    gives them; its note reference kept."""
    return s.replace("*", "").strip()


def sections_from_text(pages, words):
    secs = []
    sec = None
    book = None
    pending = []                  # page labels not yet placed
    counter = [0]

    def mark():
        nonlocal pending
        s = "".join(f"{PB_OPEN}{l}{PB_CLOSE}" for l in pending)
        pending = []
        return s

    def new(s):
        nonlocal sec
        sec = s
        sec.marks = mark()
        secs.append(sec)

    def hid():
        counter[0] += 1
        return f"h{counter[0]}"

    def heading(level, title, pdf):
        h = Heading(level, plain(title), pdf, sec.file, hid())
        HEADINGS.append(h)
        return h.id

    def last_text_block(kinds, skip):
        """The open block a carried-on line belongs to: the last of `kinds`, past any blocks of `skip` (a figure
        or a note in small type set at the foot of the page)."""
        for b in reversed(sec.blocks):
            if b[0] in kinds:
                return b
            if b[0] not in skip:
                return None
        return None

    for pdf in sorted(set(pages) | BLANK):
        label = page_label(pdf)
        if pdf in TRAILING:
            b = sec.blocks[-1]
            if isinstance(b[1], list):
                b[1][-1] += f"{PB_OPEN}{label}{PB_CLOSE}"
            else:
                b[1] += f"{PB_OPEN}{label}{PB_CLOSE}"
            continue
        pending.append(label)
        for line in pages.get(pdf, []):
            m = re.match(r"# (Preface|Translator’s Note)$", line)
            if m:
                new(Section("front", pdf, m.group(1), "preface.xhtml" if m.group(1) == "Preface"
                            else "translators-note.xhtml"))
                continue
            m = re.match(r"# Book ([IV]+): (.+)", line)
            if m:
                book = m.group(1)
                new(Section("book", pdf, m.group(2), f"book{roman_value(book)}.xhtml", f"Book {book}", book))
                sec.id = heading(1, line[2:], pdf)
                continue
            m = re.match(r"## (.+)", line)
            if m and sec.kind == "front":
                sec.blocks.append(["h2", mark() + heading_text(m.group(1)), None])
                continue
            if m and book == "IV":
                sec.blocks.append(["numeral", mark() + heading_text(m.group(1)), hid()])
                continue
            if m:
                t = heading_text(m.group(1))
                mc = re.match(r"Chapter ([IVX]+): (.+)", t)
                if mc:
                    n = roman_value(mc.group(1))
                    new(Section("chapter", pdf, mc.group(2), f"b{roman_value(book)}-ch{n:02d}.xhtml",
                                f"Chapter {mc.group(1)}", book))
                else:
                    n = int(re.match(r"(\d+)\.", t).group(1))
                    new(Section("chapter", pdf, t, f"b{roman_value(book)}-{n:02d}.xhtml", None, book))
                sec.id = heading(2, t.replace(":", ".", 1) if mc else t, pdf)
                continue
            m = re.match(r"(###|####|#####) (.+)", line)
            if m:
                level = len(m.group(1))
                t = heading_text(m.group(2))
                sec.blocks.append([{3: "h2", 4: "h3", 5: "h4"}[level], mark() + t, heading(level, t, pdf)])
                continue
            m = re.match(r"\[\^(\d+)\]: (.+)", line)
            if m:
                n = int(m.group(1))
                if n in ALL_NOTES:
                    sys.exit(f"note {n} twice")
                ALL_NOTES[n] = (m.group(2), pdf)      # a page's notes stand at its foot, after any new heading
                continue
            m = re.match(r"\{figure ([\d-]+)\} (.+)", line)
            if m:
                sec.blocks.append(["figure", mark(), m.group(1), m.group(2)])
                continue
            m = re.match(r"\{(formula|label)\} (.+)", line)
            if m:
                sec.blocks.append([m.group(1), mark() + m.group(2)])
                continue
            m = re.match(r"\{(th|tr)\} (.*)", line)
            if m:
                cells = [c.strip() for c in m.group(2).split("|")]
                cells[0] = mark() + cells[0]
                if sec.blocks and sec.blocks[-1][0] == "table":
                    sec.blocks[-1][1].append((m.group(1), cells))
                else:
                    sec.blocks.append(["table", [(m.group(1), cells)]])
                continue
            m = re.match(r"\{signature\} (.+)", line)
            if m:
                if sec.blocks and sec.blocks[-1][0] == "signature":
                    sec.blocks[-1][1].append(mark() + m.group(1))
                else:
                    sec.blocks.append(["signature", [mark() + m.group(1)]])
                continue
            if line == "|":                                   # a stanza ends
                if not (sec.blocks and sec.blocks[-1][0] == "poem"):
                    sys.exit(f"page {pdf}: a stanza break outside verse")
                sec.blocks[-1][1].append(None)
                continue
            if line.startswith("| "):
                if sec.blocks and sec.blocks[-1][0] == "poem":
                    sec.blocks[-1][1].append(mark() + line[2:])
                else:
                    sec.blocks.append(["poem", [mark() + line[2:]]])
                continue
            small = line.startswith("> ")
            if small:
                line = line[2:]
            if line.startswith("+ "):
                prev = last_text_block(("small",) if small else ("p",), ("figure",) if small else ("figure", "small"))
                if prev is None:
                    sys.exit(f"page {pdf}: a line carries on, but nothing is open: {line[:60]!r}")
                rest = line[2:]
                joined = layout.join_lines(prev[1], rest, words)
                cut = len(joined) - len(rest)
                if joined.endswith(rest) and prev[1].endswith("-") and cut == len(prev[1]) - 1:
                    cut += re.match(r"[^\s]*", rest).end()          # after the word the page broke
                prev[1] = joined[:cut] + mark() + joined[cut:]
                continue
            if re.match(r"[{#\[]", line):
                sys.exit(f"page {pdf}: markup not understood: {line[:60]!r}")
            if pdf == 15 and line.startswith(MOVED_NOTE):
                secs[-1].blocks.append(["small", line])        # the Preface's, before the page markers of p. x-xi
                continue
            sec.blocks.append(["small" if small else "p", mark() + line])
    if pending:
        sys.exit(f"page markers with nowhere to go: {pending}")
    return secs


# ---------------------------------------------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------------------------------------------

def page_doc(title, body):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
{body}
</body>
</html>
"""


def header(h, kicker=None, marks="", hid=None):
    out = '<div class="chapter-header">'
    if kicker:
        out += f'<p class="chapter-kicker">{marks}{kicker}</p>'
    idattr = f' id="{hid}"' if hid else ""
    out += f'<h1 class="chapter-title"{idattr}>{"" if kicker else marks}{h}</h1>'
    return out + '<p class="chapter-fleuron" aria-hidden="true">❦</p></div>'


class Notes:
    """A section's notes. The book numbers them afresh on each page; this edition numbers them through each chapter,
    and gives the page of each."""

    def __init__(self):
        self.notes, self.used = ALL_NOTES, []

    def ref(self, n):
        if n not in self.notes:
            sys.exit(f"reference {n} but no such note")
        if n in self.used:
            sys.exit(f"note {n} referred to twice")
        self.used.append(n)
        k = len(self.used)
        return (f'<a class="fn-ref" id="fnref-{k}" href="#fn-{k}" epub:type="noteref" role="doc-noteref">'
                f'<sup>{k}</sup></a>')

    @staticmethod
    def body(t):
        """A note's text: its verse a line to a line (after a line separator and a bar), its paragraphs each on a
        new line (after a line separator)."""
        parts = t.split(NOTE_LINE)
        out = []
        for k, p in enumerate(parts):
            if p.startswith("| "):
                out.append(f'<span class="note-line">{typeset(p[2:])}</span>')
            elif k:
                out.append(f'<span class="note-prose">{typeset(p)}</span>')
            else:
                out.append(typeset(p))
        return "".join(out)

    def html(self):
        if self.used != sorted(self.used):
            sys.exit(f"notes out of order: {self.used}")
        if not self.used:
            return ""
        rows = []
        for k, n in enumerate(self.used, 1):
            t, pdf = self.notes[n]
            back = f'<a class="fn-back" href="#fnref-{k}" title="Back to the text">{k}</a> '
            rows.append(f'<aside class="footnote" epub:type="footnote" role="doc-footnote" id="fn-{k}"><p>'
                        f'{back}{self.body(t)} <span class="fn-page">(p. {page_label(pdf)})</span></p></aside>')
        return ('<section class="footnotes" epub:type="footnotes" role="doc-endnotes">'
                '<h2 class="footnotes-heading">Notes</h2>' + "\n".join(rows) + "</section>")


ATTRIBUTION = re.compile(r"(?:—|\().*")


def poem_html(lines, refs):
    """Verse, a stanza to a stanza; a closing line that names the author (—Molière., (Flournoy, loc. cit.)) set
    to the right after it."""
    attribution = None
    if lines[-1] is not None and ATTRIBUTION.fullmatch(re.sub(PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "",
                                                              lines[-1])):
        attribution = lines.pop()
    out = []
    if lines:
        rows, stanza = [], False
        for l in lines:
            if l is None:
                stanza = True
                continue
            cls = ["line"]
            if stanza:
                cls.append("stanza")
            body = typeset(l, refs)
            if "\u2003" in l:
                cls.append("indent")
                body = body.replace("\u2003", "")
            rows.append(f'<p class="{" ".join(cls)}">{body}</p>')
            stanza = False
        out.append('<div class="poem">' + "".join(rows) + "</div>")
    if attribution:
        out.append(f'<p class="attribution">{typeset(attribution, refs)}</p>')
    return "".join(out)


def figure_html(marks, fid, caption):
    imgs = FIGURE_IMAGES.get(fid, [fid])
    parts = []
    for img in imgs:
        if img not in FIGURE_ALT:
            sys.exit(f"figure {img}: no description")
        with Image.open(FIGURES / f"figure-{img}.jpg") as im:
            w, h = im.size
        parts.append(f'<p class="figure-img"><img src="images/figure-{img}.jpg" width="{w}" height="{h}" '
                     f'style="width: {figure_width(img)}%" alt="{html.escape(FIGURE_ALT[img])}"/></p>')
    cap = typeset(caption)
    cap = re.sub(r"^(Figs?\.)", r'<span class="sc">\1</span>', cap)
    return f'<div class="figure">{typeset(marks)}{"".join(parts)}<p class="figure-caption">{cap}</p></div>'


def table_html(rows, refs):
    head = [cells for kind, cells in rows if kind == "th"]
    body = [cells for kind, cells in rows if kind == "tr"]
    if [k for k, _ in rows][:len(head)] != ["th"] * len(head):
        sys.exit(f"a table heading within its rows: {rows[0][1]}")

    def cell(tag, c):
        num = ' class="num"' if re.fullmatch(r"[\d.,:/ ]+|[\d.,]+ times", re.sub(r"\x03[^\x04]*\x04", "", c)) else ""
        return f"<{tag}{num}>{typeset(c, refs)}</{tag}>"
    out = '<div class="table-wrap"><table class="book-table">'
    if head:
        out += "<thead>" + "".join("<tr>" + "".join(cell("th", c) for c in r) + "</tr>" for r in head) + "</thead>"
    out += "<tbody>" + "".join("<tr>" + "".join(cell("td", c) for c in r) + "</tr>" for r in body) + "</tbody>"
    return out + "</table></div>"


def body_html(sec, notes):
    out = []
    after = "heading"           # what the paragraph follows: a heading, a display (formula, table, verse) or text
    for b in sec.blocks:
        kind = b[0]
        if kind in ("h2", "h3", "h4"):
            cls = {"h2": "section-heading", "h3": "subheading", "h4": "minor-heading"}[kind]
            idattr = f' id="{b[2]}"' if b[2] else ""
            out.append(f'<{kind} class="{cls}"{idattr}>{typeset(b[1], notes.ref)}</{kind}>')
        elif kind == "numeral":
            out.append(f'<h2 class="section-numeral" id="{b[2]}">{typeset(b[1], notes.ref)}</h2>')
        elif kind == "p":
            text = b[1]
            bare = re.sub(PB_OPEN + "[^" + PB_CLOSE + "]*" + PB_CLOSE, "", text)
            if after == "heading":
                cls = ' class="first"'
            elif after == "display" and re.match(r"[a-z]", bare):
                cls = ' class="cont"'            # the sentence the formula or table stood in goes on
            else:
                cls = ""
            out.append(f"<p{cls}>{typeset(text, notes.ref)}</p>")
        elif kind == "small":
            out.append(f'<p class="small-print">{typeset(b[1], notes.ref)}</p>')
        elif kind == "figure":
            out.append(figure_html(b[1], b[2], b[3]))
        elif kind == "formula":
            out.append(f'<p class="formula">{typeset(b[1], notes.ref)}</p>')
        elif kind == "label":
            out.append(f'<p class="label">{typeset(b[1], notes.ref)}</p>')
        elif kind == "table":
            out.append(table_html(b[1], notes.ref))
        elif kind == "poem":
            out.append(poem_html(list(b[1]), notes.ref))
        elif kind == "signature":
            out.append('<div class="signature">' + "".join(f"<p>{typeset(l)}</p>" for l in b[1]) + "</div>")
        if kind in ("h2", "h3", "h4", "numeral"):
            after = "heading"
        elif kind in ("formula", "table", "poem", "figure"):
            after = "display"
        elif kind in ("p", "small", "label"):
            after = "text"
    return out


def doc_title(sec):
    if sec.kind == "chapter" and sec.kicker:
        return f"{sec.kicker}: {plain(sec.title)}"
    if sec.kind == "book":
        return f"{sec.kicker}: {plain(sec.title)}"
    return plain(sec.title)


def section_doc(sec):
    notes = Notes()
    if sec.kind == "book":
        head = (f'<div class="part-header solo" id="{sec.id}"><p class="part-number">{typeset(sec.marks)}{sec.kicker}'
                f'</p><h1 class="part-title">{typeset(sec.title, notes.ref)}</h1></div>')
    else:
        head = header(typeset(sec.title, notes.ref), sec.kicker, typeset(sec.marks), sec.id)
    body = body_html(sec, notes)
    USED.extend(notes.used)
    return page_doc(doc_title(sec), head + "\n".join(body) + notes.html())


def index_doc(page_file):
    """The index as printed, each page number linked to its page."""
    linked = 0

    def link(m):
        nonlocal linked
        n = m.group(1)
        if n not in page_file:
            sys.exit(f"index: page {n} is not in the book")
        linked += 1
        return f'<a class="idx-link" href="{page_file[n]}#p{n}">{n}</a>'

    rows, letters, letter = [], [], None
    marks = pb("627") + pb("628")
    src = re.sub(r"<!--(?! Page \d+ -->).*?-->", "", INDEX_MD.read_text(encoding="utf-8"), flags=re.S)
    for line in src.splitlines():
        m = re.match(r"<!-- Page (\d+) -->", line)
        if m:
            marks += pb(page_label(int(m.group(1))))
            continue
        if not line or line.startswith("<!--"):
            continue
        c = re.sub(r"^[‘“*]+", "", line)[0].upper()
        c = {"Æ": "A", "Œ": "O"}.get(c, unicodedata.normalize("NFKD", c)[0])      # Æschylus, Élie: A, E
        if c != letter:
            letter = c
            letters.append(c)
            rows.append(f'<h2 class="idx-letter" id="idx-{c}">{c}</h2>')
        body = typeset(line)
        body = re.sub(r"(?<=\d)-(?=\d)", "–", body)                         # ranges: 183–90
        body = re.sub(r"(?<![\w.;&#–])(\d{1,3})(?!\w)", link, body)        # a range links its first page
        rows.append(f'<p class="idx-entry">{marks}{body}</p>')
        marks = ""
    out = [header("Index"),
           '<p class="readers-note first">The book’s index. Tap a page number to go to that page.</p>',
           '<p class="az-bar">' + " ".join(f'<a href="#idx-{c}">{c}</a>' for c in letters) + "</p>", *rows]
    return page_doc("Index", "\n".join(out)), linked


def title_page():
    return page_doc(TITLE, f"""<div class="title-page" epub:type="titlepage">
  <p class="edition-tag">{pb("i")}{pb("ii")}{pb("iii")}1923 · Anamnesis Edition</p>
  <h1 class="book-title">Thirty Years of Psychical Research</h1>
  <p class="book-by">Being</p>
  <p class="book-subtitle">A Treatise on Metapsychics</p>
  <hr class="ornament-rule"/>
  <p class="book-by">By</p>
  <p class="book-author">Charles Richet, <span class="sc">Ph.D.</span></p>
  <p class="book-by">Translated from the French by</p>
  <p class="book-author-sub">Stanley De Brath, M. Inst. C. E.</p>
  <p class="colophon-small"><i>Formerly Assistant Secretary to the Government of India, Public Works Department</i></p>
  <p class="colophon-small">New York · The Macmillan Company · 1923</p>
  <p class="colophon-small">{pb("iv")}Anamnesis Edition {EDITION} · Prepared by {EDITOR}</p>
</div>""")


def dedication_page():
    return page_doc("Dedication", f"""<div class="dedication-page">
  <p class="title-epigraph">{pb("v")}Omnia jam fient fieri quæ posse negabam</p>
  <p class="centre dedication-text"><i>This book is dedicated to the memory of my illustrious friends and masters</i></p>
  <p class="centre dedication-name">Sir <span class="sc">William Crookes</span></p>
  <p class="centre"><i>and</i></p>
  <p class="centre dedication-name"><span class="sc">Frederic Myers</span></p>
  <p class="centre dedication-text"><i>who, equally distinguished by their courage and by their insight, were the first
  to trace the outlines of this science.</i>{pb("vi")}</p>
</div>""")


def contents_page(secs, has_index):
    """The Contents as printed, each entry linked to its heading."""
    entry_link = align_contents()
    rows = ['<ul class="toc-list">']
    rows += [f'<li><a href="{s.file}">{html.escape(s.title)}</a> <span class="toc-pg">{page_label(s.first)}</span>'
             f'</li>' for s in secs if s.kind == "front"]
    rows.append("</ul>")
    for k, (level, title, pg) in enumerate(printed.CONTENTS):
        h = entry_link[k]
        if level == 1:
            book, name = re.match(r"Book ([IV]+): (.+)", title).groups()
            rows.append(f'<h2 class="toc-group"><a href="{h.file}">Book {book}</a></h2>')
            if book == "IV":                      # Book IV is the Conclusion, one piece
                rows.append(f'<ul class="toc-list"><li class="toc-l2"><a href="{h.file}">{html.escape(name)}</a> '
                            f'<span class="toc-pg">{pg}</span></li></ul>')
            else:
                rows.append(f'<p class="toc-book">{html.escape(name)}</p><ul class="toc-list">')
            continue
        brk = {(3, 114): pb("xiv"), (2, 344): pb("xv")}.get((level, pg), "")
        rows.append(f'<li class="toc-l{level}">{brk}<a href="{h.file}#{h.id}">{html.escape(title)}</a> '
                    f'<span class="toc-pg">{pg}</span></li>')
        nxt = printed.CONTENTS[k + 1][0] if k + 1 < len(printed.CONTENTS) else 1
        if nxt == 1:
            rows.append("</ul>")
    rows.append('<ul class="toc-list">')
    if has_index:
        rows.append('<li><a href="index.xhtml">Index</a> <span class="toc-pg">629</span></li>')
    rows.append(f'<li><a href="about.xhtml">About This Edition</a>{pb("xvi")}</li></ul>')
    body = "\n".join(rows)
    return page_doc("Contents", header("Contents", marks=pb("xiii")) + body)


def nav_doc(secs, page_targets, has_index):
    toc = ['<li><a href="title.xhtml">Title Page</a></li>', '<li><a href="contents.xhtml">Contents</a></li>']
    toc += [f'<li><a href="{s.file}">{html.escape(s.title)}</a></li>' for s in secs if s.kind == "front"]
    for b in (s for s in secs if s.kind == "book"):
        chapters = [s for s in secs if s.kind == "chapter" and s.book == b.book]
        name = f"Book {b.book}: {html.escape(plain(b.title))}"
        if chapters:
            toc.append(f'<li><a href="{b.file}">{name}</a><ol>' + "".join(
                f'<li><a href="{s.file}">{html.escape(doc_title(s))}</a></li>' for s in chapters) + "</ol></li>")
        else:
            toc.append(f'<li><a href="{b.file}">{name}</a></li>')
    if has_index:
        toc.append('<li><a href="index.xhtml">Index</a></li>')
    toc.append('<li><a href="about.xhtml">About This Edition</a></li>')
    plist = "\n".join(f'<li><a href="{f}#p{l}">{l}</a></li>' for l, f in page_targets)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">
<head><meta charset="UTF-8"/><title>Contents</title><link rel="stylesheet" type="text/css" href="style.css"/></head>
<body>
<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>
{chr(10).join(toc)}
</ol></nav>
<nav epub:type="page-list" id="page-list" hidden="hidden"><h1>Pages</h1><ol>
{plist}
</ol></nav>
<nav epub:type="landmarks" id="landmarks" hidden="hidden"><h1>Landmarks</h1><ol>
<li><a epub:type="titlepage" href="title.xhtml">Title Page</a></li>
<li><a epub:type="toc" href="contents.xhtml">Contents</a></li>
<li><a epub:type="bodymatter" href="book1.xhtml">Book I</a></li>
{'<li><a epub:type="index" href="index.xhtml">Index</a></li>' if has_index else ""}
</ol></nav>
</body>
</html>
"""


def edition_credit():
    return (f'<h2 class="section-heading">This Edition</h2>'
            f'<p class="first">Anamnesis Edition {EDITION}, {EDITION_YEAR}. Prepared by {EDITOR}.</p>'
            f'<p>The latest version, the scan it was made from and the scripts that build it are at '
            f'<a href="{REPO}">{REPO.removeprefix("https://")}</a>, where you can also report a mistake.</p>')


def about_page():
    body = ABOUT.read_text(encoding="utf-8") if ABOUT.exists() else ""
    return page_doc("About This Edition", header("About This Edition") + body + edition_credit())


def opf(files, images):
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="css" href="style.css" media-type="text/css"/>']
    for f in files:
        items.append(f'<item id="x-{Path(f).stem}" href="{f}" media-type="application/xhtml+xml"/>')
    for img in images:
        props = ' properties="cover-image"' if img == "cover.jpg" else ""
        items.append(f'<item id="img-{Path(img).stem}" href="images/{img}" media-type="image/jpeg"{props}/>')
    spine = "\n".join(f'<itemref idref="x-{Path(f).stem}"/>' for f in files)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">{BOOK_ID}</dc:identifier>
<dc:title>{TITLE}</dc:title>
<dc:creator id="author">Charles Richet</dc:creator>
<dc:contributor id="translator">Stanley De Brath</dc:contributor>
<meta refines="#translator" property="role" scheme="marc:relators">trl</meta>
<dc:contributor id="editor">{EDITOR}</dc:contributor>
<meta refines="#editor" property="role" scheme="marc:relators">edt</meta>
<dc:language>en</dc:language>
<dc:date>1923</dc:date>
<dc:publisher>Anamnesis Edition</dc:publisher>
<dc:description>Charles Richet's treatise on metapsychics: thirty years of experiments and cases of lucidity, telekinesis and ectoplasm, weighed by a Nobel physiologist. The English translation by Stanley De Brath of the second French edition (The Macmillan Company, New York, 1923), rebuilt from a scan, keeping its page numbers, figures and index, with its notes linked.</dc:description>
<dc:source>{SCAN}</dc:source>
<meta property="dcterms:modified">{modified}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityFeature">printPageNumbers</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityFeature">tableOfContents</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Headings, linked notes, the printed page numbers, and a text description of each figure and photograph.</meta>
<meta property="pageBreakSource">Thirty Years of Psychical Research, The Macmillan Company, New York, 1923</meta>
</metadata>
<manifest>
{chr(10).join(items)}
</manifest>
<spine>
{spine}
</spine>
</package>
"""


def align_contents():
    """The text's headings against the printed Contents, entry by entry: the same level, the same page and much
    the same words (the text's headings are sometimes fuller: "Premonitions Under Hypnotism" for "Under Hypnotism")."""
    heads = HEADINGS
    if len(heads) != len(printed.CONTENTS):
        sys.exit(f"{len(heads)} headings in the text, {len(printed.CONTENTS)} entries in the Contents")
    bad = []
    norm = lambda s: re.sub(r"[^a-z]", "", s.lower())   # noqa: E731
    for h, (level, title, pg) in zip(heads, printed.CONTENTS):
        same = difflib.SequenceMatcher(None, norm(title), norm(h.title)).ratio()
        lettered = level == 4 and h.level == 3 and title.startswith("(")   # Book III's (a), (b) stand next below a chapter
        if (h.level != level and not lettered) or page_label(h.pdf) != str(pg) or same < 0.6:
            bad.append(f"{title!r} (level {level}, p. {pg}): the text has {h.title!r} (level {h.level}, "
                       f"p. {page_label(h.pdf)})")
    if bad:
        sys.exit("the text is not the Contents:\n  " + "\n  ".join(bad))
    return heads


def main():
    raw = page_text.load()
    words = layout.unbroken_words(raw)
    secs = sections_from_text(load_pages(), words)
    has_index = INDEX_MD.exists()

    docs = {}
    if COVER.exists():
        with Image.open(COVER) as im:
            cw, ch = im.size
        docs["cover.xhtml"] = page_doc("Cover", f'<div class="cover"><img src="images/cover.jpg" alt="Cover" '
                                       f'width="{cw}" height="{ch}"/></div>')
    docs["title.xhtml"] = title_page()
    docs["dedication.xhtml"] = dedication_page()
    docs["contents.xhtml"] = contents_page(secs, has_index)
    for s in secs:
        docs[s.file] = section_doc(s)
    nnotes = len(USED)
    if sorted(USED) != sorted(ALL_NOTES) or USED != sorted(USED):
        sys.exit(f"notes without a reference: {sorted(set(ALL_NOTES) - set(USED))}")
    page_file = {}
    for f, x in docs.items():
        for l in re.findall(r'<span class="pb" id="p([^"]+)"', x):
            page_file[l] = f
    nlinks = 0
    if has_index:
        docs["index.xhtml"], nlinks = index_doc(page_file)
    docs["about.xhtml"] = about_page()

    page_targets = []
    for f, x in docs.items():
        page_targets += [(l, f) for l in re.findall(r'<span class="pb" id="p([^"]+)"', x)]
    order = {l: i for i, l in enumerate([*ROMAN[1:], *map(str, range(1, 647))])}
    page_targets.sort(key=lambda t: order[t[0]])
    labels = [l for l, _ in page_targets]
    if len(set(labels)) != len(labels):
        sys.exit(f"page markers in the book twice: {sorted({l for l in labels if labels.count(l) > 1}, key=order.get)}")
    expected = [page_label(p) for p in range(5, 667) if has_index or p not in INDEX_PAGES]
    lost = [l for l in expected if l not in set(labels)]
    if lost:
        sys.exit(f"pages with no marker: {lost}")
    if not has_index:
        print("No index yet: pp. 627-646 are left out.")

    files = list(docs)
    images = (["cover.jpg"] if COVER.exists() else []) + [f"figure-{i}.jpg" for i in FIGURE_ALT]
    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix(".tmp.epub")
    with zipfile.ZipFile(tmp, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>
""", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/package.opf", opf(files, images), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav_doc(secs, page_targets, has_index), compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS.read_text(encoding="utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for f, d in docs.items():
            z.writestr(f"OEBPS/{f}", d, compress_type=zipfile.ZIP_DEFLATED)
        for img in images:
            src = COVER if img == "cover.jpg" else FIGURES / img
            if not src.exists():
                sys.exit(f"no {src.relative_to(ROOT)}")
            z.write(src, f"OEBPS/images/{img}", compress_type=zipfile.ZIP_STORED)
    tmp.replace(OUT)
    print(f"Built {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e6:.1f} MB): {len(secs)} sections, "
          f"{nnotes} notes, {len(page_targets)} page markers, {nlinks} index links")


if __name__ == "__main__":
    main()
