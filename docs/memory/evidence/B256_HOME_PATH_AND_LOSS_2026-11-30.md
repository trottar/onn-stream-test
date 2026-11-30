---
memory_schema: 1
as_of: 2026-11-30
status: EVIDENCE — session B, queue CD (B256-B260), software only, read line 21:55:50Z. Two hub flags built (absent = today), not adopted; nothing committed; no APK built; no adb, no stream, no unit restarted; the Opal not touched
---

# B256-B260 — why the overlay path plays better at home, the onn's loss burst by burst, flags (2026-11-30)

1. **The hub sends the same way on both paths except the rate** (shown, source and the live 21 lines). FEC (XOR 8+1), packet size 1200, no sender pacing, GOP 15, audio and recovery are the same on both. The overlay path starts at 4000 and climbs about 3 min a rung; the direct path starts at 7000 and steps down only on low fps. The queue's "direct fixed at 7000" is not quite right: it adapts too, but rarely moves.
2. **The two paths ran on different Wi-Fi in the record** (shown by channel; which network is which only the user can say).
   - Every direct session of either device: channel 36 (5180 MHz).
   - The tablet's overlay sessions: channel 48 (5240 MHz) in 139 of 157.
   - The onn's overlay sessions: channel 100 in 45 of 47 (11-12 to 11-14).
3. **Same device, two paths, the tablet** (likely: the network, not the hub's sending).
   - Direct (n 7): 0-0.6 lost a minute after FEC at −38 dBm, but 314-2,765 at −71 to −73 dBm.
   - Overlay (n 104 direct + 53 relayed): 8.5 / 1.0 a minute at −62 / −67 dBm.
   - The onn's overlay sessions (likely away) were no better than at home: late frames 7.26 against 6.94.
4. **The onn's loss at home comes in bursts on a slow link:**
   - 76 % of it in runs of 2-12 s.
   - Windows at a receive rate of 58 Mbps or less lose 170 a minute, against 18-27 at faster rates.
   - The signal sits at −68 to −71 dBm.
   - Tonight's worst stream (21:36Z) ran at 29-58 Mbps for most of its 82 s.
5. **Loss does not follow the keyframe bursts or the pad** (all four of tonight's streams had the pad from the start).
   - It is worst at a stream's start: 94 a minute in the first 15 s, against 17-26 later.
   - It is worst in the evening: 20-23Z 46.7 a minute without tonight, against 5-31 at other hours.
   - It is decided by session: the median is 5.9 a minute, and 10 of 146 sessions hold 60 % of it. Early loss carries on (rank correlation 0.33; heavy starts keep a median of 136 a minute later).
6. **B258 built, absent = today, tested:**
   - `PRIVYHUB_LAN_START_RUNG=5000|5500|6000|floor`, inside the umbrella: a direct session starts lower and climbs by the ladder's rule.
   - `PRIVYHUB_FEC_SCHEME_LAN=xor8_2`: 8+2 FEC on the direct path only. It does not count as an encoder override, so the ladder keeps stepping.
   - Designed, not built: the 4000 rung at home, per-path sender pacing, a longer GOP.
7. **B259:** the pacer's 285-943 drops a minute come from frames arriving in clumps 45-80 ms late (about 6 % of frames).
   - On a clock fitted to the sitting's own histogram, one refresh gives about 540 drops a minute and as many empty beats. The sitting had 381-943.
   - The 60-into-59.94 share is 3.6 a minute, and the release point changes only the delay.
   - Three refreshes would cut the drops to about 186 at +50 ms.
   - The clumps are not the decoder: the long gaps end with codec 10 ms and nothing queued.
8. **On a clean stream they are not loss or error-correction waits either:** 21:38Z had 145 long gaps a minute against 6 loss gaps. Hub sending or Wi-Fi delivery: **not known** (the hub keeps no per-frame send time).
9. **The one sitting:** `handoffs/ONN_HOME_PATH_TASK.md` (written, not run): the onn at home, the same save, E. Direct as today, against the direct path started at 5000, against 8+2 on the direct path, and the overlay path if the user says how.
10. **Tests:**
    - `tests/b258_home_flags` 8, three runs OK. JVM `B259FittedClockTest` 2, three runs OK (on the committed tree).
    - Old suites covering the changed hub files, once, all OK: remote_umbrella, start_rung, b234, b243, impairment, restart_fast (+unlock, +relay), step_in_place, `tools/test_fec_xor8_2.py`, `tools/test_c3_l4_nft_night.py`.
    - The redact check is OK (`native_fec_relay.py` and `SESSION_B_STATUS.txt` already hit at HEAD; the lines added pass).

## B256 — what the hub does by path (shown in source and the live config; a helper read the source, the key lines checked again)

| | direct (LAN) | overlay | where |
|---|---|---|---|
| start rate | 7000 | 4000 (`PRIVYHUB_REMOTE=1` implies `START_RUNG=floor` for overlay sessions only) | `native_stream.py` ~1841, `start_rung.py` 30-31, `remote_umbrella.py` 35, 141-237 |
| rungs | 5000 / 5500 / 6000 / 7000 | 4000 / 5000 / 5500 / 6000 / 7000 | `adaptive_bitrate.py` 57, `remote_ladder.py` 42-43 |
| adapts? | yes, same rules; it starts at the top, so it can only step down | yes, climbs from 4000 | `adaptive_bitrate_live.py` ~942-970 (no path check) |
| step down | fps < 50 or < 57 with queue or loss (≥ 50 a report) on most of 5 reports; never on RTT; loss only with low fps | same | `adaptive_bitrate.py` 64-67, 164-190 |
| step up | one rung after 90 reports with ≥ 85 clean; the step hold blocks a climb after a starved window; ~3 min a rung | same | `adaptive_bitrate_live.py` 205-212, 482-488 |
| encoder | h264_vaapi high, 1280x720 at 60, GOP 15, no B-frames, max frame 90,000 B, CBR at the rung | same | `native_stream_profiles.py` 138-150 |
| keyframe on request | none (the hub cannot force an IDR; the onn's loss guard is off on the tv) | same | `keyframe_request.py`, `LossGuard.kt` |
| FEC | XOR 8+1 (one parity per ≤ 8 packets, ≥ 12.5 %); 8+2 exists, off | same | `native_fec_relay.py` 592-650, 1070-1091 |
| packet size | RTP 1200 | 1200 (the overlay's MTU read for telemetry only) | `native_stream.py` 1502 |
| sender pacing | off (`PRIVYHUB_FEC_PACING_US` unset) | off | `native_fec_relay.py` 60-66 |
| audio | Opus 128 kbps, 10 ms, two copies | same | `audio_codec.py` |
| recovery | hold 950 / stall 400 ms (`LINK_RECOVERY_WAN` unset) | same | `hold_tuning.py`, `link_recovery_wan.py` |
| sockets | relay send 2 MB, no DSCP, no interface bind; the app's 2 MB receive | same | `native_fec_relay.py` 287-310, `RtpH264Receiver.kt` 590 |
| route | straight out the hub's interface | through the overlay's interface (WireGuard over UDP), by the kernel's routes (inferred) | — |

**Same device on both paths:**
- Sources: the table copy (`~/b256_work/sessions_copy.jsonl`, the live table plus tonight's 14 ingested). The heartbeat rows, merged from every copy the hub keeps (`link_frequency_mhz`, `link_rssi_dbm`, `link_rx_mbps`).
- Heartbeats name the device only since B238, so unnamed rows were taken as the session's device.

| device, path | n | channel (sessions) | rssi p50 | rx / tx Mbps p50 | lost a min before / after FEC (`loss_pre/post_fec_per_min`, median) | late frames a min (`stale_per_min`, median) |
|---|---|---|---|---|---|---|
| tablet, direct | 7 (11-19, 11-20) | 36 (7) | −71 | 195 / 87 | 334 / 332 | 2.79 |
| tablet, overlay direct | 104 | 48 (87), 100 (12), 40 (5) | −62.5 | 390 / 195 | 69 / 8.5 | 0.0 |
| tablet, overlay relayed | 53 | 48 (52), 36 (1) | −67 | 292 / 130 | 1.3 / 1.0 | 0.0 |
| onn, direct | 147 | 36 (147) | −68 | 117 / 260 | 11.8 / 6.5 | 6.94 |
| onn, overlay direct | 47 | 100 (45), 36 (1), 132 (1) | −59 | 351 / 325 | 40 / 5.0 | 7.26 |

- **The tablet's direct sessions split by signal:**
  - Two at −38 dBm: 0.6 and 0.0 lost a minute.
  - Five at −71 to −73 dBm: 314-2,765 lost a minute after FEC, nearly all of it unrecovered.
- **The onn's one overlay session on channel 36** (11-22, −13 dBm): 1,124 a minute at 4000. n 1, and the signal reading is odd.
- **Same network or not:**
  - Shown: the direct path was always on channel 36. The overlay sessions that play better were on channel 48 (the tablet) or 100 (the onn), so a different radio, and very likely a different network.
  - Not known from the record: whether channel 48 is the house's Wi-Fi at home or somewhere away. B237 counted every overlay session as "away", which may have hidden overlay play at home. Only the user can say.

**Which differences could explain it, ranked, each with the one run that tests it alone:**
1. **The Wi-Fi network and its radio.**
   - Likely. The direct path's channel-36 link reads −68 to −73 dBm at 29-195 Mbps; the overlay sessions run stronger and faster on other channels. On channel 36 the tablet was clean only when close.
   - Run: the onn on the overlay path at home with the overlay's start held at 7000, so only the network differs.
2. **The overlay's lower rate** (4000 start, a slow climb; the tablet's overlay top was 4000 in 62 of 104). That means fewer packets of airtime on a slow link.
   - Run: the direct path with `PRIVYHUB_LAN_START_RUNG=5000` (built), the same network.
3. **The overlay's route and encapsulation.** No mechanism makes it better: about 80 B more per packet and a longer path.
   - Run: the onn on the overlay path over the hub's own Wi-Fi (once, 11-22: no better; n 1).
4. **Nothing else differs** (FEC, packet size, pacing, GOP, audio, recovery: shown identical).

**What I would have the user change on the Opal** (named, not changed):
- The direct path runs on its 5 GHz radio at channel 36. There the onn reads −68 to −71 dBm and often receives at 29-58 Mbps, and loss rises in the evening.
- Try, one at a time: the Opal and the onn closer, or in line of sight; another 5 GHz channel (the evening rise suggests a shared channel; a channel scan would say); 80 MHz kept, or tried at 40 MHz for a steadier low rate.
- Each change would show in the session table as `link_rssi_p50` up, the heartbeat's `link_rx_mbps` off 29 / 58, and `loss_post_fec_per_min` down.

## B257 — the onn's loss at home, burst by burst

- **Sources:**
  - The onn's 147 direct sessions with heartbeat rows (2-s windows, 509 min): `lost_packets` less `lost_packets_in_resyncs`, and `fec_unrecoverable_groups`, as deltas.
  - The link's fields; the hub's `native_frame_sizes` rows in the same seconds (`frames_ge_40`, `max_packets`).
  - Scripts and pickles in `~/b256_work/`.
- **Bursts, not spread:**
  - 76 % of the loss falls in runs of windows with 20+ lost. Runs last 2 s at the median, 4 s at p90, 12 s at most.
  - Tonight's worst stream (21:36Z, 82 s): 1,788 lost in runs of 6-16 s, 146 unrecoverable groups, a longest gap of 111 packets.
  - Its loss gaps average 7 packets (`video.lost_packets` / `forward_gap_events`); the other three streams average 3.5-3.7.
- **By the link's receive rate** (`link_rx_mbps`):

  | rate | lost / min | unrecoverable / min |
  |---|---|---|
  | ≤ 58 Mbps | 170 | 15.3 |
  | 59-130 | 26.6 | 1.5 |
  | 131-300 | 18.4 | 2.0 |
  | > 300 | 21.8 | 2.8 |

  By signal, −71 to −68 dBm loses 35.3 against 16.9 at −67 to −60.
- **Not the keyframe bursts:** windows with 6-15 frames of 40+ packets lose 21.9 a minute, against 64.4 with none. The hub sent ~820 packets a second throughout.
- **Not the bitrate at home:** every home session ran at 7000 (table `start_rung`, `top_rung`), so it can't be told from home rows.
- **Not the pad connecting:** the pad was joined from the start in all four of tonight's streams, and the first stream at 21:36Z was still the worst. B253's n 2 stands as a coincidence, not a cause.
- **A stream's start:** 94 a minute in the first 15 s, 24 at 15-60 s, 17-26 after.
- **The evening:** 20-23Z 46.7 a minute without tonight, 64.8 with it; 5-31 at other hours. Likely the channel's evening load; not known.
- **The other device:** no onn session at home overlapped a named tablet stream. Older rows are unnamed: not known.
- **Decided in the first seconds? Partly:**
  - Loss at 15-45 s against loss after 60 s: Spearman 0.33 (57 sessions).
  - Starts of 60+ a minute (n 4) keep a median of 136 later. Starts under 10 (n 47) keep 3.7.
  - The link's rate early and late: Spearman 0.73.
  - The median session loses 5.9 a minute, and the 10 worst of 146 hold 60 % of all loss.
- **Back out and back in** (part 3, 21:34-21:38Z):
  - On the hub: a stream stop and start (a new encoder at 7000, a new relay with its scheme read again, new RTP sequence).
  - In the app: a new activity, decoder and receive socket.
  - The onn's Wi-Fi stays associated; nothing in the link is reset by us.
  - The first stream had a receive rate of 29 Mbps in 15 of 37 windows; the second in 4 of 67. Loss was 1,544 against 48.
  - Likely the link's own state changed in those 2 minutes, not anything the back-out did: n 1.

## B258 — what the hub can send differently at home

| | built? | on the air | cost | how the table shows it worked |
|---|---|---|---|---|
| `PRIVYHUB_LAN_START_RUNG=5000` (5500 / 6000 / floor), inside `PRIVYHUB_REMOTE=1`; ignored with an explicit `PRIVYHUB_START_RUNG` | **built**, `remote_umbrella.py` | 29 % fewer video packets at the start; it climbs a rung after ~3 min clean | a softer picture until it climbs; none in delay | `start_rung` 5000, `rung_s`; `loss_pre/post_fec_per_min`, unrecoverable groups, late frames down |
| `PRIVYHUB_FEC_SCHEME_LAN=xor8_2` (direct path only; not an encoder override) | **built**, `native_fec_relay.py` | a second parity a group (+12.5 % packets); recovers any 2 losses of 8. Tonight's gaps average 3.5-7 packets, so it helps partly. | more airtime on a slow link; ≤ 1 group of hold | `loss_post_fec_per_min` against `loss_pre`, unrecoverable groups down; relay status `scheme_source: lan_env` |
| the direct path on the remote adaptation | in effect the start rung above; the 4000 rung on the LAN is **designed** (G5-S3 passed 4000 on transport for the overlay only; needs the LAN list in `start_rung.py` and the policy's ladder) | as the start rung, plus 4000 | as above, softer | as above |
| sender pacing within a frame | **exists**: `PRIVYHUB_FEC_PACING_US`, global, off. It spaces a frame's packets N µs apart within an 8 ms budget. A per-path variant is **designed**: hook `NativeVideoFecRelay.start`, which has the client. | smooths a 74-packet keyframe from back-to-back to ≤ 8 ms | up to 8 ms on large frames | loss in windows with `frames_ge_40` against without; `press_to_shown` + ≤ 8 ms |
| a longer GOP, keyframes on request | **designed, not recommended now**: the hub cannot force an IDR (only a new encoder can), and with the tv's loss guard off a longer GOP makes a loss's damage last longer | fewer keyframe bursts | longer smears after a loss | — |

## B259 — the pacer's own drops

- **The sitting** (`frame_pace` per report): one refresh 381 / 383 (clean) and 692 / 943 (lossy) drops / empty beats a minute; two refreshes 285 / 299.
  - Drops ≈ empty beats each time: a frame comes too late for its beat, then arrives with the next ones and is dropped to catch up.
- **The cause, shown:**
  - The unpaced part's decode-out gaps are 4.6 % at 50-100 ms (`shown_pace.hist` [6682, 1255, 285, 399, 6], the 21:32:28 report). B252's made-up clock had 0.7 %.
  - Every long gap ends with an idle decoder: slow-event rows with `output_gap_ms` ≥ 50 show `codec_ms` p50 10, `feed_delay_ms` 0, `app_queue_depth` 0, `rx_to_decode_ms` 11-12.
  - On the clean stream (21:38Z) there were 145 such gaps a minute against 10 FEC holds and 6 loss gaps.
  - So the frames reach the app late in clumps. Hub sending or Wi-Fi delivery: **not known**. A per-frame send-time row on the hub would settle it (not built).
- **The fitted clock:** 60 fps, 0-10 ms jitter, 6 % of frames 45-80 ms late. Fit error 0.064 against the sitting's shares (`~/b256_work/scripts/pace_sim.py`; JVM `B259FittedClockTest` on the real `FramePace`).

  | target | drops / min | empty beats / min | added delay p50 |
  |---|---|---|---|
  | 1 | 542 | 539 | 16.7 ms |
  | 2 | 358 | 354 | 33.4 ms |
  | 3 | 186 | 182 | 50 ms |

  - A "drop only when the buffer stayed over target for 0.5 s" rule: about 100 a minute at about 50 ms p50 (simulation only, not built).
  - The 59.94-against-60 share: 3.6 a minute.
  - The release point (80 % of a period ahead) changes the delay, not the counts.
- **What would help:** removing the clumps upstream, then target 1 as today. A bigger target trades 16.7 ms a step.

## The rest
- **Outside git:** `~/b256_work/` (the table copy, the merged rows, scripts, the simulation, a fresh clone for the JVM test, gradle temp files). Nothing deleted. One command was refused: changing the earlier clone in `~/b251_work/` (a stash and checkout); a fresh clone was made instead.
