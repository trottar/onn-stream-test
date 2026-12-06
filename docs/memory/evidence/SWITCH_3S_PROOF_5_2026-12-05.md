SWITCH 3S PROOF 5: 18/20 checks as written (not met: 3b the bar from inside the stream (1.12 s once), the stream reaching the second device ≤ 0.3 s); bar from the stream 0.55 s to 1.12 s in 4 tries (was 0.54-1.28 s), from the menu 0.26-0.27 s, after a take-over 0.70-0.73 s; teardown: 30 closes, 20 on a notice, off-main stops ended 20/20, codecs released 29/29 (by the next start's gate; 20/20 by their own lines), FATAL or ANR 0; stalls asked 17, every ask may give way yes, picture back without a fresh start 11, fresh start 3 (was 4 of 13); given back after a resume 0; cast-only device: listed yes, Play on ok, Move to ok; emulator's press → resumed median 2.68 s (was 2.45 s), ≤ 3.0 s in 8/10 (not the judgement); lines out, ready: none on its own | not met: PRIVYHUB_SWITCH_INFLIGHT (3b 1.12 s once); the companion's lines 27 → 27

---
memory_schema: 1
as_of: 2026-12-05
status: EVIDENCE — session A, handoffs/SWITCH_3S_PROOF_TASK.md part one with every "Queue DB / DC / DD (inserted)" part (_cowork_prompt.txt, "THE RUN AGAIN"; read line 02:13:42Z on 12-06 UTC, 21:13 Eastern on 12-05, first answered "send the read line again later" by the prompt's 01:45-05:30Z rule; the user's "run" at 02:15:08Z (21:15 Eastern), so it ran inside that window at the user's word and stopped well before 03:45Z (closed 02:39Z); on HEAD e7cc1dbf plus queue DB's, DC's and DD's UNCOMMITTED tree, at the user's word). The emulator and two scripted devices; nobody at a TV; no real device played during the run. Part two not run (it waits for the user's "ready"). The message did not say "keep all": no line kept, the proof drop-in out. This run does not judge the three seconds. Nothing committed by session A
---

Times are seconds from the press (the emulator's `switch mark press` plus 0.098 s for its clock; the script's own stamp), unless said otherwise; the bar's times are from `switch_started`. "Lost picture" uses the task's rule: no picture by 3 s, or the picture stopping before the resume. **The emulator's times are the emulator's, not the judgement:** its decoder still stalls after a first frame on most warm joins and on fresh starts, so the first picture, the resume and the three seconds are judged on the real devices in part two.

## The checks, one line each

1. **Met: before.**
   - **Time:** see the status line; the 03:45Z stop kept (closed 02:39Z).
   - **Units:** only `privyhub-companion` and `privyhub-diag` active; the `privyhub-session-review` timer installed and waiting.
   - **Lines:** **27** `PRIVYHUB_*` (names from the companion's environment), 27 drop-ins, none of INFLIGHT, SAVE_ASIDE, ONE_CALL, WARM in any.
   - **The tree:** HEAD `e7cc1dbf`. `git status --short` = the 32 entries of `logs/b378_git_status.txt` plus `?? docs/memory/handoffs/SESSION_B_DONE_2026-12-05DD.md` and `?? docs/memory/evidence/SWITCH_3S_PROOF_4_2026-12-05.md`, nothing else, nothing missing (34 entries). The status, `sha256(git diff HEAD)` (`503b5f6d…`) and the 18 untracked files' hashes went to scratch first.
   - **Hub suites, all OK:** `b359_switch_three_seconds` 29, `b356_switch_inflight` 21, `b357_switch_fast` 12, `b346_switch` 19, `b352_switch_fail_fast` 8, `b365_switch_last_seconds` 23, `b372_tv_casts_and_stalls` 11.
   - **JVM on the working tree, all OK (forced, `--rerun-tasks`):** `B359SwitchThreeSecondsTest` 7, `B356SwitchInFlightTest` 8, `B238BuildIdentityTest` 7, `B365SwitchLastSecondsTest` 6, `B372TvCastsAndStallsTest` 20, `B378SwitchCloseAndAsksTest` 16, `B321LineAndLedgerTest` 4.
   - **Nobody playing** at the first read, and read again before both restarts and each of the five game starts (two on the emulator, the other game by the script, Play on, the script's own launch). **The owner watcher ran from before the proof's restart** (02:15:31Z) to the close: it never raised (no owner but the three test devices).
2. **Met: the proof drop-in.** `switch-3s-proof.conf`: `[Service]` and the four lines; daemon-reload; one restart at **02:16:51.4Z**, nobody playing; **31** lines (27 + the four); `cast.switch` = `{v: 1, fail_fast: 1, inflight: 1, save_aside: 1, one_call: 1, warm: 1}`. The journal from that restart to the close: no error, exception or traceback.
3. **Met: 3a, the bar from the menu (≤ 1.0 s), twice:** **0.27 s** and **0.26 s** (the last frame without it at 0.04 s and 0.03 s). Both pauses `stopped_fast` (`warm_hold ok=false why=not_running`), as before.
4. **NOT MET: 3b, the bar from inside the stream (≤ 1.0 s), four tries:** **1.12, 0.84, 0.55, 0.83 s**.
   - **B378 works:** every try logged **`switch close on notice: no transition`**, and the menu's first frame came **0.09-0.43 s after the close was asked** (proof 3: the window's close transition 1.13 s and 0.54 s).
   - **What is left:** in every try the menu's first frame is **without the bar** (after a take-over it was there on the first frame once) (the SNES list the game was started from, "Opening…" in its status line); the bar ("Playing on Proof script / SWITCH HERE") comes one frame later, **0.29-0.36 s after the menu**, at its own status read. Try 1: quiet read 0.37 s (age 296 ms), close asked 0.40 s, the menu 0.83 s, the bar **1.12 s**.
   - **"Reconnecting…": drawn in no frame; the old stream's picture: drawn in no frame begun after the close was asked** (try 1's 0.42-s frame began at 0.35 s, before the close at 0.40 s). **No `native-stream-desync`** from the emulator in the run.
   - **One wrong word, once:** in try 2 the old stream logged `stream cannot start why=not_owner` at 0.17 s (before the notice was read), and the menu showed "This game is playing on Proof script, so it can't open here. Choose Switch here on the menu to play it here." instead of "Moved to Proof script". No stream start reached the hub. (8 such `not_owner` lines in the run, all in the moment of a switch away.)
5. **Met: 3c, the bar after a take-over (≤ 1.0 s), twice:** **0.70 s** and **0.73 s**. Rows both tries: `switch_started by=take_over`, `switch_paused stream=held`, `warm_hold ok`, `switch_one_call by=take_over ok=true` (16 and 9 ms, `pads=reaimed`); **no `ownership_taken`**; the launch's answer `cast_joined: true`, `take_over: "switch"` in 0.14-0.15 s. Each closed the emulator's stream with `switch close on notice: no transition`.
6. **Met: the take-over of another game, once** (02:24:36Z): `ownership_taken`, no `switch_started`; the emulator showed "Proof script started another game. This one was ended and saved the normal way."; the launch answered in 3.06 s; the script ended that game with `stop` (Don't Save, its owner).
7. **Met: the tap.** Held 1: the preview (the bar) → "It's moving to Proof script." with OK; the title (NOW PLAYING) → "It's moving to Proof script." in the status line. Held 2: **the game page's Resume could not be reached** — tapping the game in the list showed "It's moving to Proof script." at once, without opening the page. Never a stream screen (top activity the menu each time); no `native-stream-start` from the emulator in either hold; no `not_owner call=native-stream-start` and no `switch_refused reason=moving` (the only `not_owner` rows are the emulator's stream's own `native-stream-heartbeat` and `native-stream-stop`, `moving=1`).
8. **Met: THE TEARDOWN** (the emulator's whole run, logcat from boot to power-off).
   - **30 stream screens opened, 30 closed:** **20 on a notice** (3b ×4, 3c ×2, the other game's end, held 1 and 2, step 4's ten script switches, the taken port's set-up), 7 by Back (3a's two set-ups, the five fresh starts), 2 on `resume_no_picture`, 1 on `bind_video` (the taken port).
   - **Off-main stops ended 20/20.** Read: the app's `switch close on notice: no transition` (the close asked), then from the same process `BufferQueueProducer: About to force-disconnect API_MEDIA` (the surface going) and the two codecs' own release lines (`MediaCodec: flushMediametrics` / `no metrics handle found` and `hw-BpHwBinder: onLastStrongRef`, one video and one sound codec each). **The surface went 0.09-0.36 s and both codecs were released 0.14-0.70 s after the close was asked** (per close in the table below). The app writes no line of its own when the stop's thread ends; its end is also shown by the next start's gate (next line).
   - **Every codec released before the next start: 29/29** (the last close, the taken port's, had no start after it). Every stream start passes the app's teardown gate (`StreamTeardown.decide`: no screen still ending, **no codec alive** by its own `codecOpened`/`codecReleased` count). It logs `clean start: waiting (screens ending N, codecs alive N)` when either is left. **That line is in the log 0 times** in 30 starts (and `went on at the bound` 0 times).
   - **The next stream started after every close: 29 of 29.** It showed a picture in 26 of them (3 of those by screenshot only: no app line on a clean start). The taken port's start was meant to fail (`bind_video`). The 2 without: the second Start Fresh after the other game (02:25:18Z, 41 s after an off-main close whose codecs were released in 0.21 s) and fresh start 5 (after a Back, the main-thread stop). Each closed `resume_no_picture` at 15 s and came back on its RESUME. Proof 3 lost the same second Start Fresh on the old close.
   - **FATAL, ANR, "leaked": 0 anywhere. StrictMode: 0 from the app** (68 lines from two system processes at the emulator's boot, 02:16:31-02:16:38Z, before the app ran).
   - **Seen, not a teardown fault:** 6 `MediaCodec: Released by resource manager` (and 20 `reclaim … looper is gone, skip reclaim`), each inside a keyframe ask's burst of three decoder rebuilds within about 0.1 s (02:18:47, 02:19:58, 02:30:23, 02:30:58, 02:31:17, 02:33:19Z): the emulator took back an older codec while the next was built. Proof 3's log has 5.
   - **Is the close safe to put on the phone, the tablet and the TV box? Yes.** This rests on: no crash, ANR or leak in 30 closes; every one of the 20 off-main stops released both its codecs within 0.70 s; the app's own gate found nothing left at all 30 starts; and every next stream started.
9. **Met: the first device told (SAVE_ASIDE's check).** Step 4, twenty of twenty: 0.019-0.028 s (the script's press) and 0.037-0.075 s (the emulator's), `told_ms` 0 in all 42 `switch_started` of the run. Never resumed before its save: `switch_kept` ok 41 of 41 (166-201 ms, at ≤ 0.354 s from the press) against resumes at ≥ 1.24 s; `switch_resume_waited` 0 ms in all 39.
10. **Met: the join (ONE_CALL's check).** Step 4: one `switch_started`, one `move_joined`, `switch_one_call` ok in each, 6-16 ms of its own, at 0.12-0.19 s from the press; `status_ms` 0, `pads_ms` 0, **`pads=reaimed` 20 of 20** (41 of 41 in the run); **no `launch` call** in step 4 (its calls: 20 `cast-switch`, 21 `native-stream-start`, 20 `native-stream-ready`).
11. **NOT MET: the stream reaching the second device (≤ 0.3 s).** The script's first packet at the sink 0.17-0.37 s (3 of 10 ≤ 0.3; its start answered 0.13-0.17 s); the emulator's `warm_start` row 0.32-0.53 s (0 of 10). As in proof 3: the video waits for the next keyframe (B370's gate).
12. **Met: WARM's part-one parts.** `warm_start warm=true` in **20 of 20** step-4 switches (38 of 38 warm starts in the run; the other four switches: the two from the menu `not_running`, the held join never claimed, the refused pause); `warm_floor` ok in 38 of 38, never 4000 → `ok=false` on a LAN. (WARM's last part, warm losses, is part two's.)
13. **Met: the stalls (B373, B379, B380)**, on every warm join that stalled after its first frame (14 of the run's 19 emulator warm joins with a picture):
    - **17 asks in the run, every one `decoder_may_give_way=true`, the second ask of a join too** (3 joins asked twice: 02:19:55, 02:29:46 and 02:18:45's fresh start).
    - **The ask's quiet (B380):** 16 asks on warm joins at **500-600 ms** of quiet: 13 at 500-599, **3 at exactly 600** (1 ms over the band). 1.37-1.71 s after the press, 988-1113 ms after the answer for a first ask. One more ask, at 715 ms, was on the fall-back's fresh start (02:18:45; not a warm join, which is the only start with the 100-ms look).
    - **Picture back with no fall-back: 11 of 14**, at **0.55-0.83 s after the ask** (`resume watch: picked up`), including 02:29:46's after its second ask (0.75 s after it).
    - **A fresh start: 3 of 14** (was 4 of 13): 02:18:45 (one ask, then `no picture in 2116 ms (output_age_ms=-1)` 1.00 s after it), 02:19:55 (two asks, then 1.09 s after the second), step 4's emulator 3 (one ask, then 1.02 s after it); each fresh start had its picture (0.11-1.18 s before the resume).
    - **Never a fall-back before 1.0 s after an ask with no frame**; never the 2.5-s fall-back while asks remained.
    - **Rebuilds per join (codec configures after the first):** 3 per ask; at most **6** on a warm join (02:29:46, two asks); 3, 3, 3 and 4 on the fall-back ones before their fresh start.
14. **Met: B374, nothing given back after a resume.** 19 `switch join resumed: its bounds cancelled`; after none a `no picture`, a `stream cannot start why=no_picture` or a `switch_join_failed` for that switch. **0 resumes were followed by a later stall:** each stream's later lines are only the next switch's own (its quiet read of the notice, or `not_owner` as the move began).
15. **Met: the five fresh starts beside the warm ones.** Each began with the emulator in its own stream and its picture moving (a 1.2-s on-device capture before each Back: 6-7 frames, the picture changing); then Back (the game paused), then its Resume (the preview). No `warm_start`, no `switch_started` in any. **Clean 1** (fresh 1). **No frame shown for 2 s, picked up by the resume watch's ask: 3** (fresh 2-4, the picture at 3.23-3.56 s after the tap). **No picture in 15 s: 1** (fresh 5, `resume_no_picture`; its RESUME picked up in 0.89 s). **Fresh 4 of 5 lost by the 3-s rule** (proof 3: 1 of 5).
16. **Met: every give-back, with its row and RESUME working.**
    - **The held join's bound** (02:26:10.5Z): `cast_failed` **45.14 s** after `switch_started`; the emulator told "Proof script didn't start it. The game is paused here."; **`warm_hold_ended why=not_claimed after_s=50`**. The emulator's RESUME then started fresh (no `warm_start`; `move_resumed_here`; its picture moving by screenshot).
    - **The taken port** (a UDP listener on the emulator's video port, inside the emulator, 02:34:27.7Z): the warm join re-aimed; the app logged `stream cannot start why=bind_video`; **`switch_join_failed` + `cast_failed` 0.57 s** after `switch_started`; the script told `move_failed` with RESUME at 0.78 s; its RESUME played. The listener is gone (no `nc` and no socket on the port on the emulator; none on the hub).
    - **A refused pause** (02:35:04.9Z): the runner `/plugins/games/status` names (`pid`, the AppImage's `AppRun`, read just before) stopped 3 s, the emulator's bar tapped 0.3 s in: **`switch_refused reason=pause_failed` 1.37 s** after `switch_started`, with `cast_failed`. The emulator got "The hub couldn't pause the game to switch it. It's still on Proof script."; the script a `move_failed` notice with RESUME, and its RESUME played. The runner continued (state `Sl`).
    - **B370's fall-back:** shown 3 times (13), each a second `native-stream-start` inside the same switch, answered fresh, the move open, `cast_done` at its picture. **Its 6-s bound was not shown:** no fall-back's fresh start went without a picture.
    - **No failed kept save** (`switch_kept ok=false` never).
17. **Met: B372, the casts to a cast-only device** ("Proof cast-only", polling as a TV on its menu **without `sw=1`**).
    - **Listed:** `cast-targets?all=1` from the switch-aware script, twice (02:35:50Z; and 02:38:45Z after the last restart, its poller started again first): in `targets` with **`switch: 0`**; "needs updat…" nowhere in the answer.
    - **Its own Switch here** (02:35:50Z, the script holding the game): refused **`needs_update`**, "This device's PrivyHub needs updating to use Switch here. Play on and Move to still work with it."; one `switch_refused reason=needs_update` row, **nothing paused** (no `switch_paused`; the game played on).
    - **Play on** (02:36:01Z): "Sent to Proof cast-only. Waiting for it to start…" → its pickup at once → its launch with `cast=` (1.51 s) → `cast-answer started` → **"Started on Proof cast-only."**, read by the asker (`cast_requested`, `cast_picked`, `cast_started`, `session_started`). Ended by its owner with `stop`.
    - **Move to** (02:36:23Z, the script owning the game it had started): `cast-move` "Moved to Proof cast-only" (2.82 s) → its pickup → its launch (`cast_joined`) → its stream and ready → **`cast_done`** (`move_started`, `cast_picked`, `move_joined`, `cast_done`). Ended by its owner with `stop`. The asker's `cast-result` read "That request is gone." (a move's request closes at its done).
18. **Met: the slow starts placed (B381).** The script writes its own send time before every `native-stream-start`. Two starts took more than 2 s, both the script's RESUME after a give-back (no warm hold left: a fresh start): sent 02:34:43.766Z, the hub's first row for it (`remote_config`) at 02:34:44.052Z (+0.29 s), answered at 02:34:47.176Z (**3.41 s**); sent 02:35:19.766Z, first row 02:35:20.090Z (+0.32 s), answered 02:35:24.095Z (**4.33 s**). **The wait was on the hub**, inside its start after its first row; the script's request reached it in 0.3 s. The script's starts after a stopped-fast pause (3a): sent at 0.04 s, answered 1.02 s and 1.29 s later (proof 3: 6.08 s once).
19. **Met: saves.**
    - **Started from its normal boot:** the game by the emulator twice (Start Fresh), by the script once (its own launch, for Move to), and Play on once; the other game once (the script's take-over).
    - **Ended Don't Save by their owners:** the other game (the script, `stop`, 02:24:52Z); the game by the script (`stop`, 02:35:58Z); Play on's game by the cast-only device (`stop`, 02:36:08Z); the moved game by the cast-only device (`stop`, 02:36:33Z). The emulator's first game ended through the other game's take-over ("the normal way"). **No SAVE pressed.**
    - **Unchanged:** slots 1-3 of every game, their pictures and the index: the same hashes before and after (209 lines; the index `55103797…`, the same as proof 3's and 4's).
    - **Scratch, changed:** the game's slot 0 and its picture (02:36:23Z, the move's kept save). Slot 9 not written this run.
    - **No recovery save** (no recovery index).
20. **Met: the close** (THE END below).

## The bar, timed three ways (frames from the emulator's own `screencap` loop on the device, 0.21-0.30 s apart, its clock + 0.098 s; seconds from `switch_started`)

| way | try | `switch_started` (Z) | close asked (`switch close on notice: no transition`) | the menu's first frame (no bar yet) | last frame without the bar | **first frame with the bar** | ≤ 1.0 s? | "Reconnecting…" / old picture after the close | codecs released after the close |
|---|---|---|---|---|---|---|---|---|---|
| (a) from the menu | 1 | 02:21:51.492 | — | — | 0.04 | **0.27** | yes | — | — |
| (a) from the menu | 2 | 02:22:34.351 | — | — | 0.03 | **0.26** | yes | — | — |
| (b) from inside the stream | 1 | 02:18:30.008 | 0.40 (quiet read 0.37, age 296) | 0.83 | 0.83 | **1.12** | **no** | no / no | 0.70 s |
| (b) from inside the stream | 2 | 02:19:04.865 | 0.46 (quiet read 0.44, age 341; `not_owner` 0.17) | 0.55 | 0.55 | **0.84** | yes | no / no | 0.67 s |
| (b) from inside the stream | 3 | 02:19:40.102 | 0.03 (the notice first) | 0.19 | 0.19 | **0.55** | yes | no / no | 0.61 s |
| (b) from inside the stream | 4 | 02:20:15.199 | 0.36 | 0.53 | 0.53 | **0.83** | yes | no / no | 0.27 s |
| (c) after a take-over | 1 | 02:23:19.128 | 0.28 | 0.42 | 0.42 | **0.70** | yes | no / no | 0.32 s |
| (c) after a take-over | 2 | 02:23:54.507 | 0.40 (quiet read 0.39) | 0.73 (the bar on it) | 0.43 | **0.73** | yes | no / no | 0.25 s |

Proof 3 beside it: (a) 0.19-0.22 s; (b) 1.28 and 0.54 s (the window's transition 1.13 and 0.54 s); (c) 0.46-0.96 s. The close's own time (close asked → the menu's first frame) is now 0.09-0.43 s, frame-limited; the bar then waits for the menu's own status read.

## The teardown, close by close (the 20 closes on a notice)

| close | asked (Z) | the surface gone | both codecs released | the next stream screen opened |
|---|---|---|---|---|
| 1 | 02:18:30.306 | +0.359 s | +0.703 s (2 lines) | +15.6 s |
| 2 | 02:19:05.230 | +0.233 s | +0.669 s (2 lines) | +15.7 s |
| 3 | 02:19:40.037 | +0.338 s | +0.607 s (2 lines) | +16.1 s |
| 4 | 02:20:15.457 | +0.174 s | +0.274 s (2 lines) | +15.9 s |
| 5 | 02:23:19.307 | +0.159 s | +0.319 s (2 lines) | +16.0 s |
| 6 | 02:23:54.813 | +0.201 s | +0.245 s (2 lines) | +15.8 s |
| 7 | 02:24:36.689 | +0.117 s | +0.207 s (2 lines) | +41.3 s |
| 8 | 02:26:10.498 | +0.144 s | +0.276 s (2 lines) | +62.0 s |
| 9 | 02:27:31.356 | +0.122 s | +0.196 s (2 lines) | +53.0 s |
| 10 | 02:28:31.326 | +0.100 s | +0.262 s (2 lines) | +8.3 s |
| 11 | 02:28:46.340 | +0.132 s | +0.169 s (2 lines) | +11.9 s |
| 12 | 02:29:06.425 | +0.092 s | +0.172 s (2 lines) | +8.3 s |
| 13 | 02:29:21.383 | +0.111 s | +0.625 s (2 lines) | +11.8 s |
| 14 | 02:29:38.805 | +0.104 s | +0.141 s (2 lines) | +8.4 s |
| 15 | 02:29:55.254 | +0.118 s | +0.161 s (2 lines) | +11.9 s |
| 16 | 02:30:13.789 | +0.111 s | +0.222 s (2 lines) | +8.3 s |
| 17 | 02:30:29.189 | +0.121 s | +0.325 s (2 lines) | +12.0 s |
| 18 | 02:30:48.277 | +0.145 s | +0.296 s (2 lines) | +8.4 s |
| 19 | 02:31:03.247 | +0.122 s | +0.244 s (2 lines) | +12.6 s |
| 20 | 02:34:21.112 | +0.140 s | +0.648 s (2 lines) | +6.7 s |

The 10 other closes (7 Back, 2 `resume_no_picture`, 1 `bind_video`) take the main-thread stop as before; the next start's gate found nothing left after any of them either.

## The emulator's switch times (not the judgement), beside the last full run

| | this run (step 4, ten) | proof 3 (12-05, 22:44Z) |
|---|---|---|
| press → resumed, median | **2.68 s** | 2.45 s |
| worst | **3.96 s** | 5.91 s |
| best | **1.52 s** | 1.55 s |
| ≤ 3.0 s | **8 of 10** | 8 of 10 |
| lost pictures, warm (step 4) | **9 of 10** (8 back by the ask, 1 fresh start) | 7 of 10 (5 back by the ask, 2 fresh) |
| lost pictures, fresh (Back → Resume) | **4 of 5** (3 back by the resume watch's ask at 3.2-3.6 s, 1 none in 15 s) | 1 of 5 |
| warm joins that stalled, the whole run | 14 of 19 (11 back by the ask, 3 fresh) | 13 of 17 (9 back, 4 fresh) |
| the script (null sink) | 1.24-1.29 s, 10 of 10 | 1.16-1.29 s |

These are the emulator's own times and are not the judgement: its decoder still gives one frame and stops on most warm joins, and this run it stalled on fresh starts too. Part two judges the three seconds on the phone, the tablet and the TV box.

## The stages beside the budget (step 4: ten switches each way)

| stage | budget | the script joins | the emulator joins | met? |
|---|---|---|---|---|
| the first device told (`switch_started`) | ≤ 0.3 s | 0.019-0.028 s | 0.037-0.075 s | **met** (`told_ms` 0) |
| the join (`switch_one_call`) | ≤ 0.3 s | 0.12-0.16 s (8-13 ms of its own) | 0.15-0.19 s (6-16 ms) | **met** |
| the stream reaching the second device | ≤ 0.3 s | 0.17-0.37 s, the first packet at the sink (3 of 10); the start answered 0.13-0.17 s | 0.32-0.53 s (`warm_start` row; 0 of 10) | **not met** (the keyframe gate) |
| the first picture (the app's `switch mark first_frame`) | ≤ 1.0 s | n/a | warm 0.63-1.11 s (300-508 ms after the answer), 8 of 10 ≤ 1.0 | (the emulator's; not judged) |
| picture → resumed (`cast_done`; `ready_sent ms_since_first_frame`) | ≤ 1.0 s | n/a | 0.11-2.85 s (2 of 10 ≤ 1.0: the one with no stall and the one fresh); ready 155-1144 ms after the picture | (not judged) |
| **press → resumed** | **≤ 3.0 s** | **1.24-1.29 s** | **1.52-3.96 s, median 2.68** (8 of 10) | (not judged) |

- **Warm rows on every one:** the emulator's joins all `floor_step=down_held` (5000 → 4000, or 7000 → 4000 after a menu start; levels 4000-7000, its overlay path), `warm_floor` in place 1,013-1,588 ms, `video_held_ms` 198-274, `video_gate=keyframe`, ok; the script's all `up_after_resume` (4000 → 5000; levels 5000-7000, the LAN), 1,040-1,451 ms, ok. `switch_paused stream=held`, pause 92-124 ms, stop 0-2 ms (the two from the menu `stopped_fast`).

## The table of seconds (every `switch_started` of the run)
Sources: the press (the emulator's `switch mark press` + 0.098 s, or the script's stamp); told `switch_started`; the join `switch_one_call`; the stream reaches it (the `warm_start` row for the emulator, the null sink's first video packet for the script); start answered (the access log's `native-stream-start`); the first picture (`switch mark first_frame`); the stall asks (`switch join stall: keyframe asked at once`: s from the press, `since_answer_ms`, `output_age_ms`, `ask=`, `decoder_may_give_way`); the fall-back (`switch warm join: no picture … a fresh start`); resumed `cast_done`. "→ the picture resumed on" is the first frame the game resumed on (the fall-back's fresh one when it ran).

| case | switch (hub, Z) | joins | → told (≤ 0.3) | → join (≤ 0.3): ms; status / pads ms; pads | → the stream reaches it (≤ 0.3) | start answered | → first picture, app's mark (ms after answer) | stall asks: s from press (ms after answer, quiet ms, ask n, give way) | fall-back to a fresh start | → the picture resumed on | picture → resumed; ready after picture ms | **→ resumed (≤ 3.0)** | switch_paused: stream, pause / stop ms | warm_start: warm, floor_step, rate → target | warm_floor | kept ms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3b try 1 (from the stream) | 02:18:30 | script | 0.03 | 0.14: 7 ms; 0 / 0; reaimed | 0.26 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 97 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1355 ms | 170 |
| 3, back (bar) | 02:18:45 | emulator | 0.03 | 0.14: 8 ms; 0 / 0; reaimed | 0.54 (warm_start row) | 0.56 | 1.11 (511; warm) | 1.71 (1113, 537, 1, true); 4.33 (1425, 715, 1, true) | 2.71: a fresh start | 3.83 (710; fresh) | 1.18; 243 | **5.00** | held, 102 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1588 ms held 274 keyframe | 167 |
| 3b try 2 | 02:19:04 | script | 0.02 | 0.14: 9 ms; 0 / 0; reaimed | 0.31 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 108 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1109 ms | 186 |
| 3, back (bar) | 02:19:20 | emulator | 0.03 | 0.15: 6 ms; 0 / 0; reaimed | 0.36 (warm_start row) | 0.36 | 0.92 (446; warm) | — | — | 0.92 (446; warm) | 0.65; 601 | **1.57** | held, 114 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1431 ms held 212 keyframe | 167 |
| 3b try 3 | 02:19:40 | script | 0.02 | 0.16: 10 ms; 0 / 0; reaimed | 0.28 (first packet at the sink) | 0.17 | n/a (null sink) | — | — | — | — | **1.30** | held, 124 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1307 ms | 182 |
| 3, back (bar) | 02:19:55 | emulator | 0.03 | 0.15: 7 ms; 0 / 0; reaimed | 0.40 (warm_start row) | 0.40 | 0.89 (426; warm) | 1.49 (1029, 596, 1, true); 2.40 (1932, 510, 2, true) | 3.49: a fresh start | 4.61 (609; fresh) | 0.25; 175 | **4.86** | held, 111 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1026 ms held 217 keyframe | 167 |
| 3b try 4 | 02:20:15 | script | 0.02 | 0.15: 8 ms; 0 / 0; reaimed | 0.37 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.26** | held, 116 / 1 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1451 ms | 175 |
| 3, back (bar) | 02:20:31 | emulator | 0.03 | 0.15: 8 ms; 0 / 0; reaimed | 0.53 (warm_start row) | 0.53 | 1.04 (400; warm) | — | — | 1.04 (400; warm) | 0.69; 619 | **1.73** | held, 112 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1343 ms held 222 keyframe | 182 |
| 3a try 1 (from the menu) | 02:21:51 | script | 0.02 | 0.04: 6 ms; 0 / 0; reaimed | 0.25 (first packet at the sink) | 1.06 | n/a (null sink) | — | — | — | — | **2.17** | stopped_fast, 5 / 6 | — (hold no: not_running) | — | 177 |
| 3, back (bar) | 02:22:09 | emulator | 0.04 | 0.15: 7 ms; 0 / 1; reaimed | 0.49 (warm_start row) | 0.50 | 1.06 (453; warm) | 1.56 (1053, 600, 1, true) | — | 1.06 (453; warm) | 1.92; 1106 | **2.98** | held, 110 / 0 | true, down_held, 7000 → 4000 | 7000→4000 ok in_place True 1013 ms held 198 keyframe | 168 |
| 3a try 2 | 02:22:34 | script | 0.02 | 0.04: 7 ms; 0 / 0; reaimed | 0.52 (first packet at the sink) | 1.33 | n/a (null sink) | — | — | — | — | **2.45** | stopped_fast, 5 / 6 | — (hold no: not_running) | — | 181 |
| 3, back (bar) | 02:22:52 | emulator | 0.03 | 0.14: 7 ms; 0 / 0; reaimed | 0.30 (warm_start row) | 0.31 | 0.78 (310; warm) | — | — | 0.78 (310; warm) | 0.74; 751 | **1.52** | held, 101 / 0 | true, down_held, 7000 → 4000 | 7000→4000 ok in_place True 1164 ms held 200 keyframe | 173 |
| 3c try 1 (take-over) | 02:23:19 | script | 0.02 | 0.14: 16 ms; 0 / 0; reaimed | 0.26 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.27** | held, 104 / 1 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1048 ms | 198 |
| 3, back (bar) | 02:23:35 | emulator | 0.04 | 0.16: 8 ms; 0 / 0; reaimed | 0.34 (warm_start row) | 0.34 | 0.72 (293; warm) | — | — | 0.72 (293; warm) | 0.83; 755 | **1.55** | held, 108 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1284 ms held 214 keyframe | 166 |
| 3c try 2 | 02:23:54 | script | 0.02 | 0.14: 9 ms; 0 / 0; reaimed | 0.25 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.28** | held, 105 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1292 ms | 181 |
| 3, back (bar), before the other game | 02:24:10 | emulator | 0.03 | 0.14: 8 ms; 0 / 0; reaimed | 0.34 (warm_start row) | 0.34 | 0.83 (446; warm) | 1.44 (1049, 600, 1, true) | — | 0.83 (446; warm) | 1.75; 809 | **2.58** | held, 97 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1380 ms held 218 keyframe | 167 |
| 5 held 1: the bound | 02:26:10 | script | 0.02 | 0.15: 9 ms; 0 / 0; reaimed | — | — | n/a (null sink) | — | — | — | — | **cast_failed 45.16** | held, 119 / 0 | — | — | 182 |
| 5 held 2: then the script's stream | 02:27:31 | script | 0.02 | 0.14: 7 ms; 0 / 0; reaimed | 39.86 (first packet at the sink) | 39.87 | n/a (null sink) | — | — | — | — | **40.98** | held, 105 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1242 ms | 166 |
| 4, emulator 1 (END) | 02:28:24 | emulator | 0.04 | 0.16: 10 ms; 0 / 0; reaimed | 0.50 (warm_start row) | 0.50 | 1.03 (487; warm) | 1.53 (1018, 531, 1, true) | — | 1.03 (487; warm) | 1.69; 815 | **2.72** | held, 106 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1340 ms held 224 keyframe | 167 |
| 4, script 1 | 02:28:31 | script | 0.03 | 0.16: 10 ms; 0 / 0; reaimed | 0.28 (first packet at the sink) | 0.17 | n/a (null sink) | — | — | — | — | **1.29** | held, 119 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1307 ms | 198 |
| 4, emulator 2 (bar) | 02:28:39 | emulator | 0.04 | 0.15: 7 ms; 0 / 0; reaimed | 0.36 (warm_start row) | 0.36 | 0.86 (463; warm) | 1.46 (1069, 586, 1, true) | — | 0.86 (463; warm) | 1.60; 630 | **2.46** | held, 105 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1381 ms held 218 keyframe | 167 |
| 4, script 2 | 02:28:46 | script | 0.02 | 0.14: 10 ms; 0 / 0; reaimed | 0.35 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 104 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1141 ms | 183 |
| 4, emulator 3 (END) | 02:28:58 | emulator | 0.04 | 0.16: 9 ms; 0 / 0; reaimed | 0.37 (warm_start row) | 0.37 | 0.95 (428; warm) | 1.45 (1024, 591, 1, true) | 2.46: a fresh start | 3.59 (503; fresh) | 0.11; 155 | **3.70** | held, 102 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1224 ms held 207 keyframe | 168 |
| 4, script 3 | 02:29:06 | script | 0.02 | 0.14: 9 ms; 0 / 0; reaimed | 0.26 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 105 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1040 ms | 170 |
| 4, emulator 4 (bar) | 02:29:14 | emulator | 0.07 | 0.19: 6 ms; 0 / 0; reaimed | 0.34 (warm_start row) | 0.34 | 0.89 (458; warm) | 1.39 (1051, 564, 1, true) | — | 0.89 (458; warm) | 1.37; 548 | **2.25** | held, 111 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1412 ms held 203 keyframe | 167 |
| 4, script 4 | 02:29:21 | script | 0.02 | 0.12: 9 ms; 0 / 0; reaimed | 0.32 (first packet at the sink) | 0.13 | n/a (null sink) | — | — | — | — | **1.24** | held, 92 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1141 ms | 182 |
| 4, emulator 5 (END) | 02:29:33 | emulator | 0.04 | 0.16: 10 ms; 0 / 0; reaimed | 0.32 (warm_start row) | 0.32 | 0.63 (300; warm) | — | — | 0.63 (300; warm) | 0.89; 748 | **1.52** | held, 105 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1317 ms held 204 keyframe | 184 |
| 4, script 5 | 02:29:38 | script | 0.02 | 0.14: 9 ms; 0 / 0; reaimed | 0.37 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.25** | held, 108 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1200 ms | 178 |
| 4, emulator 6 (bar) | 02:29:46 | emulator | 0.04 | 0.17: 9 ms; 0 / 0; reaimed | 0.53 (warm_start row) | 0.53 | 1.11 (478; warm) | 1.61 (1074, 595, 1, true); 2.51 (1974, 509, 2, true) | — | 1.11 (478; warm) | 2.85; 1061 | **3.96** | held, 120 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1220 ms held 206 keyframe | 181 |
| 4, script 6 | 02:29:54 | script | 0.02 | 0.14: 9 ms; 0 / 0; reaimed | 0.17 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 105 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1251 ms | 182 |
| 4, emulator 7 (END) | 02:30:07 | emulator | 0.05 | 0.16: 10 ms; 0 / 0; reaimed | 0.34 (warm_start row) | 0.35 | 0.90 (454; warm) | 1.40 (1053, 599, 1, true) | — | 0.90 (454; warm) | 1.65; 802 | **2.55** | held, 103 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1318 ms held 205 keyframe | 170 |
| 4, script 7 | 02:30:13 | script | 0.03 | 0.15: 10 ms; 0 / 0; reaimed | 0.33 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.27** | held, 113 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1111 ms | 182 |
| 4, emulator 8 (bar) | 02:30:22 | emulator | 0.05 | 0.16: 9 ms; 0 / 0; reaimed | 0.37 (warm_start row) | 0.37 | 0.97 (487; warm) | 1.37 (988, 500, 1, true) | — | 0.97 (487; warm) | 1.94; 1144 | **2.91** | held, 101 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1331 ms held 212 keyframe | 167 |
| 4, script 8 | 02:30:29 | script | 0.02 | 0.14: 9 ms; 0 / 0; reaimed | 0.31 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.28** | held, 107 / 2 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1112 ms | 180 |
| 4, emulator 9 (END) | 02:30:41 | emulator | 0.05 | 0.16: 11 ms; 0 / 0; reaimed | 0.36 (warm_start row) | 0.37 | 0.94 (477; warm) | 1.45 (1071, 594, 1, true) | — | 0.94 (477; warm) | 1.96; 1039 | **2.90** | held, 99 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1276 ms held 213 keyframe | 184 |
| 4, script 9 | 02:30:48 | script | 0.02 | 0.14: 8 ms; 0 / 0; reaimed | 0.36 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 110 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1190 ms | 183 |
| 4, emulator 10 (bar) | 02:30:56 | emulator | 0.04 | 0.16: 16 ms; 0 / 0; reaimed | 0.36 (warm_start row) | 0.36 | 1.00 (508; warm) | 1.50 (1105, 596, 1, true) | — | 1.00 (508; warm) | 1.65; 638 | **2.65** | held, 108 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1368 ms held 216 keyframe | 201 |
| 4, script 10 | 02:31:02 | script | 0.02 | 0.14: 13 ms; 0 / 0; reaimed | 0.34 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.26** | held, 111 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1151 ms | 183 |
| 4 set-up (not counted): back for the fresh starts | 02:31:15 | emulator | 0.04 | 0.16: 7 ms; 0 / 0; reaimed | 0.35 (warm_start row) | 0.36 | 0.92 (449; warm) | 1.42 (1045, 595, 1, true) | — | 0.92 (449; warm) | 1.97; 1076 | **2.89** | held, 111 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1162 ms held 200 keyframe | 167 |
| 5 set-up (not counted) | 02:34:20 | script | 0.02 | 0.14: 9 ms; 0 / 0; reaimed | 0.31 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.27** | held, 107 / 0 | true, up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1354 ms | 183 |
| 5, the taken port | 02:34:27 | emulator | 0.04 | 0.17: 9 ms; 0 / 0; reaimed | 0.33 (warm_start row) | 0.34 | — | — | — | — | — | **cast_failed 0.62** | held, 110 / 0 | true, down_held, 5000 → 4000 | 5000→4000 ok in_place True 1478 ms held 213 keyframe | 183 |
| 5, the refused pause | 02:35:04 | emulator | 0.04 | — | — | — | — | — | — | — | — | **cast_failed 1.41** | — | — | — | — |

## Before
- **The build: the WORKING tree, as the prompt asked** (queue DB's, DC's and DD's uncommitted app changes in it; not a clean worktree of HEAD).
  - The overlay library `8e45a2be…` = `AAR_PIN`.
  - x86_64 test build `e7cc1dbf+dirty` / **428**, `76bcecfb…`, 19,749,803 bytes, `lib/x86_64` only, in `PrivyHub/app/build/switch_3s_proof_5_e7cc1dbf_dirty/` (git-ignored); byte for byte proof 4's build. Its dex carries queue DD's strings (`switch close on notice: no transition`, `debug.privyhub.notice_close`, `debug.privyhub.ask_give_way`, `debug.privyhub.join_look_ms`).
  - Installed on the emulator and read back `76bcecfb…`. No property set (`debug.privyhub.*` none: every switch, stall, close and look rule on).
- **Slots:** 209 lines hashed, the same as proof 3's "after".
- **The pairing file:** `paired_devices.json` copied (`c6e0c10d…`, the same as proof 3's and 4's copy).
- **Counts:** none moved (no "keep all").

## Set-up
- **The emulator:** headless, its own adb server and serial; its network on throughout; never rooted (`shell`). On at 02:16:2xZ; its clock about 0.10 s behind the hub's (three reads: -0.097, 0.001, -0.104 s; the frames use +0.098). Its log kept with `logcat` to scratch from boot to power-off, never interrupted.
- **"Proof script"** paired under the test pairing: a signed setup with its media host declared, a null sink on its four ports, polling with `sw=1` as a handheld every 0.25 s; it writes its own send time before every `native-stream-start`. **"Proof cast-only"** paired the same way, its own null sink, polling as a TV on its menu **without `sw=1`** every 0.25 s. Both setups signed again after the last restart.
- **The emulator's app** kept its pairing "PrivyHub emulator test" (handheld); one REFRESH after the install.
- **The game:** the same SNES game as proofs 2-3, started on the emulator with Launch on Companion → Start Fresh at 02:17:56Z and again at 02:25:18Z (after the other game). The second start lost its picture (`resume_no_picture` at 15 s, as in proof 3); its RESUME brought it back (picked up in 2.39 s).
- **Screenshots:** only from the emulator's own `screencap` loop on the device, around each bar try, the tap, the start checks, after the bound and before each fresh start. No hub-side screenshot loop. None during step 4's twenty switches.

## THE END (the message did not say "keep all")
- **Out (02:38:39.3Z).** Nobody playing (read just before). `switch-3s-proof.conf` moved to `~/privyhub_dropins_off/switch-3s-proof.conf.2026-12-05e`; daemon-reload; **one** restart. After: **27** lines with the same names as before, 27 drop-ins, no proof drop-in; `cast.switch` = `{v: 1, fail_fast: 1}`; the journal since: no error.
- **B372 stays:** after that restart, the cast-only device's setup signed again and its poller started again first, then `cast-targets?all=1` listed it with `switch: 0` (02:38:45Z).
- **Ready at the user's word:** none on its own. One sentence each:
  - `PRIVYHUB_SWITCH_INFLIGHT`: **not met.** The tap, the bar from the menu (0.26-0.27 s) and after a take-over (0.70-0.73 s) were met; from inside the stream one try of four was 1.12 s, because the menu's first frame came at 0.83 s without the bar and the bar waited for its own status read.
  - `PRIVYHUB_SWITCH_SAVE_ASIDE`: its own check met (told 0.02-0.08 s in all twenty, never resumed before `switch_kept`), but it keeps only with INFLIGHT.
  - `PRIVYHUB_SWITCH_ONE_CALL`: its own check met (one `move_joined`, `pads=reaimed`, no launch call in all twenty), but it keeps only with INFLIGHT.
  - `PRIVYHUB_SWITCH_WARM`: part one's parts met (`warm=true` on every warm pair, no `warm_floor ok=false`); its last part is part two's, and it keeps only with SAVE_ASIDE.
- **No count moved** (27 → 27): no source file edited, no KNOWN_ISSUES insertion.

## The close
- **The test pairing removed:** `paired_devices.json` written back from the copy (it then had only the two scripted devices added, no other entry changed); `cmp` equal; the scripted device's setup now refused (`unknown-device`).
- **Nothing left behind:** no listener (no `nc` on the emulator or the hub); the scripted devices' pollers and sinks and the owner watcher stopped; the runner continued after its 3-s stop.
- **The emulator** never rooted (`shell`); powered off (clean); its adb server stopped (its port not listening). The hub's other adb server untouched.
- **`e3_state --check`** (02:39Z): `ok` **true**, `apk` CONFIRMED (the app's own report), preflight `ok` true (`game_active` false), retroarch 0, encoder 0, PS1 files identical, the TV box on its own connection (not read over adb).
- **Rules kept:** no adb to a real device; nothing installed on one; no device APK built; no sudo, no nft; the Opal untouched; no second companion; no source file edited.
- **The tree at the close:** the same `git status --short` (34 entries), the same `sha256(git diff HEAD)` and the same untracked hashes as at the start, plus this record. **This run added or changed in the tree only this record** (`?? docs/memory/evidence/SWITCH_3S_PROOF_5_2026-12-05.md`). Queue DB's, DC's and DD's files are as their records list them (`B365_…`, `B372_…`, `B378_…`); `SWITCH_3S_PROOF_2_…`, `_3_…` and `_4_…` are session A's earlier runs; `_cowork_prompt.txt` and `_cowork_prompt_b.txt` are the user's prompt files.
- **Left outside the tree, not deleted:** the scratch folder `~/s3p5_scratch` (the scripts, the test pairing's dead keys and tokens, the emulator's log, the frames, which show a title, the tables' inputs and `table5.json`, the suite, build and JVM logs, the tree records); the build folder above (ignored); proof 4's `~/s3p4_scratch`.

## What I would change (for session B)
1. **The bar from inside the stream, the last 0.3 s:** the close is now fast (the menu at 0.09-0.43 s after it is asked), but the menu's first frame never has the bar; it comes at the menu's next status read, 0.29-0.36 s later (1.12 s once). The stream screen already holds the notice ("Moved to Proof script"): hand it to the menu so the bar is drawn on the menu's first frame.
2. **The wrong word on a switch away:** 8 times the old stream logged `stream cannot start why=not_owner` in the moment of the move (its heartbeat answered `not_owner`), and once the menu showed "…so it can't open here. Choose Switch here on the menu to play it here." instead of "Moved to Proof script". A `not_owner` with `moving=1` should read as the notice.
3. **The rebuild burst:** each ask builds three decoders inside about 0.1 s; six times the emulator's resource manager force-released an older codec while the next was built, and fresh start 5's no-picture followed one. On a real device with few hardware decoder slots, wait for each release before the next build.
4. **The keyframe gate** is still the stream-reaching stage's miss (0.17-0.53 s): an encoder that makes an IDR on demand would meet it.
5. **A RESUME after a give-back** is a fresh start that took 3.4-4.3 s on the hub (its first row 0.3 s after the send): read where those seconds go.
6. **The task:** the game page's Resume can no longer be reached while the game moves (the list's tap answers at once); name the list's tap instead. And the ask's band: three asks read 600 ms exactly; say "500-600".
