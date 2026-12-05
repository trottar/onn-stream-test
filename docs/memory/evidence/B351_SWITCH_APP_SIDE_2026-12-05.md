B351-B355 (queue CY, session B): the app's side of Switch here built and tested, not shown on a device; two new hub lines, both absent from the live hub
1. B351: with the switch, the menu reads the owner word (the games status's `cast.owned_here` / `owner_name`, already sent) every 2 s on the listener's own 1-s tick, and at once on a poll's "moved" / "ended" / "move_failed" notice; the bar is redrawn only when that word changed. A fresh "Moved to <name>" shows "Playing on <name>" / SWITCH HERE at once, though the hub keeps this device as owner until the other device's picture is up. REFRESH no longer stops the poll.
2. B351: every way into the stream goes through one place, which reads the owner again first: owned elsewhere → the Switch here question, never a stream screen. A stream screen the hub refuses closes itself with plain words in 1.2 s.
3. B352, the cause of the double join: the hub opens a switch's move already picked up, so the next poll handed the device its own switch back as a "move" pickup, and the app launched it a second time (53 ms apart). The switch's answer now marks its own move. The menu bar never doubled because a REFRESH had stopped its poll (fixed in 1).
4. B352, the guards: one press and one join per switch (a second press, or a join while one is starting, is dropped); one stream screen per start; no stream opened on a game owned elsewhere.
5. B352: no receiver's failed bind is fatal any more (video, audio, the pad's socket): one retry after 0.3 s, then plain words, the screen closes and the menu is back. Audio no longer fails silently. The hub gets the join's move answered "failed" only when its status says `fail_fast` (6); on tonight's hub that answer would close the move and its 45-s bound would never tell the first device, so there the bound does it, as today.
6. B352, behind its own new line `PRIVYHUB_SWITCH_FAIL_FAST=1` (absent = tonight's hub; with it, `cast.switch` carries `fail_fast: 1`): that "failed" answer tells the first device at once, "<name> didn't start it. The game is paused here." with RESUME, instead of at the 45-s bound.
7. B353, behind its own new line `PRIVYHUB_PS2_BOOT_WAIT=1` (`PRIVYHUB_PS2_READY_CHECK` unchanged): a session's first pause waits for PCSX2's "ELF Loading" (8 s at most), then reads the pause back after 0.5 s and presses again until it holds. If it still runs, SIGSTOP, never a false "paused". The two tries' 0.14 / 0.15-s case is replayed.
8. B354: a switch's seconds split into its stages, below. The emulator receiver is slower than the script mostly because of the app's own ready gate (at least 3.0 s of clean ticks; 3.1 and 5.6 s here). Case 4's 2.9-s notice waited for the hub's pause, recovery save and stream stop, all under the lock; the app's call had reached the hub at +0.03 s. Target: ≤ 3 s press → picture.
9. Tests: JVM B351 8 + B352 10, three runs OK; the whole JVM suite on the final code, 626/626. Hub `b352_switch_fail_fast` 8 and `b353_ps2_boot_wait` 8, three runs OK, and each fails with its hook mutated out (2 and 3). Old suites: in the done file.
10. Nothing on a device or the live hub: no config, flag, drop-in, restart, adb, pairing or install. The emulator was not started, because a scripted second device needs a test pairing; that is left to B355's task (handoffs/SWITCH_APP_PROOF_TASK.md). Nothing committed.

---
memory_schema: 1
as_of: 2026-12-05
status: EVIDENCE — session B, queue CY (B351-B355). Built and tested (JVM and the hub's unit suites); not shown on any device; nothing adopted; nothing committed
---

## B354 — where a switch's seconds go (from the hub's rows and access log, 12-05 05:45-05:54Z; seconds from the press)

The press is the emulator's tap (or the script's call); "call at the hub" is `session_ended`, the first step of the
hub's pause-and-keep; the access log stamps each call's end. The app's own log was not kept by the proof, so the first
packet and the first picture are not split out of "start → ready" (the new `switch mark` lines and B355 step 1 keep it).

| stage (s from the press) | fastest: case 3, emulator → script (handheld) | slowest: case 5, script → emulator, after a stall | case 4, script → emulator (the 2.9-s notice) |
|---|---|---|---|
| the app's call reaches the hub | +0.03 | +0.03 | +0.03 |
| the hub's pause, recovery save and stream down → the answer (the first device told) | +1.07 | +0.88 | **+2.93** |
| the join (`launch` answered, `move_joined`) | +2.29 | +2.24 | +4.19 |
| the stream's start answered | +3.31 | +3.40 | +5.36 |
| first packet / first picture | not in the rows (the script: a null stream) | not kept | not kept |
| `native-stream-ready` → the game resumed (`cast_done`) | **+4.43** | **+9.04** | +8.48 |

- **Why the emulator receiver is slower (6.7-9.0 s against 4.4-4.8 s).** Up to the stream's start the two are the same
  (+3.3-3.4 s). Start → ready is 1.1 s for the script in every case (it sends ready at once), against 3.1 s for the app three times and 5.6 s after the stall. The
  app's stream screen resumes the game only after its stabilization gate: 6 clean ticks 500 ms apart (≥ 45 fps, output
  gap ≤ 120 ms, receive → decode ≤ 150 ms), so at least 3.0 s after the first decoded frames, and longer while a fresh
  encoder starts low and climbs (case 5, after a stall: 5.6 s).
- **Case 4's 2.9-s notice.** The emulator's call reached the hub at +0.03 s (`session_ended` 05:47:40.452Z). The owner's
  "Moved to" is set only after `_cast_pause_keep_and_stop` returns: the pause, the hub's own recovery save, then the
  stream stop, all under the cast broker's lock. That lock also held every poll: none answered from 05:47:40.34 to
  43.35Z. The save took 0.9-2.9 s across the run, so the 2.9 s was the hub, not the app. The app now logs its own
  marks (`switch mark press / call_sent / answer / ui`) for the next run.
- **What can go, in order of seconds saved:**
  1. **The ready gate on a join** (saves about 1.5-4 s): the game was playing smoothly a moment earlier. A join could
     resume after 3 clean ticks (the recovery's own count) instead of 6, with the same checks. App-only and fairly safe:
     the start still begins low and climbs, and the risk is a resume into a stutter on a weak link. Not built; for the
     proof to try.
  2. **The kept game's save when the same hub keeps running it** (0.9-2.9 s off the first device's notice and off the
     join): the game stays paused in the emulator's memory, so the save only guards the 45-s window against the
     emulator or hub dying. Safe if moved, not dropped: answer first, save outside the lock in the background, and
     never resume before the save ends. A hub change: its own line.
  3. **The join's separate launch call** (about 1.2 s; not on the queue's list): the switch's answer could carry what
     the join's launch returns (the controllers set up, the paused hand-off), so the app opens its stream at once.
     Hub and app: its own line. Safe: the join is already a no-op launch.
  4. **The encoder kept warm across a switch** (perhaps 0.3-1 s of the start, and the first keyframe sooner): only the
     destination changes. Moderate risk: the new device's stream must still start low, and the old destination must
     not get packets. Hub: its own line.
  5. **The second device's stream starting before the first has closed** (0.1-0.5 s): least gain. Not safe as it
     stands: two receivers of one game, B332's owner rule, and the Wi-Fi's load. Not recommended.
- **Target for a later queue:** on the hub's own Wi-Fi, the first device told ≤ 1 s and the second device's picture
  with the game running **≤ 3 s** from the press. Between today (4.4-9.0 s) and that: the save under the lock (≤ 2.9
  s), the separate join call (about 1.2 s), the stream screen's opening and start (about 1.1 s), and the gate
  (≥ 3.0 s). Items 1-3 together come to about 4-7 s.

## What was built

- **App (no line needed):** `streaming/Cast.kt` (B351: `OwnerWord`, `ownerReadDue`, `noticeChangesOwner`,
  `movedToName` / `shownWord` / `moveAwayOver` with a 50-s hold, `readStatusRemovesTick`, `entryAfterRead`,
  `ownerRefusalName`, `refusedStreamWords`; B352: `JoinGuard`, `StreamOpenGuard`); `streaming/BindSoft.kt` (new);
  `MainActivity.kt` (the owner read, the hold, `openNativeGameStream` re-reading the owner, the guards, the cause fix,
  the time marks); `NativeStreamActivity.kt` (`cannotStart`: the words, the hub told, closed in 1.2 s; the receivers'
  `onBindFailed`; `EXTRA_CAST_MOVE`); `RtpH264Receiver.kt`, `NativeAudioReceiver.kt`, `NativeControllerSender.kt` (soft
  bind). Without the switch on the hub (`cast.switch` absent) the owner read, the hold and the re-read do not run.
- **Hub, each behind its own new line, absent = tonight's hub byte for byte:** `companion/switch.py`
  (`PRIVYHUB_SWITCH_FAIL_FAST=1`: `answer_fail_fast`, the row `switch_join_failed`, `fail_fast: 1` in `cast.switch`;
  read only where PRIVYHUB_SWITCH is, so with PRIVYHUB_CAST too); `companion/ps2_session.py` (`PRIVYHUB_PS2_BOOT_WAIT=1`: `_pause_after_boot`).
- **Shown in the emulator: no.** A scripted second device needs a test pairing on the live hub, which this queue does
  not allow. Left to B355 part one.

## Tests

- JVM `B351MenuFollowsOwnerTest` 8, `B352JoinOnceTest` 10 (one of them binds a real taken port): three runs, OK. The
  whole JVM suite: 625 / 625 at first, then once more on the final code (the time marks and the `fail_fast` gate added):
  **626 / 626**.
- Hub `tests/b352_switch_fail_fast` 8, `tests/b353_ps2_boot_wait` 8: three runs each, OK. With the new hook mutated out
  (fail-fast's intercept; the boot wait's loop): 2 and 3 failures (each anchor matched once; the file restored and
  checked). The fail-fast mutation ran before the two `fail_fast` status tests were added.
- Old suites that cover `switch.py` / `ps2_session.py` (once): see `handoffs/SESSION_B_DONE_2026-12-05CY.md`.
