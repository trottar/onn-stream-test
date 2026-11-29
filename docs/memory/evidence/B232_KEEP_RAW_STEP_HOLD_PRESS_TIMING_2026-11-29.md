---
memory_schema: 1
as_of: 2026-11-29
status: EVIDENCE — queue BW (B232-B234), session B, software only. Read line 19:45:17Z, limit 22:45:17Z. Nothing adopted; nothing committed; nothing installed; no unit restarted.
---

# B232-B234 — the raw rows kept; no step up while starved (a flag); a press timed end to end (flags; the APK built)

1. **Kept now:** all 346 play sessions' raw rows (185,846 rows; heartbeat, frame sizes, host, recovery and ladder rows for every one; pad ids, game paths and device names dropped). 0 are summary only. They take 10.1 MB in `logs/session_review/raw/`. From now on your daily catch-up adds each new play session, never twice, and never removes one.
2. **The replay (play sessions, never a gate):** the flag-absent run replays 169 steps up (the hub really took 167; 131 matched within 6 s). With the flag on, 75 are blocked, in 33 sessions: 65 delayed (median 20 s, max 500 s) and 10 never taken. In all, 1.4 h is spent a rung lower.
3. **2026-11-26 07:10Z:** 4000 → 5000 as today. 5500 comes 53 s later, at 07:19:09. Then it holds at 5500 to the end: 6000 and 7000 are never taken, 827 s at a lower rung.
4. **What the replay cannot tell:** what the onn would have done at the lower rung. Its starved windows are rebuilt from the client's slow events, so they are a lower bound (11-26: 28 of 137 windows, against 36 in the hub's record).
5. **The APK is built, not installed:** sha256 `124a954c025c7d119ee9983decacd1ce27e7afb8c0030b35b9caad8ff9487465` (9,867,871 bytes; a copy in `~/b226_scratch/app-debug_bw_124a954c.apk`).
6. **`PRIVYHUB_STEP_HOLD_STARVED`** (B233), on: `printf '[Service]\nEnvironment=PRIVYHUB_STEP_HOLD_STARVED=1\n' > ~/.config/systemd/user/privyhub-companion.service.d/step-hold.conf && systemctl --user daemon-reload` (live at the companion's next restart).
7. **`PRIVYHUB_PRESS_TIMING`** (B234, the hub), on: `printf '[Service]\nEnvironment=PRIVYHUB_PRESS_TIMING=1\n' > ~/.config/systemd/user/privyhub-companion.service.d/press-timing.conf && systemctl --user daemon-reload` (live at the next restart).
8. **`debug.privyhub.press_timing`** (B234, the app; session A, after the install, on your go): `adb shell setprop debug.privyhub.press_timing 1` (a reboot clears it).
9. **Not done:** nothing of the queue. Not measured: a live press, which needs the install and both switches. A client-side mutation run was not made (the hub's and B232 / B233's were).
10. Every number below names its file and field.

## B232 — the raw rows of every play session

`tools/session_review.py` `keep_raw` runs inside `catchup`, after `ingest` and `review`:
- **What it copies:** every play session (B226's rule) in the table that has no copy yet. It takes the rows of the five logs from every copy the hub keeps, i.e. the live file, the `stream_log_archive` rotations, the keeper's day chunks and the two scratch copies. Each row is kept once per (source, time, sequence / event). The sources are `native_stream_heartbeat.log`, `native_frame_sizes.jsonl`, `host_resource_samples.jsonl`, `native_stream_recovery.log` and `adaptive_bitrate_shadow.jsonl`, each over the session's span (−1 s / +2 s).
- **Where:** each session's rows go to `logs/session_review/raw/<id>.jsonl.gz` as `{"src", "t", "row"}` lines. The file is written to `<id>.jsonl.gz.tmp`, then renamed into place.
- **The index:** one line per session in `raw/index.jsonl`, with its status, row counts by source and bytes.
- **Scrubbed** (`scrub`): the keys `pad`, `pads`, `state_file`, `keys`, `devices`, `device_args`, `title`, `serial`, `mac`, `ssid`, `address`, `ip`, `endpoint`, `capture_description`, and any key naming a file or path (except `path_class`), at every depth; any string holding `/` or `\`. Slot labels (`P1`) stay; pad ids go. The checks:
  - none of the 7 pad ids in the keeper's heartbeat copies is in any raw copy;
  - 0 path separators in the 128 MB decompressed;
  - the redactor (`h2_prep_redact.py --check`) OK over all of it.
- **Never twice, never removed:** a session with a copy or an index line is skipped. A session with no row anywhere is indexed "summary only", which is not an error and is not retried. The tool has no remove call for `raw/`. Running `catchup` again on the real record gave "catchup: 0 added, 0 skipped as not play; raw: 346 play sessions with raw rows (0 new), 0 summary only, 10.1 MB in logs/session_review/raw".
- **Safe at any moment:** like `catchup`, nothing runs in 03:45-05:30Z or while a session is live, at nice 19 and idle I/O. Files are read in batches of 25 sessions, each only if its first/last row time overlaps the batch, so memory stays small.
- **The backfill, run once now** (19:49:51Z, nothing live; heartbeat log last written 09:22Z): 346 new copies in 15.9 s. Every one has all five sources (`raw/index.jsonl` `rows`). The keeper drops 2026-11-03 on 12-03; every play session from 11-03 is now copied.
- **The catch-up's last line** is now "catchup: N added, M skipped as not play; raw: X play sessions with raw rows (Y new), Z summary only, W MB in logs/session_review/raw". BV's two catch-up tests were changed to read its start (the only change to them).

## B233 — no step up while a starved window lies in the last 180 s (`PRIVYHUB_STEP_HOLD_STARVED`, absent)

**The rule** is in `companion/step_hold.py` and five guarded lines in `companion/adaptive_bitrate_live.py`. Each line runs only when `STEP_HOLD is not None`; with the flag absent the module is never imported. The lines:
- the import;
- in `observe()`, the report's `decoder.stale_output_drops_delta` is put beside the sample, as a copy; no row writes that key;
- in `reset()`, the window state is cleared;
- in `feed()`, every fresh, distinct report goes into its 5-report window;
- in `_decide()`, after the hold-down check, a step up is refused with reason `starved_recent` while a starved window ended within 180 s (`starved_window_ms_ago`, `starved_windows_session` and `hold_ms` on the refusal row).

**The starved window is `wan_telemetry`'s:** the same constants are imported (5 reports, 2 s, 20 stale a minute), and a test checks it equals `classify_window` on 500 random windows. One difference in the report set: a report dropped while a rung change is in flight never reaches the policy, so it isn't counted here.

**Nothing else changes:** the increase window, step sizes, hold-downs, the step-down rules, R2.1 (still off) and the rung entry are untouched. A correction to my BV record: the live step up is **85 clean of the last 90 reports (fps ≥ 57, queue ≤ 1, gap ≤ 150)** (`adaptive_bitrate_live.py:197-201`), not the shadow's 90 in a row at fps ≥ 59 that BV quoted.

**Tests** (`tests/b233_step_hold/`, 8, OK in three runs):
- **flag absent:**
  - `step_hold` is never imported;
  - on three recorded sessions (`recorded_samples.json.gz`: every ladder sample of 20261126T071059Z-ps2, 20261114T185801Z-ps2 and 20261120T073219Z-ps2, numbers only) every event, state, reason, level and window count is HEAD's, report for report, with and without the stale key in the sample;
  - `LiveController.observe` writes HEAD's rows field for field (times aside) over 400 reports.
- **flag on:**
  - a clean session climbs exactly as today;
  - a session without stale data is unchanged;
  - a made-up starved window blocks the next step up until 180 s after the window's end, and the step is then taken at the first report past it;
  - a step down is never blocked;
  - the window test equals wan_telemetry's.
- **Mutations:** the block removed, and the module imported without the flag, are both caught (run on a scratch copy, HEAD read from the repo). The old suites that cover the file all passed once: `tests/` remote_umbrella, start_rung, step_in_place, lan_loss_rule, lan_loss_rule_bidir, wan_adaptation, remote_cap, remote_ladder and diag_read, plus `tools/test_adaptive_bitrate_live.py`.

**The replay** (`tools/step_hold_replay.py`, read-only; reported, never a gate):
- **The samples:** every play session with a raw copy. Its kept `sample` rows (every report the live policy saw, `dropped_actuating` skipped) go through the real `LivePolicy`, loaded with the flag absent and with it on. The ladder is the live one: remote 4000-7000 from the keeper's start rung, home 5000-7000 from 7000. Guards are all true, the clock is the report's elapsed, and each requested step is applied at once.
- **Stale drops per report:** the client report's slow events with `rx_to_decode_ms` > 60, which is the same test as the stale rule, summed between samples. Reports before the last decoder rebuild are "not known".
- **Results:**
  - flag absent: 169 steps up, against 167 recorded; 131 at the recorded time (±6 s) and rung;
  - flag on: 159 steps up; 75 blocked at their report (65 delayed, median 20 s, max 500 s; 10 never taken before the session ended);
  - 4,952 s (1.4 h) at a lower rung across 33 sessions;
  - stale drops known on a median 100 % of reports (11-26: 79 %).

| session | pads | path | steps up (flag absent) | blocked | seconds a rung lower | starved windows | stale known |
|---|---|---|---|---|---|---|---|
| 20261112T235224Z-ps2 | 1 | remote-direct | 4 | 4 | 105 | 2 | 100% |
| 20261113T032549Z-ps2 | 1 | remote-direct | 2 | 2 | 20 | 1 | 100% |
| 20261113T034009Z-ps2 | 1 | remote-direct | 3 | 3 | 30 | 1 | 100% |
| 20261113T035330Z-ps2 | 1 | remote-direct | 1 | 1 | 10 | 1 | 100% |
| 20261113T035658Z-ps2 | 1 | remote-direct | 1 | 1 | 10 | 2 | 100% |
| 20261113T040257Z-ps2 | 1 | remote-direct | 1 | 1 | 10 | 1 | 100% |
| 20261113T041115Z-ps2 | 1 | remote-direct | 1 | 1 | 10 | 1 | 100% |
| 20261113T041551Z-ps2 | 1 | remote-direct | 3 | 3 | 60 | 2 | 100% |
| 20261113T043936Z-ps2 | 1 | remote-direct | 2 | 2 | 20 | 1 | 100% |
| 20261113T044616Z-ps2 | 1 | remote-direct | 2 | 2 | 20 | 1 | 100% |
| 20261113T145125Z-ps2 | 1 | remote-direct | 4 | 4 | 81 | 3 | 100% |
| 20261113T151111Z-ps2 | 1 | remote-direct | 4 | 4 | 513 | 3 | 100% |
| 20261113T161948Z-ps2 | 1 | remote-direct | 1 | 1 | 10 | 1 | 100% |
| 20261113T162528Z-ps2 | 1 | remote-direct | 2 | 2 | 20 | 1 | 100% |
| 20261113T173115Z-n64 | 2 | remote-direct | 4 | 4 | 40 | 2 | 100% |
| 20261113T175301Z-ps2 | 2 | remote-direct | 4 | 4 | 507 | 2 | 100% |
| 20261113T180822Z-ps2 | 1 | remote-direct | 4 | 4 | 40 | 1 | 100% |
| 20261113T182533Z-ps2 | 1 | remote-direct | 1 | 1 | 10 | 1 | 100% |
| 20261113T183211Z-ps2 | 2 | remote-direct | 4 | 3 | 507 | 2 | 91% |
| 20261113T222113Z-ps2 | 2 | remote-direct | 3 | 3 | 476 | 4 | 100% |
| 20261113T223520Z-ps1 | 4 | remote-direct | 2 | 2 | 32 | 2 | 100% |
| 20261113T224220Z-ps2 | 2 | remote-direct | 1 | 1 | 22 | 2 | 100% |
| 20261113T225401Z-ps2 | 1 | remote-direct | 1 | 1 | 177 | 2 | 100% |
| 20261114T184234Z-ps2 | 2 | remote-direct | 3 | 3 | 270 | 2 | 100% |
| 20261114T185801Z-ps2 | 2 | remote-direct | 4 | 4 | 619 | 14 | 100% |
| 20261114T192735Z-ps2 | 2 | remote-direct | 1 | 1 | 10 | 1 | 100% |
| 20261114T193142Z-ps2 | 2 | remote-direct | 4 | 4 | 238 | 2 | 100% |
| 20261120T075537Z-ps2 | 1 | remote-direct | 3 | 2 | 102 | 1 | 100% |
| 20261120T161549Z-ps2 | 1 | remote-relayed | 1 | 1 | 24 | 0 | 100% |
| 20261120T171129Z-ps2 | 1 | remote-direct | 1 | 1 | 8 | 1 | 100% |
| 20261120T235809Z-ps2 | 1 | remote-relayed | 2 | 1 | 75 | 1 | 100% |
| 20261123T210905Z-ps2 | 1 | remote-direct | 3 | 1 | 46 | 1 | 100% |
| 20261126T071059Z-ps2 | 4 | remote-direct | 4 | 3 | 827 | 28 | 79% |


**20261126T071059Z-ps2, step by step:**
- recorded: 07:14:11 4000→5000; 07:18:16 5000→5500; 07:21:24 5500→6000; 07:24:38 6000→7000;
- the flag absent replays them at 07:14:03, 07:18:16, 07:21:24 and 07:24:38;
- the flag on: 07:14:03 4000→5000; 07:19:09 5000→5500, and nothing after. The refusals run 07:18:16-07:19:07 (a window 129 s before, at the surface return), then 07:23:33-07:23:50, 07:24:38-07:25:00, 07:28:45-07:29:37, 07:30:08-07:31:21 and 07:32:41-07:32:56;
- 28 of 137 windows rebuilt as starved, 827 s at a lower rung.

**20261114T185801Z-ps2:** recorded 19:01:04 / 19:04:12 / 19:07:19 / 19:10:59. With the flag on: 19:01:10, 19:04:18, **19:08:54** (+95 s) and **19:19:19** (+500 s); 619 s lower.

**What the replay cannot tell:**
- **What the onn would have done at the lower rung.** The samples after a blocked step are the ones recorded at the higher rung, so whether its decoder would have kept up (fewer starved windows, so earlier climbs) or not is not known.
- **The starved windows are a lower bound.** The slow events are kept for the last decoder only, and 296 of the 11-26 PS2 report's 372 stale drops are in them.
- **The ±6 s mismatches.** 38 of the 169 replayed steps miss the recorded time: the guards (pauses) and the hub's clock are not in the replay.

## B234 — a press timed end to end (`PRIVYHUB_PRESS_TIMING` on the hub, `debug.privyhub.press_timing` on the app; both absent)

**The wire.** Both directions are little-endian, and every byte not named here is today's.
- **The stamp, app → hub, inside today's 36-byte `PHI1` packet,** in two fields the hub has always unpacked and never read (`_flags`, `_client_time_us`, `companion/native_session_io.py:2761-2763`):
  - `flags` = 0x8000 | the input sequence (15 bits; one more per batch of new input events between two sends);
  - the u64 time = the newest input event's monotonic time in µs (Android's event time: `uptimeMillis` and `System.nanoTime` are both CLOCK_MONOTONIC).
  - The length stays 36. A hub's parser drops any other length (`:2752`), which is why the stamp could not be an extension.
- **The frame tag "PHF1", hub → app,** 56 bytes, from the controller socket to the stamped packets' source:
  - `<4sBBHIHHqqqqq>`: magic, version 1, kind 0, reserved 0, the RTP timestamp, the newest stamped sequence applied before the frame's capture, flags (bit 0: the capture is known; bit 1: bounded by the forward time instead), then the hub's monotonic µs of the sequence's receipt, its apply (uinput written), the capture, the forward (the frame's first packet into the relay's send) and the tag's send.
  - Sent only after a stamped packet has arrived, and only when the newest covered sequence changes.

**The hub** (`companion/press_timing.py`; guarded hooks in `companion/native_session_io.py` and `companion/native_fec_relay.py`, each `if _press_timing is not None`, never imported without the flag):
- The receive loop records each new sequence's receipt and, after `_apply_report`, its apply.
- The relay, at each frame's first packet, finds the newest sequence applied before the frame's capture and sends the tag.
- **The capture time:** ffmpeg prints the x11grab input's first timestamp as wall-clock seconds (`Duration: N/A, start: 1795943198.194445` in `logs/games/native_video_alpha.log`). The capture is that start plus the frame's RTP distance from the run's first frame at 90 kHz, converted to monotonic time. Only 9+-digit starts count, because ffmpeg also prints `start: 0.000000` for outputs.
- **A new run** (an SSRC change or a timestamp jump) re-anchors on the next new `start:` line. Until it appears, or when a new start appears without a jump (an in-place step spliced onto the old timestamps), the capture is "not known": the tag bounds by the forward time and says so.
- **Logged:** one row per tagged frame in `logs/games/press_timing.jsonl` (the sequence, receipt → apply, apply → capture, capture → forward, apply → forward), plus counters in `status()`. That is "per encoded frame" only for frames that cover a new input: a row for every frame would be 60 a second with nothing new in them.

**The app** (`PrivyHub/app/src/main/java/streaming/PressTiming.kt`):
- **The hooks**, all null today:
  - `NativeControllerSender.pressTiming`: the key / motion handlers note the event, and the send loop stamps;
  - a tag reader on the sender's own connected socket (only the hub's address and port reach it);
  - `RtpH264Receiver.onAccessUnitRtp` (the AU's RTP timestamp beside its receive time);
  - `AvcLowLatencyDecoder.onRendered` (after the render release, on both decoder builds).
- **The session report** gains a `press_timing` object only when the property is on:
  - `presses`, `press_to_shown_p50_ms` / `p95_ms`;
  - `stage_p50_ms`: send_wait, uplink, hub_apply, apply_to_capture, capture_to_forward, apply_to_forward, downlink, rx_to_shown, offset;
  - `control_round_trip_ms`, counters.
- **A press** is a button or d-pad going down. Press → shown is measured on the client's clock alone: the event to the decoder's release of the first frame whose tag covers it.
- **The stages** need the clock offset: client = hub + off, with off = ((rx − fwd) − (recv − send)) / 2, NTP-style, assumed symmetric. The control echo's round trip (the 2-s client-health POST) is recorded beside every figure as its bound (± half). The stages sum to press → shown exactly (a test).

**Table:** `tools/session_review.py` reads `press_timing` when present into `press_to_shown_p50_ms`, `press_to_shown_p95_ms`, `press_presses`, `press_control_round_trip_ms` and `press_<stage>_p50_ms`. They are empty when absent (a test). Rows already in the table stay as they are.

**The four pairings** (`tests/b234_press_timing/test_press_timing_hub.py`, on the real receive loop over loopback, HEAD's bridge from git and this one):
- **old app + old hub**, **old app + new hub (flag on)**, **new app + old hub** and **new app + new hub (flag off)**: every packet is applied as HEAD applies an unstamped one, 0 bad, and nothing is sent back to the app;
- **new app + new hub (flag on):** the same, plus one tag carrying the newest stamped sequence applied.
- On the app (`B234PressTimingTest`, JVM, real sends over loopback): with the property absent every packet is 36 bytes, flags 0, the time the send time; on, the stamp is in those two fields, still 36 bytes, and a tag sent to the packets' source is read.

**Tests:**
- hub: 13, OK in three runs (absent import, the pairings, the tag layout, the capture anchor and its re-anchor, bounded by forward, the hooks guarded, the table). The stamp check removed: caught.
- app: 5 (`app/src/test/java/streaming/B234PressTimingTest.kt`), OK in three runs (`--rerun`). Every JVM suite once: 394 tests, 57 suites, 0 failures.
- The old Python suites that cover `native_session_io.py` / `native_fec_relay.py`, once, all OK: audio_codec, b108_party_launch, b110_party_minigame, b114_party_minigame_hang, b141_party_select_held, b143_party_audio_switch, b151_party_select_leaves, b153_party_switch_length, b72_small_readings, gamecube_session, impairment, input_hold, input_hold_rewind (2 of its own skips), keyframe_request, pad_slots_changes, ps2_session, restart_fast_unlock_relay, stall_signal, step_in_place and lan_loss_rule_bidir.

**The APK:** `cd PrivyHub && sh ./gradlew :app:assembleDebug --offline --no-daemon` (12 s) gives `app/build/outputs/apk/debug/app-debug.apk`, sha256 `124a954c025c7d119ee9983decacd1ce27e7afb8c0030b35b9caad8ff9487465`, **not installed**. The build output it replaced (sha256 `0a631e79…`, 11-20) is kept at `~/b226_scratch/app-debug_before_bw.apk`.

**What the stamp cannot see, and a calibration:**
- **The pad's radio:** Bluetooth to the onn, before Android timestamps the event.
- **The TV:** after the decoder's release: the vsync, up to 16.7 ms, then the TV's processing.
- **The game's own response frames:** it times "the press reached a captured frame on the screen", not "the picture changed". A game that answers two frames later adds 33 ms nobody sees.
- **The capture time** is anchored on ffmpeg's printed start and nominal 60 fps timestamps: after an in-place step it is "not known" until the next new run.
- **A once-per-system calibration** would add the game's frames: a menu where one press changes the screen, the hub diffing consecutive captures for the first changed frame after the apply. It runs once per system (and per title where it matters) and is kept as a constant to add per system.

## Rules kept, files, checks

- Checked first: only `privyhub-companion` and `privyhub-diag` active, plus your `privyhub-session-review.timer` (enabled, waiting, next 11-30 16:37Z; read with `systemctl --user is-enabled` / `list-timers`); `git status --short` clean; queue BV committed (`4a4fe018`).
- No config, flag or unit of the live hub changed; no unit restarted (the companion runs its old code until its next restart: every change here is behind an absent flag anyway). No title, stream or adb; nothing installed; no sudo, no nft; the Opal not touched.
- **Nothing of the hub's deleted.** One `rm -rf` over my own just-created, empty scratch folder `~/b226_scratch/mut_bw/tests/*` removed nothing.
- **Left behind and disclosed:**
  - scratch under `~/b226_scratch/`: `mut_bw/`, `mut_b233/` and `mut_b234/` (the mutation copies), `rawcheck/all_raw.jsonl` (the 128 MB decompressed check), `replay.md`, `jvm_all.txt`, both APK copies;
  - 57 temp folders that the old suites (`g8_s2_*`, `b28_*`, `b36_read_*`, `g5_s3_*` …) left in `~/b226_scratch/tmp/`; not mine, not removed.
- **New:**
  - `companion/step_hold.py`, `companion/press_timing.py`, `tools/step_hold_replay.py`, `PrivyHub/app/src/main/java/streaming/PressTiming.kt`;
  - tests `tests/b232_keep_raw/`, `tests/b233_step_hold/` (with its numbers-only fixture), `tests/b234_press_timing/`, `app/src/test/java/streaming/B234PressTimingTest.kt`.
- **Changed:** `tools/session_review.py` (B232, the table's press fields), `companion/adaptive_bitrate_live.py`, `companion/native_session_io.py`, `companion/native_fec_relay.py`, `NativeControllerSender.kt`, `RtpH264Receiver.kt`, `AvcLowLatencyDecoder.kt`, `NativeStreamActivity.kt`, and `tests/b226_session_review/test_session_review.py` (two last-line assertions).
- A note, not checked further: BV's B229 table called the loss guard "off (`loss_guard_mode` null)"; `LossGuard.kt` says B27 made it on unless `0`. The 11-26 report's null key was not run down here.
- The redact check over every new and changed file: `logs/b232_git_status.txt`.
