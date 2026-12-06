#!/usr/bin/env python3
"""build_release_v250.py - Almanac 47 v2.5.0 "Clean Exit": ALMA47 (C47 / R47) installed and removed by programs

  ALMA47   the 27 programs of v2.4.0 with their ENDs (the fast layout) and DEL47, in PROGRAMS/ALMA47/ with NAVINIT
           (FAST), NAVFULL (FULL) and the uninstaller UNI47; PROGRAMS/INST47.p47 is the one program loaded by hand
           (tools/build_disk47.py: XEQ "INST47" / "INST47F" runs NAVINIT, deletes it, loads ALMA47, deletes itself;
           XEQ "DEL47" reads UNI47, which deletes every program and variable of ALMA47). Needs READP and DELP in a
           program: the C47 firmware master of 29 Nov 2026 (9a3487fe4) or later.
  the rest the files of v2.4.0 (build/v2.4.0/): MOON47, NAVLITTLE (old DM42), Free42; their READMEs say v2.5.0.

  build/v2.5.0/c47/  r47/   PROGRAMS/ as it goes onto the calculator (the .txt listings beside the .p47), MOON47.txt,
                            ALMA47_LABELS.txt, QUICKSTART.txt, p47u/; r47/ README_R47.txt
  build/v2.5.0/dm42/  free42/
  and, with rejig and the manuals (tools/generators/build_manual.py, build_port_manuals.py -> build/manuals/), the zips
  Almanac47_C47_R47_v2.5.0.zip, Almanac47_R47_v2.5.0.zip, Almanac47_DM42_C47firmware_v2.5.0.zip,
  Almanac47_Free42_DM42_v2.5.0.zip (not in git)

  python3 tools/build_release_v250.py
"""
import os, shutil, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, 'python')]
import build_release_v230 as V                                                # noqa: E402
import build_disk47 as B                                                      # noqa: E402

VERSION = '2.5.0'
NAME = 'Clean Exit'
PREV = os.path.join(ROOT, 'build', 'v2.4.0')
OUT = os.path.join(ROOT, 'build', 'v' + VERSION)
C47, DM42, F42, R47 = (os.path.join(OUT, d) for d in ('c47', 'dm42', 'free42', 'r47'))
NOTES = 'RELEASE_NOTES_v%s.md' % VERSION
OLD = 'v2.4.0 "Here and Now"'
NEW = 'v%s "%s"' % (VERSION, NAME)
lines, write, replace = V.lines, V.write, V.replace

FILES = """THE FILES: copy the folder PROGRAMS of this zip onto the calculator's disk (USB), as it is
  PROGRAMS/INST47.p47         the installer: the only program you load yourself
  PROGRAMS/ALMA47/            the folder of ALMA47 (INST47 and DEL47 read it; keep it there):
    ALMA47.p47                the 27 programs that stay on the calculator (the menu and every view) and DEL47
    NAVINIT.p47               NAVINIT FAST: the matrices, valid 2026-2030 (a fitted series: smaller and faster)
    NAVFULL.p47               NAVINIT FULL: the matrices, valid 2000-2050 (VSOP87 and Meeus: about twice the memory)
    UNI47.p47                 the uninstaller (read by DEL47; it takes no memory until then)
  PROGRAMS/MOON47.p47         the Moon phase on its own (needs nothing else)
  listings/                   the same programs as text listings (INST47, ALMA47, UNI47, NAVINIT_FAST/_FULL, MOON47)
  ALMA47_LABELS.txt           the labels of ALMA47, and the routines you can call yourself
  p47u/                       the programs as sources with comments (INST47, ALMA47, UNI47, NAVINIT, MOON47);
                              the comments cost no memory. Load the .p47: rejig cannot write READP / DELP yet
  C47_Nav_User_Manual.pdf     the manual: every view, the labels, MOON47"""

STEPS = """1. INSTALL  Load PROGRAMS/INST47.p47 (I/O menu, READP), then
             XEQ "INST47"    (NAVINIT FAST, 2026-2030)   or   XEQ "INST47F"   (NAVINIT FULL, 2000-2050)
           It loads NAVINIT from PROGRAMS/ALMA47/, runs it (it takes a while: it builds the matrices),
           deletes it, loads ALMA47 and deletes itself. It ends with ALMA47 READY: XEQ ALMA47.
           ALMA47 already in memory: it says ALMA47 IS IN: XEQ DEL47 and loads nothing.
2. REMOVE   XEQ "DEL47": it reads PROGRAMS/ALMA47/UNI47.p47, which deletes the programs of ALMA47 (and a
           NAVINIT left in memory) and every variable they use (the matrices, TZ, TZLT, DATE, UTC, LAT, LON
           ...), then itself: ALMA47 DELETED. Your programs, numbered registers and flags are not touched.
           Do not use CLPALL: it deletes your programs too.
           FROM v2.4.0 (27 programs, no DEL47): load PROGRAMS/ALMA47/UNI47.p47 by hand and XEQ "UNI47" (it
           removes the old programs too: they have the same labels), then install.
           FIRMWARE: INST47 and DEL47 need READP and DELP in a program, the C47 / R47 firmware of 29 Nov 2026
           or later. On an older firmware load PROGRAMS/ALMA47/ALMA47.p47 and NAVINIT.p47 by hand as in
           v2.4.0: XEQ "NAVINIT", then GTO "NAVINIT", DELP."""

WHATSNEW = ('WHAT IS NEW IN v2.5.0 "Clean Exit": installed and removed by programs. INST47 builds the\n'
            '  matrices, loads ALMA47 and goes away; DEL47 removes every program and variable of ALMA47 and\n'
            '  leaves nothing behind. All the files of ALMA47 sit in one folder, PROGRAMS/ALMA47/. ALMA47 is\n'
            '  the 27 programs of v2.4.0 with their ENDs (the fast layout): the same screens and results.\n\n'
            'WHAT WAS NEW IN v2.4.0 "Here and Now":')


def title(v, what='(C47 / R47; the DM42n with the C47 firmware)'):
    t = 'Almanac 47 %s - QUICK START %s' % (v, what)
    return t + '\n' + '=' * len(t)


def quickstart():
    q = open(os.path.join(PREV, 'c47', 'QUICKSTART.txt'), encoding='utf-8').read()
    a = q.index('THE FILES (.p47 ready to load')
    b = q.index('The old DM42 with the C47 firmware (64 KiB)')
    q = q[:a] + FILES + '\n' + q[b:]
    a = q.index('1. LOAD   ALMA47.p47')
    b = q.index('4. RUN    XEQ "ALMA47"')
    q = q[:a] + STEPS + '\n' + \
        q[b:].replace('4. RUN    XEQ "ALMA47"', '3. RUN    XEQ "ALMA47"', 1)
    q = replace(q, ((title(OLD), title(NEW)),
                    ('WHAT IS NEW IN v2.4.0 "Here and Now":', WHATSNEW),
                    ('(5 Oct 2026) or later. On the older public firmware',
                     '(5 Oct 2026) or later; INST47 and DEL47 need the firmware of 29 Nov 2026 or later (READP and\n'
                     'DELP in a program). On the older public firmware'),
                    ('MEMORY (program bytes, rejig): ALMA47 about 27.6 KB,',
                     'MEMORY (program bytes, rejig): ALMA47 about 28.7 KB (with DEL47),')), 'QUICKSTART')
    return q.replace('_v2.4.0.zip', '_v2.5.0.zip').replace('not part of v2.2 - v2.4.', 'not part of v2.2 - v2.5.')


def labels():
    lab = lines(os.path.join(PREV, 'c47', 'ALMA47_LABELS.txt'))
    head = lab[0].replace(OLD, NEW)
    assert NEW in head and lab[2].startswith('ALMA47 is 26 programs'), lab[:3]
    lab[0], lab[1] = head, '=' * len(head)
    lab[2] = 'ALMA47 is 27 programs (and DEL47, which removes them); only ALMA47 has a name, the others start with a numbered global label N01, N02 ...'
    return lab


def p47u(model):
    """v2.4.0's ALMA47.p47u (the 27 programs, with comments), the header of v2.5.0 and DEL47 at the end: with the
    comments taken off, the release ALMA47 step for step."""
    src = open(os.path.join(PREV, model, 'p47u', 'ALMA47.p47u'), encoding='utf-8').read()
    src = replace(src, (
        ('@ Version: 2.4.0', '@ Version: 2.5.0\n@ Needs:   for DEL47, READP in a program (C47 / R47 firmware of 29 Nov 2026 or later); '
         'rejig cannot write READP yet: load PROGRAMS/ALMA47/ALMA47.p47'),
        ('@ Source:  https://github.com/valdesvj/almanac47',
         '@ Source:  https://github.com/valdesvj/almanac47\n'
         '@ Tested:  C47 firmware (PC simulator): installed by INST47, every page, removed by DEL47 (tests/test_disk47.py)'),
        ("@ Input:   NAVINIT of v2.2.0 run once. XEQ 'ALMA47' asks",
         "@ Input:   installed by INST47 (it runs NAVINIT once). XEQ 'ALMA47' asks"),
        ('@ ALMA47 is one file of 27 programs: the menu ALMA47 and 26 routines named N01 ... N98.',
         '@ ALMA47 is one file of 28 programs: the menu ALMA47, 26 routines named N01 ... N98 and DEL47, which removes\n'
         '@ them all (XEQ "DEL47" reads the uninstaller PROGRAMS/ALMA47/UNI47.p47 and runs it).')), 'p47u')
    del47 = B._commented(B.del47(B.FOLDER + '/'), B.del47_notes())
    return src.rstrip('\n') + '\n' + '\n'.join(del47) + '\n'


def readme(src, dst, note):
    t = open(src, encoding='utf-8').read()
    t = V.note(t.replace(OLD, NEW).replace('_v2.4.0.zip', '_v2.5.0.zip'), note)
    open(dst, 'w', encoding='utf-8').write(t)


def c47_r47():
    B.build(OUT, sub=True)                          # c47/ r47/ PROGRAMS/INST47, PROGRAMS/ALMA47/
    names = B.variables(B.SRC['c47'], B.SRC['r47'], *B.INIT.values())
    for model, d in (('c47', C47), ('r47', R47)):
        write(os.path.join(d, 'ALMA47_LABELS.txt'), labels())
        os.makedirs(os.path.join(d, 'p47u'), exist_ok=True)
        app = B.app_dir(d, True)
        alma = lines(os.path.join(app, 'ALMA47.txt'))
        progs = B.programs(alma) + ['NAVINIT']
        for name, text, listing in (('ALMA47', p47u(model).split('\n'), alma),
                                    ('INST47', B.inst47_p47u(B.FOLDER + '/', VERSION), lines(os.path.join(d, 'PROGRAMS', 'INST47.txt'))),
                                    ('UNI47', B.uni47_p47u(names, progs, VERSION), lines(os.path.join(app, 'UNI47.txt')))):
            assert B.strip_p47u(text) == listing, '%s/p47u/%s.p47u is not the .p47' % (model, name)
            write(os.path.join(d, 'p47u', name + '.p47u'), text[:-1] if text[-1] == '' else text)
    q = quickstart()
    write(os.path.join(C47, 'QUICKSTART.txt'), q.rstrip('\n').split('\n'))
    for n in ('MOON47.txt',):
        shutil.copyfile(os.path.join(PREV, 'c47', n), os.path.join(C47, n))
    shutil.copyfile(os.path.join(PREV, 'c47', 'p47u', 'MOON47.p47u'), os.path.join(C47, 'p47u', 'MOON47.p47u'))
    head = title(NEW) + '\n'
    assert q.count(head) == 1
    r = q.replace(head, title(NEW, '- R47 KEYBOARD') + '\n\n'
                  'THIS FOLDER: ALMA47 with the up / down arrows of the R47 keyboard (README_R47.txt). For the C47 and\n'
                  'the DM42n with the C47 firmware: Almanac47_C47_R47_v2.5.0.zip.\n')
    write(os.path.join(R47, 'QUICKSTART.txt'), r.rstrip('\n').split('\n'))
    t = open(os.path.join(PREV, 'r47', 'README_R47.txt'), encoding='utf-8').read()
    h = t.split('\n')[0]
    t = t.replace(h + '\n' + '=' * len(h), h.replace(OLD, NEW) + '\n' + '=' * len(h.replace(OLD, NEW)), 1)
    t = replace(t, (('Load ALMA47.p47 of this folder, NAVINIT_FAST.p47 (or NAVINIT_FULL.p47) and, if you like, MOON47.p47, as in\n'
                     'QUICKSTART.txt.',
                     'Copy the PROGRAMS folder of this zip onto the calculator, load PROGRAMS/INST47.p47 and XEQ "INST47", as\n'
                     'in QUICKSTART.txt; MOON47.p47 if you like.'),), 'README_R47')
    assert NEW in t
    open(os.path.join(R47, 'README_R47.txt'), 'w', encoding='utf-8').write(t.replace('_v2.4.0.zip', '_v2.5.0.zip'))


def others():
    """dm42/ and free42/: the files of v2.4.0, the READMEs say v2.5.0."""
    for d, names in ((DM42, ('NAVLITTLE.txt', 'MOON47.txt')),
                     (F42, ('NAVFULL.txt', 'NAVFULL.raw', 'NAVLITTLE.txt', 'NAVLITTLE.raw', 'MOON47.txt', 'MOON47.raw'))):
        os.makedirs(d, exist_ok=True)
        for n in names:
            shutil.copyfile(os.path.join(PREV, os.path.basename(d), n), os.path.join(d, n))
    readme(os.path.join(PREV, 'dm42', 'README_DM42.txt'), os.path.join(DM42, 'README_DM42.txt'),
           'v2.5.0 "Clean Exit": NAVLITTLE and MOON47 as v2.4.0 (only the C47 / R47 ALMA47 changed: it is installed and\n'
           'removed by programs, INST47 and DEL47).')
    readme(os.path.join(PREV, 'free42', 'README_F42.txt'), os.path.join(F42, 'README_F42.txt'),
           'v2.5.0 "Clean Exit": the Free42 programs as v2.4.0 (only the C47 / R47 ALMA47 changed: it is installed and\n'
           'removed by programs, with READP and DELP, which Free42 does not have in a program).')


def zips():
    j = os.path.join
    c0, d0, f0, forum = j(ROOT, 'build', 'c47'), V.R.DM42, j(ROOT, 'build', 'free42'), j(ROOT, 'build', 'forum')
    common = [(j(ROOT, n), n) for n in ('LICENSE', 'NOTICE', 'AI_ASSISTANCE.md', NOTES)]

    def calc(d, extra):
        app = B.app_dir(d, True)
        return ([(j(d, 'PROGRAMS', 'INST47.p47'), 'PROGRAMS/INST47.p47'), (j(C47, 'MOON47.p47'), 'PROGRAMS/MOON47.p47')] +
                [(j(app, n + '.p47'), 'PROGRAMS/ALMA47/%s.p47' % n) for n in ('ALMA47', 'NAVINIT', 'NAVFULL', 'UNI47')] +
                [(j(d, 'PROGRAMS', 'INST47.txt'), 'listings/INST47.txt'), (j(app, 'ALMA47.txt'), 'listings/ALMA47.txt'),
                 (j(app, 'UNI47.txt'), 'listings/UNI47.txt'), (j(C47, 'MOON47.txt'), 'listings/MOON47.txt')] +
                [(j(c0, n), 'listings/' + n) for n in ('NAVINIT_FAST.txt', 'NAVINIT_FULL.txt')] +
                [(j(d, n), n) for n in ('QUICKSTART.txt', 'ALMA47_LABELS.txt')] + extra +
                [(j(d, 'p47u', n + '.p47u'), 'p47u/%s.p47u' % n) for n in ('INST47', 'ALMA47', 'UNI47')] +
                [(j(C47, 'p47u', 'MOON47.p47u'), 'p47u/MOON47.p47u')] +
                [(j(forum, n), 'p47u/' + n) for n in ('NAVINIT.p47u', 'NAVINIT_FULL.p47u')] +
                common + [(V.MANUAL, os.path.basename(V.MANUAL))])

    files = {
        'Almanac47_C47_R47_v%s.zip' % VERSION: ('Almanac47_C47', calc(C47, [])),
        'Almanac47_R47_v%s.zip' % VERSION: ('Almanac47_R47', calc(R47, [(j(R47, 'README_R47.txt'), 'README_R47.txt')])),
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
    c47_r47()
    others()
    rejig = shutil.which('rejig')
    for d, names, validate in ((C47, ('MOON47',), True), (os.path.join(ROOT, 'build', 'c47'), ('NAVINIT_FAST', 'NAVINIT_FULL'), True),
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
    zips()


if __name__ == '__main__':
    main()
