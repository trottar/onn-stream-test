SWITCH 3S PROOF 2: 11/15 checks as written (not met: 3a the bar from the menu, 3b the bar from inside the stream, WARM's check, press → game resumed ≤ 3.0 s); press → game resumed median 4.54 s (was 3.89 s), worst 6.83 s (was 5.33 s), best 1.51 s, ≤ 3.0 s in 1/10; warm 22/22; lost pictures warm 11/12, fresh 3/5; lines out, ready: none on their own (SAVE_ASIDE and ONE_CALL met their own checks, but keep only with INFLIGHT) | not met: PRIVYHUB_SWITCH_INFLIGHT (the bar), PRIVYHUB_SWITCH_WARM (the emulator's warm losses); the companion's lines 27 → 27

---
memory_schema: 1
as_of: 2026-12-05
status: EVIDENCE — session A, handoffs/SWITCH_3S_PROOF_TASK.md part one with every "Queue DB (inserted)" part (_cowork_prompt.txt; read line 21:19:57Z, 16:19 Eastern; on HEAD e7cc1dbf plus queue DB's UNCOMMITTED tree, at the user's word; closed about 22:05Z). The emulator and a scripted second device; nobody at a TV. Part two (the three devices) not run: it waits for the user's "ready". The read line's message did not say "keep all": no line kept, the proof drop-in out. Nothing committed by session A
---

The times are from the press (the emulator's `switch mark press`, plus 0.092 s for its clock; the script's own stamp), unless said otherwise. "Lost picture" uses the task's rule: no picture by 3 s, or the picture stopping before the resume.

## The checks, one line each

1. **Met: before.**
   - **Time:** read line 21:19:57Z (16:19 Eastern), outside 01:45-05:30Z and 14:35-16:50Z, so the 16:37Z catch-up had already run; the 120 minutes ran to 23:19:57Z.
   - **Units:** only `privyhub-companion` and `privyhub-diag` active, and the `privyhub-session-review` timer installed and waiting. **27** `PRIVYHUB_*` lines (names read from the companion's environment) and 27 drop-ins, none of the four lines in any. The companion had started 14:27:40 Eastern.
   - **The tree:** HEAD `e7cc1dbf`. `git status --short` showed the 15 entries of `logs/b365_git_status.txt` (the log itself is git-ignored), each present, plus two more:
     - ` M _cowork_prompt.txt` (the user's own prompt file);
     - `?? docs/memory/handoffs/SESSION_B_DONE_2026-12-05DB.md`, queue DB's own close note. It was written 22 s after that list (15:39:30 against 15:39:08 Eastern) and names the list itself; every earlier queue's close note went into that queue's commit.

     I counted both as not "anything else" and went on. They are listed here so the user can judge. The status, `sha256(git diff HEAD)` (`b615ae3d…`) and the untracked files' hashes were written to scratch before anything else.
   - **Suites, all OK:** `b359_switch_three_seconds` 29, `b356_switch_inflight` 21, `b357_switch_fast` 12, `b346_switch` 19, `b352_switch_fail_fast` 8, `b365_switch_last_seconds` 23. JVM on the working tree: `B359SwitchThreeSecondsTest` 7, `B356SwitchInFlightTest` 8, `B238BuildIdentityTest` 7, `B365SwitchLastSecondsTest` 6.
   - **Nobody playing** at the first read (`active`, `paused` false), and read again before both restarts and each of the three game starts. The run's watcher read the owner word once a second and would raise an alarm on any owner but the two test devices; it never raised.
2. **Met: the proof drop-in.** `switch-3s-proof.conf`: exactly `[Service]` and the four lines; daemon-reload; one restart at **21:23:47Z**, nobody playing. **31** lines after (27 + the four). `cast.switch` = `{v: 1, fail_fast: 1, inflight: 1, save_aside: 1, one_call: 1, warm: 1}`. The journal from that restart to the close (12,567 lines, read with its zone): no error, exception or traceback.
3. **NOT MET: 3a, the bar from the menu (≤ 1.0 s), twice.**
   - Try 1: the label is first seen in the frame **1.02 s** after `switch_started` and was absent at 0.78 s.
   - Try 2: first seen at **1.01 s**, absent at 0.77 s.

   Both were stopped-fast pauses (`warm_hold ok=false why=not_running`). The bar follows the menu's own 1-s read, unchanged by queue DB, so it lands near 1.0 s. Neither try shows it inside 1.0 s.
4. **NOT MET: 3b, the bar from inside the stream (≤ 1.0 s, never "Reconnecting…"), twice.**
   - **Try 1:** the quiet read came at `age_ms=344`, 0.44 s after `switch_started`, and the app asked to close the screen 34 ms later (emulator clock). The close then took until the frame at **1.22 s**: it showed **"Reconnecting… The game is paused until the stream returns"** with the "Moved to Proof script" notice under it. The menu with the bar came at **1.58 s**.
   - **Try 2:** the notice over the picture at 0.65 s, then the menu and bar at **0.98 s**, no "Reconnecting…".

   The emulator's own capture loop (a `screencap` every ~0.25 s) was running in both tries and slows the emulator (see 12). Frames: `shots/b1`, `shots/b2`.
5. **Met: 3c, the bar after a take-over (≤ 1.0 s), twice.**
   - **The bar:** 0.57-**0.90 s** and 0.34-**0.67 s** after `switch_started`, never "Reconnecting…".
   - **The rows, both tries:** `switch_started by=take_over`, `switch_paused stream=held`, `warm_hold ok`, `switch_one_call by=take_over ok=true` (8-11 ms, `pads=reaimed`), and **no `ownership_taken` row**.
   - **The launch's answer:** `cast_joined: true`, `take_over: "switch"`, in 0.14-0.15 s.
6. **Met: the take-over of another game, once** (21:41:17Z): `ownership_taken same_title=false`, no `switch_started`. The emulator's game ended with the words "Proof script started another game. This one was ended and saved the normal way." The launch took 3.30 s. The script then ended that game with `stop` (Don't Save, by its owner).
7. **Met: 5, the tap.** The script's Switch here was held twice (no stream start). Each tap showed only **"It's moving to Proof script."** with OK and left the app on its menu, never on a stream screen:
   - the emulator's preview;
   - the title (NOW PLAYING);
   - the game page's Resume.

   No `not_owner call=native-stream-start` row and no `switch_refused reason=moving` row (no press reached the hub). The only `not_owner` rows were the emulator's own stream closing (heartbeat, stop, one desync).
8. **Met: SAVE_ASIDE's check.** The first device was told 0.020-0.064 s after the press in all 22 step-4 switches (`told_ms` 0 in all 43 of the run). It was never resumed before its save: `switch_kept` ok 42 of 42 in the run (166-201 ms), at 0.29-0.35 s against a resume at ≥ 1.26 s, and `switch_resume_waited` 0 ms each time.
9. **Met: ONE_CALL's check.** Every switch but the refused pause had one `switch_started`, one `move_joined` and `switch_one_call` ok (6-14 ms in step 4; `status_ms` 0, `pads_ms` 0, **`pads=reaimed` 22 of 22**). Step 4 had no `launch` call (the run's launches: two game starts, two take-overs, the other game).
10. **NOT MET: WARM's check, in its last part.**
    - **Met:** `warm_start warm=true` in **22 of 22** step-4 switches (39 of 43 in the run; the other four are the two from the menu with `not_running`, the held join that was never claimed, and the refused pause). No `warm_floor ok=false` in the run (39 of 39 ok). Never 4000 → `ok=false` on a LAN: the script's steps were 4000 → 5000, all ok.
    - **Not met:** the emulator's warm losses, **11 of 12**, are more than its fresh ones, **3 of 5** (below).
11. **NOT MET: press → game resumed ≤ 3.0 s.** The script (a null sink) 10 of 10 (1.26-1.28 s). **The emulator 1 of 10** (1.51 s; the other nine 4.30-6.83 s, after the warm join's fall-back), and 2 more tries lost both pictures (counted apart).
12. **Met: the five fresh starts beside the warm ones.** Five times: Back from the emulator's own game (paused), then its Resume (the preview). No `warm_start` row in any.
    - **Clean, 2:** the decoder's first output at 0.37 s, no stall.
    - **Stopped after the first frame, 2:** the first output at 0.55 s, then "none shown for 2000 ms" and a keyframe asked; the picture back at 2.80 and 2.85 s. Counted lost: the picture stopped before the resume.
    - **No picture, 1:** `resume_no_picture` at 15 s.

    **Fresh 3 of 5 lost.** The fifth was run twice: the first try at 21:48:52Z did nothing, because the error box from the fourth took its Back; that try is not counted.
13. **Met: every give-back, with its row and RESUME working.**
    - **The held join's bound** (21:38:21Z): `cast_failed` **45.11 s** after `switch_started`. The emulator was told "Proof script didn't start it. The game is paused here." with RESUME. **`warm_hold_ended why=not_claimed after_s=50`** came 50.35 s after the hold. The emulator's RESUME then started fresh (no `warm_start`; `move_resumed_here`; a picture at 2.77 s).
    - **The taken port** (`nc -u -l` on the emulator's video port, inside the emulator, 21:51:12Z): the warm join re-aimed. The app logged "stream cannot start why=bind_video". **`switch_join_failed` + `cast_failed` 0.75 s** after `switch_started`; the script was told with RESUME at 0.84 s, and its RESUME played. The listener is gone (none on the port, no `nc` process).
    - **A refused pause** (21:52:20Z): **`switch_refused reason=pause_failed` 1.36 s** after `switch_started`, with `cast_failed`. The script (the asker) got "The hub couldn't pause the game to switch it. It's still on PrivyHub emulator test." The emulator (the holder) was told the same with RESUME, and its RESUME played (2.81 s).
      - *How it was made:* the script's Switch here 0.3 s into a 3-s SIGSTOP of **the game's process the hub's status names** (the RetroArch AppImage's runner), then SIGCONT.
      - *The first try* (21:51:49Z) stopped RetroArch's own process and pressed the emulator's bar 2.4 s into the stop. The pause answered in 105 ms and the switch went through (`cast_done`): **stopping RetroArch's own process does not refuse a pause; stopping its runner does.**
    - **B370's two, both shown:**
      - **The fall-back:** in 20 of 22 warm emulator joins, the app logged `switch warm join: no picture in 2521-2575 ms; a fresh start`. A second `native-stream-start` followed inside the same switch, answered fresh (no `warm_start`), with the move still open and `cast_done` at its picture: 16 of the 20.
      - **Its bound:** 4 of the 20 had no picture by 6 s: "the fresh start had no picture in 6489-6490 ms; given back", `stream cannot start why=no_picture`, then `switch_join_failed` + `cast_failed` **9.53-9.63 s** after the press (never the 45-s bound). The script was told with RESUME 0.1 s later each time, and its RESUME played.
      - **Once, the 6-s bound fired after the switch had finished** (21:29:30Z: `cast_done` at 4.52 s, then "given back" at about 6.5 s). The hub had already moved the game, so it was not given back: the emulator kept the game paused on its menu, with no stream, until it was resumed by hand.
    - **No failed kept save** (`switch_kept ok=false` never).
14. **Met: saves.**
    - **Started from its normal boot:** the game twice (Start Fresh), the other game once (the script's launch).
    - **Ended Don't Save by their owners:** the other game by the script (`stop`, 21:41:32Z); the game by the emulator (END → Don't Save, 21:53:09Z). The emulator's first game ended through the other game's take-over ("the normal way": the hub's `stop`). No SAVE pressed.
    - **Unchanged:** slots 1-3, their pictures and the index have the same hashes before and after (209 lines; index `55103797…`).
    - **Scratch, changed:** the game's slot 0 and its picture (last at 21:51:52Z, a switch's kept save) and its slot 9 and picture (21:45:54Z, a stall save).
    - **No recovery save** (no recovery index).
15. **Met: the close** (THE END below).
    - The proof drop-in out; one restart with nobody playing; **27** lines with the same names as before; `cast.switch` = `{v: 1, fail_fast: 1}`.
    - The test pairing removed: `paired_devices.json` written back from the copy and `cmp` equal after the restart; the script's setup now refused (`unknown-device`).
    - No listener left. The emulator never rooted (`shell`), then off, and its adb server stopped. `e3_state --check` read.
    - The tree as at the start but for this record (below).

## The stages beside the budget (step 4: ten switches each way; the emulator's two tries that lost both pictures counted apart)

| stage | budget | the script joins (null sink) | the emulator joins | met? | the last run (12-05, 1518cb40) |
|---|---|---|---|---|---|
| the first device told (`switch_started`) | ≤ 0.3 s | 0.020-0.022 s | 0.041-0.064 s | **met** (`told_ms` 0) | 0.02-0.03 / 0.04-0.09 s |
| the join (`switch_one_call`, in the answer) | ≤ 0.3 s | 0.13-0.15 s (8-14 ms of its own) | 0.15-0.19 s (6-10 ms of its own) | **met** | 0.13-0.16 / 0.17-0.21 s |
| the stream reaching the second device | ≤ 0.3 s | 0.27-0.38 s, the first packet at the sink; the start answered at 0.14-0.17 s | 0.30-0.37 s (`warm_start` row; the start answered at once, even with the step down) | **not met** (script 3 of 10, emulator 1 of 12). The answer is in time; the script's first packet now waits for the next keyframe (B370's gate) | script 0.14-0.18 s; emulator 0.38-0.58 s, start 1.6-2.0 s with the splice |
| the first picture (the app's `switch mark first_frame`) | ≤ 1.0 s | n/a | warm: 0.82-1.10 s (362-554 ms after the answer), 11 of 12 ≤ 1.0, **but kept in 1 of 12**. The picture that resumed: 0.84 s (the one kept warm); 3.43-4.07 s (nine fresh fall-backs) | **not met** (1 of 10 resumed on a picture ≤ 1.0 s) | 0.60-0.94 s (4), 1.01-1.03 (2), 3.18-3.32 spliced |
| the game resumed after the picture (`cast_done`; the app's `ready_sent ms_since_first_frame`) | ≤ 1.0 s | n/a | the warm one 0.67 s (ready 707 ms after the picture); the fresh ones 0.34-2.80 s (6 of 10 ≤ 1.0: the four over 1.0 are the fresh starts that stalled after their first frame and came back at about 2.8 s) | **not met** | 1.45-4.10 s |
| **press → game resumed** | **≤ 3.0 s** | **1.26-1.28 s** (10 of 10) | **1.51 s; 4.30-6.83 s** (1 of 10; median 4.54 s) | emulator **not met** | 2.39-5.33 s, median 3.89 (4 of 10) |

- **The emulator's own decoder today.** On every warm join it took the floor's keyframe, gave **one** first frame (0.82-1.10 s) and then nothing more ("frames arriving, none shown for 2000 ms"); 2 of 22 warm joins kept their picture. Its fresh starts do the same, but recover at about 2.8 s, when the resume watch asks for a keyframe. **The warm join's fall-back fires at 2.5 s, just before that recovery**, so each lost warm join becomes a fresh start of about 1 s, which itself stalls and recovers. That is the 4.3-6.8 s.
- **Every emulator warm join was a step down** (`floor_step=down_held`, 5000 or 7000 → 4000, `video_held_ms` 194-222, `video_gate=keyframe`, the step 1,230-1,486 ms). Its start was answered at once (0.30-0.37 s), not after the step (was 1.6-2.0 s): **B367 works**. Every script join was a step up after the resume (`up_after_resume`, 4000 → 5000, 1,091-1,202 ms, ok): **B368 works** (12-05's 4000 → 7000 `ok=false` is gone; the script's path got 5000-7000, the emulator's overlay path 4000-7000). No join without a step happened this run, because the script's LAN path never stays at 4000. So the "no step" case that ran 2.39-2.66 s last run was not tried.
- **The warm gate** ("the join's gate at 2 ticks … ticks every 250 ms") was in all 12 step-4 emulator joins, and 23 times in the run (B369). The one warm picture kept sent its ready 707 ms after the picture (on the 0.50-0.75 s design, plus the call), and 1,029 ms on the other (step 3).
- **The quiet read** (B365) was logged 64 times, at `age_ms` 267-429. It closed the stream screen on its notice in 3 of the 4 bar tries from a stream; on the slowest, "Reconnecting…" was drawn while the screen closed.

## The bar, timed three ways (step 3; frames from the emulator's own capture, ~0.25 s apart, its clock + 0.092 s)

| way | try | `switch_started` (Z) | last frame without the bar | first frame with the bar | ≤ 1.0 s? | "Reconnecting…" |
|---|---|---|---|---|---|---|
| (a) from the menu | 1 | 21:33:18.755 | 0.78 s | 1.02 s | **no** (not shown) | — |
| (a) from the menu | 2 | 21:35:48.230 | 0.77 s | 1.01 s | **no** (not shown) | — |
| (b) from inside the stream | 1 | 21:28:44.634 | 1.22 s ("Reconnecting…" + the notice) | 1.58 s | **no** | **yes**, at 1.22 s |
| (b) from inside the stream | 2 | 21:32:16.706 | 0.65 s (the notice over the picture) | 0.98 s | yes | no |
| (c) after a take-over | 1 | 21:36:39.036 | 0.57 s (the notice over the picture) | 0.90 s | yes | no |
| (c) after a take-over | 2 | 21:37:30.422 | 0.34 s | 0.67 s | yes | no |

## The emulator's lost pictures, counted apart

| | runs | lost | how |
|---|---|---|---|
| warm joins, step 4 | 12 | **11** | each: the first frame, then none; the fall-back at 2.5 s. 9 then resumed fresh (4.30-6.83 s); 2 lost the fresh one too (given back at 9.53-9.63 s) |
| fresh starts, step 4 (Back → Resume) | 5 | **3** | 2 stopped after the first frame (back at 2.80 and 2.85 s); 1 had no picture in 15 s |
| warm joins, the whole run | 22 | 20 | the two kept: step 3 (1.92 s) and step 4 (1.51 s) |
| fresh starts, the whole run, outside step 4 | 9 set-up starts and resumes, and 20 fall-backs | 2 set-up, 4 fall-backs with no picture by 6 s | the first game start (`resume_no_picture`); once mid-play at 21:27:22Z while two screenshot loops on the hub ran against the emulator (those loops stopped for good). The others stalled after their first frame and came back at 2.5-2.8 s |

The app never crashed (no `FATAL`).

## The table of seconds (every `switch_started` of the run)
Sources:
- **The press:** the emulator's `switch mark press` (+0.092 s), or the script's own stamp.
- **Told:** `switch_started`. **The join:** `switch_one_call`.
- **The stream reaches it:** the `warm_start` row (the emulator), or the null sink's first video packet (the script). **Start answered:** the access log's `native-stream-start` from the joining device.
- **The first picture:** the app's `switch mark first_frame` (its `ms_since_answer`).
- **The fall-back:** the app's `switch warm join: no picture`. **Ready after the picture:** the app's `switch mark ready_sent ms_since_first_frame`.
- **Resumed:** `cast_done`.

"→ the picture resumed" is the fresh start's first frame when the fall-back ran. In the 21:45:09 row the access log has only the fresh start's line (3.02 s), so the warm start's 0.32 s is from its row.

| case | switch (hub, Z) | joins | → told (≤ 0.3) | → join (≤ 0.3): ms; status / pads ms; pads | → the stream reaches it (≤ 0.3) | start answered | → first picture, app's mark (ms after answer) | warm join's fall-back | → the picture resumed (ms after answer) | picture → resumed; ready after picture | **→ resumed (≤ 3.0)** | switch_paused: stream, pause / stop ms | warm_start: warm, floor_step, rate → target | warm_floor | kept ms | lost picture |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3b try 1: from inside the stream | 21:28:44 | script | 0.02 | 0.14: 8 ms; 0 / 0; reaimed | 0.21 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | **1.26** | held, 106 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1532 ms | 182 | — |
| 3, back (bar) | 21:29:30 | emulator | 0.04 | 0.15: 7 ms; 0 / 0; reaimed | 0.42 (warm_start row) | 0.42 | 1.00 (418; warm) | at 3.02: a fresh start | 4.19 (633; fresh) | 0.34; 347 ms | **4.52** | held, 105 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1073 ms, video held 208 keyframe | 167 | warm; then the fresh one after cast_done |
| 3b try 2: from inside the stream | 21:32:16 | script | 0.03 | 0.14: 10 ms; 0 / 0; reaimed | 0.25 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | **1.28** | held, 104 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1100 ms | 183 | — |
| 3, back (bar) | 21:32:41 | emulator | 0.04 | 0.16: 11 ms; 0 / 0; reaimed | 0.43 (warm_start row) | 0.44 | 1.02 (417; warm) | at 3.04: a fresh start | 4.15 (862; fresh) | 0.59; 318 ms | **4.75** | held, 113 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1078 ms, video held 213 keyframe | 185 | warm |
| 3a try 1: from the menu | 21:33:18 | script | 0.02 | 0.04: 7 ms; 0 / 0; reaimed | 0.51 (first packet at the sink) | 1.33 | n/a (null sink) | — | — | — | **2.44** | stopped_fast, 5 / 5 | — (hold no: not_running) | — | 179 | — |
| 3, back (bar) | 21:33:50 | emulator | 0.04 | 0.15: 7 ms; 0 / 0; reaimed | 0.33 (warm_start row) | 0.33 | 0.85 (486; warm) | at 2.87: a fresh start | 3.98 (839; fresh) | — | **cast_failed 9.55 (the fresh start: no picture by 6 s)** | held, 102 / 0 | true, down_held, 7000 → 4000 | 7000→4000 ok in place 1320 ms, video held 219 keyframe | 179 | warm, then fresh |
| 3, back (bar), again | 21:34:27 | emulator | 0.03 | 0.15: 8 ms; 0 / 0; reaimed | 0.30 (warm_start row) | 0.31 | 0.87 (553; warm) | at 2.90: a fresh start | 4.00 (854; fresh) | — | **cast_failed 9.58 (the fresh start: no picture by 6 s)** | held, 107 / 0 | true, down_held, 7000 → 4000 | 7000→4000 ok in place 1225 ms, video held 208 keyframe | 171 | warm, then fresh |
| 3, back (bar), again | 21:35:16 | emulator | 0.04 | 0.15: 6 ms; 0 / 0; reaimed | 0.31 (warm_start row) | 0.32 | 0.86 (481; warm) | at 2.89: a fresh start | 4.49 (1052; fresh) | 2.33; 265 ms | **6.82** | held, 112 / 0 | true, down_held, 7000 → 4000 | 7000→4000 ok in place 1116 ms, video held 203 keyframe | 172 | warm |
| 3a try 2: from the menu | 21:35:48 | script | 0.02 | 0.04: 6 ms; 0 / 0; reaimed | 0.24 (first packet at the sink) | 1.06 | n/a (null sink) | — | — | — | **2.19** | stopped_fast, 5 / 6 | — (hold no: not_running) | — | 175 | — |
| 3, back (bar) | 21:36:13 | emulator | 0.03 | 0.14: 6 ms; 0 / 0; reaimed | 0.30 (warm_start row) | 0.30 | 1.02 (434; warm) | — | the same | 0.90; 1029 ms | **1.92** | held, 101 / 0 | true, down_held, 7000 → 4000 | 7000→4000 ok in place 1113 ms, video held 200 keyframe | 172 | — |
| 3c try 1: take-over | 21:36:39 | script | 0.02 | 0.15: 11 ms; 0 / 1; reaimed | 0.27 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | **1.29** | held, 116 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1308 ms | 178 | — |
| 3, back (bar) | 21:37:03 | emulator | 0.04 | 0.15: 7 ms; 0 / 0; reaimed | 0.36 (warm_start row) | 0.37 | 0.89 (481; warm) | at 2.91: a fresh start | 4.01 (707; fresh) | 0.37; 162 ms | **4.38** | held, 108 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1326 ms, video held 210 keyframe | 167 | warm |
| 3c try 2: take-over | 21:37:30 | script | 0.02 | 0.14: 8 ms; 0 / 0; reaimed | 0.32 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | **1.26** | held, 113 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1402 ms | 183 | — |
| 3, back (bar) | 21:37:54 | emulator | 0.04 | 0.17: 8 ms; 0 / 0; reaimed | 0.36 (warm_start row) | 0.36 | 0.87 (455; warm) | at 2.89: a fresh start | 3.98 (578; fresh) | 0.28; 164 ms | **4.26** | held, 114 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1408 ms, video held 199 keyframe | 169 | warm |
| 5 held 1: preview, title; the bound | 21:38:21 | script | 0.02 | 0.14: 11 ms; 0 / 0; reaimed | — | — | n/a (null sink) | — | — | — | **cast_failed 45.13** | held, 112 / 0 | — | — | 178 | — |
| 5 held 2: game page's Resume; then the script's stream | 21:40:08 | script | 0.03 | 0.16: 15 ms; 0 / 0; reaimed | 28.15 (first packet at the sink) | 27.91 | n/a (null sink) | — | — | — | **29.02** | held, 114 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1446 ms | 182 | — |
| 3, back (bar), before the other game | 21:40:52 | emulator | 0.04 | 0.16: 12 ms; 0 / 0; reaimed | 0.34 (warm_start row) | 0.35 | 0.89 (482; warm) | at 2.93: a fresh start | 4.06 (618; fresh) | 0.30; 231 ms | **4.36** | held, 107 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1376 ms, video held 210 keyframe | 188 | warm |
| 4, script 1 | 21:42:51 | script | 0.02 | 0.14: 9 ms; 0 / 0; reaimed | 0.37 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | **1.28** | held, 111 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1189 ms | 176 | — |
| 4, emulator try 1 (END) | 21:43:03 | emulator | 0.05 | 0.17: 8 ms; 0 / 0; reaimed | 0.34 (warm_start row) | 0.35 | 0.87 (460; warm) | at 2.88: a fresh start | 3.98 (905; fresh) | 2.56; 62 ms | **6.54** | held, 111 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1272 ms, video held 211 keyframe | 187 | warm |
| 4, script 2 | 21:43:14 | script | 0.02 | 0.14: 8 ms; 0 / 0; reaimed | 0.32 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | **1.26** | held, 109 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1141 ms | 181 | — |
| 4, emulator try 2 (bar) | 21:43:22 | emulator | 0.05 | 0.17: 7 ms; 0 / 0; reaimed | 0.31 (warm_start row) | 0.32 | 0.82 (515; warm) | at 2.85: a fresh start | 4.07 (833; fresh) | 0.58; 299 ms | **4.66** | held, 108 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1387 ms, video held 222 keyframe | 169 | warm |
| 4, script 3 | 21:43:31 | script | 0.02 | 0.15: 11 ms; 0 / 0; reaimed | 0.37 (first packet at the sink) | 0.17 | n/a (null sink) | — | — | — | **1.28** | held, 113 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1142 ms | 181 | — |
| 4, emulator try 3 (END) | 21:43:43 | emulator | 0.05 | 0.17: 8 ms; 0 / 0; reaimed | 0.32 (warm_start row) | 0.33 | 0.88 (533; warm) | at 2.90: a fresh start | 3.98 (909; fresh) | 2.72; 189 ms | **6.70** | held, 113 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1323 ms, video held 205 keyframe | 168 | warm |
| 4, script 4 | 21:43:53 | script | 0.02 | 0.15: 12 ms; 0 / 0; reaimed | 0.29 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | **1.27** | held, 118 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1102 ms | 178 | — |
| 4, emulator try 4 (bar) | 21:44:02 | emulator | 0.04 | 0.15: 8 ms; 0 / 0; reaimed | 0.30 (warm_start row) | 0.30 | 0.84 (362; warm) | — | the same | 0.67; 707 ms | **1.51** | held, 101 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1458 ms, video held 194 keyframe | 169 | — |
| 4, script 5 | 21:44:07 | script | 0.02 | 0.14: 9 ms; 0 / 0; reaimed | 0.31 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | **1.28** | held, 114 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1108 ms | 179 | — |
| 4, emulator try 5 (END) | 21:44:19 | emulator | 0.06 | 0.19: 9 ms; 0 / 0; reaimed | 0.37 (warm_start row) | 0.37 | 0.91 (537; warm) | at 2.94: a fresh start | 4.04 (847; fresh) | — | **cast_failed 9.63 (the fresh start: no picture by 6 s)** | held, 122 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1270 ms, video held 204 keyframe | 170 | warm, then fresh |
| 4, emulator try 6 (bar) | 21:44:47 | emulator | 0.05 | 0.16: 7 ms; 0 / 0; reaimed | 0.31 (warm_start row) | 0.32 | 0.86 (493; warm) | at 2.88: a fresh start | 4.00 (913; fresh) | 2.71; 269 ms | **6.71** | held, 104 / 0 | true, down_held, 7000 → 4000 | 7000→4000 ok in place 1471 ms, video held 206 keyframe | 170 | warm |
| 4, script 6 | 21:44:57 | script | 0.02 | 0.14: 8 ms; 0 / 0; reaimed | 0.29 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | **1.26** | held, 113 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1091 ms | 180 | — |
| 4, emulator try 7 (END) | 21:45:09 | emulator | 0.05 | 0.18: 10 ms; 0 / 0; reaimed | 0.32 (warm_start row) | 3.02 | 0.82 (488; warm) | at 2.86: a fresh start | 3.43 (134; fresh) | 0.89; 576 ms | **4.32** | held, 113 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1270 ms, video held 209 keyframe | 184 | warm |
| 4, script 7 | 21:45:18 | script | 0.02 | 0.14: 10 ms; 0 / 0; reaimed | 0.32 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | **1.26** | held, 104 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1111 ms | 181 | — |
| 4, emulator try 8 (bar) | 21:45:26 | emulator | 0.05 | 0.17: 9 ms; 0 / 0; reaimed | 0.35 (warm_start row) | 0.35 | 0.92 (512; warm) | at 2.94: a fresh start | 4.03 (909; fresh) | 2.80; 221 ms | **6.83** | held, 112 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1374 ms, video held 214 keyframe | 183 | warm |
| 4, script 8 | 21:45:37 | script | 0.02 | 0.14: 8 ms; 0 / 0; reaimed | 0.27 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | **1.26** | held, 103 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1099 ms | 167 | — |
| 4, emulator try 9 (END) | 21:45:49 | emulator | 0.05 | 0.16: 8 ms; 0 / 0; reaimed | 0.31 (warm_start row) | 0.31 | 1.10 (554; warm) | at 2.87: a fresh start | 3.96 (709; fresh) | 0.34; 250 ms | **4.30** | held, 101 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1266 ms, video held 202 keyframe | 167 | warm |
| 4, script 9 | 21:45:58 | script | 0.02 | 0.13: 8 ms; 0 / 0; reaimed | 0.33 (first packet at the sink) | 0.14 | n/a (null sink) | — | — | — | **1.26** | held, 104 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1149 ms | 167 | — |
| 4, emulator try 10 (bar) | 21:46:06 | emulator | 0.06 | 0.18: 7 ms; 0 / 0; reaimed | 0.33 (warm_start row) | 0.33 | 0.83 (480; warm) | at 2.85: a fresh start | 3.43 (101; fresh) | 0.99; 658 ms | **4.43** | held, 108 / 1 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1417 ms, video held 200 keyframe | 169 | warm |
| 4, script 10 | 21:46:15 | script | 0.02 | 0.14: 14 ms; 0 / 0; reaimed | 0.38 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | **1.26** | held, 106 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1202 ms | 182 | — |
| 4, emulator try 11 (END) | 21:46:27 | emulator | 0.06 | 0.17: 8 ms; 0 / 0; reaimed | 0.33 (warm_start row) | 0.34 | 0.83 (497; warm) | at 2.85: a fresh start | 3.98 (851; fresh) | — | **cast_failed 9.57 (the fresh start: no picture by 6 s)** | held, 106 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1230 ms, video held 210 keyframe | 186 | warm, then fresh |
| 4, emulator try 12 (bar) | 21:46:54 | emulator | 0.05 | 0.17: 6 ms; 0 / 0; reaimed | 0.32 (warm_start row) | 0.32 | 0.82 (475; warm) | at 2.85: a fresh start | 3.44 (82; fresh) | 0.96; 728 ms | **4.40** | held, 112 / 0 | true, down_held, 7000 → 4000 | 7000→4000 ok in place 1486 ms, video held 220 keyframe | 170 | warm |
| 5 set-up (not counted) | 21:50:53 | script | 0.03 | 0.15: 9 ms; 0 / 0; reaimed | 0.26 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | **1.28** | held, 105 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in place 1293 ms | 182 | — |
| 5, the taken port | 21:51:12 | emulator | 0.05 | 0.17: 9 ms; 0 / 0; reaimed | 0.52 (warm_start row) | 0.53 | — | — | — | — | **cast_failed 0.80** | held, 105 / 1 | true, down_held, 5000 → 4000 | 5000→4000 ok in place 1376 ms, video held 218 keyframe | 166 | — |
| 5, refused pause try 1 (not refused) | 21:51:52 | emulator | 0.06 | 0.17: 9 ms; 0 / 0; reaimed | 0.34 (warm_start row) | 0.34 | 0.82 (484; warm) | at 2.84: a fresh start | 3.92 (679; fresh) | 0.36; 136 ms | **4.28** | held, 105 / 0 | true, down_held, 7000 → 4000 | 7000→4000 ok in place 1321 ms, video held 213 keyframe | 167 | warm |
| 5, the refused pause | 21:52:20 | script | 0.02 | — | — | — | n/a (null sink) | — | — | — | **cast_failed 1.39** | — | — | — | — | — |

## Before
- **The build: the WORKING tree, as the prompt asked** (queue DB's uncommitted app changes included; not a clean worktree of HEAD).
  - The overlay library `8e45a2be…` = `AAR_PIN`.
  - x86_64 test build `e7cc1dbf+dirty` / **428**, `a92eb106…`, 19,301,208 bytes, `lib/x86_64` only, in `PrivyHub/app/build/switch_3s_proof_2_e7cc1dbf_dirty/` (git-ignored). Its dex carries queue DB's strings (`switch quiet read`, `switch mark first_frame`, `warm_tick_ms`, `warm_fall_back`, "a fresh start").
  - Installed on the emulator over its test copy (`1518cb40` / 427) and read back `a92eb106…`. No property set (`debug.privyhub.*` none: the warm gate on, the tick 250 ms, the quiet read and the fall-back on).
- **Slots:** 209 lines hashed (every slot file the index names, the states folder, the index; no recovery index). They were the same as the last proof's "after".
- **The pairing file:** `paired_devices.json` copied (`c6e0c10d…`, the same as the last proof's copy).
- **Counts:** none moved (no "keep all").

## Set-up
- **The emulator:** headless, with its own adb server and serial; its network on throughout. On at 21:23:09Z; its clock 0.092 s behind the hub's (three reads; corrected). Its log was kept with `logcat` to scratch from boot, never interrupted (no `adb root` this run).
- **"Proof script"** paired: a signed setup with its media host declared, and a null sink on its four ports that stamps the first packet after each quiet spell. It polled with `sw=1` as a handheld every 0.25 s. The restart at 21:23:47Z dropped its session token; its setup was signed again (the poller's 401s before that are in scratch).
- **The emulator's app** kept its pairing "PrivyHub emulator test" (handheld). Its list was empty after the install; one REFRESH to load it.
- **The game:** one SNES game (the same as the last proof), started on the emulator with Launch on Companion → Start Fresh, at 21:25:31Z and again at 21:42:03Z. Its first start lost its picture (counted above).
- **Screenshots:** from the emulator's own `screencap` loop, only around each bar try (3a, 3b, 3c): about 0.25 s apart, stamped with the emulator's clock + 0.092 s, each ±0.07 s. Two hub-side screenshot loops ran once, at 21:27:13-21:27:23Z, too slowly (0.45 s); the emulator lost its picture mid-play while they ran, and they were stopped for good. There were no screenshots during step 4's twenty switches or the five fresh starts.

## THE END (the read line's message did not say "keep all")
- **Out (21:53:43.3Z).** Nobody playing (read twice).
  - `paired_devices.json` was written back from the copy first.
  - `switch-3s-proof.conf` was moved to `~/privyhub_dropins_off/switch-3s-proof.conf.2026-12-05b`; daemon-reload; **one** restart.
  - After: **27** lines with the same names as before, 27 drop-ins, no proof drop-in; `cast.switch` = `{v: 1, fail_fast: 1}`. The journal since: no error.
- **Ready at the user's word:** none on its own. One sentence each:
  - `PRIVYHUB_SWITCH_INFLIGHT`: its tap and its take-over way (c) were met, but the bar from the menu was first seen at 1.01-1.02 s, and from inside the stream once at 1.58 s, after "Reconnecting…".
  - `PRIVYHUB_SWITCH_SAVE_ASIDE`: its own check was met (told 0.02-0.06 s in all twenty-two, never resumed before `switch_kept`), but it keeps only with INFLIGHT.
  - `PRIVYHUB_SWITCH_ONE_CALL`: its own check was met (one `move_joined`, `pads=reaimed`, no launch call in all twenty-two), but it keeps only with INFLIGHT.
  - `PRIVYHUB_SWITCH_WARM`: every warm pair was `warm=true` and no `warm_floor` failed, but the emulator lost 11 of 12 warm pictures against 3 of 5 fresh ones.
- **No count moved** (27 → 27): no source file edited, no KNOWN_ISSUES insertion.
- **The user's "Keep all", sent after the close:** read against each line's own check, as the read line's rule would have done. Nothing qualifies: INFLIGHT missed its bar, SAVE_ASIDE and ONE_CALL keep only with INFLIGHT, and WARM missed its own check and keeps only with SAVE_ASIDE. Nothing was changed on the hub: no drop-in, no restart, still 27 lines.

## The close
- **The test pairing removed:** `cmp` equal after the restart; the script's setup refused (`unknown-device`).
- **Nothing left behind:**
  - No listener: the emulator's UDP table shows nothing on its video port, and no `nc` runs on the emulator or the hub.
  - RetroArch's runner continued after its 3-s stop, and the game played on. The script's poller, sink and the owner watcher were stopped.
- **The emulator** never rooted; powered off (clean); its adb server stopped. The hub's other adb server (not this run's) was untouched.
- **`e3_state --check`** (21:54:29Z): `ok` true, `apk` CONFIRMED, preflight `ok` true (every drop-in check true), `game_active` false, retroarch 0, encoder 0, the TV box on its own connection (not read over adb).
- **Rules kept:** no adb to a real device; nothing installed on one; no device APK built; no sudo, no nft; the Opal untouched; no second companion; no source file edited.
- **The tree at the close:** the same `git status --short`, the same `sha256(git diff HEAD)` and the same untracked hashes as at the start, plus this record (`?? docs/memory/evidence/SWITCH_3S_PROOF_2_2026-12-05.md`). **This run added or changed in the tree only this record.** Everything else in `git status` is queue DB's, plus the user's prompt file.
- **Left outside the tree, not deleted:** the scratch folder `~/s3p2_scratch`. It holds the scripts, the dead key and token of the test pairing, the emulator's log, the bar tries' frames (which show a title), the table's inputs and `table2.json`, the suite, build and JVM logs, and the tree records. Its `tmp` is empty.

## What I would change (for session B)
1. **The fall-back's 2.5 s is too early for this emulator, and maybe for a device.** Every warm join's first frame came and then stopped. Fresh starts stall the same way but come back at about 2.8 s, when the resume watch asks for a keyframe. A warm join should ask for that keyframe when its output stops (at about 0.5 s of quiet after the first frame) before it falls back. Or the fall-back should wait for that answer. Each lost warm join cost 3-5 s here.
2. **The 6-s bound after `cast_done`** (21:29:30Z): the app said "given back" after the hub had finished the move, which left the game paused with no stream. Cancel that bound at the resume.
3. **The bar from the menu (3a) rides the menu's own 1-s read:** 1.01-1.02 s both times. The menu should read at once on a "moved" notice (as the stream's quiet read now does), or the check should allow the menu's read.
4. **From inside the stream:** the quiet read works (0.44 s here). On a slow device the close itself can take a second, and the stream's own desync check drew "Reconnecting…" during it. Stop that check once a moved notice has been read.
5. **The script's first packet now waits for a keyframe** (0.27-0.38 s against 0.14-0.18 s). Ask the encoder for an IDR at the re-aim, so the gate opens at once.
6. **The task:**
   - Say which process to stop for a refused pause: the one the hub's status names (stopping RetroArch's own process lets the pause through).
   - Say that the five fresh starts each need the emulator back in its stream first. One of mine did nothing because an error box took its Back.
   - Say that screenshots must come from the emulator's own `screencap` (the hub's adb `screencap` is 0.45 s apart and cost a lost picture).
