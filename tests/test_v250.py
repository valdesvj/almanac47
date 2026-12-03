#!/usr/bin/env python3
"""test_v250.py - v2.5.0 "One End": ALMA47 (C47 / R47) as ONE program with its global labels (tools/build_next.py one(),
tools/build_release_v250.py, build/v2.5.0/)

  1. listing   build/dev/next/ALMA47.txt and build/v2.5.0/c47/ALMA47.txt are the build: one END, the same global labels
               in the same order as the 27 programs (build_next.programs()), every jump has its label, the structures
               VALID, the same steps but labels, jumps and END / RTN; no routine runs on into the next one (the step
               before each label that started a program is an RTN or a GTO, not after a test); the p47u the same steps
  2. release   build/v2.5.0/: c47/ the build, r47/ its R47 arrows, MOON47 / dm42 / free42 = v2.4.0's files; the headers,
               QUICKSTART, the labels file, the READMEs, the notes and the manuals' sources say v2.5.0 and one program
  3. --fw      python/c47sim.py: every frame of every page pixel for pixel against the 27 programs (tests/test_one47.py
               screens); the C47 firmware: each page no error, the same registers, the CPU time (test_one47 firmware);
               and the routines called from the keyboard after a run (N15 the Sun, N25 the Moon, N38 sunrise): the same
               stack as the 27 programs, no error (a routine that ran on into the next one would leave another stack)

  python3 tests/test_v250.py [--fw [n]]     (n random cases of c47sim, default 8)
"""
import filecmp, os, re, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tests')]
import build_next as NX                                              # noqa: E402
import build_r47_v230 as R4                                          # noqa: E402
import c47struct as C                                                # noqa: E402
import local_labels as LL                                            # noqa: E402

REL = os.path.join(ROOT, 'build', 'v2.5.0')
PREV = os.path.join(ROOT, 'build', 'v2.4.0')
bad = 0


def ok(cond, what):
    global bad
    bad += not cond
    print('  %s  %s' % ('ok  ' if cond else 'FAIL', what))


def lines(p):
    return [l.rstrip('\n') for l in open(p, encoding='utf-8') if l.strip()]


def text(*p):
    return open(os.path.join(*p), encoding='utf-8').read()


def same(a, b):
    return os.path.exists(a) and os.path.exists(b) and filecmp.cmp(a, b, shallow=False)


def listing():
    print('== ALMA47: one program')
    P, M = NX.programs(), NX.listing()
    ok(M == lines(os.path.join(NX.OUT, 'ALMA47.txt')) == lines(os.path.join(REL, 'c47', 'ALMA47.txt')),
       'build/dev/next/ and build/v2.5.0/c47/ALMA47.txt are the build, %d steps (27 programs: %d)' % (len(M), len(P)))
    ok(M.count('END') == 1 and M[-1] == 'END', 'one END, the last step')
    glob = lambda L: [l for l in L if l.startswith('LBL "')]
    ok(glob(M) == glob(P) and len(set(glob(M))) == len(glob(M)),
       '%d global labels, the same and in the same order as the 27 programs' % len(glob(M)))
    ok(sorted(l for l in M if re.match(r'(XEQ|GTO) "', l)) == sorted(l for l in P if re.match(r'(XEQ|GTO) "', l)),
       'the same named XEQ (XEQ "N15" ...)')
    miss = [l for l in M if re.fullmatch(r'(?:XEQ|GTO) (\d\d|[A-La-l])', l) and 'LBL ' + l[4:] not in M]
    ok(not miss, 'every jump has its label %s' % miss[:3])
    ok(not C.check(M), 'the structures VALID')
    strip = lambda L: sorted(l for l in L if not re.match(r'(LBL|XEQ|GTO) (\d\d|[A-La-l])$|END$|RTN$', l))
    ok(strip(M) == strip(P), 'the same steps but the local labels, their jumps, END / RTN')
    starts = [P[i + 1] for i, l in enumerate(P[:-1]) if l == 'END']
    fall = []
    for g in starts:
        i = M.index(g)
        prev, prev2 = M[i - 1], M[i - 2]
        if not (prev == 'RTN' or prev.startswith('GTO ')) or LL.is_test(prev2):
            fall.append(g)
    ok(len(starts) == P.count('END') - 1 and not fall, 'each of the %d labels that started a program comes after an RTN or a GTO '
       '(no test before it): no routine runs on into the next %s' % (len(starts), fall[:3]))
    for f in (os.path.join(NX.OUT, 'ALMA47.p47u'), os.path.join(REL, 'c47', 'p47u', 'ALMA47.p47u')):
        S = [l.split(';')[0].strip() for l in text(f).split('\n') if l.strip() and not l.startswith('@')]
        ok(S == M, '%s: the same steps, the comments after ;' % os.path.relpath(f, ROOT))
    now = [l for l in text(REL, 'c47', 'p47u', 'ALMA47.p47u').split('\n') if re.search(r'; \w+ \S+ \(now ', l)]
    ok(now and all(re.search(r'LBL (\S+)\s+; \w+ \S+ \(now \1\): ', l) for l in now),
       '%d renumbered labels say their old number: %s' % (len(now), now[0].split(';')[1].strip()[:50] if now else ''))


def release():
    print('== build/v2.5.0/')
    A = lines(os.path.join(REL, 'c47', 'ALMA47.txt'))
    ok(lines(os.path.join(REL, 'r47', 'ALMA47.txt')) == R4.r47(A), 'r47/ALMA47.txt: the C47 one with the R47 arrows')
    for a, b in (('c47/MOON47.txt', 'c47/MOON47.txt'), ('dm42/NAVLITTLE.txt', 'dm42/NAVLITTLE.txt'),
                 ('dm42/MOON47.txt', 'dm42/MOON47.txt'), ('free42/NAVFULL.txt', 'free42/NAVFULL.txt'),
                 ('free42/NAVLITTLE.txt', 'free42/NAVLITTLE.txt'), ('free42/MOON47.txt', 'free42/MOON47.txt'),
                 ('free42/NAVFULL.raw', 'free42/NAVFULL.raw'), ('free42/NAVLITTLE.raw', 'free42/NAVLITTLE.raw'),
                 ('free42/MOON47.raw', 'free42/MOON47.raw')):
        ok(same(os.path.join(REL, a), os.path.join(PREV, b)), '%s = v2.4.0\'s' % a)
    for p in ('ALMA47', 'MOON47'):
        ok('@ Version: 2.5.0\n' in text(REL, 'c47', 'p47u', p + '.p47u'), 'p47u/%s.p47u: Version 2.5.0' % p)
    ok('ALMA47 is ONE program (one END)' in text(REL, 'c47', 'p47u', 'ALMA47.p47u'), 'ALMA47.p47u: its text says one program')
    q = text(REL, 'c47', 'QUICKSTART.txt')
    ok(q.startswith('Almanac 47 v2.5.0 "One End"') and 'WHAT IS NEW IN v2.5.0' in q and 'DELP deletes ALMA47' in q
       and 'v2.4.0.zip' not in q, 'QUICKSTART: v2.5.0, one program, the v2.5.0 zips')
    ok(text(REL, 'r47', 'QUICKSTART.txt').startswith('Almanac 47 v2.5.0 "One End" - QUICK START, R47 KEYBOARD')
       and 'v2.5.0 "One End"' in text(REL, 'r47', 'README_R47.txt'), 'r47/: QUICKSTART and README v2.5.0')
    lab = text(REL, 'c47', 'ALMA47_LABELS.txt')
    ok(lab.startswith('ALMA47 v2.5.0 "One End"') and 'ALMA47 is ONE program' in lab and '26 programs;' not in lab,
       'ALMA47_LABELS: v2.5.0, one program')
    for d, f in (('dm42', 'README_DM42.txt'), ('free42', 'README_F42.txt')):
        t = text(REL, d, f)
        ok('v2.5.0 "One End": ' in t and 'v2.4.0 "Here and Now" ' not in t.split(chr(10))[0], '%s/%s: v2.5.0 and its note' % (d, f))
    ok('# Almanac 47 v2.5.0 "One End"' in text(ROOT, 'RELEASE_NOTES_v2.5.0.md'), 'RELEASE_NOTES_v2.5.0.md')
    mn = text(ROOT, 'tools', 'generators', 'manual_nav.py')
    ok("VERSION = '2.5.0'" in mn and 'ALMA47 is 26 programs' not in mn and 'One program, one END' in mn
       and 'version 2.5.0' in text(ROOT, 'tools', 'generators', 'build_port_manuals.py')
       and 'Almanac 47 v2.5.0' in text(ROOT, 'tools', 'generators', 'build_manual.py'), 'the manuals\' sources: v2.5.0')


def keyboard():
    """N15, N25, N38 by XEQ from the keyboard (the simulator's script) after a run of ALMA47 stopped at its first key
    wait: the stack of the one program = the 27 programs'."""
    import test_fw_c47 as T
    print('== the C47 firmware: routines called from the keyboard after a run')
    calls = [('PJ', 'N15'), ('PJ', 'N15', 'PJ', 'N25'), ('PR', 'N38'), ('PJ', 'N15', 'PJ', 'N25', 'PR', 'N38')]
    extra = ['LBL "PJ"', '2461317.896', 'RTN', 'LBL "PR"', '2461317.5', 'ENTER', '25.333', 'ENTER', '55.2', 'RTN']

    def run(src):
        d = T.tmp()
        nav = os.path.join(d, 'ALMA47.txt')
        T.stop_copy(src, nav)
        L = [x for l in lines(nav) for x in ({'Date→ⅅ': ['RCL "DATE"', 'x→ⅅ'], 'Time→ℸ': ['RCL "UTC"', 'H.MS→ℸ']}.get(l, [l]))]
        open(nav, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
        subprocess.run(['rejig', '-o', nav[:-4] + '.p47', nav], check=True, capture_output=True)
        files = [T.p47(os.path.join(T.INIT_C47, 'NAVINIT_FAST.txt'), d, copy=True), nav[:-4] + '.p47',
                 T.helper(d, T.INPUTS, [], extra)]
        tcl = ['readp %s' % f for f in files] + ['xeq NAVINIT', 'xeq TSET', 'xeq ALMA47'] + ['press R/S'] * 5
        for k, c in enumerate(calls):
            tcl += ['xeq %s' % x for x in c] + ['puts "C%d=[reg X] [reg Y] [reg Z] [reg T]"' % k]
        out, err = T.sim(d, tcl)
        shutil.rmtree(d, ignore_errors=True)
        return [l for l in out if re.match(r'C\d=', l)], err
    old = tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False, encoding='utf-8')
    old.write('\n'.join(NX.programs()) + '\n'); old.close()
    a, ea = run(old.name)
    b, eb = run(os.path.join(REL, 'c47', 'ALMA47.txt'))
    os.remove(old.name)
    for k, c in enumerate(calls):
        ok(len(a) == len(b) == len(calls) and a[k] == b[k] and not ea and not eb,
           'XEQ %s: %s' % (' '.join(c[1::2]), b[k][3:] if k < len(b) else 'no result'))


def fw(n):
    import test_one47 as O                                          # O.OLD: the 27 programs
    O.NEW = os.path.join(REL, 'c47', 'ALMA47.txt')
    O.screens(n)
    O.firmware()
    global bad
    bad += len(O.BAD)
    keyboard()


def main():
    listing()
    release()
    if '--fw' in sys.argv:
        fw(int(next((a for a in sys.argv[1:] if a.isdigit()), 8)))
    print('%d failed' % bad if bad else 'ALL OK')
    return bad


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
