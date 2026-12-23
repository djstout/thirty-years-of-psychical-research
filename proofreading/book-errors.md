# Misprints in the 1923 edition

Each checked on the scan. "Corrected" ones are obvious typos fixed in this edition and listed in the note on the text:
those in the text by scripts/proofreading.py, those in the index in proofreading/index.md. The others are left as
printed.

| PDF | p. | printed | edition | where |
|---|---|---|---|---|
| 24 | 4 | φυςικα | φυσικα (corrected) | Book I, 1: Aristotle's title; a final sigma within the word |
| 77 | 57 | α^p β^q | pᵅqᵝ (corrected) | Book II, Chapter I, 2: the formula for compounded probabilities, its powers and bases changed places; p. 147 prints it right |
| 78 | 58 | × (5)^⅙ × (7)^⅚ | × (1/6)⁵ × (5/6)⁷ (corrected) | Book II, Chapter I, 2: five white balls at 1/6 and seven black at 5/6, as the text sets them out |
| 95 | 75 | Moilère | Molière (corrected) | Book II, Chapter II: Victor Hugo's verse |
| 163 | 143 | (1/10¹)⁴⁷ | (1/10)¹⁴⁷ (corrected) | Book II, Chapter III: Hyslop's figure, printed right a few lines on |
| 246 | 226 | Rorngold | Korngold (corrected) | Book II, Chapter III: Eric Korngold |
| 258 | 238 | ἑάβδος | ῥάβδος (corrected) | Book II, Chapter IV: ε for ρ |
| 258 | 238 | Πεᾶγμα | Πρᾶγμα (corrected) | Book II, Chapter IV: ε for ρ |
| 325 | 305 | apparation | apparition (corrected) | Book II, Chapter VI |
| 364 | 344 | utiliorquam | utilior quam (corrected) | Book II, Chapter VII: Cicero, two words set as one |
| 455 | 435 | σΘένος | σθένος (corrected) | Book III, Chapter II: a capital theta within the word |
| 607 | 587 | alzandozi … applicicarsi | alzandosi … applicarsi (corrected) | Book III, Chapter VI: the Italian of a quotation |
| 650 | 630 | Boch, 290 | Bloch, 290 (corrected) | index: the text has Mme. Bloch on p. 290 |
| 652 | 632 | Commar, Dr. | Comar, Dr. (corrected) | index: the text has Dr. Comar |
| 655 | 635 | Fielding, E. | Feilding, E. (corrected) | index: the text has Feilding throughout |
| 655 | 635 | Gargain | Gargam (corrected) | index: the text has Gargam |
| 657 | 637 | Hurley, B. | Hurly, B. (corrected) | index: the text has Bertha Hurly |
| 658 | 638 | Keisewetter, C. | Kiesewetter, C. (corrected) | index |
| 658 | 638 | Klapke, Dr. | Klapka, Dr. (corrected) | index |
| 662 | 642 | Radcliffe Hall | Radclyffe Hall (corrected) | index |
| 663 | 643 | Rorngold, E. | Korngold, E. (corrected) | index: as in the text, p. 226 |
| 663 | 643 | Schotelius | Schottelius (corrected) | index |
| 664 | 644 | Spear, M. and Mme. | Speer, M. and Mme. (corrected) | index: the text has Speer throughout |
| 665 | 645 | Thomson, Mme. | Thompson, Mme. (corrected) | index: the text has Mrs. Thompson on every page cited |
| 666 | 646 | Wenaud | Wenand (corrected) | index |
| 666 | 646 | Yourgevitch | Yourjevitch (corrected) | index |

A corrected index entry is set in its alphabetical place under the right spelling.

Left as printed: *insondale* and *J’éffeuillerais* in Hélène Smith’s verse, which are hers; the Greek of
Mrs. X. on p. 222, whose errors are the point of the passage, *οκια* among them; *Pineau* in the index (pp. 336-337
have *Pénaud*: not a plain misprint, so not changed); *Marston, W., 364* printed twice in the index.

The index's own page references are kept as printed: some cite a page next to the one where the heading's word stands,
or a page where the matter is treated without it (scripts/index_check.py lists them).

The other entries in scripts/proofreading.py and scripts/settled.py restore what is printed where every reading of the
scan went wrong (Greek read as Latin letters, fractions and powers, quotation marks turned the wrong way, note marks);
they do not change the book.
