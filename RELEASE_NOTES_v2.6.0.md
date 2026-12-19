# Almanac 47 v2.6.0 "One File"

A release on top of v2.5.0 "Clean Exit". On the C47 / R47 there is now **one ALMA47 for both keyboards**: no
separate R47 zip. The calculation, the screens, the prompts, INST47 and DEL47 are those of v2.5.0.

## The arrows on both keyboards

ALMA47 reads keys with KEY?, which gives a key's place, not its function. The R47 has its arrows one row lower:

| Key code | C47 | R47 |
|---|---|---|
| 51 | ▲ | XEQ |
| 61 | ▼ | ▲ |
| 71 | f/g | ▼ |

No command returns the model, but **KTYP** does: key code 71 is the shift key on a C47 (type 11) and ▼ on an R47
(type 12). A new routine, **KEYC** (`"N08"`, in WPLS), runs after each key read: on an R47 it takes 10 off the codes
51, 61 and 71, so ▲ and ▼ get the C47 codes and XEQ becomes 41, a key ALMA47 does not read. The model stays in
KEYC's local registers, your stack is kept, and nothing is stored: the rest of ALMA47 is v2.5.0's C47 code.
Size: ALMA47 with DEL47 28 831 bytes (v2.5.0: 28 700).

## Install: one folder, ALMA47, inside PROGRAMS

Everything is now in one folder, `ALMA47`: INST47, ALMA47 (with DEL47), NAVINIT, NAVFULL, UNI47 and MOON47.
INST47 and DEL47 read their files from `PROGRAMS/ALMA47/` on the calculator's disk. The calculator cannot make
that folder (WRITEP is not programmable and no command makes a folder), so you copy it over USB:

1. Connect the calculator by USB: it shows as a disk, with a folder `PROGRAMS`.
2. Copy the folder `ALMA47` of the zip into `PROGRAMS`.
3. Check: `PROGRAMS/ALMA47/` with `INST47.p47`, `ALMA47.p47`, `NAVINIT.p47`, `NAVFULL.p47`, `UNI47.p47`,
   `MOON47.p47`. Not `ALMA47` at the top of the disk, and not its files loose in `PROGRAMS`.
4. Eject the disk, load `PROGRAMS/ALMA47/INST47.p47` (READP: open the folder `ALMA47` in the list) and
   `XEQ "INST47"`.

New: INST47 and DEL47 check each file they read (the system flag IGN1ER, then `FC?C`). With the folder missing or a
file not there they stop with **NO PROGRAMS/ALMA47 FOLDER** instead of the firmware's error, and load or delete
nothing.

## Which zip

| Calculator | Zip |
|---|---|
| C47, R47, DM42n with the C47 firmware | `Almanac47_C47_R47_v2.6.0.zip`: the folder `ALMA47/` (INST47, ALMA47, NAVINIT, NAVFULL, UNI47, MOON47), listings, manual |
| Old DM42 (64 KiB) with the C47 firmware, packages 1–3 | `Almanac47_DM42_C47firmware_v2.6.0.zip` (as v2.5.0) |
| DM42 / DM42n with the stock firmware, Free42, Plus42 | `Almanac47_Free42_DM42_v2.6.0.zip` (as v2.5.0) |

## Tested

- `tests/test_one_keys.py`: the listing is v2.5.0's C47 ALMA47 plus KEYC and its three calls; in the C47 simulator
  (python/c47sim.py) every screen of the menu and of views 1–8 (arrows, +/-, +, 0) is pixel for pixel v2.5.0's, with
  the C47 keys and with the R47 keys; KEYC with the real KTYP in the C47 and the R47 firmware (PC builds).
- `REL=2.6.0 tests/test_disk47.py --release`: INST47 / INST47F, a second INST47 refused, every page, DEL47 leaves
  nothing; with no folder `PROGRAMS/ALMA47` INST47 and DEL47 say so and change nothing (C47 firmware, PC simulator).
- DM42n with the C47 firmware (C47 keyboard): the arrows on the menu and the views. The R47 path is tested in the
  R47 firmware (PC build) only: please report any problem on an R47.

Build: `python3 tools/build_release_v260.py` (after `build_release_v250.py`; the manuals in `build/manuals/`).
