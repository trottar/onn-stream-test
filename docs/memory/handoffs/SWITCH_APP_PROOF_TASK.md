---
memory_schema: 1
as_of: 2026-12-05
status: TASK HANDOFF — session A. NOT RUN. The proof of queue CY's app side of Switch here (B351 the menu follows the owner; B352 one press, one join, a taken port never a crash) and B353's PRIVYHUB_PS2_BOOT_WAIT line — part one with nobody at a TV, part two only at the user's "ready". Written by session B (queue CY); the record is evidence/B351_SWITCH_APP_SIDE_2026-12-05.md.
---

# SWITCH APP PROOF — the menu follows the owner, Switch here joins once, a taken port is words

Words to the user: "the TV box", "the tablet", "the phone", "a game", every wait with its length. Nothing about adb.

## Before anything
- The tree committed (the commit that holds queue CY's work); outside 03:45-05:30Z; nobody playing.
- Only `privyhub-companion`, `privyhub-diag` and the session-review timer active. **Read the `PRIVYHUB_*` lines and
  write the count down** (twenty-five on 12-05, `PRIVYHUB_SWITCH`, `PRIVYHUB_STALL_STALE`, `PRIVYHUB_PS2_READY_CHECK`
  among them; do not assume it). `PRIVYHUB_PS2_BOOT_WAIT` and `PRIVYHUB_SWITCH_FAIL_FAST` in no kept drop-in.
- `tests/b346_switch`, `tests/b352_switch_fail_fast`, `tests/b353_ps2_boot_wait`, `tests/b348_ps2_ready_check` → OK;
  the JVM `B351MenuFollowsOwnerTest`, `B352JoinOnceTest`, `B346SwitchTest` → OK.
- **Slots 1-3 and the index hashed** (every slot 1-3 file of every system, the states folder, the index), written down.

## Part one — nobody at a TV; the switch already live (no restart for it)
1. The emulator under queue CM's rules (headless, its own adb server and serial; the build from this commit, x86_64,
   test only; its log kept with `logcat` to the scratch folder — the `switch mark` lines are the app's own times) and
   one scripted second device, both under a test pairing (`paired_devices.json` copied first; removed at the end).
2. **Case 10 again, in full** (each game ended Don't Save by its owner). The menu read by screenshots one second apart,
   never a REFRESH:
   - every change of owner seen on the emulator's menu **inside two seconds**: a switch away (the bar shows "Playing on
     <name>" / SWITCH HERE, not RESUME PLAYING), a switch back, a take-over by the script, the game ended by the script;
   - every way in on a game the script owns — RESUME PLAYING pressed on a bar caught stale, the preview, the title, the
     game's page, the TV's Game Session line: each asks Switch here or switches, **no stream screen opens**; a stream
     start the hub refuses (`stream_not_owner`) closes itself with words inside two seconds, never black.
3. **END → Switch here ten times** on the script's game: each one `switch_started`, **one** `move_joined`, one stream
   start in the app's log, no `FATAL`; the menu bar's SWITCH HERE and the game's page's once each, the same.
4. **A taken port:** before a Switch here, the emulator's own video port taken by a test socket inside the emulator
   (a one-line shell listener on the stream's port); the press: no crash, the stream screen closes with "The game
   couldn't start on this device because its connection was still in use…", the menu back; the hub's rows: the move
   `cast_failed` at the 45-s bound (**without** `PRIVYHUB_SWITCH_FAIL_FAST`, tonight's hub) and the script told with
   RESUME. Then, by the proof's own drop-in `fail-fast-proof.conf` (`Environment=PRIVYHUB_SWITCH_FAIL_FAST=1`), one
   restart while nobody plays, the count + 1: the same press → `switch_join_failed` and the script's "… didn't start it.
   The game is paused here." with RESUME **inside two seconds**. The listener stopped.
5. **B353's line** by the proof's own drop-in `boot-wait-proof.conf` (`Environment=PRIVYHUB_PS2_BOOT_WAIT=1`; may share
   the restart with step 4's), one restart while nobody plays: a PS2 game with slot 1 and nothing else, END → Don't
   Save, **a quick start (Load Save → Slot 1) twice**: the hub's PS2 log "PS2 pause: hotkey after the boot …" with the
   press after PCSX2's "ELF Loading", **no** "PCSX2 was running: paused first" at the load, the load confirmed by
   picture; each ended Don't Save.
6. **The drop-ins out whatever the result:** moved to `~/privyhub_dropins_off/`, `daemon-reload`, one restart while
   nobody plays, the count read back (twenty-five). The test pairing removed (`cmp` with the copy). The emulator off,
   its adb server stopped. The hashes again: the same.

## Part two — only at the user's "ready" (about twenty minutes)
The three devices on builds from that commit: the TV box's by session A; the phone's and the tablet's through the
user's other chat. **The only gate: a game starts and shows a picture — no percent, no bar.** Then, the user's word
after each (each switch timed press → picture from the app's `switch mark` lines and the hub's rows):
1. Switch here: the phone → the tablet. 2. The tablet → the TV box. 3. The TV box → the phone. On the device left
   behind: its menu says "Playing on <name>" by itself, no REFRESH.
4. Play on… from the phone to the TV box.
5. A second device asking for a different game while one plays (take it over / leave it).
Every game ended Don't Save; the hashes the same.

## Kept only at the user's word
"Should these builds stay on the devices?" — each device its own word. "Should the quick-start pause fix stay on?" and
"Should a switch that fails give the game back at once?" — each its own word; **yes:** done as `CAST_ON_TASK.md` does
it (`boot-wait.conf` / `switch-fail-fast.conf` in, one restart with the user told first, the count moved once
everywhere). **No:** the drop-in out (step 6) and the builds back.
