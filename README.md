<p align="center">
  <img src="artwork/cover.jpg" alt="Cover of the Anamnesis Edition: Thirty Years of Psychical Research, by Charles Richet, 1923" width="260">
</p>

<h1 align="center">Thirty Years of Psychical Research</h1>

<p align="center">
  <em>Being a Treatise on Metapsychics, by Charles Richet, translated from the French by Stanley De Brath · The
  Macmillan Company, New York, 1923</em><br>
  An Anamnesis Edition for phones, e-readers and print
</p>

<p align="center">
  <a href="https://github.com/djstout/thirty-years-of-psychical-research/releases/latest/download/Thirty.Years.of.Psychical.Research.epub"><b>Anamnesis Edition EPUB</b></a> ·
  <a href="https://github.com/djstout/thirty-years-of-psychical-research/releases/latest/download/Thirty.Years.of.Psychical.Research.pdf"><b>Anamnesis Edition PDF</b></a> ·
  <a href="https://github.com/djstout/thirty-years-of-psychical-research/releases/latest/download/Thirty.Years.of.Psychical.Research.mobi"><b>Kindle MOBI</b></a><br>
  <a href="https://archive.org/download/b30010135/b30010135.pdf">Original book (PDF)</a> ·
  <a href="https://github.com/djstout/thirty-years-of-psychical-research/releases">All releases</a>
</p>

---

*Thirty Years of Psychical Research* is Charles Richet's *Traité de métapsychique* (1922), the summing-up of a
lifetime's work by the physiologist who won the Nobel Prize in 1913 for discovering anaphylaxis. Richet sets out to
treat the phenomena of mediums and sensitives as a science, which he names metapsychics. He sorts them into
cryptesthesia (knowledge reached by no known sense), telekinesis and ectoplasm. He weighs hundreds of cases and
experiments, many of them his own, from card-guessing, apparitions and premonitions to his sittings with Eusapia
Paladino and Marthe Béraud. He accepts the facts and refuses the spiritist explanation of them. Stanley De Brath's
translation follows the second French edition. This Anamnesis Edition rebuilds it from a scan, so you can read it
comfortably on a phone or e-reader, or print it.

## Downloads

### The Anamnesis Edition

| File | Description |
|---|---|
| [**EPUB**](https://github.com/djstout/thirty-years-of-psychical-research/releases/latest/download/Thirty.Years.of.Psychical.Research.epub) | For a phone, tablet or e-reader: Apple Books, KOReader, Kobo, Moon+ Reader, ReadEra, Thorium and others. This is the edition at its best: the notes pop up, and every page number in the index is a link. |
| [**PDF**](https://github.com/djstout/thirty-years-of-psychical-research/releases/latest/download/Thirty.Years.of.Psychical.Research.pdf) | For a computer, or for printing: 812 pages at 6 × 9 inches, with every link working. |
| [**MOBI**](https://github.com/djstout/thirty-years-of-psychical-research/releases/latest/download/Thirty.Years.of.Psychical.Research.mobi) | For a Kindle: its web browser downloads this file straight to the Kindle (a Kindle's browser will not download an EPUB). It reads like the EPUB, with the same links and notes. |

### The original book

| File | Description |
|---|---|
| [**PDF**](https://archive.org/download/b30010135/b30010135.pdf) | The book as scanned, page by page. Use it to check anything in this edition. |

It comes from the [Internet Archive's copy](https://archive.org/details/b30010135).

## Why this edition

The 1923 translation is the only English version of the book, and it is in the public domain. But it is not on
Project Gutenberg: there are only scans with their raw OCR.

That OCR is hard to read. The book is 646 pages of cases and experiments, with 268 footnotes to the journals of the
Society for Psychical Research and its French, German and Italian counterparts. It quotes French verse and Greek and
works its odds out in fractions and powers, and it has tables of results, figures and photographs. Every one of those
comes out of an OCR garbled or lost.

## What the edition adds

- **Notes that pop up.** All 268 footnotes, linked both ways and numbered through each chapter (the book numbers them
  afresh on each page). Each gives the page it is printed on.
- **The figures and photographs.** All 25 are taken from the scan, the drawings cleaned and the photographs kept in
  their greys, those printed sideways turned upright. Each has a description for screen readers.
- **The Contents, linked.** The printed Contents list every chapter and its sections down to three levels, with their
  pages. Each entry is a link to its heading.
- **The index, linked.** All 3,468 of its page numbers are links to their pages.
- **The Greek, the formulas and the tables**, set by hand from the scan.
- **The italics.** None of the readings keeps them. They were recovered by measuring the slant of every word on the
  scan and checked by eye.
- **The 1923 page numbers.** Each original page is marked, so "go to page" in your reader uses the printed numbers,
  and the index and the Contents match them.
- **A layout that adapts.** Your reader's font, size and day, sepia and dark modes are respected.

## How accurate is it?

No paid OCR was used. The text was read from the scan by six free readings: the Internet Archive's OCR of this copy
and of two other scanned copies printed from the same plates, and Apple Vision's reading of all three. Where they
differ, the reading most of them share was taken, and every place where that did not settle it was checked on the
scan.

- The corrections live in [`scripts/proofreading.py`](scripts/proofreading.py), each checked against the scan:
  misreadings all the readings shared (Greek read as Latin letters, fractions and powers, quotation marks turned the
  wrong way, note marks) and the book's obvious misprints. Those are listed in
  [`proofreading/book-errors.md`](proofreading/book-errors.md) with the words as printed.
- Paragraphs, notes, verse and tables were laid out from the position and size of every printed line.
- The index was voted from the six readings like the text, and every page number checked against the text.

A misreading that all the readings share can still slip through. Before you quote the book, check the scan: every
page is marked.

### Found a mistake?

[Open an issue](https://github.com/djstout/thirty-years-of-psychical-research/issues) with the page number, what the
edition says, and what the scan says. Corrections confirmed against the scan go into the next release.

## Building it yourself

Everything is built from the readings of the scan in `proofreading/readings/` and `original/`, which are never
edited. All corrections live in the scripts and the lists in `proofreading/`, so every change to the text can be
traced.

You'll need Python 3 and Pillow. The PDF needs [WeasyPrint](https://weasyprint.org), and checking needs
[EPUBCheck](https://www.w3.org/publishing/epubcheck/). Remaking the readings of the scan needs macOS (for Apple
Vision), OpenJPEG, and the page images and OCR of the three copies from the Internet Archive (see `scripts/read_scan.py`,
`scripts/read_witnesses.py` and `docs/plan.md`). Their readings and the settled text are already in `proofreading/`, so
the steps from `layout.py` on need none of them.

```sh
python3 scripts/reconcile.py     # the six readings compared and settled
python3 scripts/layout.py        # the text laid out from the settled readings and the line geometry
python3 scripts/notes.py         # the footnotes, tied to their marks
python3 scripts/find_italics.py  # the italics, from the slant of each word
python3 scripts/build_epub.py    # the EPUB, in a few seconds
python3 scripts/check_epub.py    # XML errors, broken links and leftovers
python3 scripts/build_pdf.py     # the PDF (brew install weasyprint)
epubcheck "build/Thirty Years of Psychical Research.epub"   # the official validator (brew install epubcheck)
```

### What's where

```
original/        the scan, its OCR (the Internet Archive's hOCR) and its page numbers
artwork/         the cover, and the figures cut from the scan (scripts/figures.py)
scripts/
  read_scan.py         the Apple Vision reading of every page
  read_witnesses.py    Apple Vision's reading of the two other copies
  reconcile.py         the six readings compared and settled, word by word (settled.py: the places decided by eye)
  proofreading.py      every correction, checked against the scan
  text.py              the settled text with those corrections, which the other scripts read
  layout.py            paragraphs, headings, notes, verse, tables and figures, from the position of each line
  notes.py             ties each footnote to its mark
  read_slant.py        measures how much every word on the scan leans
  find_italics.py      turns that into the italics (italics_mark.py records each check)
  contents.py          the printed Contents, entry by entry
  index_draft.py       the index in column order (index_check.py checks it against the text)
  figures.py           cuts the figures from the scan
  build_epub.py        turns all that into the EPUB
  build_pdf.py         typesets the EPUB as a PDF
  check_epub.py        checks a build and counts known problems
  make_release.py      builds, checks and publishes a GitHub release
  tools/               the Apple Vision helpers the scripts compile
proofreading/    the readings, the settled text, the index, the italics, the book's own mistakes, and the note on
                 the text
docs/            the plan
build/           the EPUB (the PDF is attached to releases instead)
```

## Copyright and sources

**This edition is in the public domain in the United States**, where works published in 1923 entered it in 2019.
Charles Richet died in 1935 and Stanley De Brath in 1937, so it is also in the public domain wherever copyright lasts
seventy years from the death of the author and the translator.

The scan comes from the [Internet Archive](https://archive.org/details/b30010135).
