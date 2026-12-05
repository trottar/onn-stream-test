B356-B358 (queue CZ, session B): a switch in flight and three cuts to its seconds, built and tested, not shown on a device; three new hub lines and one app property, none on the live hub
1. B356 (hub, `PRIVYHUB_SWITCH_INFLIGHT=1`): from `switch_started` (or a move's start) until the second device's picture or the give-back, the status says `cast.switch.moving`: "away" for the first device, which also reads owned_here false and the other device's name at once; "coming" for the second; "busy" for a third. The first device's stream start is refused `stream_not_owner` in words. Its stop, heartbeat, ready and desync are answered `not_owner` with the other device's name. The give-back ends the moving word in the same step, so its RESUME starts.
2. B356 (hub): one join per switch. A second launch of the same request is refused in words (`join_refused`). A switch's own pickup carries `switch: 1`. Don't Save while a switch's or a move's kept save is still there drops it first (`kept_dropped`), so the next start no longer offers "The stream was lost… saved automatically". A save from a later stall is never dropped.
3. B356 (app), the late bar's likely cause: two status reads (the way into the stream, the banner's) took the new owner word without drawing the bar, so the next owner read saw "no change" and skipped the redraw. The bar now remembers the word it drew and redraws on any difference. A notice that changes the owner redraws at once from the last status; the in-flight hub's owner word is read every second.
4. B356 (app): a stream screen closes with words at the first `not_owner` answer on a start, a heartbeat or a ready (before: 22 s, or never). A switch's pickup that this run of the app did not press for is not joined (the restarted app's 1.5-minute sit). A tap on a game moving away asks Switch here, because the hub's status now says "away".
5. B357, each cut alone: `PRIVYHUB_SWITCH_SAVE_ASIDE=1` — the first device is told and the switch answered after the pause and the stream stop. The kept save runs on its own thread outside the broker's lock, so polls are answered. The join answers from the pause's status. A ready waits for the save (20 s at most), so the game never resumes before it. A failed or unfinished save gives the game back with words and RESUME. `PRIVYHUB_SWITCH_ONE_CALL=1` — the switch's answer carries the join (`join`), and the app opens its stream from it when the status says `one_call`. The app's join ready gate: three clean ticks on a join, six on a fresh start; `debug.privyhub.join_gate=0` turns it off.
6. B357.4, what is left (the 12-05 table): the stream's start, 1.0-1.4 s after the join, is the hub spawning the capture and encoder and waiting for its first frame. The first picture, 1.4-3.4 s after the start, is the app's receivers and decoder setting up plus the encoder's first keyframe reaching it; an accepted first keyframe takes about 27 ms (C3.L2a E2), so the keyframe is not the cost. **Found:** the second device's stream start reads the emulator's status, which waits for the emulator's lock, and the kept save holds that lock. So SAVE_ASIDE frees the first device's notice, the polls and the join, but not the stream start. Estimate with all three: about 5-6 s typical (4.9 best, 9.5 worst), against 6.7-10.6 s. That is not ≤ 3 s. **A warm encoder (the capture and encoder kept across a switch, the stream re-aimed) is worth its own line next:** it removes the 1.0-1.4 s spawn and its first-frame wait. Its limit: a TV and a handheld differ in screen geometry, so a warm encoder helps only within one class unless it is reconfigured. Nothing built for 4.
7. The emulator's lost pictures: all 37 "no picture" codes in the hub's 1,751 stored stream reports come from the emulator's own decoder (`goldfish`). Only 1 of 1,595 real-device reports carries the resume watch at all (the TV box: 1 return, no code), so the real devices' records cannot say either way. The 12-04 real moves (tablet ↔ TV box) all showed a picture. Part two is the measure.
8. Tests: hub `b356_switch_inflight` 21 (each of the proof's four rows, with the line and without it) and `b357_switch_fast` 12 (each cut alone, both, all three, the order of events, the give-backs), three runs OK. Each of the six new hooks fails its suite when mutated out (each anchor matched once; the files restored and compared). JVM `B356SwitchInFlightTest` 8, three runs OK. The whole JVM suite once: 633/634 at first, because `BuildIdentity`'s property list lacked `debug.privyhub.join_gate`; added, then **634/634**. 29 old hub suites once, OK.
9. Absent = tonight: with none of the three lines, `switch.py`'s answers and status are tonight's (the B346 / B352 / B332 suites unchanged and passing). `games.py` passes four more callables to the switch and the cast dict to its status field, used only under the lines. The kept lines and the two waiting lines are unchanged. The app's new behaviours show only when the hub's status says so, with three exceptions. The bar's redraw fix and the join gate are app-only. The close at a `not_owner` heartbeat or ready answers the kept `PRIVYHUB_SWITCH`'s own answer, which tonight's hub already sends to a stream that neither owns the game nor is receiving it.
10. Nothing on a device or the live hub: no config, flag, drop-in, restart, adb, pairing or install, and the emulator not started (a scripted second device needs a test pairing). The proof is handoffs/SWITCH_FAST_PROOF_TASK.md, not run. Nothing committed.

---
memory_schema: 1
as_of: 2026-12-05
status: EVIDENCE — session B, queue CZ (B356-B358). Built and tested (JVM and the hub's unit suites); not shown on any device; nothing adopted; nothing committed
---

## Files
Hub: `companion/switch.py` (the lines, `moving`, the in-flight gate, one join, the kept save's drop, the save beside, the
one call), `companion/plugins/games.py` (the switch gets `discard_kept` / `pause_and_stop` / `keep` / `join` and the cast
dict; `_cast_pause_and_stop`; the join's status while a save runs; the ready's wait). App: `streaming/Cast.kt`,
`MainActivity.kt` (the bar's drawn key, the redraw on a notice, the moving word, the pickup rule, the one-call open),
`streaming/NativeStreamActivity.kt` (not_owner on a heartbeat / ready; the join's gate), `streaming/BuildIdentity.kt`
(the property listed). Tests: `tests/b356_switch_inflight/`, `tests/b357_switch_fast/`,
`app/src/test/java/streaming/B356SwitchInFlightTest.kt`.

## The new rows (recovery log, `switch`)
`not_owner` with `moving=1` (a refused / ignored call from the device the game is leaving), `join_refused`,
`kept_dropped` (requests, dropped), `switch_started` with `kept="aside"`, `switch_kept` (ok, ms),
`switch_resume_waited` (ms, ok, ended), `switch_one_call` (ok, ms). Classes and the names users gave the devices;
never an address, title or game id.

## Not built, said
- The first device's other owner-only calls (END, SAVE / LOAD) while its game is moving are still allowed: it is the
  owner until the picture. Its END there ends the switch ("ended before it moved"), and now also drops the kept save.
- SAVE_ASIDE's stream start still waits on the emulator's lock (6). Freeing it needs the start path to read a status
  snapshot while a kept save runs: a change to `native-stream-start`, its own line, not made here.
