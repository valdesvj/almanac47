#!/usr/bin/env python3
"""test_cubic.py - the cubic almanac tables (status C): tools/almanac/cubic47.py, CLD and TGET's cubic part.

  1. cubic47.py writes build/data/ALC2027.d47; its cubic values against the series (python/native/c47astro.py, the
     same series as the C47 programs): below 0.02' for every body (GHA, Dec), the Moon's HP below 0.001'.
  2. The C47 simulator (python/c47sim.py, IMPORTr as the firmware: tests/test_importr.py): CLD "ALC2027" loads the
     file (flags 10 and 13 set, X the name); TGET for the 7 bodies at 60 times of 2027 = cubic47.get (1E-6 deg);
     outside the file X = -1; CLD of a missing file: X "NO FILE", flag 13 clear, the TBL tables untouched.
  3. The three sources, 2027-01 to 2027-09 (the period of build/TBL_1.txt): S the series, T the Chebyshev tables of
     JPL DE421 (TBL), C the cubic tables of the series: the largest differences C-S, S-T, C-T (arcmin).
    python3 tests/test_cubic.py"""
import os, random, sys, tempfile
from decimal import Decimal as D
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in ('python', os.path.join('python', 'native'), os.path.join('tools', 'almanac')):
    sys.path.insert(0, os.path.join(ROOT, p))
import c47sim, c47astro as A, c47tables, cubic47

FAILS = []
NAMES = ('Sun', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Moon', 'Aries')


def check(ok, what):
    print(('ok    ' if ok else 'FAIL  ') + what)
    if not ok:
        FAILS.append(what)


def adiff(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0) * 60


print('== 1. cubic47.py: ALC2027.d47 against the series')
data = tempfile.mkdtemp(prefix='alc')
path, n, mats = cubic47.write(2027, out=data)
J1, J2 = A.jd(2027, 1, 1), A.jd(2028, 1, 1)
worst = cubic47.check(mats, J1, J2, n=300)
for b, e in sorted(worst.items()):
    lim = (0.02, 0.02, 0.001)
    check(all(x < l for x, l in zip(e, lim)), '%-7s GHA %.4f\'  Dec %.4f\'%s' % (
        NAMES[b], e[0], e[1], '  HP %.5f\'' % e[2] if len(e) > 2 else ''))
check(n < 6000, 'ALC2027.d47: %d numbers, about %.0f KB in the C47' % (n, n * 16 / 1024))

print('== 2. the C47 simulator: CLD and TGET')
c = c47sim.load([os.path.join(ROOT, 'programs', f) for f in ('TGET.txt', 'CLD.txt')])
c.datadir = data


def run(label, *args):
    c.s = [D(0)] * 4; c.lift = True
    for v in args:
        c.push(v if isinstance(v, str) else D(repr(v)))
    c.run(label, maxsteps=10 ** 6)
    return c.s


s = run('CLD', 'ALC2027')
check(s[0] == 'ALC2027' and 10 in c.flags and 13 in c.flags and all(k in c.mats for k in cubic47.STEPS),
      'CLD "ALC2027": loaded, flags 10 and 13 set, CSU CVE CMA CJU CSA CMO')
fm = {k: [[float(v) for v in r] for r in c.mats[k]] for k in cubic47.STEPS}       # the values as read from the file
rnd = random.Random(13); dmax = 0.0; steps = []
for i in range(60):
    j = J1 + rnd.random() * (J2 - J1)
    for b in range(7):
        st0 = c.steps
        s = run('TGET', j, b)
        steps.append(c.steps - st0)
        ref = cubic47.get(fm, j, b)
        got = [float(s[0]), float(s[1])] + ([float(s[2])] if b == 5 else [])
        dmax = max(dmax, adiff(got[0], ref[0]) / 60, abs(got[1] - ref[1]), abs(got[2] - ref[2]) if b == 5 else 0)
# 1E-6 deg: Python's floats hold a JD near 2.46E6 to about 5E-10 day, and GHA Aries turns 361 deg a day (the C47: 34 digits)
check(dmax < 1e-6, 'TGET (flag 13) = cubic47.get: 7 bodies x 60 times, largest difference %.1e deg; %d-%d steps a call'
      % (dmax, min(steps), max(steps)))
s = run('TGET', A.jd(2029, 3, 1), 5)
check(float(s[0]) == -1, 'outside the file (March 2029): X = -1 (the series then)')
c.mats['TSU'] = [[1.0]]
s = run('CLD', 'ALC2031')
check(s[0] == 'NO FILE' and 13 not in c.flags, 'CLD "ALC2031" (no file): X "NO FILE", flag 13 clear')

print('== 3. S series, T Chebyshev tables (JPL DE421, build/TBL_1.txt), C cubic tables: the largest differences')
tb = c47tables.Tables(os.path.join(ROOT, 'build', 'TBL_1.txt'))
rnd = random.Random(3); W = {}
for i in range(400):
    j = J1 + rnd.random() * (A.jd(2027, 9, 30) - J1)
    sun = A.Sun(j)
    S = {0: (sun.gha, sun.dec), 5: A.moon(sun)[:2], 6: (sun.aries, 0.0)}
    for p in (1, 2, 3, 4):
        S[p] = A.planet(sun, p)[:2]
    for b in range(7):
        T = tb.get(j, b); C = cubic47.get(mats, j, b)
        w = W.setdefault(b, [0.0] * 6)
        for k, (x, y) in enumerate(((C, S[b]), (S[b], T), (C, T))):
            w[2 * k] = max(w[2 * k], adiff(x[0], y[0])); w[2 * k + 1] = max(w[2 * k + 1], abs(x[1] - y[1]) * 60)
print('          C - S (cubic)        S - T (series)       C - T            arcmin: GHA, Dec')
for b in range(7):
    w = W[b]
    print('  %-8s %7.4f %7.4f      %7.4f %7.4f      %7.4f %7.4f' % ((NAMES[b],) + tuple(w)))
check(all(W[b][0] < 0.02 and W[b][1] < 0.02 for b in range(7)), 'C - S below 0.02\' for every body')
print('ALL OK' if not FAILS else '%d FAIL' % len(FAILS))
sys.exit(1 if FAILS else 0)
