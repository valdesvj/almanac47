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


def del47(pfx):
    return ['LBL "DEL47"', 'LBL? "UNI47"', 'GTO 01', '"%sUNI47"' % pfx, 'READP', 'LBL 01', 'XEQ "UNI47"', 'END']


def uni47(names, progs):
    P = ['LBL "UNI47"', 'CLX']
    for v in names:
        P += ['STO "%s"' % v, 'DELITM "%s"' % v]
    for p in progs:                                 # LBL? first: a program missing (v2.4.0 has no DEL47) is skipped
        P += ['LBL? "%s"' % p, 'DELP "%s"' % p]
    return P + ['"ALMA47 DELETED"', 'DELP "UNI47"', 'END']


def app_dir(base, sub):
    """The folder of the application in a copy of the flash disk: PROGRAMS/ALMA47 (sub) or ALMA47 at its root."""
    return os.path.join(base, 'PROGRAMS', FOLDER) if sub else os.path.join(base, FOLDER)


def build(out, sub):
    """out/<c47|r47>/: PROGRAMS/INST47 and the application's folder (.p47, and .txt but for NAVINIT); only these two
    are replaced in out/<model>/. Returns {model: {name: (steps, bytes)}}."""
    pfx = FOLDER + '/' if sub else '../' + FOLDER + '/'
    names = variables(SRC['c47'], SRC['r47'], *INIT.values())
    sizes = {}
    for model, src in SRC.items():
        base = os.path.join(out, model)
        shutil.rmtree(os.path.join(base, 'PROGRAMS'), ignore_errors=True)
        shutil.rmtree(os.path.join(base, FOLDER), ignore_errors=True)
        pg, app = os.path.join(base, 'PROGRAMS'), app_dir(base, sub)
        os.makedirs(app, exist_ok=True)
        os.makedirs(pg, exist_ok=True)
        alma = lines(src) + del47(pfx)
        progs = programs(alma)
        assert len(progs) == 28 and progs[0] == 'ALMA47' and progs[-1] == 'DEL47', progs
        files = {os.path.join(pg, 'INST47'): inst47(pfx),
                 os.path.join(app, 'ALMA47'): alma,
                 os.path.join(app, 'UNI47'): uni47(names, progs + ['NAVINIT'])}   # a NAVINIT left too
        for name, f in INIT.items():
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
