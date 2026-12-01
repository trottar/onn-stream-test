---
memory_schema: 1
as_of: 2026-12-01
status: EVIDENCE — session B, queue CG (B270-B274), analysis only, read line 01:43:34Z. The near-native handoff checked against the record; the logs read for the source's cadence, the emulator's speed and the 21:36Z back-out; the upstream comparison from source at pinned commits. Nothing built, nothing adopted, nothing committed; no stream, no adb, no unit restarted; the Opal not touched
---

# B270-B272 — the near-native handoff against the record; what the logs say; the upstream comparison (2026-12-01)

1. **B270:** of the handoff's 29 findings and proposals, 7 are supported, 11 need a qualifier, 4 are superseded, 5 are already built (A, B, C, H, §12), 2 are not done (D, the direct-play reference).
2. **Cowork's own reading is itself overtaken in one place:** B262 is no longer "waiting". Build F and the restart (00:41Z) read it in two parts: the hub sends evenly (no send gap over 25 ms), and **the clumps are on the air** (`ONN_BUILD_F_2026-12-01.md`).
3. **The tablet's better record is mostly another network, not the device:** on the same channel 36 at −71 to −73 dBm the tablet lost 314-2,765 a minute (B256).
4. **B271, the source's cadence:** in the PS2 streams the hub's unchanged pictures beat at 16.6-17.2 s (10 of 18 streams, all six clean evening ones). The arithmetic for 59.94 into 60 gives 16.68 s. Each beat brings about 3-13 extra unchanged frames (median about 4), about 15 a minute. Only PS2 has the count; the other systems: not in the record.
5. **B271, the emulator's speed:** Dolphin already writes every frame's vblank time per launch (`data/games/gamecube/logs/*-vblank_times.txt`, 11 launches): p50 16.68 ms, 0.2-12 late frames a minute. PCSX2 and RetroArch show their speed on screen only. A session-row measure is designed (§B271), not built.
6. **B271, the back-out at 21:36Z: the link changed; no reset is needed to explain it** (n 1). The first stream's last loss burst ended at 21:36:00, 4 s before the back-out (21:36:04). Signal (−70/−71 dBm) and channel (36) were the same before and after. The one hub state the back-out reset went the wrong way: the rung, just stepped to 6000, was reset to 7000, and the second stream was clean at 7000.
7. **B272:** Moonlight has no Realtek decoder key, and we already set the keys it would set on the onn. Three things they do that we don't touch our record: video and audio marked for the Wi-Fi's priority queues (Sunshine DSCP 40 / 48, on by default); a keyframe on request with an endless GOP (in-process; our ffmpeg-process encoder cannot); a display mode at the stream's rate (60.00 over 59.94).
8. **Not done here:** nothing from the queue. Not known: whether the Opal maps the DSCP marking to its video queue (not read).

## B270 — the handoff's claims against the record

Verdicts: **S** supported · **Q** needs a qualifier · **X** superseded · **B** already built · **N** not done. "Cowork" = the queue's reading, corrected where it is wrong.

| # | the handoff says | verdict | what the record says | file |
|---|---|---|---|---|
| §4 | 21 lines; APK E with `frame_pace=1`; a reboot clears it | **X** | 22 lines (row 22, the home trial, a test in progress since 01:11:58Z); **F** `b35e7179…` on the onn, pacing one refresh by default on a tv, no property; a reboot no longer matters | `HOME_TRIAL_ON_2026-12-01.md` §1; `ONN_BUILD_F_2026-12-01.md` §6 |
| §4 | profile 720p60, 7 Mbps top, GOP 15, 8+1, 90 KB cap, Opus | **S** | as written; the direct path starts at 7000 and only steps down | `CURRENT.md` Profile; B256 table |
| 5.1 | the hub is probably not the bottleneck | **Q** → now **S** for sending | the classifier said "on time"; since F the hub's own per-frame send gaps are measured: 0 over 25 ms in both parts. Cowork's "per-frame sending never measured" no longer holds. The relay thread is cleared for these two parts (n 2) | `ONN_BUILD_F_2026-12-01.md` §4; B262 in `B261_…_2026-11-30.md` |
| 5.1 | the tablet does better than the onn | **Q** | on the same channel 36 the tablet was clean only at −38 dBm; at −71 to −73 dBm it lost 314-2,765 a minute. Its good sessions are on other channels (48, 100). Network, then device | `B256_…_2026-11-30.md` B256 |
| 5.2 | the emulator's speed is not measured | **Q** | PS2: unchanged pictures counted a second since B243 (a sign). GameCube: Dolphin's vblank times per launch, kept since 11-09, never read into a row. PCSX2 / RetroArch: on screen only (B241, B271) | `B240_…_2026-11-30.md` B241; this record B271 |
| 5.3 | the pacing parts were confounded by loss | **S** | and since then: loss comes in bursts of 2-12 s on a slow link (B257); four clean parts of the home path all smooth | `B256_…` B257; `ONN_HOME_PATH_2026-11-30.md` |
| 5.3 | "the restart may have changed something important" | **X** | the last burst ended before the back-out; the link explains it; the rung reset went the wrong way | this record B271 |
| 5.4 | presentation is distinct from decoding; the pacer cannot fill beats from irregular delivery | **S** | the long gaps end with an idle decoder (B259). The arrivals clump 45-80 ms. The shown share equals the arrival share (2.7 %) | `B256_…` B259; `ONN_BUILD_F_…` §4 |
| 5.4 | 59.94 against 60 cannot explain hundreds a minute | **S** | 3.6 a minute at the onn (B259). At the hub it is a beat of a few frames every 16.7 s (B271) | `B256_…` B259; B271 |
| 5.5 | the loss guard trades corruption for freezes | **S** | the guard is off by default on a tv (B244); ONN_GUARD did not make it the cause | `B244_…`, `ONN_GUARD_2026-11-30.md` |
| §6 | press to shown p50 68.1 / p95 106 | **X** | that was D without pacing. Pacing adds 13-32 ms (ONN_FRAME_PACE). Home path p50 83-96 / p95 111-131; F 83 / 86 | `ONN_HOME_PATH_…`; `ONN_BUILD_F_…` §4 |
| §6 | the two biggest waits: send 18.6, capture to forward 23.6 | **Q** | decomposed: send = Android's dispatch + the loop's 0-8 ms; capture to forward = grab, CPU scale, upload, encode plus up to one frame of `async_depth` 2 | `B246_…` B249 |
| §6 | clocks, uplink / downlink semantics unverified | **Q** | the clock offset is NTP-style and **assumes a symmetric path**. So uplink and downlink are equal by construction (4.2-6.4 ms, the same in each row): half the two-way time each, not two measures (`PressTiming.kt` 180-183). The control echo's round trip is kept as the bound. The shown stamp is the decoder's render callback, not the photon (B251's "panel" trust) | `PressTiming.kt`; `B251_FRAME_PACE_2026-11-30.md` |
| §7 | the history to respect | **S** | as `CURRENT.md` "Do not reopen". One addition: 8+1 is under trial at home (the fec arm, 8+2) | `CURRENT.md`; `HOME_TRIAL_ON_…` |
| A | frame-level hitch attribution | **B** (in part) | B262 by second and session: sent / air / app. Read in F: **air**. Not a per-event timeline (not needed to place the clumps) | `B261_…` B262; `ONN_BUILD_F_…` §5 |
| B | the pad's send wait | **B** | `debug.privyhub.send_on_event=1` (in F) and the dispatch / loop split; the press-delay task not run | `B246_…` B249; `handoffs/ONN_PRESS_DELAY_TASK.md` |
| C | capture to forwarding | **B** (one knob) | `PRIVYHUB_ENC_ASYNC_DEPTH=1` built, absent = today. The GPU scale is one design row of B249's table, not built; it needs a bench | `B246_…` B249 table |
| D | the matched onn / tablet test | **N** | B256 says to match the network and the distance first; else it measures the room | `B256_…` |
| E | why the back-out helped | **Q** → answered as far as logs go | the link (B257, B271); one more field would settle it | this record B271 |
| F | faster loss recovery: keyframe on request, RFI | **Q** | the hub cannot force a keyframe without a new encoder (B10). A longer GOP is not recommended while it cannot (B258). Upstream does it in-process (B272) | `SESSION_B_STATUS.txt` B10; `B256_…` B258 |
| F | better FEC | **Q** | no scheme mends a 2-12 s burst. 8+2 is in the home trial. Sunshine's per-frame Reed-Solomon (20 %, at least 2 parity) would mend the scattered 3.5-7-packet gaps better than XOR 8+1 | `B266_HOME_TRIAL_2026-11-30.md`; B272 |
| G | home Wi-Fi | **Q** | 5 GHz channel 36 at −65 to −71 dBm, 29-58 Mbps in bad windows, worse in the evening (B256 / B257). The Wi-Fi lock was **not shown** (F). Opal changes named, not made. Not in the handoff: the packets are unmarked (no DSCP) | `B256_…`; `ONN_BUILD_F_…` §5 |
| H | a deadline-aware presentation scheduler | **B** | B252 FramePace, the default on a tv in F. B259's fitted clock: target 1 ≈ 540 drops a minute from the clumps; 3 targets ≈ 186 at +50 ms | `B251_…`; `B256_…` B259 |
| I | does the controller tell the mechanisms apart? | **Q** | no step on RTT; the step hold after a starved window (B233); a LAN start rung built (B258). Emulator slowdown and presentation failure are not told apart | `B256_…` table; `ADOPT_STEP_HOLD_2026-11-29.md` |
| §10 | LNEG thresholds | **Q** | see B274 §E: the latency rows sit 1.7-2.5x under today's; "gaps over 50 ms ≤ 1 per 10 min" against today's ~97 a minute needs a definition first | `NEAR_NATIVE_LOCAL_ASSESSMENT.md` |
| §10 | a direct-play reference and a camera | **N** | `handoffs/PRESS_TO_PHOTON_TASK.md` (B273), written, not run | B273 |
| §10 | perceptual validation, order hidden | **S** (already practised) | every sitting since ONN_GUARD: pre-registered, hashed, the drawn order not told; the user's line per part | `ONN_FRAME_PACE_…` §2 |
| §11 | the investigation order | **X** | the record's order: where the clumps are (done), then the press switches, the trial, the camera | B274 §F |
| §12 | continuous review | **B** | the session table (B226), the daily catch-up (B228), `clumps_at`, the trial reader (B267) | `B266_…` B267 |

**Mechanisms the handoff leaves out:** the slow link on channel 36 and the loss at a stream's start (94 a minute in the first 15 s); the 16.7-s beat at the capture; no DSCP / WMM marking; the hub's inability to force a keyframe; the tablet's other network.

## B271 — from the logs we have

**The source's cadence** (`~/privyhub_diag/*/raw/games__native_frame_sizes.jsonl` plus the live log, 6,871 rows with `small_frames`, 2026-11-30 07:33Z to 2026-12-01 01:23Z; all PS2; scripts in `~/b270_work/`):
- The capture runs at 60 on x11grab's timer. PCSX2 (and Dolphin) run at 59.94. One source picture must be grabbed twice every 16.68 s; a repeat shows as a frame under 400 B.
- Each stream of 120 s or more, its first 15 s dropped: a periodogram over 14-20 s and the series folded at its peak.
  - **The six clean evening streams** (home path D / S / F / O, F's two parts; lost after FEC 1.0-4.1 a minute): peaks at **16.78, 16.92, 16.62, 17.18, 16.90, 16.94 s**, 5-29 times the band's median power. The fold's peak bin carries 2.8-12.9 extra unchanged frames a cycle (median about 4.3), so about **15 a minute, 0.4 % of frames**.
  - The 36-min tablet stream (08:27Z) shows it too (17.04 s): the hub's side, whatever the client.
  - Eight streams with more still pictures (2.6-3.6 a second) peak at the search's edge (19-20 s) or nowhere: the scene's own stills hide it.
- **Skips:** not countable (a skipped picture leaves a normal frame). In the steady state 59.94 into 60 needs one repeat a cycle and no skip. The extra 2-3 a cycle suggest the grab's phase jitters around the crossing, each extra repeat paired with a skip: likely, not shown.
- **Other systems:** no `small_frames` rows (none played since B243). By B250's arithmetic, RetroArch runs at the desktop's 60 like the capture, so no beat is expected; Dolphin as PCSX2.
- **What the eye would see:** about every 17 s, for 1-3 s, a few pictures held one refresh (and likely one skipped): a short judder in a steady pan. The user's part 2 line (ONN_FRAME_PACE), "a few drops every 20-30 seconds", is of that order; not shown to be it. The onn's own 60-into-59.94 drop (3.6 a minute) is a second, independent beat.

**The emulator's speed (read from config, docs and kept files; nothing run):**

| emulator | what it exposes | in our config | usable for a row |
|---|---|---|---|
| Dolphin (GameCube) | `LogRenderTimeToFile` → `render_times.txt` and `vblank_times.txt`, one line a frame | **on** (`gamecube_session.py` `gfx_ini`); moved per launch to `data/games/gamecube/logs/` | **yes, today**: 11 launches, vblank p50 16.68 ms, late (> 25 ms) 0.23-12.3 a minute, mean 59.48-60.12 fps |
| PCSX2 2.8.2 (PS2) | on-screen speed / FPS / VPS / frame times (`OsdShow*`); the log's frame rate at mode changes only; PINE has no speed command | all `OsdShow*` false; `VsyncEnable` true, `FramerateNTSC` 59.94, `SyncToHostRefreshRate` false, `SkipDuplicateFrames` true | not without the screen. The sign: the hub's unchanged pictures outside the 16.7-s beat |
| RetroArch (PS1 / N64 / SNES) | on-screen FPS / statistics; the command port reports status only | `video_vsync` true, `audio_sync` true; no stats keys set | as PCSX2 |

- **The smallest measure, designed, not built:** `tools/session_review.py ingest --emu-speed` (a tool flag; the hub unchanged). It fills the table's existing `emulator_speed`, today always None (`session_review.py` line 772).
  - **GameCube:** the launch's `vblank_times.txt` over the session's span gives `emu_fps_mean`, `emu_late_per_min` (> 25 ms) and `full_speed` = late ≤ 1 a minute and mean ≥ 59.8.
  - **PS2 / RetroArch:** from the hub's 1-s rows, `hub_repeats_off_beat_per_min` = unchanged pictures less the beat's share (PS2 only). Labelled "a sign", never `full_speed`.
  - A true PS2 / RetroArch measure would need the emulator's own counter. No interface for it is in our versions.

**The back-out at 21:36Z** (`~/privyhub_diag/2026-11-30/raw/` heartbeat, recovery and ladder rows):

| | first stream 21:34:43-21:36:04 (82 s) | second stream 21:36:06-21:38:24 (137 s) |
|---|---|---|
| channel; signal | 36; −70 / −71 dBm | 36; −70 dBm |
| link receive rate (2-s rows) | 29 Mbps in 16 of 40, 58 in 21, 117 in 3 | 29 in 4 of 68, 58 in 53, 87-117 in 11 |
| loss | 1,788 lost, 146 unrecoverable groups, in four bursts: 21:34:54-57 (~6 s), 21:35:03 (2 s), 21:35:32-39 (~8 s), **21:35:49-21:36:00 (~12 s, 955 lost)**; clean between (21:35:23-30: 0) | 48 lost, 9 unrecoverable groups; 0-8 a row |
| the last 4 s before the back-out | 0 and 4 lost | — |
| control silence | a silence save at 21:35:59 (the pad's uplink stalled too: the air both ways) | none |
| rung | 7000, one refusal (guard) 21:35:39, **stepped to 6000 at 21:36:00** | **reset to 7000** by the back-out; 7000 throughout |
| start gate | `session_started` 7 s after the stream | 4 s after |

- **The bad stream** was four bursts of 2-12 s (B257's range), not 82 s of one bad state.
- **What a back-out and back-in resets** (B257, the rows above, the source):
  - on the hub: the stream's encoder, relay and audio capture (new processes, new RTP sequence, the FEC scheme read again; since 01:11Z also the home trial's draw), and the ladder (`session_ended_reset` to the start rung). The emulator stays up, paused and resumed (`ONN_BUILD_F_…` §3).
  - in the app: the activity, decoder, surface, receive socket, pacer, audio track and the Wi-Fi lock if set.
  - not reset: the onn's Wi-Fi association and its rate control, the Opal's queues, the emulator, the companion.
- **Plainly: the link changed.** Its burst ended before the back-out. A reset cannot be excluded but is not needed. The one hub reset that bears on load went toward more load, and the stream was clean anyway. n 1.
- **One more field:** the app's receive-socket drop count in each heartbeat (`/proc/net/udp` drops, as the sampler read it). Zero during a burst = the air; rising = the socket, which a back-out does reset.

## B272 — the upstream comparison (read from source; nothing copied)

Pinned: **moonlight-android `b48494cb`** (2026-09-12), **moonlight-common-c `ff760406`** (2026-11-29; its head, not the Android app's submodule pin), **Sunshine `738edb64`** (2026-11-28). Shallow clones in `~/b270_work/upstream/`, read only.

| question | upstream (file: a line or less) | ours | have / tested | answers our record? | cost; flag? |
|---|---|---|---|---|---|
| decoder keys by vendor | `MediaCodecHelper.java`: try 0 `low-latency`=1; then `vdec-lowlatency` (MediaTek / Amlogic), `KEY_PRIORITY` 0 (or `KEY_OPERATING_RATE` max on Qualcomm only); vendor keys for qti / hisi / exynos (`vendor.rtc-ext-dec-low-latency.enable`) / amlogic. **No Realtek key**; `omx.realtek` appears only to allow HEVC | `AvcLowLatencyDecoder.kt` 302-345: priority 0, operating rate = fps, `KEY_LOW_LATENCY` 1. The onn is `c2.realtek.video.avc.decoder` (every kept onn decoder report) | have the keys that apply; `low_latency_enabled` true means only that the key was set. Whether the codec declares `FEATURE_LowLatency` is not recorded | no: the long gaps end with an idle decoder (B259) | one read; `vdec-lowlatency` behind a property is cheap but has no evidence for Realtek |
| what else on codec / surface | `c2.` decoders fed straight from the receive thread; `KEY_FRAME_RATE`; `Surface.setFrameRate`; a display mode ≥ the stream's fps at the same resolution (`Game.java` `isRefreshRateEqualMatch`) | the onn stays on its 59.94 default (60 Hz seen twice, B247) | not built (B250 option 2 is 720p60, a different choice) | yes: 60 into 59.94 (3.6 a minute) | an app build; a property |
| frame pacing | modes latency (default) / balanced / cap-fps / smoothness. Balanced: queue of 2, oldest dropped on arrival, one frame released on each Choreographer tick at most (`doFrame`). Cap-fps asks the host for refresh − 1 | FramePace target 1-4, default 1 on tv (B261) | have; tested (ONN_FRAME_PACE, home path, F) | the same mechanism; neither mends clumps | — |
| 59.94 against 60 | the display-mode pick; cap-fps 59 | the beat at the hub (B271), the drop at the onn (B259) | not built | yes | B250 option 1 (the chain at 59.94) or a 59.94 capture for PS2 / GameCube: a hub flag |
| on loss, client | `VideoDepacketizer.c`: a dropped frame → wait for reference invalidation or an IDR; `LiRequestIdrFrame` after 120 consecutive drops; `ControlStream.c` reports the lost frame range | the loss guard (off on tv); a PHK1 request the hub counts only | built, off | in part | — |
| on loss, host | `video.cpp`: on VA-API "Encoder doesn't support reference frame invalidation" → IDR on the next frame (`pict_type = I`); GOP endless (`idr_interval` max); `async_depth` 1 | ffmpeg as a separate process: GOP 15, no keyframe on request (B10); `async_depth` 2 | not possible without moving the encoder in-process | yes: damage lasts to the next keyframe (≤ 250 ms) | high: an in-process encoder (libavcodec) is a rewrite of the capture path; not a flag |
| FEC | `stream.cpp`: Reed-Solomon over each frame, `fec_percentage` 20 by default, fixed (not by loss); client asks ≥ 2 parity (`SdpGenerator.c` `minRequiredFecPackets` 2) | XOR 8+1 (12.5 %), 8+2 in the trial | XOR have; RS not | in part: the scattered gaps, never the bursts | medium: our own RS in the relay and the app; a flag |
| the pad | `ControllerHandler.java` sends on change; `InputStream.c` merges a pad's analog updates into its unsent packet, a button change ends the batch; the send thread wakes on the queue | an 8-ms loop of four packets; `send_on_event` wakes it (B249) | built, not sat | yes (send wait) | in F, a property |
| capture on Linux | `x11grab.cpp` / `kmsgrab.cpp`: `handle_pacing(next_frame, delay)` on a high-precision timer at the stream's rate, **not the display's vblank**. KMS imports the scanout buffer to VA without a CPU copy; X11 copies through system memory | x11grab on ffmpeg's timer at 60; XShm copy, CPU scale, upload | timer like theirs; KMS not tried | the beat: theirs would beat too | KMS needs capabilities on the hub; not now |
| Wi-Fi | client: `WIFI_MODE_FULL_HIGH_PERF` **and** `WIFI_MODE_FULL_LOW_LATENCY` held together (`Game.java`). Host: DSCP **40 video, 48 audio**, on by default (`misc.cpp` `enable_socket_qos`; `config.cpp` `dscp_tagging` true) | one lock mode at a time (`StreamWifiLock.kt`); **no DSCP** (B256) | the lock tested: NOT SHOWN (F); DSCP never tried | **yes: the clumps are on the air** | DSCP: a few lines on the relay's and audio sockets; a hub flag; absent = today |

- **On DSCP:** the Opal reports WMM on (its inventories). By the Linux AP stack's default, the DSCP's top three bits pick the Wi-Fi queue, so 40 → video and 48 → voice. Whether the Opal overrides that is not read. The marking cannot add loss; at worst it does nothing.
- **Not taken from upstream:** a new transport, the RTSP / ENet control channel, HEVC (the onn's AVC path is the measured one).

## The rest
- Outside git: `~/b270_work/` (the loaders, the beat and fold scripts, the upstream clones). Nothing deleted.
- No address, MAC, SSID, endpoint, serial, pad id, title, game id or game path in this record.
