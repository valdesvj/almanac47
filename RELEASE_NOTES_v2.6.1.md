# Almanac 47 v2.6.1 "One File"

A small update of v2.6.0 on the C47 / R47: **ALMA47 asks VERS for the model once, at its start**, not after every
key. Everything else is v2.6.0: the same views, the same cubic tables, NAVINIT, MOON47, INST47 and DEL47.

## What changed

| | v2.6.0 | v2.6.1 |
|---|---|---|
| VERS | in KEYC, after every key | once a run, in ALMA47's first steps: flag 16 set on an R47 |
| KEYC on a C47 | LocR, STOS, VERS, αPOS, RCLS (about 25 steps a key) | `FC? 16` `RTN`: 2 steps a key |
| KEYC on an R47 | the same 25 steps | 20 steps (no VERS, no αPOS) |
| ALMA47 | 9 485 steps, 29 216 bytes | 9 487 steps, 29 217 bytes |

ALMA47 now also uses flag 16 (it already used flags 10-15). Your stack, LASTx and R00-R06 / R99 are kept as before.

## Install

As v2.6.0: copy the folder ALMA47 into PROGRAMS (and DATA for the cubic tables), load PROGRAMS/ALMA47/INST47 and
XEQ "INST47". To replace v2.6.0: XEQ "DEL47" first, then INST47 from the new folder.

## Tested

- C47 simulator (python/c47sim.py), the C47 and the R47 keys: every view pixel for pixel v2.5.0 but the glyphs
  (tests/test_one_keys.py).
- C47 and R47 firmware (PC builds of master 517756dfa): the start's VERS sets flag 16 only on the R47; KEYC gives
  51 -> 41, 61 -> 51, 71 -> 61 there and changes no key on the C47; the stack kept (tests/test_one_keys.py).
- INST47, every page and DEL47 on both builds (tests/test_disk47.py); the cubic tables (tests/test_one_cubic.py).

---

The notes of v2.6.0 follow.

## Almanac 47 v2.6.0 "One File"

A release on top of v2.5.0 "Clean Exit". On the C47 / R47: **one ALMA47 for both keyboards**, **cubic almanac
tables used by themselves**, **the firmware's own astronomical symbols**, and NAVINIT FAST only. It needs a C47 /
R47 firmware from **22 Dec 2026** on (master; tag 00.109.06.00a0): VERS in a program and the astro glyphs.

## The arrows on both keyboards

ALMA47 reads keys with KEY?, which gives a key's place, not its function. The R47 has its arrows one row lower:

| Key code | C47 | R47 |
|---|---|---|
| 51 | ▲ | XEQ |
| 61 | ▼ | ▲ |
| 71 | f/g | ▼ |

**VERS** (programmable from the firmware of 20 Dec 2026) puts "C47 …" or "R47 …" in X. A new routine, **KEYC**
(`"N08"`, in WPLS), runs after each key read: `VERS`, `αPOS` of "R47"; on an R47 it takes 10 off the codes 51, 61
and 71, so ▲ and ▼ get the C47 codes and XEQ becomes 41, a key ALMA47 does not read. Your stack is kept and nothing
is stored: the rest of ALMA47 is v2.5.0's C47 code.

## Cubic almanac tables (status C), automatic

The folder `DATA` of the zip holds `ALC2026.d47` … `ALC2030.d47`: for each year the Sun (with the Earth's L, B, R),
Venus, Mars, Jupiter, Saturn and the nutation for GHA Aries at equal steps (Venus 2 days, the Sun and Mars 4,
Jupiter and Saturn 8). ALMA47 interpolates them with a cubic (Lagrange, the 4 nearest values).

- **Nothing to type.** At each start ALMA47 forgets the tables of the last run; the first time it needs the Sun or
  a planet it loads `DATA/ALC<year>.d47` of the date (a **C** at the end of the header). No file: the series of
  NAVINIT (**S**), as before, and that year is not tried again in the run. Another year loads its own file.
- **Delete the files** and the next start is back on the series: they always stay in memory.
- **By hand:** `"ALC2027" XEQ "CLD"` (X `"NO FILE"` when there is none). The NAVSER.d47 of the earlier drafts is gone.
- **Precision** against JPL DE421 with ERFA (IAU 2006/2000A), 2 000 random times of 2026–2030, largest error:

| arcmin | Sun | Venus | Mars | Jupiter | Saturn | Aries | Moon |
|---|---|---|---|---|---|---|---|
| cubic tables (C) | 0.011 | 0.058 | 0.028 | 0.026 | 0.054 | 0.003 | 0.089 (its series) |
| NAVINIT FAST (S) | 0.016 | 0.082 | 0.034 | 0.022 | 0.045 | 0.002 | 0.105 |

  Both well inside the 0.1′ of the Nautical Almanac. Venus has the 2-day step because at 4 days it was 0.12′ off
  near inferior conjunction.
- **The Moon has no table:** for 0.02′ it needs a value every 6 hours, about 70 KB a year, and RCLEL copies the
  whole matrix it reads: about 147 KB free would be needed, more than the C47 has left. Its series is as precise.
- **Memory:** after INST47 about 143 KB of 256 KB are free; a table file takes 29 KB while it is used.

## NAVINIT FAST only, and the next years

INST47 installs NAVINIT FAST (2026–2030); NAVINIT FULL (2000–2050) and INST47F are no longer in the zip. For the
next five years, in the repository:

    python3 tools/update47.py 2031

writes `build/update47/2031-2035/`: `PROGRAMS/ALMA47/NAVINIT.p47` (NAVINIT FAST 2031–2035), `DATA/ALC2031.d47` …
`ALC2035.d47` and a README (copy them, `XEQ "DEL47"`, then INST47 again). Checked: against JPL DE421 within 0.12′
(the Moon) and 0.071′ (the planets), and in the firmware.

## The firmware's symbols

The planets, ★, the Moon and its eight phases are characters of the C47 font now (ATEXT), in ALMA47 and MOON47,
instead of AGRAPH bitmaps. The phases follow the firmware: black is the shadow. The Sun ☉ is not in the font and
stays drawn. ALMA47 with DEL47: 29 216 bytes (v2.5.0: 28 700).

## Install: one folder, ALMA47, inside PROGRAMS

1. Connect the calculator by USB: it shows as a disk, with a folder `PROGRAMS`.
2. Copy the folder `ALMA47` of the zip into `PROGRAMS`: `INST47.p47`, `ALMA47.p47`, `NAVINIT.p47`, `UNI47.p47`,
   `MOON47.p47`. Not `ALMA47` at the top of the disk, and not its files loose in `PROGRAMS`.
3. Optional: copy the files of the zip's `DATA` into the folder `DATA` of the disk.
4. Eject the disk, load `PROGRAMS/ALMA47/INST47.p47` (READP: open the folder `ALMA47` in the list) and
   `XEQ "INST47"`.

INST47 and DEL47 check each file they read: with the folder missing they stop with **NO PROGRAMS/ALMA47 FOLDER**
and change nothing.

## Which zip

| Calculator | Zip |
|---|---|
| C47, R47, DM42n with the C47 firmware | `Almanac47_C47_R47_v2.6.0.zip`: `ALMA47/` (INST47, ALMA47, NAVINIT, UNI47, MOON47), `DATA/` (ALC2026–2030), listings, manual |
| Old DM42 (64 KiB) with the C47 firmware, packages 1–3 | `Almanac47_DM42_C47firmware_v2.6.0.zip` (MOON47 with the firmware's phase drawings) |
| DM42 / DM42n with the stock firmware, Free42, Plus42 | `Almanac47_Free42_DM42_v2.6.0.zip` (MOON47 with the firmware's phase drawings) |

## Tested

- `tests/test_one_keys.py`: every screen of the menu and views 1–8 pixel for pixel v2.5.0's (but the glyphs), with
  the C47 and the R47 keys; KEYC with the real VERS in the C47 and the R47 firmware (PC builds of master).
- `tests/test_one_cubic.py`: the automatic choice (the file found, a year without a file, back, the files deleted),
  cubic − series below 0.02′ (c47sim) and 0.006′ in the C47 firmware, the status letter S / C.
- `tests/test_ephem.py`: FULL, FAST, the cubic tables and TBL against JPL DE421 with ERFA.
- `REL=2.6.0 tests/test_disk47.py --release` (C47 firmware): INST47, a second INST47 refused, every page, DEL47
  leaves nothing; no folder `PROGRAMS/ALMA47`: INST47 and DEL47 say so.
- On a DM42n with the C47 firmware (master 517756df, 29 Dec 2026): INST47 from the folder, the header with C (the
  files in `DATA`), every view in well under a minute, MOON47. The R47 keys are tested in the R47 firmware (PC
  build) only: please report any problem on an R47.

Build: `python3 tools/build_release_v260.py` (after `build_release_v250.py`; the manuals in `build/manuals/`).
