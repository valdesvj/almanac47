#!/usr/bin/env python3
"""mknumfont.py - python/numfont.py: the chess glyphs of ATEXT in GRFNT 30 and 31 (the numeric font) for the simulator.

GRFNT 30 and 31 draw the numericFont scaled by the firmware (screen.c: stdnumEnlarge, numHalf), so the bitmaps are not
read from rasterFontsData.c: t47 (the C47 simulator built with the T47 DSL, make simc47 t47) draws every glyph with
ATEXT at x 100, row 100 and SNAP writes the screen; the pixels are kept relative to that point, with the advance (the
X that ATEXT leaves). The glyphs: the twelve chess pieces U+2654-U+265F (♔-♟, firmware 61d97c955 and later).
It also runs tests/data/CHESSGLY.txt in t47 and writes its screen, tests/data/CHESSGLY_t47.png: the reference of
tests/test_chessgly.py. Run it after a firmware update changes the fonts.

  python3 tools/generators/mknumfont.py ~/opt/c43-orig/build.sim.t47/src/c47-gtk/c47
"""
import os, re, subprocess, sys, tempfile
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'python', 'numfont.py')
TEST = os.path.join(ROOT, 'tests', 'data', 'CHESSGLY.txt')
FONTS = (30, 31)
CODES = range(0x2654, 0x2660)
X0 = Y0 = 100

PROGRAM = """LBL 'GLY'
  CLLCD
  RCL 00 GRFNT DROP𝑥
  0 GRMOD DROP𝑥
  '' STO 02
  RCL 01 x→α 02 DROP𝑥
  100 100 ATEXT 02
  SNAP
  RTN
"""


def capture(t47):
    """{font: {C47 code: (advance, x0, y0, w, rows)}} from t47: x0, y0 the left column and the bottom row of the glyph
    relative to the ATEXT point, rows top to bottom, bit w - 1 the left column."""
    tmp = tempfile.mkdtemp()
    open(os.path.join(tmp, 'G.p47u'), 'w', encoding='utf-8').write(PROGRAM)
    subprocess.run(['rejig', '-o', 'G.p47', 'G.p47u'], cwd=tmp, check=True)
    script = ['readp G.p47']
    for f in FONTS:
        for u in CODES:
            script += ['reg 00 %d' % f, 'reg 01 %d' % u, 'iofile g%d_%d.bmp' % (f, u), 'xeq GLY',
                       'puts "ADV %d %d [reg X]"' % (f, u)]
    out = subprocess.run([t47, '--headless', '--reset', '--exec', '; '.join(script)], cwd=tmp,
                         capture_output=True, text=True, timeout=300).stdout
    adv = {(int(f), int(u)): int(x) - X0 for f, u, x in re.findall(r'^ADV (\d+) (\d+) (\d+)$', out, re.M)}
    res = {}
    for f in FONTS:
        res[f] = {}
        for u in CODES:
            im = Image.open(os.path.join(tmp, 'g%d_%d.bmp' % (f, u))).convert('L'); px = im.load()
            on = [(x - X0, 239 - y - Y0) for x in range(im.width) for y in range(im.height) if px[x, y] < 128]
            if not on or (f, u) not in adv:
                raise SystemExit('GRFNT %d U+%04X: nothing drawn (firmware without the chess glyphs?)' % (f, u))
            xs = [p[0] for p in on]; ys = [p[1] for p in on]
            x0, y0, w, h = min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
            rows = [sum(1 << (w - 1 - (x - x0)) for x, y in on if y == yy) for yy in range(y0 + h - 1, y0 - 1, -1)]
            res[f][0xA000 + u - 0x2000] = (adv[(f, u)], x0, y0, w, rows)
    return res


def reference(t47):
    """tests/data/CHESSGLY_t47.png: the screen of CHESSGLY.txt (its SNAP) in t47, black on white."""
    tmp = tempfile.mkdtemp()
    subprocess.run(['rejig', '--validate=r47', '-o', os.path.join(tmp, 'CHGLY.p47'), TEST], check=True)
    subprocess.run([t47, '--headless', '--reset', '--exec', 'readp CHGLY.p47; iofile s.bmp; xeq CHGLY'], cwd=tmp,
                   capture_output=True, timeout=300)
    im = Image.open(os.path.join(tmp, 's.bmp')).convert('L').point(lambda v: 0 if v < 128 else 255).convert('1')
    im.save(TEST[:-4] + '_t47.png')


if __name__ == '__main__':
    reference(sys.argv[1])
    G = capture(sys.argv[1])
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write('"""numfont.py - the chess glyphs of ATEXT in GRFNT 30 and 31 (the numericFont as the firmware scales it:\n'
                 'stdnumEnlarge, numHalf), drawn by t47 (tools/generators/mknumfont.py, do not edit by hand).\n'
                 'NUM[font][C47 code] = (advance, x0, y0, w, rows): x0 the left column and y0 the bottom row of the glyph\n'
                 'relative to the ATEXT point (X, Y), rows top to bottom, bit w - 1 = the left column.\n'
                 'LINE: the line height of the font (aTextLineHeights)."""\n\n')
        fh.write('LINE = {30: 32, 31: 24}\n\nNUM = {\n')
        for f in FONTS:
            fh.write('    %d: {\n' % f)
            for k in sorted(G[f]):
                fh.write('        0x%04x: %r,  # %s\n' % (k, G[f][k], chr(k - 0xA000 + 0x2000)))
            fh.write('    },\n')
        fh.write('}\n')
    print('%d glyphs' % sum(len(v) for v in G.values()))
