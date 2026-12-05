---
memory_schema: 1
as_of: 2026-12-04
status: EVIDENCE — session A, CAST_PROOF_TASK.md part two, second try, with the user at the TV (_cowork_prompt.txt; read line 23:57:25Z, closed 00:40Z on 12-05). The emulator check met; the gate met; tries 1-3 each as said. At the user's word: the TV box KEEPS da340162 / 413 (the pin moved) and PLAY ON TV AND MOVE STAY ON (CAST_ON: cast.conf, 22 lines, the counts moved). Nothing committed by session A
---

# CAST SITTING 2 — Play on TV and Move at the TV (2026-12-04, second try)

CAST PROOF: part one 11/12 cases as written (failed: 7, met again 3/3); part two the picture up, Play on TV "It started a fresh game", the move there "Loaded game transfered successfully" and back "Yep came went over"; the flag kept (as `cast.conf`), the build kept.

1. **The emulator check (B340), met: listed 9.6 s after its launch.** The flag in (one restart 23:57:52Z, nobody playing: 22 lines, `status` carries `cast`, no journal error, the new process owns the port); "Proof script" paired 23:58:03Z. The emulator (headless, its own adb server and serial, its network on throughout) on x86_64 `ae779189…` (read back), `cast_take_games` and `overlay_own_connection` stored true. Closed and opened fresh: START 23:58:40.20Z, shown +757 ms. App log: the first status read failed at once (42.68Z, its connection not up); the app's own connection ready 44.36Z (relayed); the connection-up status read's first try timed out at 49.38Z (5 s, during the identity setup), **its retry 350 ms later set up the session (49.75Z) and the first poll went at 49.78Z**; read listed as "PrivyHub emulator test" (handheld) at 23:58:50Z, not at 23:58:49Z. So the start that listed it: **the connection coming up** (B340). Its screen "Connected: PrivyHub". No force-stop after the launch. Emulator off 23:59:13Z, its adb server stopped; the target gone from the list.
2. **The TV box's build:** the user switched the Tailscale app on ("Connected"); reached through it alone (the one online Android peer that is the TV box's Tailscale app, address held in a variable only); a TV (leanback), `armeabi-v7a,armeabi`. Before: one path `cb1500bc…`, 6b7a1d66 / 389, every `debug.privyhub.*` (6) empty, `overlay_own_connection` true (no `cast_take_games` stored: a TV's default, on). 00:02:05Z `adb install -r` armeabi-v7a `768e26bb…`: "Success" (9 s). Read back: one path `768e26bb…`, `da340162` / 413, every `debug.privyhub.*` empty, `overlay_own_connection` true, `files/overlay/` kept. adb disconnected.
3. **The menu's line:** the user switched the Tailscale app off and opened PrivyHub: "PrivyHub" (their word, as expected). The TV box's Tailscale app peer offline, its app's own node online (00:11:25Z). Read before the gate, not part of it: the test pairing's `cast-targets` (any class) empty at six reads 00:11:25-00:11:36Z.
4. **The gate, met:** the user started a game on the TV box with its controller: "Started" (their word for the picture). The hub: a PS2 game loaded from slot 1 (`ps2_start_wait`, `state_reply` ok slot 1 at 00:13:06.8Z: a LOAD, no save written), `session_started` 00:13:19.6Z, active and unpaused, owned by the TV box.
5. **The TV box listed:** the user ended the game with END → Don't Save (`session_end_bye`, `state_save_skipped`; active false) and left PrivyHub on its menu ("Done"). The test pairing's `cast-targets?class=tv` listed **"PrivyHub client" (tv)** at the first read, 00:14:48Z, and at every read for 10 s. (Before the game, after the fresh open of item 3, it had not been listed.)
6. **Try 1, Play on TV from the phone — went as said.** The phone's game page had Play on TV in Close's place (the user: "Yes"). Pressed: the user, "It started a fresh game". The hub's rows: `cast` pending (handheld → tv) 00:21:04.70Z, picked 00:21:04.88Z (0.18 s), `launch_ports` 00:21:12.73Z, `cast` started 00:21:12.95Z (8.2 s after the pickup, after the 5-s cancel window), `session_started` 00:21:17.27Z; active, unpaused, owned by the TV box. (The "Starting … — sent from" line was not in the user's words; not asked.)
7. **Try 2, Move to TV from the tablet — went as said.** The user: "Loaded game transfered successfully". The hub's rows: the tablet's game (a PS2 game, slot 1 loaded: a LOAD) `session_started` 00:25:24.9Z; its stream closed at the END (`session_end_bye`, `state_save_skipped` 00:25:33Z, the game kept); `cast` move pending (`move_started`, kept) and picked (`cast_picked`) 00:25:37.34Z, handheld → tv; `move_joined` 00:25:38.67Z (the TV box's launch joined the kept game); `session_started` and `cast_done` 00:25:46.68Z; active, unpaused, owned by the TV box; no recovery index after.
8. **Try 3, Move back to the tablet — went as said.** The tablet's "Let other devices start games here" switched on, PrivyHub on its menu (the user: "There"); the test pairing then listed "PrivyHub Tablet" (handheld) at every read 00:26:55-00:27:01Z. On the TV box: END → "Move to PrivyHub Tablet" (the left button, one press left of Don't Save, counted from the dialog's code). The user: "Yep came went over". The hub's rows: the TV box's stream closed at the END (`session_end_bye`, `state_save_skipped` 00:28:02Z, the game kept); `cast` move pending (`move_started`, kept) 00:28:09.29Z, tv → handheld; picked 00:28:09.52Z; `move_joined` 00:28:10.87Z; `session_started` and `cast_done` 00:28:16.83Z; active, unpaused, owned by the tablet; no recovery index after.
9. **The two answers.** (a) "Should the TV box keep this build?" — the user: "Yes worked really nice from that quick yest". **Kept:** the pin moved to `768e26bb…` / `da340162` in its three places (`tools/e1_suite.py` `EXPECT_APK` and `EXPECT_APK_VERSION`, `tools/c3_l4_nft_night.py` `ADOPTED_APK_SHA256`, `tools/test_c3_l4_nft_night.py`), each with its note; `e1_suite --self-test` OK, `test_c3_l4_nft_night` 33 OK, `test_e1_remote` 21 OK (00:30Z; the suites left 11 temp folders in this sitting's scratch, outside the tree, not deleted). The way back stays `~/onn_living_work/prev_6b7a1d66_app-debug.apk` (`cb1500bc…`). (b) "Should Play on TV and Move stay switched on?" — the user: "Yes". Done as `handoffs/CAST_ON_TASK.md` (below): `cast-proof.conf` out and `cast.conf` in, ONE restart 00:35:57Z (the user told first: "Okay"), 22 lines; every count moved once.
10. **The close (00:39:51Z):** the companion's lines **21 before** (the 21 adopted) → 22 during the proof (+ `cast-proof.conf`) → **22 after** (the 21 adopted + `PRIVYHUB_CAST=1` from `cast.conf`, the cast kept). The test pairing removed (`paired_devices.json` written back from the copy, `cmp` equal; its setup refused after, `unknown-device`). Every game of the sitting ended Don't Save (four games: the gate's, try 1's, and the one game moved in tries 2-3); no SAVE pressed; the 205 slot lines (every slot 1-3 file, the states folder with slot 0, the index) the same hashes before and after; no recovery index. `e3_state --check`: **`ok` true**, `apk` **CONFIRMED** (the app's own report, `768e26bb…` = the new pin), preflight `ok` true, environ 22, no game, `onn_own_connection` true. The Opal not touched. No adb to the phone or the tablet, nothing installed on them.

## Before (23:57Z)
- 23:57:25Z, outside 02:50-05:30Z. `git status --short` empty; HEAD `b938db2d` (sitting 1's record and this prompt), which
  holds B340 (`ff6245c3`; `B340MenuListenerTest.kt` tracked). `git diff da340162 HEAD -- PrivyHub/` empty.
- Only `privyhub-companion`, `privyhub-diag` and `privyhub-session-review.timer` active. **21** companion `PRIVYHUB_*` lines,
  21 drop-ins, no `PRIVYHUB_CAST`. Nobody playing (`active` false, `paused` false). No recovery index.
- `e3_state --check` before (23:57:36Z): `ok` false, `apk` MISMATCH (the app's newest report is ac6df7cd's), preflight `ok` true.
- The library `8e45a2be…` = `AAR_PIN`. Sitting 1's builds used again (each hash read back the same):
  `PrivyHub/app/build/cast_sitting_da340162/` x86_64 `ae779189…` 19,267,272 bytes, armeabi-v7a `768e26bb…` 18,942,381 bytes,
  both `da340162` / 413.
- Slots: 205 lines hashed into scratch. `paired_devices.json` copied to scratch before any pairing (`c6e0c10d…`).

## 0. The ways back (written before any change, 23:58Z)
- **The TV box's build:** 6b7a1d66 / 389, `~/onn_living_work/prev_6b7a1d66_app-debug.apk`, sha256
  `cb1500bcfa8e51314ac75f0fa33b8ec09240c8dc0d5c1a8286b22f14b4b55bd8`, 18,871,541 bytes (read 23:57Z). Back = the Tailscale app
  on (the user's hand), `adb install -r -d` it over the new build; read back one path, `cb1500bc…`, 6b7a1d66 / 389, every
  `debug.privyhub.*` empty, the stored setting on; the Tailscale app off (the user's hand). Never an uninstall.
- **The proof's drop-in** (`cast-proof.conf`): moved out, `daemon-reload`, one restart with nobody playing; 21 lines read back,
  no `cast` in `status`, no journal error.
- **The test pairing "Proof script":** `paired_devices.json` written back from the scratch copy, `cmp` equal.

## CAST ON (handoffs/CAST_ON_TASK.md, at the user's "Yes", 00:31Z)
PLAY ON TV AND MOVE, AT THE USER'S WORD: PRIVYHUB_CAST=1 — a paired phone or tablet can start a game on a TV that has PrivyHub open, a running game can be moved between two paired devices, a second device asking for a game while another plays is asked take it over or leave it, and a PS2 game's start waits for its emulator; absent, all of it is off and the hub is as before.
- **Before (00:33Z):** the tree: this record and the pin's three files (this sitting's own); outside 03:45-05:30Z; nobody
  playing (`active`, `paused` false); only `privyhub-companion`, `privyhub-diag` and the session-review timer active.
  Lines **22** with the proof's `cast-proof.conf`, **21** without it (the 21 adopted lines; `PRIVYHUB_CAST` in no kept
  drop-in). `tests/b332_cast` 31 OK, `tests/b334_ps2_continue` 10 OK, `tests/b336_move_join` 15 OK. The proof's records:
  `CAST_PROOF_2026-12-04.md` 11/12, `CAST_PROOF_AGAIN_2026-12-04.md` 3/3, and this sitting's three tries, each as said.
- **The way back (written first):** `cast.conf` moved to `~/privyhub_dropins_off/cast.conf.<date>`, `daemon-reload`, one
  restart with nobody playing; then every count below put back (each edit reversed, the diff read back empty for those files).
- **The counts before the change (each +1 after):** `tools/e1_suite.py` `ADOPTED` 21 names; `tools/party_add_game.py`
  `BARS` `flag_lines_found` 21, `flag_lines_task` 23; `range(21)` in the six made-up folders (`tests/b157_add_game/test_b157.py`,
  `tests/b157_add_game/b157_scenario.py`, `tests/b162_solo_safe/b162_scenario.py`, `tests/b178_score_kind/b178_scenario.py`,
  `tests/b214_variants/test_b214.py`, `tests/b171_more_saves/test_b171.py`); `tests/b157_add_game/test_b157.py` the folder with
  the two flags 23, the folder without 21, its pair check (23, 21); `docs/memory/CURRENT.md` "TWENTY-ONE lines" (rows 1-21; rows
  22-23 history).
- **On (00:35:57Z):** nobody playing (read twice); `cast-proof.conf` moved to
  `~/privyhub_dropins_off/cast-proof.conf.2026-12-05-sitting2` and `cast.conf` (`[Service]`, `Environment=PRIVYHUB_CAST=1`)
  in, in one change; daemon-reload; **one** restart. After: **22** lines (21 + 1), no `cast-proof.conf`, 22 drop-ins, `status`
  carries `cast`, no error, exception or traceback in the journal, the new process owns the port.
- **The counts after:** `tools/e1_suite.py` `CAST = "PRIVYHUB_CAST=1"` with its words, in `ADOPTED` (22 names);
  `tools/party_add_game.py` `flag_lines_found` 22 ("the twenty-two adopted lines"), `flag_lines_task` 24; `range(22)` in the
  six made-up folders; `tests/b157_add_game/test_b157.py` 24 / 22 and its pair check (24, 22); `docs/memory/CURRENT.md` row 24
  (`PRIVYHUB_CAST=1`, `cast.conf`) and "TWENTY-TWO lines" in the heading and the table's line; the words "twenty-one" moved in
  `tools/e3_state.py`, `tools/e1_remote.py`, `tools/test_e1_remote.py` and the two made-up folders' comments.
- **Suites once each (00:37-00:39Z):** `e1_suite --self-test` OK; `tools/test_e1_remote.py` 21 OK; `tests/diag_check` 4 OK;
  `tests/trip_check` 8 OK; `tests/b157_add_game` 17 OK (1 skipped); `tests/client_contract` 5 OK; `tests/b332_cast` 31 OK;
  `tests/b334_ps2_continue` 10 OK; `tests/b336_move_join` 15 OK. `grep` for `range(21)`, "twenty-one adopted" and `, 21)` in
  `tools` and `tests`: nothing left. (The suites run with TMPDIR in this sitting's scratch left 11 + 11 temp folders there,
  outside the tree, not deleted.)
- **Devices with a build that knows casts:** the TV box `da340162` / 413 armeabi-v7a `768e26bb…` (this sitting); the phone and
  the tablet `ff6245c3` / 412 arm64-v8a `50440982…` (G6-BUILD, installed by the user's other chat; the phone showed Play on TV
  and the tablet Move to TV, so both have it); the emulator `da340162` / 413 x86_64 `ae779189…` (test only).
- One KNOWN_ISSUES insertion (2026-12-05, CAST ON). Nothing committed.
- Not changed: `docs/memory/CURRENT.md`'s lines naming the TV box's build (they still name older builds; they were already behind
  6b7a1d66 before this sitting) — left for Cowork.
