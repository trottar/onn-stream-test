SWITCH 3S PROOF 3: 15/18 checks as written (not met: 3b the bar from inside the stream (1.28 s once), the stream reaching the second device ≤ 0.3 s, WARM's check (the emulator's warm losses 7/10 against fresh 1/5)); bar from the menu 0.19-0.22 s (was 1.01-1.02 s), from the stream 0.54-1.28 s, after a take-over 0.46-0.96 s; Reconnecting drawn 0 times; stalls asked 13, picture back without a fresh start 9, fresh start 4; given back after a resume 0; cast-only device: listed yes, Play on ok, Move to ok; emulator's press → resumed median 2.45 s (was 4.54 s), ≤ 3.0 s in 8/10 (not the judgement); lines out, ready: none on its own | not met: PRIVYHUB_SWITCH_INFLIGHT (3b 1.28 s once), PRIVYHUB_SWITCH_WARM (the emulator's warm losses); the companion's lines 27 → 27

---
memory_schema: 1
as_of: 2026-12-05
status: EVIDENCE — session A, handoffs/SWITCH_3S_PROOF_TASK.md part one with every "Queue DB (inserted)" and "Queue DC (inserted)" part (_cowork_prompt.txt; read line 22:29:24Z, 17:29 Eastern; on HEAD e7cc1dbf plus queue DB's and queue DC's UNCOMMITTED tree, at the user's word; closed about 23:00Z). The emulator and two scripted devices; nobody at a TV. Part two (the three devices) not run: it waits for the user's "ready". The read line's message did not say "keep all": no line kept, the proof drop-in out. This run does not judge the three seconds (the emulator's decoder stalls; queue DC). Nothing committed by session A
---

Times are from the press (the emulator's `switch mark press`, plus 0.098 s for its clock; the script's own stamp), unless said otherwise. "Lost picture" uses the task's rule: no picture by 3 s, or the picture stopping before the resume. **The emulator's times are the emulator's, not the judgement:** its decoder stalls after a first frame on warm joins and on fresh starts, so the first picture, the resume and the three seconds are judged on the real devices in part two.

## The checks, one line each

1. **Met: before.**
   - **Time:** read line 22:29:24Z (17:29 Eastern), outside 01:45-05:30Z and 14:35-16:50Z; the 120 minutes run to 00:29:24Z.
   - **Units:** only `privyhub-companion` and `privyhub-diag` active, the `privyhub-session-review` timer installed and waiting. **27** `PRIVYHUB_*` lines (names from the companion's environment), 27 drop-ins, none of INFLIGHT, SAVE_ASIDE, ONE_CALL, WARM in any.
   - **The tree:** HEAD `e7cc1dbf`. `git status --short` = the 26 entries of `logs/b372_git_status.txt` plus `?? docs/memory/handoffs/SESSION_B_DONE_2026-12-05DC.md`, nothing else, nothing missing (27 entries). The status, `sha256(git diff HEAD)` (`ee9cb787…`) and the 12 untracked files' hashes went to scratch first.
   - **Hub suites, all OK:** `b359_switch_three_seconds` 29, `b356_switch_inflight` 21, `b357_switch_fast` 12, `b346_switch` 19, `b352_switch_fail_fast` 8, `b365_switch_last_seconds` 23, `b372_tv_casts_and_stalls` 11.
   - **JVM on the working tree, all OK (fresh run):** `B359SwitchThreeSecondsTest` 7, `B356SwitchInFlightTest` 8, `B238BuildIdentityTest` 7, `B365SwitchLastSecondsTest` 6, `B372TvCastsAndStallsTest` 20.
   - **Nobody playing** at the first read, and read again before the two restarts and each of the four game starts (two on the emulator, one Play on, one by the script). The owner watcher (once a second; an alarm on any owner but the three test devices) never raised.
2. **Met: the proof drop-in.** `switch-3s-proof.conf`: `[Service]` and the four lines; daemon-reload; one restart at **22:32:15.7Z**, nobody playing. **31** lines after (27 + the four). `cast.switch` = `{v: 1, fail_fast: 1, inflight: 1, save_aside: 1, one_call: 1, warm: 1}`. The journal from that restart to the close: no error, exception or traceback.
3. **Met: 3a, the bar from the menu (≤ 1.0 s), twice.** First frame with "Playing on Proof script / SWITCH HERE": **0.19 s** and **0.22 s** after `switch_started` (the last frame without it at -0.03 s and 0.00 s). Was 1.01-1.02 s: B375's 250-ms menu poll works. Both pauses `stopped_fast` (`warm_hold ok=false why=not_running`), as before.
4. **NOT MET: 3b, the bar from inside the stream (≤ 1.0 s), twice.**
   - **Try 1 (22:34:50.083Z):** `switch quiet read age_ms=303` at 0.40 s; the screen's close asked 17 ms later (0.41 s); the frames at 0.63 and 0.98 s show "Moved to Proof script" over the picture; the menu with the bar first at **1.28 s**. The close's own time: the window's close transition ran **1.13 s** (asked 0.41 s, finished 1.54 s; the menu under it from 1.28 s).
   - **Try 2 (22:35:37.722Z):** the bar at **0.54 s** (last frame without it 0.24 s); no quiet read logged (the notice came first); the close asked at 0.14 s and finished at 0.68 s (**0.54 s**).
   - **"Reconnecting…": drawn in no screenshot** (b1 28 frames, b2 28: stream or menu only). **No `native-stream-desync` from the emulator after a notice was read** (the run's one desync, 22:46:09Z, came during the emulator's own play 4.6 s before the next switch: see 13).
5. **Met: 3c, the bar after a take-over (≤ 1.0 s), twice.** **0.46 s** and **0.96 s** after `switch_started by=take_over` (try 2's 0.65-s frame is the screen's fade). Rows both tries: `switch_started by=take_over`, `switch_paused stream=held`, `warm_hold ok`, `switch_one_call by=take_over ok=true` (10-12 ms, `pads=reaimed`), **no `ownership_taken`**; the launch's answer `cast_joined: true`, `take_over: "switch"` in 0.15 s.
6. **Met: the take-over of another game, once** (22:40:29Z): `ownership_taken same_title=false`, no `switch_started`; the emulator showed "Proof script started another game. This one was ended and saved the normal way." The launch answered in 3.02 s. The script ended that game with `stop` (Don't Save, its owner).
7. **Met: the tap.** The script's Switch here held twice (no stream start). Each tap showed only **"It's moving to Proof script."** with OK; the app stayed on its menu (top activity MainActivity), never a stream screen: the preview (the bar) and the title (NOW PLAYING) in hold 1, the game page's Resume in hold 2. No `not_owner call=native-stream-start` row in the run and no `switch_refused reason=moving` (no press reached the hub; no `native-stream-start` in the access log in either hold).
8. **Met: the first device told (SAVE_ASIDE's check).** Step 4, twenty of twenty: 0.019-0.026 s (the script's press) and 0.031-0.098 s (the emulator's press), `told_ms` 0 in all 38 `switch_started` of the run. Never resumed before its save: `switch_kept` ok 37 of 37 (166-200 ms, at ≤ 0.40 s from the press) against resumes at ≥ 1.16 s; `switch_resume_waited` 0 ms in all 35.
9. **Met: the join (ONE_CALL's check).** Step 4: one `switch_started`, one `move_joined`, `switch_one_call` ok in each, 7-12 ms of its own, at 0.04-0.22 s from the press; `status_ms` 0, `pads_ms` 0-1, **`pads=reaimed` 20 of 20** (37 of 37 in the run); **no `launch` call** in step 4's access lines.
10. **NOT MET: the stream reaching the second device (≤ 0.3 s).** The start is answered in time (the script's 0.05-0.16 s), but the video waits for the next keyframe (B370's gate, ≤ 0.25 s; B376 says no IDR can be asked): the script's first packet at the sink 0.17-0.37 s (4 of 10 ≤ 0.3); the emulator's `warm_start` row 0.30-0.49 s (1 of 10), its start sent after its answer and screen (0.30-0.49 s).
11. **NOT MET: WARM's check, in its last part.** Met: `warm_start warm=true` in **20 of 20** step-4 switches (34 of 34 warm starts in the run; the 4 others are the two from the menu `not_running`, the held join never claimed, the refused pause); no `warm_floor ok=false` (34 of 34 ok), never 4000 → `ok=false` on a LAN. Not met: the emulator's warm losses **7 of 10** in step 4 are more than its fresh ones, **1 of 5**. (Of the 7, 5 came back by the ask with no fresh start; see 12.)
12. **Met: B373's order on every stalled warm join** (13 of the run's 17 resumed emulator joins stalled after their first frame).
    - **The ask:** "switch join stall: keyframe asked at once" at 1,008-1,306 ms after the start's answer, at **509-751 ms of quiet** (output_age; the gate's 250-ms tick), 1.31-1.70 s after the press.
    - **Picture back with no fall-back: 9 of 13**, at **0.55-0.79 s after the ask** (`resume watch: picked up` 2.10-2.33 s after the press); resumed at 2.27-2.98 s.
    - **A fresh start: 4 of 13**, each after a second ask (2,016-2,269 ms after the answer, `decoder_may_give_way=false`) and **1.007-1.011 s after that ask** (`no picture in 3024-3276 ms … a fresh start`); resumed 4.75-5.91 s.
    - **Never the 2.5-s fall-back while asks remained** (no fall-back before 3.0 s after the answer in the run).
13. **Met: B374, no bound after a resume.** 17 `switch join resumed: its bounds cancelled`; after none of them a `no picture` line, a `stream cannot start why=no_picture` or a `switch_join_failed` for that switch. **One resume was followed by a later stall** (22:46:07.6Z: `switch quiet read age_ms=346` 0.23 s after the latch, the app's `native-stream-desync output_silence 1457 ms` at 22:46:09.1Z, the hub's stall keep into slot 9 at 22:46:08Z): the game stayed with the emulator (no give-back) until the script's next switch at 22:46:11.7Z found it paused (`pause_ms` 7); the emulator's link restart was then refused `not_owner`, as it should be. So B374 was tested once, and held.
14. **Met: the five fresh starts beside the warm ones.** Each began with the emulator in its own stream and its picture moving (a 1.2-s on-device capture before each Back: 6-7 frames, the picture changing); then Back (the game paused), then its Resume (the preview). No `warm_start` row, no `switch_started` in any. **Clean 4:** resumed 4.25-4.63 s after the tap, no stall line. **Stopped after the first frame 1:** "none shown for 2000 ms", the resume watch's keyframe ask, picked up at 2.83 s, resumed 7.28 s after the tap. **Fresh 1 of 5 lost.**
15. **Met: every give-back, with its row and RESUME working.**
    - **The held join's bound** (22:42:00.9Z): `cast_failed` **45.03 s** after `switch_started`; the emulator told "Proof script didn't start it. The game is paused here."; **`warm_hold_ended why=not_claimed after_s=50`** 50.45 s after the hold. The emulator's RESUME then started fresh (no `warm_start`; `move_resumed_here`; its picture moving by screenshot).
    - **The taken port** (a UDP listener on the emulator's video port, inside the emulator, 22:51:01.6Z): the warm join re-aimed; the app logged `stream cannot start why=bind_video`; **`switch_join_failed` + `cast_failed` 0.53 s** after `switch_started`; the script told `move_failed` with RESUME at 0.61 s; its RESUME played. The listener is gone (no socket on the port, no `nc` on the emulator or the hub).
    - **A refused pause** (22:51:50.1Z): the runner `/plugins/games/status` names (`pid`, the AppImage's `AppRun`) stopped 3 s, the emulator's bar tapped 0.3 s in (a direct tap): **`switch_refused reason=pause_failed` 1.36 s** after `switch_started`, with `cast_failed`. The emulator (the asker) got "The hub couldn't pause the game to switch it. It's still on Proof script."; the script (the holder) a `move_failed` notice with RESUME, and its RESUME played. The runner continued (state `S`); the game played on. (`/status` `active_source` was empty in this run: the pid is the games plugin's status `pid`.)
    - **B370's fall-back:** shown 4 times, each after B373's asks (12): a second `native-stream-start` inside the same switch, answered fresh (no `warm_start`), the move open, `cast_done` at its picture. **Its 6-s bound was not shown:** no fresh start went without a picture.
    - **No failed kept save** (`switch_kept ok=false` never).
16. **Met: B372, the casts to a cast-only device.** "Proof cast-only", a second scripted device under the test pairing, polling as a TV on its menu **without `sw=1`**.
    - **Listed:** `cast-targets?all=1` from the switch-aware script, three times (22:45:43Z, 22:52:27Z, and after the last restart at 22:53:49Z): in `targets` with **`switch: 0`**; "needs updat…" nowhere in the answer (`unable` empty, or only the phone `not_open`).
    - **Play on** (22:52:27Z): `cast-request` "Sent to Proof cast-only. Waiting for it to start…" → its poll's pickup at once → its launch with `cast=` (1.98 s) → `cast-answer started` → **"Started on Proof cast-only."**, read by the asker (`cast_requested`, `cast_picked`, `cast_started`, `session_started`). Ended by its owner with `stop` (Don't Save).
    - **Move to** (22:52:56Z, the script owning the game it had started): `cast-move` "Moved to Proof cast-only" (2.81 s: the pause, the hub's keep, the stream down) → its pickup → its launch with `cast=` (`cast_joined`) → its stream and `native-stream-ready` → **`cast_move` `done`** (`move_started`, `cast_picked`, `move_joined`, `cast_done`). Ended by its owner with `stop` (Don't Save). The asker's `cast-result` after the move read "That request is gone." (a move's request is closed at its done).
    - **Its own Switch here** (22:52:16Z, the script holding the game): refused **`needs_update`**, "This device's PrivyHub needs updating to use Switch here. Play on and Move to still work with it."; one `switch_refused reason=needs_update` row and **nothing paused** (no `switch_paused`; the game played on).
17. **Met: saves.**
    - **Started from its normal boot:** the game three times (the emulator twice with Start Fresh; the script's own launch once), and Play on once; the other game once (the script's take-over).
    - **Ended Don't Save by their owners:** the other game (the script, `stop`, 22:40:50Z); the game by the script (`stop`, 22:52:23Z); Play on's game by the cast-only device (`stop`, 22:52:42Z); the moved game by the cast-only device (`stop`, 22:53:11Z). The emulator's first game ended through the other game's take-over ("the normal way": the hub's `stop`). **No SAVE pressed.**
    - **Unchanged:** slots 1-3 of every game, their pictures and the index: the same hashes before and after (209 lines; the index `55103797…`; the same as proof 2's "after").
    - **Scratch, changed:** the game's slot 0 and its picture (22:52:53Z, the move's kept save) and its slot 9 and picture (22:46:08Z, the stall keep in 13).
    - **No recovery save** (no recovery index).
18. **Met: the close** (THE END below): the proof drop-in out, one restart, 27 lines; the test pairing removed (`cmp` equal); no listener; the emulator never rooted, off, its adb server stopped; `e3_state --check` read; the tree as at the start but for this record.

## The emulator's switch times (not the judgement), beside the last run

| | this run (step 4, ten) | proof 2 (12-05, 21:42Z) |
|---|---|---|
| press → resumed, median | **2.45 s** | 4.54 s |
| worst | **5.91 s** | 6.83 s |
| best | **1.55 s** | 1.51 s |
| ≤ 3.0 s | **8 of 10** | 1 of 10 |
| lost pictures, warm (step 4) | **7 of 10** (5 back by the ask, 2 fresh starts) | 11 of 12 |
| lost pictures, fresh (Back → Resume) | **1 of 5** | 3 of 5 |
| lost pictures, warm, the whole run | 13 of 17 joins stalled (9 back by the ask, 4 fresh) | 20 of 22 |
| the script (null sink) | 1.16-1.29 s, 10 of 10 | 1.26-1.28 s |

These are the emulator's own times. Its decoder still gives one frame and stops on most warm joins; part two judges the three seconds on the real devices.

## The stages beside the budget (step 4: ten switches each way)

| stage | budget | the script joins | the emulator joins | met? |
|---|---|---|---|---|
| the first device told (`switch_started`) | ≤ 0.3 s | 0.019-0.026 s | 0.031-0.098 s | **met** (`told_ms` 0) |
| the join (`switch_one_call`) | ≤ 0.3 s | 0.04-0.15 s (8-12 ms of its own) | 0.15-0.22 s (7-12 ms) | **met** |
| the stream reaching the second device | ≤ 0.3 s | 0.17-0.37 s, the first packet at the sink (4 of 10); the start answered 0.05-0.16 s | 0.30-0.49 s (`warm_start` row; 1 of 10) | **not met** (the keyframe gate) |
| the first picture (the app's `switch mark first_frame`) | ≤ 1.0 s | n/a | warm 0.80-1.21 s (276-531 ms after the answer), 8 of 10 ≤ 1.0 | (the emulator's; not judged) |
| picture → resumed (`cast_done`; `ready_sent ms_since_first_frame`) | ≤ 1.0 s | n/a | 0.64-1.96 s (4 of 10 ≤ 1.0: the three with no stall and one fresh); ready 577-1075 ms after the picture | (not judged) |
| **press → resumed** | **≤ 3.0 s** | **1.16-1.29 s** | **1.55-5.91 s, median 2.45** (8 of 10) | (not judged) |

- **Warm rows on every one:** the emulator's joins all `floor_step=down_held` (5000 → 4000; levels 4000-7000, its overlay path), `warm_floor` in place 1,019-1,427 ms, `video_held_ms` 196-221, `video_gate=keyframe`; the script's all `up_after_resume` (4000 → 5000; levels 5000-7000, the LAN), 1,050-1,386 ms, ok. `switch_paused stream=held`, pause 101-117 ms, stop 0 (one 7 ms: 13).
- **The script's own start after a stopped-fast pause** (3a try 1): its `native-stream-start` answered at **6.08 s** (3a try 2: 1.34 s; proof 2: 1.06-1.33 s). Not a stage of the twenty; written down.

## The bar, timed three ways (frames from the emulator's own `screencap` loop, ~0.2-0.3 s apart, its clock + 0.098 s)

| way | try | `switch_started` (Z) | last frame without the bar | first frame with the bar | ≤ 1.0 s? | "Reconnecting…" | the close |
|---|---|---|---|---|---|---|---|
| (a) from the menu | 1 | 22:36:24.352 | -0.03 s | **0.19 s** | yes | — | — |
| (a) from the menu | 2 | 22:38:18.257 | 0.00 s | **0.22 s** | yes | — | — |
| (b) from inside the stream | 1 | 22:34:50.083 | 0.98 s (the notice over the picture) | **1.28 s** | **no** | no | quiet read 0.40 s; close asked 0.41 s, its transition 1.13 s |
| (b) from inside the stream | 2 | 22:35:37.722 | 0.24 s (the notice over the picture) | **0.54 s** | yes | no | close asked 0.14 s, its transition 0.54 s |
| (c) after a take-over | 1 | 22:38:52.479 | 0.16 s | **0.46 s** | yes | no | — |
| (c) after a take-over | 2 | 22:39:31.563 | 0.65 s (the fade) | **0.96 s** | yes | no | — |

## The table of seconds (every `switch_started` of the run)
Sources as in proof 2: the press (the emulator's `switch mark press` + 0.098 s, or the script's stamp); told `switch_started`; the join `switch_one_call`; the stream reaches it (the `warm_start` row for the emulator, the null sink's first video packet for the script); start answered (the access log's `native-stream-start` from the joining device); the first picture (`switch mark first_frame`); the stall asks (`switch join stall: keyframe asked at once`: seconds from the press, `since_answer_ms`, `output_age_ms`); the fall-back (`switch warm join: no picture … a fresh start`); resumed `cast_done`.

| case | switch (hub, Z) | joins | → told (≤ 0.3) | → join (≤ 0.3): ms; status / pads ms; pads | → the stream reaches it (≤ 0.3) | start answered | → first picture, app's mark (ms after answer) | stall asks: s from press (ms after answer, quiet ms) | fall-back to a fresh start | → the picture resumed | picture → resumed; ready after picture ms | **→ resumed (≤ 3.0)** | switch_paused: stream, pause / stop ms | warm_start: warm, floor_step, rate → target | warm_floor | kept ms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3b try 1: from inside the stream | 22:34:50 | script | 0.02 | 0.14: 10 ms; 0 / 0; reaimed | 0.28 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 103 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1375 ms | 185 |
| 3, back (bar) | 22:35:12 | emulator | 0.03 | 0.15: 11 ms; 0 / 0; reaimed | 0.42 (warm_start row) | 0.43 | 1.00 (427; warm) | 1.51 (1009, 581); 2.51 (2016, 594); 5.13 (1417, 525) | 3.52: a fresh start | 4.62 (892; fresh) | 1.20; 244 | **5.83** | held, 109 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1168 ms video held 203 keyframe | 167 |
| 3b try 2: from inside the stream | 22:35:37 | script | 0.02 | 0.14: 9 ms; 0 / 0; reaimed | 0.31 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.27** | held, 116 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1354 ms | 182 |
| 3, back (bar) | 22:35:55 | emulator | 0.03 | 0.15: 9 ms; 0 / 0; reaimed | 0.36 (warm_start row) | 0.36 | 0.94 (473; warm) | 1.70 (1306, 748) | — | the same | 2.04; 950 | **2.98** | held, 110 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1216 ms video held 200 keyframe | 179 |
| 3a try 1: from the menu | 22:36:24 | script | 0.02 | 0.04: 8 ms; 0 / 0; reaimed | 5.26 (first packet at the sink) | 6.08 | n/a (null sink) | — | — | — | — | **7.19** | stopped_fast, 5 / 6 | — (hold no: not_running) | — | 174 |
| 3, back (bar) | 22:36:57 | emulator | 0.03 | 0.15: 8 ms; 0 / 0; reaimed | 0.34 (warm_start row) | 0.34 | 0.88 (471; warm) | 1.38 (1022, 550) | — | the same | 1.67; 830 | **2.55** | held, 112 / 0 | true, down_held, 7000 → 4000 | 7000→4000 ok in place 1314 ms video held 196 keyframe | 169 |
| 3a try 2: from the menu | 22:38:18 | script | 0.02 | 0.04: 7 ms; 0 / 0; reaimed | 0.52 (first packet at the sink) | 1.34 | n/a (null sink) | — | — | — | — | **2.47** | stopped_fast, 6 / 5 | — (hold no: not_running) | — | 172 |
| 3, back (bar) | 22:38:34 | emulator | 0.02 | 0.15: 9 ms; 0 / 0; reaimed | 0.29 (warm_start row) | 0.30 | 0.83 (455; warm) | 1.34 (1011, 556) | — | the same | 1.68; 815 | **2.51** | held, 114 / 0 | true, down_held, 7000 → 4000 | 7000→4000 ok in place 980 ms video held 197 keyframe | 170 |
| 3c try 1: take-over | 22:38:52 | script | 0.02 | 0.14: 10 ms; 0 / 0; reaimed | 0.25 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.27** | held, 113 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1305 ms | 184 |
| 3, back (bar) | 22:39:16 | emulator | 0.03 | 0.15: 10 ms; 0 / 0; reaimed | 0.34 (warm_start row) | 0.35 | 0.87 (465; warm) | 1.37 (1008, 543); 2.63 (2269, 699) | 3.64: a fresh start | 4.79 (757; fresh) | 0.28; 218 | **5.07** | held, 111 / 1 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1117 ms video held 203 keyframe | 195 |
| 3c try 2: take-over | 22:39:31 | script | 0.02 | 0.14: 12 ms; 0 / 0; reaimed | 0.29 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 115 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1101 ms | 180 |
| 3, back (bar), before the other game | 22:40:04 | emulator | 0.03 | 0.14: 8 ms; 0 / 0; reaimed | 0.32 (warm_start row) | 0.32 | 0.94 (342; warm) | — | — | the same | 0.68; 767 | **1.61** | held, 101 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1265 ms video held 207 keyframe | 167 |
| 5 held 1: preview, title; the bound | 22:42:00 | script | 0.02 | 0.15: 10 ms; 0 / 0; reaimed | — | — | n/a (null sink) | — | — | — | — | **cast_failed 45.03** | held, 112 / 0 | — | — | 183 |
| 5 held 2: game page's Resume; then the script's stream | 22:43:59 | script | 0.02 | 0.14: 10 ms; 0 / 0; reaimed | 43.84 (first packet at the sink) | 43.61 | n/a (null sink) | — | — | — | — | **44.73** | held, 106 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1201 ms | 180 |
| 4, emulator 1 (END) | 22:44:55 | emulator | 0.04 | 0.15: 8 ms; 0 / 0; reaimed | 0.36 (warm_start row) | 0.37 | 0.94 (276; warm) | — | — | the same | 0.65; 783 | **1.60** | held, 101 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1066 ms video held 214 keyframe | 168 |
| 4, script 1 | 22:45:01 | script | 0.02 | 0.15: 12 ms; 0 / 0; reaimed | 0.17 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.29** | held, 117 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1194 ms | 182 |
| 4, emulator 2 (bar) | 22:45:10 | emulator | 0.04 | 0.16: 12 ms; 0 / 0; reaimed | 0.36 (warm_start row) | 0.37 | 0.91 (284; warm) | — | — | the same | 0.64; 750 | **1.55** | held, 112 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1416 ms video held 200 keyframe | 184 |
| 4, script 2 | 22:45:15 | script | 0.02 | 0.15: 12 ms; 0 / 0; reaimed | 0.37 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.26** | held, 114 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1201 ms | 182 |
| 4, emulator 3 (END) | 22:45:27 | emulator | 0.05 | 0.17: 11 ms; 0 / 0; reaimed | 0.38 (warm_start row) | 0.38 | 0.92 (431; warm) | 1.67 (1267, 751) | — | the same | 1.96; 875 | **2.88** | held, 114 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1263 ms video held 200 keyframe | 184 |
| 4, script 3 | 22:45:34 | script | 0.03 | 0.15: 10 ms; 0 / 0; reaimed | 0.35 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.28** | held, 109 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1152 ms | 178 |
| 4, emulator 4 (bar) | 22:45:43 | emulator | 0.03 | 0.15: 9 ms; 0 / 0; reaimed | 0.36 (warm_start row) | 0.37 | 0.89 (484; warm) | 1.40 (1009, 524) | — | the same | 1.67; 758 | **2.56** | held, 110 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1427 ms video held 221 keyframe | 182 |
| 4, script 4 | 22:45:49 | script | 0.02 | 0.14: 9 ms; 0 / 0; reaimed | 0.36 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.27** | held, 112 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1150 ms | 182 |
| 4, emulator 5 (END) | 22:46:01 | emulator | 0.04 | 0.15: 7 ms; 0 / 0; reaimed | 0.38 (warm_start row) | 0.39 | 0.93 (451; warm) | 1.43 (1008, 553); 2.69 (2269, 677); 5.30 (1432, 762) | 3.70: a fresh start | 4.80 (669; fresh) | 1.11; 40 | **5.91** | held, 103 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1267 ms video held 201 keyframe | 194 |
| 4, script 5 | 22:46:11 | script | 0.02 | 0.04: 9 ms; 0 / 0; reaimed | 0.22 (first packet at the sink) | 0.05 | n/a (null sink) | — | — | — | — | **1.16** | held, 7 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1386 ms | 169 |
| 4, emulator 6 (bar) | 22:46:20 | emulator | 0.04 | 0.15: 8 ms; 0 / 0; reaimed | 0.30 (warm_start row) | 0.30 | 0.80 (492; warm) | 1.31 (1008, 516); 2.31 (2017, 509) | 3.32: a fresh start | 3.91 (86; fresh) | 0.83; 700 | **4.75** | held, 103 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1019 ms video held 207 keyframe | 184 |
| 4, script 6 | 22:46:28 | script | 0.02 | 0.14: 8 ms; 0 / 0; reaimed | 0.23 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 110 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1050 ms | 182 |
| 4, emulator 7 (END) | 22:46:40 | emulator | 0.03 | 0.16: 11 ms; 0 / 0; reaimed | 0.31 (warm_start row) | 0.31 | 0.81 (472; warm) | 1.31 (1012, 533) | — | the same | 1.46; 594 | **2.27** | held, 114 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1367 ms video held 196 keyframe | 185 |
| 4, script 7 | 22:46:47 | script | 0.02 | 0.15: 10 ms; 0 / 0; reaimed | 0.32 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.27** | held, 116 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1101 ms | 185 |
| 4, emulator 8 (bar) | 22:46:55 | emulator | 0.04 | 0.15: 10 ms; 0 / 0; reaimed | 0.48 (warm_start row) | 0.49 | 1.04 (304; warm) | — | — | the same | 0.65; 756 | **1.69** | held, 102 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1318 ms video held 202 keyframe | 183 |
| 4, script 8 | 22:47:01 | script | 0.02 | 0.14: 11 ms; 0 / 0; reaimed | 0.23 (first packet at the sink) | 0.14 | n/a (null sink) | — | — | — | — | **1.26** | held, 102 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1300 ms | 166 |
| 4, emulator 9 (END) | 22:47:13 | emulator | 0.04 | 0.16: 12 ms; 0 / 1; reaimed | 0.34 (warm_start row) | 0.35 | 0.87 (471; warm) | 1.37 (1025, 549) | — | the same | 1.48; 577 | **2.35** | held, 103 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1367 ms video held 203 keyframe | 168 |
| 4, script 9 | 22:47:19 | script | 0.02 | 0.14: 10 ms; 0 / 0; reaimed | 0.35 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 105 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1160 ms | 181 |
| 4, emulator 10 (bar) | 22:47:28 | emulator | 0.10 | 0.22: 9 ms; 0 / 0; reaimed | 0.39 (warm_start row) | 0.40 | 1.21 (531; warm) | 1.46 (1041, 509) | — | the same | 1.74; 1075 | **2.94** | held, 109 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1382 ms video held 217 keyframe | 192 |
| 4, script 10 | 22:47:35 | script | 0.02 | 0.15: 10 ms; 0 / 0; reaimed | 0.31 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.27** | held, 117 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1099 ms | 183 |
| 4 set-up (not counted): back for the fresh starts | 22:48:03 | emulator | 0.04 | 0.17: 7 ms; 0 / 0; reaimed | 0.54 (warm_start row) | 0.54 | 1.05 (464; warm) | 1.56 (1011, 547) | — | the same | 1.67; 811 | **2.73** | held, 114 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1174 ms video held 212 keyframe | 166 |
| 5 set-up (not counted) | 22:50:52 | script | 0.02 | 0.14: 12 ms; 0 / 0; reaimed | 0.20 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.28** | held, 106 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 967 ms | 200 |
| 5, the taken port | 22:51:01 | emulator | 0.04 | 0.14: 7 ms; 0 / 0; reaimed | 0.28 (warm_start row) | 0.29 | — | — | — | — | — | **cast_failed 0.58** | held, 87 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1070 ms video held 207 keyframe | 171 |
| 5, the refused pause | 22:51:50 | emulator | 0.04 | — | — | — | — | — | — | — | — | **cast_failed 1.40** | — | — | — | — |

"→ the picture resumed" is the fresh start's first frame when the fall-back ran ("the same" = the warm first frame was the one the game resumed on, after the ask's rebuild when there was a stall). The held join 2's 43.6-s start is the script's own stream begun by hand after the tap.

## Before
- **The build: the WORKING tree, as the prompt asked** (queue DB's and queue DC's uncommitted app changes in it; not a clean worktree of HEAD).
  - The overlay library `8e45a2be…` = `AAR_PIN`.
  - x86_64 test build `e7cc1dbf+dirty` / **428**, `aa0848a2…`, 19,747,675 bytes, `lib/x86_64` only, in `PrivyHub/app/build/switch_3s_proof_3_e7cc1dbf_dirty/` (git-ignored). Its dex carries queue DC's strings (`switch join stall: keyframe asked at once`, `switch join resumed: its bounds cancelled`, `owner_poll`, `stall_ask`).
  - Installed on the emulator over proof 2's copy (`a92eb106…`) and read back `aa0848a2…`. No property set (`debug.privyhub.*` none: the warm gate, the 250-ms tick, the quiet read, the fall-back, the stall ask and the owner poll all on).
- **Slots:** 209 lines hashed (every slot 1-3 file the index names, the states folder, the index; no recovery index), the same as proof 2's "after".
- **The pairing file:** `paired_devices.json` copied (`c6e0c10d…`, the same as proof 2's copy).
- **Counts:** none moved (no "keep all").

## Set-up
- **The emulator:** headless, its own adb server and serial; its network on throughout. On at 22:31:58Z; its clock 0.098 s behind the hub's (three reads). Its log kept with `logcat` to scratch from boot, never interrupted (no `adb root` this run). No `FATAL` in it.
- **"Proof script"** paired under the test pairing: a signed setup with its media host declared, a null sink on its four ports, polling with `sw=1` as a handheld every 0.25 s. **"Proof cast-only"** paired the same way, its own null sink, polling as a TV on its menu **without `sw=1`** every 0.25 s. Both setups signed again after the last restart (their tokens dropped), for the last targets read.
- **The emulator's app** kept its pairing "PrivyHub emulator test" (handheld); one REFRESH after the install.
- **The game:** the same SNES game as proof 2, started on the emulator with Launch on Companion → Start Fresh at 22:33:48Z and again at 22:41:10Z. The second start lost its picture (`resume_no_picture` at 15 s, as proof 2's first start); its RESUME brought it back (picked up at 2.55 s).
- **Screenshots:** only from the emulator's own `screencap` loop on the device (~0.2-0.3 s apart, the emulator's clock + 0.098 s), around each bar try, the tap, the start checks and before each fresh start. No hub-side screenshot loop. None during step 4's twenty switches.

## THE END (the read line's message did not say "keep all")
- **Out (22:53:30.9Z).** Nobody playing (read twice). `switch-3s-proof.conf` moved to `~/privyhub_dropins_off/switch-3s-proof.conf.2026-12-05c`; daemon-reload; **one** restart. After: **27** lines with the same names as before, 27 drop-ins, no proof drop-in; `cast.switch` = `{v: 1, fail_fast: 1}`; the journal since: no error.
- **B372 stays:** after that restart, with the cast-only device polling on its menu, `cast-targets?all=1` listed it with `switch: 0` (22:53:49Z). (The first read, 22:53:43Z, came before its poller was back from the restart and did not list it; the second, with its poll fresh, did.)
- **Ready at the user's word:** none on its own. One sentence each:
  - `PRIVYHUB_SWITCH_INFLIGHT`: the tap and the bar from the menu (0.19-0.22 s) and after a take-over (0.46-0.96 s) were met, but from inside the stream one try was 1.28 s (the window's close transition took 1.13 s).
  - `PRIVYHUB_SWITCH_SAVE_ASIDE`: its own check was met (told 0.02-0.10 s in all twenty, never resumed before `switch_kept`), but it keeps only with INFLIGHT.
  - `PRIVYHUB_SWITCH_ONE_CALL`: its own check was met (one `move_joined`, `pads=reaimed`, no launch call in all twenty), but it keeps only with INFLIGHT.
  - `PRIVYHUB_SWITCH_WARM`: every warm pair was `warm=true` and no `warm_floor` failed, but the emulator lost 7 of 10 warm pictures against 1 of 5 fresh ones (5 of the 7 came back by the ask without a fresh start).
- **No count moved** (27 → 27): no source file edited, no KNOWN_ISSUES insertion.

## The close
- **The test pairing removed:** `paired_devices.json` written back from the copy (the hub reads it on each call); `cmp` equal; both scripted devices' setups now refused (`unknown-device`).
- **Nothing left behind:** no listener (no socket on the emulator's video port, no `nc` on the emulator or the hub); the scripted devices' pollers and sinks and the owner watcher stopped; the runner continued after its 3-s stop.
- **The emulator** never rooted (`shell`); powered off (clean); its adb server stopped. The hub's other adb server (not this run's) untouched.
- **`e3_state --check`** (22:54:20Z): `ok` true, `apk` CONFIRMED (the app's own report), preflight `ok` true (every drop-in check true, `game_active` false), retroarch 0, encoder 0, the companion's MainPID serving the port, the TV box on its own connection (not read over adb).
- **Rules kept:** no adb to a real device; nothing installed on one; no device APK built; no sudo, no nft; the Opal untouched; no second companion; no source file edited.
- **The tree at the close:** the same `git status --short` (27 entries), the same `sha256(git diff HEAD)` and the same untracked hashes as at the start, plus this record. **This run added or changed in the tree only this record** (`?? docs/memory/evidence/SWITCH_3S_PROOF_3_2026-12-05.md`). Queue DB's files and queue DC's files are as their records list them; `SWITCH_3S_PROOF_2_2026-12-05.md` is session A's last run; `_cowork_prompt.txt` and `_cowork_prompt_b.txt` are the user's prompt files.
- **Left outside the tree, not deleted:** the scratch folder `~/s3p3_scratch` (the scripts, the test pairing's dead keys and tokens, the emulator's log, the frames, which show a title, the tables' inputs and `table3.json`, the suite, build and JVM logs, the tree records). Its `tmp` holds the emulator's own start log only.

## What I would change (for session B)
1. **The close from inside the stream:** on a "moved" notice the stream screen asks to close in ≤ 20 ms, but the window's close transition ran 1.13 s once (0.54 s the other time), and the bar is only seen when it ends. Finish that screen with no transition on a notice, so the menu with the bar is shown at once.
2. **The second ask:** all 4 fall-backs came after a second ask sent with `decoder_may_give_way=false`; every first ask (give-way true) that recovered did so in 0.55-0.79 s. Let the decoder rebuild on the second ask too, before a fresh start.
3. **The ask's quiet:** 509-751 ms of quiet at the ask, not 500, because the look rides the gate's 250-ms tick; look every 100 ms (as the quiet read does) to save up to 0.25 s.
4. **The keyframe gate** is still the stream-reaching stage's miss (0.17-0.49 s): an encoder that makes an IDR on demand (B376's note) would meet it.
5. **The script's start after a stopped-fast pause** took 6.08 s once (1.34 s the next time): read why.
6. **The task:** the refused pause's pid is `/plugins/games/status` `pid` (the runner); `/status` `active_source` was empty here. And the last B372 read needs the cast-only device's poll restarted after the restart before reading.
