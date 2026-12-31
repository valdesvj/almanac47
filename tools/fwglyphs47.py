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


PHASE_NAMES = ('new Moon', 'waxing crescent', 'first quarter', 'waxing gibbous', 'full Moon', 'waning gibbous',
               'last quarter', 'waning crescent')


def glyph_name(ch):
    """a glyph's name for the comments: the phases U+045B-0462 of the firmware, else the Unicode name"""
    import unicodedata
    k = ord(ch) - 0x45B
    if 0 <= k < 8:
        return 'the phase %s (U+%04X, black = the shadow)' % (PHASE_NAMES[k], ord(ch))
    return '%s (U+%04X)' % (unicodedata.name(ch, 'glyph').lower(), ord(ch))


def _note(line, text, col):
    if ' ;' in line or not line.strip():
        return line
    return line.rstrip().ljust(max(col, len(line.rstrip()) + 2)) + '; ' + text


def notes(L, col=24):
    """p47u lines: comments on the lines of the glyph bodies (atext_body) and of the Moon disc's black = the shadow
    (disc_shadow) that have none. Only comments: the steps stay (B.strip_p47u gives the same listing)."""
    L = list(L)
    S = [step(l) for l in L]
    chars = set(G.FW.values())
    for i in range(len(S) - 9):
        s = S[i]
        if not (s and len(s) == 3 and s[0] == s[2] == '"' and s[1] in chars):
            continue
        r, c = S[i + 1], S[i + 4]
        if not (r and r.startswith('RCL ') and S[i + 2:i + 4] == ['4', '-'] and c and c.startswith('RCL ')
                and S[i + 5] == 'ATEXT Z' and S[i + 7] == '+' and S[i + 8] == 'STO ' + c[4:]):
            continue
        for k, t in ((0, 'the firmware\'s glyph: ' + glyph_name(s[1])),
                     (1, 'the base line of the text (R%s)' % r[4:]),
                     (3, 'ATEXT wants the bottom of the box: 4 rows below the base line'),
                     (4, 'the column (R%s)' % c[4:]),
                     (5, 'written in the standardFont (GRFNT 21); X = the next column'),
                     (6, 'and the room of the AGRAPH symbol it replaces, so the text after it stays in place'),
                     (8, 'the next column')):
            L[i + k] = _note(L[i + k], t, col)
    for i in range(1, len(S) - 1):
        if S[i] == 'CHS' and S[i - 1] == 'COS' and S[i + 1] == 'X=0?' and i > 4 and S[i - 5] == '29.530589':
            L[i] = _note(L[i], 'v2.6.0: black = the shadow, as the firmware\'s phase glyphs: the dark part at the age a '
                               'is the lit part at a + half a lunation (the cosine changes sign)', col)
        if S[i] == 'X≥Y?' and S[i - 3:i] == ['29.530589', '2', '÷']:
            L[i] = _note(L[i], 'and the dark side is on the other hand: it flips when the age is below half a lunation',
                         col)
    return L
