#!/usr/bin/env python3
"""build_release_v260.py - Almanac 47 v2.6.0 "One File": one ALMA47 for the C47 and the R47 keyboards.

KEY? gives a key's place, not its function, and the R47 has its arrows one row lower (build_r47_v230.py):

                C47   R47
    up arrow     51    61          (51 on the R47: XEQ)
    down arrow   61    71          (71 on the C47: the shift key)

VERS gives the model: in a program (firmware master 271a9310b, 20 Dec 2026, issue 689) it puts in X the text
"C47 <release> SHA <commit>" or "R47 <release> SHA <commit>" (MODELTEXT, set when the firmware is built). ALMA47
runs it once, at its start (START): "R47" found at position 0 with aPOS sets flag 16. (Before VERS: KTYP of key code
71, the shift key on a C47, type 11, the down arrow on an R47, type 12. VERS needs a firmware from 20 Dec 2026 on.)
v2.6.0 ran VERS in KEYC after every key; v2.6.1 runs it once a run, and KEYC on a C47 is FC? 16 RTN.

One routine does it, KEYC (global label "N08", at the end of the program WPLS, N63): called right after each of the
three key reads (ALMA47's menu, HORZ N04, WPLS N63), on an R47 (flag 16) it takes 10 off the key in R17 when it is
51, 61 or 71 (x = key - 61 with x (x² - 100) = 0): the arrows get the C47 codes (61 -> 51, 71 -> 61) and XEQ 51
becomes 41, a key ALMA47 does not read (as XEQ on v2.5.0's R47 build). Your stack is kept (LocR 8, STOS / RCLS):
the rest of ALMA47 is the C47 code, step for step.

From build/v2.4.0/c47/ALMA47.txt (the source of build_disk47.py) and build/v2.5.0/ (python3 tools/build_release_v250.py
first; the manuals in build/manuals/ for the zips):
  build/v2.6.0/c47_r47/          PROGRAMS/ALMA47/ (INST47 ALMA47 NAVINIT UNI47 MOON47: the one folder the user
                                 copies into PROGRAMS; NAVINIT FAST only, no NAVFULL / INST47F), DATA/ (ALCyyyy.d47,
                                 the cubic tables of each year of NAVINIT FAST), p47u/, QUICKSTART.txt, ALMA47_LABELS.txt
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
import c47struct as C                                                         # noqa: E402
import fwglyphs47 as FW                                                        # noqa: E402
import heads_v260 as H                                                        # noqa: E402
import words47 as W                                                           # noqa: E402
sys.path.insert(0, os.path.join(HERE, 'almanac'))
import cubic47                                                                # noqa: E402
import json                                                                   # noqa: E402

B.FULL = False                  # v2.6.0: NAVINIT FAST only (INST47 without INST47F, no NAVFULL.p47)


def years():
    """the years of NAVINIT FAST (python/native/fast_series.json, the fit of programs/MATF.txt): one table file each"""
    a, b = json.load(open(os.path.join(ROOT, 'python', 'native', 'fast_series.json')))['period'].split('-')
    return list(range(int(a), int(b) + 1))

VERSION = '2.6.1'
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
        ('FC? 16', 'a C47 (flag 16 clear: ALMA47 ran VERS once at its start): the key stays as it is'),
        ('RTN', None),
        ('LocR 08', 'an R47: the stack kept in local registers (8 levels, R.00-R.07), nothing stored after the RTN'),
        ('STOS R.00', None),
        ('RCL 17', None),
        ('61', None),
        ('-', 'x = the key - 61: -10, 0 or 10 for its keys 51 (XEQ), 61 (up), 71 (down), and only for them'),
        ('ENTER', None),
        ('x²', None),
        ('100', None),
        ('-', None),
        ('×', 'x (x² - 100)'),
        ('X=0?', None),
        ('IF 02', 'one of those three keys: 10 less, 41 (no key ALMA47 reads), 51, 61'),
        ('  10', None),
        ('  STO- 17', 'the C47 code'),
        ('ENDIF 02', None),
        ('RCLS R.00', 'the stack back'),
        ('RTN', None)]
# the three key reads: (the program, the step after which XEQ "N08" goes, its indent in the p47u)
CALLS = [('ALMA47', 'ENDDO 02'), ('N04', 'ELSE 04'), ('N63', 'ENDDO 01')]
CALL_NOTE = 'KEYC: the R47 arrows as the C47 codes'


# the cubic almanac tables (status C, DATA/ALCyyyy.d47 loaded by CLD): TGET's cubic part, CAUT and CLD at the end of the
# program of TGET ("N49"), from programs_struct/one/CUBIC.txt (STRUCT, with its comments). Automatic: every start of
# ALMA47 sets flag 15 and forgets the tables (START), the first date of a year loads its file when it is on the disk
# (CAUT -> CLD), else the series of NAVINIT, which always stay in memory
CUBIC = os.path.join(ROOT, 'programs_struct', 'one', 'CUBIC.txt')
N49_HEAD = [('FS? 15', 'the cubic tables (automatic, ALMA47 sets flag 15): LBL 40'), ('IF', None), ('XEQ 40', None), ('RTN', None),
            ('ENDIF', None)]
# SUNA ("N15"): the L B R of the Earth from the cubic tables (TGET body 7) when they have the date (flag 14 set by LBL 08),
# else from the series
N15_HOOK = [('CF 14', 'flag 14: this Sun from the cubic tables (LBL 08 sets it)'),
            ('FS? 15', 'the automatic choice: L B R of the Earth from the cubic tables when their file is there'),
            ('XEQ 08', None), ('FC? 14', 'no table for the date: the series of NAVINIT'), ('IF', None), ('RAD', None)]
N15_LBR = [('RTN', None),
           ('LBL 08', 'TGET body 7, L B R of the Earth (rad, rad, au) -> R12 its longitude + 180, R15 -B, R39 R, flag 14'),
           ('RCL 30', None), ('7', None), ('XEQ "N49"', None),
           ('X<0?', 'outside the tables and no file of the year: X = -1, the series'), ('RTN', None),
           ('rad→deg', None), ('RCL 62', None), ('+', None), ('RCL 45', None), ('MOD', None), ('STO 12', None),
           ('R↓', None), ('rad→deg', None), ('CHS', None), ('STO 15', None), ('R↓', None), ('STO 39', None),
           ('SF 14', 'the Sun from the tables'), ('RTN', None)]
# the start of ALMA47 (after its LocR and STOS): the automatic choice of the cubic tables, every run looks again
START = [('FS? 13', 'a cubic table of the last run in memory: out (a file deleted since is noticed, its memory free)'),
         ('IF', None)] + [x for n in ('CSU', 'CVE', 'CMA', 'CJU', 'CSA')
                          for x in (('SF \'IGN1ER\'', None), ('DELITM "%s"' % n, None))] + [
         ('CF \'IGN1ER\'', None), ('ENDIF', None),
         ('CF 13', 'no cubic table yet: the first date of a year loads DATA/ALCyyyy.d47 when it is there (CAUT)'),
         ('SF 15', 'the automatic choice: the cubic tables when their file is on the disk, else the series'),
         ('0', None), ('STO "ALY"', 'no year tried yet in this run'), ('DROP', None),
         ('CF 16', 'the model, once a run: flag 16 set on an R47 (KEYC gives its arrows the C47 codes)'),
         ('VERS', '"C47 <release> SHA <commit>" or "R47 ..."'),
         ('STO 17', 'R17 for a moment (KEY? 17 writes it before its first use)'),
         ('"R47"', None),
         ('αPOS 17', 'where "R47" is in it: 0 on an R47 (the first characters), -1 on a C47'),
         ('X=0?', None),
         ('SF 16', 'an R47')]
# the status letter on each screen: "C" when a cubic file is in memory (flag 13), "T" the TBL tables (the Moon from them,
# flag 11)
STATUS = [('N01', 'LBL 09'), ('N04', 'LBL 17'), ('N06', 'LBL 09'), ('N61', 'LBL 12'), ('N62', 'LBL 06')]


def _entries(L, comments):
    """the lines -> [step, comment, line]; step None for a '@' line or an empty one"""
    out = []
    for l in L:
        if not l.strip() or l.startswith('@'):
            out.append([None, None, l])
        elif comments and ' ;' in l:
            a, b = l.split(' ;', 1)
            out.append([C.plain([a])[0], b.strip() or None, l])
        else:
            out.append([C.plain([l])[0], None, l])
    return out


def _source(path):
    return [[C.plain([l.split(' ;', 1)[0]])[0], l.split(' ;', 1)[1].strip() if ' ;' in l else None, None]
            for l in open(path, encoding='utf-8').read().split('\n') if l.strip()]


def _at(P, text, start=0):
    i = [k for k in range(start, len(P)) if P[k][0] == text]
    if not i:
        raise SystemExit('build_release_v260: no %s in the program of %s, check the cubic patch' % (text, P[0][0]))
    return i[0]


def cubic(L, comments=False):
    """ALMA47 with the cubic tables: TGET's cubic part and CLD in the program of N49, SUNA's L B R from the tables,
    the status letter C; the structures of the programs it changes numbered again"""
    E = _entries(L, comments)
    progs, cur = [], []
    for e in E:
        cur.append(e)
        if e[0] == 'END':
            progs.append(cur)
            cur = []
    tail = cur
    done = set()
    for P in progs:
        names = {e[0][5:-1] for e in P if e[0] and e[0].startswith('LBL "')}
        new = None
        if 'N49' in names:
            i = _at(P, 'LBL "N49"') + 1
            j = len(P) - 1
            new = P[:i] + [[s, c, None] for s, c in N49_HEAD] + P[i:j] + [['RTN', None, None]] + _source(CUBIC) + P[j:]
            done.add('N49')
        if 'N15' in names:
            k = _at(P, 'LBL "N15"')
            i = _at(P, 'INDEX "VL"', k)
            j = _at(P, 'STO 39', i)
            if P[i - 1][0] != 'CF 12' or P[j - 1][0] != 'XEQ 01' or P[j - 2][0] != 'RCL "VR"':
                raise SystemExit('build_release_v260: SUNA changed, check the cubic patch')
            m = _at(P, 'LBL 05')
            if [e[0] for e in P[m + 1:m + 4]] != ['RCL 30', 'RCL 46', 'XEQ "N49"'] or any(e[0] == 'LBL 08' for e in P):
                raise SystemExit('build_release_v260: SUNA LBL 05 changed, check the cubic patch')
            end = len(P) - 1
            new = (P[:i] + [[s, c, None] for s, c in N15_HOOK] + P[i:j + 1] + [['ENDIF', None, None]] + P[j + 1:m + 1]
                   + [['FS? 14', 'this Sun came from the cubic tables (L B R, LBL 08), not from TGET', None],
                      ['RTN', None, None]] + P[m + 1:end] + [[s, c, None] for s, c in N15_LBR] + P[end:])
            done.add('N15')
        if 'ALMA47' in names:
            k = _at(P, 'LBL "ALMA47"')
            if [e[0] for e in P[k + 1:k + 5]] != ['LocR 09', 'STOS R.00', 'RCL L', 'STO R.08']:
                raise SystemExit('build_release_v260: the start of ALMA47 changed, check the cubic patch')
            new = P[:k + 5] + [[s, c, None] for s, c in START] + P[k + 5:]
            done.add('ALMA47')
        for prog, lbl in STATUS:
            if prog in names:
                Q = new or P
                k = _at(Q, 'LBL "%s"' % prog)
                i = _at(Q, lbl, k) + 1
                if Q[i][0] != '"T"' or not Q[i + 1][0].startswith('STO '):
                    raise SystemExit('build_release_v260: the status letter of %s changed, check the cubic patch' % prog)
                Q = Q[:i + 1] + [['FS? 13', 'C: the cubic tables (CLD)', None], ['"C"', None, None]] + Q[i + 1:]
                call = 'XEQ ' + lbl[4:]                     # "S", and the letter of the tables when the Moon came from
                x = [n for n in range(k, len(Q)) if Q[n][0] == call and Q[n - 1][0] == 'FS? 11']   # them (flag 11): also
                if len(x) != 1:                                                                     # with a cubic file (13)
                    raise SystemExit('build_release_v260: the status call of %s changed, check the cubic patch' % prog)
                new = Q[:x[0] + 1] + [['FS? 13', 'a cubic file in memory: C (the Moon keeps its series)', None],
                                      [call, None, None]] + Q[x[0] + 1:]
                done.add(prog)
        if new is not None:
            P[:] = new
    if done != {'N49', 'N15', 'ALMA47'} | {p for p, _ in STATUS}:
        raise SystemExit('build_release_v260: the cubic patch found only %s' % sorted(done))
    out = []
    for P in progs:
        if all(e[2] is not None for e in P):
            out += [e[2] for e in P]
            continue
        steps = [e for e in P if e[0] is not None]
        numbered = C.number_program([e[0] for e in steps])
        if not comments:
            out += numbered
            continue
        ind = C.indent(numbered)
        k = 0
        for e in P:
            if e[0] is None:
                out.append(e[2])
                continue
            s = ind[k]
            k += 1
            if e[2] is not None and ' ;' in e[2]:                 # an old line: its comment where it was
                a, b = e[2].split(' ;', 1)
                out.append('%-*s ;%s' % (len(a), s, b))
            else:
                out.append(('%-23s ; %s' % (s, e[1])) if e[1] else s)
    return out + [e[2] for e in tail]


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
    """v2.5.0's C47 ALMA47.p47u with the KEYC steps, its header and comments for v2.6.0"""
    src = open(os.path.join(PREV, 'c47', 'p47u', 'ALMA47.p47u'), encoding='utf-8').read()
    L = FW.alma47(cubic(one(src.rstrip('\n').split('\n'), comments=True), comments=True))
    L = H.head(FW.notes(L, 40), H.ALMA47)
    k = L.index(next(l for l in L if l.startswith('LBL "ALMA47"')))
    for j, note in enumerate(('your stack and LASTx kept: 9 local registers, R.00-R.07 the stack (STOS), R.08 LASTx',
                              None, None, 'given back by RCLS R.00 and R.08 at the end')):
        if note and ' ;' not in L[k + 1 + j]:
            L[k + 1 + j] = L[k + 1 + j].ljust(24) + '; ' + note          # the v2.6.0 header, comments on the glyph bodies
    d = [i for i, l in enumerate(L) if l.startswith('LBL "DEL47"')]
    assert len(d) == 1, 'p47u: no DEL47'
    return L[:d[0]] + B.commented(B.del47_check(B.FOLDER + '/'))


CLD_HELP = [
    '  XEQ "CLD"  CLD   not needed: ALMA47 loads DATA/ALCyyyy.d47 by itself, the year of the date. By hand:',
    '                    X = "ALC2027" -> X the name (status C), or "NO FILE" (the series of NAVINIT then)',
]
CUBIC_QS = (
    'CUBIC TABLES (status C), automatic: the folder DATA of the zip holds ALC2026.d47 ... ALC2030.d47, the\n'
    '          Sun and the planets for one year each (about 25 KB). Copy them into the folder DATA of the\n'
    '          calculator: ALMA47 then loads the file of the date\'s year by itself (C at the end of the\n'
    '          header), else it uses the series of NAVINIT (S). Delete the files: back to the series. Both\n'
    '          are within 0.2\' of JPL DE421, the Nautical Almanac\'s precision. The Moon always comes from\n'
    '          its series: a year of it in a table would be 70 KB, and reading it needs twice that free.\n'
    'NEW YEARS: python3 tools/update47.py 2031 in the git repository makes NAVINIT FAST 2031-2035 and the\n'
    '          table files of those years (build/update47/2031-2035/README.txt says how to install them).\n')


def title(v, what='(C47 / R47; the DM42n with the C47 firmware)'):
    t = 'Almanac 47 %s - QUICK START %s' % (v, what)
    return t + '\n' + '=' * len(t)


WHATSNEW = ('WHAT IS NEW IN v2.6.0 "One File": one ALMA47 for the C47 and the R47. At its start it finds the\n'
            '  model with VERS and reads the up / down arrows where that keyboard has them (C47: 51 / 61, R47:\n'
            '  61 / 71). The same screens and results as v2.5.0; no R47 zip any more.\n\n'
            'WHAT WAS NEW IN v2.5.0 "Clean Exit":')


FILES = """THE FILES: one folder, ALMA47, that goes INSIDE the folder PROGRAMS of the calculator's disk.
  1. Connect the calculator to the computer by USB: it shows as a disk, with a folder PROGRAMS.
  2. Copy the folder ALMA47 of this zip into that folder PROGRAMS (open PROGRAMS, then paste).
  3. Check that the disk now has PROGRAMS/ALMA47/ with:
       INST47.p47     the installer: the only program you load yourself
       ALMA47.p47     the 27 programs that stay on the calculator (the menu and every view) and DEL47
       NAVINIT.p47    NAVINIT FAST: the matrices, valid 2026-2030 (a fitted series: smaller and faster)
       UNI47.p47      the uninstaller (read by DEL47; it takes no memory until then)
       MOON47.p47     the Moon phase on its own (needs nothing else; load it if you like)
     Not ALMA47 at the top of the disk, and not its files loose in PROGRAMS: INST47 and DEL47 read
     them from PROGRAMS/ALMA47/. The calculator cannot make a folder itself.
  4. Optional: copy the files of the folder DATA of this zip (ALC2026.d47 ... ALC2030.d47, the cubic tables)
     into the folder DATA of the calculator. ALMA47 uses them by itself (CUBIC TABLES below).
  5. Eject the disk on the computer before you unplug the cable.
The zip also holds:
  listings/                   the same programs as text listings (INST47, ALMA47, UNI47, NAVINIT_FAST, MOON47)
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
    q = replace(q, (('the position (your DR) on the right; T or S at the end (tables or series), as before.',
                     'the position (your DR) on the right; C, T or S at the end (cubic tables, tables or series).'),
                    (WHATSNEW, CUBIC_QS + WHATSNEW),
                    ('             XEQ "INST47"    (NAVINIT FAST, 2026-2030)   or   XEQ "INST47F"   (NAVINIT FULL, 2000-2050)\n',
                     '             XEQ "INST47"    (NAVINIT FAST, 2026-2030; FULL is not part of v2.6: the cubic tables\n'
                     '                             are more precise, and tools/update47.py makes the next years)\n'),
                    ('NAVINIT while loaded:\n  FAST 28.5 KB, FULL 57.8 KB. The matrices: FAST about 55 KB, FULL about 95 KB; the cache ALMC about 6 KB.',
                     'NAVINIT while loaded:\n  28.5 KB. The matrices about 55 KB, the cache ALMC about 6 KB, a cubic table file about 29 KB\n'
                     '  (one year at a time). Free after INST47: about 143 KB of 256 KB, with a table loaded about 114 KB.')),
                'QUICKSTART cubic')
    return q.replace('_v2.5.0.zip', '_v2.6.0.zip').replace('not part of v2.2 - v2.5.', 'not part of v2.2 - v2.6.')


def labels():
    lab = lines(os.path.join(PREV, 'c47', 'ALMA47_LABELS.txt'))
    head = lab[0].replace(OLD, NEW)
    assert NEW in head, lab[0]
    lab[0], lab[1] = head, '=' * len(head)
    i = [k for k, l in enumerate(lab) if l.startswith('N63      WPLS')]
    assert len(i) == 1, 'ALMA47_LABELS: no N63 line'
    lab.insert(i[0] + 1, 'N08      KEYC    (in WPLS) after each key read: the R47 arrows get the C47 codes (flag 16, VERS at the start), the stack kept')
    i = [k for k, l in enumerate(lab) if l.startswith('N49      TGET')]
    assert len(i) == 1, 'ALMA47_LABELS: no N49 line'
    lab[i[0]] = ('N49      TGET    almanac tables: the cubic tables of CLD (Sun, planets, Aries), the Chebyshev tables of TBL; '
                 'X = -1 when the date is not in them (the series then)')
    lab.insert(i[0] + 1, 'CLD      CLD     (in the program of N49) X = "ALCyyyy": loads DATA/ALCyyyy.d47, the cubic tables; '
                         'ALMA47 calls it by itself for the year of the date')
    i = [k for k, l in enumerate(lab) if l.startswith('Example: run ALMA47')]
    assert len(i) == 1, 'ALMA47_LABELS: no example'
    lab[i[0]:i[0]] = CLD_HELP
    return lab


def readme(src, dst, note):
    t = open(src, encoding='utf-8').read()
    h = t.split('\n')[0]
    t = t.replace(h + '\n' + '=' * len(h), h.replace(OLD, NEW) + '\n' + '=' * len(h.replace(OLD, NEW)), 1)
    open(dst, 'w', encoding='utf-8').write(V.note(t.replace('_v2.5.0.zip', '_v2.6.0.zip'), note))


def c47_r47():
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, 'ALMA47.txt')
        write(src, FW.alma47(cubic(one(lines(SRC)))))
        B.SRC = {MODEL: src}
        sizes = B.build(OUT, sub=True, check=True)              # c47_r47/PROGRAMS/INST47, PROGRAMS/ALMA47/
        names = B.variables(src, *B.INIT.values())
    app = B.app_dir(ONE, True)                      # everything in PROGRAMS/ALMA47/: INST47 too, and MOON47
    for ext in ('.p47', '.txt'):
        os.replace(os.path.join(ONE, 'PROGRAMS', 'INST47' + ext), os.path.join(app, 'INST47' + ext))
    moon = FW.disc_shadow(FW.moon47(lines(os.path.join(PREV, 'c47', 'MOON47.txt'))))      # the phases with the firmware's glyphs
    write(os.path.join(app, 'MOON47.txt'), moon)
    B.p47(moon, os.path.join(app, 'MOON47.p47'))
    for n in ('MOON47.txt', 'MOON47.p47'):          # v2.6.0 before the one folder had them here
        if os.path.exists(os.path.join(ONE, n)):
            os.remove(os.path.join(ONE, n))
    write(os.path.join(ONE, 'ALMA47_LABELS.txt'), labels())
    data = os.path.join(ONE, 'DATA')                # the cubic tables of the years of NAVINIT FAST
    shutil.rmtree(data, ignore_errors=True)
    for y in years():
        path, n, _ = cubic47.write(y, None, data)
        print('  %-44s %6d numbers %6d bytes' % (os.path.relpath(path, OUT), n, os.path.getsize(path)))
    for d in (os.path.join(ONE, 'PROGRAMS', B.FOLDER), app):
        for n in ('NAVFULL.p47',):                  # a NAVFULL of an earlier build
            if os.path.exists(os.path.join(d, n)):
                os.remove(os.path.join(d, n))
    os.makedirs(os.path.join(ONE, 'p47u'), exist_ok=True)
    alma = lines(os.path.join(app, 'ALMA47.txt'))
    progs = B.programs(alma) + ['NAVINIT']
    for name, text, listing in (('ALMA47', p47u(), alma),
                                ('INST47', B.inst47_p47u(B.FOLDER + '/', VERSION, check=True), lines(os.path.join(app, 'INST47.txt'))),
                                ('UNI47', B.uni47_p47u(names, progs, VERSION), lines(os.path.join(app, 'UNI47.txt')))):
        assert B.strip_p47u(text) == listing, 'p47u/%s.p47u is not the .p47' % name
        write(os.path.join(ONE, 'p47u', name + '.p47u'), text[:-1] if text[-1] == '' else text)
    write(os.path.join(ONE, 'QUICKSTART.txt'), quickstart(sizes[MODEL]['ALMA47'][1]).rstrip('\n').split('\n'))
    mu = FW.disc_shadow(FW.moon47(open(os.path.join(PREV, 'c47', 'p47u', 'MOON47.p47u'), encoding='utf-8').read().rstrip('\n').split('\n')))
    mu = [l.replace('; 68 routine 68 (called 2 times)', '; 68 the hours to add for LT: TZ (R07) x TZLT (R11), 0 when the '
                    'times are in UT (called 2 times)') for l in H.head(FW.notes(mu), H.MOON47)]
    assert B.strip_p47u(mu) == moon, 'p47u/MOON47.p47u is not the .p47'
    write(os.path.join(ONE, 'p47u', 'MOON47.p47u'), mu)
    ni = H.head(H.matrix_notes(lines(os.path.join(ROOT, 'build', 'forum', 'NAVINIT.p47u'))), H.NAVINIT)
    assert B.strip_p47u(ni) == lines(B.INIT['NAVINIT']), 'p47u/NAVINIT.p47u is not NAVINIT FAST'
    write(os.path.join(ONE, 'p47u', 'NAVINIT.p47u'), ni)


def f42run(txt):
    """txt -> the .raw beside it with tools/f42/f42run (F42RUN, or the main checkout's, the binary is not in git)"""
    import subprocess
    run = next((r for r in (os.environ.get('F42RUN'), os.path.join(ROOT, 'tools', 'f42', 'f42run'),
                            os.path.expanduser('~/opt/almanac47/tools/f42/f42run')) if r and os.path.exists(r)), None)
    if not run:
        raise SystemExit('no f42run (sh tools/f42/setup.sh, or F42RUN=...): %s.raw not written' % txt[:-4])
    raw = txt[:-4] + '.raw'
    if os.path.exists(raw):
        os.remove(raw)
    r = subprocess.run([run], input='paste %s\nexport %s\n' % (txt, raw), text=True, capture_output=True)
    assert os.path.exists(raw), r.stdout[-300:] + r.stderr[-300:]


def others():
    """dm42/ and free42/: the files of v2.5.0, the READMEs say v2.6.0."""
    for d, names in ((DM42, ('NAVLITTLE.txt', 'NAVLITTLE.p47', 'MOON47.txt', 'MOON47.p47')),
                     (F42, ('NAVFULL.txt', 'NAVFULL.raw', 'NAVLITTLE.txt', 'NAVLITTLE.raw', 'MOON47.txt', 'MOON47.raw'))):
        os.makedirs(d, exist_ok=True)
        for n in names:
            if not n.startswith('MOON47'):
                shutil.copyfile(os.path.join(PREV, os.path.basename(d), n), os.path.join(d, n))
    # MOON47: the phase symbols with the firmware's bitmaps and the disc with black = the shadow; AGRAPH (no such font)
    moon = FW.disc_shadow(FW.moon47_dm42(lines(os.path.join(PREV, 'dm42', 'MOON47.txt'))))
    write(os.path.join(DM42, 'MOON47.txt'), moon)
    B.p47(moon, os.path.join(DM42, 'MOON47.p47'))
    moon = FW.disc_shadow(FW.moon47_f42(lines(os.path.join(PREV, 'free42', 'MOON47.txt'))))
    write(os.path.join(F42, 'MOON47.txt'), moon)
    f42run(os.path.join(F42, 'MOON47.txt'))
    readme(os.path.join(PREV, 'dm42', 'README_DM42.txt'), os.path.join(DM42, 'README_DM42.txt'),
           'v2.6.0 "One File": NAVLITTLE as v2.5.0; MOON47 draws the Moon phases as the C47 firmware\'s own glyphs\n'
           '(black = the shadow).')
    readme(os.path.join(PREV, 'free42', 'README_F42.txt'), os.path.join(F42, 'README_F42.txt'),
           'v2.6.0 "One File": the Free42 programs as v2.5.0; MOON47 draws the Moon phases as the C47 firmware\'s own\n'
           'glyphs (black = the shadow).')


def zips():
    j = os.path.join
    c0, d0, f0, forum = j(ROOT, 'build', 'c47'), V.R.DM42, j(ROOT, 'build', 'free42'), j(ROOT, 'build', 'forum')
    common = [(j(ROOT, n), n) for n in ('LICENSE', 'NOTICE', 'AI_ASSISTANCE.md', NOTES)]
    app = B.app_dir(ONE, True)
    files = {
        'Almanac47_C47_R47_v%s.zip' % VERSION: ('Almanac47_C47_R47', [
            (j(app, n + '.p47'), 'ALMA47/%s.p47' % n) for n in ('INST47', 'ALMA47', 'NAVINIT', 'UNI47', 'MOON47')] +
            [(j(ONE, 'DATA', 'ALC%d.d47' % y), 'DATA/ALC%d.d47' % y) for y in years()] +
            [(j(app, n + '.txt'), 'listings/%s.txt' % n) for n in ('INST47', 'ALMA47', 'UNI47', 'MOON47')] +
            [(j(c0, n), 'listings/' + n) for n in ('NAVINIT_FAST.txt',)] +
            [(j(ONE, n), n) for n in ('QUICKSTART.txt', 'ALMA47_LABELS.txt')] +
            [(j(ONE, 'p47u', n + '.p47u'), 'p47u/%s.p47u' % n) for n in ('INST47', 'ALMA47', 'UNI47', 'MOON47')] +
            [(j(ONE, 'p47u', 'NAVINIT.p47u'), 'p47u/NAVINIT.p47u')] +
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


def words():
    """the p47u files without the words res/PROGRAMS refuses (tools/words47.py): comments and headers only"""
    d = os.path.join(ONE, 'p47u')
    for n in sorted(os.listdir(d)):
        f = os.path.join(d, n)
        L = lines(f)
        C = W.clean(L)
        assert B.strip_p47u(C) == B.strip_p47u(L), '%s: words47 changed a step' % n
        left = W.check(C)
        if left:
            raise SystemExit('%s: refused words left (add them to tools/words47.py PHRASES):\n%s'
                             % (n, '\n'.join('  %d: %s   %s' % (k, w, l.strip()[:110]) for k, w, l in left)))
        write(f, C)


def main():
    if not os.path.isdir(PREV):
        raise SystemExit('no %s: python3 tools/build_release_v250.py first' % os.path.relpath(PREV, ROOT))
    c47_r47()
    words()
    others()
    if not os.path.exists(V.MANUAL) or not os.path.exists(V.MANUAL_F42) or not os.path.exists(os.path.join(ROOT, NOTES)):
        print('  no zips: the manuals (tools/generators/build_manual.py, build_port_manuals.py) and %s first' % NOTES)
        return
    zips()


if __name__ == '__main__':
    main()
