#!/usr/bin/env python3
"""test_one_cubic.py - the cubic almanac tables (status C) in v2.6.0's ALMA47 (tools/build_release_v260.py cubic(),
programs_struct/one/CUBIC.txt): TGET's cubic part, CAUT and CLD in the program of N49, SUNA's L B R of the Earth from
the tables (flag 14), the status letter C, the automatic choice at ALMA47's start (START: flag 15, ALY, no table).

  1. the listing: the programs of ALMA47, N49, N15, the five status letters and PSYB (N81: the firmware glyphs) are the
     only ones changed, their structures VALID; UNI47 deletes the new variables
  2. c47sim, ALMA47 with NAVINIT_FAST (ALMA47's own start as SETUP: R43-R98, C1 ..., START): the series alone (flag 15
     clear) and then, after SETUP again, the automatic choice with DATA/ALC2027.d47 there: SUNA (N15) PLN2 (N28) for
     the 4 planets and MOO2 (N25) at n times of 2027: cubic - series below 0.02', the Moon the same (its series);
     the 18 series stay in memory; R00-R06 and R99 kept
     view 1 ALMANAC without and with the file: the same screens but the status letter, S then C (8 x 12 dots)
  3. the switch: 2028 loads ALC2028.d47 by itself (CAUT), 2029 (no file) the series, no file tried again in 2029,
     back to 2027; the files deleted: the next start of ALMA47 takes the series, no table left in memory;
     CLD by hand: a missing file "NO FILE", flag 13 clear; ALC2027 loaded
  4. the firmware (t47, C47T47 or ~/opt/c43-vers/t47c47): ALMA47.p47, NAVINIT, SETUP; N15 and N28 with no file, then
     with DATA/ALC2027.d47 and SETUP again (the automatic choice): cubic - series as in c47sim; the free memory

    python3 tools/build_release_v260.py && python3 tests/test_one_cubic.py [n]   (n times of 2027, default 12)
"""
import os, random, re, shutil, subprocess, sys, tempfile
from decimal import Decimal as D
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in ('tests', 'tools', 'python', os.path.join('python', 'native'), os.path.join('tools', 'almanac')):
    sys.path.insert(0, os.path.join(ROOT, p))
import c47sim, c47struct as C, c47astro as A, cubic47, navser47       # noqa: E402
import test_navopt as T                                               # noqa: E402

NEW = os.path.join(ROOT, 'build', 'v' + os.environ.get('REL', '2.6.1'), 'c47_r47', 'PROGRAMS', 'ALMA47')
OLD = os.path.join(ROOT, 'build', 'v2.5.0', 'c47', 'PROGRAMS', 'ALMA47', 'ALMA47.txt')
T47 = os.environ.get('C47T47', os.path.expanduser('~/opt/c43-vers/t47c47'))
SER = navser47.SERIES
FAILS = []


def check(ok, what):
    print(('  ok    ' if ok else '  FAIL  ') + what)
    if not ok:
        FAILS.append(what)


def lines(f):
    return [l for l in open(f, encoding='utf-8').read().split('\n') if l.strip()]


def setup(L):
    """ALMA47's start up to its first INPUT, as LBL "SETUP": the numbers in R43-R98 and the named values it makes"""
    k = L.index('"DATE YYYY.MMDD"')
    return ['LBL "SETUP"'] + L[1:k] + ['RTN', 'END']


def load(L, data):
    src = lines(os.path.join(ROOT, 'build', 'c47', 'NAVINIT_FAST.txt'))
    tmp = tempfile.mkdtemp(prefix='one')
    files = []
    for i, pr in enumerate(T.split(src + L + setup(L))):
        f = os.path.join(tmp, 'p%d.txt' % i)
        open(f, 'w', encoding='utf-8').write('\n'.join(pr) + '\n')
        files.append(f)
    c = c47sim.load(files)
    c.flags.add(82)
    c.grfnt = 21
    c.datadir = data
    c.run('NAVINIT', maxsteps=10 ** 8)
    for k, v in (('DATE', '2027.0510'), ('UTC', '7.30'), ('LAT', '25.20'), ('LON', '55.12'), ('TZ', '0')):
        c.reg[k] = D(v)
    c.s = [D(0)] * 4
    c.run('SETUP', maxsteps=10 ** 7)
    c.tally = __import__('collections').Counter()
    c.count = lambda op, x: None
    return c


def run(c, label, *args):
    c.s = [D(0)] * 4
    c.lift = True
    for v in args:
        c.push(v if isinstance(v, str) else D(repr(v)))
    c.run(label, maxsteps=10 ** 8)
    return c.s


def sky(c, j):
    """N15 (Sun GHA Dec, Aries), N28 for the 4 planets (GHA Dec), N25 (Moon GHA Dec) at the JD j"""
    s = [float(x) for x in run(c, 'N15', j)[:3]]
    p = [[float(x) for x in run(c, 'N28', b)[:2]] for b in (1, 2, 3, 4)]
    run(c, 'N15', j)
    m = [float(x) for x in run(c, 'N25')[:2]]
    return s, p, m


def worst(a, b):
    d = [T.adiff(a[0][0], b[0][0]), abs(a[0][1] - b[0][1]) * 60, T.adiff(a[0][2], b[0][2])]
    for k in range(4):
        d += [T.adiff(a[1][k][0], b[1][k][0]), abs(a[1][k][1] - b[1][k][1]) * 60]
    return max(d), max(T.adiff(a[2][0], b[2][0]), abs(a[2][1] - b[2][1]) * 60)


def listing():
    print('== 1. the listing')
    O, N = lines(OLD), lines(os.path.join(NEW, 'ALMA47.txt'))
    po, pn = C.split(O), C.split(N)
    changed = sorted({l[5:-1] for P, Q in zip(po, pn) if C.plain(P) != C.plain(Q) for l in P if l.startswith('LBL "N')}
                     - {'N08'})
    check(len(po) == len(pn), '%d programs, as v2.5.0' % len(pn))
    want = ['N01', 'N04', 'N06', 'N15', 'N16', 'N17', 'N18', 'N19', 'N49', 'N61', 'N62']
    want = sorted(set(want) | {l[5:-1] for P in pn if 'LBL "N81"' in P for l in P if l.startswith('LBL "N')})  # PSYB: the glyphs
    check([n for n in changed if n != 'N63'] == want, 'changed: the programs of %s (N63: KEYC)' % ' '.join(changed))
    check(all(not C.check(P) for P in pn), 'every program VALID')
    u = lines(os.path.join(NEW, 'UNI47.txt'))
    new = ('ALY', 'CAA', 'CAJ', 'CSU', 'CVE', 'CMA', 'CJU', 'CSA', 'CRW', 'CW0', 'CW1', 'CW2', 'CW3')
    check(all('DELITM "%s"' % v in u for v in new), 'UNI47 deletes %s' % ' '.join(new))
    return N


def sim(N, n):
    print('== 2. c47sim: cubic - series, 2027')
    data = tempfile.mkdtemp(prefix='alc')
    cubic47.write(2027, out=data)
    cubic47.write(2028, out=data)
    c = load(N, data)
    check(15 in c.flags and 13 not in c.flags and float(c.rget('ALY')) == 0 and all(k in c.mats for k in SER),
          'the start of ALMA47 (SETUP): flag 15 (automatic), no table yet (flag 13 clear), ALY 0, the series in memory')
    rnd = random.Random(47)
    J1, J2 = A.jd(2027, 1, 2), A.jd(2027, 12, 30)
    js = [A.jd(2027, 5, 10, 7.5)] + [J1 + rnd.random() * (J2 - J1) for _ in range(n - 1)]
    c.flags.discard(15)                                             # the series alone: the reference
    st0 = c.steps
    ref = [sky(c, j) for j in js]
    ns = (c.steps - st0) // len(js)
    r = A.Sun(js[0])
    check(T.adiff(ref[0][0][0], r.gha) < 0.01 and abs(ref[0][0][1] - r.dec) * 60 < 0.01 and 13 not in c.flags,
          'the series (NAVINIT_FAST, flag 15 clear): SUNA 2027-05-10 07:30 = python/native %.5f %.5f'
          % (ref[0][0][0], ref[0][0][1]))
    for k in ('0', '1', '2', '3', '4', '5', '6', '99'):
        c.reg[k] = D(1000 + int(k))
    c.s = [D(0)] * 4
    c.run('SETUP', maxsteps=10 ** 7)                                # a new start of ALMA47: the automatic choice
    reads = []
    imp = c.import_d47
    c.import_d47 = lambda fn: (reads.append(os.path.basename(fn)), imp(fn))
    st0 = c.steps
    got = [sky(c, j) for j in js]
    nc = (c.steps - st0) // len(js)
    check(reads == ['ALC2027.d47'] and {10, 13, 15} <= c.flags and all(k in c.mats for k in SER)
          and all(k in c.mats for k in ('ML', 'MB', 'MCL', 'MCB')),
          'the first date of 2027 loads DATA/ALC2027.d47 by itself (%s): flags 10 13 15, the series kept' % reads)
    w = [worst(g, f) for g, f in zip(got, ref)]
    check(max(x[0] for x in w) < 0.02, 'SUNA, Aries, PLN2 x 4 at %d times: cubic - series at most %.4f\''
          % (len(js), max(x[0] for x in w)))
    check(max(x[0] for x in w) > 0, 'the values do come from the tables (cubic - series not 0)')
    check(max(x[1] for x in w) == 0, 'MOO2: the Moon from its series, the same as without the tables')
    check(all(c.reg.get(k) == D(1000 + int(k)) for k in ('0', '1', '2', '3', '4', '5', '6', '99')),
          'R00-R06 and R99 kept by START, CLD, TGET, SUNA')
    print('  steps for SUNA + 4 x PLN2 + SUNA + MOO2: series %d, cubic %d (the first with the file read)' % (ns, nc))
    c.import_d47 = imp
    return c, data


def switch(c, data):
    print('== 3. the switch (CAUT), no file: the series')
    reads = []
    imp = c.import_d47
    c.import_d47 = lambda fn: (reads.append(os.path.basename(fn)), imp(fn))
    J27, J28, J29 = A.jd(2027, 5, 10, 7.5), A.jd(2028, 2, 3, 21.25), A.jd(2029, 8, 1, 3.0)
    sky(c, J27)
    del reads[:]
    a = sky(c, J28)
    r = A.Sun(J28)
    check(reads == ['ALC2028.d47'] and 13 in c.flags and float(c.rget('ALY')) == 2028
          and T.adiff(a[0][0], r.gha) < 0.02 and abs(a[0][1] - r.dec) * 60 < 0.02,
          '2028: CAUT loads ALC2028.d47 by itself (%s), SUNA = python/native' % reads)
    del reads[:]
    a = sky(c, J29)
    r = A.Sun(J29)
    check(reads == [] and 13 not in c.flags and all(k in c.mats for k in SER)
          and not any(k in c.mats or k in c.reg for k in cubic47.STEPS)
          and T.adiff(a[0][0], r.gha) < 0.01 and abs(a[0][1] - r.dec) * 60 < 0.01,
          '2029, no ALC2029: the series, flag 13 clear, no table kept, SUNA = python/native')
    sky(c, J29 + 1)
    check(reads == [] and float(c.rget('ALY')) == 2029, '2029 again: no file tried (ALY 2029)')
    sky(c, J27)
    check(reads == ['ALC2027.d47'] and 13 in c.flags, 'back to 2027: ALC2027.d47 again (%s)' % reads)
    for f in os.listdir(data):                                      # the user deletes the files
        os.rename(os.path.join(data, f), os.path.join(data, f + '.off'))
    del reads[:]
    c.s = [D(0)] * 4
    c.run('SETUP', maxsteps=10 ** 7)                                # the next start of ALMA47
    check(13 not in c.flags and not any(k in c.mats or k in c.reg for k in cubic47.STEPS),
          'the files deleted, ALMA47 started again: the tables of the last run are gone (memory free)')
    a = sky(c, J27)
    r = A.Sun(J27)
    check(reads == [] and 13 not in c.flags and T.adiff(a[0][0], r.gha) < 0.01 and abs(a[0][1] - r.dec) * 60 < 0.01,
          '2027 without its file: back to the series of NAVINIT, SUNA = python/native')
    for f in os.listdir(data):
        os.rename(os.path.join(data, f), os.path.join(data, f[:-4]))
    s = run(c, 'CLD', 'ALC2031')
    check(s[0] == 'NO FILE' and 13 not in c.flags and all(k in c.mats for k in SER)
          and not any(k in c.mats or k in c.reg for k in cubic47.STEPS),
          'CLD "ALC2031" by hand (no file): X "NO FILE", flag 13 clear, the series there, no table kept')
    s = run(c, 'CLD', 'ALC2027')
    check(s[0] == 'ALC2027' and 13 in c.flags, 'CLD "ALC2027" by hand: X "ALC2027", flag 13')
    c.import_d47 = imp


def screens(N, data):
    print('== 2b. view 1 ALMANAC: the status letter C')
    L = ['LBL "NAV"'] + N[1:]

    empty = tempfile.mkdtemp(prefix='nodata')

    def view(files):
        c = load(L, data if files else empty)                     # ALMA47's own start chooses (START)
        for k, v in (('DATE', '2027.0510'), ('UTC', '7.30'), ('LAT', '25.20'), ('LON', '55.12'), ('TZ', '0')):
            c.reg[k] = D(v)
        c.flags.add(81)
        c.s = [D(0)] * 4
        c.frames, c.pix, c.keys = [], [], [72, 82, 82]
        try:
            c.run('NAV', maxsteps=10 ** 8)
        except StopIteration:                                       # the keys used up: the run ends
            pass
        return [set(f) for f in c.frames]
    a, b = view(False), view(True)
    box = {(y, x) for y in range(226, 238) for x in range(386, 398)}
    diff = [x ^ y for x, y in zip(a, b)]
    check(len(a) == len(b) > 1 and all(d <= box for d in diff) and diff[1],
          'the same %d screens but the status letter (top right, %d dots)' % (len(b), len(diff[1])))
    S = ['...######...', '..########..', '..##....##..', '..##........', '..###.......', '...####.....',
         '.....####...', '.......###..', '........##..', '..##....##..', '..########..', '...######...']
    C_ = ['....#####...', '...#######..', '..###...##..'] + ['..##........'] * 6 + ['..###...##..', '...#######..',
                                                                                     '....#####...']

    def letter(f):
        return [''.join('#' if (y, x) in f else '.' for x in range(386, 398)) for y in range(237, 225, -1)]
    check(letter(a[1]) == S and letter(b[1]) == C_, 'S without the file, C with DATA/ALC2027.d47 (loaded by ALMA47 itself)')


def firmware(data):
    print('== 4. the firmware (%s)' % T47)
    if not os.path.exists(T47):
        check(False, 'no t47 at %s (C47T47=...)' % T47)
        return
    w = tempfile.mkdtemp(prefix='t47')
    os.makedirs(os.path.join(w, 'PROGRAMS'))
    os.makedirs(os.path.join(w, 'DATA'))
    if os.path.isdir(os.path.join(os.path.dirname(T47), 'res')):              # the build's res (css, fonts), as test_one_keys
        os.symlink(os.path.join(os.path.dirname(T47), 'res'), os.path.join(w, 'res'))
    for n in ('ALMA47', 'NAVINIT'):
        shutil.copy(os.path.join(NEW, n + '.p47'), os.path.join(w, 'PROGRAMS'))
    f = os.path.join(w, 'SETUP.txt')
    open(f, 'w', encoding='utf-8').write('\n'.join(setup(lines(os.path.join(NEW, 'ALMA47.txt')))) + '\n')
    subprocess.run(['rejig', '--validate=r47', '-o', os.path.join(w, 'PROGRAMS', 'SETUP.p47'), f], check=True,
                   capture_output=True)
    shutil.copy(os.path.join(data, 'ALC2027.d47'), os.path.join(w, 'ALC2027.src'))
    j = A.jd(2027, 5, 10, 7.5)
    script = '\n'.join([
        'readp NAVINIT.p47', 'readp ALMA47.p47', 'readp SETUP.p47', 'clstk; xeq NAVINIT',
        'clstk; xeq SETUP', 'clstk; nim %r; xeq N15; puts "S [reg X] [reg Y]"' % j,
        'clstk; nim 2; xeq N28; puts "M [reg X] [reg Y]"', 'clstk; mem#; puts "F [reg X]"',
        'file copy -force ALC2027.src DATA/ALC2027.d47',
        'clstk; xeq SETUP', 'clstk; nim %r; xeq N15; puts "S [reg X] [reg Y]"' % j,
        'clstk; nim 2; xeq N28; puts "M [reg X] [reg Y]"', 'clstk; mem#; puts "F [reg X]"']) + '\n'
    open(os.path.join(w, 'one.t47'), 'w').write(script)
    r = subprocess.run([T47, '--reset', '--script', 'one.t47'], cwd=w, capture_output=True, text=True, timeout=900)
    out = [l for l in r.stdout.split('\n') if re.match(r'(S|M|F) ', l)]
    if len(out) != 6:
        check(False, 'the firmware run: %s' % (r.stdout + r.stderr)[-400:])
        return
    v = [[float(x) for x in re.findall(r'-?\d+\.\d+(?:e-?\d+)?', l)[:2]] for l in (out[0], out[1], out[3], out[4])]
    print('  ' + '\n  '.join(out))
    d = max(T.adiff(v[2][0], v[0][0]), abs(v[2][1] - v[0][1]) * 60, T.adiff(v[3][0], v[1][0]), abs(v[3][1] - v[1][1]) * 60)
    check(0 < d < 0.02, 'the firmware, DATA/ALC2027.d47 found by itself: SUNA and PLN2 Mars, cubic - series %.4f\'' % d)
    f0, f1 = (int(float(out[k].split()[1])) for k in (2, 5))
    print('  free memory: series alone %d bytes, with the table of 2027 %d (%d)' % (f0, f1, f1 - f0))


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    N = listing()
    c, data = sim(N, n)
    screens(N, data)
    switch(c, data)
    firmware(data)
    print('%d failed' % len(FAILS) if FAILS else 'ALL OK')
    return len(FAILS)


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
