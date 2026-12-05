SWITCH APP PROOF: 0/0 checks run (ended before step 2: a real device — the phone — started a game at 07:59:09.7Z while the emulator was being set up); the two new lines out, never put in (no proof drop-in was written), ready to run again; the companion's lines 25 → 25

---
memory_schema: 1
as_of: 2026-12-05
status: EVIDENCE — session A, handoffs/SWITCH_APP_PROOF_TASK.md part one (_cowork_prompt.txt; first read 07:55:41Z stopped on an uncommitted tree; read again at the user's "Try again" 07:56:54Z on 8524b1dc). ENDED at the preflight's own rule — a real device started a game — before any case. Nothing kept; nothing committed by session A
---

## The checks
None run. Step 1's set-up was done (the emulator, its build and log, the scripted device); steps 2-5 were not reached. The table of seconds is empty: no switch was made.

## What happened
- **07:55:41Z, the first read:** stopped — queue CY's work was not committed (`BindSoft.kt`, `tests/b352_switch_fail_fast`, `tests/b353_ps2_boot_wait` untracked). The user committed it (`8524b1dc`).
- **07:56:54Z, read again** (02:56 Eastern), outside 02:15-05:30Z and 15:05-16:50Z. Only `privyhub-companion` and `privyhub-diag` active (the session-review timer installed and waiting). **25** companion `PRIVYHUB_*` lines (names read only; `PRIVYHUB_SWITCH`, `PRIVYHUB_STALL_STALE`, `PRIVYHUB_PS2_READY_CHECK`, `PRIVYHUB_CAST` among them); `PRIVYHUB_SWITCH_FAIL_FAST` and `PRIVYHUB_PS2_BOOT_WAIT` in none. `git status --short` empty; HEAD `8524b1dc` holds queue CY's work (the three paths tracked). `tests/b346_switch` 19 OK, `b352_switch_fail_fast` 8 OK, `b353_ps2_boot_wait` 8 OK, `b348_ps2_ready_check` 6 OK; JVM `B351MenuFollowsOwnerTest` 8, `B352JoinOnceTest` 10, `B346SwitchTest` 7, all OK. Nobody playing (`active`, `paused` false). The status's `cast` carried `switch: {v: 1}` (no `fail_fast`).
- **The ways back** written first (`app-proof.conf` out, daemon-reload, one restart, 25 lines; the pairing file from the copy; the taken-port listener killed, the emulator off).
- **The build:** library `8e45a2be…` = `AAR_PIN`; built in a clean detached worktree of HEAD (removed and pruned after): x86_64 test build `8524b1dc` / 421, `fbe7f381…`, 19,288,460 bytes (`PrivyHub/app/build/switch_app_proof_8524b1dc/`, git-ignored).
- **Slots:** 209 lines hashed (the 205 of the morning plus the morning's four scratch files: one game's slot 0 and slot 9 with their pictures). `paired_devices.json` copied (`c6e0c10d…`).
- **The emulator** (headless, its own adb server and serial, its network on): on, the build installed over its test copy and read back `fbe7f381…`; its log kept with `logcat` to the scratch folder from then on. "Proof script" paired and set up.
- **07:59:09.7Z:** `session_started` — the phone ("PrivyHub Phone", handheld) started a game. Seen at 07:59:2xZ on the emulator's first menu read after its app opened ("Playing on PrivyHub Phone" / SWITCH HERE, with no REFRESH), and read on the hub: `active` true, `paused` false, owner the phone. **The run ended at once:** no proof drop-in had been written, so none to take out; nothing kept.

## The close (07:59:46Z)
- The test pairing removed: `paired_devices.json` written back from the copy (the only difference had been "Proof script" added; no other pairing changed), `cmp` equal, read again after the emulator was off: equal; the script's setup refused, `unknown-device`.
- No taken-port listener was ever started. The emulator off (a clean power-off), its adb server (5039) stopped; the hub's other adb server untouched. The emulator's log kept in scratch (no `switch mark` line: no switch was pressed).
- 25 lines, 25 drop-ins, no proof drop-in; no restart made in this run. The journal since 07:56Z (253 lines, read with the zone): no error, exception or traceback.
- Saves: no game of the run was started; no SAVE pressed by the run; slots 1-3, their pictures, the states folder and the index: the same 209 hashes after (read while the phone played). No recovery index.
- `e3_state --check`: `ok` **false** only because a game is active (the phone's); `apk` CONFIRMED, preflight `ok` true, environ 25, the TV box on its own connection.
- The phone's game left alone, still playing at the close. No adb to a real device; nothing installed on one; no device APK built; no sudo, no nft; the Opal untouched; no second companion; no source file edited.
- Left outside the tree, not deleted: the scratch folder `~/sa_switch_app_1205` (the scripts, the dead key and token of the test pairing, the build log, the emulator's log).
