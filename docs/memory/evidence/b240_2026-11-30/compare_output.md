C's session 20261130T020600Z-ps2 (live logs rows); the queue's set (PS2, home, one pad, 5 min+, pinned): 0 sessions; PIN_HOME 21; PIN_PS2_1 13 (of them the same game as C: 2)

| measure (file, field) | C | onn home 5 min+, pinned: p10 / p50 / p90 (n) | C's place | PS2 one pad 5 min+, pinned: p50 (n) | C's place |
|---|---|---|---|---|---|
| hb rows | 266 | 149.0 / 219.0 / 325.0 (21) | does not differ | 254.0 (13) | does not differ |
| hb share of 2-s rows under 58 fps | 0.038 | 0.007 / 0.024 / 0.078 (21) | does not differ | 0.009 (13) | differs (outside all 13) |
| hb share of 2-s rows under 50 fps | 0.008 | 0.0 / 0.0 / 0.04 (21) | does not differ | 0.0 (13) | differs (outside all 13) |
| hb lowest 2-s rate (fps) | 47.2 | 21.8 / 52.0 / 57.2 (21) | does not differ | 54.8 (13) | does not differ |
| rendered fps (decoder.rendered_frames / length) | 59.66 | 57.6 / 59.83 / 59.9 (21) | does not differ | 59.83 (13) | at the edge (beyond p90/p10) |
| max output gap ms (decoder.max_output_gap_ms) | 526 | 111.0 / 152.0 / 3282.0 (21) | does not differ | 149.0 (13) | at the edge (beyond p90/p10) |
| 16th largest output gap ms (slow_events_top_gap) | 89 | 85.0 / 88.0 / 131.0 (21) | does not differ | 71.0 (13) | at the edge (beyond p90/p10) |
| of the 16 largest gaps, over 100 ms | 9 | 1.0 / 6.0 / 16.0 (21) | does not differ | 1.0 (13) | at the edge (beyond p90/p10) |
| of the 16 largest gaps, over 250 ms | 3 | 0.0 / 0.0 / 10.0 (21) | does not differ | 0.0 (13) | differs (outside all 13) |
| late frames / min (decoder.stale_output_drops) | 4.79 | 1.27 / 2.65 / 4.5 (21) | at the edge (beyond p90/p10) | 2.73 (13) | does not differ |
| decoder drops / 10 min (decoder.dropped_frames) | 7.79 | 4.07 / 12.28 / 20.52 (21) | does not differ | 10.51 (13) | at the edge (beyond p90/p10) |
| video drops / 10 min (video.dropped_frames) | 11.13 | 4.07 / 17.7 / 62.44 (21) | does not differ | 41.14 (13) | at the edge (beyond p90/p10) |
| codec spikes >=50 ms / min (decoder.spike_50_ms) | 6.35 | 1.81 / 3.63 / 6.67 (21) | does not differ | 4.2 (13) | does not differ |
| codec spikes >=80 ms / min (decoder.spike_80_ms) | 2.56 | 0.6 / 1.81 / 3.58 (21) | does not differ | 1.76 (13) | does not differ |
| max codec ms (decoder.max_codec_ms) | 122 | 92.0 / 136.0 / 215.0 (21) | does not differ | 128.0 (13) | does not differ |
| max codec in flight (decoder.max_codec_in_flight) | 11 | 10.0 / 11.0 / 12.0 (21) | does not differ | 11.0 (13) | does not differ |
| queue max (decoder.max_queue_depth) | 4 | 4.0 / 4.0 / 4.0 (21) | does not differ | 4.0 (13) | does not differ |
| queue overflow drops / 10 min | 7.79 | 4.07 / 12.28 / 20.52 (21) | does not differ | 10.51 (13) | at the edge (beyond p90/p10) |
| share rx->output >= 40 ms (rx_to_output_histogram_ms) | 0.0016 | 0.001 / 0.001 / 0.003 (21) | does not differ | 0.002 (13) | does not differ |
| slow events >=50 ms / min (slow_events_ge_50_ms) | 97.74 | 81.29 / 100.44 / 148.61 (21) | does not differ | 15.95 (13) | differs (outside all 13) |
| audio underruns / 10 min (audio.underruns) | 40.06 | 33.43 / 65.09 / 3511.48 (21) | does not differ | 61.77 (13) | at the edge (beyond p90/p10) |
| audio starvation events (audio.prolonged_starvation_events) | 2 | 2.0 / 8.0 / 37.0 (21) | does not differ | 4.0 (13) | does not differ |
| lost packets / min (video.lost_packets) | 3.23 | 1.13 / 9.3 / 165.1 (21) | does not differ | 9.41 (13) | does not differ |
| FEC unrecoverable groups / 10 min | 10.02 | 3.76 / 13.91 / 36.04 (21) | does not differ | 22.37 (13) | at the edge (beyond p90/p10) |
| loss guard episodes / 10 min (loss_guard_episodes) | 10.02 | None / None / None (0) | not known | None (0) | not known |
| loss guard frames held / 10 min (loss_guard_frames_held) | 110.2 | None / None / None (0) | not known | None (0) | not known |
| loss guard longest hold ms (loss_guard_max_hold_ms) | 424 | None / None / None (0) | not known | None (0) | not known |
| stall signals sent / 10 min (stall_signal_stalls_sent) | 5.57 | 0.0 / 0.63 / 206.56 (21) | does not differ | 0.0 (13) | at the edge (beyond p90/p10) |
| round trip p50 ms (table rtt_p50_ms) | None | None / None / None (0) | not known | 84.0 (9) | not known |
| pauses / 10 min (table pauses_per_10min) | 2.23 | 0.0 / 0.0 / 2.72 (21) | does not differ | 0.0 (13) | at the edge (beyond p90/p10) |
| hub seconds under 58 frames, share | 0.004 | 0.003 / 0.006 / 0.027 (21) | does not differ | 0.003 (13) | does not differ |
| hub mean packets a frame, p50 (frame sizes) | 13.656 | 13.617 / 13.712 / 13.783 (21) | does not differ | 10.167 (13) | differs (outside all 13) |
| hub seconds with mean under 2 packets a frame, share | 0.0 | 0.0 / 0.0 / 0.0 (21) | does not differ | 0.0 (13) | does not differ |
| hub load1 max (host samples) | 2.636 | 2.507 / 3.211 / 3.738 (21) | does not differ | 3.75 (13) | differs (outside all 13) |
| hub temp max C (host samples) | 58.62 | 55.12 / 58.12 / 62.38 (21) | does not differ | 66.38 (13) | differs (outside all 13) |
| hub encoder CPU % p50 (host samples) | 36.7 | 35.7 / 36.8 / 40.9 (21) | does not differ | 36.6 (13) | does not differ |
| hub emulator CPU % p50 (host samples) | None | 21.7 / 33.8 / 41.9 (21) | not known | None (0) | not known |
| host samples | 18 | 11.0 / 15.0 / 23.0 (21) | does not differ | 18.0 (13) | does not differ |
| PCSX2 vu_program_compiled lines / min | 13.33 | 0.0 / 0.0 / 0.0 (1) | differs (outside all 1) | 0.14 (13) | differs (outside all 13) |
| PCSX2 vu_branch_stall lines / min | 1.56 | 0.0 / 0.0 / 0.0 (1) | differs (outside all 1) | 0.0 (13) | differs (outside all 13) |
| PCSX2 vif_unpack_compiled lines / min | 5.22 | 0.0 / 0.0 / 0.0 (1) | differs (outside all 1) | 1.97 (13) | does not differ |
| PCSX2 pine_client lines / min | 1.67 | 0.0 / 0.0 / 0.0 (1) | differs (outside all 1) | 0.14 (13) | at the edge (beyond p90/p10) |

C's 16 largest output gaps (slow_events_top_gap: elapsed s, gap ms): 532 s 526, 517 s 257, 155 s 255, 138 s 228, 444 s 218, 17 s 133, 9 s 114, 239 s 106, 510 s 102, 190 s 99, 372 s 92, 319 s 91, 363 s 91, 126 s 90, 295 s 90, 37 s 89

C's recovery rows (native_stream_recovery.log), seconds into the session:
- +0.8 s remote_config {'why': "not an overlay address: the LAN, today's behaviour (the four not in force)"}
- +1.8 s ps2_session {}
- +3.6 s pad_slots {}
- +13.4 s session_started {}
- +532.0 s state_saved {}
- +532.1 s desync_pause {'trigger': 'client_stall', 'age_ms': 522.0}
- +532.1 s client_stall {'age_ms': 522}
- +533.0 s input_release {'why': 'loss', 'via': 'stall_end'}
- +533.1 s resumed {'via': 'stall_end'}
- +534.2 s ps2_states {'via': 'stall_end'}
- +539.8 s session_end_bye {}
- +540.2 s session_ended {}
- +540.4 s state_save_skipped {'reason': 'state_ended'}

C's 2-s rows under 58 fps (elapsed s, fps): 3 56.0, 9 47.4, 17 56.4, 138 52.7, 157 53.1, 237 57.8, 445 52.1, 517 52.2, 531 47.2

C's hub seconds under 58 frames (s, frames, mean packets): 0 2 38.5, 542 38 12.184

PS2 one-pad pinned sessions, the same game as C or not: 20261112T235224Z-ps2 same late/min 3.62 gap 168, 20261113T032549Z-ps2 other late/min 2.45 gap 102, 20261113T034009Z-ps2 other late/min 1.74 gap 90, 20261113T035658Z-ps2 other late/min 4.63 gap 695, 20261113T041551Z-ps2 other late/min 1.63 gap 106, 20261113T043936Z-ps2 other late/min 2.72 gap 110, 20261113T044616Z-ps2 other late/min 1.86 gap 185, 20261113T145125Z-ps2 other late/min 6.33 gap 207, 20261113T151111Z-ps2 other late/min 2.73 gap 122, 20261113T162528Z-ps2 other late/min 3.42 gap 149, 20261113T180822Z-ps2 other late/min 2.75 gap 140, 20261113T182533Z-ps2 other late/min 2.1 gap 151, 20261113T225401Z-ps2 same late/min 9.17 gap 156
