---
memory_schema: 1
as_of: 2026-12-04
status: EVIDENCE — session A, the return proof again (RETURN_PROOF_2_TASK §0-§3 with the two corrections; read line about 05:52Z). NOT PASSED (one frozen, no code); all twenty run; the hub's flag switched off again; §4 not run. Nothing adopted; nothing committed
---

TWENTY RETURNS, THE HUB'S HALF ON, B323'S BUILD: 15 by themselves, 2 by one RESUME, 2 by a second RESUME, none black, **1 frozen** (steady, the fourth: 10 frames after the return, then nothing for 27 s, and no code, so no RESUME to press) — NOT PASSED.
Only `PRIVYHUB_RETURN_KEYFRAME=1`: the two pauses before proof 2's handover codes were the app's own `client_stall` reports of a silence still going on (one frame after the return, then nothing for 6 s and more), not of a silence already ended, so B324's pause exit was not added.

## What triggered proof 2's two pauses (read before any change, 05:52Z)
- 02:44:34.671Z `desync_pause` trigger `client_stall` (client frame 1, age 408 ms), 467 ms after `resumed` (via `stall_end`, 02:44:34.204Z); before it `surface_lost` (user_leave, held) and the stall save (slot 9).
- 02:45:36.755Z `desync_pause` trigger `client_stall` (client frame 1, age 421 ms), 564 ms after `resumed` (via `client_ready_stall`, 02:45:36.191Z); before it `stall_gate_after_resume`, `stall_end_late`, `surface_lost` (held), the stall save.
- The heartbeats after each: frames shown stay at **1**, picture age 202 → 2,220 → 4,239 → 6,260 ms and 343 → 2,361 → 4,380 → 6,403 ms. The silence was real and went on until the code.
- B324 holds a report only when it reaches the hub sooner after the resume than its own age; here 467 > 408 and 564 > 421, so it would have paused as today anyway.

## The way back (written before any change, 05:52Z)
- Remove `~/.config/systemd/user/privyhub-companion.service.d/return-keyframe.conf`; `systemctl --user daemon-reload`;
  with nobody playing (`active`, `paused` false), one `systemctl --user restart privyhub-companion`; the `PRIVYHUB_*`
  lines read back: **21**, no `PRIVYHUB_RETURN_KEYFRAME`, no journal error.
- The emulator: `overlay/emu.sh stop`; its own adb server (port 5039) killed by that port only.
- Before: 21 lines (read 05:52Z), the companion up since 02:47:04Z, no `return-keyframe.conf`; only
  `privyhub-companion`, `privyhub-diag` and `privyhub-session-review.timer` active; nobody playing.

## The answer for Cowork
1. **By themselves: 15 of 20** (steady 3, stall 3, handover 3, just after a return 3, twice 3). By one RESUME 2, by a second RESUME 2 (both "clean start after the code: waited 0 ms, the software decoder (codes in a row 2)"), frozen 1, black 0.
2. **The frozen one is a new shape:** the app's resume watch said "picked up after 1007 ms" on the first frames (10 shown), then the picture stopped. The watch had already finished, so no code came and no RESUME was offered. The heartbeats: shown 10, picture age 1,429 → 27,772 ms (05:56:24.9-05:56:51.3Z). The driver read it frozen (no 30 frames in 20 s, two identical screenshots) and ended the game.
3. **What came just before every code (and the frozen one): the same row pattern every time.** The return's `resumed` (via `stall_end`, client frame 1-2), then **within 0.5-1.3 s a new `desync_pause` trigger `client_stall`** (age 404-432 ms, client frame 0-4: the app showed 0-4 frames, then nothing), then `return_keyframe` (heartbeat and/or request, then retries 2-4), a `stall_handover_v2` and an `encoder_restart` — and no picture until the code. It is the same as proof 2's two handover codes. Not read: whether the returns that came back by themselves had such a second pause.
4. **After the first RESUME in the two that needed a second:** no `session_started` row (as on 12-03's frozen and proof 2's eleventh); after the second RESUME (the software decoder) `session_started` came at 06:02:30.7 and 06:09:54.0 and the picture with it.
5. B324 would not have changed any of these: every one of these reports reached the hub later after the resume than its own age (a new silence).

## The twenty (the driver's read: "back" = heartbeat frames advanced by 30 after the return; times Z)
| # | kind | run start | away | how it came back | codes / RESUMEs |
|---|---|---|---|---|---|
| 1 | steady | 05:54:08 | 5.2 s | by itself, 3.1 s | — |
| 2 | steady | | 5.2 s | by itself, 3.1 s | — |
| 3 | steady | | 5.2 s | by itself, 5.2 s (the keyframe kept while away shown, then asked) | — |
| 4 | steady | | 5.2 s | **frozen: 10 frames, then nothing for 27 s; no code** | none offered |
| 5 | stall | 05:59:57 (2nd start) | 3.2 s | by itself, 5.2 s | — |
| 6 | stall | | 3.2 s | **by a second RESUME**, picture 4.1 s after (software decoder) | 2 codes, 2 RESUMEs |
| 7 | stall | | 3.2 s | by itself, 3.1 s | — |
| 8 | stall | | 3.2 s | by itself, 3.1 s | — |
| 9 | handover | 06:03:29 | 7.7 s | by itself, 3.1 s | — |
| 10 | handover | | 7.7 s | by itself, 3.1 s | — |
| 11 | handover | | 7.7 s | by one RESUME, picture 4.1 s after | 1 code, 1 RESUME |
| 12 | handover | | 7.7 s | by itself, 5.1 s | — |
| 13 | just after a return | 06:06:45 | 3.2 s | by itself, 3.0 s | — |
| 14 | just after a return | | 3.2 s | by itself, 3.1 s | — |
| 15 | just after a return | | 3.2 s | by itself, 3.1 s | — |
| 16 | just after a return | | 3.2 s | **by a second RESUME**, picture 2.1 s after (software decoder) | 2 codes, 2 RESUMEs |
| 17 | twice, cycle 1 press 1 | 06:10:16 | 2.2 s | by itself (moving 2 s after) | — |
| 18 | twice, cycle 1 press 2 | | 2.2 s | by itself, 3.1 s | — |
| 19 | twice, cycle 2 press 1 | | 2.2 s | by itself (moving 2 s after) | — |
| 20 | twice, cycle 2 press 2 | | 2.2 s | by one RESUME, picture 4.2 s after | 1 code, 1 RESUME |

All five runs by session B's `cr2_twice.py` (read first, unchanged; it has all five kinds). Every run ended END → Don't
Save (`game_ended` true): 05:57:06, 06:03:29, 06:06:45, 06:10:16, 06:12:55. Driver results:
`~/privyhub_toolchains/tmp/rp3/<kind>_<try>.json`.

## The rows before each code (times Z; the app's code times from its log)
- **#4 steady (frozen, no code):** `resumed` 05:56:23.19 → `client_stall` pause 05:56:24.03 (age 404) → `return_keyframe` heartbeat 05:56:24.53 → `stall_handover_v2` 05:56:29.0 → `encoder_restart` 5 (05:56:30.3) and 6 (05:56:42.5) → no picture; the driver ended it 05:56:51.9.
- **#6 stall:** `resumed` 06:01:37.02 (frame 1) → `client_stall` 06:01:37.65 (age 414, frame 3) → `return_keyframe` request 06:01:39.7, retries 2-4 (to 06:01:49.6) with `stall_handover_v2` 06:01:43.2 and `encoder_restart` 5 (06:01:47.9) → code 06:01:56.3. RESUME 1 (clean start 06:02:04.8): no `session_started` → code 06:02:19.9. RESUME 2 (software decoder 06:02:26.5) → `session_started` 06:02:30.7 → picture.
- **#11 handover:** `stall_handover_v2` while away 06:05:30.9, `resumed` 06:05:33.01 (frame 1) → `client_stall` 06:05:33.49 (age 424, frame 1) → `return_keyframe` heartbeat 06:05:34.1, request 06:05:35.8, retries 2-4 (to 06:05:45.7) with `stall_handover_v2` 06:05:39.3 and `encoder_restart` 6 → code 06:05:47.6. RESUME (clean start 06:05:56.0) → `session_started` 06:06:02.8 → picture.
- **#16 just after a return:** `resumed` 06:09:01.14 → `client_stall` 06:09:02.41 (frame 0) → heartbeat wake → `resumed` 06:09:04.98 (frame 2) → `client_stall` 06:09:05.66 (age 421, frame 4) → heartbeat wake, request 06:09:07.9, retries 2-4 (to 06:09:17.7) with `stall_handover_v2` 06:09:11.3 and `encoder_restart` 11 → code 06:09:19.5. RESUME 1 (clean start 06:09:28.2): no `session_started` → code 06:09:43.4. RESUME 2 (software decoder 06:09:49.8) → `session_started` 06:09:54.0 → picture.
- **#20 twice:** press 1 `resumed` 06:11:57.10, heartbeat wake; press 2's pause 06:12:01.95; `resumed` 06:12:05.08 (frame 1) → `client_stall` 06:12:05.78 (age 427, frame 1) → `stall_handover_v2` 06:12:10.7 → `encoder_restart` 5 (06:12:11.9) → code 06:12:18.1. RESUME (clean start 06:12:26.6) → `session_started` 06:12:32.4 → picture.

## The hub's `return_keyframe` rows (05:54-06:13Z)
- 36 rows: wake `heartbeat` 24, `request` 3, `retry` 9; method `restart` every time; restart error none.
- wake→restart on a first try 14-306 ms; the retries 3-10,133 ms.
- The flag was answered on every wake; it did not bring the picture in #4, #6, #11, #16 or #20.

## Starts that stuck (apart, not among the twenty)
- 1: the stall run's first start, 05:57:06-05:59:36Z ("Game stream isn't ready", no `session_started`), ended by `cr2_end.py` (`game_ended` true, 05:59:52Z) and run again at 05:59:57Z (started).

## The settings
- On: `return-keyframe.conf` (`[Service]` + `Environment=PRIVYHUB_RETURN_KEYFRAME=1`), daemon-reload, one restart 05:53:25Z with nobody playing → **22**; `return_keyframe_config` 05:53:25.6Z: `ignored` false, retry 3,000 ms, 4 tries; no journal error. `PRIVYHUB_CLIENT_PAUSE_EXIT` not added (the second line above).
- Off (the way back): the drop-in removed, daemon-reload, one restart 06:13:09Z with nobody playing → **21**, no `RETURN_KEYFRAME`, no journal error; 21 drop-ins, as before.

## The build and the emulator
- Tests first: `B323CleanStartTest` 10, `B319ResumeGiveWayTest` 8, `B307ResumeWatchTest` 11 — OK.
- The test build from the committed tree (8a75d636), x86_64 only (`lib/x86_64` alone); the library's hash checked against `AAR_PIN` first (match); **`aa3e4dd1a459305413ed86913972a4f7ab55e3444c9cc9fa18dd01016d783d89`**, version 398, name `8a75d636+dirty` (the dirt = this untracked record only), 19,218,372 bytes; installed only in the hub's emulator.
- The emulator: started 05:53:40Z after reading nobody playing; headless; its own adb server (port 5039) and serial in every command (`emu.sh`); no `debug.privyhub.*` property (0 read); off 06:13:05Z, its adb server stopped.
- No heartbeat from any other device class during the runs.

## Saves and rules
- No SAVE pressed; no slot 1-3 written (0 files). The hub's own stall save (slot 9, with its picture), the game's battery file and RetroArch's two config files were rewritten by the emulator's game, as on every live-path run.
- No adb to the TV box or the tablet; nothing installed on either; no sudo, no nft; the Opal untouched.
- Scratch left: `~/privyhub_toolchains/tmp/rp3/` (driver results, the sequencer, `show.py`) and `rp3_x86_64.apk` there.
- §4 (the sitting) not run. Nothing adopted; nothing committed by me.
