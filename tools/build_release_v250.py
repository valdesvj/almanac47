#!/usr/bin/env python3
"""build_release_v250.py - Almanac 47 v2.5.0 "One End": v2.4.0 with ALMA47 (C47 / R47) as ONE program

  ALMA47   one END (tools/build_next.py one()): the old inner ENDs are RTNs (none after an RTN), the local labels
           renumbered for the one program, every global label kept with its name (ALMA47, N01 ... N98: XEQ "N15" as
           before; a routine called from the keyboard still stops at its RTN). Deleting ALMA47 (GTO "ALMA47", DELP)
           deletes all its labels. The same screens and registers as v2.4.0; about 45 % more CPU (each RTN and each
           jump to a global label walks the steps from the program's start: tests/test_v250.py --fw).
  the rest the files of v2.4.0 (build/v2.4.0/): MOON47, NAVLITTLE (the old DM42: at most 10 IF a program, it stays
           12 programs), Free42; their READMEs and p47u headers say v2.5.0.

  build/v2.5.0/c47/  dm42/  free42/  r47/   and, with rejig and the manuals (tools/generators/build_manual.py,
  build_port_manuals.py -> build/manuals/), the four zips Almanac47_C47_R47_v2.5.0.zip,
  Almanac47_DM42_C47firmware_v2.5.0.zip, Almanac47_Free42_DM42_v2.5.0.zip, Almanac47_R47_v2.5.0.zip (not in git)

  python3 tools/build_release_v250.py
"""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, 'python')]
import build_release_v230 as V                                                # noqa: E402
import build_release_v240 as V4                                               # noqa: E402
import build_release_c47 as R                                                 # noqa: E402
import build_r47_v230 as R4                                                   # noqa: E402
import build_next as NX                                                       # noqa: E402

VERSION = '2.5.0'
NAME = 'One End'
PREV = os.path.join(ROOT, 'build', 'v2.4.0')
OUT = os.path.join(ROOT, 'build', 'v' + VERSION)
C47, DM42, F42, R47 = (os.path.join(OUT, d) for d in ('c47', 'dm42', 'free42', 'r47'))
NOTES = 'RELEASE_NOTES_v%s.md' % VERSION
OLD = 'v2.4.0 "Here and Now"'
NEW = 'v%s "%s"' % (VERSION, NAME)
# the zips of v2.3.0 / v2.4.0 write with these
V.VERSION, V.NAME, V.PREV, V.OUT, V.C47, V.DM42, V.F42, V.NOTES = VERSION, NAME, PREV, OUT, C47, DM42, F42, NOTES
V4.VERSION, V4.OUT, V4.C47, V4.R47, V4.NOTES = VERSION, OUT, C47, R47, NOTES

lines, write, replace = V.lines, V.write, V.replace

WHATSNEW = ('WHAT IS NEW IN v2.5.0 "One End": ALMA47 is ONE program (one END). Its routines keep their global\n'
            '  labels N01 ... (XEQ "N15" as before) and each still ends with RTN: called from the keyboard it stops\n'
            '  there. GTO "ALMA47", DELP deletes ALMA47 and every one of its labels at once. The screens and results\n'
            '  are those of v2.4.0; it takes about 45 % more CPU time (each RTN walks from the program\'s start).\n'
            '  Updating from v2.4.0: delete the old ALMA47 first, it is 27 programs (ALMA47 and each N-program:\n'
            '  GTO "N01", DELP ...; or CLPALL if you keep no other program). The matrices of NAVINIT stay.\n\n'
            'WHAT WAS NEW IN v2.4.0 "Here and Now":')

ONE = ['ALMA47 is ONE program (one END): ALMA47 is its name, and its routines start with a numbered global label',
       'N01, N02 ... (the names do not clash with yours). GTO "ALMA47", DELP deletes the program and all of these',
       'labels with it. The numbers are the ones of earlier versions: a missing number belongs to a routine that is',
       'gone. Inside, the routines use local labels 00-99, A, B (the comments of ALMA47.p47u say what each one does',
       'and, where it changed, its number in the 27 programs of v2.4.0). Each routine ends with RTN.']


def c47():
    NX.main()                                                       # build/dev/next/: ALMA47 (one program), MOON47
    A = NX.listing()
    assert A == lines(os.path.join(NX.OUT, 'ALMA47.txt')) and A.count('END') == 1, 'build/dev/next/ALMA47.txt'
    write(os.path.join(C47, 'ALMA47.txt'), A)
    write(os.path.join(C47, 'MOON47.txt'), lines(os.path.join(NX.OUT, 'MOON47.txt')))
    lab = R.labels_file(['LBL "NAV"'] + A[1:])
    lab[0] = lab[0].replace('v%s "%s"' % (R.VERSION, R.NAME), NEW)
    assert lab[2].startswith('ALMA47 is 26 programs') and lab[5].endswith('each one does).'), lab[2:6]
    lab[2:6] = ONE
    write(os.path.join(C47, 'ALMA47_LABELS.txt'), lab)
    os.makedirs(os.path.join(C47, 'p47u'), exist_ok=True)
    for name in ('ALMA47', 'MOON47'):
        shutil.copyfile(os.path.join(NX.OUT, name + '.p47u'), os.path.join(C47, 'p47u', name + '.p47u'))


def title(v, what='(C47 / R47; the DM42n with the C47 firmware)'):
    t = 'Almanac 47 %s - QUICK START %s' % (v, what)
    return t + '\n' + '=' * len(t)


def underline(t):
    return t + '\n' + '=' * len(t)


def quickstart(path):
    q = open(path, encoding='utf-8').read()
    q = replace(q, (
        (title(OLD), title(NEW)),
        ('ALMA47.p47        the programs that stay on the calculator: the menu and every view',
         'ALMA47.p47        the program that stays on the calculator: the menu and every view (ONE\n'
         '                    program: GTO "ALMA47", DELP deletes it with all its labels)'),
        ('WHAT IS NEW IN v2.4.0 "Here and Now":', WHATSNEW)), 'QUICKSTART')
    q = q.replace('_v2.4.0.zip', '_v2.5.0.zip').replace('not part of v2.2 - v2.4.', 'not part of v2.2 - v2.5.')
    return q.rstrip('\n').split('\n')


def readme(src, dst, note):
    t = open(src, encoding='utf-8').read()
    t = V.note(t.replace(OLD, NEW).replace('_v2.4.0.zip', '_v2.5.0.zip'), note)
    open(dst, 'w', encoding='utf-8').write(t)


def others():
    """dm42/ and free42/: the files of v2.4.0, the READMEs say v2.5.0."""
    for d, names in ((DM42, ('NAVLITTLE.txt', 'MOON47.txt')),
                     (F42, ('NAVFULL.txt', 'NAVFULL.raw', 'NAVLITTLE.txt', 'NAVLITTLE.raw', 'MOON47.txt', 'MOON47.raw'))):
        os.makedirs(d, exist_ok=True)
        for n in names:
            shutil.copyfile(os.path.join(PREV, os.path.basename(d), n), os.path.join(d, n))
    readme(os.path.join(PREV, 'dm42', 'README_DM42.txt'), os.path.join(DM42, 'README_DM42.txt'),
           'v2.5.0 "One End": NAVLITTLE and MOON47 as v2.4.0 (on the C47 / R47 ALMA47 is now one program; NAVLITTLE stays\n'
           '12 programs: the old DM42 takes at most 10 IF, 10 DO and 10 REPEAT in a program).')
    readme(os.path.join(PREV, 'free42', 'README_F42.txt'), os.path.join(F42, 'README_F42.txt'),
           'v2.5.0 "One End": the Free42 programs as v2.4.0 (only the C47 / R47 ALMA47 changed: it is one program now).')


def r47():
    """The R47 keyboard build of c47/ (the arrows one row lower), as v2.4.0's."""
    alma = R4.r47(lines(os.path.join(C47, 'ALMA47.txt')))
    write(os.path.join(R47, 'ALMA47.txt'), alma)
    src = R4.r47(lines(os.path.join(C47, 'p47u', 'ALMA47.p47u')))
    src = [l.replace('@ Tested:  C47 simulator', '@ Tested:  R47 keyboard (up 61, down 71); C47 simulator', 1)
           if l.startswith('@ Tested:  C47 simulator') else l for l in src]
    write(os.path.join(R47, 'p47u', 'ALMA47.p47u'), src)
    assert [R4.step(l) for l in src if l.strip() and not l.startswith('@')] == alma, 'p47u = the listing'
    t = open(os.path.join(PREV, 'r47', 'README_R47.txt'), encoding='utf-8').read()
    head = t.split('\n')[0]
    t = t.replace(head + '\n' + '=' * len(head), head.replace(OLD, NEW) + '\n' + '=' * len(head.replace(OLD, NEW)), 1)
    assert NEW in t, 'README_R47 title'
    t = t.replace('_v2.4.0.zip', '_v2.5.0.zip')
    open(os.path.join(R47, 'README_R47.txt'), 'w', encoding='utf-8').write(t)
    q = open(os.path.join(C47, 'QUICKSTART.txt'), encoding='utf-8').read()
    head = title(NEW) + '\n'
    assert q.count(head) == 1, 'the title of c47/QUICKSTART.txt'
    q = q.replace(head, underline('Almanac 47 %s - QUICK START, R47 KEYBOARD' % NEW) + '\n\n'
                        'THIS FOLDER: ALMA47 with the up / down arrows of the R47 keyboard (README_R47.txt). For the C47 and\n'
                        'the DM42n with the C47 firmware: Almanac47_C47_R47_v2.5.0.zip.\n')
    write(os.path.join(R47, 'QUICKSTART.txt'), q.rstrip('\n').split('\n'))
    print('  build/v2.5.0/r47/ALMA47.txt: %d steps, %d changed from the C47 one'
          % (len(alma), sum(a != b for a, b in zip(alma, lines(os.path.join(C47, 'ALMA47.txt'))))))


def main():
    c47()
    write(os.path.join(C47, 'QUICKSTART.txt'), quickstart(os.path.join(PREV, 'c47', 'QUICKSTART.txt')))
    others()
    r47()
    rejig = shutil.which('rejig')
    for d, names, validate in ((C47, ('ALMA47', 'MOON47'), True), (R47, ('ALMA47',), True),
                               (os.path.join(ROOT, 'build', 'c47'), ('NAVINIT_FAST', 'NAVINIT_FULL'), True),
                               (DM42, ('NAVLITTLE', 'MOON47'), False), (V.R.DM42, ('NAVINIT_LITTLE',), False)):
        for name in names:
            path = os.path.join(d, name + '.txt')
            size = V.p47(path, validate) if rejig else None
            print('  %s: %d steps; .p47 %s' % (os.path.relpath(path, ROOT), len(lines(path)),
                                               '%d bytes' % size if size else '? (no rejig)'))
    if not rejig or not os.path.exists(V.MANUAL) or not os.path.exists(V.MANUAL_F42) or not os.path.exists(
            os.path.join(ROOT, NOTES)):
        print('  no zips: rejig, the manuals (tools/generators/build_manual.py, build_port_manuals.py) and %s first' % NOTES)
        return
    V.zips()
    V4.r47_zip()


if __name__ == '__main__':
    main()
