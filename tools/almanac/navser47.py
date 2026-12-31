#!/usr/bin/env python3
"""navser47.py - NAVSER.d47: the series of NAVINIT_FAST for IMPORTr, when the cubic tables do not cover the date.

  python3 tools/almanac/navser47.py              -> build/data/NAVSER.d47 (from build/NAVINIT_FAST.txt)
  python3 tools/almanac/navser47.py --init FILE  -> from another NAVINIT (build/NAVINIT_FULL.txt: 2000-2050)
  python3 tools/almanac/navser47.py --out DIR

INIT of the NAVINIT runs in the C47 simulator (python/c47sim.py); the file holds the matrices of the Sun and the
planets (VL VB VR EEL ... SAR), the ones CLD deletes when a cubic table file is loaded (flag 14). The Moon's series
(ML MB MCL MCB: MOON has no cubic table) and ST NU ALMC ALMQ stay in the calculator. The FAST series are valid for their period (the VL header:
first and end JD); outside it SUNA sets flag 12 (X on the screens), as with NAVINIT_FAST."""
import argparse, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'python'))
import c47sim

SERIES = ('VL', 'VB', 'VR', 'EEL', 'EEB', 'EER', 'VNL', 'VNB', 'VNR', 'MAL', 'MAB', 'MAR',
          'JUL', 'JUB', 'JUR', 'SAL', 'SAB', 'SAR')


def fmt(v):
    """The value as written in the NAVINIT (Decimal), or the shortest exact float."""
    if hasattr(v, 'normalize'):
        return format(v.normalize(), 'f') if v == v.to_integral_value() else str(v)
    v = float(v)
    return str(int(v)) if v == int(v) and abs(v) < 1e15 else repr(v)


def write(init=None, out=None):
    init = init or os.path.join(ROOT, 'build', 'NAVINIT_FAST.txt')
    c = c47sim.load([init])
    c.run('INIT', maxsteps=10 ** 8)
    L = ['DATA_FILE_REVISION', '0', 'NAMED_VARIABLES', str(len(SERIES))]
    n = 0
    for name in SERIES:
        m = c.mats[name]
        L += [name, 'Rema', '%d %d' % (len(m), len(m[0]))] + ['\t'.join(fmt(v) for v in r) for r in m]
        n += len(m) * len(m[0])
    out = out or os.path.join(ROOT, 'build', 'data')
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, 'NAVSER.d47')
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(L) + '\n')
    return path, n, {k: c.mats[k] for k in SERIES}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--init')
    ap.add_argument('--out')
    a = ap.parse_args()
    path, n, _ = write(a.init, a.out)
    print('%s: %d numbers (about %.0f KB in the C47)' % (path, n, n * 16 / 1024))
