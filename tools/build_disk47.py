#!/usr/bin/env python3
"""build_disk47.py - DEV (branch dev-disk47): ALMA47 for the C47 / R47 installed and removed by programs, from a folder
on the calculator's flash disk, with the commands the firmware made programmable on master (merge request
"Programmable READP, DELP and IMPORTr", 9a3487fe4; the reference firmware is c43 branch Unleash_usb):

  READP     in a program: loads PROGRAMS/<X>.p47, X a string (no file selector); the programs go after the last one,
            the running program goes on; a .p47 holding several ENDs loads every program in it at once
  DELP lbl  in a program: deletes the program that holds lbl. It drops the return stack (the program goes on after
            the DELP at level 0); DELP of the running program stops it
  IMPORTr   in a program: loads DATA/<X>.d47 (registers, named variables, matrices)
  LBL? lbl  runs the next step if lbl exists, skips it if not
  DELITM v  deletes a variable; an error (the program stops) if there is none, so UNI47 stores 0 first

X may hold a path: "../ALMA47/ALMA47" reads ALMA47/ALMA47.p47 at the root of the flash disk (beside PROGRAMS and
DATA), one folder for every file of the application, as the DMCP5 applications (.pg5) have their own folder. Checked in
the firmware simulator (Linux paths); on the calculator (FatFs) the '../' must be checked: --sub uses
PROGRAMS/ALMA47/ instead (no '..').

What is built (build/dev/disk47/<c47|r47>/, a copy of the flash disk; the .txt listings beside them):

  PROGRAMS/INST47.p47   the installer, the only file loaded by hand (READP). XEQ "INST47" (NAVINIT FAST 2026-2030) or
                        XEQ "INST47F" (NAVINIT FULL 2000-2050): refuses if ALMA47 is in memory; loads NAVINIT, runs it,
                        deletes it (FULL and ALMA47 do not fit together), loads ALMA47, deletes itself
  ALMA47/ALMA47.p47     the 27 programs of v2.4.0 (global labels, each with its END: the fast layout) and DEL47
  ALMA47/NAVINIT.p47    NAVINIT_FAST          ALMA47/NAVFULL.p47   NAVINIT_FULL (both LBL "NAVINIT")
  ALMA47/UNI47.p47      the uninstaller, read from the disk by DEL47 (it takes no memory while ALMA47 is in use):
                        every variable of ALMA47 and NAVINIT (0, STO, DELITM), DELP of the 28 programs that are
                        there (LBL? first: it removes v2.4.0's 27 programs too), then itself

rejig (v0.44.1) has no READP and no DELP yet: they are compiled as NOP / LBL? (same argument) and their two op bytes
replaced, at offsets checked step by step.

  python3 tools/build_disk47.py [--sub]
"""
import os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'build', 'dev', 'disk47')
SRC = {'c47': os.path.join(ROOT, 'build', 'v2.4.0', 'c47', 'ALMA47.txt'),
       'r47': os.path.join(ROOT, 'build', 'v2.4.0', 'r47', 'ALMA47.txt')}
INIT = {'NAVINIT': os.path.join(ROOT, 'build', 'c47', 'NAVINIT_FAST.txt'),
        'NAVFULL': os.path.join(ROOT, 'build', 'c47', 'NAVINIT_FULL.txt')}
FOLDER = 'ALMA47'
FULL = True                    # False (v2.6.0 on): NAVINIT FAST only, INST47 has no INST47F and there is no NAVFULL


def inits():
    """the NAVINIT files of the build: {name: listing}"""
    return {k: v for k, v in INIT.items() if FULL or k != 'NAVFULL'}

# op: (stand-in rejig knows, its bytes, the op's bytes); items.h: NOP 1542, READP 1567, LBL? 1503, DELP 1425
SWAP = {'READP': ('NOP', (134, 6), (134, 31)), 'DELP': ('LBL?', (133, 223), (133, 145))}
LABEL_OPS = ('LBL', 'XEQ', 'GTO', 'LBL?', 'DELP', 'KEYX', 'KEYG', 'CASE')


def lines(f):
    return [l for l in open(f, encoding='utf-8').read().split('\n') if l.strip()]


def _rejig(steps):
    """The program bytes rejig makes of steps (a .p47's PROGRAM block, the closing END and .END. included)."""
    with tempfile.TemporaryDirectory() as d:
        src, dst = os.path.join(d, 'a.txt'), os.path.join(d, 'a.p47')
        open(src, 'w', encoding='utf-8').write('\n'.join(steps) + '\n')
        r = subprocess.run([os.environ.get('REJIG') or 'rejig', '--validate=r47', '-o', dst, src],
                           capture_output=True, text=True)
        if r.returncode:
            raise SystemExit('rejig: %s%s' % (r.stdout, r.stderr))
        L = open(dst).read().split('\n')
    assert L[0] == 'PROGRAM_FILE_FORMAT' and L[4] == 'PROGRAM', L[:6]
    return L[:4], [int(x) for x in L[6:6 + int(L[5])]]


def p47(steps, dst):
    """steps -> dst (.p47), READP and DELP put in place of their stand-ins."""
    steps = list(steps)
    marks = []
    for i, s in enumerate(steps):
        op = s.split(' ', 1)[0]
        if op in SWAP:
            marks.append((i, op))
            steps[i] = SWAP[op][0] + s[len(op):]
    head, data = _rejig(steps)
    if marks:
        # each stand-in is found at the byte count of the steps before it (as a program: its own END and .END. off)
        tail = len(_rejig(['NOP', 'END'])[1]) - 2        # what rejig puts after the steps (NOP is 2 bytes)
        for i, op in marks:
            off = len(_rejig(steps[:i] + ['END'])[1]) - tail if i else 0
            got = tuple(data[off:off + 2])
            assert got == SWAP[op][1], (dst, i, steps[i], off, got)
            data[off:off + 2] = SWAP[op][2]
    open(dst, 'w').write('\n'.join(head + ['PROGRAM', str(len(data))] + [str(b) for b in data]) + '\n')
    return len(data)


def programs(steps):
    """The first global label of each program (END to END)."""
    out, first = [], None
    for s in steps:
        m = re.fullmatch(r'LBL "([^"]+)"', s)
        if m and first is None:
            first = m.group(1)
        if s == 'END':
            out.append(first)
            first = None
    return out


def variables(*listings):
    """Every named variable the listings use: a quoted argument of an op that is not a label op."""
    names = set()
    for f in listings:
        for s in lines(f):
            m = re.fullmatch(r'(\S+) (?:IND )?"([^"]+)"', s)
            if m and m.group(1) not in LABEL_OPS:
                names.add(m.group(2))
    return sorted(names)


def inst47(pfx):
    return ['LBL "INST47"', '"%sNAVINIT"' % pfx, 'GTO 01',
            'LBL "INST47F"', '"%sNAVFULL"' % pfx,
            'LBL 01',
            'LBL? "ALMA47"', 'GTO 09',              # ALMA47 in memory already: XEQ "DEL47" first
            'LBL? "NAVINIT"', 'DELP "NAVINIT"',     # a NAVINIT left in memory (else the one loaded is the second)
            'READP', 'XEQ "NAVINIT"', 'DELP "NAVINIT"',
            '"%sALMA47"' % pfx, 'READP',
            '"ALMA47 READY: XEQ ALMA47"', 'DELP "INST47"',   # deletes the installer: the program stops here
            'LBL 09', '"ALMA47 IS IN: XEQ DEL47"', 'RTN', 'END']


NOFOLDER = 'NO PROGRAMS/ALMA47 FOLDER'
IGN = "SF ‘IGN1ER’"                          # the next error does not stop the program; the flag is cleared if one came
IGN_FAILED = "FC?C ‘IGN1ER’"                 # the READP before it could not read its file


def inst47_check(pfx):
    """inst47 that checks each READP (v2.6.0): a file it cannot read (no folder PROGRAMS/ALMA47/ on the disk, or a file
    missing) ends with X = NOFOLDER instead of the firmware's error. The firmware cannot make a folder (WRITEP is not
    programmable and nothing calls mkdir on the calculator): the user copies it over USB. [(step, comment)]"""
    return [('LBL "INST47"', 'INST47 - installs ALMA47 with NAVINIT FAST (2026-2030): the one program you load by hand'),
            ('"%sNAVINIT"' % pfx, 'the NAVINIT FAST file, PROGRAMS/%sNAVINIT.p47' % pfx)] + ([
            ('GTO 01', 'to the common part'),
            ('LBL "INST47F"', 'INST47F - the same with NAVINIT FULL (2000-2050)'),
            ('"%sNAVFULL"' % pfx, 'the NAVINIT FULL file (also LBL "NAVINIT")'),
            ('LBL 01', 'the common part: X holds the NAVINIT file')] if FULL else []) + [
            ('LBL? "ALMA47"', 'ALMA47 in memory already?'), ('GTO 09', 'yes: refuse (nothing is loaded twice)'),
            ('LBL? "NAVINIT"', 'a NAVINIT left in memory?'),
            ('DELP "NAVINIT"', 'yes: delete it (else XEQ would find it, not the one loaded now)'),
            (IGN, 'a missing file must not stop INST47 with an error'),
            ('READP', 'load PROGRAMS/<X>.p47 (READP in a program takes the name from X; X stays)'),
            (IGN_FAILED, 'not read (the flag is cleared by the error)?'), ('GTO 08', 'yes: say where the folder goes'),
            ('XEQ "NAVINIT"', 'build the matrices (FAST 2026-2030 or FULL 2000-2050)' if FULL else
             'build the matrices (NAVINIT FAST: the period in its header)'),
            ('DELP "NAVINIT"', 'delete NAVINIT: only the matrices stay (NAVINIT FULL and ALMA47 do not fit together)'
             if FULL else 'delete NAVINIT: only the matrices stay'),
            ('"%sALMA47"' % pfx, 'the file of the 27 programs of ALMA47 and DEL47'),
            (IGN, None), ('READP', 'load them all at once (one .p47, many ENDs)'),
            (IGN_FAILED, 'not read?'), ('GTO 08', None),
            ('"ALMA47 READY: XEQ ALMA47"', 'the message left in X'),
            ('DELP "INST47"', 'delete the installer itself: DELP of the running program stops it'),
            ('LBL 08', 'a file not found: the folder ALMA47 is not in PROGRAMS on the disk'),
            ('"%s"' % NOFOLDER, 'the message: copy the folder ALMA47 of the zip into PROGRAMS (USB)'), ('RTN', 'stop'),
            ('LBL 09', 'ALMA47 found in memory'), ('"ALMA47 IS IN: XEQ DEL47"', 'the message: remove it first'),
            ('RTN', 'stop'), ('END', None)]


def del47_check(pfx):
    """del47 that checks its READP (v2.6.0): no UNI47 on the disk -> X = NOFOLDER, nothing deleted. [(step, comment)]"""
    return [('LBL "DEL47"', 'DEL47 - removes ALMA47: reads the uninstaller UNI47 from its folder and runs it'),
            ('LBL? "UNI47"', 'UNI47 in memory already (a run stopped before its end)?'), ('GTO 01', 'yes: run it'),
            ('"%sUNI47"' % pfx, 'the file PROGRAMS/<X>.p47'),
            (IGN, 'a missing file must not stop DEL47 with an error'),
            ('READP', 'load it (it takes no memory until now)'),
            (IGN_FAILED, 'not read?'), ('GTO 08', 'yes: say where the folder goes; nothing is deleted'),
            ('LBL 01', 'UNI47 in memory (found or just loaded)'),
            ('XEQ "UNI47"', 'UNI47: it deletes this program too, then itself; DELP drops the return stack, so it never comes back here'),
            ('LBL 08', 'UNI47 not found: the folder ALMA47 is not in PROGRAMS on the disk'),
            ('"%s"' % NOFOLDER, 'the message'), ('RTN', None), ('END', 'the end of DEL47')]


def steps_of(pairs):
    return [s for s, _ in pairs]


def commented(pairs):
    return [('%-39s ; %s' % (s, c)) if c else s for s, c in pairs]


def del47(pfx):
    return ['LBL "DEL47"', 'LBL? "UNI47"', 'GTO 01', '"%sUNI47"' % pfx, 'READP', 'LBL 01', 'XEQ "UNI47"', 'END']


def uni47(names, progs):
    P = ['LBL "UNI47"', 'CLX']
    for v in names:
        P += ['STO "%s"' % v, 'DELITM "%s"' % v]
    for p in progs:                                 # LBL? first: a program missing (v2.4.0 has no DEL47) is skipped
        P += ['LBL? "%s"' % p, 'DELP "%s"' % p]
    return P + ['"ALMA47 DELETED"', 'DELP "UNI47"', 'END']


# ---- the commented sources (.p47u: the steps of the .p47 with comments after ';'; rejig cannot write READP / DELP
# yet, so the .p47 of the release is made by p47() above, from these same steps)
HEAD = ['@ Author:  Victor Valdes', '@ Version: %s', '@ Source:  https://github.com/valdesvj/almanac47',
        '@ Tested:  C47 firmware (PC simulator, c43 Unleash_usb): tests/test_disk47.py --release',
        '@ Needs:   READP and DELP in a program: the C47 / R47 firmware master of 29 Nov 2026 or later']


def _commented(steps, notes):
    """steps with notes {index: comment} after ';' at column 41, as the ALMA47.p47u comments."""
    return [('%-39s ; %s' % (st, notes[i])) if i in notes else st for i, st in enumerate(steps)]


def inst47_p47u(pfx, version, check=False):
    steps = inst47(pfx)
    notes = {0: 'INST47 - installs ALMA47 with NAVINIT FAST (2026-2030): the one program you load by hand',
             1: 'the NAVINIT FAST file, PROGRAMS/%sNAVINIT.p47' % pfx, 2: 'to the common part',
             3: 'INST47F - the same with NAVINIT FULL (2000-2050)', 4: 'the NAVINIT FULL file (also LBL "NAVINIT")',
             5: 'the common part: X holds the NAVINIT file', 6: 'ALMA47 in memory already?',
             7: 'yes: refuse (nothing is loaded twice)', 8: 'a NAVINIT left in memory?',
             9: 'yes: delete it (else XEQ would find it, not the one loaded now)',
             10: 'load PROGRAMS/<X>.p47 (READP in a program takes the name from X; X stays)',
             11: 'build the matrices (FAST 2026-2030 or FULL 2000-2050)',
             12: 'delete NAVINIT: only the matrices stay (NAVINIT FULL and ALMA47 do not fit together)',
             13: 'the file of the 27 programs of ALMA47 and DEL47', 14: 'load them all at once (one .p47, many ENDs)',
             15: 'the message left in X', 16: 'delete the installer itself: DELP of the running program stops it',
             17: 'ALMA47 found in memory', 18: 'the message: remove it first', 19: 'stop'}
    head = [('@ Index:   Installer of Almanac 47 (ALMA47) from the folder PROGRAMS/%s' % pfx.rstrip('/')) if FULL
            else '@ Index:   Installer of Almanac 47 from PROGRAMS/ALMA47'] + \
           [h % version if '%s' in h else h for h in HEAD] + [
        '@ Input:   PROGRAMS/%s with ALMA47.p47, NAVINIT.p47%s (the folder of the zip)' % (pfx.rstrip('/'), ', NAVFULL.p47' if FULL else ''),
        '@ Output:  X "ALMA47 READY: XEQ ALMA47"; in memory the 27 programs of ALMA47, DEL47 and the matrices of NAVINIT',
        '@',
        ('@ XEQ "INST47" (FAST) or XEQ "INST47F" (FULL). Load this program by hand (I/O, READP); it does the rest and'
         if FULL else '@ XEQ "INST47" (NAVINIT FAST). Load this program by hand (I/O, READP); it does the rest and'),
        '@ deletes itself. With ALMA47 already in memory it leaves X "ALMA47 IS IN: XEQ DEL47" and loads nothing.',
        '@']
    if check:
        return head[:-1] + [
            '@ A file it cannot read (the folder ALMA47 not in PROGRAMS on the disk, or a file missing): X "%s",' % NOFOLDER,
            '@ no error. The calculator cannot make a folder: copy ALMA47 of the zip into PROGRAMS over USB.',
            '@'] + commented(inst47_check(pfx))
    return head + _commented(steps, notes)


def del47_notes():
    return {0: 'DEL47 - removes ALMA47: reads the uninstaller UNI47 from its folder and runs it',
            1: 'UNI47 in memory already (a run stopped before its end)?', 2: 'yes: run it',
            3: 'the file PROGRAMS/<X>.p47', 4: 'load it (it takes no memory until now)',
            6: 'UNI47: it deletes this program too, then itself; DELP drops the return stack, so it never comes back here',
            7: 'the end of DEL47'}


def uni47_p47u(names, progs, version):
    steps = uni47(names, progs)
    notes = {0: 'UNI47 - removes every program and variable of ALMA47, then itself (read from the disk by DEL47)',
             1: '0 in X: a STO makes each variable exist, so its DELITM never stops on an error'}
    i = 2
    for v in names:
        notes[i] = 'the variable %s' % v
        i += 2
    notes[i] = 'each program of ALMA47 if it is there (LBL? skips the DELP when not: v2.4.0 has no DEL47) ...'
    for p in progs:
        notes[i + 1] = 'DELP %s: deletes the program that holds the label %s' % (p, p) if p != 'NAVINIT' else \
            'a NAVINIT left in memory'
        i += 2
    notes[i] = 'the message left in X'
    notes[i + 1] = 'delete UNI47 itself: DELP of the running program stops it'
    head = ['@ Index:   Uninstaller of Almanac 47 (ALMA47): every program and variable of it' if FULL
            else '@ Index:   Uninstaller of Almanac 47: its programs and variables'] + \
           [h % version if '%s' in h else h for h in HEAD] + [
        '@ Input:   none (XEQ "DEL47", or after v2.4.0 load this file by hand and XEQ "UNI47")',
        '@ Output:  X "ALMA47 DELETED"; your programs, the numbered registers and the flags are not touched',
        '@',
        '@ The variables are those ALMA47 and NAVINIT use: their matrices, the cache ALMC, TZ, TZLT, DATE, UTC, LAT,',
        '@ LON and the work variables. A variable of yours with one of these names goes too.',
        '@']
    return head + _commented(steps, notes)


def strip_p47u(src):
    """The steps of a .p47u: no '@' line, no comment."""
    out = []
    for l in src:
        if l.startswith('@'):
            continue
        st = l.split(' ;', 1)[0].rstrip() if ' ;' in l else l.rstrip()
        if st.strip():
            out.append(st.strip())
    return out


def app_dir(base, sub):
    """The folder of the application in a copy of the flash disk: PROGRAMS/ALMA47 (sub) or ALMA47 at its root."""
    return os.path.join(base, 'PROGRAMS', FOLDER) if sub else os.path.join(base, FOLDER)


def build(out, sub, check=False):
    """out/<c47|r47>/: PROGRAMS/INST47 and the application's folder (.p47, and .txt but for NAVINIT); only these two
    are replaced in out/<model>/. Returns {model: {name: (steps, bytes)}}."""
    pfx = FOLDER + '/' if sub else '../' + FOLDER + '/'
    names = variables(*SRC.values(), *inits().values())
    sizes = {}
    for model, src in SRC.items():
        base = os.path.join(out, model)
        shutil.rmtree(os.path.join(base, 'PROGRAMS'), ignore_errors=True)
        shutil.rmtree(os.path.join(base, FOLDER), ignore_errors=True)
        pg, app = os.path.join(base, 'PROGRAMS'), app_dir(base, sub)
        os.makedirs(app, exist_ok=True)
        os.makedirs(pg, exist_ok=True)
        alma = lines(src) + (steps_of(del47_check(pfx)) if check else del47(pfx))
        progs = programs(alma)
        assert len(progs) == 28 and progs[0] == 'ALMA47' and progs[-1] == 'DEL47', progs
        files = {os.path.join(pg, 'INST47'): steps_of(inst47_check(pfx)) if check else inst47(pfx),
                 os.path.join(app, 'ALMA47'): alma,
                 os.path.join(app, 'UNI47'): uni47(names, progs + ['NAVINIT'])}   # a NAVINIT left too
        for name, f in inits().items():
            files[os.path.join(app, name)] = lines(f)
        sizes[model] = {}
        for f, steps in files.items():
            if os.path.basename(f) not in INIT:      # the NAVINIT listings are build/c47/NAVINIT_FAST/FULL.txt
                open(f + '.txt', 'w', encoding='utf-8').write('\n'.join(steps) + '\n')
            n = p47(steps, f + '.p47')
            sizes[model][os.path.basename(f)] = (len(steps), n)
            print('  %-44s %6d steps %6d bytes' % (os.path.relpath(f, out) + '.p47', len(steps), n))
    print('  %d variables in UNI47; paths "%s..."' % (len(names), pfx))
    return sizes


def main(argv):
    build(OUT, '--sub' in argv)


if __name__ == '__main__':
    main(sys.argv[1:])
