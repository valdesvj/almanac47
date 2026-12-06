# Almanac 47 v2.5.0 "Clean Exit"

A release on top of v2.4.0 "Here and Now". On the C47 / R47, ALMA47 is now **installed and removed by programs**,
from its own folder on the calculator's disk. The calculation, the screens, the prompts and the keys are those of
v2.4.0.

## Install with one program

Copy the folder `PROGRAMS` of the zip onto the calculator (USB disk). It holds `INST47.p47` and the folder
`PROGRAMS/ALMA47/` with everything ALMA47 needs. Load `INST47` (READP in the I/O menu), then:

- **`XEQ "INST47"`** (NAVINIT FAST, 2026–2030) or **`XEQ "INST47F"`** (NAVINIT FULL, 2000–2050). It loads NAVINIT
  from the folder, runs it, deletes it (only the matrices stay), loads ALMA47 and deletes itself: **ALMA47 READY:
  XEQ ALMA47**. It runs NAVINIT before loading ALMA47, so even FULL fits.
- If ALMA47 is already in memory it says **ALMA47 IS IN: XEQ DEL47** and loads nothing.

## Remove with one program

- **`XEQ "DEL47"`** reads the uninstaller `UNI47` from the folder. UNI47 deletes the programs of ALMA47 (and a NAVINIT
  left in memory), every variable they use (the matrices, the cache ALMC, TZ, TZLT, DATE, UTC, LAT, LON …) and then
  itself: **ALMA47 DELETED**. Your programs, the numbered registers and the flags are not touched. UNI47 sits on the
  disk only, so it takes no memory while you use ALMA47.
- **Updating from v2.4.0** (27 programs, no DEL47): load `PROGRAMS/ALMA47/UNI47.p47` by hand and `XEQ "UNI47"`. The
  old programs have the same labels, so it removes them too. Then install.

## Faster again

v2.4.0's 27 programs come back, each with its END. A single program would cost about 45 % more CPU time, because each
RTN walks the steps from the start of its program. DEL47 now removes all 27 at once, so the reason for one program is
gone. Size: ALMA47 with DEL47 28 700 bytes (v2.4.0: 28 652).

## Firmware

INST47 and DEL47 use **READP** and **DELP** inside a program (and `LBL?`, `DELITM`). The C47 firmware has them from
master of **29 Nov 2026** (merge request "Programmable READP, DELP and IMPORTr"). On an older firmware load
`PROGRAMS/ALMA47/ALMA47.p47` and `NAVINIT.p47` by hand as in v2.4.0 (`XEQ "NAVINIT"`, `GTO "NAVINIT"`, `DELP`).

## Where

| Program | |
|---|---|
| ALMA47 (C47 / R47, DM42n with the C47 firmware; the R47-keyboard zip) | 27 programs + DEL47, installed by INST47 |
| NAVLITTLE (old DM42 with the C47 firmware) | v2.4.0's |
| NAVFULL, NAVLITTLE (Free42: DM42 / DM42n stock firmware, Free42, Plus42) | v2.4.0's (Free42 has no READP / DELP in a program) |
| MOON47 (every build) | v2.4.0's |

## Which zip

| Calculator | Zip |
|---|---|
| R47 (the arrows of the R47 keyboard) | `Almanac47_R47_v2.5.0.zip` |
| C47, DM42n with the C47 firmware | `Almanac47_C47_R47_v2.5.0.zip`: `PROGRAMS/` (INST47, MOON47, `ALMA47/`), listings, manual |
| Old DM42 (64 KiB) with the C47 firmware, packages 1–3 | `Almanac47_DM42_C47firmware_v2.5.0.zip` (as v2.4.0) |
| DM42 / DM42n with the stock firmware, Free42, Plus42 | `Almanac47_Free42_DM42_v2.5.0.zip` (as v2.4.0) |

## Tested

- C47 firmware (PC simulator built from the firmware sources, branch Unleash_usb), `tests/test_disk47.py --release`:
  INST47 and INST47F on the C47 and R47 files (the 28 programs in memory, the matrices, no INST47 or NAVINIT left);
  a second INST47 is refused; ALMA47 after INST47 runs every page with no error; DEL47 leaves programs, program
  memory and variables as before INST47; v2.4.0 with NAVINIT in memory removed by UNI47.
- These builds still need a run on the calculators: please report any problem.

Build: `python3 tools/build_release_v250.py` (with rejig for the .p47 files and the zips; the manuals first,
`tools/generators/build_manual.py` and `build_port_manuals.py`).
