---
memory_schema: 1
as_of: 2026-12-01
status: EVIDENCE — session A, with the user, the onn at home, 00:32-01:05Z. handoffs/ONN_BUILD_F_AND_CLUMPS_TASK.md run in its order. F `b35e7179…` (248b88a4 / 372) on the onn; the user's yes: F kept, the pin moved to F, three suites OK. The clumps: air in both parts. The Wi-Fi lock: NOT SHOWN. Nothing else adopted; nothing committed
---

# ONN BUILD F AND THE CLUMPS — one build, one restart, one sitting (2026-12-01)

1. **F** `b35e7179…` (248b88a4 / 372) built clean from the committed tree, hashed and pre-registered (`f3e2d041…`)
   before the install; installed over E 00:36Z on the user's "Yes"; never an uninstall.
2. **Every `debug.privyhub.*` property cleared;** one short stream read F's defaults: `frame_pace_why` "default: tv"
   (target 1), `shown_pace_why` / `press_timing_why` "default: on", `shown_pace.arrival` present.
3. **One hub restart** (00:41:43Z, no game running, no config change): the B262 send rows live (`send_gap_hist` in
   454 of 460 1-s rows). 21 lines before and after.
4. **The drawn order: as_today, low_latency.** One PS2 game, one pad, save 1. 7.5 and 6.96 min: neither short.
5. **The user:** part 1 "Ran pretty smooth, minor noticable issues" → asked: smooth; part 2 "Smooth, more noticeable
   issues than last one" → asked: smooth.
6. **Where the clumps are: air, in both parts.** The hub's send gaps over 50 ms 0.0 % (none over 25 ms); the last
   packet's arrivals 2.74 / 2.63 % over 50 ms; the shown share the same (2.72 / 2.65 %).
7. **The Wi-Fi lock: NOT SHOWN** (`arr_last_over_50_share` 0.0263 against 0.0274; the lock's part, by the user, had
   more noticeable issues, still smooth).
8. **Both parts:** late frames 2.5 / 4.7 a minute; lost after FEC 3.3 / 3.5 a minute; unrecoverable 0.67 / 0.86 a
   minute; the link 117 Mbps p50, no row at ≤ 58 Mbps, channel 36; press to shown p50 / p95 83 / 120 and 86 / 125 ms.
9. **The close:** `wifi_lock` back to empty. The user: **"Yes"** — F kept; the pin moved to F in its three places;
   `e1_suite --self-test`, `test_c3_l4_nft_night` (33), `test_e1_remote` (21) OK. `KNOWN_ISSUES`: one insertion.
10. **The hub unchanged** (21 lines); the Opal not touched; nothing committed. E's file kept at
    `PrivyHub/app/build/one_build_ab5d6aea/`.

## Before anything (00:32Z)
- 00:32Z: outside 02:50-05:30Z. `git status --short` empty at HEAD `248b88a4` (queue CF); `git ls-files` names both
  task files (`ONN_BUILD_F_AND_CLUMPS_TASK.md`, `HOME_TRIAL_ON_TASK.md`).
- Active: `privyhub-companion`, `privyhub-diag`, the `privyhub-session-review.timer` only. No game running (the
  companion's `active_source` empty; no emulator process).
- **The companion's lines: 21** (21 drop-ins; 21 `PRIVYHUB_*` lines in the live environ).
- `grep -c chooseFromSystem PrivyHub/app/src/main/java/streaming/FramePace.kt` → 1; `companion/send_pace.py` present.
- The onn: one device; the app read back one path, sha256 `990770b1…` (E), ab5d6aea / 367.
  `debug.privyhub.*` read: `frame_pace` 1, `shown_pace` 1, `press_timing` 1, `loss_guard` empty (set, empty);
  `wifi_lock` empty (not set). As expected.

## 0. The way back (written before the build)
- **The onn:** E = `PrivyHub/app/build/one_build_ab5d6aea/app-debug.apk`, sha256 read again 00:33Z:
  `990770b10af6d6a9bdf7261a20d3a92ec35a69b17966ebe006716284281e6172` (matches).
  - Back = `adb install -r -d` E, then read back (one path, `990770b1…`, ab5d6aea / 367). **Never an uninstall.** If
    `-d` is refused: stop and tell the user.
  - Then `frame_pace`, `shown_pace`, `press_timing` set back to 1, `wifi_lock` back to empty (as read), each read back.
- **The pin** (`tools/e1_suite.py` `EXPECT_APK`, `tools/c3_l4_nft_night.py` `ADOPTED_APK_SHA256`,
  `tools/test_c3_l4_nft_night.py`) moves to F only at the user's yes at the close. Otherwise E goes back on, the pin
  unchanged.
- **The hub:** no config change in this task; the one restart only loads committed code (`send_pace.py`). Nothing to
  undo.
- This record is kept outside the tree (`~/onn_f_work/`) until F is built, so the build reads clean.

## 1. Build F (00:32-00:33Z)
- H = `248b88a4`; `git status --porcelain` empty before and after; `sh ./gradlew :app:assembleDebug --offline
  --no-daemon`: BUILD SUCCESSFUL (log `~/onn_f_work/build.log`).
- `output-metadata.json`: versionName **248b88a4** (H exactly, no "+dirty"), versionCode **372** (above E's 367).
- **F** = `PrivyHub/app/build/one_build_248b88a4/app-debug.apk`, sha256
  **`b35e7179c9664dc3bb8ce82300f015d53c7aab5a7800f4f5ef02acab54d2a5ff`** (recorded 00:33Z, before any install).
- This record moved into the tree only after the build.

## 2. Pre-registered (00:33Z, before any install)
- `onn_build_f_2026-12-01/onn_build_f_preregistration.md`, sha256 `f3e2d041…` (beside it in `.sha256`): the two
  parts, their drawn order (not told to the user until the rules are read), the rules.

## 3. F on the onn, then the hub
- Hand step 1, 00:36Z: the user: "Yes".
- 00:36:40Z, no game running: `adb install -r` F: "Success". Read back: one path, sha256 `b35e7179…` (F),
  248b88a4 / 372. The properties survived the install (`frame_pace` 1, `shown_pace` 1, `press_timing` 1,
  `loss_guard` empty).
- 00:36:49Z: every `debug.privyhub.*` set before cleared (`setprop … ""`): `frame_pace`, `shown_pace`,
  `press_timing`, `loss_guard`, and `wifi_lock` (set empty, its value as read): each read back empty.
- Hand step "one short stream", 00:39-00:40Z: the user started a game and backed out to the PrivyHub menu ("Done").
  The report (00:40:04Z, 22.9 s): app 248b88a4 / 372; `debug_properties` {} (none set);
  **`frame_pace_target` 1, `frame_pace_why` "default: tv"; `shown_pace_why` "default: on" (`shown_pace_on` true);
  `press_timing_why` "default: on" (`press_timing_on` true); `shown_pace.arrival` present** (`first_packet`,
  `last_packet`). All as the task expects.
- Backing out left the game **paused** on the hub (health: `game_active` true, `paused` true,
  `native_stream_active` false; the emulator up). The restart needs no game running: the user asked to end it.
- The user: "Ended". Health: `game_active` false, `native_stream_active` false; no emulator process.
- **00:41:43Z: one `systemctl --user restart privyhub-companion`, no game running** (no config change): active;
  21 drop-ins, 21 lines; `PRIVYHUB_SHOWN_PACE=1` live, so `send_pace.py` loads.
- 00:41:51Z, no game running: part 1 (the first drawn) `wifi_lock` as read before anything: empty; read back empty. The user told to play until 7:50 pm Eastern (00:50Z), giving 5 minutes after a start of up to 3 minutes.
- **Part 1** (report 00:50:41Z, **7.5 min**, not short): the user: "Ran pretty smooth, minor noticable issues". Not plainly smooth or frame drops: asked once which it is closer to (below). The hub's 1-s frame rows since the restart carry `send_gap_hist` (454 of 460 rows in 00:4x-00:5xZ; `cap_to_send_hist`, `send_gaps_over_25` too): B262 live. After backing out, health read `game_active` false.
- Asked once (00:51Z): the user: "Smooth". Part 1 = smooth.
- 00:51:57Z, no game running (health `game_active` false, no emulator process): part 2 `wifi_lock` set to
  `low_latency`; read back `low_latency`. The user told to play until 8:00 pm Eastern (01:00Z).
- **Part 2** (report 00:59:46Z, **6.96 min**, not short): the user: "Smooth, more noticeable issues than last one". Mixed: asked once which it is closer to (below).
- Asked once (01:01:33Z): the user: "Smooth". Part 2 = smooth (the user's own words: more noticeable issues than part 1).

## 4. The two parts, read (01:01-01:05Z)
Sources: `tools/session_review.py ingest --settle-min 0` into a table copy (`~/onn_f_work/sessions_copy.jsonl`; the
hub's own table untouched); `tools/frame_pace_read.py` on each report; the reports' `video`; the heartbeat rows.

| | part 1: as_today | part 2: low_latency |
|---|---|---|
| `wifi_lock` (the report) | not set (no lock fields) | `wifi_lock_mode` low_latency, `wifi_lock_held` true |
| stream | 00:43:11-00:50:41Z | 00:52:48-00:59:46Z |
| length (the report) | 7.5 min | 6.96 min |
| the user | smooth ("Ran pretty smooth, minor noticable issues"; asked: "Smooth") | smooth ("Smooth, more noticeable issues than last one"; asked: "Smooth") |
| **`clumps_at`** | **air** | **air** |
| `hub_send_over_50_share` | 0.0 | 0.0 |
| **`arr_last_over_50_share`** | **0.0274** | **0.0263** |
| `shown_over_50_share` | 0.0272 | 0.0265 |
| `hub_send_gaps_over_25` | 0 | 0 |
| `arr_last_over_25` / `shown_over_25` | 1,971 / 1,178 | 1,945 / 1,097 |
| late frames `stale_per_min` | 2.53 | 4.74 |
| panel never shown / shown twice a minute (trust "panel") | 6.67 / 281.5 | 6.46 / 282.1 |
| lost a minute before / after FEC (`loss_pre/post_fec_per_min`) | 4.00 / 3.33 | 10.20 / 3.45 |
| unrecoverable groups (`video.fec_unrecoverable_groups`; a minute) | 5 (0.67) | 6 (0.86) |
| link rx p50 (`link_rx_mbps`, range); rows ≤ 58 Mbps | 117 (117-234); 0 of 222 | 117 (117-234); 0 of 207 |
| channel; `link_rssi_p50` | 36; −66 dBm | 36; −65 dBm |
| press to shown p50 / p95 (presses) | 82.7 / 119.8 ms (87) | 85.9 / 124.8 ms (99) |
| frame_pace (default tv, 1): dropped / empty beats a minute | 278 / 274 | 276 / 276 |

- Part 2's table row has no `path` / `start_rung` yet (the keeper's row not yet copied at the read); its heartbeat
  rows and report are the direct path's as part 1's.
- The short check stream (00:39:41-00:40:04Z, 23 s, defaults): 1,729 lost a minute in its 23 s (its start), late
  frames 44.6 a minute; not a part.

## 5. The rules, read (01:05Z)
- **Where the clumps are: air in both parts.** The hub sends evenly (no send gap over 50 ms, none over 25 ms); the
  frames' last packets arrive with 2.6-2.7 % of gaps over 50 ms, and the shown share matches the arrivals'
  (2.7 %). The clumps come between the hub's socket and the app: the Wi-Fi delivery.
- **The lock: NOT SHOWN.** Part 2's `arr_last_over_50_share` 0.0263 is not under half part 1's (0.0137); part 1's
  0.0274 is not under half part 2's (0.0132). The lines: both smooth; the user said part 2 had more noticeable issues.
- **Short parts:** none (7.5 and 6.96 min).
- Nothing adopted but F at the user's word. The Wi-Fi lock is only reported.

## 6. The close
- 01:02:02Z: `wifi_lock` back to the value read before anything (empty); read back empty.
- The user: **"Yes"** (keep F). F stays; no property set on the onn (F's defaults; `wifi_lock` set empty, as read).
- The pin moved to F in its three places, a comment above each constant naming this record: `tools/e1_suite.py`
  `EXPECT_APK`, `tools/c3_l4_nft_night.py` `ADOPTED_APK_SHA256`, `tools/test_c3_l4_nft_night.py`.
  `tools/e1_suite.py --self-test` E1_SUITE_SELF_TEST_OK; `tools/test_c3_l4_nft_night.py` 33 OK;
  `tools/test_e1_remote.py` 21 OK.
- `docs/KNOWN_ISSUES.md`: one line inserted at the top of the list (insertion only).
- At 01:04:55Z: the onn F `b35e7179…`; every `debug.privyhub.*` empty. The hub: 21 drop-ins and lines; the companion,
  diag and the timer only; no game running. **A reboot of the onn no longer matters for pacing:** F's defaults need
  no property.

## Outside git
- `~/onn_f_work/` (the build log, the table copy). Nothing deleted.
