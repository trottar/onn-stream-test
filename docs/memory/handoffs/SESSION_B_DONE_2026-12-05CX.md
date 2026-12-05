# SESSION B — done, 2026-12-05 CX (QUEUE_2026-12-05CX: B345-B350)

**Read line:** 02:52Z. At 02:45Z the queue's own check answered "no time before the nightly window"; the user replied
"There's time just start", so the work started then, with a hard stop at 03:45Z. **Closed 03:37Z**, before the window.
**Record:** `evidence/B345_SWITCH_ANY_DEVICE_2026-12-05.md` (ten lines first). The queue saved unchanged as
`handoffs/QUEUE_2026-12-05CX.md`.

**The marks** (minutes from 02:52Z): B345 written by about minute 7 (20 allowed); B346's hub side with its tests by about
minute 12 (70 allowed); the app's side by about minute 13 (115 allowed); B347 and B348 by about minute 16 (135 allowed);
B349 and B350 after. None missed. The emulator showing for B346 was not done (below).

**Checked first:** only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer. **Twenty-two**
`PRIVYHUB_*` lines, read (`PRIVYHUB_CAST=1` from `cast.conf` among them); 22 again at the close, the companion's
process and start time unchanged (no restart). `git status --short` clean but for the prompt file. Nobody playing (no
active game) at the start and the close. `git log` since `ac6df7cd` read (G6-ARM64 / PHONE1 / PHONE2 / G6-BUILD from
the other chat, queues CT-CW and the cast sittings); nothing undone; the handheld layouts untouched.

**Rules kept:** no config, flag or drop-in of the live hub changed; no unit restarted; no adb to any real device;
nothing installed; no device APK built (JVM tests only); no sudo, no nft; the Opal untouched; no pairing made or
removed; no second companion; the emulator not started. No address, MAC, SSID, real serial, pad id, title, game id,
game path, key or sign-in link in the records: the redact check (`grep` for addresses, MACs, game ids, disc codes,
`ts.net`, links, the pad id, emulator serials, 16-hex strings) over the record, the proof task, the KNOWN_ISSUES
insertions, the new module and the new tests found none; the only matches in `KNOWN_ISSUES.md` are two older APK
hashes. Devices are named by class; the test names ("Living room", "Tablet", "Phone") are made up.

**Tests:** `tests/b346_switch` 19, `tests/b347_stall_stale` 5, `tests/b348_ps2_ready_check` 6 — three runs each, OK;
JVM `B346SwitchTest` 7, three runs, OK; the whole JVM suite once, **608 / 608**. Old suites of the changed hub files:
the 52 folders that load `plugins/games.py` — 50 OK; `client_contract` failed until `cast-switch` was added to
`calls.json` (with `sw` / `all`) and its test hub given `PRIVYHUB_SWITCH=1`, then OK; **`b178_score_kind` not
confirmed** (its result line was cut off in the batch and its rerun hit the 600-s bound; it covers the party add-game
tool, which none of tonight's changes touch). `stall_signal`, `stall_owner`, `stall_resume_speed`, `input_hold_rewind`,
`b334_ps2_continue`, `ps2_session` and the other suites that load `stall_signal` / `ps2_session` / `emulator_manager`:
OK. Scratch: `~/tmp_tests` (outside the tree; the suites' own temp folders there; nothing deleted by hand).

**Not done:** B346's emulator showing (today's screens with the live hub, nothing new offered); an older app closing
its own frozen stream when the hub ends its game (not buildable on the hub side; with the switch on, a non-owner can no
longer end it); the app's SAVE / LOAD dialogs showing the hub's refusal as plain words (they show the hub's text).

**Changed files:** `companion/switch.py` (new), `companion/plugins/games.py`, `companion/stall_signal.py`,
`companion/ps2_session.py`, `companion/games/emulator_manager.py`; `PrivyHub/app/src/main/java/streaming/Cast.kt`,
`MainActivity.kt`, `streaming/NativeStreamActivity.kt`; tests `b346_switch`, `b347_stall_stale`, `b348_ps2_ready_check`,
`B346SwitchTest.kt`, `client_contract/calls.json` and `test_contract.py`; `docs/KNOWN_ISSUES.md` (insertions only);
the record, `handoffs/SWITCH_PROOF_TASK.md`, `handoffs/QUEUE_2026-12-05CX.md`, `handoffs/SESSION_B_STATUS.txt`,
`logs/b345_git_status.txt`, this file. Nothing adopted; nothing committed.
