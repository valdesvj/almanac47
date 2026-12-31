#!/usr/bin/env python3
"""fwglyphs47.py - the firmware's own astro glyphs in the release listings (C47 master 61d97c955, 22 Dec 2026).

The standardFont of the firmware has the Moon (U+263E), the star (U+2605), Venus Mars Jupiter Saturn
(U+2640 2642 2643 2644) and the eight Moon phases (U+045B-0462: black = the shadow). glyphs47.py's codes:

  C47 ALMA47 (PSYB, the program of N81) and C47 MOON47 (M7SY): those symbols drawn with ATEXT, not AGRAPH.
      The Sun (no U+2609 in the font) and the ant stay AGRAPH; so does PSYS (the charts: the tinyFont has no
      astro glyph). After a glyph the column moves on as much as with the AGRAPH symbol (its width + 2), so
      the text after it stays where it was.
  DM42 MOON47 (the old DM42 with the C47 firmware): AGRAPH, the phases with the firmware's bitmaps.
  Free42 MOON47 (no ATEXT): AGRAPH strings, the phases with the firmware's bitmaps.

Each function takes the lines of a listing, or of a p47u (comments=True: the comments of the lines kept stay),
and changes only the bodies of the symbol labels (LBL <code> to its RTN): the rest of the listing is kept line for
line. Needs a firmware from 22 Dec 2026 on (C47 builds) and a rejig that writes the characters (v0.46.0 with the
charset patch of the firmware tree, tools/rejig/2026-11-06_C47-astro-game-glyphs_...).
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, 'generators', 'atext'), os.path.join(HERE, '..', 'python')]
import glyphs47 as G                                                          # noqa: E402
import stdfont                                                                # noqa: E402

CP21 = 1                     # GRFNT 21 (the font of the T21 views and of MOON47): one column less per character


def step(line):
    """the step of a listing or p47u line (None: a '@' line or an empty one)"""
    if not line.strip() or line.startswith('@'):
        return None
    return line.split(' ;', 1)[0].strip()


def advance(ch):
    cb, cg, ca = stdfont.STD[stdfont.code(ch)][:3]
    return cb + cg + ca - CP21


def atext_body(code, row, col):
    """LBL <code>: the firmware glyph with ATEXT at the base line R<row> (box bottom 4 rows lower), column R<col>"""
    ch = G.FW[code]
    gap = len(G.BIG[code][0]) + 2 - advance(ch)
    return ['"%s"' % ch, 'RCL %s' % row, '4', '-', 'RCL %s' % col, 'ATEXT Z', str(gap), '+', 'STO %s' % col, 'RTN']


def agraph_body(code, row, col):
    """LBL <code>: the glyph of glyphs47.BIG with AGRAPH, as glyphs47.program draws it"""
    P, prev = ['RCL %s' % row, 'RCL %s' % col], None
    for v in G.columns(G.BIG[code]):
        if v != prev:
            P += ['%s#2' % bin(v)[2:], 'R↓']
        P += ['AGRAPH D']
        prev = v
    return P + ['2', '+', 'STO %s' % col, 'RTN']


def programs(L):
    """[(first, last)] line ranges of the programs (END to END)"""
    out, a = [], 0
    for i, l in enumerate(L):
        if step(l) == 'END':
            out.append((a, i))
            a = i + 1
    return out


def swap(L, marker, bodies, what):
    """L with the bodies of the labels of bodies {label number: steps} replaced, in the program that has the step
    marker (a regex); each label once in it"""
    hits = [(a, b) for a, b in programs(L) if any(re.fullmatch(marker, step(l) or '') for l in L[a:b + 1])]
    if len(hits) != 1:
        raise SystemExit('fwglyphs47 %s: %d programs with %s' % (what, len(hits), marker))
    a, b = hits[0]
    L = list(L)
    steps = [step(l) for l in L[a:b + 1]]

    def body(n):
        i = steps.index('LBL %02d' % n) if 'LBL %02d' % n in steps else None
        if i is None:
            return []
        j = i + 1
        while j < len(steps) and steps[j] not in ('RTN', 'END'):
            j += 1
        return steps[i + 1:j]
    helpers, todo = set(), list(bodies)
    while todo:
        for n in calls(body(todo.pop())):
            if n not in helpers and n not in bodies:
                helpers.add(n)
                todo.append(n)
    helpers = sorted(helpers)
    for n in sorted(bodies, key=lambda n: -[step(l) for l in L[a:b + 1]].index('LBL %02d' % n)):
        at = [i for i in range(a, b + 1) if step(L[i]) == 'LBL %02d' % n]
        if len(at) != 1:
            raise SystemExit('fwglyphs47 %s: LBL %d %d times' % (what, n, len(at)))
        j = at[0] + 1
        while step(L[j]) != 'RTN':
            if step(L[j]) in ('END',) or (step(L[j]) or '').startswith('LBL '):
                raise SystemExit('fwglyphs47 %s: LBL %d has no RTN of its own' % (what, n))
            j += 1
        L[at[0] + 1:j + 1] = bodies[n]
        b += len(bodies[n]) - (j + 1 - at[0] - 1)
    return prune(L, a, b, helpers, what)


def calls(P):
    """{label number: how many XEQ / GTO n} in the steps P"""
    out = {}
    for s in P:
        m = re.fullmatch(r'(?:XEQ|GTO) (\d+)', s or '')
        if m:
            out[int(m.group(1))] = out.get(int(m.group(1)), 0) + 1
    return out


def block(L, a, b, n):
    """(i, j): LBL n to its RTN (lines), when the label is entered only by a call: the step before it ends a
    routine (RTN, GTO or the start) and no other label is in it; None otherwise"""
    at = [i for i in range(a, b + 1) if step(L[i]) == 'LBL %02d' % n]
    if len(at) != 1:
        return None
    i = at[0]
    k = i - 1
    while k >= a and step(L[k]) is None:
        k -= 1
    if k >= a and not (step(L[k]) == 'RTN' or step(L[k]).startswith('GTO ')):
        return None
    j = i + 1
    while j <= b and step(L[j]) != 'RTN':
        if (step(L[j]) or '').startswith('LBL ') or step(L[j]) == 'END':
            return None
        j += 1
    return (i, j) if j <= b else None


def prune(L, a, b, helpers, what):
    """the helpers (labels the old symbol code called) that nothing calls any more taken out, until none is left"""
    while True:
        c = calls([step(l) for l in L[a:b + 1]])
        dead = [n for n in helpers if c.get(n, 0) == 0 and block(L, a, b, n)]
        if not dead:
            return L
        i, j = block(L, a, b, dead[0])
        del L[i:j + 1]
        b -= j + 1 - i
        helpers = [n for n in helpers if n != dead[0]]


PHASES = '01234567'
ALMA47_CODES = '(*<>=?' + PHASES


def alma47(L):
    """C47 ALMA47 (listing or p47u): PSYB (N81, row R25, column R24) with ATEXT for the firmware glyphs"""
    return swap(L, r'LBL "N81"', {ord(c): atext_body(c, 25, 24) for c in ALMA47_CODES}, 'ALMA47')


def moon47(L):
    """C47 MOON47: M7SY (row R35, column R34) with ATEXT for the eight phases: no AGRAPH left in it"""
    return swap(L, r'XEQ IND 36', {ord(c): atext_body(c, 35, 34) for c in PHASES}, 'MOON47')


def moon47_dm42(L):
    """DM42 MOON47: M7SY with AGRAPH, the firmware's bitmaps"""
    return swap(L, r'XEQ IND 36', {ord(c): agraph_body(c, 35, 34) for c in PHASES}, 'MOON47 DM42')


def f42_strings(code):
    """the two AGRAPH strings of Free42's 12 x 12 symbol: rows 0-7 and rows 8-11, a byte a column (bit = row)"""
    rows = G.BIG[code]
    top = [sum(1 << r for r in range(8) if rows[r][c] == '#') for c in range(12)]
    bot = [sum(1 << (r - 8) for r in range(8, 12) if rows[r][c] == '#') for c in range(12)]
    return ''.join('€%02x' % v for v in top), ''.join('€%02x' % v for v in bot)


def moon47_f42(L):
    """Free42 MOON47: the strings of the eight 12-column phase symbols (LBL 48-55 whose first string has 12 bytes)"""
    L, done = list(L), 0
    for i, l in enumerate(L):
        m = re.fullmatch(r'LBL (4[89]|5[0-5])', step(l) or '')
        if not m or step(L[i + 1]) != 'CLA':
            continue
        s1, s2 = step(L[i + 2]), step(L[i + 4])
        if not (re.fullmatch(r'├"(€[0-9a-f]{2}){12}"', s1) and re.fullmatch(r'"(€[0-9a-f]{2}){12}"', s2)):
            continue
        t, b = f42_strings(str(int(m.group(1)) - 48))
        L[i + 2] = L[i + 2].replace(s1, '├"%s"' % t)
        L[i + 4] = L[i + 4].replace(s2, '"%s"' % b)
        done += 1
    if done != 8:
        raise SystemExit('fwglyphs47 MOON47 Free42: %d phase symbols found, not 8' % done)
    return L


def disc_shadow(L):
    """MOON47's big disc with black = the shadow, as the phase glyphs: the dark part at the age a is the lit part at
    a + half a lunation, so the cosine of the age changes sign (CHS after it) and the waxing test turns (X<Y? ->
    X≥Y?: the side flips when the age is BELOW half a lunation). The outline stays. The disc's head, in any listing:
    RCL age, 29.530589, ÷, 360, ×, COS, X=0?, 1E-30, STO, 1, STO, RCL age, 29.530589, 2, ÷, X<Y?"""
    S = [step(l) for l in L]
    idx = [i for i, _ in enumerate(S) if i + 16 <= len(S) and [S[k] for k in range(i, i + 16)][1:9] ==
           ['29.530589', '÷', '360', '×', 'COS', 'X=0?', '1E-30', S[i + 8]] and (S[i] or '').startswith('RCL ')
           and S[i + 11] == S[i] and S[i + 12:i + 16] == ['29.530589', '2', '÷', 'X<Y?']]
    if len(idx) != 1:
        raise SystemExit('fwglyphs47: %d heads of the Moon disc, not 1' % len(idx))
    i = idx[0]
    L = list(L)
    L[i + 15] = L[i + 15].replace('X<Y?', 'X≥Y?', 1)
    L.insert(i + 6, re.match(r'\s*', L[i + 5]).group(0) + 'CHS')
    return L
