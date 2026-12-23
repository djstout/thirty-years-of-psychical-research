"""Corrections to the reconciled text (proofreading/reconciled.md), each checked on the scan.

PROOFREADING: (PDF page, text as reconciled, text as printed). Each old text must occur exactly once on its page.

These are words every reading got wrong the same way, so the vote could not see them, and the book's obvious
misprints (listed in proofreading/book-errors.md and in the note on the text).
"""

PROOFREADING = [
    (381, 'a ——wren, I don’t care a ——for you', 'a —— wren, I don’t care a —— for you'),
    # decimals of one figure, which numbers() in text.py leaves alone (a figure after a point is most often a note mark)
    (129, 'Temperature 102. 2', 'Temperature 102.2'),
    (149, 'give 3. 5 successes', 'give 3.5 successes'),
    (155, 'get 108. 4 I', 'get 108.4 I'),
    (400, 'was 5. 3, say', 'was 5.3, say'),
    (462, 'was 136. 7 pounds', 'was 136.7 pounds'),
    (261, 'of 456, 776', 'of 456,776'),
    (262, 'of 456, 776', 'of 456,776'),
    (104, '•. that have been', '... that have been'),
    (304, 'noted the time-', 'noted the time—'),
    (516, 'nerience I have seen', 'perience I have seen'),
    # the book's misprints (proofreading/book-errors.md)
    (246, '(Eric Rorn-', '(Eric Korn-'),
    (325, 'The appara-', 'The appari-'),
    (607, 'andozi di nuovo, ando ad applicicarsi', 'andosi di nuovo, ando ad applicarsi'),
    (378, 'Mme. de’ E., a somnam', 'Mme. de’E., a somnam'),
    (378, 'Mme. de’ E., without', 'Mme. de’E., without'),
    # the fractions and powers, which every reading garbled; a fraction is set 1/10 and a power in superior figures
    (77, 'ability of (tV) 10 > which', 'ability of (1/10)¹⁰, which'),
    (77, 'there have been a suc-', 'there have been α suc-'),
    (77, 'and ß failures', 'and β failures'),
    (77, 'The sign! indicates successive multiplication of 1X2X3X.... XS.',
     'The sign ! indicates successive multiplication of 1×2×3× . . . . ×S.'),
    (77, 'p = \\ for the white ball, and g = f for', 'p = 1/6 for the white ball, and q = 5/6 for'),
    (78, 'that is, a = 5, and ß = 7.', 'that is, α = 5, and β = 7.'),
    (78, '(25) °. Cryptesthesia', '(1/25)⁹. Cryptesthesia'),
    (78, 'probability of (^ V) 100 the', 'probability of (1/25)¹⁰⁰ the'),
    (78, 'with (2V) 9 or (A) 100 » and', 'with (1/25)⁹ or (1/25)¹⁰⁰, and'),
    (78, 'with (2V) 3 for', 'with (1/25)³ for'),
    (78, 'was only 15, 000-', 'was only 1/15,000.'),
    (78, 'only 100 ^ 007000, 000, 000-', 'only 1/100,000,000,000,000.'),
    (168, 'out as as. ffôüTûïïü; which', 'out as 1/25,000,000, which'),
    (163, '(tV) 47 * Now', '(1/10)¹⁴⁷. Now'),
    (163, 'ability of (1/10) 147.', 'ability of (1/10)¹⁴⁷.'),
    (167, 'are (2o) 6; that is', 'are (1/40)⁶; that is'),
    (167, 'as (Vo) 6 * Exaggerating', 'as (1/40)⁶. Exaggerating'),
    (167, 'the formula-paqP > (see p. 57 ante)', 'the formula S!/(α! β!) pᵅqᵝ (see p. 57 ante)'),
    (261, 'blackboard ^ 91125,', 'blackboard ³√91125,'),
]
