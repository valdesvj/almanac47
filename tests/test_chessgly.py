#!/usr/bin/env python3
"""The chess glyphs in ATEXT (GRFNT 20, 21, 30, 31; GRMOD 0, 2, 3) in the simulator (python/c47sim.py with
stdfont.py and numfont.py) against t47, the firmware itself: tests/data/CHESSGLY.txt and its screen in t47,
tests/data/CHESSGLY_t47.png (tools/generators/mknumfont.py writes both numfont.py and the picture). Pixel for pixel.
    python3 tests/test_chessgly.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'python'))
import c47sim
from PIL import Image

c = c47sim.load([os.path.join(ROOT, 'tests', 'data', 'CHESSGLY.txt')]); c.ws = 64; c.steps = 0
c.run('CHGLY', maxsteps=10 ** 6)
sim = {(x, 239 - y) for y, x in c.snaps[-1] if 0 <= x < 400 and 0 <= y < 240}
im = Image.open(os.path.join(ROOT, 'tests', 'data', 'CHESSGLY_t47.png')).convert('L'); px = im.load()
real = {(x, y) for x in range(400) for y in range(240) if px[x, y] < 128}
print('CHESSGLY: %d pixels in t47, %d only in t47, %d only in the simulator' % (len(real), len(real - sim), len(sim - real)))
if real != sim:
    print('FAIL'); sys.exit(1)
print('OK')
