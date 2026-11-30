---
memory_schema: 1
as_of: 2026-11-30
status: EVIDENCE — queue CB (B246-B250), session B, software only. Read line 19:02:51Z, limit 21:32:51Z. Nothing adopted; nothing committed; nothing installed; no APK built; no unit restarted; no adb.
---

# B246-B250 — the onn's background load; the display mode; D's lost packets; the press's waits; the frame rate along the chain (2026-11-30)

1. **B246, built** (both flags absent = today: the module is not imported):
   - **`PRIVYHUB_ONN_SAMPLER=1`:** while a session from the onn is live, one adb call every 15 s reads the CPU by process (the app apart), memory available, low-memory kills, network (the onn's total; by app only where its kernel gives it), thermal, and the app's own socket drops. The rows go to a log the keeper keeps.
   - The table gains the other apps' CPU, memory, kills, network, the three largest others by kind, and the socket drops.
   - **`PRIVYHUB_ONN_QUIET=1`:** at a session's start, force-stops a git-ignored local list, behind a tested never-touch rule. Nothing is uninstalled or disabled.
   - `handoffs/ONN_BACKGROUND_TASK.md` is written, not run.
2. **B247, built** (the next app build): every report and heartbeat carries the display's active mode and whether it changed; the hub keeps it; the table reads it.
   - **Correction to Cowork:** the refresh rate per session was already recorded (B243's `shown_pace.refresh_hz`): 60 Hz at 18:48 and 18:52Z, 59.94 Hz in every other session. The resolution was not.
3. **B248, shown: D did not lose more packets in play.** In D's two heavy sessions, 99 % of the loss fell in the stream's first 15 s: 2,253 of 2,267 (07:33Z) and 1,277 of 1,294 (17:23Z).
   - The report counts most of it as lost in resyncs (1,902; 1,238), during the paused player countdown after the save load. That pause took 19 s on D, against 8 s on the pinned build's 07:43Z session.
   - After those 15 s, D lost 3.1 and 2.3 a minute, like C (3.3).
   - Why the stream resyncs in that paused start: not known.
4. **On the air or in the app: not known.** No counter of the app's socket drops existed; the sampler now reads them (`/proc/net/udp`).
   - The link: −68 dBm and 117 Mbps receive rate at the median, with dips to 58 and 29 Mbps.
   - The 1080p60 session (18:48Z, 25 s) lost 3,691 a minute and went at a 29 Mbps link: likely the link at that moment, not the mode (n 1).
   - **Shown from the source:** neither measuring property nor D adds work per packet on the receive path. Press timing works per frame received, shown pace per frame shown.
5. **`shown_missed` counts each gap of 25 ms or more between frames handed to the screen,** as refreshes with no new frame.
   - **Shown** (`shown_pace.hist`): about 750 gaps of 20-33 ms a minute, against short ones. The frames are released the moment they arrive, so the network's and decoder's jitter becomes the release jitter.
   - **Likely:** each long gap is a refresh shown twice, with the next frame dropped by the display.
   - **Not known:** what the panel shows. Settled by timing the actual render (`OnFrameRenderedListener`) or releasing on the display's beat.
6. **B249, `send_wait` 18-21 ms:** likely two parts:
   - the input event's own time to the app's handler: Android's input dispatch, and a d-pad's motion held for the next frame;
   - the send loop's 0-8 ms wait, plus oversleep.

   **Built:**
   - press timing now reports the two as `dispatch` and `loop_wait`;
   - `debug.privyhub.send_on_event=1` wakes the loop on the event. Tested: the median send under 2 ms, against the loop's few ms. It saves the loop's part only.
7. **`capture_to_forward` 21-24 ms** runs from the grab to the first packet: the grab's copy, the CPU scale and NV12 conversion, the upload, the VAAPI encode, and the RTP hand-off. The encoder's `async_depth` is 2 by default (it can hold one more frame).
   - **Built:** `PRIVYHUB_ENC_ASYNC_DEPTH=1`; absent = today's command byte for byte. Likely saves part of a frame; not measured.
   - The capture's shared memory is in use: "without shared memory" appears 3 times ever.
8. **B250, the frame rate along the chain:**
   - PS2 and GameCube run at 59.94; the hub's desktop at 60.00; capture and stream at 60 (1280x720); the onn's panel at 59.94. That is one repeat at the hub and one drop at the onn every 16.7 s.
   - RetroArch's cores run at the desktop's 60, so one drop every 16.7 s at the onn.
   - **Small against the release jitter (12 a second).** The options, with their costs, are below.
9. **Cowork's reading, checked:**
   - the press figures: **confirmed**;
   - "uplink and downlink ~5 ms each": **by construction** (the offset assumes them equal);
   - the late frames (2.8-3.3 a minute) against the 60 / 59.94 drift: **not shown**. Late frames are the app's own drops; the drift's extra frame is dropped by the display's compositor and counted nowhere;
   - the D loss figures: **confirmed, read wrongly** (line 3).
10. **Tests:**
    - New, OK in three runs each: 12 + 4 + 2 Python, 5 JVM.
    - Old, once: JVM 417 tests (61 suites) OK. Python: 60 suites, 58 OK, plus five tool tests, four OK. The three failures (`b71_disc_swap`, `input_hold_b8`, `test_c3_f1_recovery_restart`) fail the same at HEAD.

## B246 — the onn's background load

**The sampler** (`companion/onn_background.py` `Sampler`, behind `PRIVYHUB_ONN_SAMPLER=1`, loaded in `plugins/games.py` only with a flag):
- **When:** the heartbeat route calls `note_heartbeat` (two assignments). A daemon thread samples every 15 s while a heartbeat from device class "tv" is under 20 s old. A heartbeat with no class (an older app) or "handheld" is not sampled.
- **How:** one `adb shell` call (timeout 8 s) running `ps -A -o PID,UID,TIME+,RSS,NAME`, `/proc/meminfo`, the events log's `killinfo` / `am_kill` count, `dumpsys thermalservice`, `/proc/net/xt_qtaguid/stats`, `/proc/net/dev` and `/proc/net/udp(6)`.
- **CPU** is the difference of each process's cumulative time between two reads, as % of one core: the app (`com.safeiot.privyhub`) apart, the others summed, the eight largest named in the log.
- **Network by app** only where `xt_qtaguid` exists (absent on newer Android: then null, never guessed); the onn's total always.
- **The app's socket drops** come from its UDP sockets' kernel drop counter (by its uid).
- **Failures:** a non-zero adb exit, a timeout or a cut-short reply writes an `error` row, and the next sample starts afresh. Nothing is called on the stream's thread, and an exception never ends the thread.
- **Where:**
  - `logs/games/onn_samples.jsonl` (git-ignored; other apps named there only);
  - the keeper's `GAMES_TAILS` (`tools/trip_log_keeper.py`, read at the keeper's next start);
  - the raw copy (`tools/session_review.py` `RAW_SOURCES`);
  - the table: `onn_sample_rows/errors`, `onn_app_cpu_p50`, `onn_other_cpu_p50/p90`, `onn_mem_available_min_mb`, `onn_lmk_kills`, `onn_other_net_mb`, `onn_other_net_max_kbps`, `onn_net_max_kbps`, `onn_thermal_max_sampled`, `onn_top_other_kinds` (kinds only), `onn_app_udp_drops`.

**The quiet stop** (`quiet`, behind `PRIVYHUB_ONN_QUIET=1`, at `native-stream-start` on its own thread):
- **The list:** `data/onn_quiet_packages.txt` (git-ignored; one package a line). Empty or missing: nothing done, nothing written.
- **The never-touch rule:**
  - the PrivyHub app; the system (named system packages, Google services);
  - the launcher (by name, and the resolved HOME package); Bluetooth and input; Wi-Fi and networking; the remote's services;
  - the foreground package; anything not a package name.
- **If the foreground cannot be read:** nothing is stopped.
- **The only command:** `am force-stop`. One row a start to `logs/games/onn_quiet.jsonl` (stopped by kind, refused with why).
- **Limit:** the start request carries no device class, so a tablet session's start would also quiet the onn. That is harmless (the apps restart when opened), but say so if the switch is kept.

**Tests** (`tests/b246_onn_background`, 12, a stand-in adb):
- two reads give CPU by process, kills, network and memory;
- bytes by app where the kernel gives them; the app's socket drops;
- a failure costs a row; a missing adb is not an exception;
- the sampler runs only while a tv session is live; a heartbeat calls no adb;
- every never-touch class, the foreground, the launcher, a non-package refused;
- force-stop only, no uninstall, disable or `pm`; an empty list does nothing; an unreadable foreground stops nothing;
- the flags absent import nothing;
- the table's columns: kinds only, names never in it.

**For the product: what the app can do itself, with no adb** (design only):
- **Other apps' processes:** Android lets an app kill only other apps' *cached background* processes (`ActivityManager.killBackgroundProcesses`, permission `KILL_BACKGROUND_PROCESSES`, normal level; no prompt).
  - At a stream's start, the app could call it for packages it sees running (`getRunningAppProcesses` shows only its own on Android 5.1+, so it would call it for a configured list).
  - The system restarts sticky services, and it never touches foreground or bound services. Expect little.
- **Force-stop:** not available to an ordinary app (`FORCE_STOP_PACKAGES` is signature-level). Disabling apps is device-owner only.
- **Its own priority:** while streaming, the app can:
  - raise its receive and decode threads (`Process.setThreadPriority(THREAD_PRIORITY_URGENT_DISPLAY / AUDIO)`);
  - keep the screen on, and hold its Wi-Fi lock (B5);
  - ask for the "sustained performance" mode where the TV offers it (`Window.setSustainedPerformanceMode`; usually not on TV boxes).
- **Android TV:** apps cannot change other apps' standby buckets, and Google TV's launcher keeps its own services.

  **So the hub's adb path (this item) is the only real stop, and the app's own thread priorities the one lever it holds.** Measure first (session A's task) before building either.

## B247 — the display mode in every report

- **App:** `streaming/DisplayModeLog.kt` (new). `NativeStreamActivity` notes `Display.getMode()` (physical width, height, refresh rate) at the stream's start, at every heartbeat and at the report.
  - The report's `display_mode`: width, height, `refresh_hz`, first, last, `changed`, `modes_seen` (up to 16).
  - The heartbeat's `display_mode` = "1920x1080@59.940" (URL-encoded).
- **Hub:** `games/native_stream_heartbeat.py` `display_values`, checked (`<w>x<h>@<hz>`); an older app sends none: the row as before.
- **Table:** `display_width/height/refresh_hz/changed/modes_seen/from` (the report's, else the heartbeat rows'; empty from older apps).
- **Tests:** JVM `B247B249Test` (2 for the display); `tests/b247_display_mode` (4: checked values; the route against the hub before B247, `eee3064a`; the table from the report, then the heartbeat, else empty).

## B248 — today's sessions on the onn, at home (11-29: none; 11-30 by build)

| start (Z) | s | build | properties set | guard | lost / min (all) | lost in the first 15 s | in resyncs | lost / min after 15 s | unrecoverable FEC / 10 min | rssi p50 / min | rx Mbps p50 / min | late / min | missed refreshes / min | refresh Hz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 02:01 | 231 | pinned | (none sent) | — | 34.0 | 0 | 0 | 36.4 | 2.6 | — | — | 8.05 | — | — |
| 02:06 | 539 | C | none | guard | 3.2 | 0 | 0 | 3.3 | 10.0 | −67 / −69 | 117 / 58 | 4.79 | — | — |
| 07:33 | 289 | D | press_timing, shown_pace | off | 470.7 | 2,253 | 1,902 | 3.1 | 12.5 | −68 / −69 | 117 / 58 | 8.09 | 719 | 59.94 |
| 07:39 | 187 | D | + loss_guard=1 | guard | 0.6 | 0 | 0 | 0.7 | 3.2 | −68 / −68 | 117 / 117 | 4.50 | 644 | 59.94 |
| 07:43 | 130 | pinned | (none sent) | — | 0.0 | 0 | 0 | 0.0 | 0.0 | −68 / −69 | 117 / 117 | 6.94 | — | — |
| 17:23 | 455 | D | press_timing, shown_pace | off | 170.6 | 1,277 | 1,238 | 2.3 | 7.9 | −68 / −69 | 117 / 29 | 3.30 | 723 | 59.94 |
| 18:48 | 27 | D | the same | off | 3,691 | — | — | — | 2,333 | — | — | 29.4 | 1,809 | **60** |
| 18:52 | 31 | D | the same | off | 180 | — | — | — | 329 | — | — | 66.5 | 1,217 | **60** |
| 18:53 | 79 | D | the same | off | 66.1 | 58 | 0 | 27.2 | 121.5 | −70 / −71 | 58 / 29 | 12.9 | 925 | 59.94 |

Sources: the client report's `video.lost_packets`, `lost_packets_in_resyncs`, `fec_unrecoverable_groups`, `shown_pace`; the heartbeat rows' `lost_packets` (cumulative), `link_rssi_dbm`, `link_rx_mbps`; `logs/games/<launch>-ps2.log`.

- **The start, shown:** in each session the hub launched, loaded the save, then paused for the player countdown.
  - Pinned 07:43: paused 07:43:56 → 07:44:04 (8 s), no loss.
  - D 07:33: 07:33:57 → 07:34:16 (19 s), with the loss at 07:34:05-09 and 6 resyncs.
  - D 17:23: 17:23:55 → 17:24:14 (19 s), loss at 17:24:01-03, 4 resyncs.
  - Rendered frames in those seconds: 64-94 per 2 s (half rate). The picture visibly stalled while the game was paused anyway.
  - Whether the longer pause is the user's join or the build: not known.
- **Not known:** whether the resyncs at a paused start come from D (the client) or from the hub's paused stream. The pinned build's start had no resync, but n is 1.
- **The receive path per packet** (from the source, B242's table and BZ's diff): press timing adds per frame received one null-safe hook and one synchronized map insert (`onAccessUnitRtp`). Shown pace adds per frame shown one synchronized update. D adds nothing per packet.
- **What would settle the rest:** the sampler's `onn_app_udp_drops` during a session (packets the app's socket dropped); the same save, started twice on each build; and, for the paused start, the hub's encoder-restart rows beside the client's resyncs.

## B249 — the press's two biggest waits

**`send_wait`** (`PressTiming`: the stamp's send time minus the newest input event's own time, Android's `eventTime`):
- **The loop** (`NativeControllerSender.run`): every player's state, four packets, then `Thread.sleep(8)`: 0-8 ms (about 4 at the median, plus 1-2 ms of oversleep). B229's 0-8 ms is this part only.
- **Before the loop:** `eventTime` is the input's own timestamp. The app's handler runs after Android's input dispatch; a d-pad (a hat axis) is a motion event, held until the next frame of the app's UI (up to 16.7 ms).
- **Likely** the larger part. **Built** to settle it: press timing's new stages `dispatch` (event to handler) and `loop_wait` (handler to send). Inside `debug.privyhub.press_timing=1`; the table reads both.
- **Built:** `debug.privyhub.send_on_event=1` (`SendOnEvent.kt`; `sendOnEvent` on the sender). A key, motion or touch event wakes the loop (`LockSupport.unpark`), which sends at once and keeps its 8-ms keep-alive (`parkNanos`). Absent = `Thread.sleep(8)` as today.
  - Tested on loopback: the median delay from a write to its packet is under 2 ms, and below the loop's.
  - **Cost:** up to one extra round of four packets per input batch (a stick moving at the UI's 60 Hz: up to about 240 packets a second more). **Saves at most the loop's part** (about 4 ms at the median), not the dispatch.

**`capture_to_forward`** (the hub's capture = ffmpeg's x11grab start plus the frame's RTP distance, the moment the window was grabbed; forward = the frame's first packet into the relay's send):

| part | what | today's cost (est.) | shorten? | risk |
|---|---|---|---|---|
| the grab | XShmGetImage of the 1920x1080 window (shared memory in use; "Continuing without shared memory" 3 times ever) | 2-4 ms | a smaller window (the emulator's own 720p output) | changes the picture's scale |
| scale + pad + NV12 on the CPU | `scale=1280:720:...fast_bilinear,pad,format=nv12` | 3-6 ms | do it on the GPU: `hwupload` of the BGR0 grab, then `scale_vaapi=…:format=nv12` | no `pad` on the GPU path; windows not 16:9 (the SNES's) need today's path; needs a bench |
| upload | `hwupload` | 1-2 ms | gone with the above | — |
| encode | `h264_vaapi`, `-bf 0`, GOP 15; **`async_depth` 2 (ffmpeg 7.1's default)**: the encoder may hold one more frame before one comes out | 5-8 ms + up to a frame | **`PRIVYHUB_ENC_ASYNC_DEPTH=1` (built; absent = today byte for byte; `tests/b249_waits`)**; `low_power` (VDEnc) is a second knob, not built | depth 1 may cost encoder throughput at 1080p; a bench, then a live A/B |
| RTP to the relay, the relay's first send | loopback, the FEC group's first packet | < 1 ms | — | — |

The pause before the grab (`apply_to_capture`, about 7.5 ms: the wait for x11grab's next 16.7-ms tick) is a separate stage. Only a higher capture rate or a capture timed to the emulator's frame would shorten it.

## B250 — the frame rate along the chain (design only)

| link | PS2 (PCSX2) | GameCube (Dolphin) | PS1 / N64 / SNES (RetroArch) |
|---|---|---|---|
| the emulator's output | 59.94 (NTSC; the log's "target frame rate") | 59.94 (NTSC) | runs at the desktop's 60 (`video_vsync` true, `video_refresh_rate` 60.0; audio resampled) |
| the hub's desktop | 1920x1080 @ **60.00** (59.94 offered) | same | same |
| the capture and the stream | x11grab and the encoder at 60, 1280x720 | same | same |
| the onn's panel | 1920x1080 @ **59.94** (the app's reads) | same | same |
| by arithmetic alone | one picture repeated at the capture and one frame dropped at the onn every 16.7 s | same | one frame dropped at the onn every 16.7 s |
| the tablet | its refresh rate from its reports once B247's build is on it | | |

**Against what `shown_missed` sees** (about 12 a second, from release jitter), the arithmetic's 0.06 a second is small. The options, without 1080p at 60:
1. **The whole chain at 59.94:**
   - the hub's desktop at 1920x1080 @ 59.94, RetroArch's `video_refresh_rate` 59.94, the capture and the encoder at 60000/1001;
   - the onn's panel then matches, and so do PS2 and GameCube;
   - **cost:** a live hub change (a desktop mode and two settings, adopted like a line); RetroArch's cores run 0.1 % slow (unheard); every system checked once.
2. **The app asks the TV for 720p60 during play** (`preferredDisplayModeId` on the game screen; the user's hand test: 720p60 playable):
   - the stream's 1280x720 @ 60 then matches the panel exactly, and the TV scales instead of the onn;
   - **cost:** a blank screen of 1-3 s at each mode switch (start and end); the menus come back in 1080p after; TVs differ.
3. **Releasing frames on the display's beat** (the app's own pacing: a small jitter buffer, each frame released at the next vsync, Choreographer):
   - removes the 12-a-second release jitter that `shown_missed` counts;
   - **cost:** about one frame (16.7 ms) of added latency. This is the one that addresses what the record shows. It needs its own design and a measured run.

## Files

- **New:**
  - `companion/onn_background.py`;
  - `PrivyHub/app/src/main/java/streaming/DisplayModeLog.kt`, `SendOnEvent.kt`;
  - tests: `tests/b246_onn_background/`, `tests/b247_display_mode/`, `tests/b249_waits/`, `PrivyHub/app/src/test/java/streaming/B247B249Test.kt`;
  - `handoffs/ONN_BACKGROUND_TASK.md`, this record.
- **Changed:**
  - `companion/plugins/games.py`, `companion/games/native_stream_heartbeat.py`, `companion/native_stream.py`;
  - `tools/session_review.py`, `tools/trip_log_keeper.py`;
  - `NativeStreamActivity.kt`, `NativeControllerSender.kt`, `PressTiming.kt`, `BuildIdentity.kt`.
- **Outside git:** `~/b246_work/` (the table copy, the old-suite list, test temp files). Nothing deleted.
