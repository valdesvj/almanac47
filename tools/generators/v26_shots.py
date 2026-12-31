#!/usr/bin/env python3
"""v26_shots.py - the pictures of the C47 manual for v2.6.0, from the release itself: build/v2.6.0/c47_r47/
(ALMA47 with KEYC, the cubic tables and the firmware's glyphs; NAVINIT FAST) in the C47 simulator (python/c47sim.py),
with the table files of build/v2.6.0/c47_r47/DATA, so the header ends in C as on a calculator that has them.

  docs/c47/   NAV_menu NAV_info NAV_busy_box ALMF_preview HALMH_preview HORZ_axes_night ANIM_preview ALLSKY_preview
              ALMF_LT (the same names, sizes and runs as c47_struct_shots.py), ALMF_series (no table file: S)
  docs/       MOON47.png MOON47_south.png (the LCD look of python/c47view.py): MOON47 v2.6.0, 3 Oct 2026 12:00 UT,
              then key 0 (the view from the south); the phases with the firmware's glyphs, black = the shadow

  python3 tools/build_release_v260.py && python3 tools/generators/v26_shots.py
"""
import os, sys, tempfile
from decimal import Decimal as D

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, 'python'), os.path.join(ROOT, 'python', 'native'), HERE]
import c47sim, c47view, nav_shots as ns                                     # noqa: E402
import c47astro as A                                                       # noqa: E402

REL = os.path.join(ROOT, 'build', 'v2.6.0', 'c47_r47')
APP = os.path.join(REL, 'PROGRAMS', 'ALMA47')
DATA = os.path.join(REL, 'DATA')
OPTS = {'datadir': DATA}
_load = c47sim.load


def load(files):
    """c47sim.load, with the table folder of the run (OPTS['datadir']: DATA, or None for a calculator without it)"""
    c = _load(files)
    c.datadir = OPTS['datadir']
    return c


def lines(f):
    return [l for l in open(f, encoding='utf-8').read().split('\n') if l.strip()]


def listings(tmp):
    """ALMA47 as "NAV" and NAVINIT as "INIT", the labels nav_shots runs"""
    alma = lines(os.path.join(APP, 'ALMA47.txt'))
    assert alma[0] == 'LBL "ALMA47"'
    init = lines(os.path.join(ROOT, 'build', 'c47', 'NAVINIT_FAST.txt'))
    assert init[0] == 'LBL "NAVINIT"'
    nav, ini = os.path.join(tmp, 'NAV.txt'), os.path.join(tmp, 'INIT.txt')
    open(nav, 'w', encoding='utf-8').write('\n'.join(['LBL "NAV"'] + alma[1:]) + '\n')
    open(ini, 'w', encoding='utf-8').write('\n'.join(['LBL "INIT"'] + init[1:]) + '\n')
    return nav, ini


def box_split(path):
    """the box at the start in a frame of its own: the first PAUSE 0 of ALMA47's program becomes PAUSE 2"""
    progs = _split(path)
    if path == ns.NAV:
        nav = progs[0]
        nav[nav.index('PAUSE 0')] = 'PAUSE 2'
    return progs


_split = ns.split


def moon(keys):
    """MOON47 v2.6.0 at 3 Oct 2026 12:00 UT (no TZ: the clock is UT): the frames, as (x, row)"""
    t = tempfile.mkdtemp()
    files = []
    for i, pr in enumerate(_split(os.path.join(APP, 'MOON47.txt'))):
        f = os.path.join(t, 'p%d.txt' % i)
        open(f, 'w', encoding='utf-8').write('\n'.join(pr) + '\n')
        files.append(f)
    c = _load(files)
    c.clock = A.jd(2026, 10, 3, 12.0)
    c.s = [D(0)] * 4
    c.frames, c.pix, c.keys, c.maxpauses = [], [], list(keys), 2
    try:
        c.run('MOON47', maxsteps=10 ** 8)
    except StopIteration:
        pass
    return [{(x, 239 - y) for y, x in f if 0 <= y < 240 and 0 <= x < 400} for f in c.frames]


def main():
    tmp = tempfile.mkdtemp()
    ns.NAV, ns.INIT = listings(tmp)
    ns.DOCS = os.path.join(ROOT, 'docs', 'c47')
    c47sim.load = load
    grey = dict(scale=2, on=20, off=220, mode='L')
    view = dict(scale=3, on=(0, 0, 0), off=(255, 255, 255), mode='RGB')
    ns.save(ns.run(ns.MENU_CASE, [82])[0], 'NAV_menu', **grey)
    ns.save(ns.run(ns.MENU_CASE, [ns.INFO_KEY, 85, 82])[1], 'NAV_info', **grey)
    ns.split = box_split
    ns.save(ns.run(ns.MENU_CASE, [82])[0], 'NAV_busy_box', **grey)
    ns.split = _split
    for name, key in ns.VIEWS.items():
        if key == 74:
            ns.save(ns.run(ns.VIEW_CASE, [key], maxpauses=3, keyskip=True)[2], name, **view)
        else:
            ns.save(ns.run(ns.VIEW_CASE, [key, 85, 82])[1], name, **view)
    ns.save(ns.run(ns.VIEW_CASE, [ns.VIEWS['ALMF_preview'], 85, 82], regs={'TZ': 3, 'TZLT': 1})[1], 'ALMF_LT', **view)
    OPTS['datadir'] = None                                          # no table file: the series, S
    ns.save(ns.run(ns.VIEW_CASE, [ns.VIEWS['ALMF_preview'], 85, 82])[1], 'ALMF_series', **view)
    c47sim.load = _load
    fr = moon([82, 85])
    assert len(fr) >= 2, 'MOON47: %d frames' % len(fr)
    for f, name in ((fr[0], 'MOON47'), (fr[1], 'MOON47_south')):
        p = os.path.join(ROOT, 'docs', name + '.png')
        c47view.write_png(p, *c47view.render_rgb(f))
        print('docs/%s.png' % name)


if __name__ == '__main__':
    main()
