"""Lay out the settled text: headings, paragraphs, small type, verse and each page's notes.

Every line of proofreading/reconciled.md (with the corrections of scripts/proofreading.py, via scripts/text.py) has the
box and type size of the printed line it came from (proofreading/geometry.tsv, written by scripts/reconcile.py).

The book sets its body at a line pitch of about 62 pixels, its quotations, verse and notes in a smaller type at about
50–55. The readings' type size is noisy (a body line can read anywhere from 43 to 52), so the pitch decides, with the
size only to break ties. So, page by page:

  headings    from STRUCTURE (below): every heading, subtitle, epigraph and signature, each checked on the scan
  notes       the run of small type at the foot of the page, from the first of its lines that begins with a figure
  small       small type within the text: a quotation, or verse (a run whose lines are set in and mostly stop short)
  paragraphs  begin where a line is set in from the left edge (fitted per page: the scan is skewed), or after a line
              that ends a sentence well short of the right edge
  marks       the printer's gathering marks at the foot of a page (B, C2…) are dropped

Some passages the readings could not follow (the numbered verses of the Gita, the list of essays in Appendix XII) are
set by hand from the scan in proofreading/hand.md and stand in for those lines.

Lines are joined into paragraphs; a word broken at a line end is joined, keeping the hyphen only if the book never
prints the word unbroken. A paragraph that runs on from the page before starts with "+ ".

Output: proofreading/text.md (one block to a line, `<!-- Page N -->` between pages):

  # Foreword by the Author                    a piece of the front matter
  ## Chapter I: The Rational and …            a chapter (## Appendix I: … an appendix)
  {subtitle} Creature-Feeling                 the line set under a chapter's title
  {epigraph} text                             an epigraph, one line to a block
  ### 1. The Element of Awefulness            a section heading within a chapter
  text…                                       a paragraph ("+ text…" continues the paragraph before)
  > text…                                     a quotation in small type ("> + " continues one)
  | line                                      a line of verse (consecutive lines are one stanza)
  {verse 7} text                              a numbered verse of the Gita, set with a hanging figure
  {break}                                     a section break (* * *)
  {signature} J. W. H.                        a signature or date line, set to the right
  [n] text…                                   a note at the foot of the page, n its mark as read
  [+] text…                                   the end of a note carried on from the page before
"""
import csv
import re
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import text  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GEOMETRY = ROOT / "proofreading" / "geometry.tsv"
HAND = ROOT / "proofreading" / "hand.md"
OUT = ROOT / "proofreading" / "text.md"



def measure(p):
    """The page's body pitch, and from it: the pitch at or below which a line is in the smaller type; the pitch up to
    which it is if the reading's size is small too, and that size; the space above the notes (wider than any pitch
    within the text); and the space above small type at the foot of a page that marks it as notes even with no figure.
    The book sets its body at a pitch of about 79 pixels throughout, its notes and quotations at about 57."""
    pitch = 79
    return {"small": 68, "tie": 72, "tie_size": 52, "note_gap": 95, "continued_gap": 130}

VERSE_INDENT = 110     # pixels in from the fitted left edge: verse, or a line set like it
SHORT = 190            # pixels short of the right edge: a paragraph's last line
INDENT = 35            # pixels in from the fitted left edge: a paragraph's first line (the indent is about 70)
FIRST, LAST = 11, 646  # the Preface to the last page of the Conclusion
SKIP = {14, 16, 17, 18, 19, 20, 21, 22, 67, 68, 417, 418}   # blank, the Contents (set from scripts/contents.py), half-titles

# The book's structure, each line checked on the scan: (PDF page, first line, how many lines, what they become).
# Headings are set in the text's own wording (it differs here and there from the Contents); a note mark stays a figure.
# The Book titles stood above the first page of Book I and IV (dropped with the running heads) and on the half-titles
# of Books II and III (not read): they are set before the first heading of each.
STRUCTURE = [
    (11, 0, 1, ["# Preface"]),
    (12, 0, 2, []),                                                     # running head: viii PREFACE
    (12, 10, 2, ["## Abstract of Preface to Second French Edition"]),
    (12, 36, 6, []),        # the note on abbreviations at the foot of p. viii, set after the Preface (below)
    (13, 0, 2, []),                                                     # running head: PREFACE ix
    (15, 0, 1, ["> Note.—For the bibliography, which has no pretensions to be complete, the following abbreviations have been adopted: A. S. P. for the Annales des Sciences Psychiques; P. S. P. R. for the Proceedings of the Society for Psychical Research; J. S. P. R. for the Journal of the Society for Psychical Research; and Am. S. P. R. for the Proceedings of the American Society of the same name.", "# Translator’s Note"]),
    (15, 31, 2, ["{signature} Stanley De Brath.", "{signature} Weybridge, July, 1922."]),
    (23, 0, 2, ["# Book I: Concerning Metapsychics in General", "## 1. Definition and Classification"]),
    (26, 19, 1, ["## 2. Is There a Science of Metapsychics?"]),
    (35, 15, 1, ["## 3. Historical Summary"]),
    (35, 28, 1, ["### 1. The Mythical Stage"]),
    (41, 25, 1, ["### 2. The “Magnetic” Stage1"]),
    (45, 0, 1, ["### 3. The Spiritist Stage"]),
    (50, 15, 1, ["### 4. The Scientific Stage"]),
    (58, 8, 1, ["## 4. Mediums"]),
    # the formulas set apart, as text; the book prints the powers of the first and second the wrong way about (α to
    # the power p; 5 to the power ⅙), which p. 147 sets right: proofreading/book-errors.md
    (77, 28, 3, ["{formula} S!/(α! β!) × pᵅqᵝ"]),
    (78, 2, 3, ["{formula} (1×2×3×4×5×6×7×8×9×10×11×12)/((1×2×3×4×5)(1×2×3×4×5×6×7)) × (1/6)⁵ × (5/6)⁷ = about 1/40"]),
    (69, 0, 3, ["# Book II: Subjective Metapsychics", "## Chapter I: On Subjective Metapsychics in General",
                "### 1. The Limits of Psychic and Metapsychic Science"]),
    (75, 11, 1, ["### 2. Chance and Mathematical Probability in Metapsychic Facts"]),
    (79, 29, 1, ["### 3. Concerning Errors of Observation"]),
    (84, 0, 3, ["## Chapter II: On Cryptesthesia (Lucidity) in General", "### 1. Definition and Classification"]),
    (85, 0, 1, ["### 2. Connection of Cryptesthesia with Lucidity and Telepathy"]),
    (89, 30, 2, ["### 3. Phenomena of Normal Psychology Having Only the Semblance of Cryptesthesia"]),
    (102, 25, 1, ["### 4. Classification of the Modes of Cryptesthesia"]),
    (105, 0, 3, ["## Chapter III: Experimental Cryptesthesia", "### 1. Cryptesthesia in Normal Individuals"]),
    (119, 11, 1, ["### 2. Cryptesthesia under Hypnotism and Magnetic Treatment"]),
    (120, 0, 1, ["#### (a) Magnetic Emanations"]),
    (127, 34, 1, ["#### (b) The Development of Cryptesthesia by Hypnotism"]),
    (134, 6, 1, ["### 3. Cryptesthesia under Hypnotism"]),
    (135, 2, 1, ["#### (a) Experiments on Hypnotized Subjects"]),
    (154, 9, 1, ["#### (b) Conclusions"]),
    (156, 3, 2, ["### 4. Cryptesthesia Under Spiritist Conditions", "#### (a) Summary of the Facts"]),
    (167, 39, 1, []),                                                   # the formula's S!, set in the line
    (167, 41, 1, []),                                                   # and its α! β!
    (187, 37, 1, ["#### (b) Investigation with a Hidden Alphabet"]),
    (193, 0, 1, ["#### (c) Cross-Correspondences"]),
    (196, 29, 1, ["### 5. Cryptesthesia Among Sensitives"]),
    (197, 15, 1, ["#### (a) Psychometry, or Pragmatic Cryptesthesia"]),
    (205, 23, 1, ["#### (b) Transfer of Sensibility"]),
    (220, 11, 1, ["#### (c) Crystal Vision"]),
    (223, 29, 1, ["### 6. Conclusions on Experimental Cryptesthesia"]),
    (228, 3, 1, ["### 7. On the Identification of Spiritist Personalities"]),
    (240, 26, 1, ["### 8. Xenoglossis"]),
    (248, 0, 2, ["## Chapter IV: The Divining-Rod"]),
    (248, 8, 1, ["### 1. Historical"]),
    (250, 5, 1, ["### 2. Summary of the Facts"]),
    (255, 26, 1, ["### 3. Concerning Rhabdic Force"]),
    (258, 18, 1, ["### 4. Deductions from the Point of View of Cryptesthesia"]),
    (260, 0, 2, ["## Chapter V: Metapsychism in Animals"]),
    (265, 0, 4, ["## Chapter VI: Sporadic Cryptesthesia", "### A. Monitions1", "#### I. On Monitions in General",
                 "##### 1. Classification and Definition"]),
    (268, 14, 2, ["##### 2. Conditions Necessary that Monitions Should Be Regarded as Such"]),
    (272, 30, 1, ["##### (a) The Hypothesis of Chance Coincidence"]),
    (276, 7, 1, ["##### 3. Conditions Under Which Monitions Occur"]),
    (280, 18, 1, ["##### 4. The Symbolical Form Taken by Monitions"]),
    (285, 22, 1, ["##### 5. Monitions and the Telepathic Hypothesis"]),
    (287, 29, 1, ["##### 6. On the Frequency of Monitions"]),
    (290, 7, 2, ["#### II. On Certain Monitions (Not Collective) Other Than Monitions of Death"]),
    (302, 30, 1, ["#### III. Monitions of Death"]),
    (345, 18, 1, ["##### Conclusions"]),
    (348, 15, 1, ["#### IV. Collective Monitions"]),
    (350, 35, 1, ["##### (a) Collective Monitions, Non-simultaneous and Non-identical"]),
    (354, 22, 1, ["##### (b) Simultaneous and Collective Monitions"]),
    (362, 13, 1, ["##### Conclusions"]),
    (364, 0, 3, ["## Chapter VII: Premonitions", "### 1. On Premonitions in General"]),
    (368, 9, 2, ["### 2. Auto-Premonitions", "#### (a) Of Sickness"]),
    (374, 9, 1, ["#### (b) Auto-Premonitions of Accidental Death"]),
    (376, 6, 1, ["### 3. Premonitions, Properly So-called"]),
    (376, 22, 1, ["#### (a) Premonitions Under Hypnotism"]),
    (381, 15, 1, ["#### (b) Spiritist Premonitions"]),
    (386, 27, 1, ["#### (c) Accidental Premonitions"]),
    (387, 0, 2, ["##### (a) Premonitions of Sickness and Death Due to Natural Causes"]),
    (391, 3, 1, ["##### (b) Premonitions of Accidental Death"]),
    (396, 25, 1, ["##### (c) Premonitions of Sundry Events"]),
    (415, 36, 1, ["### 4. Conclusion"]),
    (419, 0, 2, ["# Book III: Objective Metapsychics", "## Chapter I: On Objective Metapsychics in General"]),
    (421, 0, 2, ["## Chapter II: Movements of Objects—Telekinesis"]),
    (421, 7, 1, ["### (a) Table-Movements"]),
    (425, 35, 1, ["### (b) On Some Cases of Experimental Telekinesis"]),
    (463, 20, 1, ["### (c) Of Noises and Raps"]),
    (468, 17, 1, ["### (d) On Direct Writing"]),
    (474, 0, 3, ["## Chapter III: Ectoplasms (Materializations)", "### (a) On Fraud in Ectoplasmic Experiments"]),
    (512, 17, 1, ["### (b) Leading Ectoplasmic Experiments"]),
    (566, 0, 2, ["## Chapter IV: Levitations"]),
    (572, 0, 3, ["## Chapter V: Bilocations", "### (a) Objective Bilocations"]),
    (579, 12, 1, ["### (b) Monitions of Approach"]),
    (583, 0, 3, ["## Chapter VI: Hauntings", "### 1. On Hauntings in General"]),
    (591, 22, 1, ["### 2. On the Hauntings of Houses (Subjective)"]),
    (598, 18, 1, ["### 3. Telekinesis in Haunted Houses"]),
    (611, 17, 1, ["### 4. Conclusions"]),
    (615, 0, 1, ["# Book IV: Conclusion", "## I"]),
    # the figures, each with its caption as printed (in capitals and small capitals here and there: set in roman); a
    # figure waits for the end of the paragraph it stands in. Lines of the captions and the figures' own lettering go.
    (115, 0, 4, ["{figure 1} Fig. 1.—Three experiments by Mr. Guthrie and Miss Edwards. The drawings on the right are "
                 "the reproductions of Mr. Guthrie’s original designs on the left. Miss Edwards’s eyes were bandaged, but "
                 "she was too far away to see anything even had this not been done."]),
    (146, 2, 1, ["{figure 2} Fig. 2.—Rough sketch made from the description by Alice."]),
    (146, 5, 0, ["{figure 3} Fig. 3.—The clock in Mr. C.’s house as sketched by P. Renouard."]),
    (150, 17, 6, ["{figure 4-5} Figs. 4 and 5.—Representing the sketch of the frame containing the second (Fig. 5). "
                  "Fig. 4 was placed in a thick sealed envelope. Alice saw Fig. 5, though this was not in the envelope, "
                  "but was in the frame itself at M. Héricourt’s house. There were therefore two distinct phases in the "
                  "cryptesthesia."]),
    (151, 15, 2, ["{figure 6-7} Figs. 6 and 7.—Sketch by Ferrari (Fig. 6) and reproduction by Alice (Fig. 7)."]),
    (152, 7, 4, ["{figure 8} Fig. 8.—Drawing (a bunch of grapes) placed in an opaque envelope, the contents of which I am "
                 "ignorant of. Drawing made by Alice. She made five drawings in succession (which I do not give here, "
                 "*brevitatis causa*), each approaching nearer the final result."]),
    (153, 8, 2, ["{figure 9} Fig. 9.—Last drawing given by Alice for the bunch of grapes."]),
    (188, 14, 3, ["{figure 10} Fig. 10.—Arrangements for experiment with a hidden alphabet. E. D. C. are at the tilting "
                  "table with their backs to A. and B., who have the alphabet before them. The bell is so fixed as to ring "
                  "if the table tilts."]),
    (445, 0, 4, ["{figure 11} Figs. 11 and 11a.—Telekinesis by Stanislawa Tomczyk (After Ochorowicz). 1. Raising a pair "
                 "of scissors. 2. Raising a box of matches. The negatives are so sharp that if there were a thread it "
                 "would be visible."]),
    (446, 8, 4, ["{figure 12} Fig. 12.—Telekinesis by Stanislawa Tomczyk (After Schrenck-Notzing). The rising of a ball. "
                 "The fluidic thread, by enlarging (Fig. 13) becomes visible, starting from the nail and showing swellings "
                 "in its path."]),
    (447, 0, 1, ["{figure 13} Fig. 13.—Enlargement of Fig. 12."]),
    (450, 5, 11, ["{figure 14-16} Figs. 14, 15, 16.—Diagrams to Explain the Theory of an Ectoplasmic Cantilever (After "
                  "Crawford). The dotted lines indicate the cantilever. Miss Goligher is supposed to be sitting on the "
                  "chair, which is upon the platform of a weighing machine. The extruded substance acts on the table at P, "
                  "sometimes taking a purchase on the ground, as in Fig. 15, sometimes acting as a cantilever (Fig. 14). "
                  "In Fig. 16, the ectoplasm is represented as it generally occurs, enlarged where it proceeds from the "
                  "medium and where it acts on the table. It is invisible, though it has weight, gives a sensation on "
                  "contact, and can make an imprint on plastic or coloured substances."]),
    (453, 0, 9, ["{figure 17} Fig. 17.—Ectoplasm of Linda Gazzera (After Charles Richet and George de Fontenay). "
                 "Experience of April 19, 1905. De Fontenay at the right, Argentine on the left. I was holding my right "
                 "hand continuously without interruption. The hand which appeared high above behind the curtain was "
                 "released by a fluidic thread from the head of Linda. One could see the nails and all the phalanges. "
                 "Experienced at home in my library."]),
    (514, 8, 2, ["{figure 18} Fig. 18.—Photograph of William Crookes and Katie King (Taken probably in 1872.)"]),
    (522, 0, 2, ["{figure 19} Fig. 19.—Eusapia Paladino. Photograph taken by G. de Fontenay. Eusapia’s two hands were "
                 "held by the experimenters, nevertheless two hands are visible over her head."]),
    (524, 12, 7, ["{figure 20} Fig. 20.—Diagram of the cabinet at the Villa Carmen. A B, the curtains, opening at M, N. "
                  "M, Marthe’s chair; N, that of Aischa. We were before the curtain. X, place of origin of the "
                  "materialization that moved to O."]),
    (527, 3, 4, ["{figure 21} Fig. 21.—Photograph of Bien Boa. Marthe is seen seated. Note the helmet covered with "
                 "drapery, the height of the figure which is in front of Marthe, not apparently supported by lower limbs. "
                 "Her stereoscopic photograph is much better than this one."]),
    (532, 0, 7, ["{figure 22} Fig. 22.—Ectoplasm of Marthe-Eva (After Mme. Bisson and Schrenck-Notzing). Enlargement of "
                 "the negative. On the right the head of Marthe, whose neck and chin are clearly visible. Fluidic extended "
                 "matter that seems to proceed from her hair and neck hangs down like bonnet-ribbons. On the left the "
                 "beginning of a materialized face, still imperfect and covered by a veil. The nostrils are barely found "
                 "(experiment of December 30, 1911)."]),
    (537, 0, 0, ["{figure 23} Fig. 23.—Ectoplasms of Marthe (after my drawings)."]),     # drawn over pp. 517–520
    (540, 0, 2, []),                                                    # the drawings' numbers 16, 15
    (544, 5, 38, []),               # the two columns of notes, set after the paragraph they interrupt (hand.md, 545)
    (553, 5, 2, ["{figure 24} Fig. 24.—Materialization of M. Furtado, with a death’s-head (after Mme. "
                 "Frondoni-Lacombe)."]),
    (629, 8, 6, ["{figure 25} Fig. 25.—Comparison of the authentic signatures of the Syndic Chaumontet and the Curé "
                 "Burnier with those written by Helen Smith. The top and bottom lines are from Helen’s hand. (After "
                 "Flournoy, *loc. cit.*, p. 409.)"]),
] + [(p, i, 1, [f"## {n}"]) for p, i, n in [
    (616, 34, "II"), (617, 27, "III"), (618, 30, "IV"), (619, 28, "V"), (620, 9, "VI"), (621, 26, "VII"), (622, 5, "VIII"),
    (624, 28, "IX"), (625, 21, "X"), (625, 34, "XI"), (634, 34, "XII"), (637, 4, "XIII"), (637, 10, "XIV"), (638, 13, "XV"),
    (639, 4, "XVI"), (643, 23, "XVII"), (644, 6, "XVIII")]]
# Passages set by hand from the scan (proofreading/hand.md): PDF page -> [(first line, line after the last)] replaced
# (None: to the foot of the page; the same first line twice: inserted before it, replacing nothing)
HAND_LINES = {106: [(11, 17)], 107: [(18, 34)], 108: [(0, 19), (44, 57)], 109: [(2, 15)], 110: [(4, 28)],
              111: [(17, 33), (38, 54)], 112: [(4, 58)], 117: [(0, None)], 153: [(12, 26)], 210: [(18, 27)],
              211: [(2, 16)], 214: [(7, 19)], 250: [(24, 39)], 251: [(17, 29)], 256: [(18, 27)],
              278: [(28, 34), (36, 51)], 397: [(33, 41)], 545: [(2, 2)]}
# Pages whose notes the space above them does not show: PDF page -> the beginning of the line the notes begin at.
# Checked on the scan.
NOTES_AT = {40: "ou la stigmatisée", 53: "William Crookes, 1896", 118: "who was right 7 times",
            131: "work of Mrs. Mary Eddy"}
# Note lines that look set in but carry on their paragraph (a wide space in the line): (page, the line's beginning)
NOTE_RUN_ON = [(530, "Les dernières séances")]
# Stanzas the readings run together (the space between them is not kept): (page, the first line's beginning)
STANZA_BEFORE = [(94, "Fatalité, lion"), (95, "Je n’ai pas réussi"), (95, "Après moi vint"), (95, "Il vint dans ce grand"),
                 (95, "Il se sauva"), (95, "Mais que ce soit"), (95, "Tu n’es dompté"), (96, "Rentre dans ton silence")]
# Lines of verse set in further than the rest of their stanza: (page, the line's beginning)
VERSE_SET_IN = [(95, "Et Crésus"), (96, "Mais que l’âme"), (96, "Crocheter l’immense"), (96, "Par dessus l’épaule")]
# Verse set flush left, its turnovers set in: PDF page -> (first line, last line). Checked on the scan.
VERSE_AT = {}
# Body text set beside a figure, so in from the left edge: PDF page -> (first line, last line). Checked on the scan.
BESIDE_FIGURE = {151: (5, 14)}
# Lines that carry on their paragraph though the line above seems to end one, and lines that begin one though their
# indent reads too small: (PDF page, start of the line). Each checked on the scan.
CARRY_ON = [(35, "(1847-1872)")]
NEW_PARAGRAPH = [(29, "4. Five hundred"), (41, "2. Knowledge"), (41, "3. Knowledge"), (41, "4. Knowledge"), (41, "5. Suspension")]
# lines set in like verse that are prose: the turnovers of a numbered list's hanging indent, a line of narrative
# between two poems: (page, the line's beginning)
PROSE_LINES = [(29, "in Rome."), (29, "cupboard."), (29, "of 180 miles"), (35, "(1847-1872)"), (41, "not expressed;"),
               (41, "ability to speak"), (96, "The Shadow of the Tomb")]
GATHERING_MARK = re.compile(r"[A-ZА-Я]{1,2}\s?2?")
MARK = r"(?:[*°®•†‡§¶‘]|\d{1,2})"     # ‘: a superior 1 the readings took for a quotation mark
# note lines whose superior figure the readings took for a quotation mark or dropped: (page, as read) -> as printed
NOTE_MARKS = {
    (133, "“Les phénomènes"): "3Les phénomènes",
    (200, "“Enquête"): "2Enquête",
    (438, "“Those who wish"): "2Those who wish",
    (475, "I will cite"): "1I will cite",
    (562, "“I prefer"): "1I prefer",
    (42, "Mémoire sur la découverte"): "1Mémoire sur la découverte",
    (47, "According to J. Maxwell"): "1According to J. Maxwell",
    (52, "J. Braid"): "1J. Braid",
    (107, "10. Lodge"): "1O. Lodge",
    (126, "* 1 cannot"): "1I cannot",
    (126, "“L’extériorisation"): "2L’extériorisation",
    (135, "H may be"): "1I may be",
    (38, "“There appeared"): "3There appeared",
    (49, "“Livre des esprits"): "2Livre des esprits",
    (92, "“Mme. Noggerath"): "2Mme. Noggerath",
    (129, "“M. Mangin"): "2M. Mangin",
    (410, "“See also the references"): "2See also the references",
    (499, "“Experiments on spiritualism"): "2Experiments on spiritualism",
    (530, "“Grasset"): "3Grasset",
    (559, "“A. S. P., November"): "2A. S. P., November",
    (193, "XP. S. P. R."): "1P. S. P. R.",
    (265, "According to the Latin"): "1According to the Latin",
    (40, "I endeavoured"): "1I endeavoured",
    (89, "I have just received"): "1I have just received",
    (110, "“The bibliography"): "1The bibliography",
    (124, "M. S. P., 1897"): "1A. S. P., 1897",
    (149, "XI do not give"): "1I do not give",
    (161, "“If the original"): "1If the original",
    (182, "Von R. Tischner"): "1Von R. Tischner",
    (196, "“Some recent scripts"): "1Some recent scripts",
    (201, "“La suggestion mentale et l’action"): "1La suggestion mentale et l’action",
    (248, "Important monographs"): "1Important monographs",
    (281, "“C. Richet, Presidential"): "1C. Richet, Presidential",
    (302, "It has been necessary to abridge"): "1It has been necessary to abridge",
    (437, "I have not published"): "1I have not published",
    (482, "XU occultisme"): "1L’occultisme",
    (490, "I claim here"): "1I claim here",
    (504, "“To judge"): "1To judge",
    (512, "” When an experiment"): "1When an experiment",
    (525, "I make a point"): "1I make a point",
    (535, "xThese notes"): "1These notes",
    (596, "“Although such"): "1Although such",
    (643, "In order to make this"): "1In order to make this",
}
NOTE_START = re.compile(rf"^{MARK}(?:\s+(?=\S)|(?=[A-ZÀ-Ý“‘(”’]))")


def geometry():
    g = {}
    with GEOMETRY.open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            g[int(r["pdf"]), int(r["line"])] = (int(r["x0"]), int(r["y0"]), int(r["x1"]), int(r["y1"]), float(r["size"]))
    return g


def hand_pages():
    """{(PDF page, first line): [blocks]} from proofreading/hand.md, each passage under "<!-- Page P:A -->" (lines
    beginning with % are comments; a line's "⏎" is a line break within a note)."""
    if not HAND.exists():
        return {}
    out, cur = {}, None
    for line in HAND.read_text(encoding="utf-8").splitlines():
        m = re.fullmatch(r"<!-- Page (\d+):(\d+) -->", line.strip())
        if m:
            cur = out.setdefault((int(m.group(1)), int(m.group(2))), [])
        elif line.strip() and cur is not None and not line.startswith("%"):
            cur.append(line.replace("⏎", NOTE_LINE))
    return out


def left_edge(rows):
    """The left edge of the text as a line x = a + b*y, fitted to the lines that are not set in."""
    pts = [(y, x) for x, y in rows]
    for _ in range(3):
        if len(pts) < 3:
            break
        ys, xs = zip(*pts)
        my, mx = statistics.mean(ys), statistics.mean(xs)
        vy = sum((y - my) ** 2 for y in ys) or 1
        b = sum((y - my) * (x - mx) for y, x in pts) / vy
        a = mx - b * my
        res = [x - (a + b * y) for y, x in pts]
        keep = [(y, x) for (y, x), r in zip(pts, res) if r < 20]
        if len(keep) == len(pts):
            break
        pts = keep
    ys, xs = zip(*pts) if pts else ((0,), (0,))
    my, mx = statistics.mean(ys), statistics.mean(xs)
    vy = sum((y - my) ** 2 for y in ys) or 1
    b = sum((y - my) * (x - mx) for y, x in pts) / vy
    return lambda y: mx + b * (y - my)


def gaps(rows):
    """For each row, the pitch to the row before and after (None where a row has no box or the boxes are merged).
    A run of merged boxes takes the pitch above and below the run."""
    ys = [x[1] if x else None for _, _, x in rows]
    before = [ys[j] - ys[j - 1] if j and ys[j] is not None and ys[j - 1] is not None and ys[j] > ys[j - 1] else None
              for j in range(len(ys))]
    return before, before[1:] + [None]


def small_flags(rows, m, skip=()):
    """For each row, whether it is set in the smaller type. A line in the smaller type stands closer to its neighbour
    (about 53 pixels against 62); but a short line's box often starts lower than the type (no capital or ascender),
    so one close pitch proves nothing: it takes a run of three such lines, or two that also read small."""
    before, after = gaps(rows)
    cand = [j not in skip and (any(d is not None and d <= m['small'] for d in (b, a))
                               or (b is None and a is None and x is not None and x[4] < m['tie_size']))   # merged boxes
            for j, ((_, _, x), b, a) in enumerate(zip(rows, before, after))]
    flags = [False] * len(rows)
    j = 0
    while j < len(rows):
        if not cand[j]:
            j += 1
            continue
        k = j + 1
        while k < len(rows) and cand[k] and (before[k] is None or before[k] < m['note_gap']):   # a space ends a run
            k += 1
        sizes = [rows[i][2][4] for i in range(j, k) if rows[i][2]]
        inner = [before[i] for i in range(j + 1, k) if before[i] is not None]
        close = not inner or sum(inner) / len(inner) <= m['small']     # pitches that only alternate are noise
        quoted = rows[j][1][:1] in "‘“" and j > 0 and rows[j - 1][1].rstrip().endswith(":")    # an introduced quotation
        if close and (k - j >= 3 or (k - j == 2 and (quoted or all(s < m['tie_size'] for s in sizes)))):
            for i in range(j, k):
                flags[i] = True
        j = k
    return flags


def classify(p, lines, g, taken):
    """{line: (kind, text, geometry, indent, ends)} for a page's lines not in `taken` (headings and hand-set lines,
    laid out elsewhere); kinds: body, small, verse, note. The gathering mark at the page's foot is left out."""
    rows = [(i, l, g.get((p, i))) for i, l in enumerate(lines) if i not in taken and l.strip()]
    while rows and (GATHERING_MARK.fullmatch(rows[-1][1].strip()) or len(rows[-1][1].strip()) <= 4):
        rows.pop()
    m = measure(p)
    boxed = [r[2] for r in rows if r[2]]
    widest = max((x[2] - x[0] for x in boxed), default=0)
    edge = left_edge([(x[0], x[1]) for x in boxed if x[2] - x[0] >= 0.85 * widest] or [(x[0], x[1]) for x in boxed])
    # verse (and lines set like it: a centred attribution): set in well beyond a paragraph's indent
    beside = {j for j, (i, _, x) in enumerate(rows) if p in BESIDE_FIGURE and BESIDE_FIGURE[p][0] <= i <= BESIDE_FIGURE[p][1]}
    verse = {j for j, (i, _, x) in enumerate(rows) if x and x[0] - edge(x[1]) > VERSE_INDENT
             or p in VERSE_AT and VERSE_AT[p][0] <= i <= VERSE_AT[p][1]} - beside
    verse -= {j for j, (i, l, x) in enumerate(rows) if any(p == q and l.strip().startswith(w) for q, w in PROSE_LINES)}
    flags = small_flags(rows, m, verse)
    body = [(x[0], x[1]) for j, ((i, l, x), s) in enumerate(zip(rows, flags)) if x and not s and j not in verse]
    edge = left_edge(body or [(r[2][0], r[2][1]) for r in rows if r[2]])
    widths = sorted(x[2] for j, ((i, l, x), s) in enumerate(zip(rows, flags)) if x and not s and j not in verse)
    right = widths[len(widths) * 3 // 4] if widths else max((r[2][2] for r in rows if r[2]), default=0)
    # the notes: the foot of the page below a space (wider than any pitch within the text), every line of it in the
    # smaller type and at least one beginning a note; lines above its first figure carry on a note from the page before
    before, _ = gaps(rows)
    smallish = [f or j in verse or (x is not None and x[4] < m['tie_size']) or NOTE_START.match(l) is not None
                for j, (f, (_, l, x)) in enumerate(zip(flags, rows))]
    notes_from = len(rows)
    for j in range(len(rows) - 1, -1, -1):
        if not smallish[j]:
            break
        if NOTE_START.match(rows[j][1]) and (before[j] is None or before[j] >= m['note_gap']):
            notes_from = j
        elif before[j] is not None and before[j] >= m['continued_gap'] and (flags[j] or j in verse) and j and \
                rows[j - 1][0] == rows[j][0] - 1 and not rows[j - 1][1].rstrip().endswith(":") and \
                any(NOTE_START.match(rows[k][1]) for k in range(j + 1, len(rows))):     # (after a colon: a quotation)
            notes_from = j
    if p in NOTES_AT:
        notes_from = next(j for j, r in enumerate(rows) if r[1].lstrip().startswith(NOTES_AT[p]))
    for j in range(notes_from, len(rows)):
        flags[j] = True
    out, prev_line, prev_short = {}, "", False
    for j, (i, l, x) in enumerate(rows):
        kind = "note" if j >= notes_from else "verse" if j in verse else "small" if flags[j] else "body"
        ind = (x[0] - edge(x[1])) if x and j not in beside else 0
        short = bool(x) and right - x[2] > SHORT
        ends = short and re.search(r"[.?!:’”)\]]\W*$", l) is not None
        # a line set in after a full line that breaks off mid-sentence is not a new paragraph
        if kind != "note" and prev_line and not prev_short and re.search(r"[A-Za-zà-ž,;-]$", prev_line):
            ind = 0
        prev_line, prev_short = l, short
        out[i] = (kind, l, x, ind, ends)
    return out


def unbroken_words(pages):
    """The words the book prints whole, and the compounds it prints with a hyphen within a line."""
    whole = {w.lower() for x in pages.values() for w in re.findall(r"(?<![-\w’])[A-Za-zÀ-žāēīōū]+(?![-\w’])", x)}
    compounds = {c.lower() for x in pages.values() for c in re.findall(r"[A-Za-zÀ-žāēīōū]+-[A-Za-zÀ-žāēīōū]+", x)}
    return whole, compounds


_DICT = None
SUFFIXES = ("s", "es", "ed", "d", "ing", "ly", "al", "ally", "ness", "ity", "ities", "ism", "ist", "ists", "ion", "ions",
            "ive", "ively", "ies", "ied", "er", "ers", "ment", "ments", "ical", "ically", "ize", "izes", "ized", "ization",
            "able", "ability", "ibility", "ous", "ously")


LOOKUPS = ROOT / "proofreading" / "dictionary.tsv"   # every answer the word list gave, so a build needs no word list
_SEEN = None


def in_dictionary(w):
    """The system's word list, with the common endings. Each answer is kept in proofreading/dictionary.tsv, which
    is all a machine without the word list (the CI) has to go on."""
    global _DICT, _SEEN
    w = w.lower()
    if _SEEN is None:
        _SEEN = {}
        if LOOKUPS.exists():
            for line in LOOKUPS.read_text(encoding="utf-8").splitlines()[1:]:
                k, v = line.split("\t")
                _SEEN[k] = v == "yes"
    if w in _SEEN:
        return _SEEN[w]
    words = Path("/usr/share/dict/words")
    if not words.exists():
        sys.exit(f"{w!r} is not in {LOOKUPS.name}, and there is no word list here: run the scripts on macOS and "
                 "commit what they write")
    if _DICT is None:
        _DICT = {x.strip().lower() for x in open(words, encoding="utf-8")}
    found = False
    for v in {w, w.replace("our", "or"), w.replace("ll", "l")}:      # British spellings
        if v in _DICT or any(v.endswith(x) and (v[:-len(x)] in _DICT or v[:-len(x)] + "e" in _DICT
                                                or v[:-len(x)] + "y" in _DICT) for x in SUFFIXES):
            found = True
            break
    _SEEN[w] = found
    LOOKUPS.write_text("word\tin the word list\n" + "".join(f"{k}\t{'yes' if v else 'no'}\n" for k, v in sorted(_SEEN.items())),
                       encoding="utf-8")
    return found


NOTE_LINE = "\u2028"    # a line break within a note (notes are one line each): before each line of verse in a note
                        # ("| " then the line) and before the prose that follows it


# Words broken at a line end that the dictionary does not know (Latin, German, names), checked on the scan: JOIN
# are one word, KEEP are hyphenated. proofreading/hyphens.md lists every hyphen kept at a line end.
JOIN = {
    # names
    "an-drade", "babbi-combe", "bel-size", "ber-saglieri", "bul-strode", "car-lotta", "cumber-landism", "dalma-cius",
    "derry-gonnelly", "don-nell", "es-pérance", "four-nat", "gal-vani", "garo-falo", "kaigo-doroff", "les-singhall",
    "lincoln-shire", "liv-onia", "mada-lene", "mar-cellinus", "marchan-don", "michel-angelo", "mont-fort", "méri-mée",
    "ol-chowski", "korn-gold", "slàtes-borough", "vet-tellini", "west-minster",
    # French, German, Italian, Latin
    "emana-tionen", "gegen-wart", "heau-tontimoroumenos", "lebensmag-netismus", "lö-sung", "raris-simo", "res-picit",
    "répub-lique", "saducis-mus", "spiritualis-tiche", "tisch-rücken", "uebers-innlichen", "alz-andosi",
    "aufge-fangen", "consi-déré", "dist-inta", "divina-toriæ", "gere-bat", "in-adaequaten", "intel-lectus",
    "mani-festar", "om-nino", "opé-rant", "pau-perem", "psi-chiatria", "scien-tifiche", "sugges-tione",
    "théra-peutiques", "uti-liser",
    # English the book prints whole elsewhere
    "pre-tence", "super-normal",
}
KEEP = set()
KEPT = []
HYPHENS = ROOT / "proofreading" / "hyphens.md"


def join_lines(a, b, words):
    """Join a printed line to the next; a word broken at the line end loses its hyphen unless the book prints it
    with one within a line, or neither the book nor the dictionary has it whole."""
    if not a:
        return b
    if a.endswith("-") and not a.endswith("--"):
        whole, compounds = words
        m1 = re.search(r"([A-Za-zÀ-žāēīōū]+)-$", a)
        m2 = re.match(r"([A-Za-zÀ-žāēīōū]+)", b)
        if m1 and m2:
            w1, w2 = m1.group(1).lower(), m2.group(1).lower()
            if f"{w1}-{w2}" in JOIN or f"{w1}-{w2}" not in compounds and f"{w1}-{w2}" not in KEEP and \
                    (w1 + w2 in whole or in_dictionary(w1 + w2)):
                return a[:-1] + b
            KEPT.append(f"{m1.group(1)}-{m2.group(1)}")
        return a + b
    if a.endswith(("—", "‘", "“")) or b.startswith("—") and not b.startswith("——"):
        return a + b                                     # a dash at either end of a line: "it seems to me / —to"
    return a + " " + b


def split_notes(t):
    """Short notes are set two or three to a line ("2 Suso, … pp. 289 ff. 3 Ibid., p. 291."): split a note where the
    next figure in order follows the end of a sentence."""
    m = re.match(r"\[(\d+)\] ", t)
    if not m:
        return [t]
    n, out = int(m.group(1)), []
    while True:
        nxt = re.search(rf"(?<=[.)’”])\s+{n + 1} (?=[A-Z‘“(])", t)
        if not nxt:
            return out + [t]
        out.append(t[:nxt.start()])
        n += 1
        t = f"[{n}] " + t[nxt.end():]


def main():
    pages = text.load()
    g = geometry()
    words = unbroken_words(pages)
    hand = hand_pages()
    structure = {}
    for p, first, n, blocks in STRUCTURE:
        structure.setdefault(p, []).append((first, n, blocks))
    out = []
    cur = None      # the open block: [kind, text]
    ended = False   # the last body line ended a paragraph short of the right edge

    pending = []    # figures to set after the paragraph that runs on past them

    def flush():
        nonlocal cur
        if cur:
            k, t = cur
            if k == "note":
                out.extend(split_notes(t))
            else:
                out.append({"body": "", "small": "> ", "cont": "+ ", "smallcont": "> + "}[k] + t)
        cur = None

    for p in range(FIRST, LAST + 1):
        if p in SKIP or p not in pages:
            continue
        out.append(f"\n<!-- Page {p} -->\n")
        lines = pages[p].splitlines()
        for (q, read), printed in NOTE_MARKS.items():
            if q == p:
                hit = [j for j, l in enumerate(lines) if l.lstrip().startswith(read)]
                if len(hit) != 1:
                    sys.exit(f"NOTE_MARKS: page {p}: {read!r} begins {len(hit)} lines")
                lines[hit[0]] = lines[hit[0]].replace(read, printed, 1)
        taken, at = set(), {}
        for first, n, blocks in structure.get(p, []):
            taken.update(range(first, first + n))
            at[first] = blocks
        for a, b in HAND_LINES.get(p, []):
            b = len(lines) if b is None else b
            taken.update(range(a, b))
            at.setdefault(a, []).append(f"{{hand {a}}}")
        rows = classify(p, lines, g, taken)
        first_on_page = True
        for i in range(len(lines)):          # in printed order, so a heading falls where it stood
            figures = [b for b in at.get(i, []) if b.startswith("{figure")]
            pending.extend(figures)            # a figure waits for the end of the paragraph it interrupts
            blocks = [b for b in at.get(i, []) if b not in figures]
            if blocks:
                flush()
                out.extend(pending)
                pending.clear()
                ended = False
                for b in blocks:
                    m = re.fullmatch(r"\{hand (\d+)\}", b)
                    if m and not hand.get((p, int(m.group(1)))):
                        sys.exit(f"hand.md has no passage for page {p}, line {m.group(1)}")
                    out.extend(hand[p, int(m.group(1))] if m else [b])
                first_on_page = False
            if i not in rows:
                continue
            kind, l, x, ind, ends = rows[i]
            if re.fullmatch(r"[*\s]+", l):
                flush()
                out.append("{break}")
                continue
            if kind == "note":
                if NOTE_START.match(l) and (ind > 20 or not (cur and cur[0] == "note")):
                    flush()
                    m = NOTE_START.match(l)
                    rest = l[m.end():]
                    rest = {"”": "“", "’": "‘"}.get(rest[:1], rest[:1]) + rest[1:]   # an opening quote read as closing
                    cur = ["note", f"[{m.group(0).strip()}] {rest}"]
                elif cur and cur[0] == "note" and ind > VERSE_INDENT:
                    # verse in a note: each line after a line separator and a bar, as "| " in the text
                    cur[1] = cur[1].rstrip() + NOTE_LINE + "| " + l.strip()
                elif cur and cur[0] == "note" and cur[1].rsplit(NOTE_LINE, 1)[-1].startswith("| "):
                    cur[1] = cur[1].rstrip() + NOTE_LINE + l.strip()        # the prose again after the verse
                elif cur and cur[0] == "note" and ind > 20 and not any(p == q and l.startswith(w) for q, w in NOTE_RUN_ON):
                    cur[1] = cur[1].rstrip() + NOTE_LINE + l.strip()        # a new paragraph within the note
                elif cur and cur[0] == "note":
                    cur[1] = join_lines(cur[1], l, words)
                else:
                    flush()
                    cur = ["note", "[+] " + l]
                continue
            if kind == "verse":
                flush()
                if re.match(r"[a-z]", l) and out and out[-1].startswith("| "):      # a turnover
                    out[-1] += " " + l.strip()
                else:
                    if any(p == q and l.strip().startswith(w) for q, w in STANZA_BEFORE):
                        out.append("|")                                     # a stanza ends
                    em = "\u2003" if any(p == q and l.strip().startswith(w) for q, w in VERSE_SET_IN) else ""
                    out.append("| " + em + l.strip())
                first_on_page = False
                continue
            # a line beginning in lower case carries on its paragraph, whatever its box says
            starts = (ind > INDENT or ended or any(p == q and l.startswith(w) for q, w in NEW_PARAGRAPH)) and \
                not re.match(r"[a-z]", l) and not any(p == q and l.startswith(w) for q, w in CARRY_ON)
            ended = ends
            block = "small" if kind == "small" else "body"
            if cur and cur[0] != "note" and re.match(r"[a-z]", l):     # a lower-case line carries on the open block
                block = "small" if cur[0] in ("small", "smallcont") else "body"
            if cur and cur[0] in ("body", "cont") and block == "body" and not starts:
                cur[1] = join_lines(cur[1], l, words)
            elif cur and cur[0] in ("small", "smallcont") and block == "small" and not starts:
                cur[1] = join_lines(cur[1], l, words)
            else:
                prev = next((o for o in reversed(out) if o.strip() and "<!--" not in o and not re.match(r"\[\S+\] ", o)), "")
                cont = first_on_page and not starts and prev and not prev.startswith(("#", "{", "|"))
                flush()
                if not cont:
                    out.extend(pending)
                    pending.clear()
                if block == "body":
                    cur = ["cont" if cont else "body", l]
                else:
                    cur = ["smallcont" if cont else "small", l]
            first_on_page = False
        flush()
    flush()
    out.extend(pending)
    OUT.write_text("\n".join(out).lstrip() + "\n", encoding="utf-8")
    HYPHENS.write_text("# Hyphens kept at a line end\n\nBy scripts/layout.py: check each on the scan; a word to join goes in "
                       "JOIN.\n\n" + "".join(f"- {w}\n" for w in sorted(set(KEPT))), encoding="utf-8")
    print(OUT.relative_to(ROOT), sum(1 for o in out if o and not o.startswith(("<!--", "\n"))), "blocks")


if __name__ == "__main__":
    main()
