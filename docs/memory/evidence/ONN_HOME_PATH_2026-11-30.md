---
memory_schema: 1
as_of: 2026-11-30
status: EVIDENCE — session A, with the user, the onn at home, 22:20-23:09Z. handoffs/ONN_HOME_PATH_TASK.md run in its order (drawn D, S, F, then O). The rule: NOT SHOWN (all four lines smooth; every part short; no slow link; part D itself had little loss). Every drop-in of this sitting off, twenty-one lines. Nothing adopted; nothing committed
---

# ONN HOME PATH — the direct path's start rate, stronger FEC, the overlay path, one sitting on the onn (2026-11-30)

1. **Pre-registered** (`e32cc80d…`) before any change; **the drawn order: D, S, F**, then O (always last, the
   prompt's correction). One PS2 game, one pad, save 1, in every part; the onn on E with its three properties.
2. **The user's lines:** D "Very smooth with very little frame drops noticed"; S "Smooth but more noticeable frame
   drops than last" → asked: smooth; F "Smooth as the first, maybe even a little smoother but there was one longer
   drop"; O "Smooth, a few frame drops. The average" → asked: smooth. **All four smooth.**
3. **Every part SHORT** (3.91, 2.63, 2.32, 3.65 min: all under 4), recorded as short, not replayed.
4. **Little loss tonight in every part:** after FEC 1.0 (D), 3.8 (S), 3.0 (F), 4.1 (O) a minute; unrecoverable
   groups 0.51, 0.76, 0.86, 1.10 a minute. Part D, the baseline, had none of the heavy loss the sitting was set to
   take away (the onn's direct median 6.5; this evening's 21:36Z stream 1,313).
5. **The link:** channel 36 (5180 MHz) in every part, part O included; receive rate p50 117 Mbps in all four; slow
   (≤ 58 Mbps) in 0 of 116 (D), 2 of 59 (S), 0 of 69 (F), 0 of 109 (O) rows: **no part a slow link**. Signal −66 /
   −66 / −66 / −65 dBm.
6. **The rule: NOT SHOWN** — the user's lines do not differ. No part is better by it either: none had unrecoverable
   groups under half part D's (0.26 a minute), and part D's line is already smooth.
7. **The overlay app on the onn** (part O, the tunnel's cost): **44.7 % of one core** at the mean and the median,
   among the eight largest in all 13 samples; the others' CPU 147 % against 103 % in the direct parts. The app's own
   CPU 115-126 % in every part.
8. **Seen, not part of the rule:** the two parts that start low (S at 5000, O at 4000) had more late frames (20.1,
   20.0 a minute against 8.4, 6.5) and more panel refreshes shown twice (334, 397 against 284, 308), and the user
   named some frame drops in both. n 1 a part, all short.
9. **Not told by the record:** whether the onn's Wi-Fi network changed for part O (the user: "Using the tailscale
   app"; the channel stayed 36). Cowork's note says the overlay path at home runs over the house's Wi-Fi: if the onn
   stayed on the hub's own Wi-Fi, part O tested B256's third difference (the route), not its first (the network).
   And part F's `scheme_source` could not be read after the fact (the relay's status is live only; see §4).

## Before anything (22:20Z)
- 22:20Z: outside 02:45-05:30Z. `git status --short` empty at HEAD `221aac19` (queue CD); `git ls-files` names
  `docs/memory/handoffs/ONN_HOME_PATH_TASK.md`.
- Active: `privyhub-companion`, `privyhub-diag`, the `privyhub-session-review.timer` only. No game running.
- Twenty-one drop-ins, twenty-one lines; `e1_suite` `ADOPTED` (21) equals the companion's live environ; no
  `PRIVYHUB_*` in the user manager.
- The onn: one device. The app read back: one path, sha256 `990770b1…` (E), ab5d6aea / 367.
  `debug.privyhub.frame_pace` 1, `shown_pace` 1, `press_timing` 1 (all still set; none set again), `loss_guard` empty.
  The onn dreaming (screensaver) at the start.

## 0. The way back (written before any change)
- **The hub.** This sitting's drop-ins, each in `~/.config/systemd/user/privyhub-companion.service.d/`:
  `onn-sampler.conf` (`PRIVYHUB_ONN_SAMPLER=1`, the whole sitting), `lan-start.conf`
  (`PRIVYHUB_LAN_START_RUNG=5000`, part S only), `fec-lan.conf` (`PRIVYHUB_FEC_SCHEME_LAN=xor8_2`, part F only).
  **Off** = the drop-in moved to `~/privyhub_dropins_off/` (an older `onn-sampler.conf` already there from the
  background sitting is kept: this sitting's copy goes in as `onn-sampler.conf.home_path`), then
  `systemctl --user daemon-reload` and one `systemctl --user restart privyhub-companion` **with no game running**.
  Done when: twenty-one drop-ins, twenty-one lines, `e1_suite` `ADOPTED` = the live environ.
- **The onn.** Nothing installed, nothing set. E stays with `frame_pace` 1, `shown_pace` 1, `press_timing` 1 (read
  back at the close). If the user moved the onn to another network for part O, the user puts it back (hand step 7).
- No other hub config, flag or unit is changed. The Opal is not touched.

## 1. Pre-registered (22:21Z, before any change)
- `onn_home_path_2026-11-30/onn_home_path_preregistration.md`, sha256 `e32cc80d…` (beside it in `.sha256`): the
  parts, the rule and its caveat, the sampler addition, the correction (part O always last; the draw over D, S, F).
- The drawn order: recorded there; not told to the user until the rule is read.

## 2. The sitting
- 22:22:11Z, no game running (the companion's `active_source` empty, no emulator process): `onn-sampler.conf`
  (`PRIVYHUB_ONN_SAMPLER=1`) written, daemon-reload, one restart: active; twenty-two drop-ins, twenty-two lines
  (the twenty-one + the sampler). This is part D's hub state (the first part drawn).
- **The live read proved before play** (two direct reads 15 s apart into `~/onn_hp_work/proof_samples.jsonl`, not
  the session log; the onn at its home screen / screensaver): both rows whole; memory available 712 MB; thermal 0;
  kills 0; the onn's network 2.7 kB/s; the others 81.5 % of one core (the system 27 + 7 + 6 + 6 %, other apps
  24 + 6 + 1 %).
- Hand step 1, 22:25:48Z: the user: "Using the tailscale app." So **part O runs**, last (hand step 6).
- Hand step 2, 22:32:03Z: the user: "1" (save 1, every part). Part D's hub state already live (the sampler only); no game running.
- The user had already started the game (PS2, launched 22:31:53Z), after part D's state went live (22:22:11Z): **this game is part D**. Hand step 3 given as "you've already started … play about 5 minutes, end it".
- **Part D** (report 22:35:56Z, 3.91 min: **SHORT**, under 4 minutes, recorded as short, not replayed; report
  `frame_pace` 1): the user: "Very smooth with very little frame drops noticed". Plainly smooth: not asked again.
- 22:36:26Z, no game running: `lan-start.conf` (`PRIVYHUB_LAN_START_RUNG=5000`) written, daemon-reload, one restart.
  Active; twenty-three drop-ins, twenty-three lines (the twenty-one + the sampler + `PRIVYHUB_LAN_START_RUNG=5000`; `PRIVYHUB_REMOTE=1` live, so the umbrella reads it). Part S's hub state.
- **Part S** (report 22:40:06Z, 2.63 min: **SHORT**, recorded as short, not replayed): the user: "Smooth but more
  noticeable frame drops than last". Mixed: asked once which it is closer to (below).
- 22:40:44Z, no game running: `lan-start.conf` moved to `~/privyhub_dropins_off/`; `fec-lan.conf`
  (`PRIVYHUB_FEC_SCHEME_LAN=xor8_2`) written; daemon-reload, one restart.
  Active; twenty-three drop-ins, twenty-three lines (the twenty-one + the sampler + `PRIVYHUB_FEC_SCHEME_LAN=xor8_2`; no `LAN_START` line). Part F's hub state.
- Asked once (22:42:08Z): the user: "Smooth". Part S = smooth.
- **Part F** (report 22:50:22Z, 2.32 min: **SHORT**, recorded as short, not replayed): the user: "Smooth as the
  first, maybe even a little smoother but there was one longer drop". Plainly smooth: not asked again.
- 22:51:05Z, no game running: `fec-lan.conf` moved to `~/privyhub_dropins_off/`; daemon-reload, one restart.
  Active; twenty-two drop-ins, twenty-two lines (the twenty-one + the sampler). Part O's hub state.
- **Part O** (the user put the onn on Tailscale with the Tailscale app; report 23:02:37Z, 3.65 min: **SHORT**,
  recorded as short, not replayed): the user: "Smooth, a few frame drops. The average". Mixed: asked once which it is
  closer to: the user (23:05:36Z): "Smooth". Part O = smooth.
- Hand step 7: the user: "Done" (the onn back the way it was for home). Read from the hub: the onn's Wi-Fi again on
  channel 36 (5180 MHz).

## 3. The close (23:09Z)
- 23:09:08Z, no game running: `onn-sampler.conf` moved to `~/privyhub_dropins_off/onn-sampler.conf.home_path`;
  daemon-reload, one restart: active; **twenty-one drop-ins, twenty-one lines, `e1_suite` `ADOPTED` = the live
  environ**; no `PRIVYHUB_*` in the user manager. Active: the companion, diag and the review timer only.
- The onn: one device; E `990770b1…`; `frame_pace` 1, `shown_pace` 1, `press_timing` 1, `loss_guard` empty.
  Nothing installed or set on the onn in this sitting.

## 4. Each part, read (23:10-23:20Z)
Sources: `tools/frame_pace_read.py` on each report; `tools/session_review.py ingest --settle-min 0` into a table copy
(`~/onn_hp_work/sessions_copy2.jsonl`; the hub's own table untouched); the reports' `video`; the heartbeat rows
(`logs/games/native_stream_heartbeat.log`, and for part D the diag keeper's copies, the live log having rotated);
the sampler's rows (`logs/games/onn_samples.jsonl`, git-ignored; the overlay app picked out there by its name, written
here by kind only).

| | D | S | F | O |
|---|---|---|---|---|
| hub change | none (+ the sampler) | `LAN_START_RUNG=5000` | `FEC_SCHEME_LAN=xor8_2` | none; the onn on the overlay |
| path in the table | lan | lan | lan | remote-direct |
| start rung / top rung | 7000 / 7000 | **5000** / 5000 | 7000 / 7000 | 4000 / 4000 |
| stream | 22:32:01-22:35:56Z | 22:37:28-22:40:06Z | 22:48:03-22:50:22Z | 22:58:58-23:02:37Z |
| length (the report) | 3.91 min **short** | 2.63 min **short** | 2.32 min **short** | 3.65 min **short** |
| the user | smooth ("Very smooth …") | smooth (asked; "Smooth but more noticeable frame drops") | smooth ("… one longer drop") | smooth (asked; "Smooth, a few frame drops") |
| lost a minute before / after FEC | 3.83 / 1.02 | 5.31 / 3.80 | 6.90 / 3.02 | 16.43 / 4.11 |
| **unrecoverable groups** (a minute) | 2 (**0.51**) | 2 (**0.76**) | 2 (**0.86**) | 4 (**1.10**) |
| FEC recovered packets | 11 | 4 | 9 | 45 |
| late frames a minute (`stale_per_min`) | 8.43 | 20.12 | 6.47 | 19.99 |
| panel trust | panel | panel | panel | panel |
| panel never shown / shown twice a minute | 5.88 / 283.6 | 7.59 / 334.1 | 6.47 / 308.2 | 8.22 / 397.4 |
| press to shown p50 / p95 (presses) | 84.8 / 131.0 ms (41) | 87.6 / 113.0 ms (17) | 82.7 / 111.2 ms (28) | 95.8 / 126.7 ms (19) |
| link rx p50 (range) | 117 (117-234) Mbps | 117 (29-234) | 117 (87-234) | 117 (117-234) |
| rows at ≤ 58 Mbps | 0 / 116 | 2 / 59 | 0 / 69 | 0 / 109 |
| slow link? | no | no | no | no |
| channel; rssi p50 | 36; −66 dBm | 36; −66 | 36; −66 | 36; −65 |
| the onn: the app's CPU p50 (% of one core) | 123.6 | 117.4 | 125.8 | 115.3 |
| the onn: the others' CPU p50 / p90 | 102.8 / 105.1 | 103.1 / 113.2 | 102.6 / 105.5 | **147.3 / 151.4** |
| the overlay app's CPU (mean; in the top eight) | — (0 of 14) | — (0 of 10) | — (0 of 8) | **44.7 %** (13 of 13) |
| the onn's network p50 (device total) | 9.75 Mbps | 7.31 | 11.06 | 12.27 |
| sampler rows / errors; memory min; kills; thermal | 14 / 0; 685 MB; 0; 0 | 10 / 0; 659; 0; 0 | 9 / 0; 685; 0; 0 | 14 / 0; 609; 0; 0 |

- **Part S's start rung read 5000** (the table's `start_rung` from the keeper): the flag took. It did not climb (2.6 min).
- **Part F's `scheme_source`: not read.** The relay reports it only in its live status, which no log keeps, and the
  onn's report counts only the first parity (`fec_parity_packets` / packets 0.161 in F against 0.160 in D: the Q
  parities are not counted there). What was shown: the companion's environ held `PRIVYHUB_FEC_SCHEME_LAN=xor8_2`
  for the stream, the session was on the direct path (`lan`), and the onn's received rate was 11.06 Mbps against D's
  9.75 at the same rung (+13 %, as 8+2's +12.5 % of packets would give). Likely 8+2; not shown by the relay itself.
- **Part O's network rate** (12.27 Mbps at 4000) likely counts the tunnel's traffic twice (the onn's tunnel
  interface and its Wi-Fi both in the device total); not checked.

## 5. The rule, read (23:20Z)
- **A part better?** No. Half part D's unrecoverable groups is 0.26 a minute: S 0.76, F 0.86, O 1.10, none under. And
  part D's line is smooth, so no part can be "smooth where part D is not".
- **Not shown? Yes:** the four lines do not differ (all smooth; two asked once).
- **Verdict: NOT SHOWN**, with:
  - **every part short** (2.3-3.9 min, all under the 4 minutes);
  - **the slow-link caveat:** no part read 29-58 Mbps most of the time (S 2 of 59 rows, the rest none), so nothing is
    excluded as "slow link" — but also the heavy loss (B257: 170 a minute at ≤ 58 Mbps) never came: part D lost
    1.0 a minute after FEC. Tonight's link did not give the parts the loss they were built to take away, so this
    sitting cannot say whether S, F or O would take it away. n 1 a part.
- Nothing adopted; nothing to Cowork for adoption.

## Outside git
- `~/onn_hp_work/` (the two proof reads, the table copies). `~/privyhub_dropins_off/`: `lan-start.conf`,
  `fec-lan.conf`, `onn-sampler.conf.home_path` (this sitting's), beside the older `onn-sampler.conf`. Nothing deleted.
- The rows naming processes stay in the git-ignored `logs/games/onn_samples.jsonl`.
