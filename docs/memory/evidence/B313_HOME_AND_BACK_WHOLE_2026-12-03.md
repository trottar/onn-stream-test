---
memory_schema: 1
as_of: 2026-12-03
status: EVIDENCE — session B, queue CP (read line 17:43:25Z; stopped at the 180-minute limit's clean point, 20:43Z). B313's diagnosis from the hub's rows and the source, and B314's read from the rows; no code changed, no emulator run, no test written. Nothing adopted; nothing committed
---

1. **Twenty returns: NOT RUN — 0 of 20** (none picked up, none by RESUME, none black, none frozen: nothing shown). The session reached the limit at the diagnosis; no code was changed.
2. **B313, why the picture never came back (from the rows and the source):** at the Home press the hub paused the game for the client's stall (`client_stall` / `desync_pause` 16:03:30.0Z), handed it to the recovery 5 s later (`stall_handover_v2`) and then **never restarted its encoder** (`restarts` 0): the recovery restarts it only when two heartbeats read the client's picture age at 1,000 ms or more and rising (`link_drop_recovery._maybe_restart_encoder`), and a returning app with a fresh decoder reads **−1** ("no picture yet"), which the rule takes for "the picture is flowing".
3. **With the game paused, the video almost stopped:** 17-113 packets per 2 s after the pause against about 1,700 in play, so no keyframe the decoder could start from arrived; the app's keyframe request is dropped (the hub honours it only with its loss guard, off; and its encoder has no way to make one without a restart). The hub waited for a picture, the app waited for a keyframe: 19.5 s, until the app's watch ended the stream (`session_end_bye`).
4. **Why 60 decoder resets:** B307's rule ("a decoder that has not shown 10 frames gives way to the hub's next parameter sets") fires on every SPS and every PPS the hub sends in-band (each keyframe carries them); the watch counts at most one reset per 250-ms tick, so 60 in 15 s is the counter saturated — the decoder was rebuilt at every parameter set and never kept long enough to show 10 frames.
5. **The hub's half, as I would build it (not built):** a flag; while the recovery holds a pause, a returning client (heartbeat output age −1 with 0 frames shown, its keyframe request, or its packets back after silence) gets one encoder restart within about 1 s, retried at most every 3 s, the game kept paused until the client's ready, as today. It could be the default of the fix: today's rule never fires for a returning client, so no working case changes — but it changes the restart path, so a flag first.
6. **The app's half, as I would build it (not built):** a decoder built after a return gives way only once it has had 1.5 s and shown nothing, at most a few times per return; at the bound the prompt reads "Could not bring the game back. Code: resume_no_picture", stays until dismissed, and RESUME restarts the stream (needs the hub's half to give it a keyframe).
7. **B314 from the rows:** the first 7000 start (16:47:55Z) lost its 1,978 packets in three bursts — 3.5-5.6 s (614), 5.6-7.6 s (584), 11.8-13.9 s (773), holes of up to 100 packets — while the hub's row and the app's report both read the path **direct from the start**; the rate every sample 7000. So "still relayed" is not supported by the rows; where the packets went (the node's queue or the app's socket) is unread: the onn's socket drops read "unreadable". Not built.
8. **Not done:** B313's code, tests and twenty returns; B314's flag; B315 (the menu's line); B316 (ledger, row words, the check's report); B317 (not written: the twenty returns did not pass).
9. Rules kept: no config, flag or drop-in of the live hub changed; no unit restarted; no adb at all; nothing installed; no APK built; no sudo, no nft; the Opal untouched; the emulator not started.
10. Nothing deleted; nothing adopted; nothing committed.

## The rows (2026-12-03, the living-with sitting's step two; times Z)
- 16:03:27.5 `client_stall` age 443 → `desync_pause`; 16:03:27.8 `resumed` via `stall_end` (433 ms).
- 16:03:28.6 `client_stall` age 685 → pause; 16:03:28.6 `resumed` (70 ms).
- 16:03:30.0 `client_stall` age 3564, client frame 0 → `desync_pause`; 16:03:34.9 `stall_handover_v2` (held 5,040 ms).
- No `encoder_restart` row. 16:03:49.3 `input_release` long, `resumed` (19,460 ms, restarts 0), `session_end_bye`.
- Heartbeats 16:03:33-16:03:47 (8): output age −1, rendered 0, queued 0-1; packets received +17, +108, +46, +83, +113, +18, +107 per beat.

## The 7000 start's heartbeats (16:47:56-16:48:18Z)
| elapsed s | packets | lost (total) | unrecoverable groups | largest hole |
|---|---|---|---|---|
| 3.5 | 568 | 0 | 0 | 0 |
| 5.6 | 1,697 | 614 | 0 | 0 |
| 7.6 | 3,368 | 1,198 | 1 | 100 |
| 11.8 | 6,232 | 1,198 | 1 | 100 |
| 13.9 | 7,966 | 1,971 | 3 | 100 |
| 15.9 onward | | 1,978 | 3 | 100 |

## Why stopped
The read line was 17:43:25Z; reading the records, the recovery's source and the rows took the session to 20:11Z, leaving no time for the code, its tests and the emulator's twenty returns. Stopped there with nothing edited, rather than leave half-built code in the tree.
