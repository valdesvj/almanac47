#!/usr/bin/env python3
"""update47.py - five more years for Almanac 47 on the C47 / R47: a new NAVINIT FAST and the cubic tables of each year.

  python3 tools/update47.py 2031            -> build/update47/2031-2035/  (NAVINIT FAST 2031-2035, ALC2031 ... ALC2035)
  python3 tools/update47.py 2031 3          -> 2031-2033
  python3 tools/update47.py 2031 --out DIR

NAVINIT FAST (the series ALMA47 always has in memory) is a fit of the FULL series (VSOP87, valid 2000-2050) to a
few years: outside them the screens show X. The cubic tables (DATA/ALCyyyy.d47, status C) are one file a year,
used by ALMA47 by itself when the file of the date's year is on the disk. Both come from the same series as the
programs, so any period inside 2000-2050 can be made; the Moon keeps its own series (MATM), valid at any date.

The folder written is laid out as the calculator's disk:
  PROGRAMS/ALMA47/NAVINIT.p47   NAVINIT FAST for the new period (+ NAVINIT.txt, its listing)
  DATA/ALCyyyy.d47              the cubic tables, one file a year
  README.txt                    how to install it
  fast_series.json              the fit, to check it against JPL DE421 (not for the calculator):
      FAST_JSON=build/update47/2031-2035/fast_series.json CUBIC_DIR=build/update47/2031-2035/DATA \
      ~/.venvs/almanac47-ephem/bin/python tests/test_ephem.py

The repository's own files (programs/MATF.txt, python/native/fast_series.json, build/c47/NAVINIT_FAST.txt) are not
changed: the fit is written to a temporary folder. Check the result against JPL (tools/almanac/README.md)."""
import argparse, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(HERE, 'almanac')]
import build_disk47 as B                                                      # noqa: E402
import build_navfull as N                                                     # noqa: E402
import cubic47                                                                # noqa: E402

BASE = os.path.join(ROOT, 'build', 'c47', 'NAVINIT_FAST.txt')    # the NAVINIT FAST of the release: LBL 04 is MATF


def navinit(start, years, tmp):
    """NAVINIT FAST for start .. start + years - 1: the release's NAVINIT with LBL 04 (MATF) fitted again"""
    matf = os.path.join(tmp, 'MATF.txt')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'almanac', 'fastseries.py'), str(start), str(years),
                        '-o', matf, '--json', os.path.join(tmp, 'fast.json')], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('fastseries.py failed:\n' + r.stderr[-2000:])
    sys.stderr.write(r.stderr)
    period = '%d-%d' % (start, start + years - 1)
    body = N.compact(open(matf, encoding='utf-8').read().rstrip('\n').split('\n'))
    assert body[0] == 'LBL "MATF"' and body[-1] == 'END', 'MATF.txt changed'
    body = ['𝜋' if l == '3.14159265359' else l for l in body[1:-1] if l != '"FAST SERIES %s"' % period]   # as build_v2.pi
    if body[-1] == 'RTN':
        body = body[:-1]
    L = open(BASE, encoding='utf-8').read().rstrip('\n').split('\n')
    old = re.match(r'"(\d{4}-\d{4})"$', L[L.index('STO "VAL"') - 1]).group(1)
    k = L.index('LBL 04')
    assert L[-2:] == ['RTN', 'END'] and all(not l.startswith('LBL') for l in L[k + 1:]), 'NAVINIT_FAST.txt changed'
    L = L[:k + 1] + body + ['RTN', 'END']
    L = [l.replace(old, period) if l in ('"%s"' % old, '"MATRICES READY: FAST %s"' % old) else l for l in L]
    assert sum(period in l for l in L) == 2, 'the period strings of NAVINIT'
    return period, L, open(os.path.join(tmp, 'fast.json')).read()


README = """Almanac 47 - update %(period)s (tools/update47.py)
=============================================

NAVINIT FAST for %(period)s and the cubic tables of each year (status C).

1. Connect the calculator by USB. Copy:
     PROGRAMS/ALMA47/NAVINIT.p47   over the old one in PROGRAMS/ALMA47/
     DATA/ALCyyyy.d47              into the folder DATA (keep or delete the old years' files)
   Eject the disk.
2. On the calculator: XEQ "DEL47" (removes ALMA47 and its matrices), then load PROGRAMS/ALMA47/INST47.p47
   (I/O, READP) and XEQ "INST47": it runs the new NAVINIT and loads ALMA47 again.
3. XEQ "ALMA47". The header shows C when the table file of the date's year is in DATA, S otherwise (the series
   of NAVINIT, valid %(period)s: outside it the screens show X).

Files: %(files)s
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('start', type=int, help='the first year (1 January)')
    ap.add_argument('years', type=int, nargs='?', default=5)
    ap.add_argument('--out')
    a = ap.parse_args()
    if not (2000 <= a.start and a.start + a.years <= 2050):
        raise SystemExit('the FULL series are valid 2000-2050')
    with tempfile.TemporaryDirectory() as tmp:
        period, L, fit = navinit(a.start, a.years, tmp)
    out = a.out or os.path.join(ROOT, 'build', 'update47', period)
    app, data = os.path.join(out, 'PROGRAMS', B.FOLDER), os.path.join(out, 'DATA')
    os.makedirs(app, exist_ok=True)
    open(os.path.join(app, 'NAVINIT.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    n = B.p47(L, os.path.join(app, 'NAVINIT.p47'))
    open(os.path.join(out, 'fast_series.json'), 'w').write(fit)  # for tests/test_ephem.py (FAST_JSON), not for the calculator
    files = ['PROGRAMS/%s/NAVINIT.p47 (%d steps, %d bytes)' % (B.FOLDER, len(L), n)]
    for y in range(a.start, a.start + a.years):
        path, k, _ = cubic47.write(y, None, data)
        files.append('DATA/%s (%d numbers)' % (os.path.basename(path), k))
    open(os.path.join(out, 'README.txt'), 'w', encoding='utf-8').write(
        README % {'period': period, 'files': '\n       '.join(files)})
    print('%s:\n  %s' % (os.path.relpath(out, ROOT), '\n  '.join(files)))


if __name__ == '__main__':
    main()
