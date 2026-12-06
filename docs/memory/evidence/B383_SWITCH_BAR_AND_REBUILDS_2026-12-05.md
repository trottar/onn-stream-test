B383-B387 (queue DE, session B, 2026-12-06 05:57-06:09Z; on the uncommitted tree at HEAD e7cc1dbf; nothing adopted, nothing committed, nothing installed, built for no device):
1. B385: a decoder rebuild after an ask waits for the decoder it replaces to finish its own release, and the next rebuild in the same ask waits for a first frame or 300 ms (`debug.privyhub.one_rebuild`, on unless 0).
2. Why three in 0.1 s (from the code): the receiver calls back at every SPS and every PPS (two calls per keyframe). After a join's ask the give-way wait is 0, and the new decoder was judged on the old decoder's frame count until the watch's next 250-ms tick. So each call rebuilt, up to the cap of 3.
3. B383: a close on a "moved"/"ended" notice hands the notice to the menu, which draws the bar from it in onResume, before its first frame. Its next reads confirm it or draw it again (`debug.privyhub.hand_notice`).
4. B384: a `not_owner` answer reads the hub's notice first. A move closes as the notice ("Moved to <name>"); a plain `not_owner` with no notice keeps its words (`debug.privyhub.not_owner_notice`).
5. B386 (read only): after each give-back the old stream kept running at 60 frames/s for 15 s. The RESUME's fresh start stopped it inside the start: SIGTERM, then a wait of up to 5 s. In the refused-pause case the start first ran its own pause (about 2 s, from the frame counts). No row times these steps.
6. B387: `SWITCH_3S_PROOF_TASK.md` amended, insertions only, marked "Queue DE (inserted)" (6 places, 29 lines); not run.
7. Tests: new `B383SwitchBarAndRebuildsTest` 11/11, three forced runs (`--rerun`); the whole JVM suite once: 95 classes, 694 tests, 0 failures. No hub file changed, so no hub suite was run.
8. Not shown by tests: the menu's first frame, what a real device's codecs and media server do, and B384 on a live move. Only a device run shows these.
9. The live hub: unchanged, 27 lines (none of SWITCH_INFLIGHT, SAVE_ASIDE, ONE_CALL, WARM), no unit restarted, nobody playing; no adb, no emulator, no device APK. Redact check: clean (see the end).

## Files this queue added or changed (for tomorrow's commit)

Added:
- `docs/memory/handoffs/QUEUE_2026-12-05DE.md` (the prompt's queue text, saved unchanged)
- `PrivyHub/app/src/test/java/streaming/B383SwitchBarAndRebuildsTest.kt`
- `docs/memory/evidence/B383_SWITCH_BAR_AND_REBUILDS_2026-12-05.md` (this record)
- `logs/b383_git_status.txt`
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-05DE.md` (written last)

Changed (all already modified in the tree by queues DB-DD; queue DE's parts are marked B383-B385):
- `PrivyHub/app/src/main/java/streaming/Cast.kt`: B383 (`HAND_NOTICE_PROPERTY`, `handsNotice`, `handNotice` / `takeHandedNotice`, `handedBar`), B384 (`NOT_OWNER_NOTICE_PROPERTY`, `notOwnerRead`, `answerSaysMoving`, `movedWords`), B385 (`ONE_REBUILD_PROPERTY`, `REBUILD_SPACING_MS`, `rebuildNow`).
- `PrivyHub/app/src/main/java/streaming/NativeStreamActivity.kt`: `closeOnNotice` (the B378 close, now handing the notice), `notOwnerSaid` (B384, the three `not_owner` callers), the cast watch read's end (the waiting `not_owner`), `buildHeldDecoder` (B385).
- `PrivyHub/app/src/main/java/streaming/AvcLowLatencyDecoder.kt`: **first changed by this queue** (it was clean at HEAD): `released`, set after the worker's `codec.release()`.
- `PrivyHub/app/src/main/java/MainActivity.kt`: `onResume` takes the handed notice; `castOnHandedNotice`.
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt`: three properties in `DEBUG_PROPERTIES`.
- `docs/memory/handoffs/SWITCH_3S_PROOF_TASK.md`: insertions only (B387).
- `docs/KNOWN_ISSUES.md`: one line inserted.
- `docs/memory/handoffs/SESSION_B_STATUS.txt`: queue DE's lines appended (an append-only log).

## B385: one decoder rebuild at a time

- **Why three inside 0.1 s:** `RtpH264Receiver.observeParameterSet` (line 2830) calls `onParameterSets` on every SPS and every PPS once both are known, so a keyframe gives two calls microseconds apart. `ResumeWatch.onJoinStall` sets `giveWayAfterMs = 0` (line 134). In `mayGiveWay`, `stuckSince` (line 155) compares the new decoder's 0 frames with the old decoder's `stoppedFrames`. That comparison stays true until the resume watch's next 250-ms tick runs `rebase(0)`. So every call in the burst gave way and rebuilt until `MAX_GIVE_WAY` (3) stopped it.
- **Now (on):** `buildHeldDecoder` (NativeStreamActivity.kt:5446) checks `Cast.rebuildNow` (Cast.kt:855) before the give-way. A rebuild waits while the decoder that the last give-way replaced has not set `released` (AvcLowLatencyDecoder.kt:803, after its worker's `codec.release()` and `StreamTeardown.codecReleased()`). The parameter sets that wait are kept for the build that follows. After a give-way, the next give-way waits until the new decoder shows a frame or `REBUILD_SPACING_MS` passes. The watch is rebased at the rebuild itself, so a rebuilt decoder that shows a frame is no longer taken for the stopped one. Each rebuild logs `decoder rebuild resets=N codecs_alive=N one_at_a_time=true`.
- **The bound between two rebuilds is 300 ms, a first frame ending it sooner.** Why 300: an ask's bound is `STALL_ASK_BOUND_MS` (1 s) and it may rebuild 3 times, so three rebuilds spaced 300 ms apart still fit (0.9 s). A hardware decoder that gets parameter sets and a keyframe normally shows its first frame well inside 300 ms. The loop bound is unchanged: 3 per ask, 2 asks per join.
- **What the code cannot settle:** `close()` already joined the worker (up to 1 s), and the worker releases the codec. So in proof 5 the app had very likely released the old codec before building the next. `reclaim … looper is gone, skip reclaim` reads as the media server freeing a codec whose app side was already gone. The server's release can lag the app's, so the spacing, not the release wait, is what keeps three builds from overlapping there. Whether a real device still logs `Released by resource manager` is part two's question (B387).
- **Off (`0`):** `rebuildNow` always says go, and the build path runs as in queue DD, plus one log line per rebuild.

## B383: the bar on the menu's first frame

- The stream screen's close on a notice (`closeOnNotice`, NativeStreamActivity.kt:804) calls `Cast.handNotice` just before its toast and `finishOnNotice` when `Cast.handsNotice` says so: on, and a "moved" or "ended" notice. Nothing is handed on any other close: Back, END, a refusal, the code, or `not_owner` words.
- The menu's `onResume` (MainActivity.kt:17137) takes it once, if no older than 5 s (`HANDED_NOTICE_MAX_MS`), before any other step of the resume, so before the first frame is drawn. `castOnHandedNotice` (MainActivity.kt:17438) handles it by kind:
  - **"moved":** sets the B351 hold (`castMovedTo`) and redraws the bar from the last status read, so it shows "Playing on <name>" / SWITCH HERE.
  - **"ended":** takes the bar down.
  - **Both:** the notice key is marked as shown (no second toast), and an owner read is forced. The owner read and the banner's own read at 350 ms confirm the bar, or draw it again from the hub's word if they disagree.
- Only a device run shows whether the first frame now has the bar. The tests cover which closes hand a notice, the one-time take and its age bound, and the bar each kind draws.

## B384: the right words on a switch away

- The hub's answer to a heartbeat or a ready during a move is `{"ignored": "not_owner", "owner_name": …}`. It has no `moving` word: `moving=1` appears only in the hub's own row (companion/switch.py:239, 246-247). So the app cannot see a move in the answer.
- `notOwnerSaid` (NativeStreamActivity.kt:821) decides with `Cast.notOwnerRead` (Cast.kt:815):
  - **A notice is already closing the screen:** nothing more; the notice's words stand.
  - **The answer says `moving`** (1 or true; tonight's hub never sends it): "Moved to <name>" and the close on a notice.
  - **The screen reads notices** (it has a host and the cast watch): it reads the notice now. If that read closes the screen on a "moved"/"ended" notice, those words are shown. Otherwise, at the read's end (line 864), the plain "can't open here" words.
  - **Otherwise:** the plain words at once, as before.
- A plain `not_owner` with no move costs one status read (bound 3 s) before its words.

## B386: the slow RESUME after a give-back (read only; no code changed)

The rows (the hub's recovery log, by time; names and ids left out):

- **Taken port:** `switch_join_failed` at 02:34:28.320. Then nothing until the script's RESUME: `remote_config` at 02:34:44.052, answered 02:34:47.176, `session_started` at 48.272.
- **Refused pause:** `switch_refused reason=pause_failed` at 02:35:06.227. `remote_config` at 02:35:20.090, answered 02:35:24.095, `session_started` at 25.207.
- **Frames sent per second** (the hub's frame-size log): 60 every second from 02:34:28 to 02:34:43, then 45 and 52 at 02:34:44-45, then 60 again. From 02:35:06 to 02:35:21 it read 60, then 41 and 46 at 02:35:22-23. **The old stream was never stopped at the give-back:** the re-aimed warm stream after the taken port, and the unpaused game's stream after the refused pause.

Where the seconds go, with the lines:

1. **`remote_config` is written before the pause** (plugins/games.py:4365). The pause comes next, only if the game is not paused (games.py:4385).
   - After the taken port, the game was paused (`switch_paused stream=held`), so the pause was skipped and the frame dip starts at about 02:34:44.
   - After the refused pause, the game was not paused, so the start's own pause ran first. The dip starts only at about 02:35:22, about 2 s after the first row.
2. **The warm start finds no hold** (switch_warm.py:356-360: `take()` returns None) and runs today's fresh start.
3. **`_start_linux_locked` stops the old stream first** (native_stream.py:1789). `_stop_locked` stops the session's I/O, then SIGTERMs the encoder and waits up to 5 s (`_kill_managed_process`, native_stream.py:1650), then the capture and the relay.
4. **Then the spawn, and a fixed 0.75-s check** (native_stream.py:1896).

The script's other fresh starts (1.02-1.29 s) had no live stream to stop. The extra 2.1-3.0 s is the stop of a live stream, plus the pause in the second case. This is inferred from the frame counts and the code, because no row times the steps.

What would shorten it (not done):

- **(a) End the held or re-aimed stream at the give-back itself** (`switch_join_failed` / `cast_failed` / `switch_refused`), or better, keep it held for the first device and re-aim it back on its RESUME (a warm RESUME, about 0 ms re-aim).
- **(b) Use B153's fast stop (SIGKILL) for a stream nobody watches.**
- **(c) Add a `start_steps` row** (status, pause, stop, spawn and check, in ms) behind a new line, so the next proof measures instead of inferring.
- **Also seen:** the emulator's own poll and status reads paused during both starts (02:34:44.589 → 47.192; `target_off why=no_poll last_poll_age_s=3.1` at 02:35:23.702) while the script's continued. Its reads very likely wait on a lock the start holds; worth one read next time.

## B387

`handoffs/SWITCH_3S_PROOF_TASK.md`, six insertions marked "Queue DE (inserted)":

- **The JVM test and the build:** `B383SwitchBarAndRebuildsTest`, and the emulator's build from the commit that holds this work.
- **The properties:** the three properties, left unset, and the new log lines.
- **The tap, named:** the game's row in the game list.
- **B383's and B384's checks.**
- **The ask's band and B385's lines:** the band is "500-600 ms"; B385's lines are each rebuild after its release, the 300-ms spacing, and no `Released by resource manager` inside an ask's rebuilds.
- **Part two:** the rebuilds per ask, and any `Released by resource manager` line, on each real device.

## Tests

- `B383SwitchBarAndRebuildsTest`, 11 tests, three forced runs (`--rerun`, fresh timestamps), 11/11 each.
  - **B385:** a burst of parameter sets after an ask makes one rebuild (off: three inside 0.1 s). With no output, the rebuilds are spaced at least 300 ms and the 3 fit in the ask's 1 s. A rebuilt decoder that shows a frame is not rebuilt again. A rebuild waits while the replaced decoder is alive, and its later build counts as the give-way's. The rule itself.
  - **B383:** only a close on a notice hands it. Taken once, and fresh only. The bar each kind draws.
  - **B384:** a `not_owner` in a move is read as the notice; one while a notice closes the screen keeps the notice's words; a plain one keeps its words; off is always the plain words.
  - The test's build path mirrors `buildHeldDecoder`'s order. It is a model of the activity, not the activity itself.
- **The whole JVM suite once** (`--rerun`): 95 classes, 694 tests, 0 failures. The old suites that cover a changed file all ran in it, all OK: `B378SwitchCloseAndAsksTest` 16, `B238BuildIdentityTest` 7, `B372TvCastsAndStallsTest` 20, `B365SwitchLastSecondsTest` 6, `B321LineAndLedgerTest` 4, `B359SwitchThreeSecondsTest` 7, `B356SwitchInFlightTest` 8, and the resume watch's `B307` / `B319` / `B330` tests.
- **Not run:** no mutation runs; no hub suite (no hub file changed).

## Redact check

Run over this queue's added files and its inserted lines (see `SESSION_B_DONE_2026-12-05DE.md` for the command and result). B386's rows are quoted by time and event only. No device name, request id, address or game is in this record.
