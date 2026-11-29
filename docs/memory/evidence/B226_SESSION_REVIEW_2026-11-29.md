---
memory_schema: 1
as_of: 2026-11-29
status: EVIDENCE — queue BV (B226-B231), session B, software only. Read line 17:33:42Z, limit 19:33:42Z. Nothing adopted; nothing committed; nothing installed.
---

# B226-B231 — every session the hub kept, one table, a standing review (2026-11-29)

## The answer (fifteen lines)

1. **How good:** 346 play sessions, 24.2 h, 2026-11-03 → 11-29. Late frames (decoded by the onn over 60 ms after they arrived, then thrown away): median **2.45 a minute, p90 12.6**. 59 are bad (≥ 10 a minute or ≥ 10 % starved windows), but only **2 of the 84 that ran 5 min or more**. Pads and presses are recorded only from 11-03, so the 721 earlier streams (136.7 h) are "not known" and left out.
2. **Trend: better away from home, flat at home.** Away: median late frames 6.82 a minute in W46, 0.0 in W47 and W48 (p90 21.2 → 1.3 → 1.0). Home: 6.7 / 8.9 / 6.8 / 4.3 in W45-W48.
3. **What separates bad from good:** where you play (home 27 % bad, against away 12 % direct and 6 % relayed; home always runs at 7000, away starts at the 720p 4000 floor); pads (PS2 away: one pad median 0.0, two 6.3, three or four 15.6-15.9, **all 3 of the 3-4-pad sessions bad, too few to be sure**); length (58 % of late frames fall in a session's first 10 s, so short sessions look worse per minute). The hub's load, the hub's heat, the onn's thermal status (0 in every session) and the link's signal do not separate them.
4. **Shown, the hub was on time in every play session:** it sent ≥ 58 frames in 95 % of its seconds in 346 of 346. The capture duplicated 56 and dropped 3 of 6.0 M frames. Per-frame timing is not recorded; B230's stamps would settle it.
5. **Shown, the lateness is on the onn:** 83 % of the late frames kept are the onn's hardware decoder itself being slow (`codec_ms` 40-66 ms with 3-6 frames in flight), not frames queueing. Bad sessions: 42 the onn, 17 the link, 0 the hub. Test: B230's per-stage stamps.
6. **Shown, the live ladder never reads late frames:** since 11-03 it stepped up 171 times and down once. On 11-26 it climbed 4000 → 7000 while 36 of 137 windows were starved. The step-down rule for starved windows is built but its flag (`PRIVYHUB_WAN_ADAPTATION`) is absent.
7. **Likely, more pads make the onn later.** Missing: the same room and rung with one pad against four. On 11-26 the round trip p50 was 122 ms (other direct sessions 50-61) and audio underruns 234 per 10 min (play median 35). Test: one 20-min PS2 session held at 4000 with four pads, then with one.
8. **Not known, why the onn's decoder slowed on 11-26 from 07:22:** the step to 6000/7000 and the heavier play (pad presses ×10 from 07:20) came together. Test: four pads held at 5000 for 20 min.
9. **Shown, 11-22 19:27Z was the link:** loss after FEC 1,124 a minute, round trip p50 793 ms, 19 pauses, already at the 4000 floor.
10. **The five pauses of 11-26:** three were the app leaving (two Home / leave presses on PS2, one pad system key on GameCube), shown. Two GameCube pauses at 07:39:20 and 07:39:22 are likely the app leaving; the client sent no row after 07:39:19, so not proven.
11. **Already lost:** 2-s rows from 10-22 to 11-02 (except 10-24). All pad and press records before 11-03. The keeper's 30 days start dropping 11-03 on 12-03. Keeping a play hour's rows costs 0.30 MB gzipped (≈ 100 MB a year).
12. **The standing review:** `tools/session_review.py catchup` runs daily (timer written, **not installed**). `review` after every session sits behind `PRIVYHUB_SESSION_REVIEW=1` (absent). Each review scores the session against the history so far, writes one plain line and proposals with their sessions, and adopts nothing.
13. Its first proposal (pad count, n=6 against 177): **PS2 with three or four pads: hold the ladder at its start rung**. A lower rung needs a new rung. Not adopted.
14. The tool's rules, tests, unit files and every table are below. Every number names its file and field.
15. "Shown / likely / not known" are used as the queue defines them.

## What Cowork read, checked

| Cowork's line | The record | Verdict |
|---|---|---|
| `wan_sessions.jsonl` 299 rows since 10-16, 69 with ≥ 30 windows | 390 rows (first `closed_unix_s` 2026-10-16T22:45Z, last 2026-11-29T09:18Z), 71 with `windows` ≥ 30 | not reproduced (more rows now, or another filter) |
| PS2 closed 07:35Z: `stale_per_min` 23.96, the highest; median 1.6, p90 7.0 | 23.96, the highest of the 71; median 1.56, p90 6.18 (nearest-rank) | confirmed but p90 |
| 36 of 142 windows starved | `window_counts.starved` 36 of `windows` **137** | 36 confirmed; 137, not 142 |
| `queue_depth` max 4, `rtt_ms` p50 122 (others 50-51), loss ordinary, path direct | max 4 (`trend` +4); p50 122.0; 11-22 to 11-25 direct rows 50-61; `loss_per_min_post_fec` 5.61; `overlay_path` direct | confirmed |
| ladder 4000 → 5000 → 5500 → 6000 → 7000, no step down | keeper `rung_history` 07:14:11, 07:18:16, 07:21:24, 07:24:38, all up | confirmed |
| other bad rows 10-31 03:32Z, 11-22 19:57Z (rtt p50 793), 11-13 / 11-14 | 22.64 / 18.02 (793.0) / 5-7.6 | confirmed (10-31 is before pads were recorded: "not known" play) |
| five `client_stall`, three `surface_lost` | `native_stream_recovery.log` (keeper copy of 11-26): 07:15:20, 07:15:52, 07:38:42, 07:39:19, 07:39:22; 07:15:26, 07:16:05, 07:38:54 | confirmed |
| heartbeat held ~20 min, older 2-s rows may be gone | the live file holds ~15 min, but 3 rotations go back to 11-23 and the keeper has every row since 11-03 | partly: gone only before 11-03 (below) |
| > 1,100 per-session logs since September, many Code's | 1,195 per-session game logs; 815 launches with no stream (bench, solo-less, launch checks) | confirmed |

## B226 — the table

`tools/session_review.py ingest` writes **`logs/session_review/sessions.jsonl`** (git-ignored by `.gitignore` line 2,
`logs/`), schema `privyhub_session_review_row_v1`, one row per session, appended. It takes ~21 s at nice 19 / idle I/O
over the whole record. Run again, it adds only sessions whose id (UTC start + system) is not in the table. A session
that ended under 10 min ago waits (`--settle-min`) so that the keeper's row can land first. Rows now: **2,308**.

**Sessions come from:** every client end-of-session report (`logs/games/decoder_sessions/*.json`, 1,469, from
2026-09-15). Heartbeat runs that no report covers (an app that left without reporting; 23 rows, one of them play: the
11-26 GameCube). Game logs that no stream joined (815, "launch only").

**The play rule (every statistic uses play only):** a stream the onn reported, at least 60 s long, at least one pad
joined (heartbeat `players_joined` max, or the report's `players_joined` / `pad_slots`), and pad input seen (the
heartbeat's `updates_by_player` sum rose; with no heartbeat rows, the report's `controller.motion_events` > 0). Not
play: under 60 s (416), no pad joined (3), no pad input, i.e. unattended (7), launch only (815). Not known: no pad
count anywhere before 2026-11-03 (721). Code's bench and launch checks have no stream, so they are "launch only". Its
unattended stream runs have no pad input.

**Fields and sources:** start / end / length are the report's `received_at_utc` − `duration_ms`. The system and pads
come from the keeper's `sessions.jsonl` (`system` / `core`, matched on its `end_utc` ± 15 s), else the game log's name.
The path is wan `overlay_path`, else keeper `path_class`. The profile is the report's `encoder_gop_frames` /
`fec_group_size` / `host_alpha` / `capture_backend` (one value in all play: gop15 fec8 alpha0.7 x11grab_window).
Rungs are keeper `start_rung` + `rung_history`: seconds per rung, every step, steps up and down. Stale drops per
minute are report `decoder.stale_output_drops` / length, with wan `stale_per_min` beside it. **The report counts only
its last decoder (a per-instance counter, `AvcLowLatencyDecoder.kt:131`; a surface return builds a new one), so after a surface return the wan figure is the full one: 11-26 PS2 15.92 against 23.96. The two
agree for most of the 177 sessions that have both (median difference 0.0).** The starved share is wan
`window_counts.starved` / `windows`; the wan row is matched on closed within −60/+180 s (reports × 2 s within 25 %),
or up to 30 min later before the next start (within 10 %), one to one, 354 of 390 matched. The decoder queue max is
report `decoder.max_queue_depth`, with wan `queue_depth.max` beside it. Round trip is wan `rtt_ms` p50/p95, else the
keeper's. Loss before / after FEC is wan `packet_loss_per_min`, else the report's `video.lost_packets` (+
`fec_recovered_packets`) per minute. Audio underruns are report `audio.underruns`. Pauses by kind are counted from
`native_stream_recovery.log` events in the session (`desync_pause:<trigger>`, `client_stall`,
`surface_lost:<reason>`, `input_release:<why>` = input holds, `gave_up_saved`, `encoder_restart`). Controller
silences are `native_stream_ctrl_gaps.log` `gap_ms`. The hub's load / heat / encoder and emulator CPU are
`host_resource_samples.jsonl` `loadavg[0]`, `host_thermal_c`, `procs.*.cpu_pct`. The hub's sent frame rate is
`native_frame_sizes.jsonl` `frames` per 1-s row (p50, p05). Send-call times are wan `sender_pacing`. The onn's
thermal status is heartbeat `thermal_status` max, else report `thermal.status_max`. The link is heartbeat
`link_rssi_dbm` p50 / min and `link_tx_mbps`. **The emulator's speed is not recorded at the hub: the field is always
empty.** Every 2-s / 1-s / 30-s stream is read from the live file, its `stream_log_archive` rotations, the keeper's
chunk copies (`~/privyhub_diag/<day>/raw/games__<log>/`) and two older scratch copies on the hub, de-duplicated on
time and sequence. **No row holds a pad id, title, game id or game path:** pads are counted, the capture description
is never read, and `wan_closed_utc` is a time.

### What the record has already lost, and what to keep

| data | where it lives | how long | lost |
|---|---|---|---|
| 2-s heartbeat rows | `logs/games/native_stream_heartbeat.log` + 3 × 4 MB rotations (oldest now 2026-11-23T07:35Z, ~6 days); the keeper's copies since 2026-11-03; scratch copies 2026-09-20 → 10-22T04:26Z and 10-24 19:27-21:21Z | the keeper's day folders are removed after 30 days: **11-03 goes on 2026-12-03** | **2026-10-22 → 11-02 (except 10-24)**: those sessions have the client report and wan row only (summaries) |
| pad count and presses | heartbeat `players_joined` / `updates_by_player`, report `players_joined`, recovery `pad_slots` | from 2026-11-03 only (the first `pad_slots` event 2026-11-03T01:50Z) | **every session before 11-03**: 721 streams ≥ 60 s cannot be called play or not |
| 1-s frame sizes, 30-s host samples, ladder rows, control gaps | 3 rotations each in `logs/games/stream_log_archive` (frame sizes back to ~11-22, host to ~11-01, ladder to ~11-20); the keeper since 11-03 | 30 days in the keeper | before 11-03 (host before ~10-29) |
| recovery events | live + 2 × 1 MB rotations, back to 2026-09-20 now | the next rotation drops 09-20 → 11-07 (the keeper holds 11-03 on) | 09-20 → 11-02 at the next rotation |
| client end-of-session reports | `logs/games/decoder_sessions/` | no rotation seen (1,469 since 09-15) | — |
| wan rows, keeper summaries | `logs/wan_sessions.jsonl` (since 10-16), `~/privyhub_diag/sessions.jsonl` (since 11-03) | kept | — |

**Keep from now (proposal, not built):** for each play session, `catchup` would copy its 2-s heartbeat rows (pad ids
dropped), 1-s frame sizes, host samples, recovery events and ladder rows into
`logs/session_review/raw/<id>.jsonl.gz`. Measured on 20261126T071059Z-ps2 (685 heartbeat, 1,402 frame-size, 46 host,
25 recovery and 752 ladder rows): 1,766 KB raw, 115 KB gzipped, i.e. **4.65 MB raw / 0.30 MB gzipped per play hour**.
At this record's rate (24.2 play hours in 27 days) that is ≈ 0.27 MB a day, **≈ 100 MB a year** (raw: ≈ 1.5 GB). The
client reports must also be kept (they are now, ~10-30 KB each).

## B227 — what the whole record says (play sessions only)

The tables below are `tools/session_review.py report`'s output, verbatim. Measures are p50 / p90 with n. "starved" and
the round trip exist only away from home: the hub writes wan rows only on a remote path.

rows 2308; play 346; by rule: {"launch only (no stream report: bench, solo-less test or launch check)": 815, "no pad input (unattended)": 7, "no pad joined": 3, "pads and pad input not recorded (before 2026-11-03)": 720, "pads and pad input not recorded (before 2026-11-03) (no client end-of-session report: heartbeat rows only)": 1, "pads joined and pad input seen": 345, "pads joined and pad input seen (no client end-of-session report: heartbeat rows only)": 1, "under 60 s": 394, "under 60 s (no client end-of-session report: heartbeat rows only)": 22}

### By week (play sessions)
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 | rtt_p50_ms p50 / p90 | rtt_p95_ms p50 / p90 | loss_post_fec_per_min p50 / p90 | audio_underruns_per_10min p50 / p90 | pauses_per_10min p50 / p90 |
|---|---|---|---|---|---|---|---|---|---|
| 2026-W45 | 37 | 6.51 / 13.786 (n=37) | — | 4.0 / 4.0 (n=37) | — | — | 6.46 / 219.268 (n=37) | 44.23 / 1034.132 (n=37) | 0.0 / 9.02 (n=37) |
| 2026-W46 | 81 | 7.62 / 18.14 (n=81) | 0.059 / 0.16 (n=39) | 4.0 / 4.0 (n=81) | 86.0 / 112.2 (n=39) | 363.5 / 382.32 (n=39) | 4.84 / 27.57 (n=81) | 62.93 / 355.56 (n=81) | 0.0 / 9.7 (n=81) |
| 2026-W47 | 133 | 0.72 / 10.288 (n=133) | 0.0 / 0.024 (n=66) | 4.0 / 4.0 (n=133) | 49.5 / 80.5 (n=66) | 323.575 / 367.55 (n=66) | 4.84 / 241.488 (n=133) | 20.48 / 1305.344 (n=133) | 0.0 / 11.796 (n=133) |
| 2026-W48 | 95 | 0.0 / 4.449 (n=94) | 0.0 / 0.0 (n=72) | 4.0 / 4.0 (n=94) | 76.5 / 109.75 (n=72) | 350.6 / 401.015 (n=72) | 5.62 / 20.656 (n=94) | 0.0 / 92.634 (n=94) | 0.0 / 5.07 (n=95) |

### By system
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 | pauses_per_10min p50 / p90 |
|---|---|---|---|---|---|
| gc | 1 | — | — | — | 12.99 / 12.99 (n=1) |
| n64 | 16 | 7.275 / 14.98 (n=16) | 0.021 / 0.021 (n=1) | 4.0 / 4.0 (n=16) | 0.0 / 11.99 (n=16) |
| ps1 | 106 | 7.335 / 13.575 (n=106) | 0.013 / 0.047 (n=4) | 4.0 / 4.0 (n=106) | 0.0 / 6.69 (n=106) |
| ps2 | 218 | 0.0 / 8.555 (n=218) | 0.0 / 0.1 (n=171) | 4.0 / 4.0 (n=218) | 0.0 / 6.763 (n=218) |
| snes | 3 | 10.07 / 16.526 (n=3) | 0.0 / 0.0 (n=1) | 4.0 / 4.0 (n=3) | 0.0 / 2.664 (n=3) |
| None | 2 | 4.625 / 6.701 (n=2) | — | 4.0 / 4.0 (n=2) | 4.34 / 7.812 (n=2) |

### By pads joined
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 | pauses_per_10min p50 / p90 |
|---|---|---|---|---|---|
| 1 | 212 | 0.0 / 9.243 (n=212) | 0.0 / 0.066 (n=162) | 4.0 / 4.0 (n=212) | 0.0 / 5.684 (n=212) |
| 2 | 102 | 6.765 / 13.569 (n=102) | 0.054 / 0.143 (n=11) | 4.0 / 4.0 (n=102) | 0.0 / 5.348 (n=102) |
| 3 | 23 | 8.31 / 13.866 (n=23) | 0.133 / 0.15 (n=2) | 4.0 / 4.0 (n=23) | 0.0 / 19.134 (n=23) |
| 4 | 9 | 7.2 / 16.001 (n=8) | 0.16 / 0.242 (n=2) | 4.0 / 4.0 (n=8) | 0.0 / 12.326 (n=9) |

### By the highest rung reached (keeper start_rung + rung_history)
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 |
|---|---|---|---|---|
| 4000 | 104 | 0.0 / 12.653 (n=104) | 0.0 / 0.136 (n=95) | 4.0 / 4.0 (n=104) |
| 5000 | 58 | 0.0 / 5.226 (n=58) | 0.0 / 0.047 (n=53) | 4.0 / 4.0 (n=58) |
| 5500 | 16 | 0.0 / 2.585 (n=16) | 0.0 / 0.026 (n=12) | 4.0 / 4.0 (n=16) |
| 6000 | 8 | 1.115 / 6.742 (n=8) | 0.017 / 0.041 (n=8) | 4.0 / 4.0 (n=8) |
| 7000 | 156 | 6.445 / 13.675 (n=156) | 0.021 / 0.117 (n=9) | 4.0 / 4.0 (n=156) |
| None | 4 | 4.22 / 6.62 (n=3) | — | 4.0 / 4.0 (n=3) |

### By rung steps up (keeper rung_history; 3 = 3 or more)
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 |
|---|---|---|---|---|
| 0 | 247 | 4.27 / 13.656 (n=247) | 0.0 / 0.136 (n=95) | 4.0 / 4.0 (n=247) |
| 1 | 58 | 0.0 / 5.226 (n=58) | 0.0 / 0.047 (n=53) | 4.0 / 4.0 (n=58) |
| 2 | 16 | 0.0 / 2.585 (n=16) | 0.0 / 0.026 (n=12) | 4.0 / 4.0 (n=16) |
| 3 | 21 | 2.31 / 7.3 (n=21) | 0.017 / 0.066 (n=17) | 4.0 / 4.0 (n=21) |
| None | 4 | 4.22 / 6.62 (n=3) | — | 4.0 / 4.0 (n=3) |

### By profile (gop / fec / alpha / capture)
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 |
|---|---|---|---|---|
| gop15 fec8 alpha0.7 x11grab_window | 345 | 2.45 / 12.546 (n=345) | 0.0 / 0.095 (n=177) | 4.0 / 4.0 (n=345) |
| None | 1 | — | — | — |

### By length
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 |
|---|---|---|---|---|
| <15 min | 71 | 1.74 / 5.07 (n=71) | 0.0 / 0.036 (n=40) | 4.0 / 4.0 (n=71) |
| <30 min | 13 | 2.73 / 14.196 (n=13) | 0.024 / 0.193 (n=8) | 4.0 / 4.0 (n=13) |
| <5 min | 262 | 3.61 / 13.57 (n=261) | 0.0 / 0.111 (n=129) | 4.0 / 4.0 (n=261) |

### By hub load (load1 p50)
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 |
|---|---|---|---|---|
| <2 | 119 | 7.465 / 16.316 (n=118) | 0.0 / 0.148 (n=26) | 4.0 / 4.0 (n=118) |
| <4 | 223 | 0.52 / 8.892 (n=223) | 0.0 / 0.068 (n=149) | 4.0 / 4.0 (n=223) |
| <6 | 3 | 0.0 / 0.0 (n=3) | 0.0 / 0.0 (n=2) | 4.0 / 4.0 (n=3) |
| >=6 | 1 | 4.5 / 4.5 (n=1) | — | 4.0 / 4.0 (n=1) |

### By hub heat (max)
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 |
|---|---|---|---|---|
| <60 C | 192 | 5.95 / 15.68 (n=191) | 0.0 / 0.15 (n=65) | 4.0 / 4.0 (n=191) |
| <70 C | 135 | 0.0 / 6.936 (n=135) | 0.0 / 0.049 (n=98) | 4.0 / 4.0 (n=135) |
| <80 C | 18 | 0.0 / 1.85 (n=18) | 0.0 / 0.035 (n=14) | 4.0 / 4.0 (n=18) |
| >=80 C | 1 | 4.5 / 4.5 (n=1) | — | 4.0 / 4.0 (n=1) |

### By the onn's thermal status (max)
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 |
|---|---|---|---|---|
| 0 | 346 | 2.45 / 12.546 (n=345) | 0.0 / 0.095 (n=177) | 4.0 / 4.0 (n=345) |

### By the link's signal (rssi p50)
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 |
|---|---|---|---|---|
| <-60 dBm | 132 | 2.275 / 9.858 (n=132) | 0.0 / 0.062 (n=67) | 4.0 / 4.0 (n=132) |
| <-67 dBm | 125 | 3.5 / 13.122 (n=125) | 0.0 / 0.0 (n=33) | 4.0 / 4.0 (n=125) |
| >=-60 dBm | 89 | 1.0 / 13.883 (n=88) | 0.0 / 0.143 (n=77) | 4.0 / 4.0 (n=88) |

### By path
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 |
|---|---|---|---|---|
| lan | 143 | 6.91 / 13.732 (n=143) | — | 4.0 / 4.0 (n=143) |
| remote-direct | 147 | 0.0 / 9.254 (n=147) | 0.0 / 0.11 (n=132) | 4.0 / 4.0 (n=147) |
| remote-relayed | 52 | 0.0 / 1.597 (n=52) | 0.0 / 0.023 (n=45) | 4.0 / 4.0 (n=52) |
| None | 4 | 4.22 / 6.62 (n=3) | — | 4.0 / 4.0 (n=3) |

### By the hub's sent frame rate (p05 of 1-s rows)
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 |
|---|---|---|---|---|
| >=58 fps | 346 | 2.45 / 12.546 (n=345) | 0.0 / 0.095 (n=177) | 4.0 / 4.0 (n=345) |

### By system and path together
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 |
|---|---|---|---|---|
| None None | 2 | 4.625 / 6.701 (n=2) | — | 4.0 / 4.0 (n=2) |
| gc None | 1 | — | — | — |
| n64 lan | 15 | 7.77 / 15.222 (n=15) | — | 4.0 / 4.0 (n=15) |
| n64 remote-direct | 1 | 2.16 / 2.16 (n=1) | 0.021 / 0.021 (n=1) | 4.0 / 4.0 (n=1) |
| ps1 None | 1 | 4.22 / 4.22 (n=1) | — | 4.0 / 4.0 (n=1) |
| ps1 lan | 101 | 7.5 / 13.58 (n=101) | — | 4.0 / 4.0 (n=101) |
| ps1 remote-direct | 4 | 0.77 / 5.796 (n=4) | 0.013 / 0.047 (n=4) | 4.0 / 4.0 (n=4) |
| ps2 lan | 25 | 4.27 / 10.372 (n=25) | — | 4.0 / 4.0 (n=25) |
| ps2 remote-direct | 141 | 0.0 / 9.38 (n=141) | 0.0 / 0.111 (n=126) | 4.0 / 4.0 (n=141) |
| ps2 remote-relayed | 52 | 0.0 / 1.597 (n=52) | 0.0 / 0.023 (n=45) | 4.0 / 4.0 (n=52) |
| snes lan | 2 | 14.105 / 17.333 (n=2) | — | 4.0 / 4.0 (n=2) |
| snes remote-direct | 1 | 0.0 / 0.0 (n=1) | 0.0 / 0.0 (n=1) | 4.0 / 4.0 (n=1) |

### PS2 away from home only, by pads joined
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 | rtt_p50_ms p50 / p90 | rtt_p95_ms p50 / p90 |
|---|---|---|---|---|---|---|
| 1 | 179 | 0.0 / 6.512 (n=179) | 0.0 / 0.068 (n=159) | 4.0 / 4.0 (n=179) | 70.0 / 104.2 (n=159) | 345.7 / 380.48 (n=159) |
| 2 | 11 | 6.34 / 8.39 (n=11) | 0.056 / 0.147 (n=9) | 4.0 / 4.0 (n=11) | 91.0 / 237.8 (n=9) | 364.45 / 719.12 (n=9) |
| 3 | 2 | 15.615 / 16.995 (n=2) | 0.133 / 0.15 (n=2) | 4.0 / 4.0 (n=2) | 88.75 / 89.75 (n=2) | 371.725 / 375.345 (n=2) |
| 4 | 1 | 15.92 / 15.92 (n=1) | 0.263 / 0.263 (n=1) | 4.0 / 4.0 (n=1) | 122.0 / 122.0 (n=1) | 410.0 / 410.0 (n=1) |

### PS1 at home only, by pads joined
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 | rtt_p50_ms p50 / p90 | rtt_p95_ms p50 / p90 |
|---|---|---|---|---|---|---|
| 1 | 7 | 9.18 / 13.346 (n=7) | — | 4.0 / 4.0 (n=7) | — | — |
| 2 | 82 | 6.855 / 13.786 (n=82) | — | 4.0 / 4.0 (n=82) | — | — |
| 3 | 10 | 10.01 / 14.089 (n=10) | — | 4.0 / 4.0 (n=10) | — | — |
| 4 | 2 | 7.255 / 9.347 (n=2) | — | 4.0 / 4.0 (n=2) | — | — |

### Away from home only, by the highest rung reached
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 | rtt_p50_ms p50 / p90 | rtt_p95_ms p50 / p90 |
|---|---|---|---|---|---|---|
| 4000 | 104 | 0.0 / 12.653 (n=104) | 0.0 / 0.136 (n=95) | 4.0 / 4.0 (n=104) | 69.0 / 108.8 (n=95) | 345.5 / 382.32 (n=95) |
| 5000 | 58 | 0.0 / 5.226 (n=58) | 0.0 / 0.047 (n=53) | 4.0 / 4.0 (n=58) | 72.0 / 99.8 (n=53) | 348.0 / 384.0 (n=53) |
| 5500 | 16 | 0.0 / 2.585 (n=16) | 0.0 / 0.026 (n=12) | 4.0 / 4.0 (n=16) | 77.0 / 81.0 (n=12) | 352.7 / 367.245 (n=12) |
| 6000 | 8 | 1.115 / 6.742 (n=8) | 0.017 / 0.041 (n=8) | 4.0 / 4.0 (n=8) | 85.5 / 100.8 (n=8) | 366.45 / 381.78 (n=8) |
| 7000 | 13 | 2.75 / 7.106 (n=13) | 0.021 / 0.117 (n=9) | 4.0 / 4.0 (n=13) | 83.0 / 98.0 (n=9) | 362.1 / 377.2 (n=9) |

### Away from home only, by week
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 | rtt_p50_ms p50 / p90 | rtt_p95_ms p50 / p90 |
|---|---|---|---|---|---|---|
| 2026-W46 | 45 | 6.82 / 21.186 (n=45) | 0.059 / 0.16 (n=39) | 4.0 / 4.0 (n=45) | 86.0 / 112.2 (n=39) | 363.5 / 382.32 (n=39) |
| 2026-W47 | 75 | 0.0 / 1.348 (n=75) | 0.0 / 0.024 (n=66) | 4.0 / 4.0 (n=75) | 49.5 / 80.5 (n=66) | 323.575 / 367.55 (n=66) |
| 2026-W48 | 79 | 0.0 / 0.984 (n=79) | 0.0 / 0.0 (n=72) | 4.0 / 4.0 (n=79) | 76.5 / 109.75 (n=72) | 350.6 / 401.015 (n=72) |

### At home only, by week
| group | n | stale_per_min p50 / p90 | starved_share p50 / p90 | queue_max p50 / p90 |
|---|---|---|---|---|
| 2026-W45 | 36 | 6.655 / 13.79 (n=36) | — | 4.0 / 4.0 (n=36) |
| 2026-W46 | 36 | 8.905 / 17.375 (n=36) | — | 4.0 / 4.0 (n=36) |
| 2026-W47 | 56 | 6.755 / 13.16 (n=56) | — | 4.0 / 4.0 (n=56) |
| 2026-W48 | 15 | 4.33 / 9.208 (n=15) | — | 4.0 / 4.0 (n=15) |

### Bad sessions (late frames >= 10 a minute or starved share >= 0.10): 59 of 346 play sessions
| factor | group | n | bad | bad share | too few to tell? |
|---|---|---|---|---|---|
| system | gc | 1 | 0 | 0% | yes (n<10) |
| system | n64 | 16 | 4 | 25% |  |
| system | ps1 | 106 | 30 | 28% |  |
| system | ps2 | 218 | 23 | 11% |  |
| system | snes | 3 | 2 | 67% | yes (n<10) |
| system | None | 2 | 0 | 0% | yes (n<10) |
| path | lan | 143 | 39 | 27% |  |
| path | remote-direct | 147 | 17 | 12% |  |
| path | remote-relayed | 52 | 3 | 6% |  |
| path | None | 4 | 0 | 0% | yes (n<10) |
| pads joined | 1 | 212 | 23 | 11% |  |
| pads joined | 2 | 102 | 25 | 25% |  |
| pads joined | 3 | 23 | 9 | 39% |  |
| pads joined | 4 | 9 | 2 | 22% | yes (n<10) |
| highest rung | 4000 | 104 | 18 | 17% |  |
| highest rung | 5000 | 58 | 1 | 2% |  |
| highest rung | 5500 | 16 | 0 | 0% |  |
| highest rung | 6000 | 8 | 0 | 0% | yes (n<10) |
| highest rung | 7000 | 156 | 40 | 26% |  |
| highest rung | None | 4 | 0 | 0% | yes (n<10) |
| rung steps up | 0 | 247 | 57 | 23% |  |
| rung steps up | 1 | 58 | 1 | 2% |  |
| rung steps up | 2 | 16 | 0 | 0% |  |
| rung steps up | 3 | 21 | 1 | 5% |  |
| rung steps up | None | 4 | 0 | 0% | yes (n<10) |
| length | <15 min | 71 | 0 | 0% |  |
| length | <30 min | 13 | 2 | 15% |  |
| length | <5 min | 262 | 57 | 22% |  |
| hub load | <2 | 119 | 38 | 32% |  |
| hub load | <4 | 223 | 21 | 9% |  |
| hub load | <6 | 3 | 0 | 0% | yes (n<10) |
| hub load | >=6 | 1 | 0 | 0% | yes (n<10) |
| hub heat | <60 C | 192 | 53 | 28% |  |
| hub heat | <70 C | 135 | 6 | 4% |  |
| hub heat | <80 C | 18 | 0 | 0% |  |
| hub heat | >=80 C | 1 | 0 | 0% | yes (n<10) |
| onn thermal | 0 | 346 | 59 | 17% |  |
| link rssi | <-60 dBm | 132 | 17 | 13% |  |
| link rssi | <-67 dBm | 125 | 28 | 22% |  |
| link rssi | >=-60 dBm | 89 | 14 | 16% |  |
| hub on time | True | 346 | 59 | 17% |  |

### The worst ten play sessions of 5 minutes or more (by late frames a minute; 10 of the overall worst ten are under 5 min)
| session | min | pads | path | top rung | late/min | starved | rtt p50/p95 | loss after FEC/min | pauses | hub sent fps p05 | hub load max | hub C | onn thermal | rssi p50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20261122T192724Z-ps2 | 15 | 2 | remote-direct | 4000 | 18.16 | 0.163 | 793.0/2066.8 | 1123.96 | {"client_stall": 18, "desync_pause:client_stall": 19, "desync_pause:input_hold": 1, "input_release:long": 3, "input_release:loss": 5, "input_release:no_heartbeat": 3, "input_release:no_loss_under_1s": 7} | 60.0 | 4.057 | 62.38 | 0 | -13.0 |
| 20261126T071059Z-ps2 | 23 | 4 | remote-direct | 7000 | 15.92 | 0.263 | 122.0/410.0 | 5.61 | {"client_stall": 2, "desync_pause:client_stall": 2, "input_release:long": 2, "surface_lost:user_leave": 2} | 60.0 | 3.646 | 59.62 | 0 | -55.0 |
| 20261113T225401Z-ps2 | 6 | 1 | remote-direct | 5000 | 9.17 | None | None/None | 17.01 | {} | 60.0 | 2.848 | 61.12 | 0 | -60.0 |
| 20261114T184234Z-ps2 | 10 | 2 | remote-direct | 6000 | 7.68 | 0.032 | 96.0/382.2 | 0.0 | {} | 60.0 | 3.066 | 55.75 | 0 | -61.0 |
| 20261113T223520Z-ps1 | 6 | 4 | remote-direct | 5000 | 7.62 | 0.056 | 95.0/370.9 | 0.97 | {} | 60.0 | 3.131 | 57.12 | 0 | -59.0 |
| 20261114T185801Z-ps2 | 29 | 2 | remote-direct | 7000 | 7.3 | 0.081 | 92.0/369.0 | 0.51 | {} | 60.0 | 3.684 | 58.12 | 0 | -61.0 |
| 20261121T055648Z-unknown | 10 | 2 | None | None | 7.22 | None | None/None | 15.44 | {} | 60.0 | 3.734 | 60.38 | 0 | -67.0 |
| 20261113T222113Z-ps2 | 12 | 2 | remote-direct | 6000 | 6.34 | 0.056 | 99.0/381.6 | 1.34 | {} | 59.0 | 3.632 | 70.25 | 0 | -59.0 |
| 20261113T145125Z-ps2 | 19 | 1 | remote-direct | 7000 | 6.33 | 0.027 | 84.0/360.0 | 4.71 | {} | 60.0 | 4.566 | 66.38 | 0 | -59.0 |
| 20261113T224220Z-ps2 | 6 | 2 | remote-direct | 5000 | 5.52 | 0.054 | 91.0/361.65 | 45.14 | {} | 60.0 | 4.561 | 67.75 | 0 | -60.0 |

### Was the hub on time (sent >= 58 frames in 95 % of its 1-s rows, native_frame_sizes.jsonl frames)
on time 346, late 0, not recorded 0; of the 59 bad sessions: on time 59, late 0, not recorded 0

### Whose lateness: the hub if it sent under 58 fps in over 5 % of its seconds; else the link if loss after FEC >= 10 a minute or round trip p50 >= 200 ms; else the onn if late frames >= 10 a minute or starved >= 0.10 (frames that reached it and waited over 60 ms before the screen); else not known
| whose | bad sessions | of them 5 min or more |
|---|---|---|
| the hub | 0 | 0 |
| the link | 17 | 1 |
| the onn | 42 | 1 |
| not known | 0 | 0 |

### NOT PLAY STATISTICS: streams of 5 min or more before 2026-11-03 (pads not recorded), by week
| group | n | stale_per_min p50 / p90 | queue_max p50 / p90 | loss_post_fec_per_min p50 / p90 |
|---|---|---|---|---|
| 2026-W38 | 8 | 178.565 / 223.319 (n=8) | 4.0 / 4.0 (n=8) | 121.705 / 430.888 (n=8) |
| 2026-W39 | 74 | 0.85 / 1.688 (n=74) | 4.0 / 4.0 (n=74) | 12.825 / 113.591 (n=74) |
| 2026-W40 | 88 | 1.075 / 4.099 (n=88) | 4.0 / 4.0 (n=88) | 16.385 / 215.151 (n=88) |
| 2026-W41 | 123 | 2.45 / 7.12 (n=123) | 4.0 / 4.0 (n=123) | 110.7 / 1195.362 (n=123) |
| 2026-W42 | 41 | 3.7 / 11.72 (n=41) | 4.0 / 4.0 (n=41) | 196.03 / 2293.84 (n=41) |
| 2026-W43 | 65 | 1.88 / 5.714 (n=65) | 4.0 / 4.0 (n=65) | 74.75 / 1574.686 (n=65) |
| 2026-W44 | 19 | 2.14 / 5.932 (n=19) | 4.0 / 4.0 (n=19) | 11.0 / 66.09 (n=19) |
| 2026-W45 | 5 | 2.165 / 2.392 (n=4) | 4.0 / 4.0 (n=4) | 11.83 / 246.587 (n=4) |

**Reading the tables, as far as the data carries it:**
- **Path and rung go together.** Home runs at 7000 (all 143 home play sessions reach only 7000). Away starts at 4000, which is 720p (`companion/remote_ladder.py:42`). Away sessions that climbed to 6000 / 7000 have median late frames 1.1 / 2.75, against 0.0 at 4000-5500 (n 8 and 13: too few to tell).
- **Steps up do not show as harmful across sessions:** away, the sessions that climbed are less often bad. The ladder climbs only after 180 s of clean snapshots, so the sessions that climb were clean ones to begin with. Within 11-26 the late frames start after the step to 6000; the next part shows why that alone does not settle it.
- **Pads:** PS2 away, 1 pad n=179, 2 pads n=11, 3 n=2, 4 n=1; PS1 at home shows no clear pad effect (7.25-10 a minute at every count). **Too few sessions with three or four pads away to tell.**
- **Hub load and heat look protective only because they follow system and path:** PS2 away loads the hub more and runs cleaner. They are not causes.
- **Short sessions:** a play session has about 10 late frames whatever its length (report `decoder.stale_output_drops` p50 10 at 1-2 min, 9 at 2-5, 13 at 5-15). Of the late frames in the retained slow events, 3,028 of 5,214 fall in the first 10 s (`slow_events_*` `elapsed_ms` < 10000).

### Was the hub on time, and whose lateness

- **Rate, shown:** all 346 play sessions sent ≥ 58 frames in 95 % of their 1-s rows (`native_frame_sizes.jsonl`
  `frames`). Across the keeper's copies since 11-03, the capture's own counters (`native_video_alpha.log` ffmpeg
  progress `dup=` / `drop=`) total **56 duplicated and 3 dropped of 6,010,763 frames**, in 808 encoder runs (at most
  4 / 2 in one). The send call averages 14-16 µs, max 1.5-2.1 ms (wan `sender_pacing`), well inside a 16.7 ms frame.
- **Per frame, not recorded:** when each frame was captured, encoded and sent is not logged; the emulator's own speed
  is not logged.
- **Whose (the rule in the table above):** of 59 bad sessions, the hub 0, the link 17, the onn 42. What the onn's
  share is made of, shown in the client's slow events: of 5,214 retained late events (`rx_to_decode_ms` > 60) in play
  sessions, **4,321 are the decoder's own time** (`codec_ms` ≥ 60 % of it), 368 the feed, 525 mixed.
- **`x11grab ... Continuing without shared memory`:** 3 times in the keeper's capture copies (11-19, 11-20, 11-26
  08:12Z, the last after the GameCube session). Without MIT-SHM each frame is copied through the X socket. **Its cost is
  not in the record:** the sent frame rate stayed ≥ 58 in those sessions too.

### 2026-11-26 minute by minute (07:10-07:42Z)

`tools/session_review.py minutes 2026-11-26T07:10:00Z 2026-11-26T07:42:00Z`. The columns: onn fps
(heartbeat `rendered_frames` / `elapsed_ms`, skipping counter resets), the max output age (`last_output_age_ms`),
pads joined, pad updates in the minute (`updates_by_player`), lost packets, the onn's thermal status, rssi, the hub's
lowest sent fps (`native_frame_sizes` `frames`), the hub's load / heat, controller silences, then recovery and
ladder events.

| minute | onn fps | max out age ms | pads joined | pad updates | lost | onn thermal | rssi | hub fps min | hub load | hub C | silences | events |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 07:10 | None | -1 | None | None | None | 0 | -55.0 | 47 | 0.087 | 34.85 | 0 |  |
| 07:11 | 58.3 | 54 | 4 | 138 | 0 | 0 | -55.0 | 60 | 1.539 | 38.62 | 0 | 07:11:11 session_started |
| 07:12 | 60.0 | 34 | 4 | 0 | 2 | 0 | -55.0 | 60 | 2.209 | 42.5 | 0 |  |
| 07:13 | 60.0 | 26 | 4 | 73 | 0 | 0 | -55.0 | 60 | 2.167 | 45.62 | 0 |  |
| 07:14 | 59.9 | 45 | 4 | 100 | 0 | 0 | -55.0 | 60 | 1.88 | 47.38 | 0 | 07:14:11 ladder transition 5000; 07:14:13 ladder transition_done 5000 |
| 07:15 | 59.2 | 39 | 4 | 0 | 67 | 0 | -54.0 | 60 | 1.497 | 48.5 | 0 | 07:15:20 desync_pause:client_stall; 07:15:20 client_stall; 07:15:25 input_release:long; 07:15:25 resumed:stall_end; 07:15:26 surface_lost:user_leave; 07:15:52 desync_pause:client_stall; 07:15:52 client_stall |
| 07:16 | 59.7 | 41 | 4 | 0 | 0 | 0 | -55.0 | 60 | 1.536 | 49.38 | 0 | 07:16:04 input_release:long; 07:16:04 resumed:stall_end; 07:16:05 surface_lost:user_leave |
| 07:17 | 60.0 | 29 | 4 | 5 | 0 | 0 | -55.0 | 60 | 2.026 | 50.75 | 0 |  |
| 07:18 | 60.0 | 38 | 4 | 156 | 0 | 0 | -55.0 | 60 | 2.032 | 54.62 | 0 | 07:18:16 ladder transition 5500; 07:18:17 ladder transition_done 5500 |
| 07:19 | 60.0 | 39 | 4 | 291 | 0 | 0 | -55.0 | 60 | 2.847 | 54.38 | 0 |  |
| 07:20 | 59.1 | 46 | 4 | 1333 | 2 | 0 | -55.0 | 60 | 2.382 | 55.12 | 0 |  |
| 07:21 | 59.9 | 31 | 4 | 2839 | 0 | 0 | -54.0 | 60 | 3.122 | 56.75 | 0 | 07:21:24 ladder transition 6000; 07:21:25 ladder transition_done 6000 |
| 07:22 | 59.5 | 69 | 4 | 3634 | 0 | 0 | -54.0 | 60 | 3.344 | 57.38 | 0 |  |
| 07:23 | 59.8 | 78 | 4 | 3184 | 0 | 0 | -54.0 | 59 | 2.769 | 57.0 | 0 |  |
| 07:24 | 59.8 | 41 | 4 | 2837 | 1 | 0 | -55.0 | 59 | 1.923 | 56.75 | 0 | 07:24:38 ladder transition 7000; 07:24:39 ladder transition_done 7000 |
| 07:25 | 59.5 | 50 | 4 | 3451 | 0 | 0 | -55.0 | 60 | 1.929 | 57.75 | 0 |  |
| 07:26 | 59.5 | 44 | 4 | 3282 | 0 | 0 | -55.0 | 60 | 1.829 | 58.5 | 0 |  |
| 07:27 | 59.6 | 40 | 4 | 2928 | 0 | 0 | -55.0 | 60 | 2.472 | 57.75 | 0 |  |
| 07:28 | 59.4 | 55 | 4 | 2780 | 7 | 0 | -55.0 | 60 | 3.155 | 59.0 | 0 |  |
| 07:29 | 59.5 | 53 | 4 | 2704 | 0 | 0 | -55.0 | 60 | 2.266 | 58.12 | 0 |  |
| 07:30 | 59.7 | 72 | 4 | 3156 | 0 | 0 | -55.0 | 60 | 2.776 | 58.75 | 0 |  |
| 07:31 | 59.6 | 39 | 4 | 3088 | 0 | 0 | -55.0 | 60 | 2.835 | 59.62 | 0 |  |
| 07:32 | 59.6 | 30 | 4 | 2996 | 0 | 0 | -55.0 | 59 | 2.942 | 58.75 | 0 |  |
| 07:33 | 59.5 | 41 | 4 | 3238 | 2 | 0 | -55.0 | 59 | 2.574 | 59.12 | 0 |  |
| 07:34 | 59.5 | 23 | 4 | 67 | 2 | 0 | -55.0 | 25 | None | None | 0 | 07:34:20 session_ended |
| 07:35 | 59.7 | 24 | None | None | 0 | 0 | -55.0 | 34 | 1.296 | 48.62 | 0 | 07:35:32 session_started |
| 07:36 | 60.0 | 27 | 2 | 3 | 0 | 0 | -55.0 | 60 | 2.072 | 51.25 | 0 |  |
| 07:37 | 60.0 | 29 | 2 | 15 | 0 | 0 | -55.0 | 60 | 2.489 | 55.0 | 0 |  |
| 07:38 | 58.0 | 49 | 4 | 344 | 131 | 0 | -55.0 | 60 | 1.974 | 51.88 | 0 | 07:38:42 desync_pause:client_stall; 07:38:42 client_stall; 07:38:54 input_release:long; 07:38:54 resumed:stall_end; 07:38:54 surface_lost:pad_system_key; 07:38:32 ladder transition 5000; 07:38:33 ladder transition_done 5000 |
| 07:39 | 58.3 | 23 | 4 | 71 | 0 | 0 | -55.0 | 60 | 1.34 | 51.12 | 0 | 07:39:19 desync_pause:client_stall; 07:39:19 client_stall; 07:39:20 input_release:long; 07:39:21 resumed:stall_end; 07:39:22 desync_pause:client_stall; 07:39:22 client_stall; 07:39:32 resumed:stall_end; 07:39:33 desync_pause:input_hold |
| 07:40 | None | None | None | None | None | None | None | 60 | 0.93 | 46.62 | 0 |  |
| 07:41 | None | None | None | None | None | None | None | 60 | 0.896 | 45.25 | 0 | 07:41:33 gave_up_saved |

**Slow frames by minute** (the PS2 report's slow events, `rx_to_decode_ms` ≥ 50 / > 60, placed at start +
`elapsed_ms`; 1,024 retained of a capacity of 1,280, so none was evicted): 07:16 9/9, 07:20 2/2, 07:21 12/1,
**07:22 86/27**, 07:23 49/10, 07:24 28/5, 07:25 103/30, 07:26 90/29, 07:27 73/24, 07:28 89/27, 07:29 72/29,
07:30 48/20, 07:31 86/25, 07:32 124/22, 07:33 133/29, 07:34 33/7. The PS2 report's whole-session receive-to-output
histogram (`decoder.rx_to_output_histogram_ms`, 20-ms buckets) is 53,683 / 10,270 / 1,376 / 35. On top of that come
372 stale (last decoder), 35 queue overflows, `max_codec_ms` 138 and audio underruns 547 (`audio.underruns`).

**Where the trouble starts:** 07:22. **What changed just before:** the ladder stepped 5500 → 6000 at 07:21:24. Pad
presses rose from 156-291 a minute (07:18-07:19) to 1,333 (07:20), 2,839 (07:21) and 3,634 (07:22). The hub was
steady (60 fps sent; load 2.4-3.3; heat 55-57 C), the onn's thermal status stayed 0 and the signal stayed at -54/-55
dBm. The step to 7000 at 07:24:38 came while late frames ran 5-27 a minute. **Not known** which of the rung and the
play drove the decoder's time: both changed in the same minute.

**The five pauses** (`native_stream_recovery.log`, keeper copy of 11-26):

| # | at (Z) | system | the stall | what follows | class |
|---|---|---|---|---|---|
| 1 | 07:15:20.8 | PS2 | `client_stall` age 2,301 ms | `surface_lost` `user_leave`, `away_ms` 5,592, at 07:15:26.6; resumed via stall_end | **the app left (a Home / leave press looks like this), shown** |
| 2 | 07:15:52.3 | PS2 | age 433 ms | `surface_lost` `user_leave`, `away_ms` 11,222, at 07:16:05.6 | **the app left, shown** |
| 3 | 07:38:43.0 | GameCube | age 491 ms | `surface_lost` `pad_system_key`, `away_ms` 10,767, at 07:38:54.9 | **the app left by a pad's system key, shown** |
| 4 | 07:39:20.0 | GameCube | age 437 ms, `client_frame` 1515 | the last heartbeat (07:39:19.3, `rendered_frames` 1517) shows frames still arriving at ~82 % of the earlier rate (`rx_packets` +1,012 in 2.1 s against ~1,230); resumed 07:39:21.0; **no heartbeat after 07:39:19** | **not known** whether the picture stopped arriving or arrived and was not shown; likely the app leaving (missing: the `surface_lost` row rides the next heartbeat, which never came) |
| 5 | 07:39:22.6 | GameCube | age 432 ms, `client_frame` 1537 | resumed 07:39:32.1 with `client_frame` 0 (a rebuilt decoder, as after a surface return); controllers silent at 07:39:33.6 (`desync_pause` `input_hold`, then `input_hold_handover` `controller_silence`); `gave_up_saved` 07:41:33.6 | likely the app left and was closed (missing: any client row after 07:39:19) |

The controllers went silent once, after pause 5: the end of the session, not a cause of the pauses.

### The worst ten, what the record shows

Of the overall worst ten by late frames a minute, all ten ran under 5 minutes (start-up, above). Of the ten worst of
5 minutes or more (table above):
- **20261122T192724Z-ps2 (15 min, 2 pads): the link, shown.** Loss after FEC 1,124 a minute, round trip p50 793 / p95 2,067 ms, 19 pauses (`client_stall` 18), 3 controller silences (max 1,497 ms), the onn's fps 56.9, already at 4000. The heartbeat's `link_rssi_dbm` p50 reads -13 dBm, which is not a believable value: as recorded.
- **20261126T071059Z-ps2 (23 min, 4 pads): the onn, shown; why, not known** (above). The hub was on time; the ladder climbed four times.
- **The 11-13 / 11-14 group (seven of the ten; 1-4 pads, 5000-7000):** 5.5-9.2 late a minute, starved 3-8 %, round trip p50 84-99 ms, the hub on time, the onn's thermal status 0, rssi -59 to -61. The onn, shown; why, not known. They come before the W47 improvement.
- **20261121T055648Z-unknown (10 min, 2 pads):** neither a game log nor a keeper row joined it, so no system is recorded; loss after FEC 15.4 a minute.

## B228 — the standing review (built; not adopted, not installed)

- **`review [--session ID]`** scores the session against **the play sessions before it**: the same system and pad count when there are 8 or more, else all. For each measure it gives its place (rank, of, the share strictly better, p50, p90). It appends one row to `logs/session_review.jsonl` and prints one plain line. The line names the measure with the largest share of history better than it; ties are not worse, so a measure every session shares, like queue depth 4, picks nothing out. Each new session joins the history, so the baselines move with every review. Today's lines:
  - "PS2, four pads, 23 min: starved share 0.263 — number 4 worst of 144; the ladder climbed 4 times while the onn dropped late frames."
  - "GameCube, four pads, 4 min: pauses per 10 min 12.99 — number 25 worst of 311."
  - "PS2, two pads, 15 min: late frames a minute 18.16 — the worst of 13."
  - "PS2, one pad, 4 min: pauses per 10 min 5.04 — number 26 worst of 198." (the newest)
- **Proposals** go to `logs/session_review/proposals.jsonl`, each with its evidence, its sessions and the status "proposed, not adopted". There are two rules: the ladder climbing with lateness (needs ≥ 5 each side and twice the lateness; not met today) and three or four pads against one or two per system (met for PS2: median 12.5 against 0.32, n 6 / 177). Nothing reads the file; nothing adopts.
- **`catchup`** (the daily run) does nothing in 03:45-05:30Z, i.e. the nightly window 04:30-05:30Z and the 45 minutes before it. It does nothing while a session is live (the heartbeat log was written in the last 120 s), and the next run picks the work up. It lowers itself to nice 19 and the idle I/O class, then runs `ingest`, then `review` for each play session it added. Its last line is "catchup: N added, M skipped as not play". Today it ran twice: "catchup: 0 added, 0 skipped as not play" both times. A missed day is caught because it takes every session not yet in the table; the timer also has `Persistent=true`.
- **After every session, behind `PRIVYHUB_SESSION_REVIEW=1` (absent now):** `tools/systemd/privyhub-session-review-after.path` watches `logs/games/decoder_sessions/`, where a client report lands at each session's end. It starts `…-after.service`, which waits 180 s for the keeper's row, then runs `after-session --settle-min 2.5`. That run does nothing unless `PRIVYHUB_SESSION_REVIEW=1` is set (from `~/.config/privyhub/session_review.env`, absent); with the flag absent it prints nothing and writes nothing (tested). Neither the companion nor the keeper is touched or imports the tool (tested). **Turning it on costs** ~21 s of nice-19, idle-I/O CPU about 3 minutes after each session and 1-2 KB a row. **The risk:** a run that overlaps a quick restart sees the heartbeat and exits (no harm); a 3-minute hold on the path unit means two sessions ended within 3 minutes are reviewed in one run.
- **Unit files, written, not installed:** `tools/systemd/privyhub-session-review.{service,timer}` (daily 16:37Z, `Nice=19`, `CPUSchedulingPolicy=idle`, `IOSchedulingClass=idle`, `Persistent=true`) and `tools/systemd/privyhub-session-review-after.{path,service}`.
  - Install the daily catch-up (your go): `mkdir -p ~/.config/systemd/user && cp tools/systemd/privyhub-session-review.service tools/systemd/privyhub-session-review.timer ~/.config/systemd/user/ && systemctl --user daemon-reload && systemctl --user enable --now privyhub-session-review.timer`
  - Remove it: `systemctl --user disable --now privyhub-session-review.timer && rm ~/.config/systemd/user/privyhub-session-review.service ~/.config/systemd/user/privyhub-session-review.timer && systemctl --user daemon-reload`
  - (The after-session pair installs the same way, with `privyhub-session-review-after.path` enabled, and needs `PRIVYHUB_SESSION_REVIEW=1` in `~/.config/privyhub/session_review.env` to do anything.)
- **Tests:** `tests/b226_session_review/` has 12 tests on made-up hubs, OK in all three runs. They cover the five play-rule outcomes, launch-only and heartbeat-only streams, an absent field left empty, no pad id or title reaching the table, a second run adding nothing, settling, review's rank and moving baselines, proposals never adopting, catch-up twice, a missed day, the quiet window's edges (03:44 no, 03:45 / 04:30 / 05:29 yes, 05:30 no), nothing while live, the flag absent (function and CLI: no output, no file), the flag on, and the companion never importing the tool. Three mutations were caught: the flag check removed, the de-duplication removed, the quiet window removed.

## B229 — every place a press or a frame waits on purpose

In order from the press to the screen. "Designed" means set in the source or config, not measured.

| # | stage | size | where set | measured? | flag that shortens it |
|---|---|---|---|---|---|
| 1 | the pad's radio and poll (Bluetooth to the onn) | not seen | the pad | no | — |
| 2 | the client's controller send loop: send, then `Thread.sleep(8)` | 0-8 ms (+ the send) | `PrivyHub/.../NativeControllerSender.kt:725` | no | none |
| 3 | uplink to the hub | ½ the round trip: p50 73 ms away (play p50 of wan `rtt_ms.p50`), 122 on 11-26; at home not recorded | the network | round trip only (wan `rtt_ms`, the control echo) | — |
| 4 | the hub's input apply (uinput) | not read in this pass | companion | no | — |
| 5 | the emulator: input read once a frame + the game's own frames of lag | 0-16.7 ms + game-dependent | the core / game | no | — |
| 6 | PCSX2's vsync queue | up to 2 frames = 33 ms | `data/games/ps2/config/PCSX2/inis/PCSX2.ini` `VsyncQueueSize = 2` | no | none (a config line) |
| 7 | RetroArch's swapchain | defaults (only `video_vsync = "true"` in `data/games/retroarch/retroarch.cfg`; the launch's appended config not read) | RetroArch | no | — |
| 8 | capture: x11grab at `-framerate 60` | 0-16.7 ms (sampling) | `companion/native_stream.py` ~1529 | rate yes (`native_frame_sizes`), per frame no | — |
| 9 | the encoder: h264_vaapi high, `-bf 0` (no B-frames), `-g 15` (an IDR every 250 ms), no lookahead, `-bufsize` = the max bitrate (1 s of VBV) | encode time not logged | `companion/native_stream.py` ~1540-1566, the profile in `companion/native_stream_profiles.py` | no | `PRIVYHUB_ENC_BUFSIZE_K` (VBV), the rate profile |
| 10 | FEC (groups of 8) and pacing | pacing off (`PRIVYHUB_FEC_PACING_US` unset; `host.fec_pacing.enabled` false, budget 8 ms) | companion relay | yes (report `host.fec_pacing`) | the pacing flag (off) |
| 11 | the client's FEC hold on a gap | ≤ 12 ms (`FEC_HOLD_TIMEOUT_NS` 12,000,000) | `RtpH264Receiver.kt:111` | yes: report `video.fec_max_hold_ms` (11-26 PS2: 17 ms, 171 holds, 15 timeouts) | — |
| 12 | the loss guard (hold after a dropped reference) | off (`loss_guard_mode` null); 600 ms max when on | `LossGuard.kt:82` | yes when on | `debug.privyhub.loss_guard` |
| 13 | the decoder queue | capacity 4 frames; full → the oldest dropped (`queue_overflow_drops`) | `AvcLowLatencyDecoder.kt:71` | yes: `decoder.max_queue_depth` (4 in nearly every session), `queue_depth` at each 2-s snapshot | — |
| 14 | the hardware decoder (OMX.Exynos, low-latency on) | typically 5-30 ms; 40-66 ms in the 11-26 worst minutes, max 138 | the onn | yes: slow events `codec_ms`, `rx_to_output_histogram_ms` | — |
| 15 | the stale rule: a decoded frame more than 60 ms after its arrival is not shown | 60 ms | `AvcLowLatencyDecoder.kt:101` `DEFAULT_STALE_OUTPUT_MS` | yes (`stale_output_drops`) | none (a constant) |
| 16 | render: `releaseOutputBuffer(index, nanoTime)`, the next vsync | 0-16.7 ms | `AvcLowLatencyDecoder.kt` ~890 | no | — |
| 17 | the TV | not seen | the TV | no | — |
| 18 | audio: the track buffer of 960 frames (20 ms at 48 kHz), the client's queue ~20 ms, PCSX2 `OutputLatencyMS = 20` | ~40 ms + network | report `audio.track_buffer_frames`, heartbeat `audio_queue_ms`, `PCSX2.ini` | partly (underruns, queue depth) | — |

- **A stale drop:** one frame (16.7 ms of picture) the player never sees. When it is dropped, the picture behind it is already over 60 ms later than it arrived.
- **A starved window:** 10 s (5 two-second reports) in which the onn dropped ≥ 20 late frames a minute, i.e. ≥ 3.3 late frames in 10 s, each over 60 ms behind (`companion/wan_telemetry.py:44`, `:224`).
- **Queue depth 4:** four complete frames waiting for the decoder, 4 × 16.7 = **67 ms** of picture behind the newest arrival. A fifth pushes the oldest out.
- **The sum by design** (no measurement covers it): ≤ 8 + ½ round trip (~37-61 ms away) + 0-16.7 + the game's frames + ≤ 33 (PCSX2) + 0-16.7 + encode + ≤ 12 + 0-67 + 5-66 + 0-16.7 + the TV.

## B230 — timing a press end to end (design only)

**The smallest change:** the client stamps each controller packet with its own monotonic time of the newest input
event (Android's `KeyEvent` / `MotionEvent` `eventTime`, the kernel's receipt of the pad's report). The hub logs, for
each frame it encodes, the newest input sequence it had written to uinput before that frame's capture and the
capture-to-send time. It carries that sequence beside the frame: a 4-byte RTP header extension, or one small datagram
per frame keyed by the RTP timestamp. The client, on rendering a frame whose carried sequence covers a press, logs
press → shown. Clocks: the existing control echo (`latency.control_round_trip_ms`) gives the offset (±½ the round
trip, recorded with each figure).

**Stages it splits:** the client's send wait, uplink (± offset), the hub's apply, apply → capture (the emulator's
frame + vsync queue + capture), encode + send, the network, the client's receive → decode → shown.

**What it cannot see:** the pad's radio before Android timestamps the event, and the TV after the vsync. Nor does it
see the game's own response frames: it times "the press reached a frame on the screen", not "the picture changed". A
once-per-system calibration (a menu where one press changes the screen, the hub diffing captures) could add that.

**It needs a new APK.** Cost: client ~120 lines, hub ~80 lines (relay and log), tests on both sides; build ~1 h, one
install on your go. Per session ~8 bytes a frame on the wire and one row of medians per session. The table gains
`press_to_shown_p50/p95` and per-stage medians from the first session after.

## B231 — what the live controller ignores (design only)

**What it reads today** (`companion/adaptive_bitrate.py` `_sample` / `_evidence` / `feed`, used by
`adaptive_bitrate_live.LivePolicy`, `PRIVYHUB_ADAPTIVE_BITRATE_MODE=live` and `PRIVYHUB_REMOTE=1` in the companion's
environment):
- the receiver's `recent_fps`, the decoder's **instantaneous** `queue_depth` at the 2-s snapshot, `output_gap_ms` and `waiting_for_idr`;
- a step up after 90 clean reports in a row (180 s of fps ≥ 59, queue = 0, gap ≤ 150);
- a step down only on FALLBACK (fps < 50 on all 5 reports and queue / gap);
- ROUTINE (fps < 57 on 4 of 5 and queue ≥ 1 on 3 of 5) is "would act", not authorized.

**What it ignores:** stale drops, starved windows, the round trip, loss (`lost_packets_delta` is sampled but not
used), the onn's thermal status, audio underruns and the pad count. G5-S2's R2.1 (step down on two starved windows,
`companion/wan_adaptation.py:188`) exists, but `PRIVYHUB_WAN_ADAPTATION` is absent, so it is not live. **The record
shows the result: 172 transitions kept since 11-03, 171 up, 1 down (the one down a recovery escalation 7000 → 5000).**
The recovery reads output silence (stall signals 150 / 400 ms), controller silence and surface events, not lateness.

**Had they read late frames in the worst ten:**
- **11-26 PS2:** a rule of "no step up while any starved window in the last 180 s" would have blocked the step to 7000 at 07:24:38 (late frames 27 / 10 / 5 in 07:22-07:24), and R2.1 would have stepped 6000 → 5500 at about 07:22:30. Whether 5500 with that play is clean is **not known**: 07:18-07:21 at 5500 was clean but quieter.
- **11-22 19:27Z:** already at the 4000 floor, so nothing lower was possible; reading late frames would not have helped. That one is the link.
- **The 11-13 / 11-14 group:** at 5000-7000 with 5-9 late a minute and starved 3-8 %, both rules would have held them one or two rungs lower.

**Did steps up make lateness worse?** Across sessions the record shows only that they did not help: the climbing
sessions were the clean ones. Within 11-26 lateness began in the minute of the 6000 step, together with the heavier
play: **not known**.

**What could be learnt:**
- **Per house:** a start rung and cap per network. The record names no house (no SSID kept), so this needs a salted local hash of the network, kept off records.
- **Per pad count:** a cap (the review's first proposal: PS2 with three or four pads holds its start rung).
- **Per system:** the cap or start rung at home (PS1 at home, always 7000: 30 of 101 bad).
- **The client's buffer** (the 60-ms stale cut, the 4-frame queue) can only be learnt with a new APK.

**The build order, smallest first:**
1. Done here: the table, the review and the proposals, read-only.
2. Host only, a flag, ~30 lines + tests: block a step up while the last 180 s held a starved window (the telemetry already carries `decoder.stale_output_drops_delta`). The risk is more time at lower rungs.
3. Host only: turn on R2.1 (`PRIVYHUB_WAN_ADAPTATION=1`), already built and tested. The risk is oscillation; its hold-downs exist.
4. A per-pad-count cap: one config line, from the review's proposal.
5. Host, ~80 lines: a per-house start rung / cap learnt from that house's play sessions.
6. A new APK: B230's stamps.
7. A new APK: the client's stale cut / queue as settings.

**A bounded automatic version would need, for you to allow it:**
- it moves only within 4000-7000, at most one rung per 3 minutes, and never below the floor or above the cap;
- it learns only from play sessions (B226's rule) and from at least N comparable sessions;
- every change is a row in the table with its reason and the sessions behind it;
- it reverts on its own when the next three comparable sessions are worse;
- a flag switches it off, and a weekly plain report goes with it;
- before it is first turned on, a replay over this table must show it would have changed the bad sessions without making the good ones worse.

## Rules kept, files, checks

- Checked first: only `privyhub-companion` and `privyhub-diag` active; `git status --short` clean.
- No config, flag, unit or rule file of the live hub changed; no unit restarted; no title, stream or adb; nothing fetched or installed; nothing deleted; no sudo, no nft; the Opal not touched. The companion's environment was only read (`/proc/<pid>/environ`, flag names).
- **Set aside, not deleted:** five earlier table runs (`logs/session_review/sessions.jsonl.run1..run5_set_aside`) and two review / proposal runs (`*.run1_set_aside`, `*.run2_set_aside`), all this session's own, each superseded after a join or rule fix. Scratch: `~/b226_scratch/` (`report.md`, `minutes.md`, `mut/` for the mutations, `tmp/` empty).
- New: `tools/session_review.py`, `tools/systemd/privyhub-session-review{,-after}.{service,timer,path}` (four files), `tests/b226_session_review/test_session_review.py`, this record. The old suites were not run: no file they cover changed.
- The redact check (`tools/e3_redact_check.sh`) over the new files: see `logs/b226_git_status.txt`.
