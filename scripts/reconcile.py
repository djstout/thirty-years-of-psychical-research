#!/usr/bin/env python3
"""Make the edition's base text from six free readings of each page, by vote.

    python3 scripts/reconcile.py            # writes proofreading/reconciled.md and proofreading/open.md
    import reconcile; reconcile.page(120)   # one page: [(line tokens, base hOCR line or None)]

Every copy of *Thirty Years of Psychical Research* (Macmillan, New York, 1923) is printed from the same plates, so every copy reads the same
words and breaks its lines at the same places. Each page has six readings: the Internet Archive's OCR of the scan
(its hOCR, which has each printed line's box and type size), Apple Vision's reading of the same scan
(proofreading/readings/vision-boxes/, from read_scan.py) and the Archive's OCR of two other copies
(original/witnesses/) with Vision's reading of each (proofreading/readings/vision-NAME/, from read_witnesses.py). The scan's hOCR is the base. Each reading is cut into tokens (words, single punctuation marks
and line breaks) and aligned with the base; wherever any reading differs from it, the passage is decided by majority.
A passage is settled when one reading has at least three of the six votes and twice as many as the next. Where the vote is not
clear, scripts/settled.py records the reading of the scan, looked at by eye; one not yet looked at takes the leading
reading and is listed in proofreading/open.md.

Tokens are compared with quotation marks, apostrophes and dashes made alike (Vision does not tell ‘ from ’, nor
— from -). The words chosen are then spelt as a reading of the Archive's engine spells them, which does.
"""
import difflib
import html
import json
import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from settled import SETTLED  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ORIG = ROOT / "original"
HOCR = ORIG / "Thirty Years of Psychical Research (1923) - Internet Archive hOCR.html"
VISION = ROOT / "proofreading" / "readings" / "vision-boxes"
WIT = ORIG / "witnesses"
OFFSET = 20                                   # PDF page = printed page + 20 (roman: PDF page - 4)
# The half-title, title, dedication and Contents (PDF 5-9, 17-19) are set by hand in build_epub.py; the half-titles of
# Books II and III (PDF 67, 417) too. Blank: the backs of the Preface and the Translator's Note, the second half-title
# and the backs of the Book half-titles. The index (PDF 649-666) is voted like the text; index_draft.py puts it in
# column order.
BLANK = {14, 16, 20, 21, 22, 67, 68, 417, 418}
PAGES = [p for p in [11, 12, 13, 15, *range(23, 667)] if p not in BLANK]
NL = "\n"

TOKEN = re.compile(r"[A-Za-z0-9\u00C0-\u024F\u0370-\u03FF\u1F00-\u1FFF]+|\S")
KEYS = str.maketrans({"‘": "'", "’": "'", "`": "'", "´": "'", "“": '"', "”": '"', "„": '"', "—": "-", "–": "-",
                      "ı": "i", "»": '"', "«": '"'})


# Spellings the Archive's engine flattens, as found on the scan: {engine reading: printed word}.
SPELLING = {}
PLURAL = set()


def key(t):
    return SPELLING.get(t, t).translate(KEYS)


def tokens(lines):
    """Lines of text -> surface tokens, with NL after each line."""
    out = []
    for l in lines:
        l = l.replace("¬", "-").replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff").replace("ﬃ", "ffi").replace("ﬄ", "ffl")
        out += TOKEN.findall(l)
        out.append(NL)
    return out


def head_like(line, printed):
    """A running head or a page-number line: the book's title or a chapter title in capitals, and/or the number."""
    s = line.strip()
    if not s:
        return True
    if re.search(r"PREFACE|CONTENTS|TRANSLATOR", s.upper()) and re.search(r"(^|\W)[ivxlIVXL1]{1,6}\W*$|^\W*[ivxlIVXL]{1,5}\W", s):
        return True                            # a front-matter running head with its roman page number
    if re.match(r"(CHAPTER|APPENDIX|PREFACE|FOREWORD|TRANSLATOR|CONTENTS|INDEX|DEDICATED)\b", s):
        return False
    letters = [c for c in s if c.isalpha()]
    if not letters:
        return len(s) <= 6                     # a bare page number (or a speck)
    caps = sum(c.isupper() for c in letters) / len(letters)
    roman = re.match(r"^\W*[ivxlIVXL]{1,5}\W", s + " ") or re.search(r"\W[ivxlIVXL]{1,5}\W*$", " " + s)
    if roman and re.search(r"PREFACE|CONTENTS|TRANSLATOR", s.upper()):
        return True
    return caps > 0.7 and (str(printed) in s or len(letters) < 40 and caps > 0.85)


def strip_furniture(lines, printed):
    lines = list(lines)
    for _ in range(2):                         # the head can come as two lines (title, number)
        if lines and head_like(lines[0], printed):
            lines.pop(0)
    while lines and re.fullmatch(r"\W*([0-9]{1,3}|[ivxl]{1,6})\W*", lines[-1].strip()):
        lines.pop()                            # the page number at the foot of a chapter's first page
    return lines


def hocr_pages(path):
    """hOCR -> {leaf: [(line text, line bbox, x_size)]}."""
    pages = path.read_text(encoding="utf-8").split('<div class="ocr_page"')[1:]
    out = {}
    for leaf, p in enumerate(pages):
        ls = []
        for m in re.finditer(r'(?s)class="ocr_line"[^>]*title="([^"]*)"(.*?)(?=class="ocr_line"|$)', p):
            words = [html.unescape(w) for w in re.findall(r'class="ocrx_word"[^>]*>([^<]*)<', m.group(2))]
            text = " ".join(w for w in words if w.strip())
            if not text:
                continue
            bbox = tuple(int(x) for x in re.search(r"bbox (\d+) (\d+) (\d+) (\d+)", m.group(1)).groups())
            size = re.search(r"x_size ([\d.]+)", m.group(1))
            ls.append((text, bbox, float(size.group(1)) if size else 0.0))
        out[leaf] = ls
    return out


@lru_cache(None)
def base_pages():
    return hocr_pages(HOCR)


@lru_cache(None)
def witnesses():
    """[(name, {leaf: [line text]}, usual leaf offset)] for the other copies: each copy's hOCR, and Vision's reading of
    the same copy where there is one. The offset is only where to start looking: a copy's plates and missing leaves
    shift it here and there, so leaf_for() picks the leaf by its words."""
    out = []
    for f in sorted(WIT.glob("* hOCR.html")):
        nums = json.loads(f.with_name(f.name.replace(" hOCR.html", " page numbers.json")).read_text())["pages"]
        off = Counter(p["leafNum"] - int(p["pageNumber"]) for p in nums if p["pageNumber"].isdigit()).most_common(1)[0][0]
        name = f.name.split(" ")[0]
        out.append((name, {leaf: [l[0] for l in ls] for leaf, ls in hocr_pages(f).items()}, off))
        vis = ROOT / "proofreading" / "readings" / f"vision-{name}"
        if vis.is_dir():                       # Vision's reading of the same copy: another engine, another vote
            out.append((name + "/vision", {int(t.stem): [l.split("\t", 1)[-1] for l in
                                                         t.read_text(encoding="utf-8").splitlines() if "\t" in l]
                                           for t in vis.glob("*.tsv")}, off))
    return out


def leaf_for(leaves, off, printed, base_words):
    """The leaf of a copy that prints this page: of the leaves near where it should be, the one sharing most words
    with the scan's page (None if none shares half of them)."""
    best, score = None, 0.0
    bw = set(base_words)
    for leaf in range(printed + off - 4, printed + off + 5):
        ws = {w for l in leaves.get(leaf, []) for w in TOKEN.findall(l) if len(w) > 3}
        s = len(bw & ws) / (len(bw) or 1)
        if s > score:
            best, score = leaf, s
    return best if score >= 0.5 else None


def vision_lines(pdf):
    f = VISION / f"{pdf:03d}.tsv"
    rows = [l.split("\t", 1) for l in f.read_text(encoding="utf-8").splitlines() if "\t" in l]
    return [t for _, t in rows]


def read_window(ops, other, i1, i2):
    """The tokens another reading has for base[i1:i2], or None if an edit straddles the window's edge."""
    out = []
    for op, a1, a2, b1, b2 in ops:
        if a2 < i1 or a2 == i1 and a1 < a2:
            continue
        if a1 > i2 or a1 == i2 and a1 < a2:
            break
        if op == "equal":
            s, e = max(a1, i1), min(a2, i2)
            out += other[b1 + s - a1:b1 + e - a1]
        elif i1 <= a1 and a2 <= i2:
            out += other[b1:b2]
        else:
            return None
    return out


@lru_cache(None)
def vocabulary():
    """Words the Archive's OCR of the scan and Vision each read at least twice somewhere in the book."""
    a, b = Counter(), Counter()
    for pdf in PAGES:
        a.update(key(t) for l in base_pages()[pdf] for t in TOKEN.findall(l[0]))
        b.update(key(t) for t in tokens(vision_lines(pdf)))
    return {w for w in a if a[w] >= 2 and b[w] >= 2}


MARKISH = set("*°®•x\"'>=?+¢§ºª©™!^t") | {"**", "*°", "°*"}
ROMAN = re.compile(r"(x{0,3})(ix|iv|v?i{0,3})")


def by_rule(votes):
    """Readings that differ only where one has a figure and the others a stray mark (or nothing): a note mark, which
    the Archive's engine reads as * ° ®, take the figure. Readings that differ only in a numeral in brackets take the
    roman one ("(ii)", not "(11)" or "(il)")."""
    ranked = [k for k, n in votes.most_common() if n >= 2] or [k for k, _ in votes.most_common()]
    split = {k: k.split(" ") for k in ranked}
    figs = [k for k in ranked if any(t.isdigit() and len(t) <= 2 for t in split[k])]
    def unglue(t):                                   # "1Cf", "2In": a figure printed close to the word after it
        m = re.fullmatch(r"\d{1,2}([A-Z][a-z]*)", t)
        return m.group(1) if m else t
    bare = {k: [unglue(t) for t in split[k] if t not in MARKISH and not (t.isdigit() and len(t) <= 2)] for k in ranked}
    figs = [k for k in ranked if any(t.isdigit() and len(t) <= 2 or re.fullmatch(r"\d{1,2}[A-Z][a-z]*", t)
                                     for t in split[k])]
    for k in figs:
        rest = [t for t in split[k] if not (t.isdigit() and len(t) <= 2)]
        if all(bare[o] == rest for o in ranked if o not in figs):
            return k
    if figs and all(bare[k] == bare[ranked[0]] for k in ranked):
        return figs[0]               # the figure with most votes; notes.py numbers every mark from its place anyway
    for k in ranked:
        ts = split[k]
        for i in range(1, len(ts) - 1):
            if ts[i - 1] == "(" and ts[i + 1] == ")" and ts[i] and ROMAN.fullmatch(ts[i]):
                pat = ts[:i] + ts[i + 1:]
                if all(len(split[o]) == len(ts) and split[o][:i] + split[o][i + 1:] == pat and
                       re.fullmatch(r"[ivxl1Il|tjy]+", split[o][i]) for o in ranked):
                    return k
    return None


ACCENTED = re.compile(r"[^\x00-\x7f‘’“”—–]")


def by_accent(votes, vis):
    """Vision's reading, where it has an accented letter (ü, ö, ä, é …) and differs from another reading with two votes or
    more only at those letters: the Archive's engine drops accents ("fihlt", "religiése" for "fühlt", "religiöse")."""
    if not vis or not ACCENTED.search(vis):
        return None
    for k, n in votes.items():
        if k == vis or n < 2:
            continue
        ops = difflib.SequenceMatcher(None, vis, k, autojunk=False).get_opcodes()
        diffs = [(vis[a1:a2], k[b1:b2]) for op, a1, a2, b1, b2 in ops if op != "equal"]
        if diffs and all(a and ACCENTED.search(a) and len(a) <= 2 and len(b) <= 3 for a, b in diffs):
            return vis
    return None


def by_lines(votes, bk):
    """The base reading, where the readings with two votes or more differ from it only in line breaks: Vision breaks a
    printed line in two at a wide space (after a stop or a colon), while the Archive's engine reads each line with its
    box, so where its breaks are disputed it is the one to follow."""
    plain = lambda k: [t for t in k.split(" ") if t and t != NL]
    if bk in votes and all(plain(k) == plain(bk) for k, n in votes.items() if n >= 2):
        return bk
    return None


def by_vocabulary(votes):
    """Among readings with two votes or more, the one whose words are all known words, if just one is."""
    voc = vocabulary()
    ok = [k for k, n in votes.items() if n >= 2 and all(not t.isalnum() or t in voc for t in k.split(" "))]
    return ok[0] if len(ok) == 1 else None


def page(pdf, report=None):
    """Reconcile one page. Returns [(surface tokens of the line, base hOCR line (text, bbox, size) or None)]."""
    printed = pdf - OFFSET
    blines = [l for l in base_pages()[pdf]]
    btexts = strip_furniture([l[0] for l in blines], printed)
    # keep the base lines that survived furniture stripping, in order
    kept, i = [], 0
    for l in blines:
        if i < len(btexts) and l[0] == btexts[i]:
            kept.append(l)
            i += 1
    base = tokens(btexts)
    bkey = [key(t) for t in base]
    readings = [tokens(strip_furniture(vision_lines(pdf), printed))]
    bw = [w for l in btexts for w in TOKEN.findall(l) if len(w) > 3]
    for _, leaves, off in witnesses():
        leaf = leaf_for(leaves, off, printed, bw)
        if leaf is not None:
            readings.append(tokens(strip_furniture(leaves[leaf], printed)))
    readings = [r for r in readings if len(r) > 3]
    rkeys = [[key(t) for t in r] for r in readings]
    ops = [difflib.SequenceMatcher(None, bkey, rk, autojunk=False).get_opcodes() for rk in rkeys]

    # every base range some reading disputes, merged when closer than two agreed tokens
    spans = sorted((a1, a2) for o in ops for op, a1, a2, _, _ in o if op != "equal")
    merged = []
    for a1, a2 in spans:
        if merged and a1 <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], a2)
        else:
            merged.append([a1, a2])

    out, pos = [], 0
    bline = [0] * len(base)                    # the base line each base token is on
    for i in range(1, len(base)):
        bline[i] = bline[i - 1] + (base[i - 1] == NL)
    src = []                                   # for each output token, the base line it comes from
    for a1, a2 in merged:
        w1, w2 = max(0, a1 - 1), min(len(base), a2 + 1)
        if w1 < pos:                                      # overlaps the window just decided
            w1 = pos
        cands = {" ".join(bkey[w1:w2]): base[w1:w2]}
        votes = Counter({" ".join(bkey[w1:w2]): 1})
        vis = from_vision = None
        for n, (o, r, rk) in enumerate(zip(ops, readings, rkeys)):
            got = read_window(o, rk, w1, w2)
            if got is None:
                continue
            k = " ".join(got)
            votes[k] += 1
            surf = read_window(o, r, w1, w2)
            if n == 0:                                    # Vision: spelling used only if no other reading has it
                vis = k
                cands.setdefault(k, surf)
                from_vision = k
            elif k not in cands or k == from_vision:
                cands[k] = surf
                if k == from_vision:
                    from_vision = None
        (top, n), *rest = votes.most_common()
        second = rest[0][1] if rest else 0
        bk = " ".join(bkey[w1:w2])
        settled_now = n >= 3 and n >= 2 * second
        shown = lambda k: k.replace(NL, "⏎") if k is not None else None
        decided = SETTLED.get((pdf, shown(bk)))
        if decided is None and vis is not None:
            decided = SETTLED.get((pdf, shown(vis)))
        if decided is not None:                           # settled on the scan, by eye
            top = decided.replace("⏎", NL)
            if top not in cands:
                cands[top] = [t for t in top.split(" ") if t]
        elif not settled_now:
            better = by_lines(votes, bk) or by_accent(votes, vis) or by_rule(votes) or by_vocabulary(votes)
            if better is not None:
                top = better
            elif report is not None:
                report.append((pdf, bk, vis, votes.most_common(4),
                               base[:w1].count(NL) + (1 if w1 < len(base) and base[w1] == NL else 0)))
        surf = cands.get(top)
        if surf is None:
            surf = [t for t in top.split(" ") if t]
        surf = [SPELLING.get(t, t) for t in surf]
        src += bline[pos:w1]
        start = bline[w1] if w1 < len(base) else (bline[-1] if base else 0)
        line_ = start
        last = bline[w2 - 1] + (base[w2 - 1] == NL) if w2 > w1 else start   # the base line the window ends on
        for t in surf:
            src.append(line_)
            if t == NL:          # each break moves to the next printed line, within the lines the window covers
                line_ = min(line_ + 1, last)
        out += base[pos:w1] + list(surf)
        pos = w2
    src += bline[pos:]
    out += base[pos:]
    out = curl([SPELLING.get(t, t) for t in out])

    lines, cur, curs, homes = [], [], [], []
    for t, l in zip(out, src):
        if t == NL:
            lines.append(cur)
            homes.append(Counter(curs).most_common(1)[0][0] if curs else l)
            cur, curs = [], []
        else:
            cur.append(t)
            curs.append(l)
    if cur:
        lines.append(cur)
        homes.append(Counter(curs).most_common(1)[0][0])
    return [(l, kept[h] if h < len(kept) else None) for l, h in zip(lines, homes)]


def curl(toks):
    """Make straight quotation marks (from Vision, or a reading settled by eye) curly: an apostrophe between a word
    and s/t/ll…, else opening or closing as the marks before it on the page leave a quotation open or not."""
    out, single, double = [], 0, 0
    for i, t in enumerate(toks):
        prev = out[-1] if out else NL
        nxt = toks[i + 1] if i + 1 < len(toks) else NL
        if t == "'":
            if prev[-1:].isalnum() and nxt in ("s", "t", "d", "ll", "re", "ve", "m"):
                t = "’"
            elif single > 0 and (prev[-1:].isalnum() or prev in ".,;:?!)-—" or nxt in (NL, ",", ".", ";", ":", "-", "—", ")")):
                t = "’"
            else:
                t = "‘"
        elif t == '"':
            t = "”" if double > 0 else "“"
        if t == "‘":
            single += 1
        elif t == "’" and not (prev[-1:].isalnum() and nxt[:1].isalpha() and nxt in ("s", "t", "d", "ll", "re", "ve", "m")):
            single = max(0, single - 1)
        elif t == "“":
            double += 1
        elif t == "”":
            double = max(0, double - 1)
        out.append(t)
    return out


def join(toks):
    """Surface tokens of a line -> text, spaced the way print spaces them."""
    s = ""
    for t in toks:
        if not s:
            s = t
        elif t in ",.;:?!)]’”" or t in "-—" or t[0] in "₀₁₂₃₄₅₆₇₈₉" or s[-1] in "([‘“—" or s.endswith("-") \
                or t == "'" and s[-1].isalnum() \
                or s[-1] in "'’" and len(s) > 1 and s[-2].isalnum() and t in ("s", "t", "d", "ll", "re", "ve", "m"):
            s += t
        else:
            s += " " + t
    return s


def main():
    report, chunks, geometry = [], [], ["pdf\tline\tx0\ty0\tx1\ty1\tsize"]
    for pdf in PAGES:
        ls = page(pdf, report)
        chunks.append(f"<!-- Page {pdf} -->\n\n" + "\n".join(join(t) for t, _ in ls) + "\n\n---\n")
        for i, (_, home) in enumerate(ls):
            if home:
                geometry.append("\t".join(map(str, (pdf, i, *home[1], home[2]))))
    (ROOT / "proofreading" / "reconciled.md").write_text("\n".join(chunks), encoding="utf-8")
    # where each line of reconciled.md was printed: the box and type size (x_size) of the hOCR line it came from
    (ROOT / "proofreading" / "geometry.tsv").write_text("\n".join(geometry) + "\n", encoding="utf-8")
    rows = ["# Passages the vote leaves open", "",
            "Each is decided on the scan and recorded in scripts/settled.py as (PDF page, base reading): chosen reading.", "",
            "| PDF:line | p. | base (Archive OCR of the scan) | Vision | votes |", "|---|---|---|---|---|"]
    for pdf, bk, vis, top, line in report:
        esc = lambda s: (s or "").replace("|", "\\|").replace("\n", "⏎")
        rows.append(f"| {pdf}:{line} | {pdf - OFFSET} | `{esc(bk)}` | `{esc(vis)}` | "
                    + ", ".join(f"`{esc(k)}` {n}" for k, n in top) + " |")
    (ROOT / "proofreading" / "open.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"{len(PAGES)} pages; {len(report)} open passages on {len({r[0] for r in report})} pages")


if __name__ == "__main__":
    main()
