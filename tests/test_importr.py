#!/usr/bin/env python3
"""IMPORTr in the simulator (python/c47sim.py) against t47, the firmware itself: tests/data/IMPTST.txt loads
tests/data/DATA/IMT.d47 (a 2 x 3 matrix MA with 64-bit words and a comma decimal mark, a number VA), then IMPORTr of
a missing file with IGN1ER set (the error ignored, the flag cleared), then of the file with IGN1ER set (the flag
stays). The registers R20-R26 as t47 left them (00.109.06 78c03cf56, 2026-12-28).
    python3 tests/test_importr.py"""
import os, sys
from decimal import Decimal as D
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'python'))
import c47sim

T47 = {'20': D('9708626028980776305282072'), '21': D('-2.25'), '22': D(0), '23': D(1), '24': 'IMT',
       '25': D('11533718717099671552'), '26': D('1.5')}
ok = True
c = c47sim.load([os.path.join(ROOT, 'tests', 'data', 'IMPTST.txt')]); c.datadir = os.path.join(ROOT, 'tests', 'data', 'DATA')
c.run('IMPTST', maxsteps=10 ** 5)
for r, v in T47.items():
    got = c.reg.get(r)
    same = got == v if isinstance(v, str) else isinstance(got, D) and got == v
    print('R%s: t47 %s, simulator %s%s' % (r, v, got, '' if same else '   FAIL'))
    ok &= same
c = c47sim.load([os.path.join(ROOT, 'tests', 'data', 'IMPTST.txt')])        # no DATA folder: the first IMPORTr stops
try:
    c.run('IMPTST', maxsteps=10 ** 5); stopped = False
except ValueError as e:
    stopped = 'cannot read file' in str(e)
print('without the file, IGN1ER clear: the program stops: %s' % stopped)
ok &= stopped
print('OK' if ok else 'FAIL'); sys.exit(0 if ok else 1)
