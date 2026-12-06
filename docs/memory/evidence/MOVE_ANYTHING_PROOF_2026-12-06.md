MOVE ANYTHING PROOF: 10/16 checks as written (not met: B392's 10-s cut not run; B394 (b), (d), (e), (f), (g) not run; the ordinary evening's menu comparison not judgeable (the two measures disagree); a recovery index written and removed by the task's own Move to (5.1 s, none before or after); the emulator not powered off cleanly (the hub restarted under it at 23:08:57Z); the 120-minute limit passed (a 2 h 20 min pause of this session, then the hub's restart)); older-build pull refused 2/2 at once (and once more after the drop-in came out); recovery save and my copy unchanged yes; health beats 11 in 11 minutes in front (35 in the run), naming nothing yes; movie rows 287, the cut explained no (not run); movie moves: Play on 422 ms (the script's start), Move to not run, Switch here 3394 ms on the hub / 3154 ms the app's own (budget 3000; the emulator's), place within 500 ms (before), give-backs not run, older builds refused for a movie not run; fallback shown no; game switch: fresh starts 1/8 (was 5/16), picture back after the ask median 0.79 s (was 1.00 s); teardown: 12 closes on a notice of 15 stream screens, FATAL or ANR 0 from the app; ordinary evening: movie errors 0, menu stalls with the new code 6 against 0 without (not the same measure: not a judgement); safe for the devices no; the companion's lines 27 → 27

---
memory_schema: 1
as_of: 2026-12-06
status: EVIDENCE — session A, handoffs/MOVE_ANYTHING_PROOF_TASK.md part one under _cowork_prompt.txt (read line 19:49:07Z, 14:49 Eastern; outside both closed windows). On HEAD 979190d9 (queue DF committed, tree clean). The emulator and three scripted devices; nobody at a TV; no real device played or watched during the run. The checks ran 19:49-20:50Z. This session was then paused (no tool ran) from about 20:52Z to 23:11Z; the emulator played on through it, and the whole hub restarted at 23:08:57Z (not by this session). The checks still open were not run; THE END ran 23:12-23:20Z, after the 120-minute limit (21:49Z). Part two not run. Nothing kept: the proof drop-in out. Nothing committed by session A.
---

Times are UTC. "The emulator's" times are its own and not the judgement (queue DC's word on its decoder). The movie is named by its hash (`030a34a3346d`), the devices by class and the names given them ("PrivyHub emulator test", the scripted "Proof switch" (S1: `sw=1&mm=1`), "Proof older" (S2: neither), "Proof movie" (S3: `mm=1` only)).

## What happened to the run

- **19:49-20:50Z:** before; my copy; the drop-in; both evening passes; B390; ten switches each way; two give-backs; the PS2 switch; B394 (a) and (c).
- **About 20:52Z:** while I was pressing the emulator's stop button for B394 (b), this session stopped being run (no tool call happened) until 23:11Z. The emulator kept the movie playing all that time (its movie record runs 20:50:22-23:08:28Z).
- **23:08:57Z:** the hub itself restarted (boot -1 ends 18:08:57 Eastern; boot 0 starts 18:09:41). That ended the emulator, every scripted device, the watcher, the logcat capture. I did not restart it (no sudo, no reboot was run); the system journal that would say why needs sudo. The companion came back at 23:09:41Z **with the proof drop-in still in place** (35 lines) until THE END's restart at 23:15:37Z. Nobody played in between (games status; no game row; the old watcher was gone, so movies in 23:09-23:12Z are read from the rows only: no movie row).
- When I saw the clock (23:11:57Z), the limit had passed: I ran no more checks and went to THE END.

## The checks, one line each

1. **Met: before.** Read line 19:49:07Z. Units: only `privyhub-companion` and `privyhub-diag` active, the session-review timer waiting. **27** `PRIVYHUB_*` lines (names in scratch), 27 drop-ins, none of INFLIGHT, SAVE_ASIDE, ONE_CALL, WARM, DEVICE_HEALTH, MOVIE_REPORT, ROWS_MORE, MOVIE_MOVE. HEAD `979190d9` "Queue DF: …", `git status --short` empty. Hub suites: `b388_df` 38, `b346_switch` 19, `b356_switch_inflight` 21, `b357_switch_fast` 12, `b359_switch_three_seconds` 29, `b365_switch_last_seconds` 23, `b372_tv_casts_and_stalls` 11, `client_contract` 5, all OK. JVM (`--rerun`): `B388JoinAsksTest` 8, `B391B395DiagMoveTest` 20, `B238BuildIdentityTest` 7, 0 failures. Nobody playing; the last movie request 16:26Z. The owner watcher (games and movies from any address but the emulator's) from 19:51:50Z, before the restart; it never raised.
2. **Met: your copy (prompt 1), before anything that could write a save.** `~/kept_for_user_2026-12-06/` (19:50:03Z, `cp -p`): the PS2 slot-8 file (written 06:54:20Z, 8,379,209 bytes) `9d1be8c0c5f1999930643c2f0b3e073b3dc61c9f39402080aa3165775c0cf28e` and its `.backup` (06:53:29Z, 7,901,894 bytes) `83d546a99a700b176b58a562b7e0161729a5d528d22602b23c8053132af80389`; each copy the same hash as its original. Same again at the end.
3. **Met: the drop-in.** `move-anything-proof.conf`, eight lines (the task's four and INFLIGHT, SAVE_ASIDE, ONE_CALL, WARM); daemon-reload; one restart **19:52:02.762Z**, nobody playing; **35** lines (27 + the eight). `cast.switch` `{v:1, fail_fast:1, inflight:1, save_aside:1, one_call:1, warm:1}`; `cast.movie` `{"v": 1, "beat_s": 2.0}`; `diag` (in `/status`) `{"device_health": 1, "movie_report": 1}`. Journal: no error.
4. **Met: the emulator's build.** The overlay library `8e45a2be…` = `AAR_PIN`. x86_64 test build `979190d9` / 430, `2f58a3af…`, 19,359,548 bytes, `lib/x86_64` only (`PrivyHub/app/build/move_anything_proof_979190d9/`, ignored), installed and read back the same. Its dex carries the six new properties and `movie move stages`. Headless, its own adb server and serial, never rooted, its network on (the cut never made). No `debug.privyhub.*` set except pass 2's four (below), cleared and read back empty.
5. **Met: B390, twice.** Proof older held the game (its own launch, its polls never `sw=1`). The emulator's bar read "Playing on Proof older / SWITCH HERE"; pressed at 20:34:48Z and 20:35:08Z: at once the words **"Proof older's PrivyHub needs updating before its game can be switched here. End the game there, or use Move to on Proof older."** with OK; each a `switch_refused reason=holder_needs_update` row and a `move_left` row (`holder_name` Proof older, `old_stream_running` true); **no `switch_paused`, no kept save**; the game active, not paused, owned by Proof older throughout. Then Proof switch's own **Move to Proof older** (20:35:37Z): `move_started` → `cast_picked` → `move_joined` → **`cast_done`** in 5.5 s; ended Don't Save by Proof older. **After the drop-in came out** (23:16:06Z) the same pull from Proof switch: refused in 0.02 s with the same words, a `switch_refused` row, the game still playing; ended Don't Save by its owner. B390 stays.
   - Seen once after the second refusal: the emulator's menu was blank under the words (no tiles) until REFRESH. My script had pressed BACK on that menu just before, so I can't tie it to the refusal.
6. **Met in its own parts (B389).** 23 switches under SAVE_ASIDE (20 rounds, two failed pulls, the PS2): every `switch_kept` ok (166-788 ms); every one wrote the switch's own `<state>.switch` and `privyhub_switch_save.json` and the done, the RESUME or the Don't Save dropped both (file watcher, 0.1 s: e.g. 20:39:29.594Z written, 20:39:30.510Z gone). **The recovery index was never written by a switch.** The failed pull (20:44:31Z): `cast_failed` at 45 s, "Proof switch didn't start it. The game is paused here." with RESUME; RESUME played (picture moving) and dropped the switch's file. The second failed switch (20:45:55Z): ended Don't Save by the emulator; the file dropped. **The PS2 game once** (a PS2 game with no save of yours, not the 06:54Z game): its switch save went to the scratch **slot 9** (a new file, 20:47:41Z) with its `.switch` copy, dropped at the done; **slot 8 untouched**. Ended Don't Save by the emulator.
   - **Not as the prompt wrote it:** the task's own Move to in check 5 (a move, today's path) wrote `privyhub_recovery_save.json` at 20:35:38.268Z and removed it at its done, 20:35:43.376Z. There was none before and none after; nothing of yours was replaced (your 06:54Z save has no index since proof 6). Counted as not met: "no recovery save written or removed by this run".
7. **Met: B391, the beat** (the emulator in front, pass 1, 19:55-20:05Z: menu, a movie, a game): **one `device_health` row a minute**, 11 in 11 minutes; in the whole run 35 rows, **never two inside 10 s** (smallest gap 60.0 s); each with class, the user's name, `why=beat`, `screen` (menu / movie / game). The movie records carry the same block. **Grep of `logs/device_health.jsonl`:** addresses 0, MACs 0, long hex ids 0, paired device ids 0, naming keys 0, titles 0, the network's or the devices' names 0. `cpu.app_pct_one_core` per beat in the table below (the emulator's: 2.9-55.2 %; never on the first beat after an app start).
   - Not shown: the game report's block (not read). Found: while the long movie played unattended after 20:51Z, beats came 14-35 minutes apart, not once a minute; not tied to a cause (the emulator's screen may have slept).
8. **NOT MET: B392.** Met in part. The first movie (19:55:55-20:01:10Z): **a row every 30 s and one `final: true`**, 11 rows, by hash `030a34a3346d`, the same as its `vod_range` rows. First picture 1,937 ms, errors 0, re-buffers 0. **The 10-s cut was never made** (the run stopped first), so `read_timeout`, `retry_by: app` and `reopen_behind` on a cut are not shown. The long movie (20:50:22-23:08:28Z) gave 276 rows every 30 s and **no final row** (the hub's restart). One unreadable line at the file's end, from the restart.
9. **Met: B393, the rows** (one example each, scrubbed):
   - access: `"POST /plugins/games/cast-poll?class=tv&menu=1&takes=1&mm=1 HTTP/1.1" 200 - ms=0`
   - `overlay_peers` once a minute (201 rows): `{"peers":[{"class":"handheld","user_name":"PrivyHub emulator test","path":"direct"}],"unnamed_direct":0,"unnamed_relayed":2}`. No address; `relayed` seen only in the unnamed counts; `gone` not seen.
   - `start_steps` (each start): `{"kind":"warm","status_ms":6,"pause_ms":268,"start_ms":1016,"old_stream":false,"stop_ms":0,"prepare_ms":22,"spawn_ms":0,"check_ms":752,"session_io_ms":229}`
   - `move_left`: on each of 3's refusals (above), and on the two failed pulls.
10. **NOT MET: B394, the movie moves** (see the table). **(a) Play on, met:** the emulator's long-press offered "Play on Proof movie" and "Play on Proof switch" (not Proof older) → `movie_started` → Proof switch's poll `movie_pickup` at pos 0, picked 89 ms → `movie-started` → `movie_done` 422 ms. **(c) Switch here, met:** the menu line "Playing on Proof switch · SWITCH HERE" pressed → Proof switch's next beat answered `moved` (0.20 s later) → the emulator started at 27,530 ms, **0.50 s before** Proof switch's place at the press (its last beat 26,217 ms, 1,813 ms old) → `movie_done` 3,394 ms; logcat `movie move stages told_ms=20 start_ms=485 picture_ms=3154 budget_ms=3000 within=false`. **(b) Move to, (d) the give-backs, (e) older builds, (f) two movies, (g) never the game's owner: not run.** Found: every row of these two moves says `movie: "unknown"`: the long-press's Play on sends no hash, and the switched movie inherited it.
11. **Met: B388** (the emulator's warm joins in step 9, the failed pulls' set-ups and the PS2): 11 asks on 8 stalled joins, every one `decoder_may_give_way=true`, quiet 508-597 ms. **The second ask came 0.84, 1.11 and 0.90 s after the first** (proof 6: 0.34-0.75 s, `-1`); no ask while a rebuilt decoder was under 300 ms. **Picture back with no fresh start 7 of 8** (proof 6: 11 of 16), median **0.79 s** after the first ask (proof 6: 1.00 s); **one fresh start, 1.22 s after the last ask** (≥ 1.0 s; proof 6 had 0.47 and 0.99). `Released by resource manager`: **1** (20:39:45.713Z, inside an ask's rebuilds; proof 6: 5). 13 rebuilds, `codecs_alive=1` at all, spacing ≥ 0.336 s.
12. **Met: step 9, ten switches each way** (20:39-20:44Z): `told_ms` 0 in all 23 `switch_started`; `switch_one_call` ok, `pads=reaimed` 23/23; `warm_start warm=true` 21/21; `warm_floor` ok 21/21; `cast_done` 21; given back 2 (`cast_failed`, the failed pulls). Switch started → done: the emulator's joins median 2.60 s (1.61-4.97); Proof switch's 1.25 s (1.24-6.27; two slow: its own stream start).
13. **NOT MET: the ordinary evening (prompt 6).** The play was met, and the menu comparison cannot be judged.
    - **Pass 1, every line on** (19:55-20:05Z):
      - a movie started from its tile played 5 min 12 s: first picture 1.94 s, errors 0, re-buffers 0, no retry;
      - STOP asked "Move to… / Cancel / Stop" (new: one more press), and Stop stopped it;
      - a game started the ordinary way played 2 min and ended Don't Save;
      - the menu was used before, between and after.
    - **Pass 2, the four properties 0:**
      - 20:07-20:12Z: the movie played 5 min; STOP stopped it at once with no question (today's). The game was never started: my script's two Backs left PrivyHub.
      - Pass 2b (20:20-20:34Z): the same again, this time with `log.looper.<uid>.main.slow=100` and `debug.choreographer.skipwarning=1`. The movie ran 5 min, Stop, the menu; the script fell out again after the movie. The game part (2 min, Don't Save) was done by hand at 20:31-20:33Z in the same app process.
    - **The measures:**
      - Pass 1's beats: over-100-ms holds 6 in 11 minutes (worst 394 ms); none over 700 ms or 3 s.
      - Pass 2b's log: holds over 100 ms 0; one skipped-frame line (38 frames).
      - `skipwarning` does not reach an app (Android reads it once at boot), so only skips of 30 frames or more were logged. The system's frame counters (`gfxinfo`) read 0 frames every minute on this emulator.
      - **In the same minutes with everything on (20:35-20:50Z), the beats count 1-2 holds over 100 ms in five minutes while the log shows none.** The two measures disagree, so this run cannot say whether the new code slows the menu.
14. **Met: THE TEARDOWN** (games): 15 stream screens shown, 12 closed on a notice (`switch close on notice: handed to the menu` and `no transition` 12 each), the rest by END or Back. The app's gate line `clean start: waiting` 0 times (every codec released before the next start). **FATAL 0 and ANR 0 from the app**; the one FATAL in the log is the screen reader's own (`uiautomator`, 20:38:11Z). **"leaked" 1 from the app:** `SQLiteConnection … privyhub_tv.db was leaked` at 20:30:42Z. Movies: three stops and one switch-away; no error, crash or leak line around them. The codecs' release per movie stop was not read apart.
15. **NOT MET as the prompt wrote it: saves** (only check 6's move).
    - Every game ended Don't Save by its owner; no SAVE pressed.
    - **Slots 1-3 of every game, the index (`68566319…`), the states folders: the same hashes before and after** (271 → 272 lines).
    - Changed, scratch only: the SNES game's slot 0 and its picture (the switches' captures), and the PS2 game's new slot 9.
    - The recovery index absent before and after; the switch-save index absent before and after.
    - The PS2 slot-8 file, its `.backup` and my two copies are unchanged.
16. **NOT MET: THE END** (the emulator ended by the hub's restart, not powered off; the limit passed). See THE END.

## The ordinary evening, side by side (prompt 6)

Pass 1, every line on (the app's own beats; the app's log had 0 skipped-frame lines, 0 Davey):

| min | beat | screen | >100 ms | >700 ms | >3 s | worst ms | skipped | slow frames | app % one core |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 19:55:37 | menu | 1 | 0 | 0 | 108 | 16 | 3 | 5.7 |
| 2 | 19:56:37 | movie | 0 | 0 | 0 | 5 | 0 | 0 | 14.4 |
| 3 | 19:57:38 | movie | 0 | 0 | 0 | 3 | 0 | 0 | 13.7 |
| 4 | 19:58:38 | movie | 0 | 0 | 0 | 5 | 0 | 0 | 14.4 |
| 5 | 19:59:38 | movie | 0 | 0 | 0 | 4 | 0 | 0 | 12.8 |
| 6 | 20:00:39 | movie | 0 | 0 | 0 | 11 | 0 | 0 | 12.6 |
| 7 | 20:01:39 | menu | 1 | 0 | 0 | 321 | 20 | 1 | 3.9 |
| 8 | 20:02:39 | game | 2 | 0 | 0 | 218 | 77 | 19 | 20.3 |
| 9 | 20:03:39 | game | 0 | 0 | 0 | 18 | 3 | 3 | 55.2 |
| 10 | 20:04:39 | menu | 2 | 0 | 0 | 394 | 10 | 2 | 16.8 |
| 11 | 20:05:40 | menu | 0 | 0 | 0 | 28 | 6 | 3 | 6.2 |

Pass 2b, the four properties 0 (the app's own log: `Slow dispatch` > 100 ms on its main thread; Choreographer skips ≥ 30 frames):

| min | stretch | main held > 100 / > 700 / > 3000 ms | skipped-frame lines / frames |
|---|---|---|---|
| 1-7 | 20:20:48-20:26:48 menu, movie (5 min), Stop | 0 / 0 / 0 each minute | 0 / 0 |
| 1-3 | 20:29:50-20:32:50 menu, game | 0 / 0 / 0 | 0 / 0 |
| 4 | 20:32:50-20:33:50 game, END, Don't Save | 0 / 0 / 0 | 1 / 38 |
| 5 | 20:33:50-20:34:20 menu | 0 / 0 / 0 | 0 / 0 |

The calibration that voids the comparison (20:35-20:50Z, every line on, both measures running): beats' over-100-ms counts 1, 1, 1, 2, 1, 2 in six minutes; the log's `Slow dispatch` > 100 ms: 0 in every minute.

## B394, the moves (the emulator's; not the judgement)

| move | press (Z) | told | picked | start | picture | budget | place |
|---|---|---|---|---|---|---|---|
| (a) Play on → Proof switch | 20:49:23.515 | 0 ms | 89 ms | 300 ms (the script's own wait) | 422 ms (`movie_done`) | 3000 | pos 0 (a play) |
| (c) Switch here ← Proof switch | 20:49:51.970 | 20 ms (app) | — | 485 ms (app) | 3154 ms (app) / 3394 ms (hub) | 3000: over | 27,530 ms against 28,030 at the press: 500 ms before |
| (b), (d), (e), (f), (g) | not run | | | | | | |

Which the emulator can judge: the hub's stages (told, picked, the give-backs' bounds, the refusals' words, the place's arithmetic). It cannot judge the start and the picture (its decoder), so the 3 s is part two's.

## Found outside the checks

1. **The movie's name in the companion's journal every 2 s.** Each `movie-beat` access row carries `src=<the catalog source id>`, and that id contains the movie's file name (seen in the journal at 23:08:57Z). B394's doc says the source is held in memory only; the access log keeps it. A privacy break for the hub's logs while any movie plays with MOVIE_MOVE on.
2. **B395 probes during ordinary play.** The app's fallback asked for the Tailscale app 3 times while the stop dialog was open (pass 1) and **5 times during 2 h 18 min of untouched, healthy play** (`to: no_fallback, why: read_stalled`). The emulator has no Tailscale app, so nothing changed. On the TV box with the Tailscale app on, each probe would answer and **move a healthy movie onto the Tailscale app**, then back after 60 s steady. Likely cause: the player stops reading while its buffer is full (15-36 s gaps, logged as `read_gap`), and that reads as a stalled read.
3. **`read_gap` is noisy:** 15 in 5 minutes of a healthy movie, 32 in 2 h. These are the buffer full, not trouble. A bad night's record would have to be read past them.
4. **The first beat after each app start has no `cpu.app_pct_one_core`** (`load_refused: true` on every beat: the app cannot read `/proc/loadavg`; SELinux denies it).
5. **STOP on a movie now asks "Move to… / Cancel / Stop"** whenever another device can take it: one more press for an ordinary stop.

## THE END

- **The drop-in out:**
  - 23:12:36.972Z `move-anything-proof.conf` moved to `~/privyhub_dropins_off/move-anything-proof.conf.2026-12-06`; daemon-reload.
  - **One restart at 23:15:37.786Z**, after 180 s with nobody playing and no movie (read just before; a new watcher from 23:12:34Z).
  - **27** lines, the same names as before; `cast.switch` `{v:1, fail_fast:1}`; no `cast.movie`, no `diag`.
- **B390 stays:** check 5's last part (23:16Z). Proof older's poller was started again, it held a game it launched, and Proof switch's pull was refused at once with the words. That game was ended Don't Save by Proof older.
- **The test pairing:** `paired_devices.json` written back from the copy; `cmp` equal (`c6e0c10d…`); Proof switch's setup now refused `unknown-device`.
- **Nothing left running:** no listener, no poller, sink, watcher or mdev (the restart had ended them; the restarted ones were stopped).
- **The emulator:**
  - never rooted;
  - **ended by the hub's restart, not by a clean power-off**;
  - its adb server, started again by my look at 23:11Z, is stopped (port not listening).
- **The four properties and the two log settings:** gone with the emulator's restart in any case; the four were read back empty at 20:34Z.
- **`e3_state --check`** (23:17Z): `ok` true, `apk` CONFIRMED, preflight ok, retroarch 0, encoder 0, PS1 files identical, the companion's MainPID serving 8765.
- **The tree:** HEAD `979190d9`. `git status --short`: ` M _cowork_prompt.txt` (your prompt file, rewritten during the run, not by me) and this record. No source file edited; nothing reverted, stashed, reset, checked out or committed. No adb to a real device; no sudo, no nft; the Opal untouched; no second companion.
- **Left outside the tree, not deleted:**
  - `~/map1_scratch`: the scripts, the scripted devices' dead keys and tokens, the emulator's log and frames (both show a title), the tables' inputs. I replaced the game's title with `<the game>` in my own text outputs; the emulator's log and frames still show titles.
  - `~/kept_for_user_2026-12-06` (your copy: keep it).
  - The build folder (ignored).

## What I would change (for session B)

1. **B394's beat must not put the source id in a URL** the access log keeps. Send it in a body, or log the action without the query.
2. **B395: a read paused by a full buffer is not trouble.** Judge a stall only while the player is waiting for data (buffering), not while it has 15-30 s buffered. Until then, `conn_fallback` should not go on the TV box.
3. **`read_gap`:** write it only when the player is buffering. Also send the hash on a long-press Play on, so `movie_move` rows are not `unknown`.
4. **The ordinary evening:** compare like with like. Either the watchdog runs with `device_health=0` and only its upload stops, or both passes are read by one outside measure. On this emulator, `gfxinfo` and `skipwarning` give nothing.
5. **The task:** say that a move (today's path) writes the recovery index for its few seconds. Then "no recovery save written or removed" can be met: Move to under SAVE_ASIDE should use the switch's own place too.
