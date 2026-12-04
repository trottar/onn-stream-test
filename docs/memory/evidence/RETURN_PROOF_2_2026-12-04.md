---
memory_schema: 1
as_of: 2026-12-04
status: EVIDENCE — session A, RETURN_PROOF_2_TASK §0-§3 (read line about 02:34Z). STOPPED at the eleventh return (a step did not go as written); the hub's half switched off again; §4 not run. Nothing adopted; nothing committed
---

TWENTY RETURNS, THE HUB'S HALF ON, B323'S BUILD: not finished — eleven returns, then the proof stopped: 8 by themselves, 2 by one RESUME, none black, and on the eleventh (across the handover, cycle 3) the code, one RESUME, then the code again ("no picture in 15000 ms") with no second RESUME tried, because the driver the task names for that kind (`cq_home_live.py`) taps RESUME once only and then stops.

1. **What was run:** steady 4 by themselves; during a stall 3 by themselves + 1 by one RESUME; across the handover 1 by itself, 1 by one RESUME, then **code → RESUME → code again**, and the run stopped (cycle 4 not run). "Just after a return" and "twice in ten seconds" not run. 11 of 20.
2. **Why it stopped:** the task names `cq_home_live.py` for the kinds other than "twice"; it taps one RESUME and, if that does not bring a picture, stops the run ("a return neither picked up nor resumed") and ends the game Don't Save. The pass allows a second RESUME (B323's software decoder), which only `cr2_twice.py` taps. So the eleventh return is neither a pass nor a seen frozen picture under the task's own pass, and the four-per-kind count could not be met as written. By the prompt's rule (a step not as written: stop, take the way back, say why) I did not re-run it with another driver. **For Cowork:** which driver for the four non-"twice" kinds — `cq_home_live.py` (one RESUME) or `cr2_twice.py <kind>` (it has all five kinds and taps the second RESUME)?
3. **The eleventh return in detail (times Z):** after the return's own wake and `resumed` (02:45:36.1), a new pause, `stall_handover_v2` 02:45:41.9, `encoder_restart` attempt 3 at 02:45:43.4 (no restart error), then the code ("Could not bring the game back", RESUME and OK shown). RESUME: the app's log "clean start after the code: waited 0 ms" (02:45:58.5), "no picture yet, keyframe asked" (02:46:00.0), "no picture in 15000 ms, code=resume_no_picture" (02:46:13.6). **No `session_started` row after that RESUME** (the RESUMEs that worked had one: 02:42:44.2, 02:45:00.9) — the same shape as 12-03's frozen twentieth. The software decoder was not reached (it is built only on a second RESUME).
4. **Starts that stuck:** none (every run's first start showed a picture).

## The twenty (eleven run) — the driver's read: "back" = heartbeat frames advanced by 30 after the return
| # | kind | run start | away | how it came back | codes / RESUMEs |
|---|---|---|---|---|---|
| 1 | steady | 02:37:18 | 5.2 s | by itself, 3.1 s | — |
| 2 | steady | | 5.2 s | by itself, 4.2 s | — |
| 3 | steady | | 5.2 s | by itself, 3.1 s | — |
| 4 | steady | | 5.2 s | by itself, 3.1 s | — |
| 5 | stall | 02:39:58 | 3.2 s | by itself, 5.2 s | — |
| 6 | stall | | 3.2 s | by itself, 3.1 s | — |
| 7 | stall | | 3.2 s | by itself, 3.1 s | — |
| 8 | stall | | 3.2 s | by one RESUME, picture 3.1 s after | 1 code, 1 RESUME |
| 9 | handover | 02:43:06 | 7.7 s | by one RESUME, picture 3.1 s after | 1 code, 1 RESUME |
| 10 | handover | | 7.7 s | by itself, 3.1 s | — |
| 11 | handover | | 7.7 s | **code again after one RESUME; no second RESUME tried; run stopped** | 2 codes, 1 RESUME |
| 12-20 | handover c4, just after a return ×4, twice in ten seconds ×4 | — | — | not run | — |

Every run ended END → Don't Save (`game_ended` true): steady 02:39:58, stall 02:43:06, handover 02:46:29. Driver
results: `~/privyhub_toolchains/tmp/rp2/<kind>_1.json`.

## The hub's `return_keyframe` rows (02:38-02:46Z)
- 17 rows: wake `heartbeat` 13, `request` 1, `retry` 3 (attempts 2-4); method `restart` every time; restart error none.
- wake→restart on a first try 16-216 ms; the retries 3,301, 6,736 and 9,939 ms (stall cycle 4, 02:42:18-02:42:28, then `stall_handover_v2` and `encoder_restart` attempt 9; RESUME → `session_started` 02:42:44.2 → picture).
- Handover cycle 1 (Home 02:44:25.5): `stall_handover_v2` 02:44:30.6 while away; on the return the heartbeat wake 02:44:33.9 (216 ms) and `resumed` 02:44:34.2; **0.4 s later a new `desync_pause`** (02:44:34.6), a second `stall_handover_v2` 02:44:39.6 and `encoder_restart` attempt 2 → the code; RESUME → `session_started` 02:45:00.9 → picture.
- Handover cycle 2 (Home 02:45:08.6): `stall_handover_v2` while away, heartbeat wake (146 ms), `resumed`, back by itself.
- Handover cycle 3, the eleventh (Home 02:45:27.3): the same shape as cycle 1 — `stall_handover_v2` 02:45:32.4, heartbeat wake 02:45:35.6 (167 ms), `resumed` 02:45:36.1, **a new `desync_pause` 0.6 s later** (02:45:36.7), `stall_handover_v2` 02:45:41.9, `encoder_restart` attempt 3 02:45:43.4 → the code. Both handover codes came after a pause that began within a second of the resume.

## The settings
- Before: 21 `PRIVYHUB_*` lines (read 02:35Z); the companion up since 23:25:29Z (12-03); only `privyhub-companion`, `privyhub-diag` and `privyhub-session-review.timer` active; nobody playing.
- On: `return-keyframe.conf` (`[Service]` + `Environment=PRIVYHUB_RETURN_KEYFRAME=1`), daemon-reload, one restart 02:36:26Z with nobody playing → **22**; `return_keyframe_config` 02:36:27.2Z: `ignored` false, retry 3,000 ms, 4 tries; no journal error.
- Off (the way back): the drop-in removed, daemon-reload, one restart 02:47:03Z with nobody playing → **21**, no `RETURN_KEYFRAME`, no journal error.

## The way back (written before any change, about 02:35Z)
- Remove `~/.config/systemd/user/privyhub-companion.service.d/return-keyframe.conf`; `systemctl --user daemon-reload`;
  with nobody playing (`active`, `paused` false), one `systemctl --user restart privyhub-companion`; the `PRIVYHUB_*`
  lines read back: **21**, no `PRIVYHUB_RETURN_KEYFRAME`, no journal error.
- The emulator: `overlay/emu.sh stop`; its own adb server (the `env.sh` port) killed by that port only.
- Taken 02:46:53-02:47:11Z: the emulator stopped, its adb server stopped, 21 lines.

## The build and the emulator
- Tests first: `B323CleanStartTest` 10, `B319ResumeGiveWayTest` 8, `B307ResumeWatchTest` 11 — OK.
- The test build from the committed tree (eb1e7513), x86_64 only (`lib/x86_64` alone); the library's hash checked against `AAR_PIN` first (match); **`bf5e48c85682a5cb859bd8eca787cafa38e12c2b2943ec58ba1767fe136ca32c`**, version 397, name `eb1e7513+dirty` (the dirt = this untracked record only), 19,218,340 bytes; installed only in the hub's emulator.
- The emulator: started 02:36:40Z after reading nobody playing; headless; its own adb server (port 5039) and serial in every command (`emu.sh`); no `debug.privyhub.*` property (0 read); session B's drivers read first and used unchanged (`cq_home_live.py` steady/stall/handover; `cr2_twice.py` not reached); off 02:46:57Z, its adb server stopped.
- No heartbeat from any other device class during the runs.

## Saves and rules
- No SAVE pressed; no slot 1-3 written. The hub's own stall save (slot 9, with its picture) and the game's battery file were rewritten by the emulator's game, as on 12-03 and every live-path run.
- No adb to the TV box or the tablet; nothing installed on either; no sudo, no nft; the Opal untouched.
- Scratch left: `~/privyhub_toolchains/tmp/rp2/` (the driver results and the sequencer) and `rp2_x86_64.apk` there.
- §4 (the sitting) not run. Nothing adopted; nothing committed by me.
