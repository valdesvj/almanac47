"""heads_v260.py - the '@' headers of the v2.6.0 p47u files (ALMA47, MOON47, NAVINIT), for tools/build_release_v260.py.

The first three fields are those the C47 firmware's res/PROGRAMS/mkindex.py reads (Index: 3-8 words, Author,
Version); Source, Tested, Needs, Input and Output as res/PROGRAMS/BUILD.md lists them. head(L, text) puts a header in
place of the leading '@' block of a p47u."""

ALMA47 = r"""@ Index:   Celestial navigation almanac, sky charts, sight reduction
@ Author:  Victor Valdes
@ Version: 2.6.1
@ Source:  https://github.com/valdesvj/almanac47
@ Needs:   a C47 / R47 firmware from 22 Dec 2026 on (master; tag 00.109.06.00a0): VERS in a program (the model),
@          the astro glyphs of the standardFont, READP / DELP / IMPORTr in a program, ATEXT, GRFNT, STRUCT
@ Tested:  C47 simulator (python/c47sim.py): every view pixel for pixel v2.5.0 but the glyphs, with the C47 and the
@          R47 keys; the stack and LASTx kept, R00-R06 / R99 kept (tests/test_one_keys.py)
@ Tested:  C47 and R47 firmware (PC builds of master): VERS at the start, KEYC; INST47, every page, DEL47
@          (tests/test_disk47.py); the cubic tables found by themselves, cubic - series 0.006' (tests/test_one_cubic.py)
@ Tested:  against JPL DE421 with ERFA (IAU 2006/2000A), 2026-2030: Sun 0.011', planets 0.058', Moon 0.089',
@          stars 0.003' at most (tests/test_ephem.py); on a DM42n with the C47 firmware of 29 Dec 2026
@ Input:   installed by INST47 (it runs NAVINIT once). XEQ 'ALMA47' asks TZ, DATE, UTC, LAT, LON; R/S keeps the
@          value shown: your last TZ (hours from UT, west -), the clock's date and UT (UT = clock - TZ), your last
@          LAT / LON (Medellin until you give yours)
@ Output:  ALMANAC, key 1: Z 'SUN Zn 216.7 Hc 54 11.6' (2026-10-04 9:30 UT, 25 20 N 55 12 E), Y Zn, X Hc
@
@ ---- What it is ----
@ Almanac 47 is a celestial navigation almanac for the C47 / R47. For a date, a time (UT) and your dead-reckoning
@ position it gives the Sun, the Moon, the planets and 58 navigation stars: GHA, declination, the computed altitude
@ Hc and the azimuth Zn, ready for a sight reduction; sunrise, sunset and twilight, meridian passage, the Moon's
@ phase, and charts of the sky: the horizon, the whole sky, the Sun and Moon moving over twelve hours.
@ It does not replace the Nautical Almanac: cross-check before you navigate with it.
@
@ ---- Install ----
@ The folder PROGRAMS/ALMA47 holds INST47, ALMA47 (this file), NAVINIT, UNI47; DATA holds the cubic tables,
@ ALC2026.d47 ... ALC2030.d47 (optional). Load PROGRAMS/ALMA47/INST47.p47 (I/O, READP) and XEQ 'INST47': it loads
@ NAVINIT, runs it (the matrices, valid 2026-2030), deletes it, loads ALMA47 and deletes itself: ALMA47 READY.
@ XEQ 'DEL47' removes every program and variable of ALMA47 (it reads PROGRAMS/ALMA47/UNI47.p47). Do not use CLPALL.
@
@ ---- How to use it ----
@ XEQ 'ALMA47', R/S five times = now, here. The inputs: TZ the hours of your clock from UT (west -, 0 on UT); DATE
@ in the calculator's date format (2026.0927); UTC HH.MMSS; LAT DD.MM (south -); LON DDD.MM (west -).
@ The menu (a number, no R/S):
@   1 ALMANAC  the bodies: GHA, Dec, Hc, Zn; twilight, rise / set, meridian passage, the Moon
@   2 SPLIT    a horizon chart above, the bodies below       3 SKY    the horizon chart, each body named in turn
@   4 ANIM     the Sun and the Moon over 12 hours              5 ALLSKY the whole sky, above and below the horizon
@   6 INFO     about the program;   9 SNAP a picture of the screen;   0 the end
@ In a view: + the menu, the up / down arrows one hour later / earlier, +/- the times in UT or LT (= UT + TZ).
@ On ALMANAC and SPLIT a key 1-8 picks that row: ALMA47 ends with Z its text, Y its Zn, X its Hc (degrees).
@ The header: the date and time, the view's name, your position, and C (cubic tables) or S (series) at the end.
@ An X in the top right corner: the date is outside 2026-2030. A body below the horizon: its Hc white on black.
@
@ ---- The cubic tables (status C) ----
@ DATA/ALC<year>.d47: the Sun (with the Earth's L, B, R), Venus, Mars, Jupiter, Saturn and the nutation for GHA
@ Aries, one value every 2 days (Venus), 4 (the Sun, Mars) or 8 (Jupiter, Saturn), 25 KB a year. At each start
@ ALMA47 forgets the tables of the last run (START, in its first steps); the first time it needs the Sun or a planet
@ TGET's cubic part (CAUT) loads the file of the date's year with IMPORTr (CLD) and reads it with a cubic Lagrange
@ interpolation (the 4 nearest values). No file: the series of NAVINIT, which always stay in memory; that year is
@ not tried again in the run. Delete the files and the next start is back on the series. By hand: "ALC2027" XEQ
@ "CLD". The Moon keeps its series: a year of it would be 70 KB, and RCLEL copies the whole matrix it reads.
@ The next years: tools/update47.py of the repository makes NAVINIT and the table files for any 5 years to 2050.
@
@ ---- What it changes on your calculator ----
@ Your stack (all 8 levels) and LASTx are given back when it ends (LocR 9 / STOS R.00 ... RCLS R.00, the trick from
@ the SwissMicros forum). It uses the registers R07-R98 and clears only those (R-CLR): R00-R06 and R99 stay yours.
@ It sets the flags 10-16 for its own use (16: an R47; 47 is yours: set, the hourglass shows grains of sand).
@ It keeps its named matrices (NAVINIT's data, the cache ALMC, a loaded cubic table) and DATE, UTC, LAT, LON, TZ,
@ TZLT between runs. Memory: ALMA47 29 KB; NAVINIT's matrices 55 KB; a cubic table 29 KB while it is used. About
@ 143 KB of the 256 KB stay free after INST47.
@
@ ---- Programs and labels ----
@ One file of 28 programs: the menu ALMA47, 26 routines named N01 ... N98 and DEL47. Inside each program every
@ routine is a local label with a comment that says what it does; the N names are global only because a program can
@ hold at most 100 local labels and Almanac 47 has about 370. Written with the STRUCT commands (IF / ELSE / ENDIF,
@ DO / WHILE / ENDDO, REPEAT / UNTIL, no GTO but DEL47's), ATEXT, GRFNT, AGRAPH, PIXEL and the matrix functions.
@ KEYC ("N08", after each key read): KEY? gives a key's place, and the R47 has its arrows one row lower (up 61,
@ down 71) than the C47 (51, 61). ALMA47 asks VERS for the model once at its start (flag 16 on an R47), and
@ KEYC gives the R47 arrows the C47 codes; on a C47 it returns at once.
@ PSYB ("N81"): the symbols of the tables; the Moon, the planets and the star are the firmware's glyphs (ATEXT), the
@ Sun (not in the font) and the charts' small symbols (PSYS, the tinyFont has none) stay AGRAPH.
@ DOES NOT REPLACE THE NAUTICAL ALMANAC.
@"""

MOON47 = r"""@ Index:   Moon phase, age and the next phases
@ Author:  Victor Valdes
@ Version: 2.6.0
@ Source:  https://github.com/valdesvj/almanac47
@ Needs:   a C47 / R47 firmware from 22 Dec 2026 on (the Moon phase glyphs U+045B-0462 of the standardFont),
@          ATEXT and the STRUCT commands
@ Tested:  C47 simulator (python/c47sim.py): the page pixel for pixel v2.5.0 but the disc and the symbols (black =
@          the shadow now), 16 dates 2000-2050, time zones, north and south; the stack (4 levels) and LASTx kept,
@          R00-R06 / R66-R99 kept, R07-R65 cleared; Free42 and the DM42 builds the same pixels; on a DM42n
@ Input:   none: the date and time from the clock (UT; for a clock on local time UT+4: 4 STO 'TZ')
@ Output:  the page (clock 03-10-2026 12:00 UT: LAST QUARTER, 51 % lit, age 22.4 days, HP 59.2', SD 16.1')
@
@ ---- What it is ----
@ MOON47 shows the Moon's phase for now, from the calculator's clock: the Moon drawn as it looks (black = the
@ shadow, as the firmware's phase glyphs), the part lit (%), its age in days, its horizontal parallax HP and
@ semi-diameter SD (for sextant work), and the dates and times of the next new Moon, first quarter, full Moon and
@ last quarter, with the eight phase symbols and today's one inverted. It uses the 20 largest terms of the Moon
@ (Meeus, Astronomical Algorithms ch. 47): the phase times within about 4 minutes, HP within 0.03'.
@
@ ---- How to use it ----
@ Load MOON47 and XEQ 'MOON47'. It asks nothing: it reads the date and time from the clock as UT. If your clock is
@ on local time, store the zone once: 4 STO "TZ" for a clock on UT+4 (TZ stays for the next runs).
@   0          turns the picture to the view from the south, and back
@   +/-        the clock line and the next phases in UT or in LT = UT + TZ (the variable TZLT keeps the choice)
@   any other key ends
@
@ ---- What it changes on your calculator ----
@ Your stack and LASTx are given back at the end (LocR 9 / STOS, the trick from the SwissMicros forum). It uses the
@ registers R07-R65 and clears only those: R00-R06 and R66-R99 stay yours. Its work matrices M7T, M7C, M7A, M7V, M7W
@ stay (M7T and M7C set to 0 at the end); TZ and TZLT stay. It needs no other program: not ALMA47, not NAVINIT.
@
@ ---- Programs and labels ----
@ One program, MOON47, with one global label; every routine is a local label with a comment. The disc is drawn
@ column by column with two AGRAPH words (LBL 01-04); the text and the phase symbols are written with ATEXT in
@ GRFNT 21 (LBL 25, 26, 41 and the symbol table LBL 48-55: one firmware glyph each). Written with the STRUCT
@ commands (no GTO).
@
@ ---- Technical notes ----
@ 2.6.0: the phase symbols are the firmware's glyphs (ATEXT, no AGRAPH bitmaps) and the disc follows them: black is
@ the shadow (the cosine of the age changes sign, LBL 03). 2.3.0: +/- UT or LT. 2.2.2: the disc with two AGRAPH
@ words a column (each half one word 2^(b+1) - 2^a): the page in about 21 000 steps instead of 30 000.
@"""

NAVINIT = r"""@ Index:   Matrices for ALMA47, valid 2026-2030
@ Author:  Victor Valdes
@ Version: 2.6.0
@ Source:  https://github.com/valdesvj/almanac47
@ Tested:  C47 firmware (PC simulator) and a DM42n: ends with MATRICES READY: FAST 2026-2030; its series against
@          JPL DE421 (tests/test_ephem.py): Sun 0.016', planets 0.082', Moon 0.105' at most, 2026-2030
@ Input:   none (run by INST47, which deletes it after)
@ Output:  the matrices ALMA47 reads (Sun, Moon, planets, nutation, the star catalogue ST, the cache ALMC)
@ Output:  and the message MATRICES READY: FAST 2026-2030
@
@ ---- What it is ----
@ NAVINIT builds the data that ALMA47 (Almanac 47) needs, as named matrices: the series of the Earth and the planets
@ (VSOP87 fitted to 2026-2030: smaller and quicker than the full series), the Moon (Meeus ch. 47 and terms fitted to
@ JPL DE421, valid at any date), the nutation and the catalogue of 58 stars. tools/update47.py of the repository
@ fits the series to any other 5 years to 2050 and writes this program again.
@
@ ---- How to use it ----
@ INST47 loads it from PROGRAMS/ALMA47, runs it and deletes it: the matrices stay. By hand: READP, XEQ 'NAVINIT',
@ then GTO 'NAVINIT' and DELP. Run it again only for another period (DEL47, then INST47 with the new NAVINIT).
@
@ ---- What it changes on your calculator ----
@ The named matrices below and the cache ALMC (about 55 KB), and the small variables KQA2, KQA3, KR, VAL (the
@ period, shown by ALMA47's menu). It clears the stack at the end; the numbered registers are not touched.
@
@ ---- Programs and labels ----
@ One program, NAVINIT, with one global label; each group of matrices is built by a local routine (LBL 01-04):
@   NU           01  nutation: the 10 largest terms of IAU 1980
@   ST           02  the star catalogue: 58 stars, RA, Dec and proper motion (J2000)
@   ML MB        03  the Moon: longitude and distance, latitude (Meeus ch. 47); MCL MCB terms fitted to JPL DE421
@   VL VB VR     04  the Earth for the Sun (L B R); EEL EEB EER the same for the planets
@   VNL ... SAR  04  Venus, Mars, Jupiter, Saturn (L B R)
@ Each series row: [A (power 0), A (power 1), A (power 2), B, C]: A tau^n cos(B + C tau), 1E-8 rad or au, tau in
@ Julian millennia (TT) from J2000; VL's first row holds the period (its first and its end JD).
@"""


# what each matrix is, for the comment on its STO in NAVINIT
MATRICES = {
    'NU': 'nutation: the 10 largest terms of IAU 1980', 'ST': 'the 58 navigation stars: RA, Dec, proper motion',
    'ML': 'the Moon: longitude and distance terms (Meeus ch. 47)', 'MB': 'the Moon: latitude terms (Meeus ch. 47)',
    'MCL': 'the Moon: longitude terms fitted to JPL DE421', 'MCB': 'the Moon: latitude terms fitted to JPL DE421',
    'VL': 'the Earth for the Sun: L (its first row: the period)', 'VB': 'the Earth for the Sun: B',
    'VR': 'the Earth for the Sun: R', 'EEL': 'the Earth for the planets: L', 'EEB': 'the Earth for the planets: B',
    'EER': 'the Earth for the planets: R', 'VNL': 'Venus: L', 'VNB': 'Venus: B', 'VNR': 'Venus: R', 'MAL': 'Mars: L',
    'MAB': 'Mars: B', 'MAR': 'Mars: R', 'JUL': 'Jupiter: L', 'JUB': 'Jupiter: B', 'JUR': 'Jupiter: R',
    'SAL': 'Saturn: L', 'SAB': 'Saturn: B', 'SAR': 'Saturn: R', 'ALMC': 'the cache of the last sky ALMA47 computed',
    'ALMQ': 'the cache\'s key', 'VAL': 'the period, shown by ALMA47\'s menu'}


def head(L, text):
    """L (p47u lines) with text in place of its leading '@' block"""
    k = 0
    while k < len(L) and L[k].startswith('@'):
        k += 1
    return text.split('\n') + L[k:]


def matrix_notes(L, col=24):
    """a comment on each STO "<matrix>" of NAVINIT that has none"""
    out = []
    for l in L:
        s = l.split(' ;', 1)[0].strip()
        if ' ;' not in l and s.startswith('STO "') and s[5:-1] in MATRICES:
            l = l.rstrip().ljust(max(col, len(l.rstrip()) + 2)) + '; ' + MATRICES[s[5:-1]]
        out.append(l)
    return out
