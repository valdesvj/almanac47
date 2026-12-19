#!/usr/bin/env python3
"""build_release_v260.py - Almanac 47 v2.6.0 "One File": one ALMA47 for the C47 and the R47 keyboards.

KEY? gives a key's place, not its function, and the R47 has its arrows one row lower (build_r47_v230.py):

                C47   R47
    up arrow     51    61          (51 on the R47: XEQ)
    down arrow   61    71          (71 on the C47: the shift key)

No command returns the model, but KTYP does: key code 71 is the shift key on a C47 (type 11) and the down arrow on
an R47 (type 12), whatever the layout (a C47 firmware with KTYP offers only the C47 and DM42 layouts: the R47 ones
were taken out of it in Nov 2025, c43 738c321f1).

One routine does it, KEYC (global label "N08", at the end of the program WPLS, N63): called right after each of the
three key reads (ALMA47's menu, HORZ N04, WPLS N63), on an R47 it takes 10 off the key in R17 when it is 51, 61 or
71 (x = key - 61 with x (x² - 100) = 0): the arrows get the C47 codes (61 -> 51, 71 -> 61) and XEQ 51 becomes 41,
a key ALMA47 does not read (as XEQ on v2.5.0's R47 build). The model stays in its local registers (LocR: a routine
called by XEQ has its own, so no other program could read one of ALMA47's), your stack is kept (STOS / RCLS), and
nothing is stored between runs: the rest of ALMA47 is the C47 code, step for step.

From build/v2.4.0/c47/ALMA47.txt (the source of build_disk47.py) and build/v2.5.0/ (python3 tools/build_release_v250.py
first; the manuals in build/manuals/ for the zips):
  build/v2.6.0/c47_r47/          PROGRAMS/ALMA47/ (INST47 ALMA47 NAVINIT NAVFULL UNI47 MOON47: the one folder the user
                                 copies into PROGRAMS), p47u/, QUICKSTART.txt, ALMA47_LABELS.txt
  build/v2.6.0/dm42/ free42/     v2.5.0's files, the READMEs say v2.6.0
  build/v2.6.0/Almanac47_C47_R47_v2.6.0.zip  Almanac47_DM42_C47firmware_v2.6.0.zip  Almanac47_Free42_DM42_v2.6.0.zip

  python3 tools/build_release_v260.py          test: python3 tests/test_one_keys.py
"""
import os, shutil, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, 'python')]
import build_release_v230 as V                                                # noqa: E402
import build_disk47 as B                                                      # noqa: E402

VERSION = '2.6.0'
NAME = 'One File'
PREV = os.path.join(ROOT, 'build', 'v2.5.0')
SRC = os.path.join(ROOT, 'build', 'v2.4.0', 'c47', 'ALMA47.txt')
OUT = os.path.join(ROOT, 'build', 'v' + VERSION)
MODEL = 'c47_r47'
ONE, DM42, F42 = (os.path.join(OUT, d) for d in (MODEL, 'dm42', 'free42'))
NOTES = 'RELEASE_NOTES_v%s.md' % VERSION
OLD = 'v2.5.0 "Clean Exit"'
NEW = 'v%s "%s"' % (VERSION, NAME)
lines, write, replace = V.lines, V.write, V.replace

# KEYC, put at the end of WPLS (after its REPEAT loop, which only RTN leaves), with its p47u comments
KEYC = [('RTN', 'WPLS never comes here (its loop is left by RTN)'),
        ('LBL "N08"', 'KEYC - R17 the key just read: on an R47 its arrows (one row lower) get the C47 codes'),
        ('LocR 09', 'the model in local registers: nothing stored after the RTN'),
        ('STOS R.00', 'the stack kept (8 levels, R.00-R.07)'),
        ('71', 'key code 71: the shift key on a C47, the down arrow on an R47'),
        ('STO R.08', None),
        ('KTYP R.08', 'its key type: 11 on a C47, 12 on an R47 (no command gives the model; this does)'),
        ('12', None),
        ('X=Y?', None),
        ('IF 02', 'an R47: its keys 51 (XEQ), 61 (up), 71 (down) are 10 less: 41 (no key ALMA47 reads), 51, 61'),
        ('  RCL 17', None),
        ('  61', None),
        ('  -', 'x = the key - 61: -10, 0 or 10 for those three keys, and only for them'),
        ('  ENTER', None),
        ('  x²', None),
        ('  100', None),
        ('  -', None),
        ('  ×', 'x (x² - 100)'),
        ('  X=0?', None),
        ('  IF 03', None),
        ('    10', None),
        ('    STO- 17', 'the C47 code'),
        ('  ENDIF 03', None),
        ('ENDIF 02', None),
        ('RCLS R.00', 'the stack back'),
        ('RTN', None)]
# the three key reads: (the program, the step after which XEQ "N08" goes, its indent in the p47u)
CALLS = [('ALMA47', 'ENDDO 02'), ('N04', 'ELSE 04'), ('N63', 'ENDDO 01')]
CALL_NOTE = 'KEYC: the R47 arrows as the C47 codes'


def step(line):
    return line.split(';')[0].strip()


def one(L, comments=False):
    """the C47 ALMA47 (a listing, or a p47u with comments) -> the one for both keyboards: XEQ "N08" after the three
    key reads, KEYC at the end of WPLS"""
    S = [step(l) if l.strip() and not l.startswith('@') else None for l in L]
    prog, at, end63 = None, {}, None
    for i, s in enumerate(S):
        if s and s.startswith('LBL "'):
            prog = s[5:-1]
        for p, after in CALLS:
            if prog == p and s == after:
                at.setdefault(p, []).append(i)
        if prog == 'N63' and s == 'END':
            end63 = i
    if sorted(at) != sorted(p for p, _ in CALLS) or any(len(v) != 1 for v in at.values()) or end63 is None \
            or S[end63 - 1] != 'UNTIL 01' or any(x and '"N08"' in x for x in S):
        raise SystemExit('build_release_v260: the key reads of the C47 ALMA47 changed (%s), check them again' % at)
    out = []
    for i, l in enumerate(L):
        if i == end63:
            out += [('%-39s ; %s' % (s, c)) if comments and c else (s if comments else s.strip()) for s, c in KEYC]
        out.append(l)
        if any(i in v for v in at.values()):
            ind = l[:len(l) - len(l.lstrip())] if comments else ''
            out.append(('%-39s ; %s' % (ind + 'XEQ "N08"', CALL_NOTE)) if comments else 'XEQ "N08"')
    return out


def p47u():
    """v2.5.0's C47 ALMA47.p47u with the KTYP steps, its header and comments for v2.6.0"""
    src = open(os.path.join(PREV, 'c47', 'p47u', 'ALMA47.p47u'), encoding='utf-8').read()
    src = replace(src, (
        ('@ Version: 2.5.0', '@ Version: 2.6.0'),
        ('@ Tested:  C47 firmware (PC simulator): installed by INST47',
         '@ Tested:  one file for the C47 and the R47: KTYP gives the arrow codes (tests/test_one_keys.py)\n'
         '@ Tested:  C47 firmware (PC simulator): installed by INST47'),
        ('@ The other keys as v2.2.0: + menu, up / down arrow one hour, 9 SNAP, 0 on the menu ends.',
         '@ The other keys as v2.2.0: + menu, up / down arrow one hour, 9 SNAP, 0 on the menu ends.\n'
         '@ The arrows are where each keyboard has them: KEY? gives the key\'s place, and the R47 has its arrows one row\n'
         '@ lower (up 61, down 71) than the C47 (51, 61). At the start KTYP of key code 71 (the shift key on a C47, the\n'
         '@ down arrow on an R47) in KEYC ("N08") turns the R47 arrows into the C47 codes: one file for both.'),
        ), 'p47u')
    L = one(src.rstrip('\n').split('\n'), comments=True)
    d = [i for i, l in enumerate(L) if l.startswith('LBL "DEL47"')]
    assert len(d) == 1, 'p47u: no DEL47'
    return L[:d[0]] + B.commented(B.del47_check(B.FOLDER + '/'))


def title(v, what='(C47 / R47; the DM42n with the C47 firmware)'):
    t = 'Almanac 47 %s - QUICK START %s' % (v, what)
    return t + '\n' + '=' * len(t)


WHATSNEW = ('WHAT IS NEW IN v2.6.0 "One File": one ALMA47 for the C47 and the R47. At its start it finds the\n'
            '  keyboard with KTYP and reads the up / down arrows where that keyboard has them (C47: 51 / 61, R47:\n'
            '  61 / 71). The same screens and results as v2.5.0; no R47 zip any more.\n\n'
            'WHAT WAS NEW IN v2.5.0 "Clean Exit":')


FILES = """THE FILES: one folder, ALMA47, that goes INSIDE the folder PROGRAMS of the calculator's disk.
  1. Connect the calculator to the computer by USB: it shows as a disk, with a folder PROGRAMS.
  2. Copy the folder ALMA47 of this zip into that folder PROGRAMS (open PROGRAMS, then paste).
  3. Check that the disk now has PROGRAMS/ALMA47/ with:
       INST47.p47     the installer: the only program you load yourself
       ALMA47.p47     the 27 programs that stay on the calculator (the menu and every view) and DEL47
       NAVINIT.p47    NAVINIT FAST: the matrices, valid 2026-2030 (a fitted series: smaller and faster)
       NAVFULL.p47    NAVINIT FULL: the matrices, valid 2000-2050 (VSOP87 and Meeus: about twice the memory)
       UNI47.p47      the uninstaller (read by DEL47; it takes no memory until then)
       MOON47.p47     the Moon phase on its own (needs nothing else; load it if you like)
     Not ALMA47 at the top of the disk, and not its files loose in PROGRAMS: INST47 and DEL47 read
     them from PROGRAMS/ALMA47/. The calculator cannot make a folder itself.
  4. Eject the disk on the computer before you unplug the cable.
The zip also holds:
  listings/                   the same programs as text listings (INST47, ALMA47, UNI47, NAVINIT_FAST/_FULL, MOON47)
  ALMA47_LABELS.txt           the labels of ALMA47, and the routines you can call yourself
  p47u/                       the programs as sources with comments (INST47, ALMA47, UNI47, NAVINIT, MOON47);
                              the comments cost no memory. Load the .p47: rejig cannot write READP / DELP yet
  C47_Nav_User_Manual.pdf     the manual: every view, the labels, MOON47
"""


def quickstart(kb):
    q = open(os.path.join(PREV, 'c47', 'QUICKSTART.txt'), encoding='utf-8').read()
    a, b = q.index('THE FILES: copy the folder PROGRAMS'), q.index('The old DM42 with the C47 firmware (64 KiB)')
    q = q[:a] + FILES + q[b:]
    q = replace(q, ((title(OLD), title(NEW)),
                    ('WHAT IS NEW IN v2.5.0 "Clean Exit":', WHATSNEW),
                    ('1. INSTALL  Load PROGRAMS/INST47.p47 (I/O menu, READP), then',
                     '1. INSTALL  Load PROGRAMS/ALMA47/INST47.p47 (I/O menu, READP: open the folder ALMA47 in the\n'
                     '           list of files), then'),
                    ('           ALMA47 already in memory: it says ALMA47 IS IN: XEQ DEL47 and loads nothing.\n',
                     '           ALMA47 already in memory: it says ALMA47 IS IN: XEQ DEL47 and loads nothing.\n'
                     '           NO PROGRAMS/ALMA47 FOLDER: INST47 found no file in PROGRAMS/ALMA47/ and loaded\n'
                     '           nothing. Copy the folder as in THE FILES above and XEQ "INST47" again.\n'),
                    ('MEMORY (program bytes, rejig): ALMA47 about 28.7 KB (with DEL47),',
                     'MEMORY (program bytes, rejig): ALMA47 about %.1f KB (with DEL47),' % (kb / 1000))), 'QUICKSTART')
    return q.replace('_v2.5.0.zip', '_v2.6.0.zip').replace('not part of v2.2 - v2.5.', 'not part of v2.2 - v2.6.')


def labels():
    lab = lines(os.path.join(PREV, 'c47', 'ALMA47_LABELS.txt'))
    head = lab[0].replace(OLD, NEW)
    assert NEW in head, lab[0]
    lab[0], lab[1] = head, '=' * len(head)
    i = [k for k, l in enumerate(lab) if l.startswith('N63      WPLS')]
    assert len(i) == 1, 'ALMA47_LABELS: no N63 line'
    lab.insert(i[0] + 1, 'N08      KEYC    (in WPLS) after each key read: the R47 arrows get the C47 codes (KTYP), the stack kept')
    return lab


def readme(src, dst, note):
    t = open(src, encoding='utf-8').read()
    h = t.split('\n')[0]
    t = t.replace(h + '\n' + '=' * len(h), h.replace(OLD, NEW) + '\n' + '=' * len(h.replace(OLD, NEW)), 1)
    open(dst, 'w', encoding='utf-8').write(V.note(t.replace('_v2.5.0.zip', '_v2.6.0.zip'), note))


def c47_r47():
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, 'ALMA47.txt')
        write(src, one(lines(SRC)))
        B.SRC = {MODEL: src}
        sizes = B.build(OUT, sub=True, check=True)              # c47_r47/PROGRAMS/INST47, PROGRAMS/ALMA47/
        names = B.variables(src, *B.INIT.values())
    app = B.app_dir(ONE, True)                      # everything in PROGRAMS/ALMA47/: INST47 too, and MOON47
    for ext in ('.p47', '.txt'):
        os.replace(os.path.join(ONE, 'PROGRAMS', 'INST47' + ext), os.path.join(app, 'INST47' + ext))
        shutil.copyfile(os.path.join(PREV, 'c47', 'MOON47' + ext), os.path.join(app, 'MOON47' + ext))
    for n in ('MOON47.txt', 'MOON47.p47'):          # v2.6.0 before the one folder had them here
        if os.path.exists(os.path.join(ONE, n)):
            os.remove(os.path.join(ONE, n))
    write(os.path.join(ONE, 'ALMA47_LABELS.txt'), labels())
    os.makedirs(os.path.join(ONE, 'p47u'), exist_ok=True)
    alma = lines(os.path.join(app, 'ALMA47.txt'))
    progs = B.programs(alma) + ['NAVINIT']
    for name, text, listing in (('ALMA47', p47u(), alma),
                                ('INST47', B.inst47_p47u(B.FOLDER + '/', VERSION, check=True), lines(os.path.join(app, 'INST47.txt'))),
                                ('UNI47', B.uni47_p47u(names, progs, VERSION), lines(os.path.join(app, 'UNI47.txt')))):
        assert B.strip_p47u(text) == listing, 'p47u/%s.p47u is not the .p47' % name
        write(os.path.join(ONE, 'p47u', name + '.p47u'), text[:-1] if text[-1] == '' else text)
    write(os.path.join(ONE, 'QUICKSTART.txt'), quickstart(sizes[MODEL]['ALMA47'][1]).rstrip('\n').split('\n'))
    shutil.copyfile(os.path.join(PREV, 'c47', 'p47u', 'MOON47.p47u'), os.path.join(ONE, 'p47u', 'MOON47.p47u'))


def others():
    """dm42/ and free42/: the files of v2.5.0, the READMEs say v2.6.0."""
    for d, names in ((DM42, ('NAVLITTLE.txt', 'NAVLITTLE.p47', 'MOON47.txt', 'MOON47.p47')),
                     (F42, ('NAVFULL.txt', 'NAVFULL.raw', 'NAVLITTLE.txt', 'NAVLITTLE.raw', 'MOON47.txt', 'MOON47.raw'))):
        os.makedirs(d, exist_ok=True)
        for n in names:
            shutil.copyfile(os.path.join(PREV, os.path.basename(d), n), os.path.join(d, n))
    readme(os.path.join(PREV, 'dm42', 'README_DM42.txt'), os.path.join(DM42, 'README_DM42.txt'),
           'v2.6.0 "One File": NAVLITTLE and MOON47 as v2.5.0 (only the C47 / R47 ALMA47 changed: one file for both\n'
           'keyboards).')
    readme(os.path.join(PREV, 'free42', 'README_F42.txt'), os.path.join(F42, 'README_F42.txt'),
           'v2.6.0 "One File": the Free42 programs as v2.5.0 (only the C47 / R47 ALMA47 changed: one file for both\n'
           'keyboards).')


def zips():
    j = os.path.join
    c0, d0, f0, forum = j(ROOT, 'build', 'c47'), V.R.DM42, j(ROOT, 'build', 'free42'), j(ROOT, 'build', 'forum')
    common = [(j(ROOT, n), n) for n in ('LICENSE', 'NOTICE', 'AI_ASSISTANCE.md', NOTES)]
    app = B.app_dir(ONE, True)
    files = {
        'Almanac47_C47_R47_v%s.zip' % VERSION: ('Almanac47_C47_R47', [
            (j(app, n + '.p47'), 'ALMA47/%s.p47' % n) for n in ('INST47', 'ALMA47', 'NAVINIT', 'NAVFULL', 'UNI47', 'MOON47')] +
            [(j(app, n + '.txt'), 'listings/%s.txt' % n) for n in ('INST47', 'ALMA47', 'UNI47', 'MOON47')] +
            [(j(c0, n), 'listings/' + n) for n in ('NAVINIT_FAST.txt', 'NAVINIT_FULL.txt')] +
            [(j(ONE, n), n) for n in ('QUICKSTART.txt', 'ALMA47_LABELS.txt')] +
            [(j(ONE, 'p47u', n + '.p47u'), 'p47u/%s.p47u' % n) for n in ('INST47', 'ALMA47', 'UNI47', 'MOON47')] +
            [(j(forum, n), 'p47u/' + n) for n in ('NAVINIT.p47u', 'NAVINIT_FULL.p47u')] +
            common + [(V.MANUAL, os.path.basename(V.MANUAL))]),
        'Almanac47_DM42_C47firmware_v%s.zip' % VERSION: ('Almanac47_DM42_C47', [
            (j(DM42, n), n) for n in ('NAVLITTLE.p47', 'NAVLITTLE.txt', 'MOON47.p47', 'MOON47.txt', 'README_DM42.txt')] +
            [(j(d0, n), n) for n in ('NAVINIT_LITTLE.p47', 'NAVINIT_LITTLE.txt')] + common +
            [(V.MANUAL, os.path.basename(V.MANUAL))]),
        'Almanac47_Free42_DM42_v%s.zip' % VERSION: ('Almanac47_Free42', [
            (j(F42, n), n) for n in ('NAVFULL.raw', 'NAVFULL.txt', 'NAVLITTLE.raw', 'NAVLITTLE.txt', 'MOON47.raw', 'MOON47.txt',
                                     'README_F42.txt')] +
            [(j(f0, n), n) for n in ('NAVINIT_FULL.raw', 'NAVINIT_FULL.txt', 'NAVINIT_FAST.raw', 'NAVINIT_FAST.txt',
                                     'NAVINIT_LITTLE.raw', 'NAVINIT_LITTLE.txt', 'TBL_1.raw', 'TBL_5.raw',
                                     'NAVFULL_LABELS.txt', 'NAVLITTLE_LABELS.txt')] + common +
            [(V.MANUAL_F42, os.path.basename(V.MANUAL_F42))])}
    for zname, (folder, entries) in files.items():
        z_ = j(OUT, zname)
        with zipfile.ZipFile(z_, 'w', zipfile.ZIP_DEFLATED) as z:
            for src, n in entries:
                z.write(src, '%s/%s' % (folder, n))
        print('  %s: %d files' % (os.path.relpath(z_, ROOT), len(entries)))


def main():
    if not os.path.isdir(PREV):
        raise SystemExit('no %s: python3 tools/build_release_v250.py first' % os.path.relpath(PREV, ROOT))
    c47_r47()
    others()
    if not os.path.exists(V.MANUAL) or not os.path.exists(V.MANUAL_F42) or not os.path.exists(os.path.join(ROOT, NOTES)):
        print('  no zips: the manuals (tools/generators/build_manual.py, build_port_manuals.py) and %s first' % NOTES)
        return
    zips()


if __name__ == '__main__':
    main()
