C's session 20261130T073928Z-ps2 (live logs rows); the queue's set (PS2, home, one pad, 5 min+, pinned): 0 sessions; PIN_HOME 21; PIN_PS2_1 13 (of them the same game as C: 2)

| measure (file, field) | C | onn home 5 min+, pinned: p10 / p50 / p90 (n) | C's place | PS2 one pad 5 min+, pinned: p50 (n) | C's place |
|---|---|---|---|---|---|
| hb rows | 92 | 149.0 / 219.0 / 325.0 (21) | differs (outside all 21) | 254.0 (13) | differs (outside all 13) |
| hb share of 2-s rows under 58 fps | 0.022 | 0.007 / 0.024 / 0.078 (21) | does not differ | 0.009 (13) | does not differ |
| hb share of 2-s rows under 50 fps | 0.0 | 0.0 / 0.0 / 0.04 (21) | does not differ | 0.0 (13) | does not differ |
| hb lowest 2-s rate (fps) | 56.0 | 21.8 / 52.0 / 57.2 (21) | does not differ | 54.8 (13) | does not differ |
| rendered fps (decoder.rendered_frames / length) | 59.63 | 57.6 / 59.83 / 59.9 (21) | does not differ | 59.83 (13) | differs (outside all 13) |
| max output gap ms (decoder.max_output_gap_ms) | 110 | 111.0 / 152.0 / 3282.0 (21) | at the edge (beyond p90/p10) | 149.0 (13) | does not differ |
| 16th largest output gap ms (slow_events_top_gap) | 81 | 85.0 / 88.0 / 131.0 (21) | at the edge (beyond p90/p10) | 71.0 (13) | does not differ |
| of the 16 largest gaps, over 100 ms | 1 | 1.0 / 6.0 / 16.0 (21) | does not differ | 1.0 (13) | does not differ |
| of the 16 largest gaps, over 250 ms | 0 | 0.0 / 0.0 / 10.0 (21) | does not differ | 0.0 (13) | does not differ |
| late frames / min (decoder.stale_output_drops) | 4.5 | 1.27 / 2.65 / 4.5 (21) | does not differ | 2.73 (13) | does not differ |
| decoder drops / 10 min (decoder.dropped_frames) | 16.04 | 4.07 / 12.28 / 20.52 (21) | does not differ | 10.51 (13) | does not differ |
| video drops / 10 min (video.dropped_frames) | 3.21 | 4.07 / 17.7 / 62.44 (21) | at the edge (beyond p90/p10) | 41.14 (13) | at the edge (beyond p90/p10) |
| codec spikes >=50 ms / min (decoder.spike_50_ms) | 5.45 | 1.81 / 3.63 / 6.67 (21) | does not differ | 4.2 (13) | does not differ |
| codec spikes >=80 ms / min (decoder.spike_80_ms) | 2.57 | 0.6 / 1.81 / 3.58 (21) | does not differ | 1.76 (13) | does not differ |
| max codec ms (decoder.max_codec_ms) | 108 | 92.0 / 136.0 / 215.0 (21) | does not differ | 128.0 (13) | does not differ |
| max codec in flight (decoder.max_codec_in_flight) | 11 | 10.0 / 11.0 / 12.0 (21) | does not differ | 11.0 (13) | does not differ |
| queue max (decoder.max_queue_depth) | 4 | 4.0 / 4.0 / 4.0 (21) | does not differ | 4.0 (13) | does not differ |
| queue overflow drops / 10 min | 16.04 | 4.07 / 12.28 / 20.52 (21) | does not differ | 10.51 (13) | does not differ |
| share rx->output >= 40 ms (rx_to_output_histogram_ms) | 0.0012 | 0.001 / 0.001 / 0.003 (21) | does not differ | 0.002 (13) | does not differ |
| slow events >=50 ms / min (slow_events_ge_50_ms) | 85.99 | 81.29 / 100.44 / 148.61 (21) | does not differ | 15.95 (13) | differs (outside all 13) |
| audio underruns / 10 min (audio.underruns) | 19.3 | 33.43 / 65.09 / 3511.48 (21) | differs (outside all 21) | 61.77 (13) | differs (outside all 13) |
| audio starvation events (audio.prolonged_starvation_events) | 3 | 2.0 / 8.0 / 37.0 (21) | does not differ | 4.0 (13) | does not differ |
| lost packets / min (video.lost_packets) | 0.64 | 1.13 / 9.3 / 165.1 (21) | at the edge (beyond p90/p10) | 9.41 (13) | at the edge (beyond p90/p10) |
| FEC unrecoverable groups / 10 min | 3.21 | 3.76 / 13.91 / 36.04 (21) | at the edge (beyond p90/p10) | 22.37 (13) | at the edge (beyond p90/p10) |
| loss guard episodes / 10 min (loss_guard_episodes) | 3.21 | None / None / None (0) | not known | None (0) | not known |
| loss guard frames held / 10 min (loss_guard_frames_held) | 12.83 | None / None / None (0) | not known | None (0) | not known |
| loss guard longest hold ms (loss_guard_max_hold_ms) | 63 | None / None / None (0) | not known | None (0) | not known |
| stall signals sent / 10 min (stall_signal_stalls_sent) | 0.0 | 0.0 / 0.63 / 206.56 (21) | does not differ | 0.0 (13) | does not differ |
| round trip p50 ms (table rtt_p50_ms) | None | None / None / None (0) | not known | 84.0 (9) | not known |
| pauses / 10 min (table pauses_per_10min) | 0.0 | 0.0 / 0.0 / 2.72 (21) | does not differ | 0.0 (13) | does not differ |
| hub seconds under 58 frames, share | 0.011 | 0.003 / 0.006 / 0.027 (21) | does not differ | 0.003 (13) | differs (outside all 13) |
| hub mean packets a frame, p50 (frame sizes) | 13.667 | 13.617 / 13.712 / 13.783 (21) | does not differ | 10.167 (13) | differs (outside all 13) |
| hub seconds with mean under 2 packets a frame, share | 0.0 | 0.0 / 0.0 / 0.0 (21) | does not differ | 0.0 (13) | does not differ |
| hub load1 max (host samples) | 2.247 | 2.507 / 3.211 / 3.738 (21) | at the edge (beyond p90/p10) | 3.75 (13) | differs (outside all 13) |
| hub temp max C (host samples) | 61.5 | 55.12 / 58.12 / 62.38 (21) | does not differ | 66.38 (13) | at the edge (beyond p90/p10) |
| hub encoder CPU % p50 (host samples) | 37.35 | 35.7 / 36.8 / 40.9 (21) | does not differ | 36.6 (13) | does not differ |
| hub emulator CPU % p50 (host samples) | None | 21.7 / 33.8 / 41.9 (21) | not known | None (0) | not known |
| host samples | 7 | 11.0 / 15.0 / 23.0 (21) | differs (outside all 21) | 18.0 (13) | differs (outside all 13) |
| PCSX2 vu_program_compiled lines / min | 16.04 | 0.0 / 0.0 / 0.0 (1) | differs (outside all 1) | 0.14 (13) | differs (outside all 13) |
| PCSX2 vu_branch_stall lines / min | 1.28 | 0.0 / 0.0 / 0.0 (1) | differs (outside all 1) | 0.0 (13) | differs (outside all 13) |
| PCSX2 vif_unpack_compiled lines / min | 6.42 | 0.0 / 0.0 / 0.0 (1) | differs (outside all 1) | 1.97 (13) | at the edge (beyond p90/p10) |
| PCSX2 pine_client lines / min | 0.96 | 0.0 / 0.0 / 0.0 (1) | differs (outside all 1) | 0.14 (13) | at the edge (beyond p90/p10) |

C's 16 largest output gaps (slow_events_top_gap: elapsed s, gap ms): 147 s 110, 33 s 96, 88 s 91, 20 s 90, 71 s 90, 4 s 89, 63 s 89, 68 s 89, 24 s 87, 120 s 87, 85 s 85, 63 s 84, 19 s 82, 78 s 82, 154 s 82, 66 s 81

C's recovery rows (native_stream_recovery.log), seconds into the session:
- +0.2 s remote_config {'why': "not an overlay address: the LAN, today's behaviour (the four not in force)"}
- +0.2 s pad_slots {}
- +1.3 s ps2_session {}
- +4.3 s session_started {}
- +4.7 s pad_slots {}
- +186.9 s session_end_bye {}
- +187.0 s session_ended {}
- +187.3 s state_save_skipped {'reason': 'state_ended'}

C's 2-s rows under 58 fps (elapsed s, fps): 2 56.0, 123 57.6

C's hub seconds under 58 frames (s, frames, mean packets): 0 36 11.222, 187 29 14.483

PS2 one-pad pinned sessions, the same game as C or not: 20261112T235224Z-ps2 same late/min 3.62 gap 168, 20261113T032549Z-ps2 other late/min 2.45 gap 102, 20261113T034009Z-ps2 other late/min 1.74 gap 90, 20261113T035658Z-ps2 other late/min 4.63 gap 695, 20261113T041551Z-ps2 other late/min 1.63 gap 106, 20261113T043936Z-ps2 other late/min 2.72 gap 110, 20261113T044616Z-ps2 other late/min 1.86 gap 185, 20261113T145125Z-ps2 other late/min 6.33 gap 207, 20261113T151111Z-ps2 other late/min 2.73 gap 122, 20261113T162528Z-ps2 other late/min 3.42 gap 149, 20261113T180822Z-ps2 other late/min 2.75 gap 140, 20261113T182533Z-ps2 other late/min 2.1 gap 151, 20261113T225401Z-ps2 same late/min 9.17 gap 156
