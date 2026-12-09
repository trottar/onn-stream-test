1. **Moves: 1. A normal game's Switch here, from the phone to the TV box. No movie reached the hub:** there is no movie start, movie move, movie report or Restart/Stop row. The only movie-side rows are the menu's tile reads at 00:45-00:46Z. No Move to and no Play on. **1 of 1 inside 3,000 ms: 2,507 ms.** Its slowest stage was the TV box's stream start to its "ready", about 1,510 ms (5,170 in MOVE_SITTING_2).
2. **Places and saves:** the game resumed only after its kept save. All 197 save hashes are the same as the "before" list. The recovery save is the old one, unchanged, and no switch save is left.
3. **Row menu:** the phone used the row on the TV box's game for a Load and an End without a save, and both acted on the TV box. The Load took 1,644 ms to play again. The End was acknowledged in 821 ms and ended in 2,283 ms; the TV box was back on its menu at 2,415 ms. No new recovery save. Not in the rows: a Save from a row, an End with a save, and any movie Restart or Stop.
4. **Refusals and give-backs: none.** No `not_owner` either (there were 6 in MOVE_SITTING_2).
5. **Stalls:** the phone sent 3 stall signals at the moment of the move (21 and 8 last time). The TV box had 1 stall (ended) and 25 overflow drops, almost all in its first 9 s. The phone's later game had 0. No reconnect and no lost surface.
6. **Connections:** in the game, every device used its own in-app connection, direct. The phone opened relayed and was direct 10 s later. The TV box was on its own connection, not the Tailscale app. **Hub link:** 0 missed seconds in the sitting and the day; the relay read down for 2 minutes at 00:26-00:27Z, before the sitting, with nothing playing.
7. **The TV box:** a health beat every 60 s, with no gap over 90 s in the sitting. Its idle menu used **11.8-12.4% of one core** (the thread pool about 5.3%, `overlay_gate` about 4.5%), with 0 stream threads left. One 987-ms main-thread block came in the minute of the End.
8. **Bugs, most serious first:** (a) the movie half of the check is not in the hub's rows at all; (b) the TV box's idle menu still uses about 12% of one core; (c) the TV box's 987-ms main-thread block; (d) a 10.0-s slowest tap on the tablet and 4.9 s on the phone, while the hub answered them fast; (e) the TV box's first 9 s after the switch dropped frames; (f) the phone had 5 stream threads alive on its menu 7 s after its game moved; (g) a warm hold lived on 45 s after the phone's END.
9. **The nine lines' checks:** `PRIVYHUB_SWITCH_INFLIGHT` met · `PRIVYHUB_SWITCH_SAVE_ASIDE` met · `PRIVYHUB_SWITCH_ONE_CALL` met · `PRIVYHUB_SWITCH_WARM` met · `PRIVYHUB_DEVICE_HEALTH` **not met** (TV box about 12% of one core; the check is under 1%) · `PRIVYHUB_MOVIE_REPORT` not exercised · `PRIVYHUB_ROWS_MORE` met (`move_left` not exercised) · `PRIVYHUB_MOVIE_MOVE` not exercised · `PRIVYHUB_START_LOCAL` not exercised.
10. A read only, and nothing was changed: no drop-in, restart or line; no adb, emulator or sudo. Session A, read line 00:45:13Z on 12-09, done by about 00:56Z, inside the 45-minute limit (01:30Z).

---
memory_schema: 1
as_of: 2026-12-09
status: EVIDENCE — the read of the user's final check before the trip (MOVE_ON_TASK §3 and §4), session A. Read only. Nothing committed.
---

# The third move sitting's read (2026-12-09)

All times are Z on 12-09. The sources are the hub's own files only: `logs/games/native_stream_recovery.log`,
`logs/device_health.jsonl`, `logs/movie_sessions.jsonl`, `logs/vod_range.jsonl`,
`logs/games/decoder_sessions_index.jsonl` and the three game reports it indexes, `logs/link_watch.jsonl`,
`logs/overlay_peers.jsonl`, the companion's journal since the restart (queried in UTC), `/plugins/games/status`, and the
saves' hashes. Devices are named by class only.

## Which moves belong to the sitting

- The hub was restarted at 00:12:14Z (MOVE_ON_8). The process still runs **37 lines, with the same names** as MOVE_ON_8's
  "after" list. `PRIVYHUB_CLASS_NAMES` and `PRIVYHUB_START_LOCAL` are among them.
- **All three devices were on a build from the "Queue DP" commit or later before the restart:**
  - the TV box: `2a977e1e` / 470, `691783a0…`, from its own game report and stream heartbeat (installed 00:10:48Z);
  - the phone: `04d04acb` / 469, `54abfe35…`, from its own two game reports and stream heartbeats;
  - the tablet: it did not stream, so **its commit and hash are not read from its own rows**. Its beats have carried queue
    DP's fields (`window_s`, `threads_top`, `stream_threads_left`, `net`) since 00:02:35Z. G6's "Queue DP" build is
    `04d04acb` / 469, `54abfe35…`.
- **The sitting proper therefore begins at the restart, 00:12:14Z.** The first row from a device after it is the
  tablet's refused status call at 00:31:06Z (see the journal, below), and the first sitting row is the phone's poll at
  00:45:32Z. Between the restart and 00:45:32Z there is no game, movie or move row. **Every row below belongs to the
  sitting itself, and none to ordinary play before it.**
- **Was anything playing when this read began (00:45:13Z)?** No; the sitting's first row came 19 s later. At this
  read's last look (00:53Z), nothing was playing: `active` and `paused` false, `cast.playing` empty, no movie row.

## The table (from the hub's rows; the user's word column left empty, as asked)

Times are ms after the request's first row: the access row's end minus its ms. Here that is the `cast-switch` row,
00:46:25.358, the same instant as `switch_started`.

| # | time (Z) | what | kind | from → to | press → picture, ms by stage | place right? | save right? | refused / given back | stall | connection from / to | hub link misses | health beats around, from / to | the user's word |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 00:46:25 | a normal game | Switch here (`switch_started`, pressed on the TV box) | phone → TV | told 0 (`told_ms` 0, `told=first`) · paused 137 (row 136; the stream held) · joined 138 (`move_joined`) · one call 146 (`ok`, 8 ms, `pads=reaimed`) · kept 933 (`ok`, 796) · warm 961 (`warm=true`, reaim 8) · TV stream start 964 · resume waited 2,473 · done 2,507 · TV ready 2,512. **2,507 of 3,000: met.** Slowest stage: TV stream start → its ready, about 1,510 ms | resumed only after its kept save | kept `ok=true`; no switch save left; all 197 hashes the same | none | phone: 3 stall signals in its 17.0-s session, all at its end; TV: 1 stall signal (and its end) in 32.3 s, 0 lost packets | phone: own in-app, direct (`overlay_in_app`, `lan_silent`, `setting`, `direct`; `own_direct`) / TV: the same, direct | 0 (relay up) | phone: 00:45:32 (menu, relayed), 00:46:32 (menu, direct; 5 stream threads left), 00:47:32 / TV: 00:45:50 (menu, its first), 00:46:50 (game, 94.7% of one core), 00:47:49 (menu, 42.4%, a 987-ms main-thread block), 00:48:49 (menu, 11.8%) |  |

**Under the table:**
- **Moves:** one game Switch here, inside 3,000 ms. **No movie moves:** no `movie_move` row, no `POST /sources/<id>/start`
  or `movie-*` access row, and no `movie_sessions` row since 22:53:52Z on 12-08. The 58 `vod_range` rows on 12-09 are
  whole-file reads of 58 different items, at most 724 KB each, at 00:45:47-00:46:00. Those are the menus' tile pictures,
  not a movie. No Move to: no `move_started` or `cast_requested` row, and no access row is a Move to. No Play on.
- **Places and saves:** right in the one switch. The phone's later game ended without a save.
- **Refusals:** none of any kind (`switch_refused`, `move_refused`, `cast_refused`, `join_refused`, `movie_refused`,
  `cast_failed`, `switch_join_failed`, `move_failed`, `movie_given_back`, `not_owner`, `no_game`).
- **Stalls:** as in the table. The hub's recovery log has no stall row in the sitting.
- **The hub's link with nothing playing:** 0 missed seconds. The relay read down for 2 minutes at 00:26-00:27Z.

## Queue DP's own questions

- **B433 — a game switched onto the TV box:** the time from its stream start to its ready was **about 1,510 ms**
  (stream start at +964, resume waited at +2,473), against MOVE_SITTING_2's 5,170 ms. From the press to `cast_done` it
  was **2,507 ms**, against 6,156 ms. Its report shows:
  - a clean key frame 965 ms and a first picture 1,281 ms after its stream start (858 and 1,183 last time);
  - `fast_ready_releases` 0.
  
  **Its first seconds of play:** the heartbeats count late-output and overflow drops of 9 and 2 at about 2.8 s, 14 and
  16 at 4.9 s, 16 and 23 at 6.8 s, and 16 and 24 at 8.9 s. After that they are flat to the end (16 and 25). Over its
  32.3 s the report also shows:
  - 25 overflow drops by the decoder and 294 dropped by the pacer to catch up;
  - the worst receive-to-decode was 254 ms at 1.27 s, and output gaps reached 126 ms at 3.2 s;
  - 1 stall signal, with its end;
  - 0 lost packets, no resync and no surface loss.
- **B434 — a movie onto the TV box: not exercised** (no movie).
- **B435 — the TV box's menu minutes:**

  | beat | share of one core | covers | threads | stream threads left |
  |---|---|---|---|---|
  | 00:45:50 | none | — | none: its first beat, `load_refused` | 0 |
  | 00:47:49 | 42.4% | 59 s, including about 9 s of the game | `overlay_gate` 11.6, the thread pool 5.1, the app's main thread 3.8, `hwbinder` 1.3 | 0 |
  | 00:48:49 | 11.8% | 60 s | the thread pool 5.2, `overlay_gate` 4.2, heap task 0.7, health 0.7 | 0 |
  | 00:49:49 | 12.4% | 60 s | the thread pool 5.4, `overlay_gate` 4.6, heap task 0.7, main 0.7 | 0 |
  | 00:50:49 | 12.3% | 60 s | the thread pool 5.3, `overlay_gate` 4.6, heap task 0.9, main 0.6 | 0 |

  In the game (00:46:50, 59 s) it read 94.7%: `overlay_gate` 19.6, main 8.3, JIT 6.7, the thread pool 4.0. **No stream
  thread was left on the TV box's menu.** The idle share is the thread pool and `overlay_gate`, not anything left from a
  game.
- **B436 — each device's beats:**
  - the TV box: no other VPN app (the Tailscale app was up at its 00:11:04Z beat, before the sitting, but not in the
    sitting); wifi and mobile not both up; one change, from not running to direct, at its opening (00:45:43 → 00:45:49).
  - the tablet: another VPN app up, the Tailscale app; wifi and mobile not both up; 0 changes in the sitting (direct).
  - the phone: another VPN app up, the Tailscale app, and wifi and mobile both up, **in every minute**. Its changes,
    minute by minute:

    | minute | changes |
    |---|---|
    | 00:45 | 2: to relayed at 00:45:27 (its opening), to direct at 00:45:37 |
    | 00:46 | 0 |
    | 00:47 | 0 |
    | 00:47:34-00:48:10 (its later game report) | 0 |

    **Neither field can be tied to the flipping here.** Both were up the whole time. The phone changed only once each
    way, at its opening, and the 5-s flips of MOVE_SITTING_2 did not come back.
- **B437 — after being told its game moved:**
  - The phone's status call at 00:46:25.792 (+434) is the first that could carry the move.
  - After the press, the phone sent its own report (+703) and nothing else for the game: no stream heartbeat, stop,
    ready or bye. Its other calls were its game list, `/status`, the game's page (00:46:43), and the row's Load and End.
  - Its 3 stall signals are datagrams. They fell in its last ~0.3 s (output gap 418 ms at its end), around that status
    call. **The hub's rows cannot order them against the told.**
  - **Met for every call the hub logs.** No device was refused for a game call after a move.
- **B438 — every remote Restart, Stop and End with its told row:** there was no movie Restart or Stop, so B438's told
  rows are **not exercised**. The one End from a row has its told row (`remote_end` `told`, `via: stream_watch`, +660),
  below.

## The row's menu and the script's steps

The script followed is B429's. Here is what the rows show:

| step | what the rows show |
|---|---|
| 1 | **Done.** The phone launched the game at 00:46:06, Continued from slot 1 at 00:46:08, and streamed from 00:46:09. It was still in its game, not on its menu, when the switch came. |
| 2 (Cancel) | Sends nothing; not visible. |
| 3-4 (the tablet's Switch here) | **Not in the rows.** |
| 5 | **Done**, from the phone straight to the TV box (row 1 of the table). |
| 6 (Save from a row) | **Not in the rows.** No `save-state` call, and slots unchanged. |
| 7 (Load from a row) | **Done**, from the phone. |
| 8 (the tablet's End with a Save) | **Not in the rows.** Instead, the phone's row End without a save. |
| 9 | **Done.** The phone launched again at 00:47:28, Continued from slot 1, and streamed 00:47:34-00:48:10. BACK to its menu at 00:48:10 (`menu_hold`), then END at 00:48:12 (`/stop`, 3,196 ms, no save; `state_save_skipped` `state_ended`). |
| 10-17 (the movie) | **Not in the rows.** |
| 18 | Nothing playing after 00:48:15. |

**Every use of a row's menu** (`row_menu_call`): 2, both from the phone on the TV box's game. There were no
`movie_remote` or `movie_remote_told` rows. Both acted on the TV box, which was playing.

**Load from a row (B432), 00:46:49.741:**

| stage | ms after the press |
|---|---|
| paused (`row_load` `paused`) | +137 |
| loaded and checked (`state_reply` slot 1, `ok`, `confirmed`, `verification: picture`) | +1,605 |
| resumed (`row_load` `resumed`, `after: loaded`, `ok`) | +1,644 |

**1,644 ms from the press to play again** (1,662 and 1,452 last time). It loaded slot 1, the slot the game had
Continued from, because no Save from a row came first.

**End from a row (B431), 00:46:57.357**, `saved: null` (without a save):

| stage | ms after the press |
|---|---|
| asked | 0 |
| told (`via: stream_watch`, on the TV box's once-a-second status call at 00:46:58.017) | +660 |
| **acknowledged** | **+821** |
| session ended | +821 |
| the TV box's bye | +1,708 |
| its session report | +2,072 |
| **ended** (the row's `/stop` answer, 2,284 ms) | **+2,283** |
| the TV box's own stream stop | +2,321 |
| **its first menu poll** | **+2,415** |

- **The TV box's report after it:** 1 stall signal (ended), no reconnect or resync, no lost surface
  (`surface_hold.losses` 0), and 0 lost packets.
- **No recovery save or automatic-save offer was left.** The recovery index's hash is unchanged; the one recovery save
  on offer is the old one from 12-08 09:20Z, for another system.
- **Slower than MOVE_SITTING_2** (acknowledged 283/213, ended 1,627, menu 1,737). The told waited 660 ms for the TV
  box's next status call, which had just gone at 00:46:57.017.

**Not seen in this sitting:**
- no Move to sent by any device;
- no `not_owner`, `no_game` or other refusal;
- no movie pulled by its row, no two movies at once, no movie stop, and no game call from a device whose movie was
  playing;
- `cast.playing` was never read with a game and a movie both up (no movie). It is empty now.

**A surface lost after a switch: none.** There is no `surface_lost` row, and all three reports read
`surface_hold.losses` 0.

**The TV box's connection words:**
- its game report: `overlay_in_app` / `lan_silent` / `setting` / `direct`, started `direct`; `conn_in_use` `in_app`,
  `conn_why` `own_direct`;
- its index line: the same;
- its beats in the sitting: `in_app`, `own` `direct`, `own_direct`.

**They agree.** It had no movie report.

**A movie moved onto the TV box (queue DL): not exercised.**

**Menu minutes by the counters** (polls, `rows_rebuilt`, the app's own focus moves, the slowest tap):

| device | beat (window) | polls | `rows_rebuilt` | what changed in the window | slowest tap |
|---|---|---|---|---|---|
| tablet | 00:46:51 (57 s) | 47 (1 failed) | 2 | the game started, then switched | **10,023 ms** |
| phone | 00:46:32 (53 s, mostly in its game) | — | 1 | — | 4,870 ms (its launch minute; the hub's launch answer took 3,851 ms) |
| phone | 00:47:32 (66 s) | 69 | 3 | moved away, the Load, the End | 3,469 ms |
| TV | 00:47:49 | 51 | 2 | the End, the phone's game started | — |
| TV | 00:48:49 | 59 | 1 | the phone's game ended | — |
| TV | 00:49:49 | 59 | 0 | nothing playing | — |
| TV | 00:50:49 | 60 | 0 | nothing playing | — |

- **`rows_rebuilt` is near nothing on every class:** 0-3 a minute, each with a change in its window. Before queue DN it
  was about one a poll (about 60).
- The app's own focus moves were 0 on every beat.
- No minute had "a thing playing elsewhere and nothing changing" for the full minute.

**The phone's changes between relayed and direct:** see B436 above; one each way, at its opening. Its game reports:
- the first, started and ended direct (`overlay_conn_start` `direct`), with the two opening changes in its list;
- the second, 0 changes.

**What the hub called the TV box:**
- Its rows keep the stored name, the app's default, not written here.
- `PRIVYHUB_CLASS_NAMES` is on and the TV box polls `form=tv`. By the same rows that MOVE_SITTING_2 read, the hub's
  answers call it **"TV"**.
- Not read from an answer here: that needs a device's call.

**START_LOCAL's read-back: not exercised** (no movie start in the sitting).

**The session index:** 3 saved device reports (00:46:26, 00:46:59, 00:48:10) and **3 new index lines, one each**. They
name class, path and counts only: no id, name, title or address.

**The TV box by itself:**
- **Beats:** 00:45:50, 00:46:50, 00:47:49, 00:48:49, 00:49:49 and 00:50:49, a beat each minute and **no gap over 90 s**
  in the sitting. Before the sitting it was not in front: 00:11:04 → 00:45:50.
- **Connection:** its own in-app connection, not the Tailscale app.
- **The app's share of one core:** 11.8-12.4% on the idle menu, 94.7% in the game.
- **Main thread:** one block over 700 ms, **987 ms, in 00:46:50-00:47:49** (the End and its return to the menu). Before
  that: 382 ms worst in its first minute, and 293 in the game. The menu's watchdog lines themselves are on the device,
  not in the hub's rows.
- **Movie reports:** none.

**The other devices' beats:**
- **The phone:** 00:45:32, 00:46:32 and 00:47:32. It was then in its game until 00:48:10, and its last poll was
  00:48:21.
- **The tablet:** one beat, 00:46:51.
  - It polled from 00:46:05 to 00:48:15, but its polls stopped for 12.2 s at 00:47:12.
  - It reloaded its menu at 00:47:25, which restarts the minute.
  - It left again before a second beat was due.
  - Within the check's ±1.

**The companion's journal since the restart:**
- 0 errors, exceptions or tracebacks.
- Every one of 1,190 access rows ends in ` ms=N`.
- 4 rows answered 401: the tablet at 00:31:06 and the phone at 00:45:32 (×3). Each was its first call after the
  restart, before its session set-up; its next calls were answered 200.

**`tools/link_watch.py --report 2026-12-09`** wrote only `logs/link_watch_report_2026-12-09.txt`. It read:
- **watched 50 min; 0 missed seconds (longest run 0 s); 2 min with the relay read down**;
- 3 sessions, each with 0 misses: the phone's game 00:46:09-00:46:26, the TV box's 00:46:27-00:46:59 and the phone's
  00:47:34-00:48:10, all on their own in-app connection, direct;
- nothing playing: 0 missed seconds.

The sitting touched only the UTC day 12-09.

**`overlay_peers`:** 40 rows since the restart, 60.0 s apart, every one.

## Anything that looks like a bug, most serious first

1. **The movie half of the final check is not in the hub's rows.** The user's words were "a game and then a movie
   moved". Up to 00:53Z the hub has:
   - no `/sources/<id>/start`, `movie-*` access row, `movie_move` row or `movie_sessions` row since 22:53:52Z on 12-08;
   - only tile reads in `vod_range`.
   
   Either the movie part has not happened yet, or it went somewhere these rows do not reach. Nothing on a device was read
   to tell which.
2. **The TV box's idle menu is about 12% of one core** (11.8, 12.4, 12.3% over three full idle minutes): the thread
   pool about 5.3% and `overlay_gate` about 4.5%. There are 0 stream threads left. The `PRIVYHUB_DEVICE_HEALTH` check
   (under 1%) is not met. This is the same as MOVE_SITTING_2's 11.4%.
3. **A 987-ms main-thread block on the TV box** in the minute of the remote End and its return to the menu
   (00:46:50-00:47:49).
4. **Slow taps with fast hub answers:**
   - the tablet's slowest tap was 10,023 ms in 00:45:54-00:46:51, with 1 failed poll. The hub answered every tablet call
     in that minute in 0-51 ms.
   - the phone's slowest tap was 4,870 ms, which may hold its 3,851-ms launch, and then 3,469 ms.
5. **The TV box's first ~9 s after the switch:** 16 late-output and 24 overflow drops, then almost none. The pacer
   dropped 294 frames over 32 s.
6. **The phone's beat at 00:46:32 counted 5 stream threads left on its menu**, 7 s after its game moved away; its next
   beat (00:47:32) read 0. It may only be threads still closing.
7. **A warm hold outlived its game:**
   - the phone's BACK at 00:48:10 began a menu hold (`menu_hold`, `warm_hold`);
   - its END at 00:48:12 ended the game;
   - the hold ended `not_claimed` at its 50-s bound at 00:49:00, 45 s after the END;
   - nothing else came of it.
   
   It is not a switch that joined, so `PRIVYHUB_SWITCH_WARM`'s check stays met.

## The nine lines, each by its own check (§4; the user's words not given here)

- `PRIVYHUB_SWITCH_INFLIGHT` — **met**: the one Switch here had `switch_started` with `told_ms` 0, one join and no
  `join_refused`, and nothing was left half-done.
- `PRIVYHUB_SWITCH_SAVE_ASIDE` — **met**: `switch_kept ok=true` came before `switch_resume_waited`, and the recovery
  index and every slot hash are unchanged (197 of 197).
- `PRIVYHUB_SWITCH_ONE_CALL` — **met**: one `move_joined`, `switch_one_call ok=true` with `pads=reaimed`, and no
  second launch call.
- `PRIVYHUB_SWITCH_WARM` — **met**: `warm_start warm=true` (reaim 8 ms) and no `warm_floor ok=false`. The one
  `warm_hold_ended not_claimed` came from a BACK-to-menu hold, not from a switch that joined.
- `PRIVYHUB_DEVICE_HEALTH` — **not met**: a beat a minute from each device in front (±1), and the file (11 beats since
  the restart) holds no address, MAC, network name, device id, game id or title. But the TV box's app read 11.8-12.4%
  of one core, against under 1%.
- `PRIVYHUB_MOVIE_REPORT` — **not exercised**: no movie.
- `PRIVYHUB_ROWS_MORE` — **met**: all 1,190 access rows end in ` ms=N`; `overlay_peers` came every 60 s; there was a
  `start_steps` row on each of the 3 starts; and there was one index line per saved report (3 of 3), naming no id,
  name, title or address. `move_left` was not exercised (no refusal).
- `PRIVYHUB_MOVIE_MOVE` — **not exercised**: no movie move.
- `PRIVYHUB_START_LOCAL` — **not exercised**: no movie start.

## What this read did

Read only. It hashed the saves with MOVE_ON_8's script into a list outside the tree and laid that list beside MOVE_ON_8's
"after" list (= "before" for the sitting); all 197 are the same. It read the status twice and the process's line
names. It ran `tools/link_watch.py --report 2026-12-09`, which writes only its report file under `logs/`.

Not done:
- no drop-in, unit, line, property, pairing or source file touched;
- no restart, adb, emulator, sudo or nft;
- nothing reverted, stashed, reset, checked out or committed.

The scratch lists (`~/tmp_sit3`) are left outside the tree.

## Redact check

This record holds no address, MAC, network name, endpoint, serial, pad id, title, movie name, movie hash, game id, path
on a device, key, token, device id, device name or sign-in link. Devices are named by class only. The APK hash starts
and commits are build identifiers, as in MOVE_ON_8.
