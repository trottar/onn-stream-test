---
memory_schema: 1
as_of: 2026-12-04
status: EVIDENCE — session B, queue CU (B336-B339; read line 22:29Z). B336 built (hub only, behind PRIVYHUB_CAST=1), B337 answered with a test, B338 written (not run), B339 two stale tests fixed (no behaviour changed). Nothing adopted; nothing committed; nothing installed on any device
---

1. **B336 (hub, `PRIVYHUB_CAST=1`; absent: today, byte for byte):** the launch of the moved game from the device the move goes to now **joins the kept, paused game**: that device's pads set as a launch sets them, the paused handoff answered as a launch's (`cast_joined`, a `cast` row `move_joined`), no second start, no restart, no slot load; its stream start and ready resume it and finish the move as before. The same title taken over by the question's answer joins the same way.
2. **Why B332's tests passed:** their stand-in emulator (`tests/b332_cast/test_cast.py` `Emu.launch`) took a second launch of the running title as a quiet no-op; the real manager refuses it ("A PrivyHub game session is already running"), which is the proof's case 7.
3. **The new test** goes through the real launch path over a stand-in that refuses a second start exactly as the manager does, handheld → TV, TV → handheld and there and back; with the old "go" answer put back, both directions fail (5 errors), with B336 all pass. 15 tests, three runs.
4. **The app:** unchanged. The hub joins, so the app already on the tablet, phone and emulator (CT's build: its pickup launches the game) works without a new build. Under the flag the manager's line never reaches a screen: a second start of a running game is answered "The hub is already running this game. Choose Resume to go back to it."
5. **B337, slot 0:** the hub's scratch, not a user's. A user loads and sees only slots 1-3 (`SAVE_STATE_SLOTS = (1, 2, 3)`, `_normalize_save_state_slot` refuses 0; Continue reads the slot index; the start dialog's Load Save lists slots 1-3). Slot 0 (`<stem>.state` and its picture) is RetroArch's working file: every SAVE, every LOAD and every recovery save goes through it — a stall's too (`save_recovery_state`, "Same SAVE_STATE_SLOT 0 + copy mechanism"), so a move already does what a stall does. Test: every slot 1-3 file, its picture and the index the same hash across a move and across a failed move resumed; slot 0 named as scratch.
6. **B338:** `handoffs/CAST_PROOF_TASK.md`, 37 lines inserted, none removed: B337's slot comparison under the rules; case 8's words "Move to TV" and case 12's "Load Save" → "Slot 1"; the section "Again: cases 7, 8 and 9" with a move emulator → script where the script launches the app's way first.
7. **B339:** `b71_disc_swap` — the code is right, the test was stale (it counted tagged lines; B108's `_party_stop` clears the disc session untagged and `_launch_party` runs after `launch()`'s own clear): now checked per session end. `input_hold_b8` — the code is right (it floors to whole ms, as its two siblings do), the test was wrong (its clock starts at the machine's monotonic time, so 1.348 s floors to 1347 or 1348 with the uptime): now ±1 ms. Both failed the same on an untouched HEAD (a worktree, removed).
8. **Suites covering a changed file, once:** 34 suites that load `games.py` or `cast`: 32 passed, the two of B339 failed as on HEAD and pass after B339.
9. **Rules:** no config, flag or drop-in changed, no unit restarted, no adb, nothing installed, no APK, no emulator, no sudo or nft, the Opal untouched, no second companion. Twenty-one companion lines before and after; nobody playing.
10. **Open:** the join on the hub with the flag (`CAST_PROOF_TASK.md` "Again"); a TV-launched game moved to a handheld keeps the TV's launch options (a PS2 game's widescreen patch).

## Changed
- `companion/cast.py`: `check_launch` answers `join` for a move's device (was `go`); the manager's line and two sets of words as constants.
- `companion/plugins/games.py`: the launch joins on `join` / `move` (`_cast_join`); under the flag the manager's busy line raised in words.
- `tests/b336_move_join/test_b336.py` (new, 15); `tests/b71_disc_swap/test_b71.py`, `tests/input_hold_b8/test_hold_ownership.py` (B339, tests only).
- `docs/memory/handoffs/CAST_PROOF_TASK.md` (insertions).

## Scratch, not deleted
- `~/tmp_b336` (the runs' TMPDIR on the main disk): 199 temporary folders the old suites left behind (they don't clean up after themselves), the suite list, its results and a copy of the proof task from before the edit.
