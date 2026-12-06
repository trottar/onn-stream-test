---
memory_schema: 1
as_of: 2026-12-06
status: EVIDENCE — queue DF (B388-B396), session B, 18:48:56Z-about 19:40Z. Built and tested on the hub and in JVM tests only. Nothing adopted, nothing committed, nothing installed, no device APK built, the emulator not started, the live hub unchanged (27 lines, no restart).
---

# B388-B396 — a move of anything, and the diagnostics of a bad night

1. B388 (app): a rebuilt decoder with no frame is "not yet" for its first frame or 300 ms; no fall-back sooner than 1.0 s after the join's last ask (`debug.privyhub.rebuild_not_yet`, `debug.privyhub.fall_back_after_ask`).
2. B389 (hub, under SAVE_ASIDE): a switch's kept save has its own file (`<state>.switch`, PS2/GC scratch slot 9) and its own index and discard; the recovery index is never touched by a switch. The 06:54Z save is still on disk; offering it again needs one hand-written index (said below, not done).
3. B390 (hub, the kept SWITCH's code): a pull from a holder whose polls never said `sw=1` is refused at once in the queue's words, with a `switch_refused reason=holder_needs_update` row and nothing paused — from the companion's next restart.
4. B391 (`PRIVYHUB_DEVICE_HEALTH` + `debug.privyhub.device_health`): the health block in the game report, the movie report and a once-a-minute beat to `logs/device_health.jsonl`; its counters cost 0.00045% of one core on the hub's processor (the TV box's own cost is not shown).
5. B392 (`PRIVYHUB_MOVIE_REPORT` + `debug.privyhub.movie_report`): a movie's record every 30 s, at once on an error, and at its end, to `logs/movie_sessions.jsonl`, named by the range rows' hash.
6. B393 (`PRIVYHUB_ROWS_MORE`): access rows end in ` ms=N`; `logs/overlay_peers.jsonl` (class, user's name, path); `start_steps`; `move_left`.
7. B394 (`PRIVYHUB_MOVIE_MOVE` under CAST + `debug.privyhub.movie_move`): Play on / Move to / Switch here for a movie, a 0.5-s lead, a 2.5-s pickup and a 6-s start bound with RESUME, older builds refused at once; the 3 s and the place are shown only on devices.
8. B395 (`debug.privyhub.conn_fallback`, app only): PrivyHub's own connection first; after 4 s of trouble the Tailscale app is asked (1.5 s) and carries; back to its own only after 60 s steady and at a safe point.
9. Tests: hub 38 new ×3, app 28 new ×3 (`--rerun`), the whole JVM suite 722/722, 112 old hub suites (one fails on HEAD too), 14 of 14 hub mutations caught.
10. B396: `handoffs/MOVE_ANYTHING_PROOF_TASK.md` written, not run.

## B388 — the join's two fix-ups (app)
- **Built:** `Cast.JoinWatch(stallAsk, rebuildNotYet, fallBackAfterAsk)` with `lastAskAtMs`. `look(…, rebuildNotYetMs)`
  says WAIT while a give-way's rebuilt decoder has shown no frame and is younger than 300 ms (`REBUILD_SPACING_MS`).
  A FRESH_START or GIVE_BACK is held to WAIT within 1.0 s (`STALL_ASK_BOUND_MS`) of the last ask.
  `NativeStreamActivity` keeps `giveWayWaitingSinceMs` / `giveWayBuiltAtMs` (volatile) and computes `rebuildNotYetMs`.
- **Behind:** `debug.privyhub.rebuild_not_yet` and `debug.privyhub.fall_back_after_ask`, each on unless `0`; both in
  `DEBUG_PROPERTIES`.
- **Tests:** `B388JoinAsksTest` (8) on proof 6's times: the second ask at 0.34-0.75 s now waits; the fall-backs at 0.47 s
  and 0.99 s after the second ask now wait to 1.0 s.
- **Not shown:** what a real decoder does in those 300 ms; a device run only.

## B389 — a switch's kept save in its own place (hub, under SAVE_ASIDE)
- **Built:** `EmulatorManager.save_switch_state()` writes the slot-0 capture's copy `<state>.switch`, or PCSX2 /
  Dolphin's scratch slot 9 (never the recovery slot 8), plus `data/games/retroarch/privyhub_switch_save.json`.
  `discard_switch_state()` deletes only a path ending `.switch` that its own index names, and that index.
  `switch.py`: `aside_ids`, `_discard_aside`, `before_post(…, discard_aside=)`, `ready_discard()`. A Don't Save, a
  done or a RESUME after a switch drops only the switch's own; a move's kept save still uses the recovery index as
  today. `games.py` hands `keep=save_switch_state`, `discard_aside=discard_switch_state`.
- **Behind:** `PRIVYHUB_SWITCH_SAVE_ASIDE` (the queue's exception); absent = today.
- **Tests:** byte-for-byte on a temp project with the real `EmulatorManager`: another game's recovery save unchanged;
  this game's own recovery save unchanged; PS2 in slot 9; a discard with nothing; a tampered index deletes nothing of
  the recovery's. On the switch rig: done, given back, Don't Save, absent, a move.
- **The 06:54Z save (file times only; nothing done):**
  - The slot-8 PS2 file written 06:54:20Z and its `.backup` (06:53:29Z): the kept saves of failed pulls 2 and 3.
  - That game's newest own SAVE (slot 1) is from 03:52:43Z, so the slot-8 file holds about 3 h of newer play. **Worth
    it, in my reading.**
  - The recovery index `privyhub_recovery_save.json` is absent, and `recovery_state_detail` reads only that index
    (`privyhub_recovery_save_v1`: `state_file`, `saved_at`, `game_id`, `game_title`, `game_key`).
  - **What it would take (not done):** nothing the user can press brings it back. One index file, hand-written with
    nobody playing, naming the slot-8 file and that game's id and key; the next start of that game would then offer
    the recovery prompt, and the user presses Continue.
  - **Before then, any PS2 recovery save or a move's kept save overwrites slot 8.** Copying the slot-8 file aside first
    is the safe step. That is the user's call.
- **Not shown:** a real PCSX2 / Dolphin / RetroArch save into the new place (fakes and a temp project only).

## B390 — an older build's game refused at once (hub, the kept SWITCH)
- **Built:** after `owned_here`, before `busy`: when the owner has polled (`_seen`) but never said `sw=1`, the pull is
  refused with "<name>'s PrivyHub needs updating before its game can be switched here. End the game there, or use Move
  to on <name>.". A `switch_refused reason=holder_needs_update` row is written. No pause, no kept save. A holder never
  seen is let through (as today); Move to an older build and pulls between switch-aware devices are as today.
- **Behind:** the kept `PRIVYHUB_SWITCH` (the queue's exception). **Effective at the companion's next restart**; the
  live companion was not restarted.
- **Why the phone closed after 2 s:** the phone's eaacd12f build closes its stream screen 1.2 s after a start it reads
  as refused (Cast.kt, then line 329). With the start's own time, that is about 2 s.
- **Why the third move closed at 15 s:** not tied to a cause. `HOLD_S` applies only to Play-on casts; no row times the
  step. B393's `move_left` and `start_steps` rows will name the holder and the old stream next time.
- **Not shown:** the words on a real phone.

## B391 — the device's health (hub line PRIVYHUB_DEVICE_HEALTH; app property)
- **Built (app):** `DeviceHealth` (pure) and `DeviceHealthAndroid`. The block holds:
  - memory (system, own resident set, heap, low-memory exits on API 30+);
  - the processor share of one core (load where readable);
  - a main-thread watchdog (a ping every 100 ms on its own thread; over 100 / 700 / 3000 ms, the worst);
  - skipped frames (FrameMetrics);
  - heat (thermal status, temperatures);
  - storage;
  - process and device uptime;
  - the connection in use (`in_app` / `tailscale_app` / `home_network`), who decided, and its changes with times.
  - It goes into the game report (`buildSessionReport`), each movie record, and a beat once a minute while the app is
    in front, on any screen. At most one gather every 10 s.
- **Built (hub):** `device_diag.HealthLog` writes `logs/device_health.jsonl` (time, class, user's name, the block). The
  block is filtered by a whitelist: no naming key (name, ssid, host, ip, mac, serial, id, …), and strings only short
  lower-case words that are not long hex. One row per device per 5 s at most. The status says `diag.device_health: 1`.
- **Behind:** `PRIVYHUB_DEVICE_HEALTH=1` (absent: no module, no route, no key) and `debug.privyhub.device_health`. The
  app sends nothing to a hub whose status lacks the key.
- **Cost:** the always-on counters (10 pings and 60 frames a second, one block a minute) measured **0.00045% of one
  core on the hub** (`B391B395DiagMoveTest`). Even if the TV box were 8× slower that is far under 1%. **The TV box's
  real cost (the Handler post, FrameMetrics' callback, the /proc reads) is not shown**; part two reads
  `cpu.app_pct_one_core` from its beats.
- **Not shown:** the gather on a device (memory, heat and storage APIs), and the watchdog's own wake-ups.

## B392 — a movie's own report (PRIVYHUB_MOVIE_REPORT; app property)
- **Built (app):** `MovieReport.Record` (pure; plain maps, JSON only at a send) and `MovieReportAndroid.Session`, which
  listens to the player and to the movie's HTTP reads. The record holds:
  - the first picture's time and the connection at the start;
  - re-buffers (when, how long, at which position);
  - errors with their cause (`read_timeout`, `refused`, `reset`, `http_NNN`, `no_host`, `other`), who retries (`app` /
    `none`), the connection at that moment and the position;
  - reads: `read_gap` (≥ 2 s without a byte), `reopen_behind` (bytes behind the furthest), `slow_read` (a sized read
    ≥ 5 s);
  - the position, the bytes read, B395's changes and the health block.
  - It is sent every 30 s, at once on an error, and at the end. The movie is named by `sha256("privyhub-vod:" +
    path)[:12]`, equal to `vod_log.opaque_id` (tested on two paths).
- **Built (hub):** `MovieReportLog` writes `logs/movie_sessions.jsonl`, at most one row per device and movie per 5 s;
  a final row is always written. The status says `diag.movie_report: 1`.
- **Behind:** `PRIVYHUB_MOVIE_REPORT=1` and `debug.privyhub.movie_report`.
- **Tests from the five breaks:** a read stalled past 8 s → `read_timeout` with `retry_by: app`; a reopen 100 kB behind
  → `reopen_behind`; a 17-s read → `slow_read ms=17000` and its two 8-s `read_gap`s; re-buffers only after the first
  picture.
- **Not done:** a user's Retry press is not hooked, so `retry_by: user` is never sent (the field exists).
- **Not shown:** an open-ended read (length −1) never reports `slow_read`, only its gaps. Which reads the player opens
  that way on a device is not shown.

## B393 — the rows that were missing (PRIVYHUB_ROWS_MORE)
- **(a)** every access row ends in ` ms=N` (from the request's parse to the log line).
- **(b)** `logs/overlay_peers.jsonl` once a minute, written by the companion: each peer by class and user's name with
  `direct` / `relayed` / `gone` (said once when it goes), and the unnamed counts. **The diag keeper's own samples are
  unchanged** (a separate unit, not restarted).
- **(c)** a `start_steps` row on each successful start: old stream, stop, spawn, prepare, check, session ms (the stream
  manager fills a dict only when handed one).
- **(d)** a `move_left` row on a refused switch or launch and on a given-back move: who holds the game and whether an
  old stream runs.
- **Behind:** `PRIVYHUB_ROWS_MORE=1`; absent = no module imported.
- **Not shown:** the rows on the live hub.

## B394 — a movie moves like a game (PRIVYHUB_MOVIE_MOVE under CAST; app property)
- **Built (hub):** `movie_move.MovieMoves`.
  - The playing device beats every 2 s (`movie-beat`: source id, hash, place, playing/paused).
  - The menu's poll (`mm=1`) gains `movies` ("Playing on <name>", `switch_here` only when the holder's build knows it),
    `movie_pickup` and `movie_notice`.
  - `movie-targets` lists the devices that can take a movie, with words for each that can't.
  - `movie-move` (play / move). A move stops the first device at once with "Moved to <name>". The second starts at the
    first's place less 0.5 s, moved on by the time since its last beat while playing.
  - `movie-switch` takes the newest other movie. Its holder hears "moved" at its next beat.
  - `movie-started` closes it. Give-backs come at once: not picked up in 2.5 s, or not started in 6 s → `move_failed`
    with RESUME at the place.
  - An older build is refused at once: as a target ("…needs updating before a movie can be moved there.") and as a
    holder.
  - Refusals: a device playing a game, playing a movie, not open, setting off.
  - It never touches the game's owner. Rows go to `movie_move`, each stage in ms: told, picked, picture.
- **Built (app):** `MovieMove` (pure) and the wiring in `MainActivity`:
  - the poll says `mm=1` only when offered;
  - **Play on** is a movie's long-press;
  - **Move to** is the stop button while a movie plays (Stop / Move to <name> / Cancel; with no target, today's stop);
  - **Switch here** is the menu's status line, "Playing on <name> · SWITCH HERE", one row per movie;
  - a pickup starts the movie by its source id at the place, with no "Resume from" question;
  - `movie-started` is sent at the first picture, and a `movie move stages told_ms= start_ms= picture_ms= budget_ms=3000`
    line goes to the log;
  - a "moved" at a beat stops the player with "Moved to <name>" and does not stop the hub's source;
  - a give-back shows RESUME.
- **The setting's words:** **yes, it should say "Let other devices start games and movies here"**, since the one
  setting now covers both. The words change only when offered (property on and `cast.movie` in the status).
- **Behind:** `PRIVYHUB_MOVIE_MOVE=1` (read only with `PRIVYHUB_CAST=1`) and `debug.privyhub.movie_move`. Off, or on a
  hub without `cast.movie`: no `mm=1`, no beat, no line, the stop button and long-press as today.
- **The 3.0-s budget, stage by stage (written down, not enforced):** told ≤ 0.3 s (the hub's answer), picked ≤ 1.0 s
  (the target's 1-s menu poll), the source started and the player prepared at the place,
  first picture, press → picture ≤ 3.0 s.
- **Tests:** hub 11 with scripted devices (move, play, switch with its place, give-backs, refusals, older builds both
  ways, two movies named, never the game's owner, a play with no beat gone, the place rule). App: paths with no name,
  RESUME's place, two movie rows, the stages against 3 s, the setting's words.
- **Not done / differs:**
  - Play on is a long-press, not a button on a movie's page (a movie has no page; a click plays it).
  - With two movies elsewhere, Switch here takes the newest; the user cannot choose which.
- **Not shown:** **the 3 s and the place are shown only on devices** (part two). Also not shown: whether `/sources/<id>/start` for
  the second device disturbs the first's stream on the hub before the first stops; the D-pad's focus on the status line
  on the TV box.

## B395 — PrivyHub's own connection first, the Tailscale app as its fallback (app)
- **Built:** `ConnFallback` (pure) and `ConnFallbackAndroid` (a watcher every 1 s, only when the app's own connection
  setting is on).
  - Each second's look: no peer, calls failing (2 in a row), a movie's read stalled (≥ 1 s past its 2-s gap), or not
    started. Relayed is **not** trouble.
  - **The bound: 4 s of trouble, then one 1.5-s status probe by the Tailscale app's way.** If it answers, the app dials
    the hub that way, and a movie's next read open follows it (a host rewrite per open).
  - **Why 4 s:** 12-06's relayed spells of 1-2 min played on, so a shorter bound would flip on a hiccup. 4 + 1.5 s is
    inside the player's 8-s read timeout for a no-peer break.
  - **Back** only after 60 s steady and at a safe point: no movie playing (the menu or live TV), or at a movie's retry.
  - No answer: nothing changes, noted, asked again after another 4 s.
  - Every change goes into the health block's connection changes and into the movie's record.
- **Tests from 12-06's times:**
  - relayed 09:18-09:20Z: never trouble;
  - no peer 09:54-09:55Z: probe at +4 s, carried, held through two minutes of a movie, back at the safe point;
  - no fallback there: probes at 4 s and 8 s, nothing changed;
  - **the 17-s read: the fallback is asked at 7.0 s after the last byte and carries by 8.5 s at the latest.** The
    stalled read itself still ends at the player's 8-s timeout; its retry opens on the fallback only if the probe
    answered by then. That is only a little sooner than today, not 5.5 s.
- **What the app holds in memory:** the in-app node keeps running while the fallback carries, so the app can tell when
  its own connection is steady again. **It should rest** after about 10 minutes on the fallback (stop the node, look
  again every few minutes). I did not build that.
- **Behind:** `debug.privyhub.conn_fallback` (on unless `0`); in `DEBUG_PROPERTIES`. It does nothing with the app's own
  connection setting off. There is no hub line (the app's own choice); `getCompanionHost`'s old line is unchanged
  byte for byte, and the carrying case is a line above it.
- **Not shown:** the probe and the switch on a device; how a running game stream (its own screen, its host fixed at
  its start) fares across a change.

## B396 — the proof's task
`docs/memory/handoffs/MOVE_ANYTHING_PROOF_TASK.md`, in `SWITCH_3S_PROOF_TASK.md`'s form, not run.
- **Part one** (the emulator and three scripted devices): B390's refused pull; B389's recovery save and the 06:54Z PS2
  file unchanged by hash; the beats; the movie records; the rows; every B394 path; B388.
- **Part two** (at the user's "ready"): a game, then a movie, phone → tablet → TV box → phone; a 20-minute TV-box movie
  on PrivyHub's own connection with the Tailscale app on.

## Tests and mutations
- **New, three forced runs each:** hub `tests/b388_df` 38/38 ×3; app `B388JoinAsksTest` 8 + `B391B395DiagMoveTest` 20
  ×3 (`--rerun`).
- **Whole JVM suite once:** 722 tests, 0 failures.
  - It first failed 1: `B288OverlayInAppTest` pins `getCompanionHost`'s line; that line was restored byte for byte.
- **Old hub suites** touching a changed file (112, run once): 108 OK first time.
  - `client_contract`: two entries for the new calls were missing; added to `calls.json`, with
    `PRIVYHUB_MOVIE_MOVE=1` in its flags as B332/B346 did. Now OK.
  - `session_identity` ×2: they import their own `common` and need their own folder as cwd. OK there.
  - `b306_onn_own_connection`: **fails on HEAD too** (an old pin text in `e1_suite.py`). Not this queue's.
  - Two earlier suites were updated for B389: `b332_cast` (the fake has the two new calls) and `b357_switch_fast`
    (the kept save is the switch's own).
- **Mutations on the hub items: 14 of 14 caught:**
  - B389: route, PS2 slot, discard guard, the end's discard, the ready's discard;
  - B390;
  - B391's naming key (caught after adding a test with a plain-word value);
  - B392's flood gap;
  - B393 a, b, c, d;
  - B394's older holder (a test added) and the lead.
  - **A trap found:** a same-size mutant restored within the same second leaves Python's cached bytecode of the mutant
    in `companion/__pycache__`. The files' times were bumped (content unchanged, hashes checked) and tests re-run; the
    harness now runs with no bytecode and bumps the time after each restore. The live companion was not restarted in
    between.
- **Redact check:** every added line and new file scanned for addresses (only RFC 5737 documentation ranges and an
  RFC 7042 documentation MAC, in tests, as inputs that must be filtered out), long hex ids, serials, keys and
  sign-in links: clean.

## Files this queue added or changed
Added:
- `docs/memory/handoffs/QUEUE_2026-12-06DF.md` (the queue, unchanged)
- `companion/device_diag.py` (B391, B392)
- `companion/rows_more.py` (B393)
- `companion/movie_move.py` (B394)
- `tests/b388_df/test_b389_b390.py`, `tests/b388_df/test_b391_b394.py`
- `PrivyHub/app/src/main/java/streaming/DeviceHealth.kt`, `DeviceHealthAndroid.kt` (B391)
- `PrivyHub/app/src/main/java/streaming/MovieReport.kt`, `MovieReportAndroid.kt` (B392)
- `PrivyHub/app/src/main/java/streaming/MovieMove.kt` (B394)
- `PrivyHub/app/src/main/java/streaming/ConnFallback.kt`, `ConnFallbackAndroid.kt` (B395)
- `PrivyHub/app/src/test/java/streaming/B388JoinAsksTest.kt`, `B391B395DiagMoveTest.kt`
- `docs/memory/handoffs/MOVE_ANYTHING_PROOF_TASK.md` (B396)
- `docs/memory/evidence/B388_MOVE_ANYTHING_AND_DIAGNOSTICS_2026-12-06.md` (this record)
- `logs/b388_git_status.txt`
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-06DF.md` (written last)

Changed:
- `companion/switch.py` (B389, B390)
- `companion/games/emulator_manager.py` (B389)
- `companion/plugins/games.py` (B389, B393, B394)
- `companion/native_stream.py` (B393 c)
- `companion/privyhub_service.py` (B391, B392, B393)
- `PrivyHub/app/src/main/java/streaming/Cast.kt` (B388)
- `PrivyHub/app/src/main/java/streaming/NativeStreamActivity.kt` (B388, B391)
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt` (six properties)
- `PrivyHub/app/src/main/java/MainActivity.kt` (B391, B392, B394, B395)
- `PrivyHub/app/src/main/java/vod/VodRetryAndroid.kt` (B392: `retrying()`)
- `tests/b332_cast/test_cast.py`, `tests/b357_switch_fast/test_fast.py` (B389)
- `tests/client_contract/calls.json`, `tests/client_contract/test_contract.py` (B394, B395 calls)
- `docs/KNOWN_ISSUES.md` (insertions only)
- `docs/memory/handoffs/SESSION_B_STATUS.txt` (one line appended)

Outside the repo: `~/b388_scratch/` holds this queue's outputs, an unpacked copy of HEAD (`head_tree`, for the B306
check) and 205 temporary folders the old suites left there (TMPDIR), about 2.8 GB. Nothing deleted.
