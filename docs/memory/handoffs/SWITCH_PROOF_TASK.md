---
memory_schema: 1
as_of: 2026-12-05
status: TASK HANDOFF — session A. NOT RUN. The proof of B346 (switch between any devices; owner-only calls) — part one with nobody at a TV, part two only at the user's "ready". Written by session B (queue CX); the record is evidence/B345_SWITCH_ANY_DEVICE_2026-12-05.md.
---

# SWITCH PROOF — Switch here between any devices, and only the owner ends a game

Words to the user: "the TV box", "the tablet", "the phone", "a game", every wait with its length. Nothing about adb.

## Before anything
- The tree committed (the commit that holds queue CX's work); outside 03:45-05:30Z; nobody playing.
- Only `privyhub-companion`, `privyhub-diag` and the session-review timer active. **Read the `PRIVYHUB_*` lines and
  write the count down** (twenty-two on 12-05, `PRIVYHUB_CAST=1` among them; do not assume it). `PRIVYHUB_SWITCH` in no
  kept drop-in.
- `tests/b346_switch`, `tests/b332_cast`, `tests/b336_move_join`, `tests/b334_ps2_continue` → OK.
- **Slots 1-3 and the index hashed** (every slot 1-3 file of every system, the states folder, the index), written down.

## Part one — nobody at a TV
1. The proof's own drop-in `switch-proof.conf` (`Environment=PRIVYHUB_SWITCH=1`), `daemon-reload`, **one restart while
   nobody plays**; the lines read back = the count + 1; the status's `cast` carries `switch`.
2. The emulator under queue CM's rules (headless, its own adb server and serial; the build from this commit, x86_64,
   test only) and one scripted second device, both under a test pairing (`paired_devices.json` copied first).
3. Each case of B346 once, each game ended Don't Save by its owner:
   - Switch here each way for each pair of classes present (the emulator handheld, the scripted device as TV and as
     handheld): the first device's notice "Moved to <name>" inside about a second, its stream closed; the second's
     picture up and the game resumed; rows `switch_started`, `move_joined`, `cast_done`; the times written down.
   - A switch during a stall (the recovery's own pause standing); a switch that never starts (the second device never
     opens its stream: after 45 s the first is told, with RESUME, and resumes); a third device asking during a switch
     (refused "moving to"; its different title asked take it over or leave it).
   - Each owner-only call from the non-owner (stop, save-state, load-state, disc-swap, the recovery choices…): refused in
     words, the game untouched; the stream's reports from it ignored.
   - The target list `cast-targets?all=1`: each reason seen once (not open, its setting off, an older app without
     `sw=1`, playing).
   - The app's screens in the emulator: "Playing on <name>" / SWITCH HERE on the menu, END's words, Play on… / Move to…
     always there, the reasons when nobody can take it.
4. **The drop-in out whatever the result:** moved to `~/privyhub_dropins_off/`, `daemon-reload`, one restart while nobody
   plays, the count read back as before. The test pairing removed (`cmp` with the copy). The emulator off, its adb
   server stopped. The hashes again: the same.

## Part two — only at the user's "ready" (about twenty minutes)
The three devices on builds from the commit that holds this queue's work. The drop-in in again (one restart, nobody
playing). **The only gate: a game starts and shows a picture — no percent, no bar.** Then, the user's word after each:
1. Switch here: the phone → the tablet. 2. The tablet → the TV box. 3. The TV box → the phone.
4. Play on… from the phone to the tablet ("Let other devices start games here" on there) and to the TV box.
5. A second device asking for a different game while one plays (take it over / leave it).
Every game ended Don't Save; the hashes the same.

## Kept only at the user's word
"Should switching between devices stay on?" — **yes:** a `SWITCH_ON` section here, done as `CAST_ON_TASK.md` does it:
`switch-proof.conf` out, `switch.conf` in, one restart (the user told first), the counts moved once everywhere
CAST_ON_TASK.md moved them (twenty-two → twenty-three). "Should the devices keep these builds?" — each its own word.
**No:** the drop-in out (step 4 above) and the builds back.

## SWITCH_ON
(Written by session A at the user's word.)
Done 2026-12-05 by session A at the user's "I want all on" (12-05), each line by its own check, in the same run as part
one (`evidence/SWITCH_PROOF_AND_ON_2026-12-05.md`). The prompt replaced this file's `switch-proof.conf` with one proof
drop-in for all three lines, `all-on-proof.conf`. Part one: 10/11 cases as written (not met: the app's screens — the menu
bar stale after a switch until REFRESH; END's own Switch here joined twice and crashed the app).
- **Kept:** `PRIVYHUB_SWITCH=1` (`switch.conf`: every owner-only call refused from a non-owner with the game untouched;
  Switch here joined both ways by the hub's rows; a switch that never started gave the game back with RESUME),
  `PRIVYHUB_STALL_STALE=1` (`stall-stale.conf`: its tests and B347's replay, no journal error in the run),
  `PRIVYHUB_PS2_READY_CHECK=1` (`ps2-ready-check.conf`: the PS2 quick-restart case met).
- `all-on-proof.conf` out (`~/privyhub_dropins_off/all-on-proof.conf.2026-12-05`) and the three in, in one change;
  daemon-reload; ONE restart 06:03:00Z with nobody playing (no one at a TV to tell); **25** lines read back, `status`
  `cast` carries `switch`, no journal error.
- The counts moved once, 22 → 25, everywhere CAST_ON_TASK.md moved them (the record lists each, before and after); the
  suites once each OK; no old count left.
- **Off (any line):** its drop-in to `~/privyhub_dropins_off/<name>.<date>`, daemon-reload, one restart with nobody
  playing, the counts put back.
- Part two (the three devices) still waits for the user's "ready"; the devices' builds are not changed by this.
