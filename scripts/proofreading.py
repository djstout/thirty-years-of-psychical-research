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
    (111, 'probable number was 594 °, say 990', 'probable number was 5940/6, say 990'),
    (252, 'tude of (½) 1 °.', 'tude of (1/5)¹⁰.'),
    # the Greek, set by hand from the scan (it was read as Latin letters); Mrs. X.'s errors kept as printed
    (242, '6To \\ r / i6) j. ovç, Mrs. X. writes aro \\ ia / uoôÇ; instead of opi \\ ovS,\nôpiXovÇ; instead of evnapod cp, evnap âcp-instead of pinpov y\npixpov? *',
          'στοληισμούς, Mrs. X. writes στολισμοδς; instead of ὀμιλους,\nδμιλους; instead of ἑυπαροδῳ, ευπαρ δφ; instead of μικρόν,\nμικρόυ;'),
    (242, 'ArareWovros koii ôvovtoç tov r / Xiov\np OKia € Kt8ivarai panpav.', 'Ανατελλοντος και δυοντος του ηλιου\nη οκια εκτειναται μακραν.'),
    (242, 'eKteivarai for énreireTai.', 'εκτειναται for ἐκτείνεται.'),
    (160, 'from Fred •', 'from Fred ...'),
    (200, 'the heart. • • • Give', 'the heart. ... Give'),
    (338, 'at 9. 30,', 'at 9.30,'),
    (94, 'qu’on dit:', 'qu’on dît:'),
    (643, 'âaijuovsç', 'δαιμονες'),
    (192, '(tô) 21-”', '(1/10)²¹.”'),
    (39, 'Gôrres', 'Görres'),
    (248, 'Wiinschelruthe (Shonhuth', 'Wünschelruthe (Shönhuth'),
    (562, 'Zôllner', 'Zöllner'),
    (399, '(½) 7, say', '(1/2)⁷, say'),
    (367, '1 / 52 x ¼,\nsay, 1 / 208.', '1/52 × ¼,\nsay, 1/208.'),
    (398, '1 / 3X1 / 37, or 1 / 111;', '1/3 × 1/37, or 1/111;'),
    # the book's misprints (proofreading/book-errors.md)
    (246, '(Eric Rorn-', '(Eric Korn-'),
    (325, 'The appara-', 'The appari-'),
    (364, 'utiliorquam', 'utilior quam'),
    (95, 'Il se sauva. Moilère,', 'Il se sauva. Molière,'),
    # the Greek, read as Latin letters, set from the scan; the book's slips in it corrected: φυςικα (a final sigma within
    # the word), ἑάβδος and Πεᾶγμα (ε for ρ), σΘένος (a capital theta)
    (24, 'Meta-physics ra cpvÇixa).', 'Meta-physics (μέτα τα φυσικα).'),
    (258, 'éafiôoç\n—a rod', 'ῥάβδος\n= a rod'),
    (258, 'IJeayga', 'Πρᾶγμα'),
    (455, 'oOévos', 'σθένος'),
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
