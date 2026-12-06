SWITCH 3S PROOF 6: 19/22 checks as written (not met: the stream reaching the second device ≤ 0.3 s; a fall-back to a fresh start less than 1.0 s after an ask, twice (0.47 s and 0.99 s); `Released by resource manager` inside an ask's rebuilds (5)); bar from the stream 0.28 s to 0.42 s in 4 tries (was 0.55-1.12 s), on the menu's first frame 4/4, from the menu 0.17-0.20 s, after a take-over 0.63-0.67 s; not_owner in a move 0, right words 0/0; teardown: 36 closes, 21 on a notice, codecs released 35/35, FATAL or ANR 0; rebuilds per ask 0 to 3, never three inside 0.1 s yes, Released by resource manager 5 (was 6); stalls asked 29, picture back without a fresh start 11/16 (was 11/14), fresh start 5; given back after a resume 0; cast-only device: listed yes, Play on ok, Move to ok; emulator's press → resumed median 3.19 s (was 2.68 s), ≤ 3.0 s in 4/10 (not the judgement); lines out, ready: PRIVYHUB_SWITCH_INFLIGHT, PRIVYHUB_SWITCH_SAVE_ASIDE, PRIVYHUB_SWITCH_ONE_CALL (WARM's part one met, its last part waits for part two); the companion's lines 27 → 27

---
memory_schema: 1
as_of: 2026-12-06
status: EVIDENCE — session A, handoffs/SWITCH_3S_PROOF_TASK.md part one with every "Queue DB / DC / DD / DE (inserted)" part (_cowork_prompt.txt; read line 14:06:40Z on 12-06, 09:06 Eastern, outside both closed windows; run 14:06-14:37Z, well inside the 100 minutes and before the 16:37Z catch-up; on HEAD e7cc1dbf plus queue DB's, DC's, DD's and DE's UNCOMMITTED tree, at the user's word). The emulator and two scripted devices; nobody at a TV; no real device played during the run. Part two not run (it waits for the user's "ready"). The message did not say "keep all": no line kept, the proof drop-in out. This run does not judge the three seconds. Nothing committed by session A
---

Times are seconds from the press (the emulator's `switch mark press` plus 0.098 s for its clock; the script's own stamp), unless said otherwise; the bar's times are from `switch_started`. "Lost picture" uses the task's rule: no picture by 3 s, or the picture stopping before the resume. **The emulator's times are the emulator's, not the judgement:** its decoder still stalls after a first frame on most warm joins and on fresh starts, so the first picture, the resume and the three seconds are judged on the real devices in part two.

## Found outside the checks: the user's recovery save was replaced and removed

- **Before the run** the hub held one recovery save (`privyhub_recovery_save.json`, written 06:54:21Z on 12-06, from the user's own play after proof 5; very likely a PS2 game, the only system whose save files were written then). It was hashed with the slots (`45692a1c…`), not read.
- **This run's first switch** (14:11:13Z, `switch_kept ok`) wrote the switch's kept save through `save_recovery_state`, which replaces the hub's one recovery index. The move's finish (`cast_done`) then ran `discard_recovery_state`, which deletes the index and the file it names (`plugins/games.py` 3745 and 4533; `games/emulator_manager.py` 9361). Every one of the run's 43 kept saves did the same.
- **After the run:** the recovery index is absent. The PS2 save-state files written at 06:54Z are still on disk (two, untouched); only the index that offered them is gone. Nothing was restored by hand.
- Proof 5 started with no recovery save, so it could not show this. It is a finding for SAVE_ASIDE (see "What I would change", 4), not a check of the task.

## The checks, one line each

1. **Met: before.**
   - **Time:** read line 14:06:40Z (09:06 Eastern); not inside 01:45-05:30Z or 14:35-16:50Z at the read; closed 14:37Z.
   - **Units:** only `privyhub-companion` and `privyhub-diag` active; the `privyhub-session-review` timer installed and waiting (next 16:37Z).
   - **Lines:** **27** `PRIVYHUB_*` (names from the companion's environment, the same names as proof 5's), 27 drop-ins, none of INFLIGHT, SAVE_ASIDE, ONE_CALL, WARM in any.
   - **The tree:** HEAD `e7cc1dbf`. `git status --short` = the 39 entries of `logs/b383_git_status.txt` plus `?? docs/memory/handoffs/SESSION_B_DONE_2026-12-05DE.md`, nothing else, nothing missing (40 entries). The status, `sha256(git diff HEAD)` (`efb1aec5…`) and the 23 untracked files' hashes went to scratch first.
   - **Hub suites, all OK:** `b359_switch_three_seconds` 29, `b356_switch_inflight` 21, `b357_switch_fast` 12, `b346_switch` 19, `b352_switch_fail_fast` 8, `b365_switch_last_seconds` 23, `b372_tv_casts_and_stalls` 11.
   - **JVM on the working tree, all OK (forced, `--rerun`):** `B359SwitchThreeSecondsTest` 7, `B356SwitchInFlightTest` 8, `B238BuildIdentityTest` 7, `B365SwitchLastSecondsTest` 6, `B372TvCastsAndStallsTest` 20, `B378SwitchCloseAndAsksTest` 16, `B321LineAndLedgerTest` 4, `B383SwitchBarAndRebuildsTest` 11. (A first call named the classes without their package and ran none; it is not counted.)
   - **Nobody playing** at the first read, and read again before both restarts and each of the five game starts (two Start Fresh on the emulator, the script's other game, Play on, the script's own launch). **The owner watcher ran from before the proof's restart** (14:09:03Z) to the close: it never raised. A real TV box ("PrivyHub client") was on its menu and polling at the start; it never played.
2. **Met: the proof drop-in.** `switch-3s-proof.conf`: `[Service]` and the four lines; daemon-reload; one restart at **14:09:05.820Z**, nobody playing; **31** lines (27 + the four); `cast.switch` = `{v: 1, fail_fast: 1, inflight: 1, save_aside: 1, one_call: 1, warm: 1}`. The journal from that restart to the close: no error, exception or traceback.
3. **Met: 3a, the bar from the menu (≤ 1.0 s), twice:** **0.17 s** and **0.20 s** (the last frame without it at -0.03 s and -0.01 s). Both pauses `stopped_fast` (`warm_hold ok=false why=not_running`), as before.
4. **Met: 3b, the bar from inside the stream (≤ 1.0 s), four tries:** **0.36, 0.38, 0.42, 0.28 s**.
   - **B383 works:** in every try `switch close on notice: handed to the menu kind=moved`, then `switch close on notice: no transition` (the close asked, 0.09-0.24 s), then `switch bar from the handed notice: moved last_status=true` (0.11-0.25 s), and **the menu's first frame already has the bar** ("Playing on Proof script / SWITCH HERE") in **4 of 4** (proof 5: 0 of 4). The bar stays in every later frame of the capture (1.2-5 s).
   - **"Reconnecting…": drawn in no frame. The old stream's picture: drawn in no frame begun after the close was asked.** **No `native-stream-desync`** from the emulator in the run.
5. **Met: 3c, the bar after a take-over (≤ 1.0 s), twice:** **0.63 s** and **0.67 s**, the bar on the menu's first frame both times. Rows both tries: `switch_started by=take_over`, `switch_paused stream=held`, `warm_hold ok`, `switch_one_call by=take_over ok=true` (9 and 13 ms, `pads=reaimed`); **no `ownership_taken`**; the launch's answer `cast_joined: true`, `take_over: "switch"` in 0.15 s. Each closed the emulator's stream on the handed notice.
6. **Met: the take-over of another game, once** (14:17:29Z): `ownership_taken`, no `switch_started`; the emulator showed "Proof script started another game. This one was ended and saved the normal way."; the launch answered in 3.19 s; the script ended that game with `stop` (Don't Save, its owner).
7. **Met: the tap.** Held 1: the preview (the bar) → "It's moving to Proof script." with OK; the title (NOW PLAYING) → "It's moving to Proof script." in the status line; **the game's row in the game list** → "It's moving to Proof script." with OK at once, no game page. Held 2: the row again, the same. Never a stream screen (top activity the menu each time); no `native-stream-start` from the emulator in either hold; no `not_owner call=native-stream-start` and no `switch_refused reason=moving` (the only `not_owner` rows are the emulator's own stream's `native-stream-stop`, `moving=1`).
8. **Met, not exercised: B384.** **0** `not_owner` lines from the emulator's streams in the whole run (proof 5: 8): no `stream cannot start why=not_owner`, no `stream not_owner: the notice read first`, no `stream not_owner read as the notice why=moving`. Every move closed the stream on the notice before its next heartbeat; the hub logged 20 `not_owner call=native-stream-stop moving=1` rows for the closed stream's own stop. The words "…so it can't open here…" were shown in no capture. So B384's path was not reached; its words in a move are not shown either way.
9. **Met: THE TEARDOWN** (the emulator's whole run, logcat from boot to power-off).
   - **36 stream screens opened, 36 closed:** **21 on a notice** (20 `moved`, 1 `ended`: 3b ×4, 3c ×2, the other game, held 1 and 2, step 4's ten script switches, three set-ups), 7 by Back (3a's two set-ups, the five fresh starts), 5 by the warm fall-back's restart, 2 on `resume_no_picture`, 1 on `bind_video` (the taken port).
   - **Off-main stops ended 21/21.** Read as in proof 5: the close asked, then `BufferQueueProducer: About to force-disconnect API_MEDIA` (the surface going) and the codecs' own `hw-BpHwBinder: onLastStrongRef` lines from the app. **The surface went 0.10-0.29 s and the codecs were released 0.15-0.68 s after the close was asked** (table below).
   - **Every codec released before the next start: 35/35** (the last close had no start after it): the app's gate line `clean start: waiting (screens ending N, codecs alive N)` is in the log **0 times** in 36 starts (`went on at the bound` 0 times).
   - **The next stream started after every close.** After the 21 closes on a notice: a next start after 20 (the last had none). 17 showed a picture by the app's own line, 1 by screenshot (the Start Fresh after the other game: no app line on a clean start), 1 was meant to fail (the taken port), and **1 had no picture:** the emulator's RESUME after held 1's bound (14:19:59Z, 77 s after its off-main close) closed `resume_no_picture` at 15 s; its second RESUME played (14:21:49Z). Proof 5 lost the same kind of fresh start (its second Start Fresh).
   - **FATAL, ANR, "leaked", StrictMode: 0 from the app.** 52 such lines from other processes (the system server and one provider) at the emulator's boot, 14:08:34-14:09:16Z, before or while the app first started.
   - **B385 in the teardown:** `codecs_alive=1` at all **51** decoder rebuilds (the new one only); **64** `decoder rebuild waits why=wait_output`, **none waiting for a release** (the replaced decoder was always already released).
   - **Is the close safe to put on the phone, the tablet and the TV box? Yes.** This rests on: no crash, ANR or leak from the app in 36 closes; every one of the 21 off-main stops released its codecs within 0.68 s; the app's gate found nothing left at all 36 starts; one decoder alive at every one of 51 rebuilds; every next stream started.
10. **Met: the first device told (SAVE_ASIDE's check).** Step 4, twenty of twenty: 0.019-0.025 s (the script's press) and 0.031-0.061 s (the emulator's); `told_ms` 0 in all 44 `switch_started` of the run. Never resumed before its save: `switch_kept` ok 43 of 43 (166-197 ms, at ≤ 0.35 s from the press but for the late refused-pause try, 0.82 s) against resumes at ≥ 1.26 s; `switch_resume_waited` 0 ms in all 41.
11. **Met: the join (ONE_CALL's check).** Step 4: one `switch_started`, one `move_joined`, `switch_one_call` ok in each, 6-13 ms of its own, at 0.13-0.18 s from the press; **`pads=reaimed` 20 of 20** (43 of 43 in the run); **no `launch` call** in step 4 (its calls: 20 `cast-switch`, 22 `native-stream-start` (two fall-backs), 20 `native-stream-ready`).
12. **NOT MET: the stream reaching the second device (≤ 0.3 s).** The script's first packet at the sink 0.24-0.38 s (5 of 10 ≤ 0.3; its start answered 0.14-0.16 s); the emulator's `warm_start` row 0.30-0.51 s (2 of 10). As before: the video waits for the next keyframe (B370's gate).
13. **Met: WARM's part-one parts.** `warm_start warm=true` in **20 of 20** step-4 switches (40 of 40 warm starts in the run; the others: the two from the menu `not_running`, the held join never claimed, the refused pause); `warm_floor` ok in 40 of 40, never 4000 → `ok=false` on a LAN. (WARM's last part, warm losses, is part two's.)
14. **NOT MET: the stalls (B373, B379, B380): a fresh start came sooner than 1.0 s after an ask, twice.**
    - **29 asks on joins in the run, every one `decoder_may_give_way=true`, the second ask of a join too** (11 joins asked twice).
    - **The ask's quiet (B380, 500-600 ms):** the 16 first asks on warm joins read **503-599 ms**, all inside the band (proof 5: 3 at 600). Two first asks on a fall-back's fresh start read 501 and 900 (that start is not a warm join).
    - **New: the second ask comes early.** 9 of the 11 second asks came **0.34-0.75 s after the first, with `output_age_ms=-1`**: the decoder rebuilt at the first ask had shown no frame yet (its 300-ms spacing not over), and the join's 100-ms look read that as a stall. The other two read 515 and 543 ms (one after a picture that came back and stopped again).
    - **Picture back with no fall-back: 11 of 16** stalled warm joins (14:12:25, 14:13:03, 14:16:43, 14:22:41, 14:23:18, 14:23:34, 14:23:53, 14:24:29, 14:24:45, 14:25:04, 14:25:41Z), at **0.53-1.72 s after the first ask** (median 1.00 s; proof 5: 0.55-0.83 s).
    - **A fresh start: 5 of 16** (proof 5: 3 of 14): 14:13:42, 14:16:04, 14:22:57, 14:24:09 and 14:29:35Z (the late refused-pause try). Each fresh start had its picture before its resume.
    - **The 1.0-s rule:** the fall-back came 1.07, 1.14 and 1.17 s after the last ask in three, but **0.47 s** after it at 14:16:08Z (the second ask at 515 ms quiet, after the picture had come back at 1.32 s and stopped; `no picture in 3402 ms (output_age_ms=-1)`) and **0.99 s** at 14:23:00Z. Never the 2.5-s fall-back while asks remained.
    - **Plainly: on this emulator the spacing made recovery slower.** The picture comes back later after an ask (median 1.00 s against 0.55-0.83 s), and more stalls fell back to a fresh start (5 of 16 against 3 of 14), because the second ask is now spent while the first rebuild is still waiting for its frame.
15. **NOT MET: B385, the rebuilds.** Met in part:
    - **Rebuilds per ask: 0 to 3** (per join 1 to 5); **never three inside 0.1 s** (the closest two rebuilds of any ask 0.328 s apart; every spacing 0.33-0.45 s); `codecs_alive=1` at every rebuild; no rebuild waited for a release.
    - **Not met: `MediaCodec: Released by resource manager` 5 times** (proof 5: 6), **every one inside an ask's rebuilds**: 14:13:05.314, 14:16:06.756, 14:16:08.245, 14:23:36.184, 14:24:46.820Z, each 0.01-0.03 s before a rebuild's own line (the first rebuild of its ask four times, the second once). 23 `reclaim` lines with them. The emulator's media server still takes back the old codec as the new one is configured, after the app has released it.
16. **Met: B374, nothing given back after a resume.** 20 `switch join resumed: its bounds cancelled`; after none a `no picture`, a `stream cannot start why=no_picture` or a `switch_join_failed` for that switch. The later lines after the last one belong to the fresh starts' own streams.
17. **Met: the five fresh starts beside the warm ones.** Each began with the emulator in its own stream and its picture moving (a 1.2-s on-device capture before each Back: 7 frames, the picture changing); then Back (the game paused), then its Resume (the preview). No `warm_start`, no `switch_started` in any. **Clean: 1** (fresh 3). **Picked up by the resume watch's ask: 3** (fresh 1, 2 and 4: 3.15, 3.06 and 2.55 s after the start; one rebuild each). **No picture in 15 s: 1** (fresh 5, `resume_no_picture`, three rebuilds 0.37 s apart; its RESUME played). **Fresh 3 of 5 lost by the 3-s rule** (proof 5: 4 of 5).
18. **Met: every give-back, with its row and RESUME working.**
    - **The held join's bound** (14:18:42Z): `cast_failed` **45.10 s** after `switch_started`; the emulator told "Proof script didn't start it. The game is paused here."; **`warm_hold_ended why=not_claimed after_s=50`**. The emulator's RESUME then started fresh (no `warm_start`) but **showed no picture in 15 s** (`resume_no_picture`, its resume watch rebuilt three times 0.33-0.41 s apart); its second RESUME played (picture moving by screenshot). One more tap of mine landed on the status line, not the picture, and opened nothing.
    - **The taken port** (a UDP listener on the emulator's video port, inside the emulator, 14:28:55.9Z): the warm join re-aimed; the app logged `stream cannot start why=bind_video`; **`switch_join_failed` + `cast_failed` 0.56 s** after `switch_started`; the script told `move_failed` with RESUME at 0.56 s; its RESUME played. The listener is gone (none on the emulator; none on the hub).
    - **A refused pause** (14:30:23.3Z, the second try): the runner `/plugins/games/status` names (`pid`, the AppImage's `AppRun`, read just before) stopped 3.01 s, the emulator's bar tapped by its coordinates 0.3 s in: **`switch_refused reason=pause_failed` 1.36 s** after `switch_started`, with `cast_failed`. The emulator got "The hub couldn't pause the game to switch it. It's still on Proof script."; the script a `move_failed` notice with RESUME, and its RESUME played. The runner continued (state `Sl`). **The first try (14:29:35Z) was not a refused pause:** the tap went through the screen read first and reached the emulator about 2.4 s into the stop; the pause waited for the runner and went through (`switch_paused` 597 ms); that switch completed (it fell back to a fresh start, counted in 14).
    - **B370's fall-back:** shown 5 times (14), each a second `native-stream-start` inside the same switch, answered fresh, the move open, `cast_done` at its picture. **Its 6-s bound was not shown:** no fall-back's fresh start went without a picture.
    - **No failed kept save** (`switch_kept ok=false` never).
19. **Met: B372, the casts to a cast-only device** ("Proof cast-only", polling as a TV on its menu **without `sw=1`**).
    - **Listed:** `cast-targets?all=1` from the switch-aware script, twice (14:30:50Z; and 14:31:52Z after the last restart, its poller started again first): in `targets` with **`switch: 0`**; "needs updat…" nowhere in the answer.
    - **Its own Switch here** (14:30:50Z, the script holding the game): refused **`needs_update`**, "This device's PrivyHub needs updating to use Switch here. Play on and Move to still work with it."; one `switch_refused reason=needs_update` row, **nothing paused** (no `switch_paused`; the game played on).
    - **Play on** (14:31:01Z): "Sent to Proof cast-only. Waiting for it to start…" → its pickup at once → its launch with `cast=` (1.51 s) → `cast-answer started` → **"Started on Proof cast-only."**, read by the asker (`cast_requested`, `cast_picked`, `cast_started`, `session_started`). Ended by its owner with `stop`.
    - **Move to** (14:31:22Z, the script owning the game it had started): `cast-move` "Moved to Proof cast-only" (2.83 s) → its pickup → its launch (`cast_joined`) → its stream and ready → **`cast_done`** (`move_started`, `cast_picked`, `move_joined`, `cast_done`). Ended by its owner with `stop`. The asker's `cast-result` read "That request is gone." (a move's request closes at its done).
20. **Met: the slow starts placed (B381).** The script writes its own send time before every `native-stream-start`. Two starts took more than 2 s, both the script's RESUME after a give-back (a fresh start): sent 14:29:11.291Z, the hub's first row for it (`remote_config`) at 14:29:12.061Z (+0.77 s), answered 14:29:15.113Z (**3.82 s**; proof 5 3.41 s); sent 14:30:38.963Z, first row 14:30:39.250Z (+0.29 s), answered 14:30:42.935Z (**3.97 s**; proof 5 4.33 s). **The wait was on the hub**, inside its start after its first row (B386's stop of the old stream). No change expected and none seen beyond the run-to-run spread; the taken port's first row came later than proof 5's (+0.77 against +0.29 s). The script's starts after a stopped-fast pause (3a): sent at 0.04 s, answered 1.29 s later both times.
21. **Met: saves.**
    - **Started from its normal boot:** the game by the emulator twice (Start Fresh), by the script once (its own launch, for Move to), and Play on once; the other game once (the script's take-over).
    - **Ended Don't Save by their owners:** the other game (the script, `stop`, 14:17:46Z); the game by the script (`stop`, 14:30:58Z); Play on's game by the cast-only device (`stop`, 14:31:07Z); the moved game by the cast-only device (`stop`, 14:31:31Z). The emulator's first game ended through the other game's take-over ("the normal way"). **No SAVE pressed.**
    - **Unchanged:** slots 1-3 of every game, their pictures and the index: the same hashes before and after (209 lines; the index `68566319…`). The before hashes differ from proof 5's after hashes in two slot-1 files, their pictures and the index: the user's own saves of 06:50Z, before this run.
    - **Scratch, changed:** the game's slot 0 and its picture (14:31:22Z, the move's kept save). Slot 9 not written this run.
    - **No recovery save left** (no recovery index). **But one was there before the run, the user's own, and this run removed its index:** see "Found outside the checks" above.
22. **Met: the close** (THE END below).

## The bar, timed three ways (frames from the emulator's own `screencap` loop on the device, 0.20-0.33 s apart, its clock + 0.098 s (three reads: +0.097); seconds from `switch_started`)

| way | try | `switch_started` (Z) | close asked (`no transition`) | `switch bar from the handed notice` | the menu's first frame | **has the bar?** | last frame without the bar | **first frame with the bar** | ≤ 1.0 s? | "Reconnecting…" / old picture after the close | codecs released after the close |
|---|---|---|---|---|---|---|---|---|---|---|---|
| (a) from the menu | 1 | 14:14:16.929 | — | — | — | — | -0.03 | **0.17** | yes | — | — |
| (a) from the menu | 2 | 14:15:01.915 | — | — | — | — | -0.01 | **0.20** | yes | — | — |
| (b) from inside the stream | 1 | 14:11:13.769 | 0.19 | 0.21 | 0.36 | **yes** | 0.10 (the stream) | **0.36** | yes | no / no | 0.47 s |
| (b) from inside the stream | 2 | 14:12:06.596 | 0.24 | 0.25 | 0.38 | **yes** | 0.13 (the stream) | **0.38** | yes | no / no | 0.38 s |
| (b) from inside the stream | 3 | 14:12:45.410 | 0.23 | 0.24 | 0.42 | **yes** | 0.15 (the stream) | **0.42** | yes | no / no | 0.30 s |
| (b) from inside the stream | 4 | 14:13:24.084 | 0.09 | 0.11 | 0.28 | **yes** | -0.01 (the stream) | **0.28** | yes | no / no | 0.56 s |
| (c) after a take-over | 1 | 14:15:46.380 | 0.30 | 0.31 | 0.63 | **yes** | 0.35 (the stream, begun before the close) | **0.63** | yes | no / no | 0.30 s |
| (c) after a take-over | 2 | 14:16:25.207 | 0.43 (quiet read 0.41, age 317) | 0.45 | 0.67 | **yes** | 0.40 (the stream, begun before the close) | **0.67** | yes | no / no | 0.68 s |

Proof 5 beside it: (a) 0.26-0.27 s; (b) 1.12, 0.84, 0.55, 0.83 s, the menu's first frame never with the bar; (c) 0.70-0.73 s. The close's own time (close asked → the menu's first frame) is 0.14-0.33 s, frame-limited; the bar now comes with that frame.

## The teardown, close by close (the 21 closes on a notice)

| close | asked (Z) | the surface gone | codecs released (last release line) | the next stream screen opened | its picture (app line) |
|---|---|---|---|---|---|
| 1 | 14:11:13.961 | +0.288 s | +0.471 s | +26.9 s | +0.48 s |
| 2 | 14:12:06.832 | +0.212 s | +0.377 s | +18.8 s | +0.68 s |
| 3 | 14:12:45.638 | +0.194 s | +0.298 s | +18.5 s | +0.66 s |
| 4 | 14:13:24.170 | +0.156 s | +0.556 s | +18.8 s | +0.71 s |
| 5 | 14:15:46.680 | +0.173 s | +0.301 s | +18.5 s | +0.70 s |
| 6 | 14:16:25.637 | +0.210 s | +0.675 s | +18.2 s | +0.62 s |
| 7 (`ended`) | 14:17:29.910 | +0.243 s | +0.602 s | +42.8 s | by screenshot (Start Fresh) |
| 8 | 14:18:42.697 | +0.111 s | +0.216 s | +77.3 s | **none in 15 s** (second RESUME played) |
| 9 | 14:22:10.010 | +0.141 s | +0.413 s | +31.6 s | +0.61 s |
| 10 | 14:22:49.118 | +0.127 s | +0.188 s | +8.4 s | +0.62 s |
| 11 | 14:23:07.234 | +0.119 s | +0.174 s | +11.9 s | +0.65 s |
| 12 | 14:23:26.695 | +0.105 s | +0.219 s | +8.4 s | +0.58 s |
| 13 | 14:23:42.030 | +0.130 s | +0.337 s | +12.1 s | +0.61 s |
| 14 | 14:24:01.044 | +0.131 s | +0.308 s | +8.5 s | +0.55 s |
| 15 | 14:24:18.224 | +0.123 s | +0.169 s | +11.9 s | +0.57 s |
| 16 | 14:24:37.097 | +0.129 s | +0.153 s | +8.4 s | +0.57 s |
| 17 | 14:24:52.498 | +0.115 s | +0.165 s | +12.1 s | +0.65 s |
| 18 | 14:25:12.241 | +0.120 s | +0.183 s | +8.5 s | +0.61 s |
| 19 | 14:25:26.641 | +0.129 s | +0.193 s | +14.7 s | +0.54 s |
| 20 | 14:28:40.559 | +0.124 s | +0.375 s | +15.5 s | the taken port (meant to fail) |
| 21 | 14:30:07.791 | +0.103 s | +0.426 s | — (no next start) | — |

The 15 other closes (7 Back, 5 fall-back restarts, 2 `resume_no_picture`, 1 `bind_video`) take the main-thread stop as before; the next start's gate found nothing left after any of them either.

## B385, ask by ask (the emulator's clock + 0.098 s; rebuilds as s after the ask, `resets=N`, `codecs_alive=N`)

| ask (Z) | kind | quiet ms | ask n | rebuilds | spacing | what followed (s after the ask) | `Released by resource manager` |
|---|---|---|---|---|---|---|---|
| 14:12:26.842 | join | 550 | 1 | 0.04 (1, 1) | — | the second ask | — |
| 14:12:27.209 | join | -1 | 2 | 0.03 (2, 1); 0.37 (3, 1) | 0.34 | picked up 1.09 | — |
| 14:13:05.298 | join | 539 | 1 | 0.03 (1, 1) | — | picked up 0.77 | 14:13:05.314 |
| 14:13:44.196 | join | 596 | 1 | 0.04 (1, 1) | — | the second ask | — |
| 14:13:44.538 | join | -1 | 2 | 0.03 (2, 1) | — | a fresh start 1.07 | — |
| 14:16:06.388 | join | 593 | 1 | 0.05 (1, 1); 0.39 (2, 1); 0.74 (3, 1) | 0.34, 0.35 | picked up 1.32, then stopped | 14:16:06.756 |
| 14:16:08.221 | join | 515 | 2 | 0.05 (4, 1); 0.51 (5, 1) | 0.45 | **a fresh start 0.47** | 14:16:08.245 |
| 14:16:45.008 | join | 587 | 1 | 0.04 (1, 1) | — | picked up 0.53 | — |
| 14:20:02.703 | resume watch (RESUME after the bound) | — | — | 0.11 (2, 1); 0.51 (3, 1) | 0.41 | no picture in 15 s | — |
| 14:22:42.693 | join | 588 | 1 | 0.03 (1, 1); 0.38 (2, 1) | 0.34 | the second ask | — |
| 14:22:43.079 | join | -1 | 2 | 0.33 (3, 1) | — | picked up 0.93 | — |
| 14:22:58.633 | join | 582 | 1 | 0.03 (1, 1) | — | the second ask | — |
| 14:22:59.635 | join | 543 | 2 | 0.04 (2, 1) | — | **a fresh start 0.99** | — |
| 14:23:02.223 | join (the fresh start) | 501 | 1 | 0.04 (1, 1) | — | picked up 0.82 | — |
| 14:23:20.284 | join | 538 | 1 | 0.05 (1, 1) | — | the second ask | — |
| 14:23:20.663 | join | -1 | 2 | 0.01 (2, 1); 0.36 (3, 1); 0.76 (4, 1) | 0.35, 0.40 | picked up 1.34 | — |
| 14:23:36.159 | join | 574 | 1 | 0.05 (1, 1); 0.42 (2, 1) | 0.38 | the second ask | 14:23:36.184 |
| 14:23:36.656 | join | -1 | 2 | — | — | picked up 0.50 | — |
| 14:23:55.196 | join | 580 | 1 | 0.04 (1, 1) | — | picked up 0.75 | — |
| 14:24:10.664 | join | 524 | 1 | 0.05 (1, 1) | — | the second ask | — |
| 14:24:11.035 | join | -1 | 2 | 0.02 (2, 1) | — | a fresh start 1.14 | — |
| 14:24:31.195 | join | 514 | 1 | 0.04 (1, 1) | — | the second ask | — |
| 14:24:31.663 | join | -1 | 2 | 0.03 (2, 1) | — | picked up 0.80 | — |
| 14:24:46.810 | join | 573 | 1 | 0.03 (1, 1) | — | picked up 0.75 | 14:24:46.820 |
| 14:25:05.766 | join | 599 | 1 | 0.04 (1, 1) | — | the second ask | — |
| 14:25:06.146 | join | -1 | 2 | 0.02 (2, 1); 0.38 (3, 1) | 0.36 | picked up 1.01 | — |
| 14:25:42.356 | join | 503 | 1 | 0.03 (1, 1) | — | picked up 0.54 | — |
| 14:26:04.298 | resume watch (fresh 1) | — | — | 0.11 (2, 1) | — | picked up 0.85 | — |
| 14:26:28.763 | resume watch (fresh 2) | — | — | 0.15 (2, 1) | — | picked up 0.79 | — |
| 14:27:17.788 | resume watch (fresh 4) | — | — | — | — | picked up 0.28 | — |
| 14:27:43.347 | resume watch (fresh 5) | — | — | 0.13 (2, 1); 0.50 (3, 1) | 0.37 | no picture in 15 s | — |
| 14:29:37.706 | join | 592 | 1 | 0.05 (1, 1); 0.39 (2, 1) | 0.34 | the second ask | — |
| 14:29:38.460 | join | -1 | 2 | 0.00 (3, 1); 0.34 (4, 1) | 0.34 | a fresh start 1.17 | — |
| 14:29:41.740 | join (the fresh start) | 900 | 1 | 0.05 (1, 1); 0.39 (2, 1) | 0.34 | picked up 1.30 | — |

`resets=N` counts the join's (or the stream's) rebuilds, not the ask's, so it goes on across an ask's second ask. 51 rebuild lines in the run, `codecs_alive=1` at all; the smallest spacing between two rebuilds 0.328 s; no three inside 0.1 s.

## The emulator's switch times (not the judgement), beside the last full run

| | this run (step 4, ten) | proof 5 (12-06, 02:28Z) |
|---|---|---|
| press → resumed, median | **3.19 s** | 2.68 s |
| worst | **5.61 s** | 3.96 s |
| best | **1.72 s** | 1.52 s |
| ≤ 3.0 s | **4 of 10** | 8 of 10 |
| lost pictures, warm (step 4) | **9 of 10** (7 back by the ask, 2 fresh starts) | 9 of 10 (8 back, 1 fresh) |
| lost pictures, fresh (Back → Resume) | **3 of 5** (2 picked up by the resume watch at 3.1-3.2 s, 1 none in 15 s) | 4 of 5 |
| warm joins that stalled, the whole run | 16 of 20 (11 back by the ask, 5 fresh) | 14 of 19 (11 back, 3 fresh) |
| the script (null sink) | 1.26-1.29 s, 10 of 10 | 1.24-1.29 s |

These are the emulator's own times and are not the judgement: its decoder still gives one frame and stops on most warm joins. The difference from proof 5 is in picture → resumed (1.90-2.65 s on the seven warm resumes with an ask): the picture comes back later after an ask (14 above). Part two judges the three seconds on the phone, the tablet and the TV box.

## The stages beside the budget (step 4: ten switches each way)

| stage | budget | the script joins | the emulator joins | met? |
|---|---|---|---|---|
| the first device told (`switch_started`) | ≤ 0.3 s | 0.019-0.025 s | 0.031-0.061 s | **met** (`told_ms` 0) |
| the join (`switch_one_call`) | ≤ 0.3 s | 0.13-0.15 s (8-11 ms of its own) | 0.15-0.18 s (6-10 ms) | **met** |
| the stream reaching the second device | ≤ 0.3 s | 0.24-0.38 s, the first packet at the sink (5 of 10); the start answered 0.14-0.16 s | 0.30-0.51 s (`warm_start` row; 2 of 10) | **not met** (the keyframe gate) |
| the first picture (the app's `switch mark first_frame`) | ≤ 1.0 s | n/a | warm 0.82-1.04 s (367-500 ms after the answer), 9 of 10 ≤ 1.0 | (the emulator's; not judged) |
| picture → resumed (`cast_done`; `ready_sent ms_since_first_frame`) | ≤ 1.0 s | n/a | 0.08-2.65 s (3 of 10 ≤ 1.0: the one with no stall and the two fresh); ready 104-1082 ms after the picture | (not judged) |
| **press → resumed** | **≤ 3.0 s** | **1.26-1.29 s** | **1.72-5.61 s, median 3.19** (4 of 10) | (not judged) |

- **Warm rows on every one:** the emulator's joins all `floor_step=down_held` (5000 → 4000, or 7000 → 4000 after a menu start; levels 4000-7000, its overlay path), `warm_floor` in place 1,005-1,470 ms, `video_held_ms` 193-228, `video_gate=keyframe`, ok; the script's all `up_after_resume` (4000 → 5000; levels 5000-7000, the LAN), 990-1,451 ms, ok. `switch_paused stream=held`, pause 98-115 ms, stop 0-1 ms (the two from the menu `stopped_fast`; the late refused-pause try 597 ms).

## The table of seconds (every `switch_started` of the run)
Sources as in proof 5: the press (the emulator's `switch mark press` + 0.098 s, or the script's stamp); told `switch_started`; the join `switch_one_call`; the stream reaches it (the `warm_start` row for the emulator, the null sink's first video packet for the script); start answered (the access log's first `native-stream-start`); the first picture (`switch mark first_frame`); the stall asks (s from the press, `since_answer_ms`, `output_age_ms`, `ask=`; every one `decoder_may_give_way=true`); the fall-back (`switch warm join: no picture … a fresh start`); resumed `cast_done`. "→ the picture resumed on" is the first frame the game resumed on (the fall-back's fresh one when it ran).

| case | switch (hub, Z) | joins | → told | → join: ms; pads | → the stream reaches it | start answered | → first picture, app's mark (ms after answer) | stall asks: s from press (ms after answer, quiet ms, ask n) | fall-back | → the picture resumed on | picture → resumed; ready after picture ms | **→ resumed** | switch_paused: stream, pause / stop ms | warm_start: floor_step, rate → target | warm_floor | kept ms |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3b try 1 (from the stream) | 14:11:13 | script | 0.03 | 0.15: 9 ms; reaimed | 0.26 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.28** | held, 108 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1050 ms | 166 |
| 3, back (bar) | 14:11:40 | emulator | 0.02 | 0.13: 7 ms; reaimed | 0.37 (warm_start row) | 0.37 | 0.81 (251) | — | — | 0.81 (251; warm) | 0.77; 764 | **1.57** | held, 100 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1063 ms held 201 keyframe | 169 |
| 3b try 2 | 14:12:06 | script | 0.02 | 0.13: 8 ms; reaimed | 0.24 (first packet at the sink) | 0.14 | n/a (null sink) | — | — | — | — | **1.26** | held, 99 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1048 ms | 184 |
| 3, back (bar) | 14:12:25 | emulator | 0.02 | 0.14: 13 ms; reaimed | 0.60 (warm_start row) | 0.60 | 1.23 (455) | 1.74 (1067, 550, 1); 2.10 (1435, -1, 2) | — | 1.23 (455; warm) | 2.45; 911 | **3.67** | held, 102 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1087 ms held 228 keyframe | 183 |
| 3b try 3 | 14:12:45 | script | 0.02 | 0.14: 11 ms; reaimed | 0.25 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.27** | held, 104 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1051 ms | 181 |
| 3, back (bar) | 14:13:03 | emulator | 0.02 | 0.14: 9 ms; reaimed | 0.46 (warm_start row) | 0.47 | 1.07 (438) | 1.57 (1032, 539, 1) | — | 1.07 (438; warm) | 1.65; 855 | **2.72** | held, 110 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1419 ms held 205 keyframe | 166 |
| 3b try 4 | 14:13:24 | script | 0.03 | 0.15: 8 ms; reaimed | 0.30 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.27** | held, 112 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1364 ms | 183 |
| 3, back (bar) | 14:13:42 | emulator | 0.03 | 0.14: 8 ms; reaimed | 0.58 (warm_start row) | 0.59 | 1.25 (505) | 1.75 (1102, 596, 1); 2.09 (1444, -1, 2) | 3.16: a fresh start | 4.26 (724; fresh) | 0.46; 278 | **4.71** | held, 102 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1275 ms held 210 keyframe | 168 |
| 3a try 1 (from the menu) | 14:14:16 | script | 0.02 | 0.04: 6 ms; reaimed | 0.52 (first packet at the sink) | 1.33 | n/a (null sink) | — | — | — | — | **2.47** | stopped_fast, 5 / 6 | — (hold no: not_running) | — | 174 |
| 3, back (bar) | 14:14:35 | emulator | 0.03 | 0.15: 9 ms; reaimed | 0.31 (warm_start row) | 0.32 | 0.64 (306) | — | — | 0.64 (306; warm) | 1.16; 1013 | **1.80** | held, 110 / 0 | down_held, 7000 → 4000 | 7000→4000 ok in_place True 1323 ms held 210 keyframe | 176 |
| 3a try 2 | 14:15:01 | script | 0.02 | 0.04: 7 ms; reaimed | 0.53 (first packet at the sink) | 1.33 | n/a (null sink) | — | — | — | — | **2.45** | stopped_fast, 5 / 7 | — (hold no: not_running) | — | 170 |
| 3, back (bar) | 14:15:20 | emulator | 0.02 | 0.14: 9 ms; reaimed | 0.28 (warm_start row) | 0.28 | 0.82 (354) | — | — | 0.82 (354; warm) | 0.79; 833 | **1.61** | held, 102 / 0 | down_held, 7000 → 4000 | 7000→4000 ok in_place True 1005 ms held 193 keyframe | 186 |
| 3c try 1 (take-over) | 14:15:46 | script | 0.03 | 0.15: 9 ms; reaimed | 0.26 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.28** | held, 105 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1049 ms | 182 |
| 3, back (bar) | 14:16:04 | emulator | 0.02 | 0.14: 10 ms; reaimed | 0.32 (warm_start row) | 0.33 | 0.98 (501) | 1.48 (1099, 593, 1); 3.32 (2932, 515, 2) | 3.79: a fresh start | 4.93 (829; fresh) | 0.48; 142 | **5.42** | held, 107 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1365 ms held 207 keyframe | 185 |
| 3c try 2 | 14:16:25 | script | 0.01 | 0.14: 13 ms; reaimed | 0.38 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 110 / 1 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1451 ms | 181 |
| 3, back (bar), before the other game | 14:16:43 | emulator | 0.03 | 0.14: 7 ms; reaimed | 0.30 (warm_start row) | 0.31 | 0.87 (471) | 1.38 (1059, 587, 1) | — | 0.87 (471; warm) | 1.65; 860 | **2.52** | held, 108 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1470 ms held 209 keyframe | 174 |
| 5 held 1: the bound | 14:18:42 | script | 0.02 | 0.14: 10 ms; reaimed | — | — | n/a (null sink) | — | — | — | — | **cast_failed 45.12** | held, 106 / 0 | — (hold ok) | — | 197 |
| 5 held 2: then the script's stream | 14:22:09 | script | 0.02 | 0.14: 8 ms; reaimed | 17.69 (first packet at the sink) | 17.59 | n/a (null sink) | — | — | — | — | **18.70** | held, 114 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1038 ms | 168 |
| 4, emulator 1 (END) | 14:22:41 | emulator | 0.03 | 0.16: 10 ms; reaimed | 0.32 (warm_start row) | 0.32 | 0.88 (456) | 1.39 (1045, 588, 1); 1.77 (1431, -1, 2) | — | 0.88 (456; warm) | 2.48; 939 | **3.37** | held, 115 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1323 ms held 213 keyframe | 168 |
| 4, script 1 | 14:22:48 | script | 0.02 | 0.14: 9 ms; reaimed | 0.32 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.27** | held, 115 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1141 ms | 181 |
| 4, emulator 2 (bar) | 14:22:57 | emulator | 0.06 | 0.18: 9 ms; reaimed | 0.34 (warm_start row) | 0.34 | 0.91 (474) | 1.41 (1056, 582, 1); 2.42 (2059, 543, 2); 5.00 (1451, 501, 1) | 3.40: a fresh start | 5.00 (949; fresh) | 0.60; 118 | **5.61** | held, 107 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1367 ms held 198 keyframe | 177 |
| 4, script 2 | 14:23:06 | script | 0.02 | 0.14: 9 ms; reaimed | 0.38 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 104 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1201 ms | 181 |
| 4, emulator 3 (END) | 14:23:18 | emulator | 0.04 | 0.16: 8 ms; reaimed | 0.31 (warm_start row) | 0.31 | 0.91 (495) | 1.41 (1092, 538, 1); 1.79 (1471, -1, 2) | — | 0.91 (495; warm) | 2.65; 701 | **3.56** | held, 112 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1315 ms held 206 keyframe | 170 |
| 4, script 3 | 14:23:26 | script | 0.02 | 0.14: 8 ms; reaimed | 0.31 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 111 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1090 ms | 181 |
| 4, emulator 4 (bar) | 14:23:34 | emulator | 0.05 | 0.17: 7 ms; reaimed | 0.32 (warm_start row) | 0.32 | 0.85 (461) | 1.37 (1041, 574, 1); 1.86 (1538, -1, 2) | — | 0.85 (461; warm) | 1.94; 695 | **2.79** | held, 113 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1415 ms held 200 keyframe | 171 |
| 4, script 4 | 14:23:41 | script | 0.02 | 0.14: 8 ms; reaimed | 0.29 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 110 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1102 ms | 182 |
| 4, emulator 5 (END) | 14:23:53 | emulator | 0.04 | 0.16: 7 ms; reaimed | 0.32 (warm_start row) | 0.33 | 0.88 (464) | 1.39 (1050, 580, 1) | — | 0.88 (464; warm) | 1.90; 1082 | **2.78** | held, 109 / 1 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1318 ms held 212 keyframe | 184 |
| 4, script 5 | 14:24:00 | script | 0.02 | 0.15: 9 ms; reaimed | 0.33 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.27** | held, 115 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1141 ms | 166 |
| 4, emulator 6 (bar) | 14:24:09 | emulator | 0.04 | 0.16: 7 ms; reaimed | 0.33 (warm_start row) | 0.33 | 0.82 (468) | 1.42 (1071, 524, 1); 1.79 (1442, -1, 2) | 2.93: a fresh start | 4.53 (938; fresh) | 0.08; 104 | **4.60** | held, 114 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1367 ms held 207 keyframe | 170 |
| 4, script 6 | 14:24:17 | script | 0.03 | 0.14: 9 ms; reaimed | 0.33 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 105 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1389 ms | 180 |
| 4, emulator 7 (END) | 14:24:29 | emulator | 0.04 | 0.16: 10 ms; reaimed | 0.30 (warm_start row) | 0.30 | 0.82 (500) | 1.32 (1014, 514, 1); 1.79 (1483, -1, 2) | — | 0.82 (500; warm) | 2.20; 829 | **3.02** | held, 110 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1316 ms held 202 keyframe | 168 |
| 4, script 7 | 14:24:36 | script | 0.02 | 0.14: 10 ms; reaimed | 0.29 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.27** | held, 112 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1088 ms | 166 |
| 4, emulator 8 (bar) | 14:24:45 | emulator | 0.04 | 0.15: 6 ms; reaimed | 0.30 (warm_start row) | 0.30 | 0.82 (419) | 1.53 (1223, 573, 1) | — | 0.82 (419; warm) | 1.94; 858 | **2.76** | held, 101 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1422 ms held 205 keyframe | 170 |
| 4, script 8 | 14:24:52 | script | 0.03 | 0.15: 8 ms; reaimed | 0.24 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.27** | held, 112 / 1 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1061 ms | 183 |
| 4, emulator 9 (END) | 14:25:04 | emulator | 0.04 | 0.16: 8 ms; reaimed | 0.34 (warm_start row) | 0.35 | 0.92 (464) | 1.42 (1067, 599, 1); 1.80 (1446, -1, 2) | — | 0.92 (464; warm) | 2.45; 886 | **3.37** | held, 112 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1318 ms held 204 keyframe | 167 |
| 4, script 9 | 14:25:11 | script | 0.02 | 0.14: 11 ms; reaimed | 0.29 (first packet at the sink) | 0.15 | n/a (null sink) | — | — | — | — | **1.26** | held, 103 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1101 ms | 183 |
| 4, emulator 10 (bar) | 14:25:20 | emulator | 0.03 | 0.16: 7 ms; reaimed | 0.51 (warm_start row) | 0.51 | 1.04 (367) | — | — | 1.04 (367; warm) | 0.68; 696 | **1.72** | held, 114 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1319 ms held 206 keyframe | 166 |
| 4, script 10 | 14:25:26 | script | 0.02 | 0.15: 10 ms; reaimed | 0.24 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.28** | held, 115 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1301 ms | 182 |
| 4 set-up (not counted): back for the fresh starts | 14:25:41 | emulator | 0.03 | 0.14: 9 ms; reaimed | 0.33 (warm_start row) | 0.34 | 0.81 (458) | 1.31 (962, 503, 1) | — | 0.81 (458; warm) | 1.71; 827 | **2.52** | held, 100 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1071 ms held 214 keyframe | 169 |
| 5 set-up (not counted) | 14:28:40 | script | 0.02 | 0.14: 10 ms; reaimed | 0.22 (first packet at the sink) | 0.16 | n/a (null sink) | — | — | — | — | **1.28** | held, 113 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 1239 ms | 182 |
| 5, the taken port | 14:28:55 | emulator | 0.04 | 0.16: 8 ms; reaimed | 0.31 (warm_start row) | 0.31 | — | — | — | — | — | **cast_failed 0.59** | held, 115 / 0 | down_held, 5000 → 4000 | 5000→4000 ok in_place True 1217 ms held 204 keyframe | 172 |
| 5, refused pause try 1 (not refused: the tap came late) | 14:29:35 | emulator | 0.04 | 0.64: 8 ms; reaimed | 0.78 (warm_start row) | 0.79 | 1.43 (559) | 1.93 (1151, 592, 1); 2.69 (1906, -1, 2); 5.97 (1956, 900, 1) | 3.86: a fresh start | 5.45 (1055; fresh) | 1.46; 124 | **6.91** | held, 597 / 0 | down_held, 7000 → 4000 | 7000→4000 ok in_place True 1123 ms held 205 keyframe | 180 |
| 5 set-up (not counted) | 14:30:07 | script | 0.02 | 0.13: 9 ms; reaimed | 0.17 (first packet at the sink) | 0.14 | n/a (null sink) | — | — | — | — | **1.25** | held, 98 / 0 | up_after_resume, 4000 → 5000 | 4000→5000 ok in_place True 990 ms | 166 |
| 5, the refused pause | 14:30:23 | emulator | 0.04 | —: None ms; None | — | — | — | — | — | — | — | **cast_failed 1.40** | None, None / None | — | — | None |

## Before
- **The build: the WORKING tree, as the prompt asked** (queue DB's, DC's, DD's and DE's uncommitted app changes in it; not a clean worktree of HEAD).
  - The overlay library `8e45a2be…` = `AAR_PIN`.
  - x86_64 test build `e7cc1dbf+dirty` / **428**, `cbcae81d…`, 19,753,062 bytes, `lib/x86_64` only, in `PrivyHub/app/build/switch_3s_proof_6_e7cc1dbf_dirty/` (git-ignored). Its dex carries queue DE's strings (`decoder rebuild resets=`, `switch bar from the handed notice`, `stream not_owner: the notice read first`, `debug.privyhub.one_rebuild`, `debug.privyhub.hand_notice`, `debug.privyhub.not_owner_notice`).
  - Installed on the emulator and read back `cbcae81d…`. No property set (`debug.privyhub.*` none: every switch, stall, close, look, rebuild and notice rule on).
- **Slots:** 209 lines hashed (slots 1-3 of every game, their pictures, every states file, the index, the recovery index).
- **The pairing file:** `paired_devices.json` copied (`c6e0c10d…`, the same as proofs 3-5's copy).
- **Counts:** none moved (no "keep all").

## Set-up
- **The emulator:** headless, its own adb server and serial; its network on throughout; never rooted (`shell`). On at 14:08Z; its clock 0.097 s behind the hub's (five reads; the frames use +0.098). Its log kept with `logcat` to scratch from boot to power-off, never interrupted.
- **"Proof script"** paired under the test pairing: a signed setup with its media host declared, a null sink on its four ports, polling with `sw=1` as a handheld every 0.25 s; it writes its own send time before every `native-stream-start`. **"Proof cast-only"** paired the same way, its own null sink, polling as a TV on its menu **without `sw=1`** every 0.25 s. Both setups signed again after the last restart.
- **The emulator's app** kept its pairing "PrivyHub emulator test" (handheld); one REFRESH after the install.
- **The game:** the same SNES game as proofs 2-5, started on the emulator with Launch on Companion → Start Fresh at 14:10:35Z and again at 14:18:13Z (after the other game); both showed a moving picture.
- **Screenshots:** only from the emulator's own `screencap` loop on the device, around each bar try, the taps, the start checks, the RESUMEs and before each fresh start. No hub-side screenshot loop. None during step 4's twenty switches.

## THE END (the message did not say "keep all")
- **Out (14:31:43.028Z).** Nobody playing (read just before). `switch-3s-proof.conf` moved to `~/privyhub_dropins_off/switch-3s-proof.conf.2026-12-06`; daemon-reload; **one** restart. After: **27** lines with the same names as before, 27 drop-ins, no proof drop-in; `cast.switch` = `{v: 1, fail_fast: 1}`; the journal since: no error.
- **B372 stays:** after that restart, the cast-only device's setup signed again and its poller started again first, then `cast-targets?all=1` listed it with `switch: 0` (14:31:52Z).
- **Ready at the user's word** (each its own check met in this run; none kept):
  - `PRIVYHUB_SWITCH_INFLIGHT`: **met.** The bar from the menu 0.17-0.20 s, from inside the stream 0.28-0.42 s (on the menu's first frame 4/4), after a take-over 0.63-0.67 s, all ≤ 1.0 s; the tap answered "It's moving to Proof script." every time, never a stream screen.
  - `PRIVYHUB_SWITCH_SAVE_ASIDE`: **met** (told 0.02-0.06 s in all twenty, never resumed before `switch_kept`); it keeps only with INFLIGHT. **Before it is kept, see the recovery save above:** each switch's kept save replaces the one recovery save of any game.
  - `PRIVYHUB_SWITCH_ONE_CALL`: **met** (one `move_joined`, `pads=reaimed`, no launch call in all twenty); it keeps only with INFLIGHT.
  - `PRIVYHUB_SWITCH_WARM`: part one's parts **met** (`warm=true` on every warm pair, no `warm_floor ok=false`); its last part is part two's, so it is not kept in part one whatever the words; it keeps only with SAVE_ASIDE.
- **No count moved** (27 → 27): no source file edited, no KNOWN_ISSUES insertion.

## The close
- **The test pairing removed:** `paired_devices.json` written back from the copy (in place); `cmp` equal; the scripted device's setup now refused (`unknown-device`).
- **Nothing left behind:** no listener (no `nc` on the emulator or the hub); the scripted devices' pollers and sinks and the owner watcher stopped; the runner continued after its 3-s stops.
- **The emulator** never rooted (`shell`); powered off (clean); its adb server stopped (its port not listening). The hub's other adb server untouched.
- **`e3_state --check`** (14:34Z): `ok` **true**, `apk` CONFIRMED, preflight `ok`, `game_active` not set, retroarch 0, encoder 0, PS1 files identical, the companion's MainPID serving 8765.
- **Rules kept:** no adb to a real device; nothing installed on one; no device APK built; no sudo, no nft; the Opal untouched; no second companion; no source file edited; nothing reverted, stashed, reset, checked out or committed.
- **The tree at the close:** HEAD `e7cc1dbf`; the same 40 `git status --short` entries as at the start plus this record (41). **`sha256(git diff HEAD)` differs from the start's, and not by this run:** `_cowork_prompt.txt` (the user's prompt file) was rewritten at 14:11:27Z, during the run, with the user's next prompt; every other changed tracked file is older than the run (its newest, `SESSION_B_STATUS.txt`, 06:08Z). The 23 untracked files' hashes are the same as at the start. **This run added or changed in the tree only this record** (`?? docs/memory/evidence/SWITCH_3S_PROOF_6_2026-12-06.md`).
- **Whose files, for the commit:** queue DB's, DC's, DD's and DE's files are as their records list them (`B365_…`, `B372_…`, `B378_…`, `B383_…`, with their `QUEUE_2026-12-05DC/DD/DE.md`, `SESSION_B_DONE_2026-12-05DB/DC/DD/DE.md`, tests and the app's changes); `SWITCH_3S_PROOF_2_…` to `_5_…` are session A's earlier runs and this record its sixth; `_cowork_prompt.txt` and `_cowork_prompt_b.txt` are the user's prompt files.
- **Left outside the tree, not deleted:** the scratch folder `~/s3p6_scratch` (the scripts, the test pairing's dead keys and tokens, the emulator's log, the frames, which show a title, the tables' inputs and `table5.json`, `asks.json`, the suite, build and JVM logs, the tree records); the build folder above (ignored); proof 5's `~/s3p5_scratch`.

## What I would change (for session B)
1. **The early second ask (B379 with B385):** after the first ask's rebuild, the join's 100-ms look reads the new decoder's `output_age_ms=-1` (no frame yet) as quiet and asks again 0.34-0.75 s later, while the rebuild is still inside its 300-ms wait. The join's last ask is spent early, the picture comes back later (median 1.00 s after the ask, was 0.55-0.83 s) and more stalls fall back to a fresh start (5 of 16, was 3 of 14). Let the look treat a rebuilt decoder with no frame as "not yet" until its first frame or its 300 ms, and only then judge a second ask.
2. **The fall-back's 1.0 s:** twice the 2.5-s fall-back ran 0.47 s and 0.99 s after the join's second ask. Hold the fall-back until 1.0 s after the last ask, as B379 says.
3. **`Released by resource manager` (5, was 6):** the release wait and the spacing work on the app's side (one codec alive, never three in 0.1 s), but the emulator's media server still reclaims the old codec at the next configure. On a real device, read part two's lines; if it shows there, try a flush of the same codec on an ask instead of a new one.
4. **The recovery save (SAVE_ASIDE):** a switch's kept save goes through the hub's one recovery index and is discarded at the move's done, so a switch removes any recovery save already there, of any game. Here it removed the user's own (a PS2 game's, from 06:54Z; its files are still on disk). Keep a switch's kept save apart (its own index or file), or leave another game's recovery save in place.
5. **The task:** write the recovery index down before the run (present or absent, and whose) and say what a switch will do to it; and say that the refused pause's tap must be a direct one (a tap that reads the screen first takes about 2 s and lands after the 3-s stop has mostly passed).
6. **The RESUME after a give-back** is still 3.8-4.0 s on the hub (B386's live old stream); B386 (a) or (c) would show or shorten it.
