# manual_nav.py - part 1 of the user manual: using ALMA47 on the C47 / R47 (v2.6.0, the STRUCT build), the views,
# the labels, MOON47.
# Run through build_manual.py (exec): uses its S, P, B, styles, tables, DOCS and ROOT.
import re as _re
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_struct_src as _B
import build_release_c47 as _R

C47DOCS = os.path.join(DOCS, 'c47')                 # the screens of v2.3.0 (c47_struct_shots.py --next)
VERSION = '2.6.0'                                   # v2.6.0: one file for the C47 and the R47, one folder (tools/build_release_v260.py)
NAME = 'One File'


def img(name, frac=0.49, where=None):
    return RLImage(os.path.join(where or C47DOCS, name), width=W * frac, height=W * frac * 0.6)


def pair(a, b, ca='', cb='', where=None):
    t = Table([[img(a, where=where), img(b, where=where)], [P(ca, small), P(cb, small)]], colWidths=[W * 0.5, W * 0.5])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 1),
                           ('RIGHTPADDING', (0, 0), (-1, -1), 1)]))
    return t


def lines(path):
    return [l.rstrip('\n') for l in open(os.path.join(ROOT, path), encoding='utf-8')]


S += [P('Almanac 47 v%s' % VERSION, title),
      P('Celestial navigation on the SwissMicros C47 / R47 — user manual — version %s (%s)' % (VERSION, NAME), sub),
      Spacer(1, 6),
      P('What is new in v%s "%s"' % (VERSION, NAME), h2)] + B([
      '<b>One file for the C47 and the R47.</b> The R47 has its arrow keys one row lower than the C47. ALMA47 now finds '
      'the model itself (VERS: "C47 ..." or "R47 ..."; a C47 firmware from 20 Dec 2026 on) and reads the arrows '
      'where they are: the same file on both, no R47 zip any more. ALMA47 asks VERS once at its start (flag 16 set '
      'on an R47); after each key a small routine, KEYC, gives the R47 arrows the C47 codes and keeps your stack '
      '(v2.6.1; v2.6.0 ran VERS after every key).',
      '<b>One folder.</b> Everything is in the folder ALMA47: copy it into PROGRAMS on the calculator\'s disk, load '
      'PROGRAMS/ALMA47/INST47 and XEQ "INST47" (section 2). If the folder is not in PROGRAMS, INST47 and DEL47 say '
      '<b>NO PROGRAMS/ALMA47 FOLDER</b> and change nothing.',
      '<b>Cubic almanac tables, by themselves.</b> The folder DATA of the zip holds one file a year, ALC2026.d47 … '
      'ALC2030.d47: the Sun, Venus, Mars, Jupiter, Saturn and GHA Aries at equal steps. Copy them into DATA on the '
      'calculator and ALMA47 loads the file of the date\'s year itself (a <b>C</b> at the end of the header); without '
      'the file it uses the series of NAVINIT (<b>S</b>), as before. Nothing to type (section 2b).',
      '<b>NAVINIT FAST only.</b> INST47 installs the fitted series of 2026–2030; NAVINIT FULL (2000–2050) and INST47F '
      'are gone. <b>tools/update47.py</b> in the repository makes the next five years (section 2c).',
      '<b>The firmware\'s own symbols.</b> The planets, the stars, the Moon and its phases are characters of the C47 '
      'font now (written with ATEXT, no more AGRAPH bitmaps), in ALMA47 and in MOON47. In the phases black is the '
      'shadow, as in the firmware.',
      'Otherwise the screens and results are those of v2.5.0.',
      '<b>From v2.5.0 "Clean Exit":</b> INST47 installs ALMA47 (it runs NAVINIT, deletes it, loads ALMA47 and deletes '
      'itself); XEQ "DEL47" removes every program and variable of ALMA47; ALMA47 is 27 programs with their ENDs (fast). '
      'They need a firmware where READP and DELP run in a program (master of 29 Nov 2026 or later).',
      '<b>From v2.4.0 "Here and Now":</b>',
      '<b>Here and now with R/S.</b> ALMA47 asks your time zone <b>TZ</b> first (hours east, −5 for UTC−5; R/S keeps '
      'the last one), then offers the calculator\'s own date and time, turned into UT (UT = clock − TZ), as DATE and '
      'UTC, and your last position as LAT and LON: R/S five times = the sky now, where you are (section 3).',
      'Before any position is stored, LAT and LON start at Medellín, Colombia (6° 13.9′ N, 75° 35.4′ W), a little '
      'present from the author\'s town; once you give yours, ALMA47 keeps it.',
      'The same on every build: NAVLITTLE on the old DM42 and NAVFULL / NAVLITTLE on Free42 ask TZ first too.',
      '<b>From v2.3.0 "Local Time":</b> +/- shows every time in UT or LT = UT + TZ, the header of every view shows the '
      'date and time, the view\'s name and the position; MOON47\'s south view is on <b>0</b>.',
      'Everything else as v2.3.0: the same results and the same pages.']) + [
      Spacer(1, 4),
      P('Almanac 47 puts an almanac page on the C47: GHA, declination, Hc and Zn of the Sun, the Moon, the planets and '
        'the navigation stars for your DR and time, sunrise, sunset, twilight and the Moon\'s phase, with horizon charts of '
        'the sky. Everything is computed on the calculator (VSOP87, Meeus, IAU precession and nutation).'),
      P('<b>This manual is for the C47 and the R47</b> (and the DM42n with the C47 firmware). ALMA47 is written with the '
        'C47\'s structured programming commands — IF … ELSE … ENDIF, DO … WHILE … ENDDO, REPEAT … UNTIL — and has no GTO '
        'at all; Free42, Plus42, the DM42 and HP-42S firmware do not have these commands. It carries all the speed work '
        'done since v2.1.0: the same pages, drawn with far fewer steps (section 6). <b>Free42 / Plus42 / DM42 with the '
        'stock firmware:</b> the zip Almanac47_Free42_DM42_v2.6.0.zip (the programs of v2.1.0, keeping your stack, UT / LT on +/-, TZ asked first) and '
        'its manual, Almanac47_Free42_Manual.pdf.'),
      P('<b>New in v2.2.1:</b> ALMA47 and MOON47 give you back your stack (X … D of the 8 levels) and LASTx when they '
        'end, and use only part of the numbered registers (ALMA47 R07–R98, MOON47 R07–R65; the others stay yours). On '
        'ALMANAC and SPLIT, a key 1–8 picks that row of the table and puts the body on your stack: Z its text, Y Zn, X Hc '
        '(section 4). The stack is saved with <b>LocR 9</b>, <b>STOS R.00</b> and given back with <b>RCLS R.00</b>, a '
        'trick from the SwissMicros forum (section 4). The pages are those of v2.2.0, pixel for pixel.'),
      P('<b>It supports, and does not replace, the Nautical Almanac.</b> The menu and INFO say so.'),
      P('<b>Author:</b> Victor Valdes (valdes.vj@gmail.com). The programs, the PC version and this manual were written with the help of '
        'AI (Claude, by Anthropic). The results were checked against JPL Horizons and USNO data, and the screens '
        'were tested on the calculator and pixel for pixel against the PC version.', small),
      P('Copyright © 2026 Victor Valdes. Free software under the GNU General Public License v3.0 or later: you may '
        'use, share and change it under its terms. It comes with NO WARRANTY. See the files LICENSE and NOTICE.', small),
      P('Part 1 — using ALMA47', h1),
      P('1. What to load', h2),
      prose_tbl([
          ['File', 'What it is'],
          ['PROGRAMS/ALMA47/INST47', 'the installer, the only program you load yourself: XEQ "INST47"'],
          ['PROGRAMS/ALMA47/ALMA47', 'the programs that stay on the calculator: the menu and every view, and DEL47. On the '
                     'calculator only ALMA47 has a name; its routines are N01, N02 … (section 7)'],
          ['PROGRAMS/ALMA47/NAVINIT', 'NAVINIT FAST: builds the matrices of a series fitted to 2026–2030 (smaller and '
                           'faster than the full VSOP87). INST47 runs it and deletes it'],
          ['DATA/ALC2026.d47 … ALC2030.d47', 'optional: the cubic tables, one file a year (about 25 KB on the disk, 29 KB in '
                           'memory while loaded); ALMA47 reads the file of the date\'s year itself (section 2b)'],
          ['PROGRAMS/ALMA47/UNI47', 'the uninstaller, read from the folder by XEQ "DEL47" (it takes no memory until then)'],
          ['PROGRAMS/ALMA47/MOON47', 'the Moon phase on its own, from the clock (section 8); needs nothing else: load it if you like'],
          ['ALMA47_LABELS.txt', 'the labels of ALMA47 and the routines you can call yourself'],
          ['p47u/', 'the same programs as rejig sources (.p47u) with comments, for the PROGRAMS folder of the C47']],
          [52 * mm, 128 * mm]),
      P('Each comes as .p47 (load it as it is) and as .txt (the listing). The old DM42 with the C47 firmware (64 KiB) has '
        'its own zip with NAVLITTLE (section 9). The almanac tables (TBL) of earlier versions are not part of v2.2 / v2.3 '
        '(they stay in the repository).', small),
      P('2. First start', h2)] + B([
      'The C47 needs a firmware with <b>ATEXT</b>, <b>GRFNT</b> and the <b>STRUCT</b> commands: 00.109.05.00a0.ALPHA '
      '(5 Oct 2026) or later. The screens write their text with ATEXT in GRFNT 21 (the tinyFont, GRFNT 10, on the '
      'charts); only the body symbols are drawn with AGRAPH. On the older firmware 00.109.04.00b0 use the v1.1.0 release.',
      '<b>Copy the folder:</b> connect the calculator by USB (it shows as a disk with a folder PROGRAMS) and copy the '
      'folder <b>ALMA47</b> of the zip <b>into PROGRAMS</b>. The disk must then have PROGRAMS/ALMA47/ with INST47.p47, '
      'ALMA47.p47, NAVINIT.p47, UNI47.p47 and MOON47.p47. Not ALMA47 at the top of the disk, and not its '
      'files loose in PROGRAMS: INST47 and DEL47 read them from PROGRAMS/ALMA47/, and the calculator cannot make a '
      'folder itself. <b>Optional:</b> copy the files of the zip\'s folder <b>DATA</b> (ALC2026.d47 … ALC2030.d47) into '
      'the folder DATA of the disk (section 2b). Eject the disk before you unplug the cable.',
      '<b>Install:</b> load PROGRAMS/ALMA47/INST47.p47 (READP in the I/O menu: open the folder ALMA47 in the list) and '
      '<b>XEQ "INST47"</b>. It takes a while (NAVINIT builds the matrices) '
      'and ends with ALMA47 READY: XEQ ALMA47; INST47 and NAVINIT are deleted, the matrices stay. If ALMA47 is in memory '
      'already it says ALMA47 IS IN: XEQ DEL47 and loads nothing. If it finds no file in PROGRAMS/ALMA47/ it says NO '
      'PROGRAMS/ALMA47 FOLDER and loads nothing: copy the folder and try again.',
      '<b>Remove (or before a new version):</b> <b>XEQ "DEL47"</b>. It reads UNI47 from PROGRAMS/ALMA47/, which deletes '
      'the 28 programs and every variable ALMA47 and NAVINIT use, then itself, and shows ALMA47 DELETED. Numbered '
      'registers, flags and your own programs are not touched. Updating from v2.4.0 (27 programs, no DEL47): load '
      'PROGRAMS/ALMA47/UNI47.p47 by hand and XEQ "UNI47": it removes the old programs too (they have the same labels), '
      'then install as above.',
      'READP, DELP and IMPORTr run in a program from the firmware master of 29 Nov 2026. On an older firmware load '
      'PROGRAMS/ALMA47/ALMA47.p47 and NAVINIT.p47 by hand as in v2.4.0, XEQ "NAVINIT", GTO "NAVINIT", DELP. The .p47u files convert with '
      '<b>rejig -o ALMA47.p47 ALMA47.p47u</b> (a rejig that knows the C47 STRUCT items writes their numbers, IF 01 …); '
      'their comments come after a ";" and rejig drops them, so they cost no memory.',
      'Do not use CLPALL: it deletes every program, yours too; DEL47 deletes only ALMA47.',
      'ALMA47 asks DATE in the calculator\'s date format (CLK menu: YYYY-MM-DD, DD.MM.YYYY or MM/DD/YYYY) and reads it '
      'with the C47\'s own date functions; the prompt shows which.',
      'What changed inside is in OPTIMIZATIONS.md (in the zip, docs/ in the repository).',
      '<b>Memory</b> (C47 / R47 / DM42n, 256 KB): after INST47 about 143 KB are free; a cubic table file takes 29 KB '
      'while ALMA47 uses it (one year at a time). NAVINIT FAST and its matrices: 28.5 KB while it runs, 55 KB of '
      'matrices after.'])
S += [P('2b. The cubic almanac tables (status C)', h2)] + B([
      '<b>What they are.</b> The printed Nautical Almanac lists each body every hour; you interpolate between two lines. '
      'The files ALCyyyy.d47 do the same on the calculator, with fewer lines and a better interpolation: one value '
      'every 4 days for the Sun and Mars, every 2 days for Venus, every 8 days for Jupiter and Saturn, and ALMA47 '
      'fits a <b>cubic</b> (the Lagrange polynomial through the 4 nearest values) at the time asked. For the Sun the '
      'file holds the Earth\'s heliocentric L, B, R too, so SUNA computes the Sun as with the series. GHA Aries is the '
      'sidereal-time formula plus the nutation from the file.',
      '<b>Why cubic.</b> The error of a cubic falls with the 4th power of the step: half the step, 1/16 of the error. '
      'For the same 0.02′ a quadratic needs about 2 850 numbers a year, the cubic about 1 820. Venus needs the shorter '
      'step near inferior conjunction, when it moves fastest (at 4 days it was 0.12′ off).',
      '<b>Automatic.</b> At each start ALMA47 forgets the tables of the last run. The first time it needs the Sun or a '
      'planet it looks for DATA/ALC<i>year</i>.d47 of the date: found, it loads it (IMPORTr) and the header ends in '
      '<b>C</b>; not found, it uses the series of NAVINIT (<b>S</b>) and does not look again for that year in this run. '
      'Another year (the date changed) loads that year\'s file. Delete the files and the next start is back on the '
      'series: the series always stay in memory. By hand, "ALC2027" XEQ "CLD" loads a file (X "NO FILE" if there is '
      'none).',
      '<b>Precision.</b> Checked against JPL DE421 with the IAU 2006/2000A precession-nutation (ERFA), 2 000 random times '
      'of 2026–2030 (tests/test_ephem.py). The Nautical Almanac prints to 0.1′:'])
S += [pair('ALMF_preview.png', 'ALMF_series.png', 'with DATA/ALC2026.d47: C at the end of the header',
           'the same moment without the file: S, the series of NAVINIT (Venus 0.1′ apart in the rounding)')]
S += [prose_tbl([['Largest error (arcmin)', 'Sun', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Aries', 'Moon'],
                 ['cubic tables (C)', '0.011', '0.058', '0.028', '0.026', '0.054', '0.003', '0.089 *'],
                 ['NAVINIT FAST series (S)', '0.016', '0.082', '0.034', '0.022', '0.045', '0.002', '0.105'],
                 ['tables − series', '0.004', '0.008', '0.014', '0.027', '0.013', '0.001', '0']],
                [52 * mm, 18 * mm, 18 * mm, 18 * mm, 18 * mm, 18 * mm, 18 * mm, 20 * mm]),
      P('* the Moon always from its series (below). GHA and declination; the tables are within 0.03′ of the series '
        'they come from, both well inside 0.1′.', small)] + B([
      '<b>Why the Moon has no table.</b> The Moon moves 13° a day, and its motion changes fast: for 0.02′ a cubic needs '
      'a value every 6 hours, 1 460 lines a year, about 70 KB in memory. Reading a matrix with RCLEL copies the whole '
      'matrix first (the firmware\'s callByIndexedMatrix), so ALMA47 would need about twice that free, near 147 KB, '
      'with the program, the matrices of NAVINIT and the other tables loaded: more than the 143 KB the C47 has left. '
      'The Moon\'s series (Meeus, 25 KB) is valid at any date and already as precise.'])
S += [P('2c. The next five years: tools/update47.py', h2)] + B([
      'NAVINIT FAST is a fit of the full VSOP87 series to five years; outside them the screens show X in the top right '
      'corner. The full series are valid 2000–2050, so any five years in that span can be fitted again. In the '
      'repository (github.com/valdesvj/almanac47), with Python 3 and numpy:',
      '<b>python3 tools/update47.py 2031</b> writes build/update47/2031-2035/: PROGRAMS/ALMA47/NAVINIT.p47 (NAVINIT '
      'FAST 2031–2035), DATA/ALC2031.d47 … ALC2035.d47 and a README. <b>python3 tools/update47.py 2031 3</b> for three '
      'years.',
      'Install it: copy NAVINIT.p47 over the old one in PROGRAMS/ALMA47/ and the new ALC files into DATA, then '
      '<b>XEQ "DEL47"</b>, load PROGRAMS/ALMA47/INST47.p47 and <b>XEQ "INST47"</b>. ALMA47 itself does not change.',
      'Check it before you sail with it: FAST_JSON=build/update47/2031-2035/fast_series.json '
      'CUBIC_DIR=build/update47/2031-2035/DATA python3 tests/test_ephem.py compares the new series and tables with JPL '
      'DE421 (2031–2035: Sun 0.019′, Venus 0.047′, Mars 0.071′, Moon 0.12′ at most; all within the limits).'])
S += [P('3. Starting ALMA47', h2),
      P('XEQ "ALMA47" asks five numbers, once, with INPUT (R/S keeps the value shown). Your stack is saved first; at each '
        'prompt the stack is clear and Y shows only the format of that input: TZ HOURS  W -, DATE YYYY.MMDD (DATE DD.MMYYYY or '
        'DATE MM.DDYYYY when the CLK date format is D.MY or M.DY), UT HH.MMSS, LAT DD.MMm  S -, LON DDD.MMm  W -.'),
      P('<b>The values shown:</b> TZ your last one (0 the first time); DATE and UTC the calculator\'s clock now, as UT '
        '(the clock − TZ, the date moved a day when UT is on another day); LAT and LON your last position, or Medellín '
        '(6° 13.9′ N, 75° 35.4′ W) before you have given one. So with TZ set, R/S five times shows the sky now; for '
        'another moment or place type it at its prompt. Set the clock of the calculator (CLK menu) to your local time.'),
      prose_tbl([['Input', 'Meaning', 'Example'],
                 ['TZ', 'hours of your clock from UT, east +, west −; R/S keeps the last one', '−5 (Colombia)'],
                 ['DATE', 'UT date in the CLK date format: YYYY.MMDD, DD.MMYYYY or MM.DDYYYY', '2026.0926'],
                 ['UTC', 'UT, HH.MMSS (UT1; add DUT1 to UTC for full accuracy)', '14.57'],
                 ['LAT', 'latitude DD.MMm, south negative', '25.20 = 25° 20′ N'],
                 ['LON', 'longitude DDD.MMm, west negative', '55.12 = 55° 12′ E']],
                [22 * mm, 110 * mm, 48 * mm]),
      P('After LON the sky is computed (the Sun, the Moon, the planets, the stars, the sun times) and kept in the matrix '
        'ALMC; then the menu appears, and the views only draw. While the sky or a view is computed, the hourglass shows '
        'in the top right corner and a box in the middle of the screen says SINKING....ABOUT; the view appears when it '
        'is complete. ALMC stays between runs: with the same date, time and place the menu and the views come at once.'),
      img('NAV_busy_box.png', 0.6),
      P('4. The menu', h2),
      img('NAV_menu.png', 0.66),
      P('Title ALMANAC 47 and the period of the matrices; under it the date, the time (UT, or LT after +/-) and the '
        'position in use. Under the items, the keys: + MENU, ↑↓ ±1 HOUR and 9 SNAP; +/- is not written there.', small),
      prose_tbl([['Key', 'On the menu', 'On a view'],
                 ['1 – 6', 'the item is highlighted and its view is drawn (6: INFO)', '—'],
                 ['9', 'SNAP (a screenshot)', 'SNAP (a screenshot)'],
                 ['+', '—', 'back to the menu'],
                 ['▲ / ▼', 'one hour later / earlier (the title shows the new time)', 'the same view one hour later / earlier'],
                 ['1 – 8', '—', 'ALMANAC and SPLIT: ALMA47 ends with that row on your stack (Z the text, Y Zn, X Hc)'],
                 ['+/-', 'UT or local time (LT = UT + TZ): the menu is drawn again', 'the same: the view is drawn again in UT or LT'],
                 ['0', 'end of ALMA47: your stack and LASTx back, R07–R98 cleared, the normal screen', '—'],
                 ['other keys', 'ignored', 'ignored (R/S or EXIT stop the program)']],
                [26 * mm, 77 * mm, 77 * mm]),
      P('The hours added with the arrows stay for the other views. New date or position: XEQ "ALMA47" again.', small),
      P('<b>UT or local time (+/-).</b> Store your time zone once in the variable <b>TZ</b>, in hours east of Greenwich: '
        '<b>3 STO "TZ"</b> for UTC+3, <b>-5 STO "TZ"</b> for UTC−5, 5.5 for UTC+5:30 (MOON47 uses the same TZ). Then +/- '
        'on the menu or a view switches every time shown between UT and LT = UT + TZ: the header shows the local date and '
        'time and LT, and rise, set, twilights and meridian passage are given in LT (the events of the UT day). The choice '
        'is the variable <b>TZLT</b> (0 UT, 1 LT) and stays for the next run. ALMA47 asks TZ at its start (section 3). DATE and UTC are still asked in UT, and '
        'GHA, Dec, Hc and Zn do not change. Without TZ, ALMA47 creates TZ and TZLT with 0.'),
      img('ALMF_LT.png', 0.66),
      P('ALMANAC in LT with TZ 3: the same moment as section 5 (23:30 UT) shown as 02:30 LT on 24 Sep; the sun times '
        '+3 h.', small),
      P('<b>A body on your stack (keys 1–8).</b> On ALMANAC or SPLIT, press the number of a row (1 is the first body of '
        'the table, the Sun): ALMA47 ends and pushes three values on your stack — Z a text such as '
        '"SUN Zn 216.7 Hc 54 11.6", Y the azimuth Zn and X the altitude Hc (decimal degrees) — ready for a sight '
        'reduction. Your own X, Y … are above them. A row that is not there does nothing.'),
      P('<b>Your stack and registers.</b> ALMA47 saves your stack (the 8 levels, X … D) and LASTx when it starts and gives '
        'them back when it ends, with 0 or with a key 1–8. It does it in one step each way, the trick shared on the '
        'SwissMicros forum: <b>LocR 9</b> (nine local registers, R.00–R.08), <b>STOS R.00</b> (the stack into R.00–R.07), '
        'LASTx into R.08; at the end RCL R.08, STO L, <b>RCLS R.00</b> — and the local registers go away with the '
        'program\'s return. It uses the numbered registers <b>R07–R98</b> while it runs and clears only those at the end '
        '(R-CLR 7.92): <b>R00–R06 and R99 stay yours.</b> It also puts your stack size back and the standard font '
        '(GRFNT 20). Named variables and matrices are not touched (DATE, UTC, LAT, LON and the matrices of NAVINIT stay). '
        'If you stop ALMA47 with R/S or EXIT, the registers keep its values (that is how the routines of section 7 can be '
        'called from the keyboard) and the stack is ALMA47\'s.')]

S += [PageBreak(), P('5. The views', h2),
      P('All views: 23 Sep 2026 23:30 UT, 10° N 075° 30′ W (the menu: 26 Sep 2026 14:57 UT, 25° 20′ N 055° 12′ E). '
        'Every view starts with the same line: the date and time (UT or LT), the view\'s name, the position, and T / S '
        '(tables / series) at the right.', small),
      pair('ALMF_preview.png', 'HALMH_preview.png',
           '<b>1 ALMANAC</b> (ALMF): GHA ARIES, then GHA, Dec, Hc, Zn of 8 bodies — the Sun, the Moon if it is up, '
           'the first planet above the horizon, the brightest stars higher than 10°; twilight, rise/set, meridian '
           'passage, the Moon (lit part, phase symbol, age, HP, SD).',
           '<b>2 SPLIT</b> (HALMH): the chart on top (Hc up, Zn across, the celestial equator dotted), the bodies '
           'below down to the bottom of the screen (8 rows).'),
      Spacer(1, 4),
      pair('HORZ_axes_night.png', 'ANIM_preview.png',
           '<b>3 SKY</b> (HORZ): full-screen chart of the 8 bodies; every 2 seconds the name of the next one is written '
           'next to its symbol (here MOON); DAY / TWILIGHT / NIGHT at the bottom.',
           '<b>4 ANIM</b> (HANIM): the Sun and the Moon moving on the whole-sky chart over 12 hours (24 frames, '
           '1 s each, 30 min apart); the first frame.'),
      Spacer(1, 4),
      pair('ALLSKY_preview.png', 'NAV_info.png',
           '<b>5 ALLSKY</b>: the whole sky, over the horizon above, under the horizon below: every star, '
           'the Sun, the Moon and the planets; DAY / TWILIGHT / NIGHT.',
           '<b>6 INFO</b>: the repository (github.com/valdesvj/almanac47), the licence (GNU GPL v3 or later), '
           'no warranty, and the rule: always cross-check the values with the Nautical Almanac. The warning line '
           '(DOES NOT REPLACE THE NAUTICAL ALMANAC) is on the menu and on INFO only.'),
      P('<b>9 SNAP</b>, on the menu and on every view: a screenshot of the screen (SNAP), then the same screen again.'),
      P('<b>Below the horizon:</b> a body with a negative Hc (in practice the Sun) has its Hc shown white on black, '
        'as the Sun in the ALMANAC example above. <b>X</b> at the top right instead of S: the date is outside the period '
        'of the matrices (FAST: 2026–2030).')]

_n = _R.numbers(_B.build())
S += [P('6. Speed and memory', h2)] + B([
      'The sky is computed once for a time and place (matrix ALMC, 73 × 4: GHA, Dec, Hc, Zn of the Sun, the Moon, '
      'planets 1–4 and stars 1–58; the sun times). Going from view to view only draws. An arrow (a new hour) computes '
      'again. ALMC and the star order SBR stay between runs.',
      '<b>v2.2.0 (Struct on Attack)</b> has the same calculation and the same results as v2.1.0, and the same pages '
      'with the new top bar (date, UT and DR in one line) and the hourglass. It is written with the C47 STRUCT commands '
      'and is much faster. Counted in the C47 simulator, each page with its two arrows: ALMANAC 18 %, SPLIT 42 %, '
      'SKY 53 %, ANIM 54 %, ALLSKY 40 % and the menu\'s arrows 45 % fewer steps than v2.1.0; and about 85 % less of '
      'the time the C47 spends looking for labels, structure steps and the place a return goes back to. Where it comes '
      'from:',
      '— <b>no GTO:</b> every decision and loop is a structure (IF, DO, REPEAT), the key loop of the menu one DO … ENDDO, '
      'the keys 1–6 by arithmetic on the key code;',
      '— <b>the order of the code:</b> the routines used most at the start of each program, the programs in the order '
      'of their use (each RTN on the C47 walks the steps from the start of its program);',
      '— <b>drawing:</b> the horizontal lines with PIXEL line mode, the box and the highlight in GRMOD 1 with unrolled '
      'AGRAPH, the header text kept for the run, the text routines written in place where they are called most;',
      '— <b>calculation:</b> Hc and Zn with four trigonometric functions, the equator of the charts a whole column at a '
      'time (M.GETM / M.PUTM), the star order as a matrix (SBR), whole numbers into text with one αIP.',
      'ALMA47 is 27.2 KB (8 734 steps; v2.1.0\'s NAVFULL 24.2 KB): the unrolled loops and the code written in place '
      'make it bigger, for speed (v2.6.0 with KEYC, the cubic tables and DEL47: 29.2 KB, 9 485 steps). MOON47 is 4.6 KB. '
      'NAVINIT FAST while it is loaded 28.5 KB, its matrices about 55 KB (v2.5.0\'s NAVINIT FULL: 57.8 KB and 95 KB).',
      '<b>Accuracy, checked in the C47 firmware itself</b> (its PC simulator) against JPL DE421 with ERFA, 20 random '
      'instants and places each for FULL (2000–2050) and FAST (2026–2030): Sun within 0.02′, Moon 0.10′, planets 0.05′, '
      'stars 0.003′, Hc and Zn 0.08′ — the same as v2.1.0. The cubic tables of v2.6.0 against their series in the '
      'firmware: 0.006′ (section 2b).',
      'History: v2.0.0 was faster and smaller than v1.1 (Horner\'s method, n-vectors, the nutation as matrix products, '
      'counted loops); v2.1.0 (Supercharger) the cos and sin of each series as one complex eˣ, Hc and Zn from the '
      'body\'s direction vector. Details of every step: OPTIMIZATIONS.md.',
      'The C47 sends a new screen to the display only at a PAUSE, a key press or the end of the program: the '
      'SINKING box shows while a view is computed, then the complete view.',
      '<i>INFO says the ants are waiting for a flag. Something lives in ALMA47 under its LBL 06 … try flag 47, then '
      'press + or an arrow.</i>'])

# ---- the labels of ALMA47: the routines you can call, every global label, the numbers in R43-R98
_L = _B.build()
_glob = [l[5:-1] for l in _L if l.startswith('LBL "')]
S += [PageBreak(), P('7. Inside ALMA47: the labels', h2),
      P('ALMA47 is 26 programs. Only the first has a name, ALMA47; each of the others starts with a numbered global label, '
        'N01, N02 … (so the names do not clash with yours), and its routines are local labels 01, 02 … The numbers are '
        'those of earlier versions: a number missing below belongs to a routine that is gone. The comments of ALMA47.p47u '
        'say what every routine does; the source is programs_struct/ in the repository (one file per program, indented).'),
      P('Routines you can call yourself', h3),
      P('Run ALMA47 with your date, time and DR, then leave it with <b>EXIT</b> (or R/S), not with 0 — 0 clears the '
        'registers. These routines read the numbers ALMA47 stores in R43–R98 when it starts (the table at the end of '
        'this section), the DR of the run (R13 longitude, R14 latitude) and the matrices of NAVINIT; they use R00–R42 '
        'for their work. JD is the C47\'s Julian Date (the date, then ⅅ→J) + UT / 24, a plain number.'),
      prose_tbl([['Label', 'Name', 'Input', 'Output']] + [[a, b, c, d] for a, b, c, d in _R.CALLABLE],
                [14 * mm, 14 * mm, 70 * mm, 82 * mm]),
      P('Example: ALMA47 for 23 Sep 2026, 25° 20′ N 055° 12′ E, left with EXIT. <b>2461307 XEQ "N15"</b> gives '
        'X 1.9070 (GHA of the Sun, 1° 54.4′), Y −0.1932 (Dec S 0° 11.6′), Z 182.3525 (GHA of Aries); then '
        '<b>XEQ "N25"</b> the Moon. <b>2461306.5 ENTER 25.333 ENTER 55.2 XEQ "N38"</b> gives 2.13: sunrise at 02:08 UT.', small),
      P('Every global label of ALMA47', h3)]
_rows = [['Label', 'Name', 'What it does']]
for g in _glob:
    n, what = _B.LABELS[g]
    _rows.append(['ALMA47' if g == 'NAV' else g, n, what])
S += [prose_tbl(_rows, [16 * mm, 18 * mm, 146 * mm])]
_cells = [['R%s' % k, v] for k, v in sorted(_n.items())]
_k = (len(_cells) + 3) // 4
_rows = [['Reg.', 'Number'] * 4] + [sum((_cells[c * _k + r] if c * _k + r < len(_cells) else ['', ''] for c in range(4)), [])
                                        for r in range(_k)]
S += [P('The numbers in R43–R98 (stored by ALMA47 when it starts: each use is a 2-byte RCL)', h3),
      prose_tbl(_rows, [14 * mm, 31 * mm] * 4)]

# ---- MOON47: the Moon phase on its own
S += [PageBreak(), P('8. MOON47: the Moon phase', h2),
      P('MOON47 is a separate program: the Moon\'s phase page of the PC version on the calculator, without ALMA47 or '
        'NAVINIT. Load MOON47.p47 and <b>XEQ "MOON47"</b>. It asks nothing: the phase does not depend on where you are, '
        'so it takes the date and time from the C47\'s clock.'),
      pair('MOON47.png', 'MOON47_south.png', '3 Oct 2026 12:00 UT, as seen from the north',
           'the same after 0: as seen from the south', where=DOCS)] + B([
      '<b>The page:</b> the Moon as a disc (the shadow filled black, as the firmware\'s phase glyphs), the phase name, % lit, age in days, HP and SD, the '
      'next new Moon, first quarter, full Moon and last quarter (date and time UT), and the eight phase symbols with '
      'today\'s one inverted.',
      '<b>Keys:</b> 0 turns the picture to the view from the south and back (the latitude only turns the picture); '
      '+/- shows the top line and the next phases in UT or in local time (LT = UT + TZ; the variable TZLT keeps the '
      'choice, as in ALMA47); any other key ends.',
      '<b>The clock is local time.</b> If it is not set to UT, store your offset once in the variable TZ, in hours: '
      '<b>4 STO "TZ"</b> for UT+4, <b>-5 STO "TZ"</b> for UT−5. Without TZ, MOON47 creates it with 0 and takes the '
      'clock as UT: the phase times stay right, the age and % lit are then a few hours off (% lit changes at most '
      '0.45 % an hour).'
      ' The top line shows the clock: the time UT and TZ=0, or with TZ the local time LT and your '
      'offset (TZ=+4, TZ=-5, TZ=+5:30).',
      '<b>Accuracy</b> against the full series of ALMA47, 2000–2050: phase times and age within 4 minutes (most within 1), '
      'HP 0.03′, SD 0.01′, % lit 0.03 %. It uses the 20 largest terms of the Moon (Meeus, ch. 47), the phases by the '
      'secant method; tests/test_moon47.py checks it.',
      '<b>v2.2.0:</b> one program with MOON47 its only global label (the text and symbol routines are numbered labels '
      'inside it), written with the STRUCT commands, no GTO: 4.5 KB (4.8 KB before) and about 28 % less time spent '
      'looking for labels and returns. Its work matrices M7T, M7C, M7A, M7V, M7W are set to 0 at the end (TZ stays).',
      '<b>v2.2.1:</b> MOON47 gives you back your stack (X … D) and LASTx when it ends (LocR 9, STOS R.00 / RCLS R.00, as '
      'ALMA47) and your stack size; it uses the registers R07–R65 and clears only those: R00–R06 and R66–R99 stay yours.',
      '<b>v2.3.0:</b> +/- UT or LT; the south view moved to 0. v2.4.0: MOON47 unchanged (it reads the clock and TZ).',
      'Free42 (MOON47.raw: your stack kept, +/- UT / LT), the old DM42, the NumWorks and the HP Prime have their own MOON47 '
      'with the same page: see their manuals.'])

# ---- NAVLITTLE: the old DM42 with the C47 firmware
S += [P('9. NAVLITTLE: the old DM42 with the C47 firmware', h2),
      P('The C47 firmware on the old DM42 has 64 KiB for programs, registers and matrices (the DM42n and the R47 have '
        '256 KiB and run ALMA47). A version made only for the old DM42 keeps the Sun and the 58 stars: <b>NAVLITTLE</b> '
        '(the program ALMA47) with its own reduced <b>NAVINIT_LITTLE</b> (only the Sun series, valid 2000–2050, the '
        'nutation and the stars: 8.7 KB instead of 28.5 or 57.8 KB) and a <b>MOON47</b> of its own. No menu: the '
        'ALMANAC page straight after the inputs (the Moon and planet rows taken by the next stars), ▲ / ▼ one hour later / '
        'earlier, 9 SNAP, +/- UT or LT (as ALMA47), + ends. They are in their own zip, Almanac47_DM42_C47firmware_v2.6.0.zip, '
        'with README_DM42.txt.'),
      prose_tbl([['Firmware', 'ATEXT', 'GRFNT', 'STRUCT'],
                 ['00.109.05.00a0.ALPHA or later: C47, R47, DM42n', 'in', 'in', 'in (255 a series per program)'],
                 ['old DM42, packages 1, 2, 3', 'in', 'in', 'in, at most 10 IF, 10 DO and 10 REPEAT a program'],
                 ['old DM42, package 4 (the one in the 05.00a0.ALPHA release assets)', 'in', 'in', '<b>out</b>'],
                 ['00.109.04.00b0 and older', 'out', 'out', 'out']],
                [86 * mm, 18 * mm, 18 * mm, 58 * mm])] + B([
      '<b>Firmware:</b> a DM42 package with STRUCT (1, 2 or 3; see PACKAGES.txt of the firmware). With package 4 '
      'IF / DO / REPEAT only say that they are not available: keep the NAVLITTLE of v2.0.0 there.',
      '<b>Structured programming on the little memory.</b> The DM42 firmware keeps its tables for the STRUCT commands '
      'small: at most <b>10 IF, 10 DO and 10 REPEAT in each program</b> and 10 structures open at once (the R47, the '
      'DM42n and the C47 take 255 and 63). NAVLITTLE is written within it (its largest program: 6 IF, 2 DO, 1 REPEAT). '
      'The main MOON47 has 17 IF, so the DM42 MOON47 is a build of its own: 10 IF, 5 DO, 6 REPEAT, 7 of the IF written as '
      'a test and an XEQ of a small routine — the same steps run, the same page pixel for pixel.',
      '<b>Load NAVINIT_LITTLE alone first</b> (NAVINIT and its matrices together need the most memory): XEQ "NAVINIT" '
      '(MATRICES READY: SUN STARS 2000-2050), GTO "NAVINIT", DELP; then load NAVLITTLE and XEQ "ALMA47".',
      '<b>v2.2.0:</b> STRUCT, no GTO, its routines ordered for the searches: about 57 % less time looking for labels '
      'and returns than v2.1.0 (simulator), the same page pixel for pixel. It saves your registers R00–R35 while it runs '
      'and gives them back at the end. Memory: NAVLITTLE 7.3 KB, NAVINIT_LITTLE 8.7 KB (delete it after use), MOON47 '
      '4.5 KB; NAVLITTLE with its matrices about 31 KB.',
      '<b>v2.2.1:</b> NAVLITTLE and its MOON47 give you back your stack (X … D) and LASTx when they end: NAVLITTLE with '
      'LocR 45 (R.00–R.35 your registers, R.36–R.43 the stack with STOS R.36, R.44 LASTx), MOON47 with LocR 9, as on the '
      'C47. The pages are those of v2.2.0. The keys 1–8 that pick a body are in the C47 / R47 ALMA47 only.',
      'Checked in the simulators; not yet on an old DM42: please report the free memory and any problem.'])
