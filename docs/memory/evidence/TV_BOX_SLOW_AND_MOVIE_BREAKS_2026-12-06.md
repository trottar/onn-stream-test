1. Cause not settled from the hub. The hub served every request quickly and was nearly idle all night. What is wrong sits on the TV box's side, or on the connection between the box and the hub.
2. Movies, leading cause: last night was the first movie evening carried by the app's own connection. In that mode every movie byte passes through a forwarder inside the PrivyHub app on the TV box. On 11-15 and 11-26 the movies came through the Tailscale app. For: the hub's per-minute overlay record went "relayed" at 09:18 and "no peer" at 09:54-09:55. During that no-peer spell a 5 MB read took 17 s instead of under 1 s, and it went "relayed" again at 10:12. Against: the breaks at 09:06 and 09:08 show no flip, and the first movie ran 89 min on the same path without a break.
3. TV box slow, still standing: (a) the box itself (how long the app had been open, its memory, its heat): part B could not answer it, because the box was cold-restarted at 17:38Z and that wiped last night's log and state. (b) The app's own connection running inside the app on a weak box. Against: the 12-05 evening's games used the same connection, same build and same setting, and were fine. (c) The hub's new answers: ruled out by the code (A5).
4. Ruled out by the hub's own records:
   - hub load, memory, temperature and network errors: sysstat and the game samples were normal;
   - the movie drive: steady reads at about 1% busy, never idle, no USB autosuspend;
   - scheduled jobs: nothing at the break minutes;
   - the movie server: its own process, unchanged since 12-04, every answer 200 or 206;
   - the hub's poll and status answers: one new key whose value never changes, nothing redrawn per poll.
5. Changed since 12-04 (kept lines, B372, the running uncommitted code): movie breaks NO (none of it touches the movie path). TV box menus NO by the code. The three failed pulls YES: Switch here is new, and pulling a game from the TV box's old build broke three times.
6. The ONE test still open: an hour of a movie on the TV box with "Use PrivyHub's own connection" off and the Tailscale app on, with the box read during it. It settles whether the app's own connection is behind the movie breaks and the slow menus. Part B showed the Tailscale app alone is not enough: with it on, the app still chose its own connection, because of the setting. You do: on the TV box, keep the Tailscale app on, untick that setting in PrivyHub, start a movie, and send the read line.
7. Smallest change back to how movies played before (NOT made): on the TV box, untick "Use PrivyHub's own connection" and keep the Tailscale app on, as on 11-15 and 11-26. Also: do not use Switch here to pull a game from the TV box until it has the switch-aware build.
8. Tree as named: HEAD e7cc1dbf, `git status --short` = logs/b383_git_status.txt + SESSION_B_DONE_2026-12-05DE.md + SWITCH_3S_PROOF_6_2026-12-06.md. Nothing touched. This file is the only addition.
9. Not readable: the kernel log, the Tailscale service's journal and the drive's sleep setting all need sudo. The access rows carry no time taken, so A3's "answers slower than 1 s" cannot be read.
10. Part B (17:50-17:52Z, at the user's "Just go"): the box had been cold-restarted 12 min before; nothing on it is busy now. The TV's home screen was the biggest processor user (48% of one core), and PrivyHub was at 0%. Last night is not readable on the box.

---

Read-only, session A, 2026-12-06 17:02-17:09Z, part B 17:50-17:52Z (read line sent again after the 16:20Z catch-up refusal; part B after the 45 minutes, on the user's "TV ready" then "Just go"). Times UTC. Devices are named by class and the name the user gave them: the TV box ("PrivyHub client") and the phone ("PrivyHub Phone"). Movies are numbered in the order they were asked for, M1-M10. "The first movie" in the read line is M3, "the second movie" is M4, and the third viewing is M6.

**Which companion served the night.** It started 02:38:39Z and stopped 14:09:06Z: 56 min of processor time, 1.9 GB memory peak (journal, `privyhub-companion`). It ran e7cc1dbf plus the uncommitted `companion/` diffs: audio_codec, native_session_io, plugins/games, switch, switch_warm, all last changed before 02:38Z. The lines it ran with are the 27 drop-ins, including CAST, SWITCH, STALL_STALE, PS2_READY_CHECK, SWITCH_FAIL_FAST, PS2_BOOT_WAIT and VOD_LOG. The companion now running started at 14:31:43Z, after everything in question. The 12-05 00:14-00:30Z companion started 2026-12-04 23:57:52Z on b938db2d with a clean tree and CAST on (cast-proof.conf, CAST_SITTING_2 record).

## A1 — who asked for the movies, and by which way

- **Who:** every movie request on 12-06 came from one client, the TV box (`logs/server.log`, the movie server's own access rows: 73 movie rows and 58 picture rows from it). The phone and the tablet asked only for box-art pictures (43 and 58 rows), no movie bytes. The same client is the one polling `cast-poll?class=tv` and calling `/sources/<movie>/start` (companion journal). Its game reports carry device_class tv, app da340162.
- **Way, 12-06:** the app's own connection (in-app overlay node). The TV box's game reports say `path=overlay_in_app`, `path_why=lan_silent`, `overlay_decided_by=setting`, `overlay_conn=direct` (decoder session reports 06:51:48Z, 06:53:31Z, 06:54:26Z). In this mode every call, including the movie port, dials loopback forwarders inside the app (da340162 `streaming/OverlayInApp.kt` lines 15-24, 39-42: NODE_NAME, MEDIA_PORT).
- **Way, 11-15:** the movie rows came through the TV box's Tailscale app's node. Picture rows came over the hub's own home network.
- **Way, 11-26 / 11-27:** movie rows came through the TV box's Tailscale app's node. Picture rows came through it and through the tablet's Tailscale app.
- **Was it always the TV box?** Yes for 12-06. For 11-15 and 11-26, by the overlay node's name (the TV's Tailscale app). The app's own connection's nodes were first created 12-03 (`tailscale status --json`, Created).
- **So** 12-06 is the first movie evening carried by the app's own connection.

## A2 — around each break (±60 s) and across 06:51-06:55Z

**The movie server's rows** (`logs/vod_range.jsonl`). In each case the old connection ends `broken_pipe` a few seconds later, or `client_reset`.

| Break | The player reopened at | Behind what the hub had sent | What the hub saw |
|---|---|---|---|
| 09:06:10.7Z | 269.49 MB | ≈4.2 MB | The old connection (opened 08:27:16) ended broken_pipe 09:06:14.6 |
| 09:08:18.5Z | 285.41 MB | ≈2.3 MB | The 09:06:10 connection ended broken_pipe 09:08:20.0 |
| 09:18:47.3Z | 352.56 MB | ≈3.8 MB | The 09:08:18 connection ended client_reset 09:18:54.1 |
| 09:56:01.3Z | 13.91 MB | ≈2.5 MB | Preceded by a full reopen with no hub call: head 09:54:44, a 5 MB tail read in 4.2 s. Then the app's own `/sources/<movie>/start` at 09:55:13 (journal; no stop before it, so the app's retry, not the user). Then a 5 MB tail read 09:55:39 taking **17.0 s** (the same read took 0.6-0.7 s at 09:50-09:51). The 09:51:39 connection ended broken_pipe 09:56:18.7 |
| 10:10:50.4Z | 146.55 MB | ≈0.8 MB | The 09:56:01 connection ended broken_pipe 10:10:53.9 |

The player's settings (da340162 MainActivity.kt 16564-16620): a media3 DefaultHttpDataSource with default 8 s timeouts and a 15-30 s buffer. A reopen "a little behind" is that player retrying after a stalled read.

**The companion's journal:**
- ±60 s of 09:06, 09:08, 09:18 and 10:10: nothing but the diagnostics keeper's local status read once a minute. The TV box made no call to the hub while a movie played (A4).
- At 09:55:13: the TV box's `/sources/<movie>/start` and the overlay line `path=no-peer peer_ready=False`.
- Overlay lines printed on movie starts: 08:24:53 relayed, 08:25:53 direct, 08:26:08 relayed, 08:27:10 direct.
- The recovery log (`logs/games/native_stream_recovery.log`) for 06:56-10:30Z: only cast target_on/target_off rows as the menu came and went. The companion did nothing else with the TV box.

**The overlay** (the hub's per-minute overlay samples, `~/privyhub_diag/2026-12-06/samples/overlay.jsonl`; path, peer_ready and peers online; the samples do not name the peer):
- 09:05-09:06: 2 peers dropping to 1, path direct (another node left; the TV box's stayed).
- 09:08: no change, direct.
- 09:18: **relayed**, back to direct 09:19.
- 09:53: **relayed**. 09:54-09:55: **no peer at all** (peers 0) while the movie was playing. 09:56: direct.
- 10:10-10:11: direct. 10:12: **relayed**. 10:14-10:21: **no peer**. 10:22: relayed. The 10:10:50 break is about 70 s before the 10:12 flip.
- Also in the night: 08:19 relayed, 08:24 no peer, 08:35 relayed. These fall in M3's last minutes and around the M4 start (the user's own seeks, per the read line).
- 06:51-06:55: direct throughout. Peers went 1 to 2 at 06:51 and back to 1 at 06:55.
- The Tailscale service's own journal (`tailscaled`) **cannot be read without sudo**. So "did it rebind" is not answered beyond these samples.

**Kernel log:** cannot be read without sudo (`journalctl -k` shows only the user's entries, and `dmesg` is refused). sysstat `-n EDEV` 06:40-10:30Z (local 01:40-05:30): **no** interface errors or drops on the wired port or the overlay.

**The movie drive:** USB, spinning, exFAT, read-only, behind autofs with timeout=0 (never unmounted on idle). sysstat `-d` for it, every 10 min 07:00-10:20Z: 0.6-1.3 reads per second, 82-169 kB/s, await 14-32 ms, 0.1-1.5% busy. Never at zero during a movie, so it never spun down mid-movie. Power control for the drive and its USB device is "on" (no autosuspend). Its own sleep timer (hdparm) **cannot be read without sudo**. Mount and reset events would be in the kernel log, which needs sudo.

**Hub load, memory and temperature:**
- sysstat `-q` 07:00-10:30Z: load 0.02-0.29, nothing blocked.
- sysstat `-r`: 16-31% memory used, 10-12.5 GB available.
- Temperature is sampled only during games (`logs/games/host_resource_samples.jsonl`): 44-52 °C, load 0.3-1.7 during 06:40-06:55. No temperature recorder ran during the movies.

**Scheduled jobs:**
- sysstat-collect every 10 min: the sample nearest 10:10:50 was at 10:10:08, 42 s before. It is a one-sample job.
- anacron hourly near :30.
- e2scrub_all and xfs_scrub_all, weekly: 08:10:4xZ, not within 60 s of any break.
- apt-daily-upgrade 11:09Z, man-db 11:10Z, apt-daily 13:46Z: after the movies.
- logrotate, dpkg-db-backup, exim4-base, sysstat-rotate: 05:00-05:07Z, before.
- User timer privyhub-session-review: daily 16:37Z.
- No user crontab. /etc/crontab runs cron.hourly at :17, and that directory is empty.
- Nothing ran at the break minutes.

## A3 — is the movie server inside the companion?

**No.** It is a separate child process, `companion/range_server.py`, launched by the companion (privyhub_service.py ~1105-1160), with its own log (`logs/server.log`). Its code is unchanged since b938db2d.

The companion's answers during the movies: the only callers were the diagnostics keeper (one local status read a minute) and, 06:51-06:55 and 14:05Z on, the devices. **Answer times cannot be read:** the access rows (journal) carry the second of the request but no time taken, so "any answer slower than 1 s" is not found / not recorded.

Indirect sign: the TV box's 1-per-second poll and its 2-second heartbeats kept their rhythm whenever the menu or a game was up (A4). A slow hub answer would have shown as gaps in a timer that waits on its answer.

## A4 — the TV box's calls, per minute

12-06 (companion journal, access rows):
- **06:51-06:54:** menu polls 22-40 a minute, mixed with three game sessions. In games, heartbeats ran at 0.48-0.49 a second with one 5 s gap at 06:54:18 (the desync it reported). Polls stopped during games, by design (da340162 MainActivity:16672).
- **06:55-07:00:** polls 23, 60, 4, 0, 58, 1, with movie starts at 06:55, 06:57 and 07:00.
- **07:01-08:23: no calls at all.** M3 was playing.
- 08:24-08:27: stop and start calls, polls 3-52.
- **08:28-09:45: none.** M4 was playing.
- 09:46-09:51: six movie starts and stops, polls 18-47 a minute with 5-14 s gaps at each movie start.
- 09:55:13-09:55:23: 10 polls and one start (the app's retry).
- **09:56-14:04: none.**
- 14:05-14:15: 60 a minute steady.

12-05 00:11-00:43Z:
- At the menu: 60 a minute, gaps never over 3 s.
- In games: heartbeat and cast-status 30 a minute each (0.49 a second).

| | 12-05 00:11-00:43 | 12-06 06:51-07:00 and 08:24-09:56 |
|---|---|---|
| Menu poll rhythm | 0.99-1.0 a second, no gap ≥3 s except 1 | 0.72-1.0 a second, gaps of 4-15 s only at movie starts |
| Game heartbeats | 0.49 a second | 0.48-0.49 a second, one 5 s gap |
| During a movie | (no movie) | no calls: the poll is off while a video plays (MainActivity:16672) |

So the hub saw no stopped timers on the box outside the moments the app was opening a movie.

## A5 — what an app that does not know the switch receives now, and what da340162 does with it

Hub side, from the code (read: e7cc1dbf plus the working tree, against b938db2d):
- **`status` and `details`:** one new key, `cast.switch`, whose value never changes while the companion runs: `{"v":1,"fail_fast":1}` (games.py 3467-3468, 3511-3512; switch.py 185). Nothing else changed.
- **`cast-poll`:** answered by the same broker as on 12-05 (cast.py 267-291). SWITCH only notes whether the poll carried `sw=1` (switch.py 295-303). The notice's growing `age_s` was already there on 12-05.
- **B343 (cast.py 189-205):** log rows only.
- **B372 (uncommitted, switch.py 331, 619-645):** changes only `cast-targets?all=1`, which only a switch-aware app asks for. The old app's `cast-targets?class=` is unchanged (cast.py 293).
- **`cast-switch` (new):** refuses with no_game, needs_update, owned_here or busy. Going ahead sends the first device a "Moved to <name>" notice (switch.py 454-501).
- **Owner gate (switch.py 333-352):**
  - Heartbeat, desync or ready from a device that neither owns nor receives the game: `{"ok":true,"ignored":"not_owner"}`.
  - Owner-only calls (save, load, disc and so on) from another device: refused with "This game is playing on …".
- **SWITCH_FAIL_FAST (switch.py 584-605):** a failed move sends `move_failed` with Resume to the first device at once.
- **Not in any answer:**
  - STALL_STALE: the hub's reaction to the stall signal (stall_signal.py 168-175).
  - PS2_READY_CHECK and PS2_BOOT_WAIT: PS2 start and load timing (ps2_session.py 665-668, 706-754; emulator_manager.py 7764-7771).
  - The uncommitted B366/B367/B370 code sits behind INFLIGHT or WARM, which were off.

da340162 (git show, read-only):
- **Menu poll:**
  - A 1-second tick on the main looper (MainActivity 17093-17099). The HTTP call runs on `networkExecutor`, one thread shared with catalog calls (137-138, 17109; 60 s read timeout, 305).
  - On the main thread: `onPollOk` does nothing. `castOnPickup` runs once per request (17137-17138). `castOnNotice` shows a notice once per kind, request and text (17175-17177; Cast.kt 190). `age_s` is not part of that key, so there is **no repeated notice**.
  - **No redraw, list rebuild or picture reload on a good poll.**
- **`status`:**
  - Not on a timer. It is read on resume, on refresh and on actions (17031-17034); while a game is unpaused, up to 4 reads 350 ms apart (13651-13667).
  - `castReadOffer` reads only `cast.paired` (17069-17073). The listener compares old with new (Cast.kt 88-95). The new `cast.switch` key is never read.
  - The banner that decodes the paused-frame picture on the main thread (15771ff, 15854ff) runs only on those occasional reads.
- **One possible loop:** 3 failed polls in a row lead to a status read and a listener restart (Cast.kt 112-119; MainActivity 17084-17086, 17125). That repeats only if polls keep failing. Nothing new makes `cast-poll` fail, and the hub's rows show the polls answered 200 at their usual rhythm.

**Answer: no.** By the code, the hub's new answers give the old app no extra main-thread work per poll. The one caveat, inferred: while a switch pauses, saves and stops, the broker's lock is held (switch.py 490-503, cast.py 503-509), so the app's single network thread waits. That slows catalog calls, not the main thread, and only during the three pulls 06:51-06:54.

## A6 — the movie path, and the three failed pulls

**Movie path: NO.** range_server.py, vod_log.py and privyhub_service.py are unchanged since b938db2d. No kept line, no B372 and no uncommitted file refers to range serving or movies. switch_warm was off.

**The three pulls** (`logs/games/native_stream_recovery.log` and `.log.1`, with the journal's access rows):

| Pull | Phone's switch | TV box's own stop | Phone launch / stream start | Phone's own stop | Then |
|---|---|---|---|---|---|
| 1 | 06:51:47.5 | 06:51:48.7 | 06:51:48.9 / 06:51:50.2 | 06:51:51.1, ruled `stream_not_owner` | busy ×4 (06:51:58-06:52:17); `cast_failed` 06:52:32.6 (45 s) |
| 2 | 06:53:30.3 | 06:53:31.8 | 06:53:31.7 / 06:53:33.1 | 06:53:33.9 | busy ×5; `cast_failed` 06:54:15.5 (45 s) |
| 3 | 06:54:24.2 | 06:54:29.6 | 06:54:25.7 / 06:54:27.1 | 06:54:28.2 | the TV box's stop came after; `cast_failed` 06:54:39.0 (15 s) |

- **The phone's stream showed a picture and then ended by itself.** It never sent `native-stream-ready`. Its reports (decoder sessions 06:51:51, 06:53:33, 06:54:28; phone build eaacd12f, path its own connection, direct) show 1.9 s and 86-100 frames drawn, with no end reason recorded.
- The TV box's stop came *before* the phone's stream started in pulls 1 and 2, and *after* the phone's stop in pull 3. So the hub's rows do not show the old box's stop killing the phone's stream.
- Why the phone closed is **not in the hub's records**. A candidate from the code: the phone's build closes its screen 1.2 s after a start it reads as refused (eaacd12f Cast.kt 329).
- Ownership stays with the TV box until the phone's ready (cast.py 362-366, 517-547). The phone never sent it, so:
  - its stop was ruled "not owner";
  - the move stayed open;
  - "busy" (switch.py 465-468) means "an earlier move is still open". Busy waits for the phone's ready, the 45 s bound (MOVE_S, cast.py 48, 220-222), a FAIL_FAST "failed" answer, or the game being ended.
- The 45 s closes are that bound. The 15 s close of pull 3 is **not tied to a cause**: the phone sent no `cast-answer`, and the 15 s HOLD_S applies only to a Play-on cast and logs as `cast_timed_out`.
- The old build's part: it handles a "moved" notice by leaving its stream screen, then `finish()`, then `native-stream-stop` (da340162 NativeStreamActivity 697-729, 744-760, 1505-1508). With INFLIGHT off, that stop is still the owner's.

## Part B — the TV box (read only, 17:50-17:52Z)

**Reach:** by the standing rule (adb on 5555 through the TV box's Tailscale app, `handoffs/ONN_INAPP_COST_TASK.md`). It answered "device", over a relayed path. Disconnected afterwards. No install, setting, key, touch, start or stop.

**State:**
- Up 12 min at 17:50:11Z. Boot reason "cold": a power-off and on, not done by this session.
- The PrivyHub app's process started 17:46:44Z.
- In front: the TV's own home screen, not PrivyHub. No movie or game playing.
- **Last night cannot be read on the box.** The restart cleared its log: the oldest dated line is 17:37:57Z, and the main and system buffers are 256 KiB each. It also cleared the app's state and the `debug.privyhub.*` properties, which are all empty now, including frame_pace.

**App version, read back:** da340162 / 413, last updated 2026-12-04 19:02 (box clock).

**Memory:**
- Total 1.88 GB. Available 765 MB. Swap (zram) 311 MB in use 12 min after boot.
- PrivyHub: 132 MB RSS, 63 MB PSS, Java heap 3.4 of 4.5 MB.
- The five largest others (RSS): the system 276 MB, the TV's home screen 198 MB, the Tailscale app 170 MB, two Google services 150 and 146 MB.
- The box closed background apps for memory at 17:38 (boot) and 17:45 (8, as the Tailscale app came up), but not PrivyHub.

**Processor, 30 s at 17:51:24-17:51:54, the home screen in front:**
- 116% of 400% busy (62 user, 46 system).
- The TV's home screen 48%, the screen compositor 27%, the graphics composer 7%, a frequency governor thread 6%, the Tailscale app 0.4%.
- PrivyHub 0%. All its threads were idle, including its own-connection threads (`overlay-net`, `overlay-gate` ×3, which are running).

**Temperature:** thermal status 0 (none), CPU sensors 32 °C and 53 °C (thermal service; the raw zones are refused).

**Storage:** /data 2.8 GB free of 4.8 GB.

**PrivyHub's log since 17:46:44** (45 lines, all in minute 17:46, then two small memory collections at 17:50):
- `PrivyHubOverlay: start path=overlay_in_app why=lan_silent`, `route given=true`, `state=ready conn=relayed` at 17:46:50. **The app chose its own connection even with the Tailscale app on.**
- `Failed to load source catalog` at 17:46:47, 3 s before that connection was ready.
- Skipped frames, the worst minute 17:46: "Skipped 81 frames" (17:46:47.8) and 33 (17:46:48.4), and one 1.9 s frame ("Davey! duration=1881ms"), all during the app's start.
- No skipped frames since, no main-thread stall line, no crash.
- No cast, poll or movie-retry lines: those are not written to the system log by this build, or nothing happened.
- Box-wide, only 5 skipped-frame lines since boot, all at app starts (the Tailscale app's worst: 93 frames).

**What was using it up, in one line:** right now nothing; the box is fresh from a restart, sitting at its home screen. Last night's load cannot be read because the restart wiped it. Reading it during the movie test with the setting unticked (line 6) is what is still open.
