#!/usr/bin/env python3
"""build_next.py - the next version of ALMA47, apart from the v2.2.0 release (build/c47/, build/forum/ stay as they are).

From programs_struct/next/ (tools/build_struct_src.py build_next: the v2.2.0 source with these changes):
  - your stack (8 levels) and LASTx kept: saved at NAV's own level (LocR 09) and given back at the end
  - NAV's numbered registers in one block R07-R98 (tools/regblock.py); its end clears only that block (R-CLR 7.92):
    R00-R06 and R99 stay yours; the numbers R43-R98 and the DR R13 / R14 as in v2.2.0
  - on ALMANAC and SPLIT a key 1-8 picks that row's body: ALMA47 ends with Z its text (NAME Zn ddd.d Hc dd mm.m),
    Y its Zn, X its Hc on your stack (program PICK: N02 N03 N05 N07)

  build/dev/next/ALMA47.txt     the programs (NAV named ALMA47); NAVINIT is the release's (build/c47/NAVINIT_*.txt)
  build/dev/next/ALMA47.p47u    the same as a rejig source: the '@' header, a ';' comment on each global label
  build/dev/next/ALMA47.p47     with rejig (not in git)

MOON47 the same way (programs_struct/next/MOON47.txt, build_struct_src.build_moon(NEXT)): v2.2.0's MOON47 with your stack
(8 levels) and LASTx kept (LocR 09), its registers R07-R65 (v2.2.0's R03-R61 + 4) cleared at its end (R-CLR 7.59):
R00-R06 and R66-R99 stay yours.
  build/dev/next/MOON47.txt     the program
  build/dev/next/MOON47.p47u    the rejig source, the comments of build/forum/MOON47.p47u (their register numbers + 4)
  build/dev/next/MOON47.p47     with rejig (not in git)

  python3 tools/build_next.py
"""
import os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE]
import c47struct as C                                                         # noqa: E402
import build_struct_src as B                                                  # noqa: E402
import build_forum as F                                                       # noqa: E402
import local_labels as LL                                                     # noqa: E402

OUT = os.path.join(ROOT, 'build', 'dev', 'next')
MAIN = 'ALMA47'
COL = 40

HEAD = """@ Index:   Celestial navigation almanac, sky charts, sight reduction
@ Author:  Victor Valdes
@ Version: 2.5.0
@ Source:  https://github.com/valdesvj/almanac47
@ Tested:  C47 simulator (python/c47sim.py): every view pixel for pixel v2.2.0 but the new header, the stack and LASTx
@ Tested:  kept, R00-R06 / R99 kept, keys 1-8 on ALMANAC and SPLIT give the bodies of the PC almanac (python/native)
@ Input:   NAVINIT of v2.2.0 run once. XEQ 'ALMA47' asks TZ, DATE, UTC, LAT, LON; R/S keeps the default shown:
@          your last TZ (the clock's hours from UT, west -), the date and UT of the clock (UT = clock - TZ),
@          your last LAT / LON (Medellin when none is stored)
@ Output:  ALMANAC, key 1: Z 'SUN Zn 216.7 Hc 54 11.6' (2026-10-04 9:30 UT, 25 20 N 55 12 E), Y Zn, X Hc
@
@@NARRATIVE@@
@ ---- Technical notes ----
@ 2.5.0: ONE program (one END): the routines keep their global labels N01 ... (XEQ 'N15' as before), the old
@   inner ENDs are RTNs and the local labels are renumbered for the one program (a comment 'CALC 05 (now 37)'
@   gives the old number). Deleting ALMA47 deletes every label of it. About 45 % more CPU time than the 27
@   programs of 2.4.0 (each RTN and each jump to a global label walks the steps from the program's start).
@ As ALMA47 v2.2.0, and:
@   - your stack (X ... D with the 8-level stack) and LASTx are as before XEQ 'ALMA47' when it ends: saved with
@     LocR 9 / STOS R.00 (LASTx in R.08) and given back with RCLS R.00, the trick from the SwissMicros forum;
@   - it uses the registers R07-R98 and clears only those when it ends (R-CLR 7.92): R00-R06 and R99 stay yours;
@   - on ALMANAC and SPLIT a key 1-8 picks a body of the table (1 the Sun): ALMA47 ends with Z its text,
@     Y its Zn, X its Hc (decimal degrees) pushed on your stack.
@   - +/- on the menu or a view shows every time in UT or in local time, LT = UT + the variable TZ (the switch is
@     the variable TZLT, kept; ALMA47 makes TZ and TZLT 0 when they are missing, and asks TZ first). DATE and UTC
@     are asked in UT.
@   - the header of every view: the date and time (UT / LT) on the left, the view's name inverted in the middle,
@     the position on the right (no DR); the menu's position moved the same way.
@ The other keys as v2.2.0: + menu, up / down arrow one hour, 9 SNAP, 0 on the menu ends.
@ DOES NOT REPLACE THE NAUTICAL ALMANAC.
@
"""

MOON_HEAD = """@ Index:   Moon phase, age and the next phases
@ Author:  Victor Valdes
@ Version: 2.5.0
@ Source:  https://github.com/valdesvj/almanac47
@ Tested:  C47 simulator (python/c47sim.py) only: the page pixel for pixel v2.2.0 (16 dates 2000-2050, time zones,
@ Tested:  north and south), the stack (4 levels) and LASTx kept, R00-R06 / R66-R99 kept, R07-R65 cleared
@ Input:   none: the date and time from the clock (UT; for a clock on local time UT+4: 4 STO 'TZ')
@ Output:  the page as v2.2.0 (clock 03-10-2026 12:00 UT: LAST QUARTER, 51 % lit, age 22.4 days, HP 59.2', SD 16.1')
@
@@NARRATIVE@@
@ ---- Technical notes ----
@ 2.5.0, 2.4.0: unchanged. 2.3.0: +/- UT or LT. 2.2.2: the disc drawn with two AGRAPH words a column (the outline and the lit part merged, each half one word
@ 2^(b+1) - 2^a): the page in about 21 000 steps instead of 30 000 (3.6 s instead of 5.1 s), the same pixels.
@ As MOON47 v2.2.0, and:
@   - your stack (X ... D with the 8-level stack) and LASTx are as before XEQ 'MOON47' when it ends (LocR 9,
@     STOS R.00 / RCLS R.00, from the SwissMicros forum);
@   - it uses the registers R07-R65 and clears only those when it ends (R-CLR 7.59): R00-R06 and R66-R99 stay yours.
@ Keys: 0 turns the picture to the view from the south, +/- shows the times in UT or in LT = UT + TZ (the variable
@ TZLT keeps the choice), any other key ends. Its work matrices M7T, M7C, M7A, M7V,
@ M7W as v2.2.0 (M7T, M7C set to 0 at the end; TZ stays).
@ Needs a C47 / R47 firmware with ATEXT and the STRUCT commands (00.109.05.00a0.ALPHA of 5 Oct 2026 or later).
@
"""


def moon():
    """MOON47 of the next version: (listing, .p47u body). The comments of build/forum/MOON47.p47u, the register numbers
    in them moved as the code (+ 4)."""
    M = B.build_moon(B.NEXT)
    com = [re.sub(r'\bR(\d\d)\b', lambda m: 'R%02d' % (int(m.group(1)) + 4), l) if l.strip().startswith('REM ') else l
           for l in B.commented_moon(M)[3:]]
    return M, F.commented(com)


def programs():
    """ALMA47 as the programs of the source (one END each, v2.4.0 and before): NAV named ALMA47."""
    L = B.build_next()
    assert L[0] == 'LBL "NAV"' and not any('"NAV"' in l for l in L[1:])
    return ['LBL "%s"' % MAIN] + L[1:]


def one(L):
    """The programs of L as ONE program (v2.5.0): each inner END an RTN (none after an RTN), the local labels of the old
    programs renumbered for the one program (tools/local_labels.py), every global label kept with its name (ALMA47,
    N01 ...). Deleting ALMA47 deletes them all."""
    keep = {l[5:-1] for l in L if l.startswith('LBL "')}
    return LL.convert(L, keep=keep)


def listing():
    return one(programs())


def source(L):
    out = []
    for l in C.indent(L):
        s = l.strip()
        if s.startswith('LBL "'):
            g = s[5:-1]
            n, what = B.NEXT_NAV if g == MAIN else B.LABELS[g]
            l += ' ' * max(1, COL - len(l)) + '; %s - %s' % (MAIN if g == MAIN else n, what)
        out.append(l)
    return out


def narrative(head, name):
    """The '@' header with tools/forum/NAME.txt (what it does, how to use it, what it changes, the labels) in it."""
    lines = open(os.path.join(ROOT, 'tools', 'forum', name + '.txt'), encoding='utf-8').read().rstrip('\n').split('\n')
    text = '\n'.join('@ ' + l if l.strip() else '@' for l in lines) + '\n@'
    return head.replace('@@NARRATIVE@@', text)


def next_blocks(blocks):
    """NAV's block comments (tools/struct_comments.py, those of v2.2.0) for the next version: the defaults of the inputs
    (programs_struct/next/NAV.txt) are IF 03, so the IF 03 ... of v2.2.0 are one number higher."""
    out = []
    for step, nth, back, text in blocks:
        m = re.fullmatch(r'IF (\d\d)', step)
        if m and int(m.group(1)) >= 3:
            step = 'IF %02d' % (int(m.group(1)) + 1)
        out.append((step, nth, back, text))
        if step == '"DATE YYYY.MMDD"':
            out.insert(len(out) - 1, ('"TZ HOURS  W -"', 1, 0, 'TZ first: the hours of the clock from UT (east +, '
                                      'west -; R/S keeps the last one, 0 at first)'))
            out.insert(len(out) - 1, ('Date→ⅅ', 1, 0, 'the defaults of the inputs: DATE and UTC from the clock (UT = '
                                      'the clock - TZ); LAT and LON Medellin (6 13.9 N, 75 35.4 W) when none is stored'))
    return out


def full_programs(L):
    """The programs' steps (programs()) with the comments of build_struct_src.commented (every program, routine and
    table; the next version's programs, PICK among them), after ';' as build_forum's; the main label's line as
    source()'s."""
    import struct_comments as SC
    old, blocks = B.ORDER, SC.BLOCKS['NAV']
    B.ORDER = B.NEXT_ORDER
    SC.BLOCKS['NAV'] = next_blocks(blocks)
    try:
        com = B.commented(['LBL "NAV"'] + L[1:])
    finally:
        B.ORDER, SC.BLOCKS['NAV'] = old, blocks
    out = F.commented(com[4:])
    while not out[0].strip():
        out.pop(0)
    out[0] = source(L)[0]
    assert [l.split(';')[0].strip() for l in out if l.strip()] == L
    return out


JUMP = re.compile(r'(LBL|XEQ|GTO) (\d\d|[A-La-l])$')


def full(M):
    """ALMA47 as one program (M = listing()) with the comments of the programs (full_programs()): each step takes the
    comment of its step in the programs (difflib, the local labels and jumps compared without their number, END as
    RTN; PLN3's table that one() moves to the end of its routine found by its steps). A label with another number in
    the one program says the old one: "CALC 05 (now 37): ...". A blank line before each old program."""
    import difflib
    P = full_programs(programs())
    src = [(i, l) for i, l in enumerate(P) if l.strip()]
    code = [l.split(';')[0].strip() for _, l in src]
    # the END after an RTN or a GTO is gone in M (local_labels.merge): drop it here too, so the RTN keeps its comment
    drop = {k for k, c in enumerate(code) if c == 'END' and k + 1 < len(code) and (code[k - 1] == 'RTN' or code[k - 1].startswith('GTO '))
            and not LL.is_test(code[k - 2])}
    keyof = lambda c: JUMP.match(c).group(1) + ' #' if JUMP.match(c) else ('RTN' if c == 'END' else c)
    idx = [k for k in range(len(code)) if k not in drop]
    a, b = [keyof(code[k]) for k in idx], [keyof(c) for c in M]
    at = [None] * len(M)                                            # M's step -> index in src
    ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    for tag, i1, i2, j1, j2 in ops:
        if tag == 'equal':
            for k in range(i2 - i1):
                at[j1 + k] = idx[i1 + k]
    gone = [(i1, i2) for tag, i1, i2, _, _ in ops if tag in ('delete', 'replace')]
    for tag, i1, i2, j1, j2 in ops:                                 # a block moved: the same steps deleted elsewhere
        if tag not in ('insert', 'replace'):
            continue
        n = j2 - j1
        while n > 0 and at[j1] is None:                             # the longest head of the block found as it was
            for s in (s for d1, d2 in gone for s in range(max(0, d1 - n), d2)):
                if a[s:s + n] == b[j1:j1 + n]:
                    for k in range(n):
                        at[j1 + k] = idx[s + k]
                    break
            n -= 1
    assert sum(x is None for x in at[1:]) <= 2, 'steps of the one program with no step in the programs'
    out = []
    for i, (l, k) in enumerate(zip(C.indent(M), at)):
        if i == 0:
            out.append(source(M)[0])
            continue
        if k is None:                                               # the RTN that ends a moved table
            out.append(l)
            continue
        line = P[src[k][0]]
        com = line.split(';', 1)[1].strip() if ';' in line else ''
        old = code[k]
        if com and old != M[i] and old.startswith('LBL '):
            prog = re.match(r'(\w+) (\d\d|[A-La-l]): ', com)
            if prog and prog.group(2) == old[4:]:
                com = '%s %s (now %s): %s' % (prog.group(1), prog.group(2), M[i][4:], com[prog.end():])
            else:
                com = '(%s before) %s' % (old, com)
        if src[k][0] > 0 and not P[src[k][0] - 1].strip() and out and out[-1].strip():
            out.append('')
        out.append(l + (' ' * max(1, COL - len(l)) + '; ' + com if com else ''))
    assert [l.split(';')[0].strip() for l in out if l.strip()] == M
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    L = listing()
    open(os.path.join(OUT, 'ALMA47.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    P = full(L)
    open(os.path.join(OUT, 'ALMA47.p47u'), 'w', encoding='utf-8').write(narrative(HEAD, 'ALMA47') + '\n'.join(P) + '\n')
    M, MP = moon()
    open(os.path.join(OUT, 'MOON47.txt'), 'w', encoding='utf-8').write('\n'.join(M) + '\n')
    assert [l.split(';')[0].strip() for l in MP if l.strip()] == M
    open(os.path.join(OUT, 'MOON47.p47u'), 'w', encoding='utf-8').write(narrative(MOON_HEAD, 'MOON47') + '\n'.join(MP) + '\n')
    for name, n in (('ALMA47', len(L)), ('MOON47', len(M))):
        size = None
        if shutil.which('rejig'):
            subprocess.run(['rejig', '--validate=r47', '-o', os.path.join(OUT, name + '.p47'), os.path.join(OUT, name + '.txt')],
                           check=True)
            T = open(os.path.join(OUT, name + '.p47'), encoding='ascii').read().split('\n')
            size = T[T.index('PROGRAM') + 1]
        print('  build/dev/next/%s.txt, %s.p47u: %d steps; .p47 %s bytes' % (name, name, n, size or '? (no rejig)'))
    dm42()


def dm42():
    """the old DM42 with the C47 firmware: ALMA47 (NAVLITTLE, programs_struct/little/NAVLITTLE_240.txt: the stack kept,
    UT / LT on +/-) and MOON47 (the next version's, at most 10 structures a program) in build/dev/next/dm42/; NAVINIT:
    v2.2.0's build/dm42/NAVINIT_LITTLE.txt, unchanged"""
    import build_release_c47 as R
    d = os.path.join(OUT, 'dm42')
    os.makedirs(d, exist_ok=True)
    S, I = R.little(os.path.join(ROOT, 'programs_struct', 'little', 'NAVLITTLE_240.txt'))
    assert I == R.lines(os.path.join(R.DM42, 'NAVINIT_LITTLE.txt')), 'NAVINIT_LITTLE is the one of v2.2.0'
    M = R.moon_dm42(os.path.join(ROOT, 'programs_struct', 'next', 'MOON47.txt'), 4)
    for name, P in (('ALMA47', S), ('MOON47', M)):
        path = os.path.join(d, name + '.txt')
        open(path, 'w', encoding='utf-8').write('\n'.join(P) + '\n')
        size = None
        if shutil.which('rejig'):
            subprocess.run(['rejig', '--validate=r47', '-o', path[:-4] + '.p47', path], check=True)
            T = open(path[:-4] + '.p47', encoding='ascii').read().split('\n')
            size = T[T.index('PROGRAM') + 1]
        print('  build/dev/next/dm42/%s.txt: %d steps; .p47 %s bytes' % (name, len(P), size or '? (no rejig)'))


if __name__ == '__main__':
    main()
