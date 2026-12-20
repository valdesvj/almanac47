#!/usr/bin/env python3
"""test_v241_keys.py - v2.4.1's one ALMA47 for the C47 and the R47 (tools/build_release_v241.py, build/v2.4.1/c47_r47/):

  1. the listing is v2.4.0's C47 ALMA47 with XEQ "N08" after its three key reads and KEYC at the end of WPLS, nothing
     else; the p47u is the listing; MOON47 is v2.4.0's
  2. c47sim (no KTYP: the step is 11 or 12 here), on the menu and on each view 1-8 (the arrows, +/-, + and 0), every
     screen, the stack and LASTx:
       C47 keys (11)                 pixel for pixel v2.4.0's C47 ALMA47 with the C47 keys
       R47 keys (12, up 61, down 71) pixel for pixel v2.4.0's C47 ALMA47 with the C47 keys, and v2.4.0's R47 build
                                     with the R47 keys: both versions in one
     on the R47 XEQ (51) moves no hour
  3. the firmware (t47 --reset -e, the C47 and the R47 builds; C47T47 / R47T47 or the defaults of test_one_keys):
     KEYC with the real KTYP turns each key code as it should, the stack (8 levels) kept

  python3 tools/build_release_v241.py && python3 tests/test_v241_keys.py
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tests'), os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'python')]
import test_one_keys as T                                                     # noqa: E402
import build_release_v241 as R                                                # noqa: E402

V240 = os.path.join(ROOT, 'build', 'v2.4.0')
OLD = os.path.join(V240, 'c47', 'ALMA47.txt')
OLD_R47 = os.path.join(V240, 'r47', 'ALMA47.txt')
NEW = os.path.join(R.ONE, 'ALMA47.txt')
ok, nav, run, C47K, R47K = T.ok, T.nav, T.run, T.C47K, T.R47K


def main():
    print('== v2.4.1: the one ALMA47 for the C47 and the R47 (%s)' % os.path.relpath(R.ONE, ROOT))
    C, C4, O = R.lines(OLD), R.lines(OLD_R47), R.lines(NEW)
    ok(O == R.R6.one(C), 'the listing: v2.4.0\'s C47 ALMA47 with XEQ "N08" after the 3 key reads and KEYC (%d steps more)'
       % (len(O) - len(C)))
    P = R.R6.B.strip_p47u(R.lines(os.path.join(R.ONE, 'p47u', 'ALMA47.p47u')))
    ok(P == O, 'p47u/ALMA47.p47u: the same steps')
    ok(R.lines(os.path.join(R.ONE, 'MOON47.txt')) == R.lines(os.path.join(V240, 'c47', 'MOON47.txt')), 'MOON47: v2.4.0\'s')
    ok(os.path.exists(os.path.join(R.ONE, 'ALMA47.p47')), 'ALMA47.p47 built (rejig --validate=r47)')
    T.NEW = NEW                                     # T.firmware() reads KEYC from this listing
    T.firmware()
    Cn, Rn = nav(C), nav(C4)
    cases = [('FULL', ('2026.1004', '9.30', '25.20', '55.12'), None), ('FAST', ('2027.0315', '3.30', '-33.54', '18.25'), 3)]
    for init, (dt, ut, la, lo), tz in cases:
        inp = (('DATE', dt), ('UTC', ut), ('LAT', la), ('LON', lo))
        seqs = [(['up', 'down', 'down', 43, 'up', 1, '+', 0], 'menu: arrows, +/-, ALMANAC')]
        seqs += [([p, 'up', 'down', 'down', 43, '+', 0], 'view %d: arrows, +/-' % p) for p in range(1, 9)]
        for seq, what in seqs:
            ck = [C47K.get(k, k) for k in seq]
            rk = [R47K.get(k, k) for k in seq]
            a, ca = run(Cn, ck, init, inp, tz)
            r, cr = run(Rn, rk, init, inp, tz)
            ok(a == r and cr.s == ca.s and cr.lastx == ca.lastx,
               '%s %s %s: v2.4.0 C47 and R47 builds agree, %s' % (init, dt, la, what))
            for model, typ, keys in (('C47', 11, ck), ('R47', 12, rk)):
                b, cb = run(nav(O, typ), keys, init, inp, tz)
                ok(a == b and len(a) > 1 and cb.s == ca.s and cb.lastx == ca.lastx,
                   '%s %s %s: %s keys, %s, %d screens pixel for pixel v2.4.0' % (init, dt, la, model, what, len(b)))
        On = nav(O, 12)
        a, _ = run(On, [C47K[1], C47K['+'], C47K[0]], init, inp, tz)
        b, _ = run(On, [51, C47K[1], C47K['+'], C47K[0]], init, inp, tz)
        ok(a[-2] == b[-2], '%s %s: R47 keys, XEQ (51) then ALMANAC: the same hour' % (init, dt))
    print('%d failed' % T.bad if T.bad else 'ALL OK')
    return T.bad


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
