#!/usr/bin/env python3
"""test_cubic.py - the cubic almanac tables (status C): tools/almanac/cubic47.py, CLD and TGET's cubic part.

  1. cubic47.py writes build/data/ALC2027.d47 (the Sun and the planets; the Moon keeps its series); its cubic values
     against the series (python/native/c47astro.py, the same series as the C47 programs): below 0.02' (GHA, Dec).
  2. The C47 simulator (python/c47sim.py, IMPORTr as the firmware: tests/test_importr.py): CLD "ALC2027" loads the
     file (flags 10 and 13 set, X the name); TGET for 6 bodies (not the Moon: X = -1) at 60 times of 2027 = cubic47.get (1E-6 deg);
     the Moon and outside the file X = -1; CLD of a missing file: X "NO FILE", flag 13 clear, the TBL tables untouched.
  4. The switch: CLD deletes the Sun and planet series (flag 14; the Moon's stay), SUNA PLAN from the tables, MOON from
     its series; another year loads its file (CAUT), no file: the series from NAVSER.d47 (tools/almanac/navser47.py),
     a year tried once; no NAVSER: a STOP. A table that did not fit (IMPORTr leaves it 0): CLD keeps none, "NO FILE".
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
    check(e[0] < 0.02 and e[1] < 0.02, '%-7s GHA %.4f\'  Dec %.4f\'' % (NAMES[b], e[0], e[1]))
check(n < 2000, 'ALC2027.d47: %d numbers, about %.0f KB in the C47' % (n, n * 16 / 1024))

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
      'CLD "ALC2027": loaded, flags 10 and 13 set, CSU CVE CMA CJU CSA')
fm = {k: [[float(v) for v in r] for r in c.mats[k]] for k in cubic47.STEPS}       # the values as read from the file
rnd = random.Random(13); dmax = 0.0; steps = []
for i in range(60):
    j = J1 + rnd.random() * (J2 - J1)
    for b in (0, 1, 2, 3, 4, 6):
        st0 = c.steps
        s = run('TGET', j, b)
        steps.append(c.steps - st0)
        ref = cubic47.get(fm, j, b)
        dmax = max(dmax, adiff(float(s[0]), ref[0]) / 60, abs(float(s[1]) - ref[1]))
# 1E-6 deg: Python's floats hold a JD near 2.46E6 to about 5E-10 day, and GHA Aries turns 361 deg a day (the C47: 34 digits)
check(dmax < 1e-6, 'TGET (flag 13) = cubic47.get: 6 bodies x 60 times, largest difference %.1e deg; %d-%d steps a call'
      % (dmax, min(steps), max(steps)))
s = run('TGET', A.jd(2029, 3, 1), 2)
check(float(s[0]) == -1, 'outside the file (March 2029): X = -1 (the series then)')
s = run('TGET', A.jd(2027, 5, 1), 5)
check(float(s[0]) == -1, 'the Moon in 2027: X = -1 (MOON takes its series)')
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
    for b in (0, 1, 2, 3, 4, 6):
        T = tb.get(j, b); C = cubic47.get(mats, j, b)
        w = W.setdefault(b, [0.0] * 6)
        for k, (x, y) in enumerate(((C, S[b]), (S[b], T), (C, T))):
            w[2 * k] = max(w[2 * k], adiff(x[0], y[0])); w[2 * k + 1] = max(w[2 * k + 1], abs(x[1] - y[1]) * 60)
print('          C - S (cubic)        S - T (series)       C - T            arcmin: GHA, Dec')
for b in (0, 1, 2, 3, 4, 6):
    w = W[b]
    print('  %-8s %7.4f %7.4f      %7.4f %7.4f      %7.4f %7.4f' % ((NAMES[b],) + tuple(w)))
check(all(W[b][0] < 0.02 and W[b][1] < 0.02 for b in (0, 1, 2, 3, 4, 6)), 'C - S below 0.02\' for every body')

print('== 4. the automatic switch (CAUT, flag 15) and the series deleted (flag 14): SUNA MOON PLAN TGET CLD + NAVINIT_FAST')
import shutil, navser47
data4 = tempfile.mkdtemp(prefix='alc4')
navser47.write(out=data4)
shutil.copy(path, data4)                                       # ALC2027.d47
cubic47.write(2028, out=data4)
c = c47sim.load([os.path.join(ROOT, 'programs', f + '.txt') for f in ('SUNA', 'MOON', 'PLAN', 'TGET', 'CLD')]
                + [os.path.join(ROOT, 'build', 'NAVINIT_FAST.txt')])
c.datadir = data4
c.run('INIT', maxsteps=10 ** 8)
reads = []
imp = c.import_d47
c.import_d47 = lambda fn: (reads.append(os.path.basename(fn)), imp(fn))
SER = navser47.SERIES


def moon(j):
    """MOON in the simulator against the series in Python (FULL): the largest difference (arcmin), flag 11 (tables)."""
    s = run('MOON', j)
    r = A.moon(A.Sun(j))
    return max(adiff(float(s[0]), r[0]), abs(float(s[1]) - r[1]) * 60, abs(float(s[2]) - r[2])), 11 in c.flags


def sun(j):
    """SUNA: R74 apparent longitude, R76 obliquity, R80 GHA Aries (STAR uses them) against Python (arcmin)."""
    run('SUNA', j)
    r = A.Sun(j)
    return max(adiff(float(c.rget(c.regkey('74'))), r.lam), abs(float(c.rget(c.regkey('76'))) - r.eps) * 60, adiff(float(c.rget(c.regkey('80'))), r.aries))


J27, J28, J29 = A.jd(2027, 5, 10, 7.5), A.jd(2028, 2, 3, 21.25), A.jd(2029, 8, 1, 3.0)
s = run('CLD', 'ALC2027')
check(s[0] == 'ALC2027' and {10, 13, 14, 15} <= c.flags and not any(k in c.mats for k in SER),
      'CLD "ALC2027": flags 10 13 14 15, the 18 Sun and planet series deleted (ML MB MCL MCB ST NU ALMC ALMQ kept: %s)'
      % all(k in c.mats for k in ('ML', 'MB', 'MCL', 'MCB', 'ST', 'NU', 'ALMC', 'ALMQ')))
e, t = moon(J27); es = sun(J27)
check(e < 0.05 and not t and es < 0.002, '2027: MOON %.4f\' (its series, flag 11 clear), SUNA R74 R76 R80 %.5f\'' % (e, es))
p2 = run('PLAN', J27, 2); r2 = A.planet(A.Sun(J27), 2)
check(adiff(float(p2[0]), r2[0]) < 0.02 and abs(float(p2[1]) - r2[1]) * 60 < 0.02, 'PLAN Mars 2027 from the cubic tables')
del reads[:]
e, t = moon(J28)
check(e < 0.05 and not t and reads == ['ALC2028.d47'] and 14 in c.flags and float(c.rget(c.regkey('ALY'))) == 2028,
      '2028: CAUT loads ALC2028.d47 by itself (%s, SUNA for MOON), MOON %.4f\', series still deleted' % (reads, e))
os.remove(os.path.join(data4, 'ALC2028.d47'))
del reads[:]
e, t = moon(J29)
check(e < 0.05 and not t and reads == ['NAVSER.d47'] and 14 not in c.flags and all(k in c.mats for k in SER),
      '2029, no ALC2029: the series from NAVSER.d47 (%s), MOON %.4f\' (S, FAST series), flag 14 clear' % (reads, e))
del reads[:]
st0 = c.steps; moon(J29 + 1); n29 = c.steps - st0
check(reads == [], '2029 again: no file read (ALY = 2029), %d steps' % n29)
e, t = moon(J27)
check(e < 0.05 and not t and reads == ['ALC2027.d47'] and 14 in c.flags and not any(k in c.mats for k in SER),
      'back to 2027: ALC2027.d47 again (%s), the series deleted again, MOON %.4f\'' % (reads, e))

# the optimised SUNA of the release builds (tools/navopt_engine.py) without the series: the same values
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import navopt_engine
opt = os.path.join(data4, 'SUNA_OPT.txt')
with open(os.path.join(ROOT, 'programs', 'SUNA.txt'), encoding='utf-8') as fh:
    L = [l.strip() for l in fh if l.strip()]
with open(opt, 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(navopt_engine.suna(L)) + '\n')
c2 = c47sim.load([opt] + [os.path.join(ROOT, 'programs', f + '.txt') for f in ('MOON', 'TGET', 'CLD')]
                 + [os.path.join(ROOT, 'build', 'NAVINIT_FAST.txt')])
c2.datadir = data4
c2.run('INIT', maxsteps=10 ** 8)
c, c1 = c2, c
run('CLD', 'ALC2027')
e, t = moon(J27); es = sun(J27)
check(e < 0.05 and not t and es < 0.002 and 14 in c.flags, 'optimised SUNA (navopt), no series: MOON %.4f\', SUNA %.5f\'' % (e, es))
c = c1

# a table that did not fit: the firmware's IMPORTr leaves the variable as it was (0 here): CLD keeps none
imp2 = c.import_d47


def short(fn):
    imp2(fn)
    if os.path.basename(fn).startswith('ALC'):
        c.mats.pop('CSA', None); c.reg['CSA'] = D(0)


c.import_d47 = short
s = run('CLD', 'ALC2027')
c.import_d47 = imp2
check(s[0] == 'NO FILE' and 13 not in c.flags and not any(k in c.mats or k in c.reg for k in cubic47.STEPS)
      and all(k in c.mats for k in SER),
      'CSA not loaded: X "NO FILE", flag 13 clear, no table kept, the series back from NAVSER')
run('CLD', 'ALC2027')                                          # the tables again, the series deleted
os.remove(os.path.join(data4, 'NAVSER.d47'))
del reads[:]; c.stops[:] = []
try:
    run('MOON', J29)
except Exception:
    pass
check(len(c.stops) >= 1 and 'NAVSER.d47' not in reads, '2029 with no file at all: "NO NAVSER" and STOP (%s)' % reads)
print('ALL OK' if not FAILS else '%d FAIL' % len(FAILS))
sys.exit(1 if FAILS else 0)
