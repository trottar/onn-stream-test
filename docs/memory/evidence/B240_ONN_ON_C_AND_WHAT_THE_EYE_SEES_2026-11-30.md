---
memory_schema: 1
as_of: 2026-11-30
status: EVIDENCE — queue BZ (B240-B243), session B, software only. Read line 05:50:15Z, limit 07:20:15Z. Nothing adopted; nothing committed; nothing installed; no APK built; no unit restarted; no adb.
---

# B240-B243 — the onn on C: why it looked bad, as far as the record carries it; a measure of what the eye sees (2026-11-30)

1. **Why it looked bad: likely C, through one change, the loss guard.** C is the onn's first build since 10-29 with the client loss guard on by default (B27, with B29's quiet guard).
   - **Shown:** in that session the guard froze the picture 9 times, holding 99 frames, the longest hold 424 ms (report `loss_guard_episodes`, `loss_guard_frames_held`, `loss_guard_max_hold_ms`).
   - **Shown:** all 328 of the onn's reports on its builds from 10-30 to 11-26 carry no guard key, so on those builds the same losses showed as a brief smear instead (TRIP-PREP §3).
   - **Missing:** when each hold happened (the report keeps counts only), and a run of C with the guard off.
2. **The losses themselves were ordinary for the onn at home.** FEC groups it could not recover: 10.0 per 10 min, against a median of 13.9 (n 21). Lost packets: 3.2 a minute, against 9.3.
3. **Everything else places C inside the onn's own spread** (home, 5 min or more, pinned build, n 21): 59.66 fps rendered; 3.8 % of 2-s rows under 58 fps (p90 7.8 %); 9 of its 16 largest gaps over 100 ms (median 6); drops, codec spikes, queue and audio as usual.
   - Late frames, 4.79 a minute, sit at the edge (p90 4.50).
   - **The queue's own comparison set (PS2, home, one pad, 5 min or more, pinned) is empty: not known.**
   - Against the 13 PS2 one-pad sessions (all away), C has more slow 2-s rows and three gaps over 250 ms; that is outside all 13.
4. **The "two pauses" are one event: the SAVE at the end** (+532 s). The hub's state save stalled the picture 522 ms (game log "state save … (stall)"; recovery `client_stall` + `desync_pause`). That is also the 526 ms longest gap. Not the build.
5. **The game on the hub: not shown to be worse.**
   - The hub was on time: it sent 58 or more frames in every second but the first and the last.
   - Load 2.64, 58.6 °C, encoder 36.7 % CPU: all within the home range.
   - The frames kept their size (13.7 packets a frame); no second was mostly tiny frames.
   - PCSX2 compiled 13.3 VU programs a minute. That is high, but inside the range of the 34 pinned PS2 sessions (up to 20.6).
   - **The hub records no emulator speed:** PCSX2 logs its target rate only when the video mode changes, and the host samples do not watch PCSX2.
6. **"The onn as always" is partly true.** On every count but the guard's, C's session sits in the onn's spread. Whether the eye sees the frames the onn drops was measured nowhere. B243 adds that measure.
7. **B242, what C changes on the TV screen with every property empty:**
   - In the committed diff `6595152b` → `60cfd801`, everything is inert on the decode-to-display path: null hooks (one volatile read a frame); B238's fields, once a report or every 2 s; hooks whose defaults are the code they replaced.
   - **Not provably inert: B27's guard default and B29.** They are missing from the pinned APK, which was built from a separate tree without them (`b90_2026-11-11/diffs_apply_in_order.txt`), and present in C. So `6595152b` is the pinned build's commit only in part.
8. **B243** (flags absent; no APK built):
   - `debug.privyhub.shown_pace=1`: the app's histogram of the time between frames handed to the screen, and the display refreshes missed, per session and per heartbeat.
   - `PRIVYHUB_SHOWN_PACE=1`: the hub's per-second count of frames under 400 bytes (what an unchanged picture encodes to), and the heartbeat keeps the app's window.
   - The table and the review read both. With the flags absent, everything is today's, tested against the commit before.
9. **The one run that would settle it** (session A, pre-registered, below): build D from this queue's commit, then the same save on the onn in three 5-minute parts, in an order you are not told:
   - D with `debug.privyhub.loss_guard=0` (C as the pinned build behaves);
   - D as built (C);
   - the pinned `ca53df0d…`.

   The guard is the cause if the guard-on part, and only that part, shows the holds, the missed refreshes and your "frame drops".
10. **Tests:**
    - New: 6 JVM and 3 Python, OK in three runs each.
    - Old, once: JVM 407 tests (59 suites) OK; 49 of 53 Python suites OK.
    - Three of the failures also fail at HEAD (`b71_disc_swap`, `input_hold_b8`, `test_c3_f1_recovery_restart`).
    - The fourth was BY's own `b238_one_build`, which took HEAD as "the old hub". It is now pinned to `8d2d101f` and OK.

## B240 — that session against the onn's own

C's session `20261130T020600Z-ps2` (PS2, home, one pad, 539 s; app `60cfd801`). Its rows come from the live logs; there is no raw copy yet, and the 16:37Z catch-up makes one.
- The comparison sets are the onn's play sessions on the pinned build, from HOME-12V's install at 2026-11-11T07:34Z to C's install:
  - **home, 5 min or more: n 21**;
  - **PS2 one pad, 5 min or more: n 13** (all away, direct; two of them the same game as C);
  - **PS2, home, one pad, 5 min or more: n 0**.
- The rule: **differs** = outside every comparable; **edge** = beyond p90 / p10; **no** = within p10-p90.
- The script is `b240_2026-11-30/b240_compare.py`, run on a copy of the table with C's row (`~/b240_work/table.jsonl`; the live table untouched).

| measure (file, field) | C | home 5 min+: p10 / p50 / p90 (n 21) | C vs home | PS2 one pad: p50 (n 13) | C vs PS2 one pad |
|---|---|---|---|---|---|
| 2-s rows under 58 fps (heartbeat `rendered_frames` / `elapsed_ms`) | 3.8 % | 0.7 / 2.4 / 7.8 % | no | 0.9 % | **differs** |
| 2-s rows under 50 fps | 0.8 % | 0 / 0 / 4.0 % | no | 0 % | **differs** |
| lowest 2-s rate | 47.2 | 21.8 / 52.0 / 57.2 | no | 54.8 | no |
| rendered fps (`decoder.rendered_frames` / length) | 59.66 | 57.6 / 59.83 / 59.9 | no | 59.83 | edge |
| longest output gap ms (`decoder.max_output_gap_ms`) | 526 (the SAVE) | 111 / 152 / 3,282 | no | 149 | edge |
| 16 largest gaps over 100 / over 250 ms (`slow_events_top_gap`) | 9 / 3 | 6 / 0 (p90 16 / 10) | no / no | 1 / 0 | edge / **differs** |
| late frames a minute (`decoder.stale_output_drops`) | 4.79 | 1.27 / 2.65 / 4.50 | **edge** | 2.73 | no |
| decoder drops per 10 min (`decoder.dropped_frames`) | 7.8 | 4.1 / 12.3 / 20.5 | no | 10.5 | edge |
| video drops per 10 min (`video.dropped_frames`) | 11.1 | 4.1 / 17.7 / 62.4 | no | 41.1 | edge |
| codec spikes ≥ 50 / ≥ 80 ms a minute (`decoder.spike_50_ms` / `spike_80_ms`) | 6.35 / 2.56 | 3.63 / 1.81 (p90 6.67 / 3.58) | no | 4.2 / 1.76 | no |
| longest codec time ms; most in flight; queue max | 122; 11; 4 | 136; 11; 4 | no | 128; 11; 4 | no |
| share of frames received-to-shown ≥ 40 ms (`rx_to_output_histogram_ms`) | 0.16 % | 0.1 / 0.1 / 0.3 % | no | 0.2 % | no |
| audio underruns per 10 min (`audio.underruns`) | 40 | 33 / 65 / 3,511 | no | 62 | edge |
| lost packets a minute (`video.lost_packets`) | 3.2 | 1.1 / 9.3 / 165 | no | 9.4 | no |
| FEC groups not recovered per 10 min (`video.fec_unrecoverable_groups`) | 10.0 | 3.8 / 13.9 / 36.0 | no | 22.4 | edge |
| **loss guard: holds / frames held / longest hold** (`loss_guard_episodes` / `_frames_held` / `_max_hold_ms`) | **9 / 99 / 424 ms** | **no key in any (the guard off)** | **not known as a place: new** | no key | new |
| stall signals sent per 10 min (`stall_signal_stalls_sent`) | 5.6 | 0 / 0.63 / 207 | no | 0 | edge |
| round trip | not recorded at home (no WAN row on the LAN) | — | not known | 84 ms (away) | not known |
| pauses (recovery log) | one event, counted twice (below) | 0 / 0 / 2.7 per 10 min | no | 0 | edge |
| the hub: seconds under 58 frames sent (`native_frame_sizes.jsonl` `frames`) | 0.4 % (the first and last second) | 0.3 / 0.6 / 2.7 % | no | 0.3 % | no |

**C's slow moments** (seconds into the session):
- 2-s rows under 58 fps (heartbeat): 3 s 56.0, 9 s 47.4, 17 s 56.4, 138 s 52.7, 157 s 53.1, 237 s 57.8, 445 s 52.1, 517 s 52.2, 531 s 47.2.
- The 16 largest gaps (`slow_events_top_gap`), in ms: 532 s 526, 517 s 257, 155 s 255, 138 s 228, 444 s 218, then nine of 99-133, then 89-92.
- The slow rows and the large gaps fall at the same moments (138, 155-157, 444-445, 517, 531-532 s). The guard's holds are not timed in the report, so whether these are its holds is **likely, not shown**.

**The pauses** (`native_stream_recovery.log`), one event:
- +532.0 s `state_saved`; +532.1 s `client_stall` (age 522 ms) and `desync_pause` (trigger `client_stall`); +533.0 s `input_release` (why loss, via `stall_end`); +533.1 s `resumed`.
- The game log at the same moment: "PS2 state save: slot 9 … ok (stall)". **It is the SAVE**: the table's `pauses_n` counts `client_stall` and `desync_pause` as two.
- The user's own pause menu is in the game log (02:15:00Z), not in the recovery log.

## B241 — was the game smooth on the hub?

| | C | home 5 min+ (n 21) p50 | PS2 one pad (n 13) p50 | verdict |
|---|---|---|---|---|
| hub load1 max (host samples `loadavg`) | 2.64 | 3.21 | 3.75 | no |
| hub °C max (`host_thermal_c`) | 58.6 | 58.1 | 66.4 | no |
| encoder CPU % p50 (`procs.encoder.cpu_pct`) | 36.7 | 36.8 | 36.6 | no |
| emulator CPU % | **not recorded**: the host samples watch `encoder`, `fec_relay`, `audio_ffmpeg` only (not PCSX2) | 33.8 (RetroArch sessions) | — | not known |
| mean packets a frame (frame-size rows `mean_packets`) | 13.66 | 13.71 | 10.17 (away, lower rungs) | no |
| seconds with a mean under 2 packets a frame | 0 | 0 | 0 | no sign of unchanged pictures (a crude sign: per second only) |
| PCSX2 VU programs compiled a minute (its own log, "microVU… Cached Prog") | 13.3 | — | 0.14 | high, but within the 34 pinned PS2 sessions of 2 min or more (top eight 6.0-20.6); the same game away: 0.45 and 9.17 |
| PCSX2 branch stalls / VIF unpack compiles a minute | 1.6 / 5.2 | — | 0 / 2.0 | as above |

**What the hub records about the emulator's speed today:**
- PCSX2's own log: "Frame rate: 59.94, target speed: 1" only when the video mode changes (four times in this launch). No running speed and no frame-time lines.
- PINE (the save / load interface): no speed command.
- RetroArch's network commands: status only.
- The host samples: no PCSX2 process.
- The capture sends 60 pictures a second whatever the emulator draws.

**So:** a slow emulator is invisible in today's logs, except as unchanged pictures, which nothing counts per frame. B243's hub count is the first such sign.

## B242 — what C changes that the TV screen runs (every debug property empty)

**The committed diff `6595152b` → `60cfd801`** (9 app files on the TV path):

| change | file:line (at `60cfd801`) | runs | could it move when a frame is shown? |
|---|---|---|---|
| `onRendered` hook (B234) | `AvcLowLatencyDecoder.kt:72, 898` | per frame | a volatile read of null; the call and its arguments skipped. **Inert** |
| `onAccessUnitRtp` hook; the receive time held in a local (the same value) | `RtpH264Receiver.kt:102, 2395-2401` | per access unit | a volatile read of null. **Inert** |
| `pressTiming` null in the sender (note, stamp, tag reader) | `NativeControllerSender.kt:99, 261, 459, 643, 653, 698-703, 757` | per input event / send loop | packet bytes identical (`stamp?.first ?: 0`, `?: nanoTime`); not on the display path. **Inert** |
| `writePlayerState` | `NativeControllerSender.kt:786-` | touch only (the onn has none) | **not run on the onn** |
| `open class` and ten hooks whose defaults are the replaced code (orientation, layer, pointer guard, pads, players opened, system, widescreen, released, paused preview, handheld report) | `NativeStreamActivity.kt:4764-4796` and their call sites | once a session / at a pause / at touch | a virtual call returning the same value. **Inert** |
| B238: `app_version`, `device_class`, `screen`, `debug_properties` in the report | `NativeStreamActivity.kt:1575-1579` | once a report (at the end) | 21 property reads by reflection, after play. **Inert** |
| B238: three fields in the heartbeat; `identityDeviceClass` (one feature lookup, once) | `NativeStreamActivity.kt:3037` | every 2 s, on the heartbeat's own path | a short string and `URLEncoder`; not on the decoder's thread. **Inert to the display path** (not measured on the onn) |
| `pressTiming` lazy null | `NativeStreamActivity.kt:2825` | once (a property read) | **Inert** |
| the game-screen choice and the launch suffix | `MainActivity.kt` (`useHandheldGameScreen`), `HandheldInput.kt:128` | once at launch | the onn has no touchscreen: the TV screen, suffix "" (C's report: `screen` "tv"). **Inert** |
| `PlayerPrompt` | `PlayerPrompt.kt` | handheld only | **not run on the onn** |
| the Diagnostics title; the manifest's new (not exported) activity | `DiagnosticsActivity.kt`, `AndroidManifest.xml` | not during play | **Inert** |

**Not in that diff, but in C against the pinned APK** (the pinned APK's tree left these out):
- **B27, the loss guard on unless `0`** (`LossGuard.kt:34-42`, `LossGuardFlag.parse`; created at `NativeStreamActivity.kt:2823`, set on the receiver at :873, used at `RtpH264Receiver.kt:2285, 2370, 2448`).
  - Runs per access unit, after any loss.
  - **It holds frames from the screen** until a clean reference: in C's session 99 frames in 9 holds, up to 424 ms.
  - **NOT INERT: it changes what is shown.**
- **B29, the quiet guard** (`LossGuard.kt` `tick`, `holdingAgeMs`; `StallSignal.kt`; `NativeStreamActivity.kt:2594`). With the guard off it is the old monitor byte for byte (B29's proof). With the guard on, a hold with frames still arriving sends no stall signal. **Not inert with the guard on.**
- The record:
  - B90's tree check (`b90_2026-11-11/diffs_apply_in_order.txt`): "the APK tree … vs the working tree's client: only B27 / B29's files differ (LossGuard, NativeStreamActivity, StallSignal and their tests)";
  - TRIP-PREP (`TRIP_PREP_2026-10-29.md` §3): `fcd924c2…` "lacks the loss guard's default (B27) and the quiet guard (B29)";
  - every onn report 10-30 → 11-26 (328) has no `loss_guard_mode`; C's has "guard";
  - the tablet, whose builds came from git, has had the guard in 284 of its 286 reports and is clean.

## B243 — a measure of what the eye sees (no APK built)

**What the reports already hold** (no histogram of the time between frames shown):
- the 16 largest output gaps with when (`slow_events_top_gap`) and the longest (`max_output_gap_ms`);
- every frame of 50 ms or more from receive to decode (`slow_events_ge_50_ms`, column `output_gap_ms`);
- receive-to-shown in 20-ms bins (`rx_to_output_histogram_ms`, a latency, not a pace);
- the heartbeat's cumulative `rendered_frames` (a 2-s rate);
- the guard's counts, untimed.

| side | switch (absent = today) | what | where |
|---|---|---|---|
| app | `debug.privyhub.shown_pace=1` | each frame released to the screen (the decoder's `releaseOutputBuffer(index, now)`; the panel's own scan-out is not visible to the app) is a point. Between points: up to 20 / 20-33 / 33-50 / 50-100 / over 100 ms; the refreshes missed at the display's own rate (`refreshRate`, else 60 Hz): each gap's whole periods beyond the first; gaps over 2 s counted as pauses, not late frames | `ShownPace.kt` (new); `AvcLowLatencyDecoder.kt` `onShown` (null); `NativeStreamActivity.kt` (both decoder builds, the report `shown_pace`, the heartbeat `shown_hist` / `shown_missed`); `BuildIdentity.DEBUG_PROPERTIES` +1 |
| hub | `PRIVYHUB_SHOWN_PACE=1` | `small_frames` in each 1-s frame-size row (frames under 400 bytes: an unchanged picture's size; a near-still scene can be as small, so a sign, not a proof); the heartbeat keeps `shown_hist` (five ints) and `shown_missed`, each checked | `companion/native_fec_relay.py`; `companion/games/native_stream_heartbeat.py`, `companion/plugins/games.py` (the keeper copies both logs) |
| table | — | `shown_hist`, `shown_over_50_share`, `shown_missed_per_min`, `shown_max_gap_ms`, `hub_small_frames_per_min`, `hub_small_frames_max_per_s`; the review scores `shown_missed_per_min` and `hub_small_frames_per_min` when present | `tools/session_review.py` |

**The emulator's own speed:** not added. No log line or interface gives it while running (B241). The hub's small-frame count is the sign the hub can see.

**Tests:**
- `B243ShownPaceTest.kt` (6): absent is null; the hook null and every use guarded; the buckets and missed refreshes at 60 Hz; a pause is not late; the heartbeat window resets; an unreadable rate is 60 Hz.
- `tests/b243_shown_pace/test_shown_pace_hub.py` (3):
  - the relay's rows with the flag absent equal the pre-B243 relay's (`a594ce6f`, from git) exactly, and with it on add only `small_frames`;
  - the heartbeat rows likewise (malformed values dropped);
  - the table and review read the fields when present and leave them empty when not.

## The one run that settles it (for session A; pre-register this section's rows and hash them before any install)

- **Build D** from this queue's commit (C + B243), versionName clean.
- **The onn, at home, one pad, the same PS2 save** (the user's pick: the game and place where C looked bad), with `PRIVYHUB_SHOWN_PACE=1` on the hub (one restart, no game running) and `debug.privyhub.shown_pace=1` on the onn. Three parts of 5 minutes, in an order drawn before the run and not told to the user:
  - **A** D with `debug.privyhub.loss_guard=0`;
  - **B** D as built;
  - **P** the pinned `ca53df0d…` (no shown-pace: the user's word and the counts only).
- **Each part:** the user's one line ("smooth" / "frame drops"); the report's guard counts, `shown_pace` (missed refreshes a minute, share over 50 ms), `small_frames` a minute, and the counts in the B240 table.
- **The guard is the cause** if part B, and only part B:
  - has the user's "frame drops";
  - has guard holds;
  - has missed refreshes over 2× part A's.

  **Not the guard** if A and B read alike, to the eye and in the counts.
- **After:** the pinned build back on the onn (`install -r -d`), the property and the flag off. The pin does not move in this run.

## Files

- **Changed:**
  - `tools/session_review.py`;
  - `companion/native_fec_relay.py`, `companion/games/native_stream_heartbeat.py`, `companion/plugins/games.py`;
  - `PrivyHub/app/src/main/java/streaming/AvcLowLatencyDecoder.kt`, `NativeStreamActivity.kt`, `BuildIdentity.kt`;
  - `tests/b238_one_build/test_identity_hub.py` (pinned to `8d2d101f`).
- **New:** `ShownPace.kt`, `B243ShownPaceTest.kt`, `tests/b243_shown_pace/`, `b240_2026-11-30/b240_compare.py`, this record.
- **Outside git:** `~/b240_work/` (the table copy with C's row, the comparison's output, the old-suite list, TMPDIR leftovers). Nothing deleted.
