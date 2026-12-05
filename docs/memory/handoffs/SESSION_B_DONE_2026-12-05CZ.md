# SESSION B — done, 2026-12-05 CZ (QUEUE_2026-12-05CZ: B356-B358)

**Read line:** 09:07:55Z (outside 01:30-05:30Z). **Closed 09:29Z.** Limit 150 minutes (to 11:37:55Z), not needed.
**Record:** `evidence/B356_SWITCH_INFLIGHT_AND_FAST_2026-12-05.md` (ten lines first). The proof's task:
`handoffs/SWITCH_FAST_PROOF_TASK.md` (written, not run).

**The marks** (minutes from 09:07:55Z): first edit about minute 4 (15 allowed); B356 built with its tests about minute 9
(60 allowed); B357 about minute 11 (125 allowed); B358 and the paperwork after. None missed.

**Checked first:** only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer. **Twenty-five**
`PRIVYHUB_*` lines, read (`PRIVYHUB_CAST`, `PRIVYHUB_SWITCH`, `PRIVYHUB_STALL_STALE`, `PRIVYHUB_PS2_READY_CHECK` among
them; neither waiting line). The companion started 03:47:14 Eastern (08:47:14Z). `git status --short` clean (the prompt
files are not listed). Nobody playing: no emulator process, nothing streaming. `git log` since `ac6df7cd` read (the
other chat's G6-ARM64 / PHONE1 / PHONE2 / G6-BUILD commits up to `51e2125c`, queues CT-CZ, the proofs); nothing undone.
**At the close:** the same companion process and start time (no restart), 25 lines, 25 drop-ins, the same three units,
nobody playing, no emulator process.

**Rules kept:** no config, flag or drop-in of the live hub changed; no unit restarted; no adb to any real device;
nothing installed; no device APK built (JVM compile and tests only); no sudo, no nft; the Opal untouched; no pairing made
or removed; no second companion; the emulator not started (each item's showing needs a scripted second device under a
test pairing, which this queue does not allow). The three new lines (`PRIVYHUB_SWITCH_INFLIGHT`,
`PRIVYHUB_SWITCH_SAVE_ASIDE`, `PRIVYHUB_SWITCH_ONE_CALL`) are in no drop-in. Absent, the hub is tonight's: `switch.py`'s
answers and status are unchanged without them, and `games.py`'s extra callables and the cast dict are read only under
them. The kept and waiting lines' code is unchanged. **Redact check** (`grep` for addresses, MACs, `ts.net`, links,
16-hex strings, emulator serials, disc codes, SSIDs, keys and tokens, game paths, the stream's and the companion's
port numbers) over the record, the task, the three new test files and every added line of the diff (447 lines):
nothing, apart from the app's own `http://$host:…` templates. Devices are named by class; the test names ("Phone",
"Tablet") and the game ("g-one") are made up.

**Tests:** hub `tests/b356_switch_inflight` 21 and `tests/b357_switch_fast` 12, three runs each, OK. Each of the six new
hooks mutated out fails its suite: the in-flight gate 5, the moving word 2, the pickup mark 1, the save beside 5, the
one call 4, the ready's wait 4. Each anchor matched once; the files restored and compared with copies. JVM
`B356SwitchInFlightTest` 8, three runs (two with `--rerun`), OK. **The whole JVM suite:** 633/634 at first. The failure
was `B238BuildIdentityTest.debugPropertyListMatchesTheSource`: the new `debug.privyhub.join_gate` was missing from
`BuildIdentity.DEBUG_PROPERTIES`. Added, then **634 / 634**. Old suites that cover `switch.py` / `games.py`, once:
`b346_switch` 19, `b352_switch_fail_fast` 8, `client_contract` 5, `b332_cast` 31, `art_systems` 120,
`b101_h7_contest` 14, `b103_h7_minigame` 13, `b114_party_minigame_hang` 8, `b334_ps2_continue` 10, `b336_move_join`
15, `b348_ps2_ready_check` 6, `b353_ps2_boot_wait` 8, `b61_n64_hold` 14, `b63_ps1_multitap` 11, `b65_n64_continue` 7,
`b71_disc_swap` 21, `b72_small_readings` 25, `b74_disc_safe` 22, `b90_cheat_staged` 10, `b99_h7_live_read` 15,
`g6_screen1b` 12, `gamecube_session` 54, `import_usb` 40, `input_hold_rewind` 22 (2 skipped, as before),
`link_recovery` 16, `n64_session` 28, `players_session` 19, `ps2_session` 93, `relaunch_ports` 19 — all OK.

**Found while building (said here because it changes B357's numbers):** the second device's `native-stream-start`
reads the emulator's status, which waits for the emulator's lock, and the kept save holds that lock. So the save
beside the switch frees the first device's notice, the polls and the join, but not the stream start. Freeing that is a
change to the start path, behind its own line; not made.

**Not done:** each item shown in the emulator against the live hub (as above; left to the task's part one). B357.4 is
said, not measured: the proof's app log does not split the start from the first picture, and the twenty switches in
the task do.

**Changed files:** `companion/switch.py`, `companion/plugins/games.py`; `PrivyHub/app/src/main/java/MainActivity.kt`,
`streaming/Cast.kt`, `streaming/NativeStreamActivity.kt`, `streaming/BuildIdentity.kt`; tests
`tests/b356_switch_inflight/`, `tests/b357_switch_fast/`, `app/src/test/java/streaming/B356SwitchInFlightTest.kt`;
`docs/KNOWN_ISSUES.md` (two insertions only), the record, `handoffs/SWITCH_FAST_PROOF_TASK.md`,
`handoffs/SESSION_B_STATUS.txt` (one line), `logs/b356_git_status.txt`, this file. Nothing adopted; nothing committed.
**Left outside the tree, not deleted:** in `~/tmp_tests/`, `b356_old_suites.txt` (the suites' results),
`b356_jvm_full.txt` (the whole JVM run's log), `b356_diff_added.txt` (the added lines the redact check read), and the
copies taken before the mutations and the KNOWN_ISSUES insertion (`b356_switch.py.bak`, `b356_games.py.bak`,
`b356_known_issues.bak`); the suites' own temp folders there.
