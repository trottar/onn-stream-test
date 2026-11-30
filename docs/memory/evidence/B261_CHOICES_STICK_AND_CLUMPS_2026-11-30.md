---
memory_schema: 1
as_of: 2026-11-30
status: EVIDENCE — session B, queue CE (B261, B262, B265, B263, B264; read line 23:17:32Z). Built, not installed: the user's choices made to stick (the next app build) and the clumps measured at three places. Designed: the overlay in the app. Written: session A's press-delay task. The roadmap: insertions. Nothing adopted; nothing committed; no APK built
---

# B261 / B262 — the user's choices made to stick; where the clumps come from (2026-11-30)

1. **B261, built for the next app build:** frame pacing defaults by device class. A tv gets one refresh, a handheld
   gets off (today's). The property set still decides, and the report says `frame_pace_target` and `frame_pace_why`.
2. **Shown pace and press timing now measure by default on both classes;** `0` on either property turns it off
   (`shown_pace_why`, `press_timing_why`). An older hub never reads the stamp and sends no tag (tests).
3. **Their CPU cost on the onn is not in the record:** every sampled session had both on. The app's CPU p50 was 119.2 %
   without pacing and 115-126 % with it. The cost is per frame, not per packet (B248).
4. **B262, the hub (inside `PRIVYHUB_SHOWN_PACE=1`):** per second and per session, the histogram of the time between
   frames leaving it and of capture to send, in the client's edges, plus the sends more than 25 ms after the one
   before.
5. **B262, the client (inside shown pace):** the same histogram for frames arriving (first and last packet), beside
   frames shown. The table reads all three and says `clumps_at`: sent / air / app / not clumped.
6. **The places the hub can hold a frame that could make 45-80 ms:** a stall of the one encoder process, which then
   grabs to catch up; the relay's Python thread waiting for the interpreter; the shared GPU. **No flag shortens a
   45-80 ms hold.** `PRIVYHUB_ENC_ASYNC_DEPTH=1` takes off at most one frame (§B262).
7. **B265:** `handoffs/APP_OVERLAY_DESIGN.md` — the overlay's client as a library in the one app. The hub needs no
   change. The onn's cost is expected near the system app's 44.7 % of a core. To build it the hub needs Go, the
   NDK and gomobile (none installed).
8. **B263:** `handoffs/ONN_PRESS_DELAY_TASK.md` for session A, not run. **B264:** three roadmap insertions, at §G9's
   open list and the end of §H7.
9. **Tests:** JVM `B261B262Test` 6, three runs OK; the JVM suite once, 64 suites / 438 tests OK (two old lines
   moved). Hub `tests/b262_send_pace` 7, three runs OK; 29 old suites once, 28 OK. `b71_disc_swap` fails the same
   way at HEAD.
10. **Live at the next companion restart:** the hub's B262 rows, because `PRIVYHUB_SHOWN_PACE=1` is already on. The
    app's parts come with the next APK.

## B261 — the user's choices made to stick
- **`FramePace.choose(value, deviceClass)`** follows the loss guard's pattern (B244).
  - The property set (non-empty) decides exactly as B252's `parse`: 1-4 the target, `0` or junk off, why "property".
  - Not set: "tv" → 1 ("default: tv"); "handheld" → off ("default: handheld"); class not known → off.
  - The activity uses `FramePace.chooseFromSystem(identityDeviceClass)` (a failed read = not set).
  - New report keys: `frame_pace_target` (0 = off) and `frame_pace_why`. The `frame_pace` object is as before.
- **`MeasureDefault.choose(value)`** for shown pace and press timing: not set = on ("default: on"); set, `0` = off
  and anything else on ("property"). New report keys: `shown_pace_why` / `shown_pace_on`, `press_timing_why` /
  `press_timing_on`. B243's and B234's `parse` and `fromSystem` are unchanged (no longer used by the activity).
- **The handheld's picture path is byte for byte today's.** Its default is no pacer, so the decoder's release
  branch is today's. `AvcLowLatencyDecoder.kt` is unchanged. Shown pace adds only hooks and the render listener,
  which it already did when its property was set.
- **An older hub:** the stamp lives in two fields of the 36-byte PHI1 packet. Every hub since before 2026-11-01 unpacks
  them as `_flags` / `_client_time_us` and never reads them (`native_session_io.py`; at `1904fe8a` too). Without
  `PRIVYHUB_PRESS_TIMING=1` no tag comes, presses stay 0, and nothing throws (test). Unknown heartbeat fields are
  dropped by the hub's parser.
- **An older app:** sends none of the new fields; the hub and the table give no key or None (tests).
- **Cost on the onn, as far as the record shows:**
  - Background sitting (`ONN_BACKGROUND_2026-11-30.md`), both measures on, no pacing: app CPU p50 119.2 %.
  - Home path (`ONN_HOME_PATH_2026-11-30.md`), all three on: 123.6 / 117.4 / 125.8 / 115.3 %.
  - **No sampled session had either measure off, so the cost of each is not known.**
  - From the source (B248): press timing adds one map insert per frame received and one per frame shown. Shown pace
    adds one synchronized update per frame shown, the render callback, and now two per frame arriving. Neither adds
    anything per packet.

## B262 — where the clumps come from
- **The hub:** `companion/send_pace.py`, imported by the relay only under `PRIVYHUB_SHOWN_PACE=1`.
  - It acts on each frame's first packet right after `sendto`, on the unpaced and the paced paths.
  - Per-second fields (merged into the 1-s frame-size row): `send_frames`, `send_gap_hist`, `send_gaps_over_25`,
    `send_pauses`, `send_gap_max_ms`, `cap_to_send_hist`, `cap_known`. Per session:
    `frame_size_status()["send_pace"]`.
  - Capture time: press timing's anchor (the encoder log's `start:` plus the RTP distance). It is "not known" until
    anchored, and the log tail is read on the relay thread every 0.5 s for a run's first 10 s, then every 2 s.
  - Flag absent: nothing imported. Tested: the same forwarded bytes and rows as `5b0a2267`, and on, the same bytes.
- **The client:** `RtpH264Receiver.onFrameArrival` (null = nothing) fires at a new timestamp's first packet and at
  the marker packet. `ShownPace.onArrival` keeps the two histograms and over-25 counts (`shown_pace.arrival`,
  heartbeat `arr_first_hist` / `arr_last_hist` / `*_over25`, `shown_over25`). The heartbeat keeps today's two
  fields first.
- **The table** (`tools/session_review.py`): `hub_send_gap_hist`, `hub_send_over_50_share`,
  `hub_send_gaps_over_25`, `hub_cap_to_send_hist`, `arr_first_hist`, `arr_last_hist`, `arr_last_over_50_share`,
  `arr_last_over_25`, `shown_over_25`, `clumps_at`.
- **`clumps_at`'s rule:** the share of gaps over 50 ms at each place.
  - All three under 1 % → "not clumped".
  - The hub's share 0.5 % or more and at least half the air's → "sent".
  - Else the air's share at least half the shown's → "air".
  - Else "app".
- **Every place the hub can hold a frame before the socket (from the source now):**

| place | what holds | could it make 45-80 ms? | a flag that shortens it |
|---|---|---|---|
| the capture's tick (`x11grab -framerate 60`) | waits for the next 1/60 s; when late, it grabs at once to catch up | only as part of an encoder-process stall, which it then empties as a burst | none |
| scale, pad, NV12 on the CPU, then `hwupload` (one ffmpeg process) | 3-6 ms a frame on one thread (B246) | yes, if the process is held: grab, convert, encode and RTP are one chain | none built (the GPU scale is designed in B246) |
| the encoder's queue (`h264_vaapi`, `async_depth` 2) | up to one more frame (16.7 ms) | not alone; with a GPU stall shared with the emulator, yes | `PRIVYHUB_ENC_ASYNC_DEPTH=1` (one frame at most) |
| the GPU shared with the emulator's rendering | the encode waits on the device | yes (not measured) | none |
| ffmpeg's RTP muxer to loopback | sends each packet as it is cut; nothing across frames | no | — |
| the loopback socket into the relay (2 MiB) | the kernel queues while the relay thread is not running | yes | none |
| the relay thread (Python), in a companion of many threads | the interpreter's lock (5 ms switch); a long C call or a collection in a ~860 MB process holds it; heartbeat and report handlers, the onn sampler, press timing's log read and tag log share the process | yes (the likeliest hub-side cause; not measured) | none |
| FEC grouping | data forwarded on arrival; parity after the group (8+2's Reed-Solomon in Python on the same thread) | no for 8+1; 8+2 adds compute per group | — |
| sender pacing (`PRIVYHUB_FEC_PACING_US`, off) | holds a frame until its marker, budget 8 ms | no | off is shortest |
| the impairment shim (off) | — | no | off |
| audio | its own process, socket and real-time thread (`SCHED_RR`); not the video path | no | — |

  **Beyond the socket (the air):** a client in Wi-Fi power save has its packets held by the access point until it
  wakes. This can make tens of ms in clumps. The client's `debug.privyhub.wifi_lock=low_latency` (B5) asks the onn
  not to doze. It was never run against clumps.

## B265, B263, B264
- `docs/memory/handoffs/APP_OVERLAY_DESIGN.md`. The licences were read on 2026-11-30 from the projects' own files on
  GitHub (none is on the hub): tailscale BSD-3 + PATENTS, tailscale-android BSD-3, wireguard-go MIT, headscale
  BSD-3. Also Tailscale's terms and its relay page.
- `docs/memory/handoffs/ONN_PRESS_DELAY_TASK.md`, not run.
- `docs/ROADMAP.md`, insertions only (+23 / −0):
  - §G9 "What the G track leaves open": the overlay built into the app (moved up), with the coordination server on
    each hub parked behind it and its open questions as questions;
  - §H7, after "Open (the user's)": the hub coming back after a power cut, parked after the current ten PrivyParty
    games.

## Tests and disclosures
- JVM `B261B262Test` 6: three runs OK. The JVM suite once in a local clone: 64 suites, 438 tests, 0 failures.
- **Two old JVM lines moved, for what B261/B262 change on purpose:**
  - `B243ShownPaceTest.heartbeatWindowResetsEachRead` compares today's two fields (`substringBefore("&shown_over25")`);
  - `B251B252FramePaceTest.theSourceKeepsTodayWithTheSwitchAbsent` reads `framePaceChoice.target?.let { VsyncGrid(`.
- `tests/b262_send_pace` 7: three runs OK.
- The old suites covering the three hub files changed (`native_fec_relay`, `native_stream_heartbeat`,
  `session_review`): 29 suites once, 28 OK. `b71_disc_swap` fails 1 of 21 (a line count in `emulator_manager.py`,
  8 ≠ 6). It fails the same way at HEAD in the clone; not this work.
- First run of my new tests: two expectation errors in my own tests (a 44 ms gap's bucket; the heartbeat whitelist),
  fixed before the counted runs. The whitelist was a real gap: `native_stream_heartbeat.py` now keeps the new
  fields.
- **One command refused:** a `git checkout -- .` in my scratch clone. I copied the changed files over instead.
- **Outside git:** `~/b261_work/`: the clone, gradle temp files, run logs and a copy of the roadmap before the
  insert. Nothing deleted.
- **The redact check:** see `logs/b261_git_status.txt`.
