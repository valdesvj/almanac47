# Almanac 47 v2.5.0 "One End"

A release on top of v2.4.0 "Here and Now". On the C47 / R47, ALMA47 is now **one program** with one END
instead of 27 programs. The calculation, the screens, the prompts and the keys are those of v2.4.0.

## One program, one END

- **Delete it in one step:** `GTO "ALMA47"`, `DELP` removes ALMA47 and every one of its labels. No N-label is left
  behind in the program and label menus.
- **The same global labels:** the routines keep their labels N01, N02 … N98. `XEQ "N15"` (the Sun), `"N25"` (the
  Moon), `"N38"` (sunrise) … work as before (`ALMA47_LABELS.txt`). Each routine still ends with RTN, so one called
  from the keyboard stops there and does not run on into the next.
- **Inside:** the old inner ENDs are RTNs, and the local labels of the 27 programs are numbered again for the one
  program (00–99, A, B). The comments of `p47u/ALMA47.p47u` give the old number where it changed
  (`CALC 05 (now 37): …`).
- **Size:** 28 606 bytes (v2.4.0: 28 652).
- **Speed:** about **45 % more CPU time** than the 27 programs of v2.4.0. In one program the C47 walks the steps from the
  start of the whole program at each RTN and each jump to a global label. Firmware PC simulator, CPU time with the
  pauses left out: ALMANAC +51 %, SPLIT +45 %, SKY +28 %, ANIM +43 %, ALLSKY +48 %, INFO +21 %, ALMANAC with its
  arrows +68 %; all the pages +45 %.

## Where

| Program | |
|---|---|
| ALMA47 (C47 / R47, DM42n with the C47 firmware; the R47-keyboard zip) | one program |
| NAVLITTLE (old DM42 with the C47 firmware) | v2.4.0's: the old DM42 takes at most 10 IF, 10 DO and 10 REPEAT a program, so it stays 12 programs |
| NAVFULL, NAVLITTLE (Free42: DM42 / DM42n stock firmware, Free42, Plus42) | v2.4.0's |
| MOON47 (every build) | v2.4.0's (it was already one program) |

## Which zip

| Calculator | Zip |
|---|---|
| R47 (the arrows of the R47 keyboard) | `Almanac47_R47_v2.5.0.zip` |
| C47, DM42n with the C47 firmware | `Almanac47_C47_R47_v2.5.0.zip`: ALMA47, NAVINIT_FAST / _FULL (v2.2.0's), MOON47 |
| Old DM42 (64 KiB) with the C47 firmware, packages 1–3 | `Almanac47_DM42_C47firmware_v2.5.0.zip` (as v2.4.0) |
| DM42 / DM42n with the stock firmware, Free42, Plus42 | `Almanac47_Free42_DM42_v2.5.0.zip` (as v2.4.0) |

**Updating from v2.4.0 on the C47 / R47:** delete the old ALMA47 first. It is 27 programs: remove ALMA47 and each
N-program (GTO "N01", DELP …), or use CLPALL if you keep no other program (CLPALL deletes every program). Then load
the new ALMA47.p47. The matrices of NAVINIT stay as they are: no need to run NAVINIT again.

## Tested

- C47 simulator (python/c47sim.py): every page of the one program pixel for pixel against the 27 programs of v2.4.0, at
  dates and places from 2000 to 2050, the arrows, the menu's keys (`tests/test_v250.py --fw`).
- C47 firmware (PC simulator built from the firmware sources): every page, no error, the same registers as the 27
  programs; N15, N25 and N38 called from the keyboard after a run give the same stack as the 27 programs.
- These builds still need a run on the calculators: please report any problem.

Build: `python3 tools/build_release_v250.py` (with rejig for the .p47 files and the zips; the manuals first,
`tools/generators/build_manual.py` and `build_port_manuals.py`).
