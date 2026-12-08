1. **B433 cause:** the TV box's game was on screen 1.2 s after its stream start, but a join's gate then wanted two clean ticks in a row. Each tick needed no new dropped frame, an empty decoder queue and a small output gap. The TV box's slower decoder failed those for about 4 s, so its "ready" came about 5.2 s after the stream start.
2. **B433 built (app, `debug.privyhub.join_first_picture`, new):** a join says ready at its first picture, once the gate's wait list is met. A fresh start and a link recovery keep their ticks. Expected press → play about 2.2-2.5 s against 6.2 s. Only the TV box can show it.
3. **B434:** the TV box *did* use the kept index: only 760 bytes of the index's place came from the hub. The 4.3 s with no read fell between the file's head and that read, and the rows cannot say what the box did then. **Not singled out.** Built: the movie report now carries the player's own stages, and the read ahead keeps 64 KB more, which saves the one extra hub read every start made.
4. **B435:** the "1.1% before the game" was a 16-minute average with the app mostly out of front. Every full menu minute on the TV box with its own connection up read 11-20% all day, before games as after them. **Nothing is left over from a game; not singled out.** Built: the beat names the threads that use the processor, says what time window its share covers, and counts any stream threads left on the menu.
5. **B436:** the phone's 21 and 8 stall signals were each one unbroken stall at the end of its session: its game had moved away, and the signals were not caused by a change of path. The path's flips are real readings of the in-app node's own path (5-s sampling), not something the app does, and their cause is not singled out. The missing changes had two causes: every reader cleared one shared list, and the hub cut a movie record's changes one level too deep. Both are fixed. The beat now also says whether another VPN app is up (and whether it is the Tailscale app) and whether wifi and mobile are both up.
6. **B437 built (app, `debug.privyhub.switch_quiet`, new):** once told its game moved, a stream screen sends no stop, heartbeat, ready, stall or bye datagram. It still sends its own report.
7. **B438 built (hub):** a row's Stop or Restart said on the poll now writes its "told" row, once per call, under PRIVYHUB_MOVIE_MOVE. One access row goes on a journal line, under PRIVYHUB_ROWS_MORE.
8. **The hub needs one restart** for `device_diag.py`, `movie_move.py` and `rows_more.py`. No new line: the 37 stay. **One device build for all three** carries queues DI to DP.
9. **Tests:** hub 10 new, three runs 10/10, mutations 6 of 6 caught; old hub suites that load a changed file, 8, all OK. JVM 15 new, three forced runs 15/15; the whole JVM suite 878/0.
10. Nothing adopted, installed, restarted or committed. No device, adb, APK or emulator was used. Session B, read line 23:16:00Z, done about 23:40Z, inside the 90 minutes. Every mark was met.

---
memory_schema: 1
as_of: 2026-12-08
status: BUILT, not adopted, not installed, not committed — queue DP (session B), B433-B438
---

# B433-B438 — the TV box's starts and menu; the phone's path (queue DP, 2026-12-08)

All times are Z on 12-08. The sources are the sitting's read (`MOVE_SITTING_2_2026-12-08.md`) and the hub's own files: the TV box's and the phone's game reports in `logs/games/decoder_sessions/`, `logs/device_health.jsonl`, `logs/movie_sessions.jsonl`, `logs/vod_range.jsonl`, and the companion's journal (queried in UTC). No address, name, title, game id or movie hash is written here.

## B433 — the TV box says "ready" when its picture is there

**Evidence.** The TV box's game report for the 22:51:59 switch:
- clean key frame at 858 ms and first video output at 1,183 ms, both after its stream start;
- audio's first write at 596 ms;
- `fast_ready_releases` 0;
- the decoder's queue reached 4, with 36 overflow drops and 22 late-output drops over the session;
- 118 slow events of 50 ms or more, the worst between 1,162 and 1,230 ms (codec 160-232 ms);
- after that, output gaps of 92-156 ms at 1.4, 1.8, 2.3, 3.0, 4.4, 5.0 and 5.2 s, and the app's queue at 1-4 on many of them.

The hub's rows put the stream start at 952 ms and the resume at 6,121 ms after the press; `native-stream-ready` came at 22:52:06.030.

**Cause.** `requiredCleanTicks()` on a warm join is 2 (B363), looked at every 250 ms (B369). `updateStabilization` counts a tick as clean only if:
- a new frame was rendered;
- no new dropped or overflow frame;
- the decoder's queue is 0 at that instant;
- 45 fps or more;
- the latest output gap is at most 120 ms;
- receive-to-decode is at most 150 ms.

Any miss resets the count to 0. The TV box's Realtek decoder settles slowly: a queue of 1-3 and gaps over 120 ms kept resetting it for about 4 s, though the picture was on screen. The tablet's and the phone's decoders meet the same checks at once (move 1: 1,675 ms in all).

**Built**, under `debug.privyhub.join_first_picture` (new, on unless `0`, listed in `DEBUG_PROPERTIES`):
- on a join (`EXTRA_CAST_MOVE`), not a link recovery, `JoinReady.releaseAtPicture` releases at the first tick where:
  - the gate's whole wait list is met (host metadata, receiver, decoder, no IDR wait, host audio, host controller);
  - this stream's decoder has rendered a frame;
- the check sits after the wait list's return and before the clean-tick baseline. The ticks, the stall ask (B373) and every counter go on after "ready" as before, and the fall-back bounds end at the resume, as B374 has it;
- a fresh start keeps 6 ticks and a recovery keeps 3;
- `0` puts back the join's gate.

**The stages: the 22:51:59 switch, and what it would now have** (ms after the press; the "now" column is estimated, not measured):

| stage | 22:51:59 | now (expected) |
|---|---|---|
| told · paused · joined · one call | 0 · 136 · 136 · 144 | the same |
| kept (`ok`) · warm | 670 · 946 | the same |
| the TV box's stream start | 952 | the same |
| its clean key frame / first video output | ~1,810 / ~2,135 | the same |
| ready sent | ~6,080 | ~2,135-2,385 (the next 250-ms look) |
| resume waited · done | 6,121 · 6,156 | ~2,200-2,450 · ~2,250-2,500: **under 3,000** |

**Not shown.** Only the TV box can show the milliseconds. It cannot show whether its first picture comes before the host's audio and controller words (the release waits for those, unchanged), or whether play right after the release looks rough while the decoder settles. The report's stalls and `shown_pace` will say that.

## B434 — the TV box's movie start

**Evidence** (`vod_range.jsonl`, 22:53:14 onward):
- the head: no range, 14.754-15.269, closed by the box;
- **3.8 s with no request from the box** (no `media-check`, no range row; its polls go on every second);
- 19.062: from byte 1,079,639,648 (178 ms on the hub);
- 19.335: from byte 48;
- 19.755: the place;
- the TV box's first picture at 6,618 ms by its own clock.

**The kept index was used.** The read ahead had kept the index from byte 1,079,640,408. Two complete 8.28-MB reads from that byte at 22:52:38-41 were the phone's and the TV box's while the tablet played. The box's report shows its read at 1,079,639,648 ending at 1,079,640,408, 760 bytes in. It then jumped back to byte 48 (`reopen_behind` 1,079,640,360), so the 8.28 MB after came from memory. The phone did the same (760 bytes, then its place). Bytes before the picture, by the rows: about 6.4 MB on the wire, mostly the socket's read ahead of reads the box closed early. Before queue DL it was 11.4 MB. The report's `bytes_read` (3.8 MB by 30 s) counts only network reads.

**Cause of the 4.3 s: not singled out.** It falls before the index's read, so it is not that read and not its parse. The reads' wrapper (`followFallback`, the identity's `media-check`) waits on nothing between reads, and the hub answered every read within 515 ms. The head-to-next-read gap was 0.35 s on the phone, 1.35 s on the tablet and 3.8 s on the TV box: work on the device's own processor, but the rows cannot name it.

**Built:**
- **(a) The player's own start stages in the movie report**, under `debug.privyhub.movie_report` (B392's property and its record):
  - `record.start.opens`: each read before the picture, with its ms, `head` / `mid` / `far`, and `mem` (the kept index served it);
  - `tracks_ms` (the index parsed);
  - `decoder_ms` and `decoder_init_ms` (the player's own measure of making its video decoder);
  - `picture_ms`.
  - Memory reads are now seen too, through `MovieIndex.onHit`.
  - The next TV box start will say which of these the seconds sit in.
- **(b) The read ahead keeps 64 KB before the index's place** (`MovieIndex.keepFrom`, under `debug.privyhub.movie_move`, B428's own code), so the player's first index read (760 bytes before the place on every device) comes from memory too. By the rows that is worth one hub read: on the TV box a `media-check`, then 178 ms. It costs 64 KB more in memory.

**Not built**, because the evidence does not name them:
- keeping the parsed index;
- an earlier first frame;
- making the player and its decoder while the box is the target.

The stages above are what would show whether any of them is worth it. The report's stalls stay the judge.

**Not shown:** all of it on the TV box.

## B435 — the TV box's menu with nothing playing

**Evidence** (`device_health.jsonl`, the TV class, menu minutes):

| | menu-minute shares |
|---|---|
| 06:35-06:47 | 13-19.7% |
| 17:35-17:52 | ~20% |
| 20:01-20:09 | ~12.5% |
| 20:27-20:35 | ~14.7% |
| 22:51:34 (before the TV box's game at 22:51:59) | 11.4% |
| 22:55-23:03 | 11.0-11.6% |

In every one of those minutes nothing was drawn (`frames.drawn` 0) and the main thread's pings ran at the full ~595 a minute. The 1.1% at 22:50:34 is the share since the previous gather at 22:34:35. For most of those 16 minutes the app was out of front and its own connection was not running (`own: not_running` at 22:34). The two other low readings are the same kind: 0 at 17:27 is a first beat, and 4.4 at 06:18 is a first minute.

**Cause: not a leftover of the game, and the steady cost is not singled out.** It is the same before and after games, all day, with the app's own connection up. The in-app node runs inside the app's process, so its share is in the app's figure. So do the 1-s poll and the watchdog's 100-ms ping. The beat cannot split them yet. Read too:
- queue DK's warmed decoder is made, stopped and released, and nothing is held (`MoveFast.prewarm`);
- queue DL's read ahead is one thread that ends.

**Built**, under `debug.privyhub.device_health` (the beat's own property; nothing that runs was changed):
- `cpu.window_s`: how long the share covers;
- `cpu.threads_top`: the five largest thread groups by share of one core. Names are reduced to words: lower case, digits as "n", so Go's threads read as the process's short name;
- `stream_threads_left`: on the menu, how many of the stream screen's own threads are alive. A JVM test checks that every thread the stream screen and its decoder start is counted.

The rule this sets: 0 on a menu beat. A beat within a few seconds of a close may still see the stop's upload thread.

**Not shown:** the TV box's split by thread.

## B436 — the phone's connection, taps and stall signals

1. **The reading.** The app's word is the in-app node's own status: `direct` when the node has a confirmed direct path to the hub (`curAddr`), `relayed` when it has only a relay. The health block samples it every 5 s, so "every five seconds" is the sampling, and the path did change. The phone's game report at 22:52:01 lists not running → direct → relayed → direct, 5-10 s apart. Its path pings to the hub failed 1 of 5 and 3 of 10 in its two games (the tablet and the TV box: 0). The app does nothing on a change: no socket is rebuilt and no request is dropped or held (`connPoll` only notes it; ConnFallback acts only on `no_peer`). **Why the phone's direct path lapses is not singled out**:
   - its screen showed a VPN key, so some other VPN app was up;
   - with one up, the in-app node's own traffic may ride on it;
   - nothing on the hub can say which. The new fields will.
2. **The 7-12.6-s taps.** The hub's journal in the sitting has no request over 3,878 ms (a launch); every phone row ends in at most that. The device's `tap_worst_ms` is timed from queued to answered on the presses' single thread, so a press waits behind the one before it. The worst minutes were 22:52:00 (12,559 ms) and 22:54:01 (12,138 ms), exactly the minutes with four path changes, and 4,513 ms in 22:53:00 with none listed. The time was spent on the device's side or on the path, not on the hub's; which press it was is not recorded. **Not singled out; no time limit or retry built** (a retried launch is not safe without knowing it).
3. **The stall signals.** `stall_signal_stalls_sent` 21 and 8 with `ends_sent` 0: one stall each, 50 ms a datagram, never ended — about 1.05 s and 0.4 s at the very end of each session. These are the seconds after the phone's game moved away (the warm switch stopped its packets) and before it was told. That is a real gap in what it received, not a change of path. This hub has no PRIVYHUB_STALL_SIGNAL line, so it counted them as bad controller packets and did nothing. Built under B437: none after the notice.

**The missing changes, both fixed:**
- **app** (`DeviceHealth.ConnLog`, under `device_health`): the beat, a game's report and a movie's report each take the changes since their own last take. Before, one take cleared the list for all. The live reading is noted before each take, so the list ends where `own` is, and each take counts `to_relayed` / `to_direct`;
- **hub** (`device_diag.py`, under PRIVYHUB_MOVIE_REPORT): a movie's record holds the health block one level down. At the scrub's depth every change was dropped (`record → health → connection → changes → a change`). The movie's record now gets one level more; the beat's row and every other row keep today's depth.

**Built, always** (under `device_health`), in `connection.net` on the beat and both reports:
- `other_vpn` (yes or no);
- `other_vpn_is`: `none`, `tailscale_app` (every VPN holds a 100.64.0.0/10 address, the Tailscale app's range) or `other`, and never a name;
- `wifi_and_mobile` (a non-VPN wifi network and a non-VPN mobile network both up).

**Not shown:** all of it on the phone.

## B437 — a device stops talking once its game has moved

**Evidence:**
- after move 1 the phone sent its stop at +13.2 s and a stream heartbeat at +23.5 s;
- after move 2, a heartbeat at +0.4 s and its stop at +1.8 s;
- all were refused `not_owner`.

The stream screen's stop thread posts the report, then `native-stream-stop`, whatever the close. The phone's path was changing then, so the requests landed late.

**Built**, under `debug.privyhub.switch_quiet` (new, on unless `0`):
- at a "moved" close (`closeOnNotice`, which also takes a not_owner read as the notice), the screen sets `movedQuiet` and the stall monitor's `quiet` before its toast;
- from then on it sends no `native-stream-stop`, no `native-stream-heartbeat`, no `native-stream-ready`, and no stall, end or bye datagram;
- the session's report still goes to the hub's diagnostics;
- its local clean-up is unchanged;
- an "ended" notice (B431) is not this: its acknowledgement stays.

**Not shown:** a request already in flight at the notice still lands. Only the devices can show this.

## B438 — small rows

- **The told row** (`movie_move.py`, under PRIVYHUB_MOVIE_MOVE). The holder's poll hands a row's notice too (`movie_notice`), and only the beat wrote `movie_remote_told`. At 22:53:45 the first Restart was said on the TV box's poll and replaced by the second before its beat. Now whichever channel says it first writes the row, once per call (`via: poll` or `beat`).
- **One access row a line** (`rows_more.py`, under PRIVYHUB_ROWS_MORE). The service's row is a `print()`, which writes its text and its newline separately, and two request threads interleaved (22:50:14.839). The ` ms=` wrapper now writes each row under one lock.

## The files

- `PrivyHub/app/src/main/java/streaming/JoinReady.kt` (new)
- `PrivyHub/app/src/main/java/streaming/SwitchQuiet.kt` (new)
- `PrivyHub/app/src/main/java/streaming/MovieStart.kt` (new)
- `PrivyHub/app/src/main/java/streaming/NativeStreamActivity.kt`
- `PrivyHub/app/src/main/java/streaming/StallSignal.kt`
- `PrivyHub/app/src/main/java/streaming/DeviceHealth.kt`
- `PrivyHub/app/src/main/java/streaming/DeviceHealthAndroid.kt`
- `PrivyHub/app/src/main/java/streaming/MovieIndex.kt`
- `PrivyHub/app/src/main/java/streaming/MovieReportAndroid.kt`
- `PrivyHub/app/src/main/java/MainActivity.kt` (one line: the movie report's analytics listener)
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt` (two new properties)
- `PrivyHub/app/src/test/java/streaming/B433B437TvStartsPhonePathTest.kt` (new)
- `companion/device_diag.py`
- `companion/movie_move.py`
- `companion/rows_more.py`
- `tests/b433_dp/test_b438_rows.py`, `tests/b433_dp/test_b436_movie_record.py` (new)
- `docs/memory/evidence/B433_TV_STARTS_AND_PHONE_PATH_2026-12-08.md` (this)
- `docs/memory/handoffs/QUEUE_2026-12-08DP.md`
- `docs/KNOWN_ISSUES.md` (one inserted line)
- `logs/b433_git_status.txt` (ignored by git)
- `docs/memory/handoffs/SESSION_B_STATUS.txt` (one appended line)
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-08DP.md`

The code files' sha256, before → after (the first 12 hex):

| file | before → after |
|---|---|
| `MainActivity.kt` | `048987f45df9` → `04e0649cd580` |
| `BuildIdentity.kt` | `e153f9274ab6` → `5158f2f33b69` |
| `DeviceHealth.kt` | `7e0bdd86879b` → `e686471d6d7c` |
| `DeviceHealthAndroid.kt` | `581fce52d9b7` → `795c43e60e72` |
| `MovieIndex.kt` | `4bc155ac8dea` → `7a7b96e9fd9c` |
| `MovieReportAndroid.kt` | `5e7d85f4d10e` → `a58371dfb86d` |
| `NativeStreamActivity.kt` | `c63959622ecb` → `edd0e569f85f` |
| `StallSignal.kt` | `5d6b22166bb0` → `4bbd34cb883b` |
| `device_diag.py` | `12b39a600aa0` → `8a266debc210` |
| `movie_move.py` | `c06087bbac53` → `784be4eb4c7c` |
| `rows_more.py` | `3decfa052a41` → `5fe0b949c113` |
| `JoinReady.kt` | new → `1c470de21868` |
| `SwitchQuiet.kt` | new → `ed4fe81161ba` |
| `MovieStart.kt` | new → `5ec74476c6fb` |

`git diff --check` is clean.

## What the device builds must contain, and what the hub needs

**One build for all three devices** (TV box, phone, tablet), carrying queues DI to DP together:
- DI-DO's app work, as committed;
- B433's `JoinReady` at the join's gate;
- B437's `SwitchQuiet`;
- B436's per-reader changes and `connection.net`;
- B435's `window_s`, `threads_top` and `stream_threads_left`;
- B434's `record.start` and the 64-KB lead.

The two new properties need no setting: both are on unless `0`.

**The hub: yes, one restart of the companion**, for `device_diag.py` (the movie record's depth), `movie_move.py` (the told row) and `rows_more.py` (one row a line). **No new line:** they run under PRIVYHUB_MOVIE_REPORT, PRIVYHUB_MOVIE_MOVE and PRIVYHUB_ROWS_MORE, already among the 37.

**Order does not matter:**
- an old build on the new hub sends what it sent;
- a new build on the old hub has its new keys kept in the beat. The movie report's changes are kept only after the hub's restart.

## Tests

**New hub tests:** `tests/b433_dp`, 10 tests, three runs with no bytecode, 10/10 each:
- two Restarts, the first said on the poll: two told rows (`poll`, `beat`);
- poll then beat: one row;
- the beat alone, as before;
- a told row names no device;
- 40 threads' access rows, one a line, with the line;
- without it, the rows run together (the control);
- the movie record keeps its changes, `net` and `start`, and a name is still dropped;
- the beat's and every other row's depth unchanged;
- without the lines, neither module runs.

**Hub mutations**, on a scratch copy of `companion/` and `tests/` (outside the tree). Every anchor matched exactly once, and the restored copy passed. **6 of 6 caught:**
- M1: no lock;
- M2: no told row on the poll;
- M3: a told row each time;
- M4: no told row on the beat;
- M5: the movie record at the beat's depth;
- M6: every row one level deeper.

**New JVM tests:** `B433B437TvStartsPhonePathTest`, `B434B435StartStagesThreadsTest` and `B434IndexLeadTest`, 15 tests, three forced runs (`--rerun`), 15/15 each:
- B433: the rule's cases, and the check's place in `updateStabilization`;
- B436: each reader's own changes; a long minute's list and count; the networks' words; the wiring;
- B437: only "moved" silences; only the report may go; a quiet monitor sends no stall, end or bye; the wiring;
- B434: the stages; memory and network reads; the wiring; the kept copy covers the 12-08 read;
- B435: a `/proc` stat line; the name groups (never a digit); the share by thread; every stream-screen thread is counted.

**The whole JVM suite once**, after the last change: 878 tests, 0 failures.

**Old hub suites that load a changed file** (a search of `tests/` for `rows_more`, `movie_move` or `device_diag`, plus `b431_do`, which loads B429's rig): 8 suites, all OK (`b388_df` once after each of its two changed files):
- `b388_df` (38);
- `b397_dg` (34);
- `b407_dh`, `b411_dh` (24), `b417_di`, `b428_dl`, `b429_dm`, `b431_do`.

`b397_dg` and `b411_dh` print after their result line; each was run again alone to read it. `b411_dh` writes its index into its own temporary folder; the hub's index was last written at 22:52:27Z, by the hub.

**Left outside the tree:**
- the mutation scratch `~/b433_mut.*`. A removal of it was refused, so it is left;
- `~/b433_runs/`: the runs' output, and 21 `b436_*` folders from this queue's first runs of `test_b436_movie_record.py`, before it had its `tearDown`; it now cleans its own.
- Nothing else was deleted.

## Redact check

This record, the queue file, the tests and the new code hold no address, MAC, network name, endpoint, serial, pad id, title, movie name or hash, game id, path on a device, key, token, device id, device name or sign-in link. Devices are named by class only. The byte offsets are positions in a file. The thread words are code names, reduced (`threadGroup`). The new beat fields are booleans, three fixed words and numbers, and the hub's `scrub` still drops a `name` key (tested).

## The checks

**At the start (23:16:00Z):**
- HEAD `b0f989ab`; "Queue DO" at `674abce0`;
- `git status --short` was empty.

**The companion, at the start and at the end:**
- 37 `PRIVYHUB_` lines;
- the same process since 22:35:49Z, 0 restarts, one companion;
- no drop-in newer than queue DO's file.

**Untouched:** the session-review timer, the self-heal timer and `link-watch.service`, which were running as expected. No unit was restarted, installed or enabled.
