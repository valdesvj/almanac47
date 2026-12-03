#!/usr/bin/env python3
"""test_struct_src.py - the STRUCT source programs_struct/ (tools/build_struct_src.py) against 18_hourglass.

  1. the source: one program a file, code only (no REM), every program VALID, no GTO of any kind, no partner numbers
     written in it, indented two spaces per open structure; build/dev/struct_src/NAVFULL.txt is the build of it and
     NAVFULL_COMMENTED.txt the same steps with REM lines
  2. every page (FULL, FAST, three dates and places, hour arrows) and the menu's keys pixel for pixel
     build/dev/struct/18_hourglass, the stack clear at the end; how many structures the pages entered
  3. build/forum/ALMA47.p47u (NAV named ALMA47), NAVINIT.p47u, NAVINIT_FULL.p47u, MOON47.p47u (tools/build_forum.py): the
     header, the main label, the same steps, comments only after ';'; build/c47/ (tools/build_release_c47.py)
  4. MOON47 (programs_struct/MOON47.txt, one program): the build, the page pixel for pixel build/dev/moon/1_labels
     and python/moon47.py at 16 dates and time zones, north and south
  5. 16 random dates (2000-2049), times and places (65 S - 65 N), FULL and FAST, pages 1-5 with an hour arrow

  6. programs_struct/next/ (the next version, tools/build_next.py): its build, every page pixel for pixel as v2.2.0
     but its header (as NAV47's top bar: no DR, the position from x 224, the view's name inverted in the middle),
     your stack, LASTx and R00-R06 / R99 kept, keys 1-8 on ALMANAC and SPLIT against python/native; its MOON47
     (programs_struct/next/MOON47.txt) pixel for pixel v2.2.0, your stack, LASTx and R00-R06 / R66-R99 kept

  python3 tests/test_struct_src.py [n]      (n random cases, default 16)
"""
import os, random, re, sys
from decimal import Decimal as D
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'python'), os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tests')]
import c47struct as S                                                # noqa: E402
import build_struct_src as B                                         # noqa: E402

BAD = []
REF = os.path.join(ROOT, 'build', 'dev', 'struct', '18_hourglass', 'NAVFULL.txt')


def ok(cond, what):
    print('  %s  %s' % ('ok  ' if cond else 'FAIL', what))
    if not cond:
        BAD.append(what)


def lines(f):
    return [l for l in open(f, encoding='utf-8').read().split('\n') if l.strip()]


def source():
    print('== programs_struct/')
    L = B.build()
    built = lines(os.path.join(B.OUT, 'NAVFULL.txt'))
    ok(L == built, 'build/dev/struct_src/NAVFULL.txt is the build of programs_struct/ (tools/build_struct_src.py)')
    ok(S.number(L) == L, 'numbered as VALID numbers them')
    com = lines(os.path.join(B.OUT, 'NAVFULL_COMMENTED.txt'))
    ok(com == [l for l in B.commented(L) if l.strip()], 'build/dev/struct_src/NAVFULL_COMMENTED.txt is the commented build')
    ok([l.strip() for l in com if not l.strip().startswith('REM ')] == L,
       'NAVFULL_COMMENTED.txt without its REM lines is NAVFULL.txt step for step')
    gto = numbered = indent = rem = 0
    for name in B.ORDER:
        src = open(os.path.join(B.SRC, name + '.txt'), encoding='utf-8').read().split('\n')
        steps = [l for l in src if l.strip()]
        gto += sum(1 for l in steps if l.strip().startswith('GTO'))
        rem += sum(1 for l in steps if l.strip().startswith('REM '))
        numbered += sum(1 for l in steps if S.op(l) in S.STRUCT and l.strip() != S.op(l))
        code = [l for l in steps if not l.strip().startswith('REM ')]
        want = S.indent([l.strip() for l in code])
        indent += sum(1 for a, b in zip(code, want) if a != b)
    ok(gto == 0, 'no GTO of any kind in the source')
    ok(rem == 0, 'no REM in the source (code only; the comments are in NAVFULL_COMMENTED.txt)')
    ok(numbered == 0, 'no partner numbers in the source (the build writes them)')
    ok(indent == 0, 'two spaces per open structure (ELSE and WHILE on their opener\'s column): %d lines off' % indent)
    st = B.stats(L)
    print('  %d steps (18_hourglass %d), %d labels, IF %d, DO %d, REPEAT %d, GTO %d'
          % (st['steps'], len(lines(REF)), st['labels'], st['IF'], st['DO'], st['REPEAT'], st['GTO']))
    return L


NAMES = ('ALMANAC', 'SPLIT', 'SKY', 'ANIM', 'ALLSKY')


def name_pixels(name):
    """the next header's view name (programs_struct/next/HDR.txt, c47screen21.header with set_header(True)): the
    box rows 224-239 from x - 2, width + 4 columns, flipped (GRMOD 3), then the name flipped; rows from the top"""
    sys.path.insert(0, os.path.join(ROOT, 'python', 'native'))
    import c47screen21 as N
    x, w = N.name_x(name), N.width(name)
    t = N.Screen(N.F21)
    t.text(226, x, name)
    box = {(x - 2 + i, 224 + j) for i in range(w + 4) for j in range(16)}
    return frozenset((px, 239 - py) for px, py in box ^ t.pix)


def next_header(ref, new):
    """the next version's screen against v2.2.0's: the same, or the same with the next header: in the header's band
    (rows 0-17 on a view, 18-37 on the menu) right of x 137 the DR gone, the position 42 columns right (182 -> 224),
    T / S at 388 as it was; on a view the name in the middle (one of NAMES)"""
    if new == ref:
        return True
    for lo, hi, names in ((0, 18, NAMES), (18, 38, (None,))):
        moved = set()
        for x, y in ref:
            if lo <= y < hi and x >= 137:
                if x >= 388:
                    moved.add((x, y))
                elif x >= 182:
                    moved.add((x + 42, y))
            else:
                moved.add((x, y))
        for n in names:
            if new == (frozenset(moved) ^ name_pixels(n) if n else frozenset(moved)):
                return True
    return False


def pages(B_, title='build/dev/struct_src', picks=False):
    import test_v2 as V
    print('== %s against 18_hourglass' % title)
    A = V.lines(REF)
    ran = set()
    cases = [('FULL', ('2026.1004', '9.30', '25.20', '55.12')), ('FAST', ('2027.0315', '3.30', '-33.54', '18.25')),
             ('FULL', ('2026.1020', '22.10', '60.10', '-5.00'))]
    for init, (dt, ut, la, lo) in cases:
        inp = (('DATE', dt), ('UTC', ut), ('LAT', la), ('LON', lo))
        for p, name in ((1, 'ALMANAC'), (2, 'SPLIT'), (3, 'SKY'), (4, 'ANIM'), (5, 'ALLSKY'), (6, 'INFO')):
            keys = [V.K[p], V.K['up'], V.K['down'], V.K['down'], V.K['+'], V.K[0]] if p in (1, 3, 5) else [V.K[p], V.K['+'], V.K[0]]
            a = V.session(A, keys, init, False, inp, marks=False)
            c = V.T.load(B_, init)
            for k, v in inp:
                c.reg[k] = D(v)
            at = c.lines.index(B_[0])
            c.count = lambda op, x: ran.add(c.at - at)
            c.flags.add(81); c.s = [D(0)] * 4; c.frames = []; c.pix = []; c.keys = list(keys)
            c.run('NAV', maxsteps=10 ** 8)
            frames = [frozenset((x, 239 - y) for y, x in f if 0 <= y < 240 and 0 <= x < 400) for f in c.frames]
            same = frames == a[0] if not picks else len(frames) == len(a[0]) and all(
                next_header(r, f) for r, f in zip(a[0], frames))
            ok(same and all(x == 0 for x in c.s), '%s %s %s %s %s: %d screens pixel for pixel, stack clear'
               % (init, dt, la, lo, name, len(frames)))
    K = V.K
    for keys, what in (([K['up'], K['down'], K['down'], K[1], K['+'], K[0]], 'menu: arrows, ALMANAC'),
                       ([54, 52, 53, 85, K[3], K['+'], K[0]], 'menu: 9 SNAP, 7, 8, +, SKY'),
                       ([K[6], K['up'], K['+'], K[0]], 'INFO, arrow'),
                       ([K[2], K['down'], K[0], K[9], K['up'], K['+'], K[4], K['+'], K[0]], 'SPLIT, 0 and 9 on the view, ANIM')
                       if picks else                     # next: a key 1-8 on SPLIT picks a body (keys())
                       ([K[2], K['down'], K[4], K[4], K['up'], K['+'], K[0]], 'SPLIT, a digit back to the menu, ANIM'),
                       ([11, 21, 31, 41, 71, 81, K[1], K['+'], K[0]], 'menu: keys that are no view')):
        a = V.session(A, keys, 'FULL', False, marks=False)
        b = V.session(B_, keys, 'FULL', False, marks=False)
        same = a[0] == b[0] if not picks else len(a[0]) == len(b[0]) and all(next_header(r, f) for r, f in zip(a[0], b[0]))
        ok(same and b[2], '%s: %d screens pixel for pixel, stack clear' % (what, len(b[0])))
    st = [i for i, l in enumerate(B_) if S.op(l) in S.OPENERS]
    print('  structures entered on these pages: %d of %d' % (len([i for i in st if i in ran]), len(st)))


def places(B_, n, title='build/dev/struct_src', next_=False):
    import test_v2 as V
    print('== %s against 18_hourglass at %d random dates and places' % (title, n))
    A = V.lines(REF)
    rnd = random.Random(7)
    for t in range(n):
        inp = (('DATE', '%d.%02d%02d' % (rnd.randint(2000, 2049), rnd.randint(1, 12), rnd.randint(1, 28))),
               ('UTC', '%d.%02d' % (rnd.randint(0, 23), rnd.randint(0, 59))), ('LAT', '%.2f' % rnd.uniform(-65, 65)),
               ('LON', '%.2f' % rnd.uniform(-179, 179)))
        init = 'FAST' if t % 2 else 'FULL'
        same = []
        for p in (1, 2, 3, 4, 5):
            keys = [V.K[p], V.K['up'], V.K['+'], V.K[0]]
            a = V.session(A, keys, init, False, inp, marks=False)
            b = V.session(B_, keys, init, False, inp, marks=False)
            same.append((a[0] == b[0] if not next_ else len(a[0]) == len(b[0]) and
                         all(next_header(r, f) for r, f in zip(a[0], b[0]))) and b[2])
        ok(all(same), '%s %s %s %s %s: pages 1-5 pixel for pixel' % ((init,) + tuple(v for _, v in inp)))


def forum(L):
    """build/forum/*.p47u (tools/build_forum.py): the release's PROGRAMS format; the steps those of NAVFULL.txt and
    NAVINIT_FAST / _FULL.txt (their label INIT named NAVINIT); the comments only after ';' (a '#' line or a line that
    starts with ';' would be a REM step on the calculator). build/c47/ (tools/build_release_c47.py): the plain
    listings, steps only."""
    import build_forum as F
    import build_release_c47 as R
    print('== build/forum/ (the PROGRAMS folder of the C47 release) and build/c47/ (v2.2.0)')
    init = lambda k: ['LBL "NAVINIT"'] + lines(os.path.join(ROOT, 'build', 'NAVINIT_%s.txt' % k))[1:]
    for fname, want in (('%s.p47u' % F.MAIN, ['LBL "%s"' % F.MAIN] + L[1:]), ('NAVINIT.p47u', init('FAST')),
                        ('NAVINIT_FULL.p47u', init('FULL')), ('MOON47.p47u', B.build_moon())):
        p = os.path.join(F.OUT, fname)
        txt = open(p, encoding='utf-8').read().split('\n')
        head = [l for l in txt if l.startswith('@')]
        body = [l for l in txt if l.strip() and not l.startswith('@')]
        steps = [l.split(';')[0].strip() for l in body]
        ok(any(re.match(r'@ Index:\s+\S', l) for l in head) and txt[0].startswith('@ Index:'), '%s: @ Index: first' % fname)
        ok(not any(l.strip().startswith(('#', ';', 'REM')) for l in body), '%s: no comment line (no REM steps)' % fname)
        glob = [l for l in steps if l.startswith('LBL "')]
        main = 'NAVINIT' if fname == 'NAVINIT_FULL.p47u' else fname[:-5]
        ok(glob[0] == 'LBL "%s"' % main and (fname != 'MOON47.p47u' or glob == ['LBL "MOON47"']),
           '%s: the main label is %s%s' % (fname, main, ' (and the only global one)' if fname == 'MOON47.p47u' else ''))
        ok(steps == want, '%s: the steps of the build (%d)' % (fname, len(steps)))
        ok(not any(l.startswith('GTO') for l in steps), '%s: no GTO' % fname)
    for name, want in (('ALMA47', ['LBL "ALMA47"'] + L[1:]), ('NAVINIT_FAST', init('FAST')), ('NAVINIT_FULL', init('FULL')),
                       ('MOON47', B.build_moon())):
        ok(lines(os.path.join(R.OUT, name + '.txt')) == want, 'build/c47/%s.txt: the steps of the build, nothing else' % name)


def moon(n):
    """MOON47 (programs_struct/MOON47.txt): one program, LBL "MOON47" the only global label, no GTO, no REM; the build
    and its commented listing; the page pixel for pixel build/dev/moon/1_labels (the three programs, checked on the
    firmware) and the Python reference (python/moon47.py), X = Y = 0 at the end."""
    import tempfile
    import c47sim
    import moon47 as M47
    sys.path.insert(0, os.path.join(ROOT, 'python', 'native'))
    import c47screen21 as V21
    print('== MOON47 (programs_struct/MOON47.txt)')
    M = B.build_moon()
    ok(M == lines(os.path.join(B.OUT, 'MOON47.txt')), 'build/dev/struct_src/MOON47.txt is the build of programs_struct/MOON47.txt')
    com = lines(os.path.join(B.OUT, 'MOON47_COMMENTED.txt'))
    ok([l.strip() for l in com if not l.strip().startswith('REM ')] == M, 'MOON47_COMMENTED.txt without its REM lines is MOON47.txt')
    P = S.plain(M)
    ok(len(S.split(P)) == 1 and [l for l in P if l.startswith('LBL "')] == ['LBL "MOON47"'], 'one program, LBL "MOON47" the only global label')
    ok(not [l for l in P if l.startswith(('GTO', 'XEQ "'))], 'no GTO, no call by name')
    src = [l for l in open(os.path.join(B.SRC, 'MOON47.txt'), encoding='utf-8').read().split('\n') if l.strip()]
    ok(src == S.indent([l.strip() for l in src]) and not [l for l in src if l.strip().startswith('REM ')], 'the source indented, code only')
    print('  %d steps (1_labels %d in three programs), %d labels, %d structures'
          % (len(P), len(lines(os.path.join(ROOT, 'build', 'dev', 'moon', '1_labels', 'MOON47.txt'))),
             sum(l.startswith('LBL ') for l in P), sum(S.op(l) in S.OPENERS for l in P)))

    def frames(L, j, tz):
        t = tempfile.mkdtemp(); files = []
        for i, pr in enumerate(S.split(L)):
            f = os.path.join(t, 'p%d.txt' % i); open(f, 'w', encoding='utf-8').write('\n'.join(pr) + '\n'); files.append(f)
        c = c47sim.load(files)
        c.clock = j + (tz or 0) / 24.0
        if tz is not None:
            c.reg['TZ'] = D(str(tz))
        c.s = [D(0)] * 4; c.frames = []; c.pix = []; c.keys = [43, 82]
        c.run('MOON47', maxsteps=10 ** 8)
        return [{(x, 239 - y) for y, x in f if 0 <= y < 240 and 0 <= x < 400} for f in c.frames], c
    ref = lines(os.path.join(ROOT, 'build', 'dev', 'moon', '1_labels', 'MOON47.txt'))
    rnd = random.Random(4747)
    cases = [(M47.julian(2026, 10, 3, 12.0), None), (M47.julian(2026, 10, 10, 15.0), 4.0), (M47.julian(2027, 1, 22, 3.5), -5.0),
             (M47.julian(2028, 6, 5, 20.2), 5.5), (M47.julian(2029, 3, 1, 1.0), -9.5)]
    while len(cases) < n:
        cases.append((M47.julian(rnd.randint(2000, 2050), rnd.randint(1, 12), rnd.randint(1, 28), rnd.uniform(0, 24)),
                      rnd.choice([None, -3.5, 2.0, 9.0])))
    for j, tz in cases:
        a, _ = frames(ref, j, tz)
        b, c = frames(M, j, tz)
        py = [V21.moon47_screen(j, False, tz or 0)[0], V21.moon47_screen(j, True, tz or 0)[0]]
        d, m, y, h = M47.from_julian(j)
        ok(len(b) == 2 and a == b and b == py and c.s[0] == 0 and c.s[1] == 0,
           '%02d-%02d-%04d %05.2f h TZ %-5s north and south pixel for pixel 1_labels and the Python page, X = Y = 0'
           % (d, m, y, h, tz))


def little(n):
    """NAVLITTLE in STRUCT (tools/build_release_c47.little, build/c47/dm42/) against v2.1.0's
    build/dm42/NAVLITTLE.txt: the ALMANAC screen, an hour later, two earlier, + end, pixel for pixel; your registers
    kept, the stack clear; within the DM42 limits (checked by the build)."""
    import build_release_c47 as R
    import test_v2 as V
    print('== NAVLITTLE (DM42 with the C47 firmware) in STRUCT against v2.1.0')
    S, I = R.little()
    ok(lines(os.path.join(R.DM42, 'NAVLITTLE.txt')) == S and lines(os.path.join(R.DM42, 'NAVINIT_LITTLE.txt')) == I,
       'build/c47/dm42/NAVLITTLE.txt, NAVINIT_LITTLE.txt are the build')
    ok(not [l for l in S if l.startswith('GTO')], 'no GTO')
    back = ['LBL "NAV"' if l == 'LBL "ALMA47"' else '"INIT"' if l == '"NAVINIT"' else l for l in S]
    ib = ['LBL "INIT"'] + I[1:]
    old = lines(os.path.join(ROOT, 'build', 'dm42', 'NAVLITTLE.txt'))
    oi = lines(os.path.join(ROOT, 'build', 'dm42', 'NAVINIT_LITTLE.txt'))
    rnd = random.Random(42)
    cases = [V.INPUTS, (('DATE', '2031.0315'), ('UTC', '3.30'), ('LAT', '-33.54'), ('LON', '18.25'))]
    while len(cases) < n:
        cases.append((('DATE', '%d.%02d%02d' % (rnd.randint(2000, 2049), rnd.randint(1, 12), rnd.randint(1, 28))),
                      ('UTC', '%d.%02d' % (rnd.randint(0, 23), rnd.randint(0, 59))), ('LAT', '%.2f' % rnd.uniform(-65, 65)),
                      ('LON', '%.2f' % rnd.uniform(-179, 179))))
    for inp in cases:
        keys = [V.K['up'], V.K['down'], V.K['down'], V.K['+']]
        a, kept, clear = V.little_session(back, ib, keys, inp)
        b, _, _ = V.little_session(old, oi, keys, inp, marks=False)
        ok(a == b and kept and clear, '%s %s %s %s: %d screens pixel for pixel v2.1.0, registers kept, stack clear'
           % (tuple(v for _, v in inp) + (len(a),)))


def moon_dm42(n):
    """MOON47 for the old DM42 (build_release_c47.moon_dm42, build/c47/dm42/MOON47.txt): at most 10 IF / DO / REPEAT,
    no GTO; the page pixel for pixel the STRUCT MOON47 at n dates, time zones, north and south; X = Y = 0."""
    import tempfile
    import c47sim
    import moon47 as M47
    import build_release_c47 as R
    print('== MOON47 for the old DM42 (10 IF at most)')
    D_ = R.moon_dm42()
    ok(lines(os.path.join(R.DM42, 'MOON47.txt')) == D_, 'build/c47/dm42/MOON47.txt is the build')
    P = S.plain(D_)
    ok(all(sum(l == o for l in P) <= 10 for o in S.OPENERS) and not [l for l in P if l.startswith('GTO')],
       'IF %d DO %d REPEAT %d (10 at most), no GTO' % tuple(sum(l == o for l in P) for o in ('IF', 'DO', 'REPEAT')))
    M = B.build_moon()

    def frames(L, j, tz):
        t = tempfile.mkdtemp(); files = []
        for i, pr in enumerate(S.split(L)):
            f = os.path.join(t, 'p%d.txt' % i); open(f, 'w', encoding='utf-8').write('\n'.join(pr) + '\n'); files.append(f)
        c = c47sim.load(files)
        c.clock = j + (tz or 0) / 24.0
        if tz is not None:
            c.reg['TZ'] = D(str(tz))
        c.s = [D(0)] * 4; c.frames = []; c.pix = []; c.keys = [43, 82]
        c.run('MOON47', maxsteps=10 ** 8)
        return [{(x, 239 - y) for y, x in f if 0 <= y < 240 and 0 <= x < 400} for f in c.frames], c
    rnd = random.Random(4242)
    cases = [(M47.julian(2026, 10, 3, 12.0), None), (M47.julian(2027, 1, 22, 3.5), -5.0), (M47.julian(2028, 6, 5, 20.2), 5.5)]
    while len(cases) < n:
        cases.append((M47.julian(rnd.randint(2000, 2050), rnd.randint(1, 12), rnd.randint(1, 28), rnd.uniform(0, 24)),
                      rnd.choice([None, -3.5, 2.0, 9.0])))
    for j, tz in cases:
        a, _ = frames(M, j, tz)
        b, c = frames(D_, j, tz)
        d, m, y, h = M47.from_julian(j)
        ok(len(b) == 2 and a == b and c.s[0] == 0 and c.s[1] == 0,
           '%02d-%02d-%04d %05.2f h TZ %-5s north and south pixel for pixel the STRUCT MOON47, X = Y = 0' % (d, m, y, h, tz))


def next_version(n):
    """programs_struct/next/ (tools/build_next.py, apart from the v2.2.0 release): its build, NAV's registers only in
    R07-R98; every page pixel for pixel 18_hourglass as v2.2.0; the stack, the registers and the keys 1-8 (keys())."""
    import build_next as NX
    print('== programs_struct/next/ (the next version, build/dev/next/)')
    L = B.build_next()
    ok(NX.programs() == ['LBL "ALMA47"'] + L[1:] and NX.listing() == NX.one(NX.programs())
       == lines(os.path.join(NX.OUT, 'ALMA47.txt')),
       'build/dev/next/ALMA47.txt is the build of programs_struct/next/ (NAV named ALMA47), as one program (v2.5.0: '
       'tests/test_v250.py; the pages below are those of the programs)')
    P = [l.split(';')[0].strip() for l in open(os.path.join(NX.OUT, 'ALMA47.p47u'), encoding='utf-8').read().split('\n')
         if l.strip() and not l.startswith('@')]
    ok(P == NX.listing(), 'build/dev/next/ALMA47.p47u: the same steps, the comments after ;')
    st = B.stats(L)
    print('  %d steps (v2.2.0 %d), %d labels, IF %d, DO %d, REPEAT %d, GTO %d'
          % (st['steps'], len(B.build()), st['labels'], st['IF'], st['DO'], st['REPEAT'], st['GTO']))
    keys(L)
    times(L)
    pages(L, 'programs_struct/next', picks=True)
    places(L, n, 'programs_struct/next', next_=True)
    moon_next(n)


def times(L_):
    """UT or LT (+/-, the variables TZ and TZLT): with TZLT 1 every view shows its times in LT = UT + TZ (the header's
    date and time, rise, set, twilights, meridian passage); the pixels that change are those of the Python twin
    (c47screen21.set_times), the rest as in UT. +/- on a view or on the menu switches and redraws; TZLT is kept;
    with no TZ / TZLT, NAV makes them 0 and shows UT."""
    import test_v2 as V
    import t21sim
    sys.path.insert(0, os.path.join(ROOT, 'python', 'native'))
    import c47screen as PS
    import c47screen21 as N
    from c47view import jd
    print('== UT or LT (+/-, TZ and TZLT)')
    K = V.K

    def run(keys, inp, regs):
        c = V.T.load(L_, 'FULL')
        for k, v in list(inp) + list(regs.items()):
            c.reg[k] = D(str(v))
        c.flags.add(81); c.s = [D(0)] * 4; c.frames = []; c.pix = []; c.keys = list(keys)
        c.run('NAV', maxsteps=10 ** 8)
        return [frozenset((x, 239 - y) for y, x in f if 0 <= y < 240 and 0 <= x < 400) for f in c.frames], c

    def twin(v, al, tz, local):
        N.set_times(tz, local)
        try:
            return N.VIEWS[v](al)
        finally:
            N.set_times()
    cases = [((2026, 9, 26, 14 + 57 / 60, 25 + 20 / 60, 55.2), 3), ((2026, 10, 2, 18.0, -33.9, 18.4), -5),
             ((2027, 3, 5, 22.5, 48.85, -4.3), 5.5), ((2027, 1, 1, 0.25, 10.0, 100.0), -9.5)]
    for case, tz in cases:
        al = PS.Almanac(jd(*case[:4]), case[4], case[5])
        inp = tuple(zip(('DATE', 'UTC', 'LAT', 'LON'), t21sim.c47in(*case)))
        good = []
        for v in ('ALMANAC', 'SPLIT', 'ALLSKY', 'SKY'):
            kw = dict(keyskip=True, maxpauses=12) if v == 'SKY' else {}
            ru = t21sim.frames(v, case, nav=L_, regs={'TZ': tz}, **kw)
            rl = t21sim.frames(v, case, nav=L_, regs={'TZ': tz, 'TZLT': 1}, **kw)
            tu, tl = twin(v, al, tz, False), twin(v, al, tz, True)
            k = min(len(ru), len(rl), len(tu))
            good.append(k > 0 and len(ru) == len(rl) and all((rl[i] ^ tl[i]) == (ru[i] ^ tu[i]) for i in range(k))
                        and any(rl[i] != ru[i] for i in range(k)))
        # ANIM: a key waiting draws its last frame at once; the menu's header in LT
        fu, _ = run([K[4], K['+'], K[0]], inp, {'TZ': tz})
        fl, c = run([K[4], K['+'], K[0]], inp, {'TZ': tz, 'TZLT': 1})
        tu, tl = twin('ANIM', al, tz, False), twin('ANIM', al, tz, True)
        good.append(len(fl) == len(fu) == 3 and (fl[1] ^ tl[-1]) == (fu[1] ^ tu[-1]) and fl[1] != fu[1]
                    and fl[0] != fu[0] and all(18 < y < 36 for x, y in fl[0] ^ fu[0]) and c.reg.get('TZLT') == 1)
        ok(all(good), '%04d-%02d-%02d %05.2f h TZ %+g: ALMANAC SPLIT ALLSKY SKY ANIM and the menu in LT, the pixels of the twin'
           % (case[:4] + (tz,)))
    case, tz = cases[0]
    inp = tuple(zip(('DATE', 'UTC', 'LAT', 'LON'), t21sim.c47in(*case)))
    lt, _ = run([K[1], K['+'], K[0]], inp, {'TZ': tz, 'TZLT': 1})
    ut, _ = run([K[1], K['+'], K[0]], inp, {'TZ': tz})
    a, c = run([K[1], 43, K['+'], K[0]], inp, {'TZ': tz})
    ok(len(a) == 4 and a[1] == ut[1] and a[2] == lt[1] and a[3] == lt[2] and c.reg.get('TZLT') == 1,
       'ALMANAC in UT, +/- -> LT (the view redrawn, the menu after it in LT), TZLT 1 kept')
    a, c = run([43, K[1], K['+'], K[0]], inp, {'TZ': tz, 'TZLT': 1})
    ok(len(a) == 4 and a[0] == lt[0] and a[1] == ut[0] and a[2] == ut[1] and c.reg.get('TZLT') == 0,
       'the menu in LT, +/- -> UT, then ALMANAC in UT, TZLT 0 kept')
    a, c = run([K[3], 43, K['+'], K[0]], inp, {'TZ': tz})
    b, _ = run([K[3], K['+'], K[0]], inp, {'TZ': tz, 'TZLT': 1})
    ok(a[-1] == b[-1] and c.reg.get('TZLT') == 1, 'SKY: +/- -> LT')
    a, c = run([K[1], K['+'], K[0]], inp, {})
    ok(a == ut and c.reg.get('TZ') == 0 and c.reg.get('TZLT') == 0, 'no TZ, no TZLT: NAV makes them 0, the screens in UT')


def moon_next(n):
    """MOON47 of the next version (programs_struct/next/MOON47.txt, build/dev/next/MOON47.txt): the page pixel for pixel
    the Python twin (c47screen21.moon47_screen with its UT / LT switch) at n dates and time zones, north and south (key
    0), UT and LT (key +/-, kept in the variable TZLT); in UT with no TZ pixel for pixel MOON47 v2.2.0; your X Y Z T and
    LASTx back, R00-R06 and R66-R99 kept, R07-R65 cleared; the work matrices as v2.2.0."""
    import c47sim
    import moon47 as M47
    import build_next as NX
    sys.path.insert(0, os.path.join(ROOT, 'python', 'native'))
    import c47screen21 as V21
    print('== MOON47 of the next version (programs_struct/next/MOON47.txt)')
    M = B.build_moon(B.NEXT)
    ok(M == lines(os.path.join(NX.OUT, 'MOON47.txt')), 'build/dev/next/MOON47.txt is the build of programs_struct/next/MOON47.txt')
    P = [l.split(';')[0].strip() for l in open(os.path.join(NX.OUT, 'MOON47.p47u'), encoding='utf-8').read().split('\n')
         if l.strip() and not l.startswith('@')]
    ok(P == M, 'build/dev/next/MOON47.p47u: the same steps, the comments after ;')
    print('  %d steps (v2.2.0 %d)' % (len(M), len(B.build_moon())))
    mine = {'%d' % r: D(1000 + r) for r in list(range(0, 7)) + list(range(66, 100))}

    def run(L, j, tz, keys, local=None):
        c = c47sim.Calc('\n'.join(L))
        c.clock = j + (tz or 0) / 24.0
        if tz is not None:
            c.reg['TZ'] = D(str(tz))
        if local is not None:
            c.reg['TZLT'] = D(local)
        for k, v in mine.items():
            c.reg[k] = v
        for r in range(7, 66):
            c.reg['%d' % r] = D(-r)
        c.s = [D(11), D(12), D(13), D(14)]; c.lastx = D(99); c.frames = []; c.pix = []; c.keys = list(keys)
        c.run('MOON47', maxsteps=10 ** 8)
        return [{(x, 239 - y) for y, x in f if 0 <= y < 240 and 0 <= x < 400} for f in c.frames], c
    rnd = random.Random(4748)
    cases = [(M47.julian(2026, 10, 3, 12.0), None), (M47.julian(2027, 1, 22, 3.5), -5.0), (M47.julian(2029, 3, 1, 1.0), -9.5)]
    while len(cases) < n:
        cases.append((M47.julian(rnd.randint(2000, 2050), rnd.randint(1, 12), rnd.randint(1, 28), rnd.uniform(0, 24)),
                      rnd.choice([None, -3.5, 2.0, 9.0])))
    old = B.build_moon()

    def twin(j, tz, south, local):
        return V21.moon47_screen(j, south, tz or 0, local)[0]
    for i, (j, tz) in enumerate(cases):
        # even: from UT (no TZLT yet), 0 south, +/- LT, + ends; odd: from LT (TZLT = 1), +/- UT, + ends
        start = None if i % 2 == 0 else 1
        keys = [82, 43, 85] if start is None else [43, 85]
        want = [(False, False), (True, False), (True, True)] if start is None else [(False, True), (False, False)]
        a, c0 = run(old, j, tz, [82])
        b, c = run(M, j, tz, keys, start)
        regs = all(c.reg.get(k) == v for k, v in mine.items()) and not any('%d' % r in c.reg for r in range(7, 66))
        mats = {k: v for k, v in c.mats.items() if k.startswith('M7')} == {k: v for k, v in c0.mats.items() if k.startswith('M7')}
        pix = len(b) == len(want) and all(f == twin(j, tz, so, lo) for f, (so, lo) in zip(b, want))
        same = start is not None or tz or a[0] == b[0]
        d, m, y, h = M47.from_julian(j)
        ok(pix and same and c.reg.get('TZLT') == (1 if start is None else 0) and c.s == [11, 12, 13, 14] and c.lastx == 99
           and regs and mats,
           '%02d-%02d-%04d %05.2f h TZ %-5s %s: pixel for pixel the twin%s, TZLT kept, your stack and LASTx back,'
           ' R00-R06 / R66-R99 kept, R07-R65 cleared' % (d, m, y, h, tz, 'UT, south (0), LT (+/-)' if start is None
                                                           else 'LT, UT (+/-)', ' and v2.2.0 (UT)' if start is None and not tz
                                                           else ''))


def keys(L_):
    """Your stack and registers, and the keys 1-8 (programs_struct/next): NAV keeps the stack you had (X Y Z T and
    LASTx; the simulator has 4 levels, the 8 of the C47 are the same code), clears only its block R07-R98 (R-CLR 7.92;
    R00-R06 and R99 stay yours) and leaves none of its variables K*; on ALMANAC and SPLIT a key 1-8 ends NAV with Z the
    text 'NAME Zn ddd.d Hc dd mm.m', Y Zn, X Hc of that row, the same bodies and values as python/native
    (c47screen21 bodies, the PC almanac), your stack above them."""
    import test_v2 as V
    sys.path.insert(0, os.path.join(ROOT, 'python', 'native'))
    import c47screen as PS
    import c47screen21 as N
    from c47view import jd
    print('== your stack, your registers, the keys 1-8 on ALMANAC and SPLIT')
    K = V.K
    mine = {'%d' % r: D(1000 + r) for r in list(range(0, 7)) + [99]}

    def run(keys, inp, init='FULL'):
        c = V.T.load(L_, init)
        for k, v in inp:
            c.reg[k] = D(v)
        for k, v in mine.items():
            c.reg[k] = v
        for r in range(7, 99):
            c.reg['%d' % r] = D(-r)                     # in NAV's block: cleared at the end
        c.flags.add(81); c.s = [D(11), D(12), D(13), D(14)]; c.lastx = D(99); c.frames = []; c.pix = []
        c.keys = list(keys)
        c.run('NAV', maxsteps=10 ** 8)
        regs = all(c.reg.get(k) == v for k, v in mine.items()) and not any('%d' % r in c.reg for r in range(7, 99))
        left = [k for k in list(c.reg) + list(c.mats) if k in ('KB', 'KC', 'KD', 'KI', 'KJ', 'KN', 'KT', 'KZ', 'KH')]
        return c, regs and not left

    def dm(v):
        v = float(v); d = int(abs(v)); return (1 if v >= 0 else -1) * (d + (abs(v) - d) * 100 / 60)

    def text(name, zn, hc):
        n = int(float(zn) * 10 + 0.5) % 3600
        t = int(abs(float(hc)) * 600 + 0.5)
        return '%s Zn %03d.%d Hc %s%d %02d.%d' % (name, n // 10, n % 10, '-' if hc < 0 else '', t // 600, t % 600 // 10, t % 10)
    inp = (('DATE', '2026.1004'), ('UTC', '9.30'), ('LAT', '25.20'), ('LON', '55.12'))
    for keys_, what in (([K[0]], 'menu, 0'), ([K[1], K['up'], K['+'], K[3], K['+'], K[0]], 'ALMANAC, an arrow, SKY, 0'),
                        ([K[5], K['+'], K[6], K['+'], K[0]], 'ALLSKY, INFO, 0')):
        c, regs = run(keys_, inp)
        ok(c.s == [D(11), D(12), D(13), D(14)] and c.lastx == D(99) and regs,
           '%s: your X Y Z T and LASTx back, R00-R06 and R99 kept, R07-R98 cleared, no K* variable left' % what)
    for case in (('2026.1004', '9.30', '25.20', '55.12'), ('2027.0315', '3.30', '-33.54', '18.25'),
                 ('2026.1020', '22.10', '60.10', '-5.00')):
        inp = tuple(zip(('DATE', 'UTC', 'LAT', 'LON'), case))
        y, md = case[0].split('.')
        h, mi = case[1].split('.')
        al = PS.Almanac(jd(int(y), int(md[:2]), int(md[2:]), int(h) + int(mi) / 60), dm(case[2]), dm(case[3]))
        rows = N.bodies(al)
        for view, vname in ((1, 'ALMANAC'), (2, 'SPLIT')):
            good = []
            for d in range(1, 9):
                c, regs = run([K[view], K[d]], inp)
                if d > len(rows):
                    good.append(c.s == [D(11), D(12), D(13), D(14)] and regs)      # no such row: the view stays,
                    continue                                                       # the keys run out: NAV ends
                i, g, de, hc, zn = rows[d - 1]
                name = PS.body_name(i)
                good.append(regs and c.lastx == D(99) and c.s[3] == D(11) and c.s[2] == text(name, c.s[1], c.s[0])
                            and abs(float(c.s[0]) - hc) * 60 < 0.05 and abs(float(c.s[1]) - zn) < 0.01)
            ok(all(good), '%s %s %s: keys 1-8 -> Z %s ..., Y Zn, X Hc as python/native (%d rows), your X in T'
               % (case[0], case[2], vname, PS.body_name(rows[0][0]), len(rows)))


def dm42_221(n):
    """v2.2.1 for the old DM42 (C47 firmware): NAVLITTLE from programs_struct/little/NAVLITTLE_221.txt and MOON47 from
    programs_struct/next/MOON47.txt (registers + 4): the screens pixel for pixel v2.1.0's NAVLITTLE and the STRUCT
    MOON47; your stack (X Y Z T) and LASTx back (STOS / RCLS), your registers kept; within the DM42 limits."""
    import tempfile
    import c47sim
    import moon47 as M47
    import build_release_c47 as R
    import test_v2 as V
    print('== v2.2.1 for the old DM42: your stack and LASTx kept (STOS / RCLS)')
    S_ = sys.modules['c47struct']
    K = V.K
    L, I = R.little(os.path.join(ROOT, 'programs_struct', 'little', 'NAVLITTLE_221.txt'))
    ok(not [l for l in L if l.startswith('GTO')], 'NAVLITTLE v2.2.1: %d steps, no GTO, within the DM42 limits' % len(L))
    back = ['LBL "NAV"' if l == 'LBL "ALMA47"' else '"INIT"' if l == '"NAVINIT"' else l for l in L]
    ib = ['LBL "INIT"'] + I[1:]
    old = lines(os.path.join(ROOT, 'build', 'dm42', 'NAVLITTLE.txt'))
    oi = lines(os.path.join(ROOT, 'build', 'dm42', 'NAVINIT_LITTLE.txt'))

    def load(P):
        t = tempfile.mkdtemp(); files = []
        for i, pr in enumerate(S_.split(P)):
            f = os.path.join(t, 'p%d.txt' % i); open(f, 'w', encoding='utf-8').write('\n'.join(pr) + '\n'); files.append(f)
        return c47sim.load(files)

    def session(P, init, inp, keys, regs=None, out=None):
        c = load(init + P); c.flags.add(82); c.grfnt = 21
        c.run('INIT', maxsteps=10 ** 7)
        for k, v in list(inp) + list((regs or {}).items()):
            c.reg[k] = D(str(v))
        if out is not None:
            out.append(c)
        m = {'%02d' % r: D(8000 + r) + D('0.5') for r in range(100)}
        for r, v in m.items():
            c.rset(r, v)
        c.flags.add(81); c.s = [D(11), D(12), D(13), D(14)]; c.lastx = D(99); c.frames = []; c.pix = []
        c.keys = list(keys)
        c.run('NAV', maxsteps=10 ** 8)
        fr = [frozenset((x, 239 - y) for y, x in f if 0 <= y < 240 and 0 <= x < 400) for f in c.frames]
        return fr, (all(c.rget(r) == v for r, v in m.items()) and c.s == [D(11), D(12), D(13), D(14)]
                    and c.lastx == D(99))
    rnd = random.Random(221)
    cases = [V.INPUTS, (('DATE', '2031.0315'), ('UTC', '3.30'), ('LAT', '-33.54'), ('LON', '18.25'))]
    while len(cases) < n:
        cases.append((('DATE', '%d.%02d%02d' % (rnd.randint(2000, 2049), rnd.randint(1, 12), rnd.randint(1, 28))),
                      ('UTC', '%d.%02d' % (rnd.randint(0, 23), rnd.randint(0, 59))), ('LAT', '%.2f' % rnd.uniform(-65, 65)),
                      ('LON', '%.2f' % rnd.uniform(-179, 179))))
    for inp in cases:
        keys = [K['up'], K['down'], K['down'], K['+']]
        a, good = session(back, ib, inp, keys)
        b, _, _ = V.little_session(old, oi, keys, inp, marks=False)
        ok(a == b and good, 'NAVLITTLE %s %s %s %s: %d screens pixel for pixel v2.1.0, your stack, LASTx and registers back'
           % (tuple(v for _, v in inp) + (len(a),)))
    # UT / LT (+/-, TZ and TZLT): the pixels that change from UT are those of the Python twin's ALMANAC
    import t21sim
    sys.path.insert(0, os.path.join(ROOT, 'python', 'native'))
    import c47screen as PS
    import c47screen21 as N21
    from c47view import jd

    def twin(al, tz, local):
        N21.set_times(tz, local)
        try:
            return N21.VIEWS['ALMANAC'](al)[0]
        finally:
            N21.set_times()
    for case, tz in (((2026, 9, 26, 14 + 57 / 60, 25 + 20 / 60, 55.2), 3), ((2027, 1, 1, 0.25, 10.0, 100.0), -9.5)):
        inp = tuple(zip(('DATE', 'UTC', 'LAT', 'LON'), t21sim.c47in(*case)))
        al = PS.Almanac(jd(*case[:4]), case[4], case[5])
        u, _ = session(back, ib, inp, [K['+']], {'TZ': tz})
        cs = []
        lt, good = session(back, ib, inp, [43, K['up'], K['+']], {'TZ': tz, 'TZLT': 1}, cs)
        up, _ = session(back, ib, inp, [K['up'], K['+']], {'TZ': tz})
        ok(len(lt) == 3 and (lt[0] ^ u[0]) == (twin(al, tz, True) ^ twin(al, tz, False)) and lt[1] == u[0]
           and lt[2] == up[1] and cs[0].reg.get('TZLT') == 0 and good,
           'NAVLITTLE %04d-%02d-%02d %05.2f h TZ %+g: ALMANAC in LT (the pixels of the twin), +/- -> UT, then an hour '
           'later, TZLT 0, your stack back' % (case[:4] + (tz,)))
    D_ = R.moon_dm42(os.path.join(ROOT, 'programs_struct', 'next', 'MOON47.txt'), 4)
    P = S_.plain(D_)
    ok(all(sum(l == o for l in P) <= 10 for o in S_.OPENERS) and not [l for l in P if l.startswith('GTO')],
       'MOON47 v2.2.1 for the DM42: %d steps, IF %d DO %d REPEAT %d (10 at most), no GTO'
       % ((len(D_),) + tuple(sum(l == o for l in P) for o in ('IF', 'DO', 'REPEAT'))))
    M = B.build_moon(B.NEXT)

    def moon(P, j, tz):                                 # 0 the south, +/- LT, + ends
        c = load(P); c.clock = j + (tz or 0) / 24.0
        if tz is not None:
            c.reg['TZ'] = D(str(tz))
        c.s = [D(11), D(12), D(13), D(14)]; c.lastx = D(99); c.frames = []; c.pix = []; c.keys = [82, 43, 85]
        c.run('MOON47', maxsteps=10 ** 8)
        return [{(x, 239 - y) for y, x in f if 0 <= y < 240 and 0 <= x < 400} for f in c.frames], c
    rnd = random.Random(2210)
    cases = [(M47.julian(2026, 10, 3, 12.0), None), (M47.julian(2027, 1, 22, 3.5), -5.0)]
    while len(cases) < max(3, n // 4):
        cases.append((M47.julian(rnd.randint(2000, 2050), rnd.randint(1, 12), rnd.randint(1, 28), rnd.uniform(0, 24)),
                      rnd.choice([None, -3.5, 2.0, 9.0])))
    for j, tz in cases:
        a, _ = moon(M, j, tz)
        b, c = moon(D_, j, tz)
        d, m, y, h = M47.from_julian(j)
        ok(len(b) == 3 and a == b and c.s == [D(11), D(12), D(13), D(14)] and c.lastx == D(99),
           'MOON47 %02d-%02d-%04d %05.2f h TZ %-5s: UT, south (0), LT (+/-) pixel for pixel the C47 MOON47, your stack and'
           ' LASTx back'
           % (d, m, y, h, tz))


def main():
    n = int(sys.argv[1]) if sys.argv[1:] else 16
    L = source()
    forum(L)
    moon(n)
    little(n)
    moon_dm42(n)
    dm42_221(n)
    pages(L)
    places(L, n)
    next_version(n)
    print('\n%s' % ('ALL PASSED' if not BAD else '%d FAILED: %s' % (len(BAD), '; '.join(BAD))))
    return 1 if BAD else 0


if __name__ == '__main__':
    sys.exit(main())
