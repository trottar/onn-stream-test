# SESSION B — done, 2026-12-05 CY (QUEUE_2026-12-05CY: B351-B355)

**Read line:** 06:48:53Z (outside 02:00-05:30Z). **Closed 07:06Z.** Limit 120 minutes (to 08:48Z), not needed.
**Record:** `evidence/B351_SWITCH_APP_SIDE_2026-12-05.md` (ten lines first). The proof's task:
`handoffs/SWITCH_APP_PROOF_TASK.md` (written, not run).

**The marks** (minutes from 06:48:53Z): first edit about minute 3 (15 allowed); B351 built with its tests about minute
8 (50 allowed); B352 about minute 8 for the app side and minute 9 for the hub's line (80 allowed); B353 about minute 10
(100 allowed); B354 and B355 after. None missed.

**Checked first:** only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer. **Twenty-five**
`PRIVYHUB_*` lines, read (`PRIVYHUB_SWITCH`, `PRIVYHUB_STALL_STALE`, `PRIVYHUB_PS2_READY_CHECK` among them; the
companion started 06:03:01Z). `git status --short` clean (the prompt files are not listed). Nobody playing (no active
source, no emulator process). `git log` since `ac6df7cd` read (the other chat's G6-ARM64 / PHONE1 / PHONE2 / G6-BUILD
commits, queues CT-CX, the cast sittings, the switch proof); nothing undone; the handheld layouts untouched.
**At the close:** the same companion process and start time (no restart), 25 lines, 25 drop-ins, the same three
units, nobody playing, no emulator process.

**Rules kept:** no config, flag or drop-in of the live hub changed; no unit restarted; no adb to any real device;
nothing installed; no device APK built (JVM compile and tests only); no sudo, no nft; the Opal untouched; no pairing made
or removed; no second companion; the emulator not started. The two new lines (`PRIVYHUB_SWITCH_FAIL_FAST`,
`PRIVYHUB_PS2_BOOT_WAIT`) are in no drop-in; absent, the hub is tonight's. The kept lines' code is unchanged in
behaviour (`switch.py`'s answers and status are byte-identical without the new line; `ps2_session.pause` is unchanged
without it). **Redact check** (`grep` for addresses, MACs, `ts.net`, links, 16-hex strings, emulator serials, disc
codes, game ids, SSIDs, keys and tokens, the stream's port numbers) over the record, the task, the four new test files,
`BindSoft.kt` and every added line of the diff: nothing; the only matches are code templates (`http://$host:…`).
Devices are named by class; the test names ("Phone", "Tablet", "Living room") are made up.

**Tests:** JVM `B351MenuFollowsOwnerTest` 8, `B352JoinOnceTest` 10 — three runs each, OK. The whole JVM suite: 625 / 625,
then once more on the final code (after the time marks and the `fail_fast` gate), **626 / 626**. Hub
`tests/b352_switch_fail_fast` 8, `tests/b353_ps2_boot_wait` 8 — three runs each, OK; each new hook mutated out fails its
suite (2 and 3; the anchor matched once, the file restored). Old suites that cover `switch.py` / `ps2_session.py`, once:
`b346_switch` 19, `client_contract` 5 (both run again after the switch status change: OK), `b332_cast` 31,
`art_systems` 120, `b101_h7_contest` 14, `b103_h7_minigame` 13, `b114_party_minigame_hang` 8, `b334_ps2_continue` 10,
`b336_move_join` 15, `b348_ps2_ready_check` 6, `b61_n64_hold` 14, `b63_ps1_multitap` 11, `b65_n64_continue` 7,
`b71_disc_swap` 21, `b72_small_readings` 25, `b74_disc_safe` 22, `b90_cheat_staged` 10, `b99_h7_live_read` 15,
`g6_screen1b` 12, `gamecube_session` 54, `import_usb` 40, `input_hold_rewind` 22 (2 skipped, as before),
`link_recovery` 16, `n64_session` 28, `players_session` 19, `ps2_session` 93, `relaunch_ports` 19 — all OK.

**Found and fixed while building (said here because it changes B352's shape):** the app answering a failed join
"failed" on a hub *without* the fail-fast line would close the move early, and the hub's 45-s bound would then never
tell the first device: worse than today. So the hub says `fail_fast: 1` in `cast.switch` only with its line, and the app
answers only then; on tonight's hub the bound gives the game back, as today.

**Not done:** B351's showing in the emulator against the live hub: a scripted second device needs a test pairing,
which this queue does not allow; left to `SWITCH_APP_PROOF_TASK.md` part one. B354's first packet / first picture:
the proof's app log was not kept, so start → ready is not split; the app now logs `switch mark` lines, and the task
keeps its log. Nothing in B354's list is built.

**Changed files:** `PrivyHub/app/src/main/java/MainActivity.kt`, `streaming/Cast.kt`, `streaming/NativeStreamActivity.kt`,
`streaming/RtpH264Receiver.kt`, `streaming/NativeAudioReceiver.kt`, `streaming/NativeControllerSender.kt`,
`streaming/BindSoft.kt` (new); tests `B351MenuFollowsOwnerTest.kt`, `B352JoinOnceTest.kt`;
`companion/switch.py`, `companion/ps2_session.py`; `tests/b352_switch_fail_fast/`, `tests/b353_ps2_boot_wait/`;
`docs/KNOWN_ISSUES.md` (four insertions only); the record, `handoffs/SWITCH_APP_PROOF_TASK.md`,
`handoffs/SESSION_B_STATUS.txt` (one line), `logs/b351_git_status.txt`, this file. Nothing adopted; nothing committed.
**Left outside the tree, not deleted:** `~/tmp_tests/b351_old_suites.txt` (the suites' results) and
`~/tmp_tests/b351_diff_added.txt` (the added lines the redact check read); the suites' own temp folders there.
