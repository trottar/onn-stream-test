MOVE ANYTHING PROOF 2: 11/18 checks as written (not met: (b) the switches and a watched move never ran; (d) the cut's error path not shown; (f) Play on, older builds, two movies and the game's owner not run; (i) B388 not run; (j) games' teardown not run; (k) the ordinary evening not run; THE END's B390 repeat not run); the guard: started, beaten at every step (it keeps no count; about 18 by my calls), ended by itself (the runner silent 10 min), changed nothing outside its teardown yes; recovery index touched by a switch or a move 0 times seen (no switch ran; the one move went unwatched); health beats in front 20/20 min, unattended 10/10; movie rows 8, read_gap in healthy play 0, the cut explained yes (the buffer covered it; no error to explain); movie ids in access rows 0, rows named by hash 10/10; movie moves: Play on not run, Move to 660 ms (hub picture), Switch here 2061 ms (was 3154; budget 3000; the emulator's), place within 451 ms (after, not before), give-backs at 2.5 s and 6.1 s, older builds refused not run (movie) / yes (game), two movies named not run, a game's owner untouched not run; STOP one press yes; fallback shown no; game switch: picture back without a fresh start not run (was 7/8); teardown: 0 closes read (no game on the emulator), FATAL or ANR 0; ordinary evening: not run; safe for the devices no; the companion's lines 27 → 27

---
memory_schema: 1
as_of: 2026-12-07
status: EVIDENCE — session A, handoffs/MOVE_ANYTHING_PROOF_TASK.md part one with queue DG's inserts, under _cowork_prompt.txt. The read line came at 02:53Z, inside the 01:45-05:30Z gate; I answered "send it later", the user answered "just do it", and I started at 03:00Z to stop at 03:45Z (memory: start anyway, keep the window). On HEAD d84c19d3 ("Queue DG: …", tree clean). The emulator and three scripted devices; nobody at a TV; no real device played or watched during the run. The checks ran 03:00-03:12:40Z. My session then went silent (a reply cut off mid-stream) until 03:23:22Z. **The guard ended the run by itself at 03:22:15Z** and did the whole teardown; I ran no check after it, only reads. Part two not run. Nothing kept. Nothing committed by session A.
---

Times are UTC. "The emulator's" times are its own and not the judgement (queue DC's word on its decoder). The movie is named by its hash (`030a34a3346d`), the devices by class and the names given them ("PrivyHub emulator test" (handheld), the scripted "Proof switch" (S1: `sw=1&mm=1`), "Proof older" (S2: neither), "Proof movie" (S3: `mm=1` only)).

## What happened to the run

- 03:00-03:03Z: before, your copies, the outside, the guard, the drop-in and restart, the build, the scripted devices.
- 03:03-03:05Z: B390. 03:06-03:12Z: a movie (healthy play, the 10-s cut), Move to, Switch here, STOP, both give-backs.
- 03:12:40Z: my reply was cut off mid-stream. No tool ran until 03:23:22Z. The emulator's movie (started by the second give-back's RESUME at 03:12:00Z) played on, untouched.
- **03:22:15Z: the guard fired ("the runner silent for 10 min")** and did the teardown: no game up; the emulator's movie sent its stop key; the emulator powered off; its adb server ended; every sink, poller, movie side and watcher ended; the pairings written back and read back equal; the drop-in moved off; daemon-reload. Then it waited for "a real device watching" (see the guard's finding) and **restarted the companion once at 03:25:25Z**, lines read back 27, same names.
- 03:23:22Z, before I read the guard's rows, my next command (a STOP to the emulator, a movie-move and a beat from scripted devices) ran against the ended run. The STOP restarted the emulator's adb server (the emulator was already off). The movie-move and beats got 401, because the pairings were already gone. I then stopped what that command had started: S2's movie side, S1's poller (a leftover from 03:12Z that the guard had missed, see below), and the adb server. From then on I only read.
- **Corrected 2026-12-07 (first written "the outside was fine throughout; the silence was my session, not the hub": that was wrong).** The hub's self-heal watcher (`logs/hub_selfheal.jsonl`) wrote that the router and name lookups stopped answering from 03:13:31Z, the relay was lost from 03:14:36Z, and the outside answered again at 03:25:16Z (10.7 min). The source starts of 5,037 and 5,033 ms at 03:11:25Z and 03:12:06Z (a name lookup's timeout) suggest it began by 03:11Z. My reply was cut off at 03:12:40Z because the hub had lost the outside; the outside came back 1-3 minutes after the guard ended the emulator. I read only the time server (34-min poll) and the relay's state after the fact. See `NETWORK_TRIGGER_2026-12-07.md`.

## The checks, one line each

1. **Met: before.** HEAD `d84c19d3` "Queue DG: …", `git status --short` empty. Units: only `privyhub-companion` and `privyhub-diag` active, the session-review timer waiting. **27** `PRIVYHUB_*` lines, none of INFLIGHT, SAVE_ASIDE, ONE_CALL, WARM, DEVICE_HEALTH, MOVIE_REPORT, ROWS_MORE, MOVIE_MOVE. Hub suites: `b388_df` 38, `b397_dg` 34, `b346_switch` 19, `b356_switch_inflight` 21, `b357_switch_fast` 12, `b359_switch_three_seconds` 29, `b365_switch_last_seconds` 23, `b372_tv_casts_and_stalls` 11, `client_contract` 5, all OK. JVM (`--rerun`): `B388JoinAsksTest` 8, `B391B395DiagMoveTest` 20, `B238BuildIdentityTest` 7, `B398B402MovieTest` 4, `B399B403B404Test` 14, 0 failures. Nobody playing (active and paused false). The last movie read by any real device was at 14:05Z on 12-06; by the emulator, 01:14Z.
2. **Met: your copies (prompt 1), before anything that could write a save** (03:00:21Z). The PS2 slot-8 file `9d1be8c0c5f1999930643c2f0b3e073b3dc61c9f39402080aa3165775c0cf28e` (8,379,209 bytes, 06:54:20Z), its `.backup` `83d546a99a700b176b58a562b7e0161729a5d528d22602b23c8053132af80389` (7,901,894 bytes, 06:53:29Z), and the two copies in `~/kept_for_user_2026-12-06/` the same: all four as the first run wrote them. The same again after the run (below).
3. **Met: the outside first** (03:00:37Z). `tailscale status --json`: Self has a relay, `Online` true. `timedatectl show-timesync`: the server answered at 02:34:07Z, 26.5 min before, inside the 34-min poll. Both answered.
4. **Met: the guard before the restart.** `proof_guard.py start --limit-min 38` (to end by itself before 03:45Z) at 03:01:15Z; it read no earlier rows that blocked it. `watch` started under `setsid`. Registered: the owner watcher, the emulator (serial and adb port), three sinks, three device names, two movie sides, four pollers, the file watcher (twice), logcat. **One wrong registration:** a `pid` row named "proof-dropin-written" with my own short-lived shell's pid (the drop-in was already given at `start`). The guard holds each pid's start time, and its teardown found it "already gone". Beats: the guard keeps only the last beat's time, not a count; I beat at every step, about 18 times from 03:01:15Z to 03:12:40Z, **and once more at 03:23:22Z, after it had fired** (the first word of my late command).
5. **Met: the drop-in.** `move-anything-proof.conf`, eight lines (the task's four and INFLIGHT, SAVE_ASIDE, ONE_CALL, WARM); daemon-reload; the gate read (nobody playing, the watcher up); **one restart at 03:01:50.736Z**; **35** lines (27 + the eight). `cast.switch` `{v:1, fail_fast:1, inflight:1, save_aside:1, one_call:1, warm:1}`; `cast.movie` `{"v": 1, "beat_s": 2.0}`; `diag` `{"device_health": 1, "movie_report": 1}`. Journal: no error lines.
6. **Met: the emulator's build.** The overlay library `8e45a2be…` = `AAR_PIN`. x86_64 test build of `d84c19d3`, `e0ad7d096e0fc607…`, 19,369,664 bytes, `lib/x86_64` only (`PrivyHub/app/build/move_anything_proof_2_d84c19d3/`, ignored), installed; the installed APK reads back the same hash. Headless, its own adb server (5039) and serial, never rooted. No `debug.privyhub.*` property set: all seven read empty at install, never set after. Its network was on except the one 10-s cut.
7. **Met: (a) B390, twice, at once.** Proof older held the game (its own launch, its polls never `sw=1`). The emulator's bar read "Playing on Proof older / SWITCH HERE". Pressed at 03:03:39.8Z and 03:04:00.0Z. Each time the words came at once: **"Proof older's PrivyHub needs updating before its game can be switched here. End the game there, or use Move to on Proof older."** with OK. Each gave one `switch_refused reason=holder_needs_update` row (03:03:41.927Z, 03:04:02.099Z) and one `move_left` row (`holder_name` Proof older, `old_stream_running` true). **No `switch_paused`, no `switch_kept`**; the game active, not paused, owned by Proof older throughout. Then Proof switch's own **Move to Proof older** (today's path, 03:04:31Z): `move_started` → `cast_picked` → `move_joined` → **`cast_done`** in 2.4 s from the row; ended Don't Save by Proof older.
   - **Seen again (the first run saw it once):** after the refusal's OK, the emulator's menu was blank under the words (no tiles) until REFRESH. This time no BACK was pressed first. Screenshot `blank_after_b390.png` (scratch).
8. **NOT MET: (b) B389 and B401.**
   - Hashes before (03:03:07Z) and after (03:24:25Z), 272 lines each: slots 1-3 of every game, their pictures, the index `68566319…`, the PS2 slot-8 file, its `.backup` and your copies are **the same**. The recovery index and the switch-save index were absent before and after.
   - Changed: **scratch only**, the SNES game's slot 0 `.state` and its `.png`. Proof older's moved game wrote them.
   - **Not shown:**
     - **No switch ran.** Step 4's five switches under SAVE_ASIDE, the failed pull and step 9's ten each way were all to come after the movie checks.
     - **The one move (B390's Move to, 03:04:33Z) was not watched.** My file watcher had died at its start: I left out its stop-file argument. Restarted at 03:04:58Z, it saw nothing until the guard ended it (only movies ran in that time). The hub's rows for that move have `"kept": true` and no `switch_kept` row. Whether it wrote and removed the recovery index for its few seconds is unread.
9. **Met: (c) B391 and B404.** In front, **one `device_health` beat a minute: 20 in 20 minutes** (03:03:13-03:22:13Z), never two inside 10 s (every gap 57-63 s), each with class, your name, `why=beat` and `screen` (menu or movie).
   - **Ten minutes of a movie with nobody touching the emulator: 10 of 10 beats** (03:13:16-03:22:13Z, the screen `movie`). This happened by accident: the movie a give-back's RESUME started at 03:12:00Z played on while my session was silent. **The guard stopped it, not the check** (03:22:15Z).
   - The grep of this run's beats for addresses, MACs, long hex ids, the emulator's addresses, the movie's name or path, and the network's name: **0 each**.
   - `cpu.app_pct_one_core` per beat is in the table below. `load_refused: true` on every beat (SELinux denies `/proc/loadavg`, as before).
10. **NOT MET: (d) B392 and B399.**
    - The movie (03:06:12Z, Start Over) wrote a row every 30 s from 03:07:13Z and a `final: true` row at each stop or move: 8 rows, 3 finals, each by `030a34a3346d`, the same id as its 19 `vod_range` rows. First picture 2,587 ms. Errors 0, stalls 0, fallback changes 0, dropped 0.
    - **`read_gap` rows in healthy play: 0** (about 3 minutes, not 5).
    - **THE 10-S CUT was made**: the emulator's wifi and data off at 03:07:18.145Z, on at 03:07:28.251Z. The overlay saw it: `net change kind=lost` at 03:07:18.275Z, then `available` at 03:07:28.288Z. **The player had more than 10 s buffered, so no read error, no retry, no reopen, no `read_gap` and no stall came.** The position kept moving (57.3 s → 86.3 s → 117.4 s, one row per 30 s).
    - **So the error with its cause, `retry_by: app` and a reopen behind a cut were not shown.**
    - **What these rows showed that the range rows did not:** the range rows have nothing at all for 03:06:15-03:09:41Z, because the long read was one open request that is written only when it closes. The movie rows show the play went on through the cut at its normal rate, with no stall.
    - Found: every movie row carries two `reopen_behind` reads at its start (8 MB, then about 1 GB behind). These are the player reading the file's index at its end and coming back. Like `read_gap` before B399, that is noise a bad night's reader must skip.
    - **Found: the two movies played from a give-back's RESUME wrote no movie rows at all.** One ran 03:11:20-03:11:45Z and was moved; the other ran 03:12:00-03:22:15Z, ten minutes with no row every 30 s and no final. The beats over the same minutes say `screen: movie`, and the app's log has `Playback state = READY`. So **a RESUME after a give-back is not reported (B392)**. Also, the hub's source start for those two RESUMEs took **5,037 ms and 5,033 ms**, against 282-284 ms for an ordinary start (the access rows' `ms=`).
11. **Met: (e) B393, B398 and B400.**
    - access: `"POST /plugins/games/movie-beat HTTP/1.1" 200 - ms=0`; `"POST /plugins/games/movie-switch HTTP/1.1" 200 - ms=14`
    - `overlay_peers` once a minute, 22 rows: `{"peers":[{"class":"handheld","user_name":"PrivyHub emulator test","path":"relayed"}],"unnamed_direct":0,"unnamed_relayed":2}`. No address; `direct` and `relayed` both seen, `gone` not seen.
    - `start_steps`: `{"kind":"warm","status_ms":5,"pause_ms":0,"start_ms":1018,"old_stream":false,"stop_ms":0,"prepare_ms":23,"spawn_ms":0,"check_ms":751,"session_io_ms":228}`
    - `move_left`: on both of B390's refusals (above).
    - **B398: the access rows of every movie call, 556 in all** (451 beats, 90 targets, 4 moves, 2 started, 1 switch; 10 of them 401s after the guard): **0** carry the hash, a source id, the file's name, a path or a query. Each is the action and ` ms=N` only. My scripted devices were changed (in scratch) to send the movie's fields in a form body, as the new app does, so this measures the hub and the app, not my script.
    - **Found:** the ordinary movie start `POST /sources/vod_file_<the movie's name>_<id>/start` still names the movie in the journal, 5 times in this run. It is not a movie-move call and is older than B398.
    - **B400: 10 of 10 `movie_move` rows carry the 12-hex hash `030a34a3346d`**, including (c)'s Switch here. None is `unknown`. (a)'s Play on did not run.
12. **NOT MET: (f) B394 and B402.** Run: (b), (c) and both (d). Not run: (a) Play on, (e) the older build for a movie, (f) two movies, (g) the game's owner. See the table.
    - **(b) Move to:** "Move to…" pressed, then the list "Proof movie / Proof switch / Cancel" (Proof older not listed), then Proof switch. The emulator stopped at once, and its bar read "Playing on Proof switch · SWITCH HERE". `movie_started` `pos_ms` 185,246 → `movie_picked` 169 ms (Proof switch's poll had it 22 ms after it was sent) → `movie_done` 660 ms (the script's start). **The place:** the emulator's final row (03:09:21.633Z, after the press) says 184,795 ms, so the pickup was **451 ms after it, not before** (within 1 s; the task wants "before"). The app's line: `movie move told_ms=28 kind=move ok=true`.
    - **(c) Switch here:** pressed at 03:09:40Z. Proof switch's next beat answered `moved` at 03:09:40.576Z. `movie_started` `pos_ms` 202,904 from a beat 30 ms old → `movie_done` `picture_ms` 2,272 (hub). **The app's stage line: `movie move stages told_ms=25 start_ms=158 picture_ms=2061 budget_ms=3000 within=true`** (first run 3,154, `within=false`). B402's bar is `start_ms` under 150: **158, just over**. Whether the answer carried the file's place: the hub's `pos_ms` is there, and the app opened in 158 ms. I did not read whether a start call went first.
    - **(d) Give-backs at once.** Proof switch picks up and never starts: `movie_given_back why=no_picture` at **6.08 s**, and the emulator said "Proof switch didn't start it. RESUME plays it here from where it was." with OK and RESUME. Proof switch never picks up (its poller stopped just before the press): `why=not_picked` at **2.52 s**, the same words. **Each RESUME played from its place**: given back at 238.7 s; at the next move, 25 s later, 260.9 s.
    - **Which of these the emulator can judge:** the hub's stages (told, picked, the give-backs' 2.5 s and 6 s, the words, the place's arithmetic). It cannot judge the start and the picture (its decoder), so 2,061 ms against the 3 s is the emulator's, not the judgement.
13. **Met: (g) B403.** During the switched-back movie, with Proof movie and Proof switch both targets, **STOP stopped it at once with no question**: the screen 0.6 s later read "Stopped" and the menu, with no dialog (`b403_after_stop.png`). **"Move to…" is its own button right of STOP**, reached with the arrows: from BACK, right ×4 gives REFRESH, SETTINGS, STOP, "Move to…", and a fifth right stays on it (`b403_moveto_focused.png`). It was shown only while a movie played: gone after STOP and in the menu. After the Switch here it read "Move to Proof movie" (one target named; Proof switch, which had just handed the movie back, was not offered). "With S1 gone from the menu, not shown" was not tried.
14. **Met as the prompt asks: (h) B395.** On the emulator's class (handheld) the fallback is on by default: every beat says `"fallback":{"on":true,"carrying":false}`, `in_use: in_app`, `changes: []`. **In healthy play: 0 fallback changes and no `read_stalled` ask** (the movie rows' `fallback_changes` empty). Also none across the cut. **A change of way could not be shown:** the emulator has no Tailscale app, and the cut never made the player wait. **Part two must:** on the tablet (fallback on by default) with the Tailscale app on, play a movie and cut its Wi-Fi for longer than its buffer (about 30 s). Then read the beat's `connection.changes` and the movie row's `fallback_changes` for `fallback_tailscale_app`, then `fallback_own` after 60 s steady, with times and whether the picture stalled.
15. **NOT MET: (i) B388.** No game switch ran.
16. **NOT MET: (j) THE TEARDOWN** (games not run). Movies: 3 stops and 3 moves away, plus the guard's stop key. In the emulator's whole log (53,728 lines): **FATAL 0, ANR 0, "was leaked" 0** (the SQLite line did not show), `Released by resource manager` 0. No game was shown on the emulator, so no stream screen closed. The codecs' release per movie stop was not read apart.
17. **NOT MET: (k) THE ORDINARY EVENING.** Neither pass ran. The one measure, the app's `PrivyHub-Watchdog` line, is below for the minutes that did run, with every line on and no pass 2 to set beside it.
18. **NOT MET: THE END as written.** The guard did it, not my own end: drop-in to `~/privyhub_dropins_off/move-anything-proof.conf.2026-12-07T032224Z`; daemon-reload; one restart at 03:25:25Z with nobody real playing or watching; **27** lines, the same names (read again by me: `cmp` equal with the list before). **Not run:** B390's repeat after the drop-in came out (the pairings were gone). See THE END.

## The guard (l)

| time (Z) | row |
|---|---|
| 03:01:15.062 | start: limit 38 min; the companion's lines before 27 |
| 03:01:17-03:12:03 | 19 registrations (one wrong, item 4); a 20th at 03:23:25 by my late command (S2's movie side) |
| 03:01:15-03:12:40 | beats at every step (no count kept; about 18) |
| 03:22:15.153 | **fired: the runner silent for 10 min** |
| 03:22:15.164 | no game up |
| 03:22:15.233 | the emulator's movie sent its stop key |
| 03:22:15.245 | the emulator asked to power off |
| 03:22:15.280 | the emulator's own adb server ended |
| 03:22:2x | sinks, movie sides, pollers and watchers ended (some "already gone") |
| 03:22:24.298 | the test pairings written back, read back equal |
| 03:22:24.303 | the drop-in moved off |
| 03:22:24.523 | daemon-reload |
| 03:22:24, 03:23:24, 03:24:24 | "a real device is watching: no restart; looking again in a minute" |
| 03:25:25.001 | one restart of the companion, nobody real playing or watching |
| 03:25:25.015 | lines read back 27 (before 27), the same names |
| 03:25:25.019 | the proof is ended |

- **It worked as B397 says**, and it changed nothing outside its own teardown.
- **Its findings:**
  1. **It counts the emulator's movie reads as a real device's.** It skips only loopback, and the emulator reaches the hub from the hub's own LAN address. So it held the restart 3 minutes after the emulator's last read. Harmless here; on a long proof it delays the restart.
  2. **It missed one leftover poller.** S1's poller, restarted at 03:12:03Z, was registered by a loose `pgrep | head -1` (my error) and kept polling with a dead token until I stopped it at 03:23:46Z.
  3. **A command of mine run after it fired restarted the emulator's adb server.** Nothing stops a runner from acting after the guard ends the run; `beat` exits 3 only when the guard is gone, and mine was still waiting to restart.

## B394, the moves (the emulator's; not the judgement)

| move | press (Z) | told | picked | start | picture | budget | place | give-back |
|---|---|---|---|---|---|---|---|---|
| (a) Play on | not run | | | | | | | |
| (b) Move to → Proof switch | 03:09:21.4 | 28 ms (app) | 169 ms | 300 ms (script) | 660 ms (hub) | 3000 | 185,246 vs the emulator's 184,795: 451 ms after | — |
| (c) Switch here ← Proof switch | 03:09:40.4 | 25 ms (app) | — | 158 ms (app) | 2,061 ms (app) / 2,272 ms (hub) | 3000: within | 202,904 from a beat 30 ms old | — |
| (d) picked, never started | 03:11:00.0 | 16 ms (app) | 147 ms | — | — | — | 238,680 | 6.08 s, RESUME from its place |
| (d) never picked | 03:11:45.9 | — | — | — | — | — | 260,943 | 2.52 s, RESUME from its place |
| (e), (f), (g) | not run | | | | | | | |

## The beats, every line on (B391/B404; the one measure `main_thread` is the same as the `PrivyHub-Watchdog` log line)

| beat (Z) | screen | >100 ms | >700 ms | >3 s | worst ms | frames drawn | skipped | app % one core |
|---|---|---|---|---|---|---|---|---|
| 03:03:13 | menu | 1 | 0 | 0 | 259 | 23 | 40 | None |
| 03:04:13 | menu | 0 | 0 | 0 | 44 | 7 | 5 | 5.3 |
| 03:05:13 | menu | 0 | 0 | 0 | 1 | 6 | 0 | 2.8 |
| 03:06:13 | movie | 2 | 0 | 0 | 187 | 41 | 52 | 4.7 |
| 03:07:13 | movie | 0 | 0 | 0 | 10 | 30 | 0 | 12.6 |
| 03:08:13 | movie | 0 | 0 | 0 | 14 | 30 | 0 | 11.9 |
| 03:09:13 | movie | 0 | 0 | 0 | 41 | 35 | 0 | 14.3 |
| 03:10:13 | menu | 1 | 0 | 0 | 249 | 2 | 16 | 5.5 |
| 03:11:13 | menu | 1 | 0 | 0 | 184 | 2 | 16 | 5.3 |
| 03:12:13 | movie | 3 | 0 | 0 | 224 | 209 | 118 | 16.1 |
| 03:13:16 | movie | 0 | 0 | 0 | 14 | 60 | 0 | 11.8 |
| 03:14:16 | movie | 0 | 0 | 0 | 12 | 60 | 0 | 11.5 |
| 03:15:16 | movie | 0 | 0 | 0 | 10 | 60 | 0 | 11.7 |
| 03:16:16 | movie | 0 | 0 | 0 | 17 | 60 | 0 | 11.7 |
| 03:17:16 | movie | 0 | 0 | 0 | 12 | 60 | 0 | 11 |
| 03:18:13 | movie | 0 | 0 | 0 | 17 | 60 | 0 | 11.4 |
| 03:19:13 | movie | 0 | 0 | 0 | 20 | 59 | 0 | 11.4 |
| 03:20:13 | movie | 0 | 0 | 0 | 17 | 60 | 0 | 10.9 |
| 03:21:13 | movie | 0 | 0 | 0 | 16 | 60 | 0 | 10.6 |
| 03:22:13 | movie | 0 | 0 | 0 | 16 | 60 | 0 | 11.2 |

The minutes with a hold over 100 ms (03:04, 03:07, 03:10-03:12Z: 1, 4, 5, 4, 3; worst 259 ms) are the minutes of the menu, a dialog, a move or a start. The ten untouched minutes have 0 (worst 10-20 ms). None over 700 ms. **This cannot say whether the new code slows the menu**: pass 2 never ran.

## Safe for the devices (m)

- **No, not yet.** An ordinary movie on the emulator played with every line on: no error, no stall, no fallback change, no crash, and the 10-s cut was absorbed. Moving a movie, switching it back, STOP and the give-backs all worked. But:
  - the ordinary game and the evening comparison never ran with this build;
  - a movie played after a give-back's RESUME is not reported, and its start took 5 s;
  - the blank menu after B390's words came back;
  - no switch or watched move showed the recovery index left alone.
- **Shown only by tests:** B401 (a move's kept save in the switch's own place); B399's waiting-only judgement on a real cut (the cut never made the player wait); B395's change of way and its return; B402's place sent without a start call (`start_ms` 158 is near, not under, 150); B388's join asks under this build; B404's "watchdog runs whatever device_health says" (pass 2 with `device_health=0` never ran); and every refusal of (e), (f) and (g).

## THE END

- **By the guard** (above): the drop-in out, daemon-reload, one restart at 03:25:25Z, 27 lines. Read by me after: 27, `cmp` equal with the names before; `cast.movie` and `diag` gone from the status.
- **B390 stays: not shown in this run** (the pairings were gone before I could re-pair). The first run showed it at 23:16Z on 12-06 under the same hub code.
- **The test pairing:** `paired_devices.json` `cmp` equal with my copy (`c6e0c10d…`), byte for byte.
- **Nothing left running:** no listener, poller, sink, movie side, watcher, guard watch or logcat (pgrep: none). The emulator: never rooted, powered off by the guard (no qemu process). Its adb server is stopped (port 5039 not listening). No `debug.privyhub.*` was ever set.
- **Saves:** no game was ended by anyone but its owner, and both were ended Don't Save (Proof older's two). No SAVE pressed. Slots 1-3, their pictures and the index have the same hash before and after. Slots 0 (the SNES game's, changed) and 9 are scratch. A recovery save was neither written nor removed as far as was watched (absent before and after; see check 8 for the unwatched move).
- **`e3_state --check`** (03:25:51Z): `ok` true, `apk` CONFIRMED, retroarch 0, encoder 0, PS1 files identical, the companion's MainPID serving 8765.
- **The tree:** HEAD `d84c19d3`. `git status --short`: only this record added. No source file edited; nothing reverted, stashed, reset, checked out or committed. No adb to a real device; no sudo, no nft; the Opal untouched; no second companion.
- **Left outside the tree, not deleted:**
  - `~/map2_scratch` (14 MB): the scripts (my scripted devices' movie calls changed to a form body), the scripted devices' dead keys and tokens, the emulator's log and screenshots, the guard's folder.
  - **The emulator's log names the movie** (the app's own `Opening media: …` debug line), and its screenshots show it.
  - `~/kept_for_user_2026-12-06` (your copy: keep it).
  - The build folder (ignored).

## What I would change

1. **Run the proof in two shorter sittings.** This one needs about 2 hours, and 45 minutes held only the hub-side and movie-move checks. Next time: part one (a) and (b) with the switches and a watched Move to; then (k) the ordinary evening alone; then (f)'s (a), (e), (f) and (g).
2. **B392: report a movie played from a give-back's RESUME**, and find why its hub start takes 5 s (5,033 and 5,037 ms against 282 ms).
3. **The blank menu after B390's OK** (twice now, once with no BACK pressed): the menu should come back on its own.
4. **The guard:** count only reads from addresses outside the proof's own (pass the emulator's address in). Make `beat` exit non-zero once it has fired, so a late runner stops by itself.
5. **The 10-s cut can't show B392's error path on a buffered player.** Either cut longer than the buffer (part two's tablet, about 30 s), or cut in the first seconds of a start.
6. **B398's sibling:** the ordinary `/sources/vod_file_<name>_<id>/start` still names the movie in the journal.
7. **`reopen_behind` at every start** (the file's index read) is noise like `read_gap` was; mark it as the start's own.
