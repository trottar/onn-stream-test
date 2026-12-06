1. **B378 (app, `debug.privyhub.notice_close`):** when a "moved" or "ended" notice closes the stream screen, it finishes with **no window transition**. The stream's pipeline stop (thread joins and the codec's release) now runs on a thread, so the menu's bar redraw on the main thread is not held behind it. Back, END, a refusal and the code keep their own close. Only a device run shows the time.
2. **B379 (app, `debug.privyhub.ask_give_way`):** why the second ask said `decoder_may_give_way=false`. `ResumeWatch.onJoinStall` refused while the watch was up: after the first ask's picture came back, the watch stays up for B330's 5-s run. Now every ask restarts the stop from that stall, so the decoder may rebuild at the next parameter sets. The loop bound stays: 3 rebuilds an ask, 2 asks a join (6 at most), one fresh start a switch.
3. **B380 (app, `debug.privyhub.join_look_ms`):** a warm join is looked at every 100 ms on its own tick, so the ask comes at 500-599 ms of quiet (was 500-749 on the gate's 250-ms tick; proof 3 read 509-751). `250` or `0` gives tonight's.
4. **B381 (hub, read only; no change):** the switch's own rows took 0.2 s (24.35-24.54Z), but the start's first row came 5.02 s after the switch's answer. From that row to the answer took 1.02 s, as try 2's 1.03 s. Through the gap, every request that takes the same locks was answered (polls about 12 a second, status reads every second). So the wait is before the handler's first row: most likely the script's own wait. Not in the switch's or the warm hold's code.
5. **B382:** the proof's task amended, 27 lines inserted, none removed. The refused pause's pid comes from `/plugins/games/status`; the cast-only poller is started again after the last restart; B378's check and B379's / B380's lines are added; WARM's last check moves to part two, still kept only by the user's own words.
6. **Tests:** JVM `B378SwitchCloseAndAsksTest` (16), three forced runs, OK. Seven mutations, all caught, each file restored byte for byte. The first mutation pass restored files by rename; the build missed that, so they were run again with in-place restores and a forced compile. Whole JVM suite **683 / 683**.
7. **One old test updated:** `B321LineAndLedgerTest.the_wiring` counts the decoder's closes. It now expects 4 (was 3): B378's stop off the main thread is a fourth close, and it keeps its counts.
8. **Not shown by any test:** the close's time on a device; whether the menu's first frame comes before the stream's surface goes; what a decoder does after an ask; the activity wiring (the JVM tests cover the rules only).
9. **Hub:** no file changed. The companion was not restarted, and its 27 lines are the same. No hub suite needed (no hub file changed).
10. **Nothing adopted; nothing committed; built for no device.** Each of the three properties is on unless `0` (`join_look_ms`: `0` or `250`), and is listed in `BuildIdentity.DEBUG_PROPERTIES`.

---

# B378-B382 — the stream screen closes at once, every ask may give way (queue DD, session B, 2026-12-05)

Read line 00:20:57Z (12-06 UTC; 19:20 Eastern). Limit 80 minutes (to 01:40Z), never working between 03:45Z and
05:30Z. Ran on an uncommitted tree at the user's word: HEAD `e7cc1dbf`, plus queue DB's and queue DC's work, session A's
second and third proof records, and the prompt files.

## The files this queue added or changed, by name

**Added (untracked):**
- `docs/memory/handoffs/QUEUE_2026-12-05DD.md`: the queue, saved unchanged from the prompt (from the line after
  BEGIN QUEUE to the end of the prompt file; the prompt has no END QUEUE line).
- `docs/memory/evidence/B378_SWITCH_CLOSE_AND_ASKS_2026-12-05.md`: this record.
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-05DD.md`: written last.
- `PrivyHub/app/src/test/java/streaming/B378SwitchCloseAndAsksTest.kt`: the JVM tests (16).

**Changed, a file no earlier uncommitted queue had changed:**
- `PrivyHub/app/src/test/java/streaming/B321LineAndLedgerTest.kt`: one assertion (3 → 4) and one comment line. No
  other line.

**Changed, on top of queue DB's / DC's uncommitted changes in the same file:**
- `PrivyHub/app/src/main/java/streaming/Cast.kt`: appended at the end of the object: `CloseWhy`,
  `NOTICE_CLOSE_PROPERTY`, `noticeCloseFromSystem`, `closeWithoutTransition`, `stopOffMainThread` (B378);
  `ASK_GIVE_WAY_PROPERTY`, `askGiveWayFromSystem` (B379); `JOIN_LOOK_MS`, `JOIN_LOOK_PROPERTY`, `joinLookMs`,
  `joinLookFromSystem`, `joinLookOwnTick`, `askAtQuietMs` (B380).
- `PrivyHub/app/src/main/java/streaming/ResumeWatch.kt`: `onJoinStall` takes `everyAsk` (default false = queue DC's).
- `PrivyHub/app/src/main/java/streaming/NativeStreamActivity.kt`: `noticeCloseOn`, `finishOnNotice()` (used by the
  cast watch's notice close); in `surfaceDestroyed`, `stopOffMain`, the bye wait skipped there; `pipelineStopOffMain` and
  `stopLocalPipelineOffMain()`; in `stopSession`, `localDone` only when no off-main stop is pending (B378).
  `castAskGiveWay` passed to `onJoinStall` (B379). `castJoinLookMs`, `castJoinLookOwn`, `castJoinLookTick`, started with
  the fast gate and removed in `onDestroy`; the gate's tick looks only when the join has no tick of its own (B380).
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt`: `debug.privyhub.ask_give_way`,
  `debug.privyhub.join_look_ms`, `debug.privyhub.notice_close` in `DEBUG_PROPERTIES`.
- `docs/memory/handoffs/SWITCH_3S_PROOF_TASK.md`: B382, 27 lines inserted, none removed (compared with a copy taken
  before).
- `docs/KNOWN_ISSUES.md`: one insertion.
- `docs/memory/handoffs/SESSION_B_STATUS.txt`: one line.

**Outside git (ignored):** `logs/b378_git_status.txt`; `PrivyHub/app/build/`.

**Not this queue's:** everything else in `git status`: queue DB's and queue DC's files, their done notes,
`SWITCH_3S_PROOF_2_2026-12-05.md` and `SWITCH_3S_PROOF_3_2026-12-05.md` (session A), and `_cowork_prompt*.txt`.

## B378: what is on the close's path, what moved, what was left

The close on a notice: the cast watch's thread reads "moved" / "ended" → `castClosingOnNotice` → on the main thread a
Toast and `finishOnNotice()`. On API 34+, `overrideActivityTransition(OVERRIDE_TRANSITION_CLOSE, 0, 0)` is set before
`finish()`; below 34, `overridePendingTransition(0, 0)` is called just after it. The logcat line is
`switch close on notice: no transition`.

What else runs on the main thread (the menu shares it), in order:
1. **The stream's `onPause`:** the Wi-Fi lock, the restart guard's note, the resume watch disarmed, the surface hold.
   All cheap. **Left.**
2. **The menu's `onRestart` / `onResume`:** the cast listener at once (its poll and the owner read on the network
   executor; the bar redrawn by `runOnUiThread`). The 350-ms banner refresh is not on the bar's path (the owner read
   draws it). **Left.**
3. **The stream's `surfaceDestroyed`:** the bye's busy wait (up to 60 ms), then `stopLocalPipeline()`, joining up to
   0.5 s (pad sender), 1 s (video receiver), 2 × 1 s (audio) and 1 s (decoder, whose worker stops and releases the
   codec). That is up to 4.5 s, usually tens to hundreds of ms. Coming after the menu's resume, it would hold the bar's
   redraw. **Moved to a thread** on a close on a notice: the bye's wait, the pad sender, the audio, and the decoder's
   close. **Left on the main thread:** the video receiver's stop. It must stop before the decoder is let go, or a
   parameter set arriving on its thread could build a new decoder on the surface that is going. Its socket's close
   ends its worker at once.
4. **The stream's `onDestroy` → `stopSession`:** the report and stop POSTs were already on a thread. With the pipeline
   already let go, `stopLocalPipeline` has nothing left to stop. **Left.**

Kept safe: a new stream's start still waits for the old one (B323). The teardown gate's local end is marked by the
stop's thread only when it is done (`begin` is called before the thread starts). Every codec is counted until it is
released. One small difference, written down: the decoder's ledger is read just before its close, not after, so the
last few frames may be missing from that report's counts.

Not known from the code: whether the window manager hides the stream's surface before or after the menu's first frame
when there is no transition. Either way, nothing slow is left on the main thread. Only a device run shows the time.

## B379: why the second ask was `false`

`ResumeWatch.onJoinStall` began `if (armedFlag) return false`. After the first ask, the decoder gave way and the
picture came back. At 10 frames the watch **picked up** and, with B330's `RESUME_RUN_MS` = 5 s, **stayed armed for the
run**. A second stall inside the run was refused (`decoder_may_give_way=false`), and the watch's own rule stood:
`STOPPED` at the run's 1.0-s gap, then `enterStopped` reset the give-way wait to 1.5 s. Both are longer than the ask's
1.0-s bound, so the join fell back to a fresh start, as in all four of proof 3's fall-backs. There is a second way to
the same end: a picture back with fewer than 10 frames leaves the watch armed with the stop's old frame count, so
`rendered <= stoppedFrames` fails and no give-way comes.

**Now** (`everyAsk`): an ask while the watch is up takes the stop again from this stall (its time, its frame count),
with no give-way wait. The decoder rebuilds at the next parameter sets.

**What stops a rebuild loop, kept:** `MAX_GIVE_WAY` = 3 rebuilds an ask (the count restarts at each ask, as it did at
the first) and `Cast.STALL_ASKS_MAX` = 2 asks a join, so **at most 6 rebuilds a join**. Each ask's 1.0-s bound ends in
the fresh start, once a switch (`markFellBack`), and that start keeps its own 6-s give-back. With
`debug.privyhub.ask_give_way=0`, queue DC's ask (the 12-05 rows' order is a test).

## B380: the look

The join's look (`castJoinTick`) rode the fast gate's tick (`debug.privyhub.warm_tick_ms`, 250 ms). Now, while the fast
gate runs, the join has its own `castJoinLookTick` every `JOIN_LOOK_MS` = 100 ms (the quiet read's own check,
`QUIET_CHECK_MS`). The gate's tick then does not look as well. The ask comes at the first look at or past 500 ms of
quiet: **500-599 ms** (on 250: 500-749). The tests check the rule and the watch driven at each tick and phase.

## B381: the 6.08-s start (22:36:24Z), read

Rows (`logs/games/native_stream_recovery.log`, ids left out):
- 22:36:18.96-19.08Z: the emulator's stream ended (`session_end_bye`, `session_ended`; its `native-stream-stop` was
  answered at 20.41).
- 24.352 `switch_started kept=aside told=first`; 24.357 `warm_hold ok=false why=not_running`; 24.364 `switch_paused`
  `stream=stopped_fast` (11 ms); 24.372 `switch_one_call ok=true ms=8`; the access log answers `cast-switch` at 24.373.
  24.538 `switch_kept ok=true ms=174`.
- **29.392 `remote_config` session 7:** the start handler's first row (`remote_umbrella.note_stream_start`,
  `remote_umbrella.py` 200-212, called at `games.py` B28 inside the `native-stream-start` branch, before the stream's
  own start).
- 30.409 `native-stream-start` answered; 31.416 `switch_resume_waited ms=0`; 31.52 `session_started`, `cast_done`.
- Try 2 (22:38:18Z), the same switch from the menu: `switch_started` 18.257, `remote_config` **18.550 (+0.29 s)**, start
  answered 19.577 (**+1.03 s** after it).

The code of a start with no warm hold: `games.py` 4322-4336 (`join_status`, then the emulator's status), the B28 row,
then `Warm.start` → `take()` is None → `fresh()` (`switch_warm.py` 356-360) → `native_stream.start`. The 1.02 s from the
first row to the answer is the same as try 2's 1.03 s and proof 2's 1.06-1.33 s. The extra 4.75 s is before the first
row. Two places could hold it: the broker's lock (`join_status`, `stream_guard`) or the emulator's lock (its status).
Through 24.4-29.4, every cast poll (both scripted devices and the emulator, about 12 a second) and every status read (1 a
second) was answered on time, and the kept save had ended at 24.538. So neither lock was held. The script's own status
reads (1 a second, 24.56-28.62) stop just as the start begins. **The cause is most likely the script's own wait before
sending its start, not the hub. It is not in the switch's or the warm hold's code. No change.**

**What would settle it:** a `start_received` row at the very top of `native-stream-start`, behind its own new line,
and the script writing its own send time. If the script is the cause, nothing on the hub needs to change.

## Tests and checks

- `B378SwitchCloseAndAsksTest` (16): B378 4 (which closes are on a notice; the off-main rule; the property), B379 7
  (the second ask in the run; queue DC's ask with the property off; the stale frame count; the loop bound of 6; **the
  order: a first ask, quiet, a second ask that may give way, a frame, no fresh start**; the same order with DC's ask
  falling back at 3.6 s; an unarmed watch as before), B380 4 (the ask's time for each tick: 100 → 500-599, 250 →
  500-749; the watch driven at each tick and phase; the property's parsing; own tick only when faster), 1 (the three
  properties listed). Three runs forced with `--rerun`: 16 / 16 each.
- **Mutations (7):** the B379 guard put back; the B378 rule for every close; the off-main rule without the notice; `0`
  not giving tonight's; own tick at `<=`; `JOIN_LOOK_MS` 250; the give-way count not restarting at an ask. All caught.
  The first pass restored each file by rename, and the build's file watch missed the last restore: the tests then ran
  on the mutated constant and 4 failed. Found, compiled with force, all mutations run again with in-place restores and
  a forced compile each: all caught, each file byte-equal after.
- **Whole JVM suite once**, after the last change: 94 classes, **683 / 683** (DC's 667 + 16).
- **Old suites that cover a changed file:** the changed files are app files only, and their old suites are JVM tests
  (`B238BuildIdentityTest`, `B321LineAndLedgerTest`, `B365SwitchLastSecondsTest`, `B372TvCastsAndStallsTest`, the
  resume-watch tests), all in that one run. No hub file was changed, so no hub suite was needed.
- Not run: any device, the emulator (not allowed), any restart.
