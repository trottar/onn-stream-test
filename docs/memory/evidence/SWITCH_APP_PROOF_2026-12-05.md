SWITCH APP PROOF: 14/18 checks as written (not met: 1 a switch away on the menu, 3 the take-over on the menu, 5 RESUME on a stale bar, 10 a refused stream closing itself); the two new lines out, ready at the user's word (each met its own check: 14 and 15-16); the companion's lines 25 → 25 (27 during the proof)

---
memory_schema: 1
as_of: 2026-12-05
status: EVIDENCE — session A, handoffs/SWITCH_APP_PROOF_TASK.md part one (_cowork_prompt.txt; read line 08:04Z, 03:04 Eastern, on 9f687792; closed 08:50Z). The emulator and a scripted second device; nobody at a TV. Part two (the three devices) not run: it waits for the user's "ready". The user's message did not say "keep both": both proof lines taken out, ready to keep at the user's word. Nothing committed by session A
---

## The checks, one line each (seconds from the press unless said; the table below)

Step 2, case 10 again (the menu read by screenshots one second apart; no REFRESH used to read an owner):
1. **NOT MET — a switch away.** Away 1 (08:14:10Z, the script's Switch here, the emulator in its stream): the stream closed and the bar read "Playing on Proof script" / SWITCH HERE by 08:14:11.79Z, **1.52 s** after the hub told the emulator (`switch_started`), before the script's picture: met. Away 2 (08:21:35Z, the same): "Moved to Proof script" (status line and toast) by +0.73 s after the hub told it, but **the bar kept the owner's own bar (the game's preview, which resumes) until 08:21:39.85Z, 4.72 s after** — 1.28 s after the hub's owner word changed at the script's picture (`cast_done`). Screens: `shots/082135.862Z.png`, `082139.853Z.png`.
2. **Met — a switch back.** The emulator's bar SWITCH HERE: try 1 (08:14:38Z) joined once (`move_joined`) and lost its picture to the emulator's own decoder (`resume_no_picture`, as in queue CM; "Could not bring the game back. Code: resume_no_picture" with OK / RESUME); its stop was refused `stream_not_owner`, the game untouched; the hub's bound gave it back to the script at 45.0 s with RESUME; the app restarted once. Try 2 (08:16:39Z): one join, the game resumed on the emulator +8.87 s; backed out, its bar was its own (the preview, SAVE / LOAD / END), never "Playing on".
3. **NOT MET — the take-over by the script** ("Move it here": its launch of the same game with `take_over=1`, the emulator at its menu, 08:17:32.3Z): "Moved to Proof script" on the status line by +1.5 s, **the bar kept the owner's preview until 08:17:37.81Z, 5.5 s after the notice** (1.8 s after the script's game resumed). Screens `081716.816Z`-`081737.813Z`. The app logs nothing when it reads the owner; the hub's owner word changed at 08:17:33.8Z (the watcher's one-second read).
4. **Met — the game ended by the script** (stop, Don't Save; answered 08:21:48.98Z): the emulator's bar gone by 08:21:49.85Z, **0.87 s**.
5. **NOT MET — RESUME on a bar caught stale.** (This build has no "RESUME PLAYING" label: the owner's bar shows the game's preview, which resumes; so this and "the preview" are one control.) The script's Switch here at 08:18:35.09Z and the emulator's preview tapped +0.3 s: the app's owner read still said "here" (the hub keeps the first device as owner until the other's picture) and **a stream screen opened** (08:18:35.35Z); the hub **answered its `native-stream-start` 200** (08:18:37.89Z, not `stream_not_owner`) and the emulator even showed a picture at 08:18:39.25Z ("picked up after 2864 ms") until the script's own start at 08:18:43.93Z took the stream; then "Stabilizing game… Checking stability" (words, not black) **for 22 s**, "Could not bring the game back. Code: resume_no_picture" at 08:18:56.7Z, its stop refused `stream_not_owner`. The game untouched; the script's switch done at +9.96 s (its stream start waited to +8.84 s). Screen `shots/081839.148Z.png`, `081857.862Z.png`.
6. **Met — the dialog's RESUME** on the script's game (the resume_no_picture dialog of 5): "This game is playing on Proof script. Choose Switch here to play it on this device." with Cancel / Switch here; no stream screen.
7. **Met — the title** (the bar's game title, the script's game, 08:18:06Z): it switched — one `switch_started`, one `move_joined`, `cast_done` +8.64 s; no stream screen before the switch.
8. **Met — the game's page** (its "Resume" on the script's game, 08:21:05Z): it switched — one join, `cast_done` +6.99 s.
9. **Met, other words — the TV's Game Session line** (GAMES → Game Session, the script's game): "The hub is running a game on Proof script." with Leave it / **Move it here** (the take-over question, not "Switch here"); no stream screen; left.
10. **NOT MET — a refused stream start closes itself with words inside two seconds.** Not produced as written: in the whole run the hub never refused a stream start (`stream_not_owner` only ever on a stop). Seen instead, twice, a stream screen the hub no longer let own the game staying up: 22 s in 5; and **after the app's restart in round 1 of step 3 (08:24:05Z), its first poll (08:24:08.57Z) opened a stream screen on its own and joined the still-open switch a second time** (a second `move_joined` 08:24:08.859Z for the same switch, its start answered 200), then sat on "Game stream isn't ready" for over 1.5 min, its heartbeats and ready answered `not_owner` every 2 s, until backed out by hand (08:25:50Z). The game untouched (the script's, playing).

Step 3:
11. **Met — END → Switch here ten times** on the script's game: each "This game is playing on Proof script. Choose Switch here to play it on this device." with Cancel / Switch here; each **one** `switch_started`, **one** `move_joined`, one stream start in the app's log; no `FATAL` in the whole run, no press or join dropped. Rounds 1 and 9 lost the picture to the emulator's decoder (`resume_no_picture`; by the rows: one switch, one join, `cast_failed` at 45 s, the script told with RESUME and resumed); after each, the app restarted once (round 1: see 10; round 9, after the bound: "Companion unreachable", its calls timing out, no session setup for 40 s and after one REFRESH; restarted again, then fine).
12. **Met — the bar's SWITCH HERE and the game's page** once each (2 try 2; 8): one switch, one join, one stream start each.

Step 4 (the emulator's video port taken inside the emulator by `nc -u -l` from adb's shell, 08:33:5xZ to 08:38:0xZ):
13. **Met — tonight's hub** (before the drop-in; 08:34:22.2Z, the bar's SWITCH HERE): one join; "stream cannot start why=bind_video" at +2.93 s; **no crash**; the stream screen showed "The game couldn't start on this device because its connection was still in use. Choose it on the menu to try …" and closed, the menu back by +5.7 s; the hub: `cast_failed` **45.03 s** after `switch_started`; the script told "PrivyHub emulator test didn't start it. The game is paused here." with RESUME (08:35:08.61Z). The emulator's stop refused `stream_not_owner`; the game untouched.
14. **Met — with `PRIVYHUB_SWITCH_FAIL_FAST=1`** (08:37:48.2Z, the same press): bind failed 08:37:51.02Z, the hub `switch_join_failed` + `cast_failed` 08:37:51.169Z, **the script's "PrivyHub emulator test didn't start it. The game is paused here." with RESUME at 08:37:51.305Z: 0.14 s after the hub's row, about 0.3 s after the failed bind** (3.1 s from the press); the game paused and the script's, untouched; the script's RESUME (`move_resumed_here`) and the listener stopped (no `nc` left).

Step 5 (`PRIVYHUB_PS2_BOOT_WAIT=1`; a PS2 game with slot 1 and no other slot; Load Save → Slot 1 the first time, END → Don't Save):
15. **Met — quick start 1** (Launch 11 s after the end, Slot 1 +20 s): "PS2 pause: hotkey after the boot 0.3s (booted True; presses 1, pressed again 0)"; PCSX2's log "ELF Loading" 1.89 s → Pausing 1.97 s; no "PCSX2 was running: paused first"; "PS2 load: slot 1 … ok; picture ok 0.9s", `state_reply` confirmed, `session_started`; ended Don't Save. (The first start the same: ELF 2.46 s → Pausing 2.55 s, picture ok 0.9 s.)
16. **Met — quick start 2** (Launch 4 s after the end, Slot 1 +12 s): the same line, one press; ELF 1.90 s → Pausing 1.98 s; no "paused first"; picture ok 1.0 s; ended Don't Save.

The run:
17. **Met — saves.** Every game ended Don't Save by its owner (the switched SNES game twice by the script, the step-3/4 games by the script, the PS2 game three times on the emulator's END); no SAVE pressed. Slots 1-3, their pictures, the index: the same hashes before and after (209 lines). **Scratch, changed:** one SNES game's slot 0 and its picture (the hub's keep, last at 08:37:48Z). No recovery save left — but **one was left mid-run**: after 13 the script ended the paused game with Don't Save instead of RESUME, the hub's kept save stayed, and the emulator's next start asked "Recovery Save — The stream was lost at 03:34 and … was saved automatically" (resume / copy to slot 1-3 / Discard): Discard (no slot touched); the start then went on (08:37:17Z) and its own stream could not bind (the listener). After 14 the script pressed RESUME first, which drops it.
18. **Met — the close.** `app-proof.conf` out, daemon-reload, one restart with nobody playing, 25 lines; the test pairing removed (`cmp` equal); the listener gone; the emulator off and its adb server stopped.

## The table of seconds (from the press)
Sources: the press and the call — the app's `switch mark press` / `call_sent` (the emulator; its clock read as the hub's, -05:00) or the script's own stamp; the first device told — `switch_started` (the hub answers and notices in the same ms); the join — `move_joined`; the stream's start — the hub's access log, `native-stream-start` answered, from the joining device's port; the first picture — the app's "resume watch: picked up after …" line, else its "picture held 5000 ms" − 5 s, else "≤" the first heartbeat reporting output; the game resumed — `cast_done`. The script's stream is a null sink (it sends ready 1 s after its start). The app's `answer` mark equals the hub's `switch_started` within 0.1 s throughout.

| case | switch (hub, Z) | joins | press → call | → first device told | → join | → stream's start | → first picture | → game resumed |
|---|---|---|---|---|---|---|---|---|
| 2, switch away 1 (the script's Switch here; the emulator in its stream) | 08:14:10 | script | 0.00 | 1.06 | 2.38 | 3.42 | n/a (null stream) | 4.53 |
| 2, switch back try 1 (the emulator's bar SWITCH HERE) | 08:14:41 | emulator | 0.00 | 2.96 | 4.40 | 5.56 | no picture (the emulator's decoder) | cast_failed 47.99 |
| 2, switch back try 2 (the bar's SWITCH HERE) | 08:16:42 | emulator | 0.00 | 3.13 | 4.56 | 5.76 | ≤ 7.26 | 8.87 |
| 2, take-over by the script (Move it here; no switch row: `ownership_taken`) | 08:17:32 | script | 0.00 | 0.01 | 1.27 | 2.57 | n/a (null stream) | 3.69 |
| 2, way in: the bar's title (it switched) | 08:18:09 | emulator | 0.00 | 2.98 | 4.39 | 5.57 | ≤ 7.03 | 8.64 |
| 2, the race (the script's Switch here; the emulator's preview tapped +0.3 s) | 08:18:35 | script | 0.00 | 0.21 | 1.53 | 8.84 | n/a (null stream) | 9.96 |
| 2, way in: the game's page Resume (it switched) | 08:21:06 | emulator | 0.00 | 1.27 | 2.62 | 3.97 | ≤ 5.37 | 6.99 |
| 2, switch away 2 (the emulator in its stream) | 08:21:35 | script | 0.00 | 2.91 | 4.21 | 5.24 | n/a (null stream) | 6.34 |
| 3, the script takes it (round 1) | 08:23:14 | script | 0.00 | 1.01 | 2.34 | 3.37 | n/a (null stream) | 4.49 |
| 3, END → Switch here, round 1 | 08:23:27 | emulator | 0.00 | 1.22 | 2.72 | 3.88 | no picture (the emulator's decoder) | cast_failed 46.25 |
| 3, round 2 | 08:26:25 | emulator | 0.00 | 1.24 | 2.62 | 3.82 | 5.91 | 8.97 |
| 3, the script takes it | 08:26:45 | script | 0.00 | 1.04 | 2.42 | 3.45 | n/a (null stream) | 4.56 |
| 3, round 3 | 08:26:59 | emulator | 0.00 | 1.28 | 2.41 | 3.60 | ≤ 5.09 | 6.71 |
| 3, the script takes it | 08:27:15 | script | 0.00 | 0.90 | 2.12 | 3.16 | n/a (null stream) | 4.27 |
| 3, round 4 | 08:27:28 | emulator | 0.00 | 1.24 | 2.56 | 3.79 | ≤ 5.27 | 6.89 |
| 3, the script takes it | 08:27:44 | script | 0.00 | 1.08 | 2.45 | 3.49 | n/a (null stream) | 4.59 |
| 3, round 5 | 08:27:57 | emulator | 0.00 | 1.26 | 2.49 | 3.69 | ≤ 5.20 | 6.80 |
| 3, the script takes it | 08:28:16 | script | 0.00 | 1.08 | 2.36 | 3.39 | n/a (null stream) | 4.50 |
| 3, round 6 | 08:28:29 | emulator | 0.00 | 1.25 | 2.70 | 3.86 | 6.12 | 17.79 |
| 3, the script takes it | 08:29:05 | script | 0.00 | 0.97 | 2.26 | 3.30 | n/a (null stream) | 4.40 |
| 3, round 7 | 08:29:19 | emulator | 0.00 | 1.27 | 2.74 | 3.97 | 7.34 | 10.62 |
| 3, the script takes it | 08:29:39 | script | 0.00 | 2.77 | 4.00 | 5.04 | n/a (null stream) | 6.14 |
| 3, round 8 | 08:29:53 | emulator | 0.00 | 1.27 | 2.73 | 3.90 | 5.97 | 9.01 |
| 3, the script takes it | 08:30:12 | script | 0.00 | 1.19 | 2.37 | 3.41 | n/a (null stream) | 4.52 |
| 3, round 9 | 08:30:25 | emulator | 0.00 | 1.13 | 2.39 | 3.62 | no picture (the emulator's decoder) | cast_failed 46.19 |
| 3, round 10 | 08:33:09 | emulator | 0.00 | 3.17 | 4.44 | 5.68 | ≤ 7.17 | 9.81 |
| 4, the script takes it | 08:33:48 | script | 0.00 | 1.10 | 2.40 | 3.43 | n/a (null stream) | 4.54 |
| 4, the port taken, tonight's hub | 08:34:23 | emulator | 0.00 | 1.34 | 2.62 | 3.81 | none (the port taken) | cast_failed 46.37 |
| 4, the script takes it | 08:37:32 | script | 0.00 | 0.20 | 1.48 | 2.78 | n/a (null stream) | 3.88 |
| 4, the port taken, PRIVYHUB_SWITCH_FAIL_FAST=1 | 08:37:49 | emulator | 0.00 | 1.30 | 2.52 | 3.68 | none (the port taken) | switch_join_failed 2.95 |

- **The call** leaves the app 0-1 ms after the press. **The first device is told** in 0.9-1.3 s in 21 of 30; **2.8-3.2 s in 6** (the hub's pause, recovery save and stream stop under its lock, B354's case 4); 0.0-0.2 s in 3 (the take-over, told at its launch; and twice the game already paused).
- **The join** comes 1.1-1.5 s after the first device is told, every time (the separate launch call).
- **The stream's start** is answered 1.0-1.4 s after the join (once 7.3 s: the race of 5, two starts at once).
- **The emulator's first picture** came 1.4-3.4 s after its stream's start (where logged; "≤" rows are the heartbeat bound), and the game resumed 2.6-3.3 s after a logged picture (1.6 s after a heartbeat bound): the app's ready gate — **6.7-10.6 s press → game resumed** in 10 of 11 good joins (round 6: 17.8 s, a slow climb after a keyframe ask). 3 of 14 emulator joins with a free port lost the picture to the emulator's decoder.
- **The script** (resume = ready 1 s after its start): 3.7-4.6 s, 6.1-6.3 s when the hub's keep took 2.8-2.9 s, 10.0 s in the race.

## Before
- Read line 08:04Z (03:04 Eastern), outside 02:15-05:30Z and 15:05-16:50Z; the 90 minutes to 09:34Z; nothing near 03:45Z or 16:37Z.
- **The phone was playing** at the first status read (08:05:09Z: `active` true, owner "PrivyHub Phone"; it had started games at 07:59, 08:02 and 08:04:39Z) and stopped at 08:05:20Z. Asked the user before any change; the user: "Start now, devices idle". Nobody played after: the run's own watcher (the hub's owner word once a second, an alarm on any owner but the two test devices) never raised; read again before both restarts and every game start.
- Only `privyhub-companion` and `privyhub-diag` active (the `privyhub-session-review` timer installed and waiting). **25** companion `PRIVYHUB_*` lines (names read only; `PRIVYHUB_SWITCH`, `PRIVYHUB_STALL_STALE`, `PRIVYHUB_PS2_READY_CHECK`, `PRIVYHUB_CAST` among them); `PRIVYHUB_SWITCH_FAIL_FAST` and `PRIVYHUB_PS2_BOOT_WAIT` in no drop-in (25 drop-ins).
- `git status --short` empty. HEAD `9f687792` (the stopped attempt's record on `8524b1dc`), which holds queue CY's work (`PrivyHub/app/src/main/java/streaming/BindSoft.kt`, `tests/b352_switch_fail_fast`, `tests/b353_ps2_boot_wait` tracked).
- `tests/b346_switch` 19 OK, `b352_switch_fail_fast` 8 OK, `b353_ps2_boot_wait` 8 OK, `b348_ps2_ready_check` 6 OK; JVM (in a clean worktree of HEAD) `B346SwitchTest` 7, `B351MenuFollowsOwnerTest` 8, `B352JoinOnceTest` 10, all OK. The status's `cast` carried `switch: {v: 1}`.
- **The ways back** written first (scratch `ways_back.txt`): `app-proof.conf` → `~/privyhub_dropins_off/app-proof.conf.2026-12-05b`, daemon-reload, one restart, 25 lines; `paired_devices.json` from the copy; the listener killed; the emulator off.
- **The build:** overlay library `8e45a2be…` = `AAR_PIN`; built in a clean detached worktree of HEAD (`local.properties` copied in; `git status --porcelain` empty before and after; removed and pruned): x86_64 test build `9f687792` / 422, `5534ee7f…`, 19,288,456 bytes (`PrivyHub/app/build/switch_app_proof_9f687792/`, git-ignored); installed on the emulator over its test copy, read back `5534ee7f…`.
- **Slots:** 209 lines hashed (every slot file the index names, the states folder, the index; no recovery index). Against the stopped attempt's 07:59Z hashes, one SNES game's slot 1, its two states-folder files and the index had changed — the phone's own play between 07:59 and 08:05Z; this run's "before" is 08:06Z. `paired_devices.json` copied (`c6e0c10d…`, the same as the stopped attempt's copy).

## Set-up
- The emulator: headless, its own adb server (5039) and serial, its network on throughout; on 08:09:53Z; its log kept with `logcat` to scratch from the install on (16 `switch mark press` lines, no `FATAL`).
- "Proof script" paired (signed setup, its media host declared, a local null sink bound on its port), polled with `sw=1` as a handheld every 0.25 s; set up again after the proof's restart (its token was gone). The emulator's app kept its pairing "PrivyHub emulator test" (handheld) and set up a fresh session by itself after each hub restart.
- After the first app restart the menu's list was empty until a REFRESH (as at the app's first start); one REFRESH loaded it at 08:19:5xZ, the bar already showing the right owner. Another after the proof's restart (no game) and one after round 9's restart (to reconnect). None was used to read an owner change.

## The proof drop-in
`app-proof.conf`: exactly `[Service]`, `Environment=PRIVYHUB_SWITCH_FAIL_FAST=1`, `Environment=PRIVYHUB_PS2_BOOT_WAIT=1`, written after 13 and after the script ended its game; daemon-reload; one restart **08:35:30Z**, nobody playing: **27** lines (25 + the two), `status` `cast.switch` carries `fail_fast: 1`, the new process owns the port; the journal from then to the close (4,562 lines, read with the zone): no error, exception or traceback; none from 08:05Z to the restart either.

## The two new lines — out, ready at the user's word
- **`PRIVYHUB_SWITCH_FAIL_FAST=1` — its check met (14):** the first device told with RESUME 0.14 s after the hub's row (about 0.3 s after the failed bind), the game untouched.
- **`PRIVYHUB_PS2_BOOT_WAIT=1` — its check met both times (15, 16):** the pause pressed after PCSX2's boot line, one press, no "paused first" at the load, each load confirmed by picture.
- Not kept: the user's message did not say "keep both". No count moved, no CURRENT.md row, no KNOWN_ISSUES insertion.

## The close
- **08:47:13Z:** the script's poller stopped; `paired_devices.json` written back from the copy (`cmp` equal) before the restart; nobody playing; `app-proof.conf` → `~/privyhub_dropins_off/app-proof.conf.2026-12-05b`; daemon-reload; **one** restart. After: **25** lines, the same names as before, 25 drop-ins, no proof drop-in, `cast.switch` `{v: 1}` (no `fail_fast`), the new process owns the port, no error in the journal; the pairing file equal again after the restart and after the emulator was off; the script's setup refused, `unknown-device`.
- **The taken-port listener** killed 08:38:0xZ (no `nc` left in the emulator). **The emulator** off 08:48Z (a clean power-off), its adb server (5039) stopped; the hub's other adb server untouched.
- **Saves:** see 17. **`e3_state --check`** (08:47:5xZ): `ok` true, `apk` CONFIRMED, preflight `ok` true, environ 25, no game, retroarch 0, encoder 0, the TV box on its own connection (not read over adb).
- No adb to a real device; nothing installed on one; no device APK built; no sudo, no nft; the Opal untouched; no second companion; no source file edited.
- Left outside the tree, not deleted: the scratch folder `~/sa_switch_app_1205b` (the scripts, the dead key and token of the test pairing, the emulator's log, 658 screenshots that show titles, the table's inputs, the build and JVM logs; 303 MB); the stopped attempt's `~/sa_switch_app_1205`.

## The stopped attempt before this one (07:56-07:59Z, on 8524b1dc)
Ended before step 2 at the preflight's own rule: the phone started a game at 07:59:09.7Z while the emulator was being set up. Nothing was put in or kept; the test pairing written back (`cmp` equal); the emulator off. Its build was `8524b1dc` / 421 (`fbe7f381…`); this run rebuilt from `9f687792` (the app's sources the same).

## What I would change
1. **The bar after a move away** (1, 3): draw "Playing on <name>" / SWITCH HERE on the "moved" notice itself — the status line already changes at once — instead of waiting for the hub's owner word, which changes only at the other device's picture; or have the hub's status say the game is moving away (so the read is "not here").
2. **The hub during an open switch** (5): refuse the first device's `native-stream-start` (`stream_not_owner`) once its switch away has started; it answered 200 and streamed to it for about 6 s.
3. **A stream screen answered `not_owner`** (5, 10): close it with words at the first refused heartbeat or ready, not after a 15-s no-picture watch (22 s) or never (1.5 min and more).
4. **A restarted app and an open switch** (10): its first poll joined the switch it had already joined; the one-join guard lives only in the app's memory. The hub could refuse a second join of the same request (one `move_joined` per switch), or the app could ignore a switch's own move pickup it did not press for.
5. **Don't Save after a failed switch** (17): the hub's kept save should go when the first device ends the paused game, not surface at the next start as "The stream was lost … saved automatically".
6. **The task:** say which control "RESUME PLAYING" is now (the bar's preview), define the take-over (I used the same game's "Move it here"; a different game's take-over saves the normal way), and how to make the hub refuse a start (10 could not be produced as written). The Game Session line asks "Move it here", not "Switch here": the same choice in other words.
7. **The seconds** (the table): the save under the lock (2.8-3.2 s in 7 of 30) and the separate join call (1.2-1.5 s every time) are still the biggest hub-side costs; the emulator's 2.6-3.3 s gate after the first picture is the biggest app-side one (B354's items 1-3). The emulator's decoder lost 3 of 14 pictures; part two's real devices are the measure.
