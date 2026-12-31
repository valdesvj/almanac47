# C47_nav

Celestial navigation for the SwissMicros C47 / R47 calculator (RPN), with a PC
version and the base for a phone app (**Almanac 47**).

- **v2.6.0 "One File" (latest):** `build/v2.6.0/c47_r47/` - **one ALMA47 for the C47 and the R47**: the routine
  KEYC (`"N08"`) finds the keyboard with KTYP after each key read and gives the R47 arrows the C47 codes; no R47
  zip any more. **One folder:** copy `ALMA47/` of the zip into `PROGRAMS` on the calculator (INST47, ALMA47, NAVINIT,
  NAVFULL, UNI47, MOON47), load `PROGRAMS/ALMA47/INST47` and `XEQ "INST47"`; without the folder INST47 and DEL47 say
  NO PROGRAMS/ALMA47 FOLDER. The rest is v2.5.0. Notes: `RELEASE_NOTES_v2.6.0.md`; build: `python3 tools/build_release_v260.py`;
  tests: `tests/test_one_keys.py`, `REL=2.6.0 tests/test_disk47.py --release`.
- **v2.5.0 "Clean Exit":** `build/v2.5.0/` - ALMA47 on the C47 / R47 is **installed and removed by
  programs**, from its own folder `PROGRAMS/ALMA47/`: `XEQ "INST47"` (or `"INST47F"`) runs NAVINIT, deletes it, loads
  ALMA47 and deletes itself; `XEQ "DEL47"` reads the uninstaller UNI47, which deletes every program and variable of
  ALMA47. ALMA47 is the 27 programs of v2.4.0 with their ENDs (the fast layout). Needs READP and DELP in a program
  (C47 firmware of 29 Nov 2026 or later). The other builds are v2.4.0's. Notes: `RELEASE_NOTES_v2.5.0.md`; build:
  `python3 tools/build_release_v250.py` (`tools/build_disk47.py`); tests: `tests/test_disk47.py --release`.
- **v2.4.0 "Here and Now":** `build/v2.4.0/` - every build asks **TZ** first (the hours of your clock from
  UT, west negative; R/S keeps the last one), then offers the calculator's own date and time **as UT** (clock − TZ)
  and your last position: **R/S five times = the sky now**. Before any position is stored, LAT / LON start at
  **Medellín** (6° 13.9′ N, 75° 35.4′ W). ALMA47 (C47 / R47, and the R47-keyboard zip), NAVLITTLE on the old DM42,
  NAVFULL / NAVLITTLE on Free42 (DATE in Y.MMDD whatever the date format). Notes: `RELEASE_NOTES_v2.4.0.md`; build:
  `python3 tools/build_release_v240.py` (rejig and the manuals for the zips; the R47 build included); sources:
  `programs_struct/next/NAV.txt`, `programs_struct/little/NAVLITTLE_240.txt`, `tools/build_next_f42.py` (defaults);
  tests: `tests/test_v240.py`, `tests/test_struct_src.py`, `tests/test_next_f42.py`,
  `REL=2.4.0 tests/test_r47_keys.py`. DEV: ALMA47 as one program with local labels, `tools/build_one47.py`
  (`build/dev/one/`, `tests/test_one47.py`).
- **v2.3.0 "Local Time":** `build/v2.3.0/` - every time on the screens in UT or in local time with
  **+/-**, **LT = UT + TZ** (the variable `TZ`, hours east: `3 STO "TZ"` for UTC+3; the switch is the variable `TZLT`,
  kept between runs; DATE and UTC are still asked in UT), on every build: ALMA47 and MOON47 on the C47 / R47 (MOON47's
  south view moved to **0**), NAVLITTLE and MOON47 on the old DM42 with the C47 firmware, NAVFULL, NAVLITTLE and MOON47
  on Free42, the PC (`c47pc.py --lt --tz 3`, key L) and the web app (Times: UT / LT, key L). On the C47 / R47 a new
  header on every view, as NAV47's top bar: date and time on the left, the view's name inverted in the middle, the
  position on the right. Notes: `RELEASE_NOTES_v2.3.0.md`; manuals: `docs/C47_Nav_User_Manual.pdf`,
  `docs/Almanac47_Free42_Manual.pdf`; build: `python3 tools/build_release_v230.py` (rejig for the .p47 and the zips);
  sources: `programs_struct/next/`, `programs_struct/little/NAVLITTLE_221.txt`, `tools/build_next_f42.py`; tests:
  `tests/test_struct_src.py`, `tests/test_next_f42.py`, `tests/test_moon47_f42.py`, `tests/test_web_calc.py`.
  **R47 keyboard:** `Almanac47_R47_v2.3.0.zip` (`build/v2.3.0/r47/`, `python3 tools/build_r47_v230.py`): the same
  release with ALMA47's ↑ / ↓ where the R47 has them (key codes 61 / 71 instead of 51 / 61); test
  `tests/test_r47_keys.py`.
- **v2.2.1:** `build/v2.2.1/` - v2.2.0 with **your stack and LASTx kept** when a program ends, by the trick
  from the SwissMicros forum (`LocR 9`, `STOS R.00` at the start, `RCLS R.00` at the end; Free42: the variables
  S7X ... S7L). On the C47 / R47 the keys 1-8 on ALMANAC and SPLIT end ALMA47 with that body on your stack (Z the text,
  Y Zn, X Hc), and ALMA47 / MOON47 clear only their own registers (R07-R98 / R07-R65). Builds for the C47 / R47
  (`c47/`), the old DM42 with the C47 firmware (`dm42/`) and Free42 / DM42 stock firmware, big NAVFULL and tiny
  NAVLITTLE (`free42/`, .raw included). The same pages pixel for pixel. Notes: `RELEASE_NOTES_v2.2.1.md`; build:
  `python3 tools/build_release_v221.py` (rejig for the .p47 and the zips); tests: `tests/test_struct_src.py`,
  `tests/test_v221.py`, `tests/test_v221_f42.py` (needs `tools/f42`).
- **The forum files (the C47's PROGRAMS folder):** `build/v2.5.0/c47/p47u/ALMA47.p47u`, `MOON47.p47u`,
  `build/forum/NAVINIT.p47u`, `NAVINIT_FULL.p47u` and `C64FX.p47u` (the buzzer demo): each starts with how to use it
  in plain words (What it is, How to use it, What it changes on your calculator, Programs and labels; the texts are
  `tools/forum/*.txt`), the comments are `@` lines or after `;`, so rejig makes no REM step of them.
  `python3 tools/build_p47.py` (on your computer, with rejig) writes `build/p47/*.p47` from them and checks each
  against the plain listing; `python3 tests/test_forum.py`.
- **v2.2.0 "Struct on Attack" (C47 / R47 only):** `build/c47/` - ALMA47, NAVINIT_FAST / _FULL, MOON47,
  written with the C47 STRUCT commands (no GTO), much faster than v2.1.0; `build/c47/QUICKSTART.txt`,
  `build/c47/ALMA47_LABELS.txt`, the commented rejig sources `build/forum/*.p47u`, the source `programs_struct/`.
  The old DM42 (64 KiB): `build/c47/dm42/` - NAVLITTLE with its reduced NAVINIT_LITTLE and a MOON47 of its own, in
  STRUCT within the DM42 firmware's 10 IF / DO / REPEAT a program (firmware packages 1-3; package 4 has no STRUCT).
  Build: `python3 tools/build_release_c47.py`; in the firmware and against DE421: `tests/test_fw_c47.py`.
  Free42 / DM42 stock firmware / Plus42: v2.1.0 (below), or v2.2.1 - v2.4.0 above (the same programs, your stack
  kept; v2.3.0: UT / LT on +/-; v2.4.0: TZ asked first, the clock's date and time).
- **Install and run (v2.1.0):** `QUICKSTART.txt` (load NAVFULL + NAVINIT, XEQ "INIT", delete the
  INIT program, XEQ "NAV"). NAV asks date, UT and DR once, computes the sky, then a
  graphic menu: 1 ALMANAC, 2 SPLIT, 3 SKY, 4 ANIM, 5 ALLSKY, 6 INFO, 0 END (+ back,
  ↑↓ ±1 hour, 9 SNAP). Your numbered registers are saved when NAV starts and given back when it ends.
- **v2.1.0 "Supercharger", what changed inside:** `docs/OPTIMIZATIONS.md` (v2.0.0: Horner, n-vectors, the loops
  on ISG, the registers renumbered and kept; v2.1.0, section 7: the firmware's matrix and complex functions,
  the series' cos and sin by one complex eˣ, Hc Zn from the direction vectors, smaller code; MOON47 too).
- **Text on the graphics screen:** `programs/FONTS.txt` - PTXT (3x5), PTXB (5x7) and
  PTXS (the C47 status-bar font), with number printers; usable on their own.
- **Calculator programs:** `programs/` (start with `NAV`), commented versions in
  `programs_rem/` and `listings/`. See `README.txt` and `PROGRAM_MAP.txt`.
- **PC, native Python:** `python/native/c47pc.py` v1.5 (GTK window, PNG, text): the views
  ALMANAC CHART TEXT SKY SPLIT ANIM ALLSKY MOON, drawn as the C47 screens of Oct 2026 (MOON,
  the Moon phases, is on the PC only).
- **PC, reference viewer:** `python/c47view.py` runs the real calculator programs.
- **Firmware:** the C47 builds (`build/`, `build/dm42/`) need C47 / R47 firmware **00.109.05.00a0.ALPHA**
  (5 Oct 2026) or later, or one built from master on or after 30 Sep 2026 (ATEXT and GRFNT). For the
  older public firmware 00.109.04.00b0 use `Almanac47_C47_R47_fw0400b0_v1.1.0.zip` from the v1.1.0
  release. The Free42 builds (`build/free42/`) run on the stock DM42 / DM42n firmware.
- **MOON47, the Moon phase on its own:** one program, no NAV and no INIT: the phase as a disc, % lit,
  age, HP, SD and the next four phases (UT), from the clock (v2.3.0: **+/−** UT or LT, **0** the south; see
  above). `build/MOON47` (C47 / R47),
  `build/dm42/MOON47` (DM42 with the C47 firmware), `build/free42/MOON47.raw` (Free42),
  `python/numworks/moon47.py`, `python/hpprime/moon47.py`; the PC: `python3 python/moon47.py`.
  The same formulas everywhere (`tools/build_moon47.py` writes them all from `python/moon47.py`):
  phases within 4 minutes, HP 0.03'. Each manual has a MOON47 section.
- **Calculator files:** `build/` (C47 / R47 with a firmware that has ATEXT and GRFNT: NAVFULL,
  NAVINIT_FULL / _FAST, TBL; the text written with ATEXT, only the body symbols drawn; NAVTXT is
  not in v2.x),
  `build/dm42/` (C47 on the old DM42: NAVLITTLE, Sun and stars), `build/free42/` (DM42 /
  DM42n stock Free42 firmware: NAVFULL, NAVLITTLE and their INITs, the screens of Oct 2026 with
  AGRAPH fonts); other builds in the
  `dev/` folders. Other calculators: `python/numworks/`,
  `python/hpprime/`. How the C47 and Free42 update the screen: `README.txt`, SCREEN UPDATE.
- **Manuals of the other calculators:** `docs/Almanac47_Free42_Manual.pdf`,
  `docs/Almanac47_NumWorks_Manual.pdf`, `docs/Almanac47_HPPrime_Manual.pdf`.
- **Manual:** `docs/C47_Nav_User_Manual.pdf` (v2.1.0; the v2.2.0 manual is in the v2.2.0 release zip, built by
  `tools/generators/build_manual.py`: part 1 ALMA47 and the views, the labels you can call; part 2 each program
  with worked results).
- **C47 command reference:** `docs/reference/C47_Full_index.txt` (C47 team, GFDL).
- **Test:** `python3 tests/test_parity.py` and `tests/test_parity21.py` (native Python =
  calculator, pixel for pixel); `tests/test_f42_little.py` (Free42 = C47, needs `tools/f42`).
- **Notes for further work:** `DEVELOPMENT_NOTES.md`.
- **AI assistance transparency:** `AI_ASSISTANCE.md` describes how AI was used and the validation process.

Sun, Moon, planets and the 57 navigational stars (+ Polaris): GHA, Dec, Hc, Zn,
twilight, sunrise/sunset, meridian passage, Moon phase; almanac pages and horizon
charts drawn on the calculator screen.

## Author

By Victor Valdes (valdes.vj@gmail.com),

Thank you To the C43/C47 firmware developers and SwissMicros, and to @tangent for rejig, which made converting the .txt programs to .p47 easy. With the C47, the sky is the limit - literally. Written with the help of AI. See `AI_ASSISTANCE.md` for the responsible-use statement.

## Licence

GNU General Public License v3.0 or later (`LICENSE`), for the whole project. Exceptions:
`docs/reference/C47_Full_index.txt` (C47 team, GFDL) and the PTXS glyph bitmaps from the C47
firmware (GPL-3.0, `programs/LICENSE-PTXS.txt`). See `NOTICE`.

**Does not replace the Nautical Almanac.**

## Almanac 47 on the web (web/)

The same methods in JavaScript, with Zones 47's time zones: the ALMANAC page, the sky, the 58 stars, the Sun's day,
MOON47 and the world time zones in one page for Chrome or a phone, with the Moon and the planets and their symbols.
Three styles: Modern, Vintage (the printed almanac) and Calculator, the PC app's C47 screens pixel for pixel (its own
Python, run in the browser by Pyodide). **Route**: NAV47's passage planning on the GSHHG coastline (as GMT), with the
ports, fields and your own platforms' 500 m zones. Open `web/index.html`; see `web/README.md`.

