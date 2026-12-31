#!/usr/bin/env python3
"""test_one_keys.py - v2.6.0's one ALMA47 for the C47 and the R47 (tools/build_release_v260.py, build/v2.6.0/c47_r47/):

  1. the listing is v2.5.0's C47 ALMA47 with XEQ "N08" after its three key reads and KEYC at the end of WPLS, and the
     cubic tables (build_release_v260.py cubic(), tests/test_one_cubic.py), the firmware glyphs (tools/fwglyphs47.py), nothing else; the p47u is the listing
  2. c47sim (VERS: model C47 or R47): with the C47 keys and with the R47 keys (up 61, down 71)
     every screen pixel for pixel v2.5.0's C47 ALMA47 with the C47 keys, on the menu and on each view 1-8 (the arrows,
     +/-, + and 0), the stack and LASTx back; on the R47 XEQ (51) moves no hour
  3. the firmware (t47 --reset -e, the C47 and the R47 builds; C47T47 / R47T47 or the defaults below): KEYC with the
     real VERS turns each key code as it should, the stack (8 levels) kept (a firmware from 20 Dec 2026 on)

  python3 tools/build_release_v260.py && python3 tests/test_one_keys.py
"""
import os, subprocess, sys, tempfile
from decimal import Decimal as D
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tests'), os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'python')]
import test_v2 as V                                                           # noqa: E402
import build_release_v260 as R                                                # noqa: E402

OLD = os.path.join(ROOT, 'build', 'v2.5.0', 'c47', 'PROGRAMS', 'ALMA47', 'ALMA47.txt')
NEW = os.path.join(R.ONE, 'PROGRAMS', 'ALMA47', 'ALMA47.txt')
T47 = {'C47': os.environ.get('C47T47', os.path.expanduser('~/opt/c43-vers/t47c47')),     # master 517756dfa: VERS in programs
       'R47': os.environ.get('R47T47', os.path.expanduser('~/opt/c43-vers/t47r47'))}
C47K = dict(V.K)
R47K = dict(V.K, up=61, down=71)
bad = 0


def ok(cond, what):
    global bad
    bad += not cond
    print('  %s  %s' % ('ok  ' if cond else 'FAIL', what))


def nav(L, model=None):
    """the release listing (LBL "ALMA47") as the simulator's NAV; model: VERS gives 'C47 ...' or 'R47 ...'"""
    L = ['LBL "NAV"'] + L[1:]
    return ['"%s 00.109.06.00a0 SHA 517756df"' % model if model and s == 'VERS' else s for s in L]


def run(L, keys, init, inp, tz=None):
    c = V.T.load(L, init)
    for k, v in inp:
        c.reg[k] = D(v)
    if tz is not None:
        c.reg['TZ'] = D(tz)
    c.flags.add(81); c.s = [D(11), D(12), D(13), D(14)]; c.lastx = D(99); c.frames = []; c.pix = []; c.keys = list(keys)
    c.run('NAV', maxsteps=10 ** 8)
    return [frozenset((x, 239 - y) for y, x in f if 0 <= y < 240 and 0 <= x < 400) for f in c.frames], c


def keyc():
    """KEYC as it is in the listing: LBL "N08" to its RTN"""
    L = R.lines(NEW)
    i = L.index('LBL "N08"')
    return L[i:L.index('RCLS R.00', i) + 2]          # to the RTN after RCLS (the one after FC? 16 is the C47 exit)


def model_steps():
    """ALMA47's start, the model once a run: CF 16 ... SF 16 (VERS, "R47" at position 0 sets flag 16)"""
    L = R.lines(NEW)
    i = L.index('CF 16')
    return L[i:L.index('SF 16', i) + 1]


def firmware():
    cases = {'C47': {51: 51, 61: 61, 71: 71, 85: 85, 43: 43, 72: 72},
             'R47': {51: 41, 61: 51, 71: 61, 85: 85, 43: 43, 72: 72}}
    for model, t47 in T47.items():
        if not os.path.exists(t47):
            print('  --    no %s t47 (%s): firmware test skipped' % (model, t47))
            continue
        with tempfile.TemporaryDirectory() as d:
            src, p47 = os.path.join(d, 'K.txt'), os.path.join(d, 'K.p47')
            open(src, 'w', encoding='utf-8').write('\n'.join(keyc() + ['END']) + '\n')
            r = subprocess.run(['rejig', '--validate=r47', '-o', p47, src], capture_output=True, text=True)
            if r.returncode:
                ok(False, 'rejig KEYC: %s' % (r.stderr or r.stdout))
                continue
            os.symlink(os.path.join(os.path.dirname(t47), 'res'), os.path.join(d, 'res'))
            got, stack = {}, True
            for k in cases[model]:
                # SF 16 first: the start of ALMA47 must clear it again on a C47
                prog = ['LBL "T"', 'SSIZE8', 'SF 16'] + model_steps() + [str(k), 'STO 17', '8', '7', '6', '5', '4', '3', '2', '1',
                        'XEQ "N08"', 'RTN', 'END']
                open(os.path.join(d, 'T.txt'), 'w', encoding='utf-8').write('\n'.join(prog) + '\n')
                subprocess.run(['rejig', '--validate=r47', '-o', os.path.join(d, 'T.p47'), os.path.join(d, 'T.txt')],
                               check=True, capture_output=True)
                r = subprocess.run([t47, '--reset', '-e', 'readp K.p47; readp T.p47; xeq T; '
                                    'puts "R17=[reg 17] S=[reg X] [reg Y] [reg Z] [reg T] [reg A] [reg B] [reg C] [reg D]"'],
                                   cwd=d, capture_output=True, text=True, timeout=120)
                line = next((l for l in r.stdout.split('\n') if l.startswith('R17=')), '')
                if not line:
                    ok(False, '%s key %d: no answer (%s)' % (model, k, (r.stdout + r.stderr)[-200:]))
                    continue
                got[k] = int(line.split()[0][4:])
                stack &= line.split('S=')[1].split() == ['1', '2', '3', '4', '5', '6', '7', '8']
            ok(got == cases[model] and stack, '%s firmware, real VERS at the start (flag 16), KEYC %s, the stack kept %s'
               % (model, ' '.join('%d->%d' % kv for kv in sorted(got.items())), '' if stack else '(NOT)'))


def main():
    print('== the one ALMA47 for the C47 and the R47 (%s)' % os.path.relpath(R.ONE, ROOT))
    C = R.lines(OLD)
    O = R.lines(NEW)
    dc, do = C.index('LBL "DEL47"'), O.index('LBL "DEL47"')
    ok(O[:do] == R.FW.alma47(R.cubic(R.one(C[:dc]))) and O[do:] == R.B.steps_of(R.B.del47_check(R.B.FOLDER + '/')),
       'the listing: v2.5.0\'s C47 ALMA47 with XEQ "N08" after the 3 key reads and KEYC, the cubic tables (CLD, '
       'tests/test_one_cubic.py), the firmware glyphs in PSYB (tools/fwglyphs47.py; %+d steps), DEL47 that checks its READP' % (do - dc))
    P = R.B.strip_p47u(R.lines(os.path.join(R.ONE, 'p47u', 'ALMA47.p47u')))
    ok(P == O, 'p47u/ALMA47.p47u: the same steps')
    firmware()
    Cn = nav(R.FW.alma47(C))                  # v2.5.0 with the same glyphs: KEYC changes no pixel
    cases = [('FULL', ('2026.1004', '9.30', '25.20', '55.12'), None), ('FAST', ('2027.0315', '3.30', '-33.54', '18.25'), 3)]
    for init, (dt, ut, la, lo), tz in cases:
        inp = (('DATE', dt), ('UTC', ut), ('LAT', la), ('LON', lo))
        seqs = [(['up', 'down', 'down', 43, 'up', 1, '+', 0], 'menu: arrows, +/-, ALMANAC')]
        seqs += [([p, 'up', 'down', 'down', 43, '+', 0], 'view %d: arrows, +/-' % p) for p in range(1, 9)]
        for seq, what in seqs:
            ck = [C47K[k] if k in C47K else k for k in seq]
            a, ca = run(Cn, ck, init, inp, tz)
            for model, typ, K in (('C47', 'C47', C47K), ('R47', 'R47', R47K)):
                b, cb = run(nav(O, typ), [K[k] if k in K else k for k in seq], init, inp, tz)
                ok(a == b and len(a) > 1 and cb.s == ca.s and cb.lastx == ca.lastx,
                   '%s %s %s: %s keys, %s, %d screens pixel for pixel v2.5.0' % (init, dt, la, model, what, len(b)))
        On = nav(O, 'R47')
        a, _ = run(On, [C47K[1], C47K['+'], C47K[0]], init, inp, tz)
        b, _ = run(On, [51, C47K[1], C47K['+'], C47K[0]], init, inp, tz)
        ok(a[-2] == b[-2], '%s %s: R47 keys, XEQ (51) then ALMANAC: the same hour' % (init, dt))
    print('%d failed' % bad if bad else 'ALL OK')
    return bad


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
