#!/usr/bin/env python3
"""cubic47.py - the cubic almanac tables (status C) for IMPORTr: one .d47 file a year or a half year.

  python3 tools/almanac/cubic47.py 2027            -> build/data/ALC2027.d47 (1 Jan 2027 - 1 Jan 2028)
  python3 tools/almanac/cubic47.py 2027 H1         -> build/data/ALC27H1.d47 (1 Jan - 1 Jul 2027)
  python3 tools/almanac/cubic47.py 2027 H2         -> build/data/ALC27H2.d47 (1 Jul 2027 - 1 Jan 2028)
  python3 tools/almanac/cubic47.py 2027 --out DIR

The values come from python/native/c47astro.py, the same series as the C47 programs, at equal steps (UT1):
  CSU  the Sun, 4 days:      SHA, Dec, SD (arcmin), dpsi (arcsec, for GHA Aries), and the series' heliocentric
                             L, B (rad), R (au) of the Earth: SUNA takes them when the series are deleted (flag 14)
  CVE      Venus, 2 days:     SHA, Dec, HP (arcmin); fast near inferior conjunction (4 days: 0.12' off)
  CMA      Mars, 4 days:      SHA, Dec, HP
  CJU CSA  Jupiter, Saturn, 8 d: SHA, Dec, HP
The Moon has no table: MOON keeps its series (NAVINIT_FAST: ML MB MCL MCB, 25 KB for 2026-2030). A cubic year of it
(6 hours) would be 70 KB, and the C47's RCLEL copies the whole matrix it reads (callByIndexedMatrix), which needs
about 2.1 x the matrix free: 147 KB, more than the DM42n has left with the program and the other tables.
Row 1 of each matrix: the JD of the first node, the step (days), the nodes N (the rest 0). The rows 2 ... N + 1 are
the nodes; one node before the period and two after it, so the 4-point (cubic Lagrange) interpolation of TGET's
cubic part (flag 13) has its nodes on both sides at every time of the period. The SHA is unwrapped (it may leave
0-360: TGET adds GHA Aries and takes MOD 360). GHA Aries is the formula (GMST) + dpsi cos(eps) from CSU.
Errors of the interpolation against the series, 2026-2035 every 3 hours: below 0.02' (Venus 0.008', Jupiter
0.027'... see tests/test_ephem.py for the comparison with JPL DE421)."""
import argparse, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'python', 'native'))
import c47astro as A

STEPS = {'CSU': 4.0, 'CVE': 2.0, 'CMA': 4.0, 'CJU': 8.0, 'CSA': 8.0}   # Venus 2 d: 4 d left 0.12' at inferior conjunction
PLANET = {'CVE': 1, 'CMA': 2, 'CJU': 3, 'CSA': 4}


def values(name, j):
    """The columns of the matrix name at JD j (UT1)."""
    s = A.Sun(j)
    if name == 'CSU':
        tau = s.T / 10.0
        return [(s.gha - s.aries) % 360.0, s.dec, s.sd, s.dpsi, A._ser(A.VL, tau), A._ser(A.VB, tau), A._ser(A.VR, tau)]
    g, d, sha, hp = A.planet(s, PLANET[name])
    return [sha, d, hp]


def unwrap(col, turn=360.0):
    out = [col[0]]
    for v in col[1:]:
        out.append(out[-1] + (v - out[-1] + turn / 2) % turn - turn / 2)
    return out


def matrix(name, j1, j2):
    """Header row + the nodes from j1 - step to j2 + 2 steps (at least)."""
    h = STEPS[name]
    n = int((j2 - j1) / h + 1e-9) + 4
    j0 = j1 - h
    rows = [values(name, j0 + k * h) for k in range(n)]
    cols = list(zip(*rows))
    cols[0] = unwrap(list(cols[0]))
    if name == 'CSU':
        cols[4] = unwrap(list(cols[4]), 2 * math.pi)                 # L: any whole turns (SUNA takes MOD 360)
    rows = [list(r) for r in zip(*cols)]
    head = [j0, h, n] + [0] * (len(rows[0]) - 3)
    return [head] + rows


def fmt(v):
    if v == int(v) and abs(v) < 1e15:
        return str(int(v))
    return ('%.10f' % v).rstrip('0')


def period(year, half):
    if half == 'H1':
        return A.jd(year, 1, 1), A.jd(year, 7, 1), 'ALC%02dH1' % (year % 100)
    if half == 'H2':
        return A.jd(year, 7, 1), A.jd(year + 1, 1, 1), 'ALC%02dH2' % (year % 100)
    return A.jd(year, 1, 1), A.jd(year + 1, 1, 1), 'ALC%d' % year


def write(year, half=None, out=None):
    j1, j2, base = period(year, half)
    out = out or os.path.join(ROOT, 'build', 'data')
    os.makedirs(out, exist_ok=True)
    mats = {name: matrix(name, j1, j2) for name in STEPS}
    L = ['DATA_FILE_REVISION', '0', 'NAMED_VARIABLES', str(len(mats))]
    for name, m in mats.items():
        L += [name, 'Rema', '%d %d' % (len(m), len(m[0]))] + ['\t'.join(fmt(v) for v in r) for r in m]
    path = os.path.join(out, base + '.d47')
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(L) + '\n')
    n = sum(len(m) * len(m[0]) for m in mats.values())
    return path, n, mats


def lag4(m, j, col):
    """The cubic value of column col (0-based) of the matrix m at JD j, as TGET's cubic part: None outside."""
    j0, h, n = m[0][0], m[0][1], int(m[0][2])
    q = (j - j0) / h
    k = int(q) if q >= 0 else -1
    if k < 1 or k > n - 3:
        return None
    t = q - k
    w = (-t * (t - 1) * (t - 2) / 6, (t + 1) * (t - 1) * (t - 2) / 2, -(t + 1) * t * (t - 2) / 2,
         (t + 1) * t * (t - 1) / 6)
    return sum(w[i] * m[k + i][col] for i in range(4))           # rows k ... k + 3 = the nodes k - 1 ... k + 2


def aries(mats, j):
    """GHA Aries as TGET's cubic part: GMST + dpsi cos(eps0), eps0 the mean obliquity."""
    d = j - 2451545.0
    eps = 23.4392911 - 0.0130042 * d / 36525.0
    eq = lag4(mats['CSU'], j, 3) / 3600.0 * math.cos(math.radians(eps))
    return (280.46061837 + 360.98564736629 * d + (d / 36525.0) ** 2 * 0.000387933 + eq) % 360.0


def get(mats, j, body):
    """TGET with flag 13: body 0 Sun, 1-4 Venus Mars Jupiter Saturn, 6 Aries -> (gha, dec), 7 the Earth's
    heliocentric (L, B, R) for SUNA, or None outside, and always for 5 the Moon (MOON takes its series)."""
    if body == 5 or lag4(mats['CSU'], j, 3) is None:
        return None
    if body == 7:
        return tuple(lag4(mats['CSU'], j, c) for c in (4, 5, 6))
    ar = aries(mats, j)
    if body == 6:
        return ar, 0.0
    m = mats[('CSU', 'CVE', 'CMA', 'CJU', 'CSA')[body]]
    sha = lag4(m, j, 0)
    if sha is None:
        return None
    return (ar + sha) % 360.0, lag4(m, j, 1)


def check(mats, j1, j2, n=400):
    """The largest difference, arcmin, between the cubic tables and the series at n times of the period."""
    import random
    rnd = random.Random(47)
    worst = {}
    for _ in range(n):
        j = j1 + rnd.random() * (j2 - j1)
        s = A.Sun(j)
        ref = {0: (s.gha, s.dec), 6: (s.aries, 0.0)}
        for p in (1, 2, 3, 4):
            g, d, _, _ = A.planet(s, p)
            ref[p] = (g, d)
        for b, r in ref.items():
            v = get(mats, j, b)
            e = worst.setdefault(b, [0.0] * len(r))
            e[0] = max(e[0], abs((v[0] - r[0] + 180.0) % 360.0 - 180.0) * 60)
            e[1] = max(e[1], abs(v[1] - r[1]) * 60)
    return worst


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('year', type=int)
    ap.add_argument('half', nargs='?', choices=('H1', 'H2'))
    ap.add_argument('--out')
    ap.add_argument('--check', action='store_true', help='compare with the series (arcmin)')
    a = ap.parse_args()
    path, n, mats = write(a.year, a.half, a.out)
    print('%s: %d numbers (about %.0f KB in the C47: 16 bytes a number)' % (path, n, n * 16 / 1024))
    if a.check:
        j1, j2, _ = period(a.year, a.half)
        names = ('Sun', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Moon', 'Aries')
        for b, e in sorted(check(mats, j1, j2).items()):
            print('  %-8s GHA %.4f\'  Dec %.4f\'' % (names[b], e[0], e[1]))
