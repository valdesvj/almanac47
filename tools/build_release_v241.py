#!/usr/bin/env python3
"""build_release_v241.py - Almanac 47 v2.4.1: v2.4.0 "Here and Now" with v2.6.0's one ALMA47 for the C47 and the R47.

v2.4.0's C47 ALMA47 (build/v2.4.0/c47/, loaded by hand with READP: no INST47 / DEL47 / folder of v2.5.0 - v2.6.0)
with KEYC (tools/build_release_v260.py one(): XEQ "N08" after the three key reads, KTYP of key code 71 gives the
model, on an R47 the arrows get the C47 codes). The same file runs on both keyboards: no separate R47 build.

  build/v2.4.1/c47_r47/   ALMA47.txt ALMA47.p47 ALMA47_LABELS.txt p47u/ALMA47.p47u
                          MOON47.txt MOON47.p47 p47u/MOON47.p47u (v2.4.0's)

  python3 tools/build_release_v241.py          test: python3 tests/test_v241_keys.py
"""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, 'python')]
import build_release_v230 as V                                                # noqa: E402
import build_release_v260 as R6                                               # noqa: E402

VERSION = '2.4.1'
PREV = os.path.join(ROOT, 'build', 'v2.4.0', 'c47')
OUT = os.path.join(ROOT, 'build', 'v' + VERSION)
ONE = os.path.join(OUT, 'c47_r47')
OLD = 'v2.4.0 "Here and Now"'
NEW = 'v%s "Here and Now"' % VERSION
lines, write, replace = V.lines, V.write, V.replace


def p47u():
    """v2.4.0's C47 ALMA47.p47u with KEYC and its comments, the header for v2.4.1"""
    src = open(os.path.join(PREV, 'p47u', 'ALMA47.p47u'), encoding='utf-8').read()
    src = replace(src, (
        ('@ Version: 2.4.0', '@ Version: 2.4.1'),
        ('@ Tested:  C47 simulator (python/c47sim.py): every view',
         '@ Tested:  one file for the C47 and the R47: KTYP gives the arrow codes (tests/test_v241_keys.py)\n'
         '@ Tested:  C47 simulator (python/c47sim.py): every view'),
        ('@ The other keys as v2.2.0: + menu, up / down arrow one hour, 9 SNAP, 0 on the menu ends.',
         '@ The other keys as v2.2.0: + menu, up / down arrow one hour, 9 SNAP, 0 on the menu ends.\n'
         '@ The arrows are where each keyboard has them: KEY? gives the key\'s place, and the R47 has its arrows one row\n'
         '@ lower (up 61, down 71) than the C47 (51, 61). After each key read KTYP of key code 71 (the shift key on a\n'
         '@ C47, the down arrow on an R47) in KEYC ("N08") turns the R47 arrows into the C47 codes: one file for both.'),
        ), 'p47u')
    return R6.one(src.rstrip('\n').split('\n'), comments=True)


def labels():
    lab = lines(os.path.join(PREV, 'ALMA47_LABELS.txt'))
    head = lab[0].replace(OLD, NEW)
    assert NEW in head, lab[0]
    lab[0], lab[1] = head, '=' * len(head)
    i = [k for k, l in enumerate(lab) if l.startswith('N63      WPLS')]
    assert len(i) == 1, 'ALMA47_LABELS: no N63 line'
    lab.insert(i[0] + 1, 'N08      KEYC    (in WPLS) after each key read: the R47 arrows get the C47 codes (KTYP), the stack kept')
    return lab


def main():
    os.makedirs(os.path.join(ONE, 'p47u'), exist_ok=True)
    alma = R6.one(lines(os.path.join(PREV, 'ALMA47.txt')))
    write(os.path.join(ONE, 'ALMA47.txt'), alma)
    src = p47u()
    assert [R6.step(l) for l in src if l.strip() and not l.startswith('@')] == alma, 'p47u/ALMA47.p47u is not the listing'
    write(os.path.join(ONE, 'p47u', 'ALMA47.p47u'), src)
    write(os.path.join(ONE, 'ALMA47_LABELS.txt'), labels())
    for n in ('MOON47.txt', os.path.join('p47u', 'MOON47.p47u')):
        shutil.copyfile(os.path.join(PREV, n), os.path.join(ONE, n))
    for n in ('ALMA47.txt', 'MOON47.txt'):
        path = os.path.join(ONE, n)
        size = V.p47(path, True) if shutil.which('rejig') else None
        print('  %s: %d steps; .p47 %s' % (os.path.relpath(path, ROOT), len(lines(path)),
                                           '%d bytes' % size if size else '? (no rejig)'))


if __name__ == '__main__':
    main()
