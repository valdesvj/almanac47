"""words47.py - the words res/PROGRAMS refuses (and a few comments that 2.6.x made untrue) (AGENTS.md of the C47 firmware, section 8), out of the p47u comments.

AGENTS.md refuses some words in prose (merge request text, commit notes, documents), and the verbs a machine cannot
do wherever the calculator, the code or a register is the subject. The p47u files go into the firmware's tree, so
their '@' headers and their comments (after ' ;') are kept free of both. clean(L) replaces the phrases below in the
headers and comments only (a step, such as the text "MER PASS", is never touched), and check(L) lists what is left.

  python3 tools/words47.py FILE.p47u ...      lists the refused words left in each file
"""
import re
import sys

# the verbs a machine cannot do, and the prose words with what AGENTS.md writes instead
REFUSED = re.compile(r'\b(reads|tells|says|knows|thinks|believes|sees|wants|expects|lives|looks for|hold|holds|'
                     r'holding|carries|learns|decides|understands|lies|loop|loops|looping|pass|passes|opener|closer|'
                     r'say|walk|walks|walking|sweep|sweeps|sweeping|simply|just|of course|note that|actually|'
                     r'basically|carry|rest)\b', re.I)

# (old, new), applied in this order; the longer phrases first
PHRASES = [
    # ALMA47
    ('The folder PROGRAMS/ALMA47 holds INST47', 'The folder PROGRAMS/ALMA47 contains INST47'),
    ('DATA holds the cubic tables', 'DATA contains the cubic tables'),
    ('and RCLEL copies the whole matrix it reads.', 'and RCLEL copies the whole matrix to return one element.'),
    ('the key loop: one key a round', 'the key iteration: one key a round'),
    ('KEY? 17 reads the key', 'KEY? 17 takes the key'),
    ('KEY? 43 reads the key', 'KEY? 43 takes the key'),
    ('KEY? reads the key', 'KEY? takes the key'),
    ('then the box (05). Something lives here: flag 47 ...',
     'then the box (05); with flag 47 set (by you) R55 = 20 grains of sand at random places, else none'),
    ('NAV 12: two columns of what lives in 06', 'NAV 12: one grain of the hourglass of 06, two AGRAPH columns'),
    ('the menu item just chosen', 'the menu item chosen'),
    ('the rest of the line from the left edge', 'the remainder of the line from the left edge'),
    ('then the rest of the sky (CALC)', 'then the remainder of the sky (CALC)'),
    ('from the matrix just built', 'from the matrix built before'),
    ('the light-time: R24 passes, each', 'the light-time: R24 rounds, each'),
    ('for the body just read', 'for the body taken last'),
    ('of the planet just computed', 'of the planet computed last'),
    ('loop left only by RTN', 'iteration left only by RTN'),
    ('a second pass when the age', 'a second round when the age'),
    ('every view holds its screen here', 'every view keeps its screen here'),
    ('WPLS never comes here (its loop is left by RTN)', 'WPLS never comes here (its iteration is left by RTN)'),
    ('R17 the key just read', 'R17 the key taken last'),
    ('41 (no key ALMA47 reads)', '41 (no key ALMA47 uses)'),
    ('of the table row just drawn', 'of the table row drawn last'),
    ('reads the uninstaller UNI47 from its folder', 'loads the uninstaller UNI47 from its folder'),
    ('yes: say where the folder goes', 'yes: display where the folder goes'),
    ('(found or just loaded)', '(found, or loaded now)'),
    ('ATEXT wants the bottom of the box', 'ATEXT takes the bottom of the box'),
    ('(it reads PROGRAMS/ALMA47/UNI47.p47)', '(it loads PROGRAMS/ALMA47/UNI47.p47)'),
    ('with IMPORTr (CLD) and reads it with a cubic', 'with IMPORTr (CLD) and evaluates it with a cubic'),
    ('a comment that says what it does', 'a comment on what it does'),
    ('@ hold at most 100 local labels', '@ contain at most 100 local labels'),
    # INST47, UNI47
    ('it does the rest and', 'it does everything else and'),
    ('deletes the program that holds the label', 'deletes the program that contains the label'),
    # MOON47
    ('It asks nothing: it reads the date and time from the clock as UT',
     'It asks nothing: it takes the date and time from the clock as UT'),
    ('the key loop: the page drawn (18), then a key; +/- turns the view (north / south) and draws it again, any other '
     'key ends',
     'the key iteration: the page drawn (18), then a key; 0 turns the view (north / south), +/- the times in UT or '
     'LT, and the page is drawn again; any other key ends'),
    ('the next four phases (UT); +/- north / south, any other key ends',
     'the next four phases (UT); 0 north / south, +/- UT or LT, any other key ends'),
    ('or the lit part (b = R49', 'or the filled part, the shadow since 2.6.0 (b = R49'),
    ('an inner lit part [0, b]', 'an inner filled part [0, b]'),
    ('the lit run out to the terminator', 'the filled run (the shadow) out to the terminator'),
    ('(the outline and the inner lit part, disjoint)', '(the outline and the inner filled part, disjoint)'),
    # NAVINIT
    ('the matrices ALMA47 reads', 'the matrices ALMA47 uses'),
    ("VL's first row holds the period", "VL's first row contains the period"),
]


def _split(line):
    """(the step, the comment) of a p47u line; a header line is all comment"""
    if line.startswith('@'):
        return '', line
    i = line.find(' ;')
    return (line, '') if i < 0 else (line[:i + 2], line[i + 2:])


def clean(L):
    out = []
    for l in L:
        step, note = _split(l)
        for a, b in PHRASES:
            note = note.replace(a, b)
        out.append(step + note)
    return out


def check(L):
    """[(line number, word, line)] of the refused words left in the headers and comments"""
    return [(n, m.group(0), l) for n, l in enumerate(L, 1) for m in REFUSED.finditer(_split(l)[1])]


if __name__ == '__main__':
    bad = 0
    for f in sys.argv[1:]:
        for n, w, l in check(open(f, encoding='utf-8').read().split('\n')):
            print('%s:%d: %s   %s' % (f, n, w, l.strip()[:120]))
            bad += 1
    sys.exit(1 if bad else 0)
