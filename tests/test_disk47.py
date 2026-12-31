#!/usr/bin/env python3
"""test_disk47.py - DEV (branch dev-disk47): install, use and remove ALMA47 by program (tools/build_disk47.py) in the
C47 firmware: the PC simulator built from c43 Unleash_usb (or a branch with it: READP, DELP and IMPORTr programmable),
headless, in a copy of build/dev/disk47/<model>/ as its flash disk (PROGRAMS/INST47.p47, ALMA47/...).

  1. install   XEQ "INST47" (FAST) and "INST47F" (FULL): no error, X = "ALMA47 READY: XEQ ALMA47"; in memory the 28 programs
               of ALMA47.p47 (27 + DEL47) and nothing else of ours (no INST47, NAVINIT, UNI47); NAVINIT's matrices there
  2. twice     INST47 again: refused (X = "ALMA47 IS IN: XEQ DEL47"), no program loaded a second time
  3. use       (C47) ALMA47 after INST47: the inputs, then every page (1-6, + menu, 0 end) in one run: no error, X = 0
               (the key waits of a test copy of ALMA47.p47 take their keys from TKEY, tests/test_fw_c47.py)
  5. update    v2.4.0 (27 programs, no DEL47) and NAVINIT in memory: UNI47 loaded by hand removes the old programs
               (every label there is checked with LBL? first) and every variable
  4. remove    XEQ "DEL47": X = "ALMA47 DELETED"; no program of ours, the program memory as before INST47, and every
               named variable gone but the simulator's own and the test's TKEY

  python3 tests/test_disk47.py [--release]   (--release: build/v2.5.0/, PROGRAMS/ALMA47/, after build_release_v250.py;
                                    REL=2.6.0: build/v2.6.0/c47_r47/, after build_release_v260.py)
                                    C47SIM=/path/to/c47 (default ~/opt/c43/build.sim/src/c47-gtk/c47, res/ of its source)
"""
import os, re, shutil, struct, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tests')]
import build_disk47 as B                                             # noqa: E402
import test_fw_c47 as T                                              # noqa: E402

REL = '--release' in sys.argv                                      # build/v2.5.0/ (PROGRAMS/ALMA47/), as built
DISK = os.path.join(ROOT, 'build', 'v' + os.environ.get('REL', '2.5.0')) if REL else B.OUT
MODELS = [m for m in ('c47', 'r47', 'c47_r47') if os.path.isdir(os.path.join(DISK, m))]   # c47_r47: v2.6.0's one file
M0 = MODELS[0] if MODELS else 'c47'


def inst_path(model):
    """INST47 on the disk: PROGRAMS/INST47 (v2.5.0) or in the folder, PROGRAMS/ALMA47/INST47 (v2.6.0)"""
    one = os.path.join(B.app_dir(os.path.join(DISK, model), SUB), 'INST47.p47')
    return os.path.relpath(one, os.path.join(DISK, model))[:-4] if os.path.exists(one) else 'PROGRAMS/INST47'
SUB = REL
SIM = os.environ.get('C47SIM', os.path.expanduser('~/opt/c43/build.sim/src/c47-gtk/c47'))
RES = SIM.split('/build')[0] + '/res' if '/build' in SIM else os.path.join(os.path.dirname(SIM), 'res')
KEYS = [72, 85, 73, 85, 74, 85, 62, 85, 63, 85, 64, 85, 82]       # 1 + 2 + 3 + 4 + 5 + 6 + 0
BAD = []


def ok(cond, what):
    print('  %s  %s' % ('ok  ' if cond else 'FAIL', what))
    if not cond:
        BAD.append(what)


def disk(model, alma=None):
    """A temporary flash disk: build/dev/disk47/<model>/, res/, the test helper TSET; alma: steps for ALMA47.p47."""
    d = tempfile.mkdtemp()
    shutil.copytree(os.path.join(DISK, model), d, dirs_exist_ok=True)
    os.symlink(RES, os.path.join(d, 'res'))
    if alma:
        B.p47(alma, os.path.join(B.app_dir(d, SUB), 'ALMA47.p47'))
    T.helper(d, T.INPUTS, KEYS)
    return d


def sim(d, tcl):
    open(os.path.join(d, 't.tcl'), 'w').write('\n'.join(tcl) + '\n')
    r = subprocess.run([SIM, '--headless', '--reset', '--script', 't.tcl'], cwd=d, capture_output=True, text=True,
                       timeout=3600)
    out = [l for l in (r.stdout + r.stderr).split('\n') if l.strip() and not l.lstrip().startswith('refrsh')]
    err = [l for l in out if any(w in l for w in T.ERRORS + ('In function', 'not enough'))
           and not l.startswith(('Exported', 'Overrode', 'Cleared'))]
    return out, err


def state(f):
    """(global labels in program memory, program bytes in use, named variables) of a state file."""
    L = open(f, encoding='utf-8', errors='surrogateescape').read().split('\n')
    p = L.index('PROGRAMS')                     # blocks, currentStep (block, offset), firstFree (block, offset), free bytes
    n, free = int(L[p + 1]), int(L[p + 6])
    words = [int(x) for x in L[p + 7:p + 7 + n]]
    mem = struct.pack('<%dI' % n, *words)
    end = 4 * n - free                          # the program bytes in use, the .END. mark included
    labels = [mem[i + 3:i + 3 + mem[i + 2]].decode('latin-1') for i in range(end - 3)
              if mem[i] == 1 and mem[i + 1] == 253 and 0 < mem[i + 2] < 16]
    v = L.index('NAMED_VARIABLES')
    names, i = [], v + 2
    for _ in range(int(L[v + 1])):
        names.append(L[i])
        typ, val = L[i + 1], L[i + 2]
        i += 3
        if typ.startswith(('Rema', 'Cxma')):
            r, c = (int(x) for x in val.split()[:2])
            i += r * c
    return labels, end, names


def x_of(out):
    return next((l[2:] for l in out if l.startswith('X=')), None)


def main():
    print('== ALMA47 installed and removed by program, in the C47 firmware (%s): %s' % (SIM, os.path.relpath(DISK, ROOT)))
    if not os.path.exists(SIM):
        raise SystemExit('no simulator: C47SIM=/path/to/c47')
    if not REL:
        B.main([])
    d0 = disk(M0)
    sim(d0, ['readp TSET.p47', 'savest %s/s0.s47' % d0])
    lab0, mem0, var0 = state(d0 + '/s0.s47')
    for model in MODELS:
        progs = B.programs(B.lines(os.path.join(B.app_dir(os.path.join(DISK, model), SUB), 'ALMA47.txt')))
        init = B.variables(B.INIT['NAVINIT'])
        alll = re.findall(r'^LBL "([^"]+)"', open(os.path.join(B.app_dir(os.path.join(DISK, model), SUB), 'ALMA47.txt'), encoding='utf-8').read(), re.M)
        txt = open(os.path.join(DISK, model, inst_path(model) + '.txt'), encoding='utf-8').read()
        inst = ['INST47'] + (['INST47F'] if 'LBL "INST47F"' in txt else [])      # v2.6.0: FAST only
        for entry in inst:
            d = disk(model)
            out, err = sim(d, ['readp TSET.p47', 'readp %s.p47' % inst_path(model), 'xeq %s' % entry, 'puts "X=[reg X]"',
                               'savest %s/s1.s47' % d, 'clstk; mem#; puts "F=[reg X]"',
                               'readp %s.p47' % inst_path(model), 'xeq INST47', 'puts "X=[reg X]"',
                               'savest %s/s2.s47' % d, 'xeq DEL47', 'puts "X=[reg X]"', 'savest %s/s3.s47' % d])
            xs = [l[2:] for l in out if l.startswith('X=')]
            l1, m1, v1 = state(d + '/s1.s47')
            l2, m2, v2 = state(d + '/s2.s47')
            l3, m3, v3 = state(d + '/s3.s47')
            mine = set(alll)
            free = [l[2:] for l in out if l.startswith('F=')]
            print('  %s %s: free memory after the install %s bytes' % (model, entry, free[0] if free else '?'))
            ok(not err and xs[:1] == ['ALMA47 READY: XEQ ALMA47'] and set(progs) <= set(l1)
               and set(l1) <= set(lab0) | mine and set(init) <= set(v1),
               '%s %-7s installed: the 28 programs (%d bytes), the %d matrices of NAVINIT, no INST47 / NAVINIT / UNI47 %s'
               % (model, entry, m1 - mem0, len(init), err[:2]))
            ok(xs[1:2] == ['ALMA47 IS IN: XEQ DEL47'] and sorted(l2) == sorted(l1 + inst),
               '%s %-7s a second INST47 refused, nothing loaded twice' % (model, entry))
            ok(xs[2:3] == ['ALMA47 DELETED'] and sorted(l3) == sorted(lab0 + inst) and set(v3) <= set(var0) | {'TKEY'},
               '%s %-7s DEL47: only TSET and INST47 left, variables left %s' % (model, entry, sorted(set(v3) - set(var0))))
            shutil.rmtree(d, ignore_errors=True)

    # 6. (v2.6.0) the folder ALMA47 not in PROGRAMS: INST47 and DEL47 say so, load and delete nothing
    if 'IGN1ER' in open(os.path.join(DISK, M0, inst_path(M0) + '.txt'), encoding='utf-8').read():
        d = disk(M0)
        alma = os.path.join(d, 'ALMA47.p47')
        shutil.copyfile(os.path.join(B.app_dir(d, SUB), 'ALMA47.p47'), alma)
        shutil.copyfile(os.path.join(d, inst_path(M0) + '.p47'), os.path.join(d, 'INST47.p47'))   # INST47 alone
        shutil.rmtree(B.app_dir(d, SUB))
        out, err = sim(d, ['readp TSET.p47', 'readp INST47.p47', 'xeq INST47', 'puts "X=[reg X]"',
                           'savest %s/s7.s47' % d, 'readp ALMA47.p47', 'savest %s/s8.s47' % d, 'xeq DEL47',
                           'puts "X=[reg X]"', 'savest %s/s9.s47' % d])
        xs = [l[2:] for l in out if l.startswith('X=')]
        l7, m7, v7 = state(d + '/s7.s47')
        l8, m8, v8 = state(d + '/s8.s47')
        l9, m9, v9 = state(d + '/s9.s47')
        ok(not err and xs[:1] == [B.NOFOLDER] and sorted(l7) == sorted(lab0 + inst)
           and set(v7) <= set(var0) | {'TKEY'},
           '%s no folder PROGRAMS/ALMA47: INST47 says %r, no error, nothing loaded %s' % (M0, B.NOFOLDER, err[:2]))
        ok(xs[1:2] == [B.NOFOLDER] and sorted(l9) == sorted(l8) and m9 == m8,
           '%s no folder: DEL47 says so and deletes nothing' % M0)
        shutil.rmtree(d, ignore_errors=True)

    # 5. v2.4.0 (27 programs, no DEL47) removed by UNI47 loaded by hand
    d = disk(M0)
    B.p47(B.lines(os.path.join(ROOT, 'build', 'v2.4.0', 'c47', 'ALMA47.txt')), os.path.join(d, 'OLD.p47'))
    B.p47(B.lines(B.INIT['NAVINIT']), os.path.join(d, 'NI.p47'))
    uni = os.path.relpath(os.path.join(B.app_dir(d, SUB), 'UNI47.p47'), d)
    out, err = sim(d, ['readp TSET.p47', 'readp NI.p47', 'xeq NAVINIT', 'readp OLD.p47', 'xeq TSET', 'readp %s' % uni,
                       'xeq UNI47', 'puts "X=[reg X]"', 'savest %s/s6.s47' % d])
    l6, m6, v6 = state(d + '/s6.s47')
    ok(not err and x_of(out) == 'ALMA47 DELETED' and sorted(l6) == sorted(lab0)
       and set(v6) <= set(var0) | {'TKEY'},
       'c47 v2.4.0 + NAVINIT in memory, UNI47 by hand: the 27 old programs, NAVINIT and every variable gone %s'
       % err[:2])
    shutil.rmtree(d, ignore_errors=True)

    # 3. use: the test copy of ALMA47.p47 (the key waits read TKEY, the clock the stored DATE and UTC)
    d = disk(M0)
    t = os.path.join(d, 'A.txt')
    T.testcopy(os.path.join(B.app_dir(os.path.join(DISK, M0), SUB), 'ALMA47.txt'), t)
    alma = [x for l in B.lines(t) for x in ({'Date→ⅅ': ['RCL "DATE"', 'x→ⅅ'], 'Time→ℸ': ['RCL "UTC"', 'H.MS→ℸ']}.get(l, [l]))]
    B.p47(alma, os.path.join(B.app_dir(d, SUB), 'ALMA47.p47'))
    out, err = sim(d, ['readp TSET.p47', 'readp %s.p47' % inst_path(M0), 'xeq INST47', 'xeq TSET', 'xeq ALMA47']
                   + ['press R/S'] * 5 + ['puts "X=[reg X]"', 'savest %s/s4.s47' % d, 'xeq DEL47', 'puts "Y=[reg X]"',
                                          'savest %s/s5.s47' % d])
    _, _, v4 = state(d + '/s4.s47')
    l5, m5, v5 = state(d + '/s5.s47')
    names = set(B.variables(*[os.path.join(B.app_dir(os.path.join(DISK, m), SUB), 'ALMA47.txt') for m in MODELS],
                            *B.INIT.values()))
    extra = sorted(set(v4) - set(var0) - names - {'TKEY'})
    ok(not err and x_of(out) == '0', 'c47 ALMA47 after INST47: every page, + menu, 0 end: no error, X = 0 %s' % err[:2])
    ok(not extra, 'c47 every variable ALMA47 made (%d) is in UNI47 %s' % (len(set(v4) - set(var0)), extra))
    ok(sorted(l5) == sorted(lab0) and 0 <= m5 - mem0 <= 2 and          # 2: an END step kept before .END.
       set(v5) <= set(var0) | {'TKEY'},
       'c47 DEL47 after use: programs and program memory as before INST47 (%d bytes), variables %s'
       % (m5, sorted(set(v5) - set(var0))) + ' labels %s, before %s %d' % (l5, lab0, mem0))
    shutil.rmtree(d, ignore_errors=True)
    shutil.rmtree(d0, ignore_errors=True)
    print('ALL OK' if not BAD else '%d FAILED' % len(BAD))
    return 1 if BAD else 0


if __name__ == '__main__':
    sys.exit(main())
