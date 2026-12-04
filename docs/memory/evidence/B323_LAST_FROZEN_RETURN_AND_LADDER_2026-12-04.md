---
memory_schema: 1
as_of: 2026-12-04
status: EVIDENCE — session B, queue CR (B323-B328; read line about 00:56Z). B323 built and shown ten times in the emulator (never frozen); B324, B325 and B326's fix built behind their flags, with tests; B327 read; B328's handoff written. Nothing adopted; nothing committed
---

1. **B323 — RESUME after the code is a clean start, shown ten times (twice in ten seconds, 01:20-01:26Z): 8 came back by themselves, 1 by one RESUME (a picture in 4.1 s), 1 by a second RESUME (the code again, then a picture in 2.1 s); none black, none frozen.** The game ended Don't Save.
2. **What B323 is:** the new screen waits until the old one has torn down its pipeline and decoder and its stop has reached the hub (5 s at most). Every decoder is counted until released. The second RESUME after two codes in a row builds the software decoder. **In all ten the wait was 0 ms;** the second-RESUME software decoder is what cleared the code in case 7. Without it (the earlier build), two RESUMEs did not clear the code.
3. **Starts that stuck before any return:** three of six first starts in the emulator (4 frames, then nothing), one of them on session A's own 12-03 build. That is the emulator's hardware decoder on its new remote-direct start at 4000 (since 23:25Z), not B323; a cold restart of the emulator cleared it. Counted apart.
4. **B324 (`PRIVYHUB_CLIENT_PAUSE_EXIT=1`):** a client pause leaves by itself after two showing heartbeats (frames rising, picture age under 250 ms). A silence report that reaches the hub sooner after a resume than its own age is held 3 s, then dropped if pictures show. On 12-03 22:35:33Z's rows the stuck report is held and dropped at 22:35:34.7Z: no pause. Tests 12, three runs.
5. **B325 (`PRIVYHUB_LADDER_CLIMB=1`):** every path starts at the floor: 4000 on the remote paths, 5000 on the hub's own Wi-Fi. While clean it climbs after 10, 15, 30 and 60 reports (20 s, 30 s, 1 min, 2 min), the first step not before 20 s. Trouble within 15 reports takes a step back at once and holds that rung 5 minutes (doubling, at most 20). A step down on loss is today's. Climb rows go in the ladder log and the table. Tests 16, three runs. Absent = HEAD's decisions on B233's recorded sessions.
6. **B325's numbers, from the table's sessions since build F:**
   - Played handheld streams are short (median 98 s; 22 of 41 under 2 min), so today's three clean minutes a step never come.
   - The first 10 s are 60-79% clean and from 10 s on 93-99.5%, hence the 20 s first step.
   - 4 of 15 first steps had trouble within a minute, hence the take-back.
   - About 21% of remote-direct minutes have some loss, so one lost report is not trouble and two are.
7. **B326:** the app has no PS2 mode on the pad path. PS2 streams carry hundreds to thousands of stick motion events; PS1 streams have none.
   - **The wait to be sent:** Android batches motion to the next frame, and `PressTiming.noteEvent` stamps the newest event of the batch. A PS2 stream with no motion waited 12.7 / 7.4 ms.
   - **The loop wait:** the 8 ms send loop, which B249's `send_on_event` already covers.
   - **The fix, debug only:** `debug.privyhub.pad_unbuffered=1` asks for unbuffered joystick and button input (API 30+). Tests 4, three runs.
8. **B327:** yes, something differs. On 6b7a1d66 the tablet's streams ran through the in-app overlay (`overlay_in_app`, chosen by the setting, why `lan_silent`); on 248b88a4 they went through the Tailscale app. Smaller: SocketDrops reads `/proc/net/udp` at every heartbeat (unreadable there), the decoder gained only counters, and the Wi-Fi lock's "both" mode needs a property. So the bad evening changed the build, the 7000 start and the path together.
9. **Tests:**
   - The whole JVM suite: 533, 1 failure (B238's property list; `pad_unbuffered` added, now OK).
   - B238, B307, B319, B323 and B326: two more runs each, OK.
   - The old hub suites covering a changed file (85, `e1_suite --self-test` and `test_e1_remote` too) once. All pass but `b71_disc_swap`, which fails the same at HEAD (CO). `step_in_place` failed once and passed alone, as before. `b178_score_kind` and `stall_resume_speed` hit the script's 600 s bound; alone they ran OK (737 s and 13 s).
10. **Rules:**
    - The live companion is untouched: 21 lines, up since 23:25:29Z.
    - No adb to the onn or the tablet; nothing installed on either; no sudo, no nft; the Opal untouched.
    - Two x86_64 test builds, installed in the emulator only. The emulator is off and its adb server stopped.
    - No `debug.privyhub.*` property was set; no save was written.
    - Nothing adopted; nothing committed.

## B323 in detail
- The 12-03 frozen case (session A's twentieth return): the menu's message comes before the old screen's onDestroy, so RESUME started a stream while the old one still held its decoder, sockets and stop. The new video arrived (1,483 frames queued), 0 were shown and 14 were held in the codec.
- **The change:**
  - `streaming/StreamTeardown.kt` (`TeardownGate`; a live-codec count).
  - `NativeStreamActivity.startSession` asks `cleanStartGo` first ("Closing the last stream…" while it waits).
  - The screen's end is marked at Back / the code (`capturePausedFrameAndFinish`) and at `stopSession`. It is done when the local pipeline is down and the host stop has returned.
  - `AvcLowLatencyDecoder` counts its codec from creation to release. A codec that cannot configure or start is released at once.
  - The menu's RESUME passes `EXTRA_AFTER_CODE`, so that start is watched (a picture or the code again) and counted (`after_code_starts`).
  - After two codes in a row the start builds `c2.android.*` / `OMX.google.*` (`ResumeWatch.softwareFor`).
- **Run b (the build before the software fallback, 01:07-01:10Z):** code → RESUME → code → RESUME → code. The decoder reports showed late first outputs and stale drops, then 12-15 frames held in `c2.goldfish`, every time.
- **The builds:**
  - `f36aeef552d4c1d7b160ab56f337d8ef4cee14454202caea8f641d56e9c47fda` (gate only).
  - `756ce54b1f70a660648c5a017f137e36bfe33558e26a94476a7b49e298d8a901` (gate + software on the second RESUME, run d).
  - Both from the tree with this queue's changes, x86_64 only, the library's hash checked against `AAR_PIN` first.
- **Run d's app lines:** "clean start after the code: waited 0 ms" ×3; the third adds ", the software decoder (codes in a row 2)". The hub's rows show two `stall_handover_v2` + `encoder_restart` (cycles 1 and 7), each followed by `session_end_bye`, then the clean start.

## B324 in detail
- `companion/client_pause_exit.py`. Its hooks:
  - `LinkDropRecovery` notes every `resumed` row, asks the module before a client report pauses, passes it each heartbeat, and ticks it every 250 ms.
  - `plugins/games.py` imports it only with the flag.
- **Rows:** `client_pause_exit_config`, `client_report_held` / `_dropped` / `_taken_late`, and `resumed` with `via: client_showing`.
- **Tests:** `tests/b324_client_pause_exit` (12). They cover:
  - 12-03's rows;
  - held heartbeats that arrive late and out of order are ignored;
  - a report of a new silence (older than the time since the resume) is taken as today;
  - a report not followed by pictures is taken after 3 s;
  - a pause from the hub's own triggers is never left by this module;
  - absent = not imported.
- Had the report been taken, the exit would have come about 22:35:36.8Z, 3.5 s after the pause.

## B325 in detail
- **Where it lives:**
  - `companion/ladder_climb.py`.
  - Hooks in `adaptive_bitrate_live.py`:
    - `reset` / `observe` / `_decide` / `_transition` / `feed`;
    - the climb's own minimum age replaces the 60 s guard, for steps up only;
    - climb transitions are kept out of the rate limit and the oscillation guard;
    - B233's step hold still blocks a step up.
  - In `remote_umbrella.py`, the LAN start becomes `floor` when no `PRIVYHUB_LAN_START_RUNG` is given.
  - `tools/session_review.py`: `climb_steps` on a row only when climb rows exist.
- **Clean** = today's increase rule (fps ≥ 57, queue ≤ 1, gap ≤ 150 ms) and no loss after FEC, no unrecoverable group, and at most 2 stale frames.
- **On B233's recorded sessions with the flag:** steps at 20, 56, 122 and 248 s on the remote ladder (4000 → 7000 by about 4 min); the LAN goes 5000 → 7000 by about 2 min.
- **Session A's task:** `handoffs/LADDER_CLIMB_ON_TASK.md`, not run. The line would make the 21 lines 22.

## B326 in detail
- **Data:** the tablet's press timings 12-01 to 12-03 (PS1 send_wait about 7 ms, to the app about 3 ms; PS2 23 / 18 ms).
- **The lines:**
  - `PressTiming.noteEvent` (lines 106-107) stamps at each event's dispatch, so a press waits for the frame's batched motion.
  - `NativeControllerSender`'s 8 ms loop gives the loop wait.
- **The fix:**
  - `streaming/PadUnbuffered.kt`: `requestUnbufferedDispatch(SOURCE_CLASS_JOYSTICK | SOURCE_CLASS_BUTTON)` on the window's root and the surface, at `onResume`, only with the property.
  - The report says `pad_unbuffered` when it was asked.
  - `BuildIdentity.DEBUG_PROPERTIES` gains the name.
- **Its worth:** about 15 ms on the tablet and 8-10 ms on the TV box, by the batching interval. Part of the PS2 number may be how it is measured: the stamp of the newest event, not the press.

## B327 in detail
The diff between the two builds, only what a handheld stream runs (`HandheldStreamActivity`, `NativeStreamActivity`, the decoder, the receiver, the sender, the overlay start). The in-app overlay path is the change that matters; the rest only adds counters and report keys. There is also a 45 s bound on the start gate.
