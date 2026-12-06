# disk47: ALMA47 installed and removed by programs, from its own folder (DEV, branch dev-disk47)

Reference firmware: c43 **Unleash_usb** (99446c62e, 2026-12-06), which has master's merge request
"Programmable READP, DELP and IMPORTr" (9a3487fe4). Tested in the PC simulator `~/opt/c43/build.sim` (built
2026-12-06 from usb-programs-t47 = Unleash_usb + t47). Built by `tools/build_disk47.py`, tested by
`tests/test_disk47.py` (ALL OK).

## 1. What the firmware now lets a program do (each checked in the simulator)

| Command | In a program | Checked |
|---|---|---|
| `READP` | loads `PROGRAMS/<X>.p47`, X a string, no file selector; X stays | yes |
| | X may be a path: `"tst/PK"` (subfolder of PROGRAMS), `"../ALMA47/ALMA47"` (folder at the disk's root) | yes, in the simulator (Linux) |
| | a .p47 with several ENDs loads **every** program in it at once (READP copies the bytes) | yes |
| | the programs go after the last one; the running program goes on (pointers moved if memory grows) | yes |
| | the same file loaded twice gives duplicate labels (DELP then deletes the first one) | yes |
| `DELP lbl` | deletes the program that holds lbl | yes |
| | **drops the return stack**: after DELP in a subroutine the program goes on at level 0, its RTN ends the run | yes |
| | DELP of the running program stops it (the last step of an uninstaller) | yes |
| `IMPORTr` | loads `DATA/<X>.d47`: registers, named variables, matrices (`"tst/DT"` works) | yes |
| `DELITM v` | deletes a variable; **error if there is none** (the program stops) | yes |
| `LBL? lbl` | next step run if lbl exists, skipped if not | yes |
| `EXPreg`, `EXPnrg`... | programmable, but they still open the **file selector** (no name from X): no unattended save | from the source |
| `WRITEP`, `DELPALL` | not programmable | from the source |

rejig v0.44.1 (and the c43 patch of 2026-10-03) has no READP and no programmable DELP: build_disk47.py compiles them
as `NOP` / `LBL?` (same argument) and swaps the two op bytes (READP 1567 = 134 31, DELP 1425 = 133 145) at
offsets it checks step by step. For rejig, two op lines are needed in `r47/rejig/program/ops.go`:
READP 1567 ARG_NONE, DELP 1425 ARG_LABEL.

## 2. The layout: one folder like an application's

```
PROGRAMS/INST47.p47     the installer: the only file loaded by hand (I/O, READP)
ALMA47/ALMA47.p47       the 27 programs of v2.4.0, each with its END (the fast layout), + DEL47
ALMA47/NAVINIT.p47      NAVINIT FAST (2026-2030)
ALMA47/NAVFULL.p47      NAVINIT FULL (2000-2050), also LBL "NAVINIT"
ALMA47/UNI47.p47        the uninstaller, read only when needed
```
`build/dev/disk47/c47/` and `r47/` are this copy of the flash disk (the .p47 are not in git: run the build). If
`../` does not work on the calculator (FatFs), `python3 tools/build_disk47.py --sub` puts the folder in PROGRAMS
(`PROGRAMS/ALMA47/`, paths `"ALMA47/..."`).

## 3. The flows

**XEQ "INST47"** (or **"INST47F"** for FULL), 21 steps, 209 bytes:
1. `LBL? "ALMA47"`: already in memory → "ALMA47 IS IN: XEQ DEL47", stop (never loaded twice)
2. a NAVINIT left in memory is deleted
3. READP NAVINIT, XEQ "NAVINIT", DELP "NAVINIT": only the matrices stay. This comes before ALMA47 because NAVINIT_FULL
   and ALMA47 do not fit in memory together
4. READP ALMA47 (28 programs at once)
5. "ALMA47 READY: XEQ ALMA47", DELP "INST47": the installer deletes itself and stops

**XEQ "DEL47"** (5 steps in memory) loads UNI47 from the folder and runs it (407 steps, 2449 bytes, on the disk only):
CLX, then for each of the 187 variables of ALMA47 and NAVINIT `STO "v"`, `DELITM "v"` (the STO makes the DELITM safe), then
DELP of the 28 programs, "ALMA47 DELETED", DELP "UNI47" (itself: stops). Reinstall = DEL47, then load INST47 and run it.
DEL47 deletes LAT, LON, TZ, TZLT, DATE, UTC as well (every variable ALMA47 uses). It doesn't touch numbered registers or flags.

## 4. Results (firmware simulator, tests/test_disk47.py)

- INST47 and INST47F, C47 and R47: the 28 programs in memory (28703 / 28709 bytes), the 30 NAVINIT matrices, no
  INST47 / NAVINIT / UNI47 left; a second INST47 is refused and loads nothing
- ALMA47 after INST47: every page, + menu, 0 end, no error, X = 0; the 114 variables it made are all in UNI47's list
- DEL47: programs and program memory back to the state before INST47 (an END step of 2 bytes kept), no variable of
  ours left

## 5. What this brings, and what comes next

**Speed (the main point):** v2.5.0 became one program only so that deleting ALMA47 deleted everything. That cost
+45 % CPU (every RTN and named XEQ walks the steps from the start of its program). Now DEL47 deletes the 28 programs,
so ALMA47 goes back to many programs with ENDs: about -31 % CPU against v2.5.0, the speed of v2.4.0.

Next steps for more speed, in order of gain/effort:
1. **More ENDs**: the cost of an RTN grows with the step's position in its program. Programs such as N69 (810 steps,
   10 global labels) and N80 (10 labels) can split into one program per entry wherever no routine falls into the next
   one. UNI47 is generated from the program list, so more programs cost nothing to uninstall. Measure the CPU with
   perf in the firmware simulator before and after (never wall time).
2. **Order in memory**: a GTO to a local label scans the label list from the first program. INST47 loads ALMA47 into
   a known place, so the hot programs (SKY / ANIM loops) can come first in ALMA47.p47.
3. **NAVINIT as data**: one `.d47` with the 30 matrices (taken from the state after NAVINIT, the NAMED_VARIABLES
   section) and `IMPORTr` instead of READP/XEQ/DELP: install in seconds instead of minutes, with no temporary
   57 KB program. The matrices must be compared bit for bit with NAVINIT's.
4. **Overlays for memory**: views used rarely (INFO, ALLSKY) could be loaded from the folder when chosen
   (READP / XEQ / DELP), at the price of a disk read each time; DELP dropping the return stack means only the menu
   (level 0) can do it.
5. **Saving settings to the disk** needs EXPreg with its name from X (as IMPORTr has now): a small merge request to
   ask for.

## 6. To check on the calculator (t47 --remote / c47view on usb-programs-t47)

- `../ALMA47/` from READP and IMPORTr on the C47 and the R47 (FatFs); otherwise `--sub`
- INST47F on the real memory (NAVINIT FULL alone, then ALMA47)
- the time of INST47 / DEL47, and ALMA47's CPU against v2.5.0
