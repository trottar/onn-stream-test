---
memory_schema: 1
as_of: 2026-12-03
status: EVIDENCE — session B, queue CO (B305-B312), software only, read line about 06:10Z. Living with the in-app connection the user chose on 12-03. Nothing adopted; nothing committed; no adb to the onn or the tablet (B306's one try refused by this session's permission layer, not made); no device APK built; the emulator only under queue CM's rules
---

# B305-B312: living with PrivyHub's own connection (2026-12-03)

1. **B305:** every 12-03 stream started at the floor because the TV's far end was the house's public address — the hub's own (the house one step beyond the Opal); the read now counts that (`how: same_public`) and a private far end beyond the Opal (`beyond_upstream`), under the same 25 ms ping; a far phone still reads away. Tests 12 + b289's 17, three runs. `OVERLAY_HOME_ON_TASK.md` written, not run.
2. **B306:** nothing scheduled reads the onn's adb; the hand-run tools that did now say "the onn is on its own connection: not read over adb" and take the app's own report; `e3_state --check` reads `ok` true with nobody playing (APK `UNREAD`: tonight's app sends no hash; the next build does). **The one adb try was not made:** this session's permission layer refused it. Tests 12, three runs.
3. **B307:** Home and back froze the picture 3 times in 5 (the hub's fresh picture came while the screen was away and was dropped). Now the app keeps it and shows it on return, and a watch ends the stream the clean way with code `resume_no_picture` if no picture comes in 15 s. **Never frozen after the change: 29 counted returns, 21 picked up by themselves (0.75-1.1 s by the app's count), 8 ended with the code.** Open: RESUME after the code during the hub's own stall recovery showed no picture (the hub's frames need a keyframe; it ignores the app's request) — a hub change. Not shown without the node (the emulator's direct path is refused by the hub). Tests 11, three runs.
4. **B308:** the settings window's rows scroll inside a bounded box; Save and Cancel stay on screen; no keyboard until a field is chosen; the D-pad reaches every row. Shown at 1920×1080 (densities 213 and 320), 1200×2000 (240 and 320) and 1280×720: all pass, the D-pad down to Cancel. Tests 2, three runs.
5. **B309:** the menu says "Connected: <the hub's name>, through PrivyHub's own connection", never a loopback address (shown in the emulator).
6. **B310:** late frames and queue overflows ride every heartbeat; the minutes table has a "late frames" column (pairwise, resets skipped). Tests 10, three runs.
7. **B311:** the home trial holds 3 draws (fec 2, today 1), "not yet" against 20 a side; no one left to draw. `HOME_TRIAL_OFF_TASK.md` written, not run.
8. **B312:** the 13 ms is not in the app's own stages: between the hub's forward and the app's receive (+1.7 ms each way at the p50) and a frame's worth of packets waiting in the app's receive socket (9.9 KB median in I, 0 in S); the late frames follow the node's burstier arrivals on four busy cores. Five properties (absent = tonight's build): receive and feed priority, input queue, the node's GOGC / GOMAXPROCS. Shown harmless in the emulator: each alone and all together, no code, 96.4-98.2 % shown against 98.2 % with none. `ONN_INAPP_COST_TASK.md` written. Tests 3, three runs.
9. **Tests:** the JVM suite 507, 0 failures (once; the new 20 three runs); the hub's suites that cover a changed file once: 59 of 61 pass (59 test folders that import a changed module, `tools/test_e1_remote.py`, `e1_suite --self-test`); **2 fail, the same at HEAD** (checked in a separate worktree, removed after): `b71_disc_swap` (a count in `emulator_manager.py`, 8 against 6) and `input_hold_b8` (1347 against 1348 ms) — neither touches a changed file's lines; the redact check OK (with the pad ids from the rotated heartbeat logs).
10. Nothing adopted; nothing committed; the hub's config unchanged (twenty-two lines); no unit restarted; the emulator off at 08:19:04Z (its adb server stopped).

## B305 — the TV at home reads at home
- **12-03's rows** (`remote_config`, the recovery log): `overlay_home` `direct` true, `private` false, `upstream` false →
  `why: not_upstream`. The far end the hub's overlay client reported for the onn's app node was a public address equal
  to one of the hub's own public endpoints (`Self.Addrs`): the house's router. The hub sits behind the Opal, the Opal
  behind the house's router; the onn is on the house's Wi-Fi, one step beyond the Opal.
- **The read now** (`companion/overlay_home.py`): at home when the far end is direct and (a) private on the hub's
  upstream network (`how: upstream`, as B289), or (b) **the hub's own public address** (`same_public`: behind the same
  router), or (c) private beyond the upstream network (`beyond_upstream`). Every case still needs the ping under 25 ms,
  not relayed, the endpoint unmoved. A far phone: its own public address (not the hub's) → `not_upstream`; a relay →
  `relayed`; a carrier's shared address range never counts as public; IPv6 never counts. The row carries `same_public`
  and `how` (`remote_umbrella.py`).
- **Tests:** `tests/b305_overlay_home_beyond` (12): 12-03's case at home, beyond the Opal at home, b289's own case
  unchanged, a far phone, relayed, a shared NAT and a tunnel caught as slow, a moved endpoint, no own endpoints, failed
  reads, IPv6, the row's source. `tests/b289_overlay_home` (17; its roaming list no longer holds a private address
  beyond the upstream network — that is B305's at-home case now). Three runs each, OK.
- **Not live:** read only with `PRIVYHUB_OVERLAY_HOME_START=1`, absent tonight. `handoffs/OVERLAY_HOME_ON_TASK.md`:
  the twenty-third line at the user's word, every count moved together, including the two HOME_TRIAL_ON missed at first
  (`test_b157.py`'s 24 / 22 folders and its `(24, 22)` check), and one short stream reading `how` and the start rung.

## B306 — the onn on its own connection
- **What breaks tonight without the onn's adb** (read from the units, timers, crontab and tools; nothing run against the
  onn): nothing scheduled reads it — `privyhub-diag` has no adb, the review timer reads the hub's logs only, the
  companion's sampler and quiet stop are off. The hand-run tools: `e1_suite` runs refused ("preflight not clean");
  `e3_state --check` false; `diag_check` / `trip_check` said "adb off-LAN"; `c3_l4_nft_night` refuses at its preflight
  (before sudo or nft); `d7_regression`, the probes and the Opal-run scripts fail or wait for adb. Nothing alerts; no exit
  code gates another job.
- **The one try:** with nobody playing, one `adb connect` to the far end the hub's overlay client reports for the onn's
  app node — **refused by this session's permission layer before it ran; not retried, not worked around.** The onn's
  adb reach from the hub is unread.
- **Now:** `e1_suite.preflight()` adds `onn_own_connection` (no adb, and the onn's last raw report's `path` is
  `overlay_in_app`) and the words "the onn is on its own connection: not read over adb"; the APK check takes the app's
  own report when adb does not answer (`CONFIRMED` / `MISMATCH` from the app's hash, `UNREAD` from an app that sends
  none: tonight's, build `6b7a1d66`, the pin's); `apk_ok` passes `UNREAD` only on the own connection. A run still needs
  adb ("a run needs the onn over adb"). `diag_check` / `trip_check` print the same words. The app (next build) hashes
  its own APK in the background and sends `apk_sha256` on each heartbeat; the hub keeps it only as 64 hex characters.
- **`e3_state --check` live** (tools are read from the tree): `ok` true with nobody playing, `apk` `UNREAD`, `adb`
  false, `onn_own_connection` true. Tests `tests/b306_onn_own_connection` (12, with the rotated-log case), three runs.

## B307 — Home and back
- **Where it froze** (the hub's recovery log beside the app's heartbeats): a Home press while the hub was pausing for
  a client stall (`PAUSED_RECOVERING`) — the hub hands the stall over and restarts its encoder about 5 s later and sends
  the new parameter sets and keyframe **once**; the screen was away, there was no decoder (SurfaceHold, B32, closes it
  with the surface), so they were dropped; on return the decoder waited for parameter sets that never came again and the
  hub waited for a client that never showed a picture. The stream screen stayed up with no code.
- **Before** (test build `80d1a7dc…`, the in-app node, 06:56-06:58Z, 5 cycles of Home, 5 s away, back): **2 picked up
  (2.5 s), 3 frozen** (stream screen on top, no frame shown in 8 s and more, no code) until Back.
- **The change** (`streaming/ResumeWatch.kt`, wired in `NativeStreamActivity`):
  1. While the screen is away, the last parameter sets, the last keyframe and up to 3 frames after it are kept
     (`AwayKeyframe`; the decoder's queue holds 4); on return a decoder is built from them at once.
  2. Until the picture is back, a decoder that has not shown 10 frames gives way to the hub's next parameter sets
     (its restart's keyframe follows them). A decoder that is working stays, as before.
  3. The watch: 10 frames shown within **15 s** of the return = picked up; none by 1.5 s → one keyframe request (the hub
     honours it only with its loss guard, off tonight; harmless otherwise); none by 15 s → the stream ends as Back ends
     it (the paused frame, the menu's PAUSED with RESUME) with **"The picture did not come back. Code:
     resume_no_picture"**, a log line and the report's `resume_watch` object (returns, picked up, keyframes asked, ended,
     the last pick-up in ms, kept keyframes shown, decoder resets). 15 s because the hub's own recovery sent its keyframe
     up to about 13 s after the stall in the emulator (a 6-s first bound ended streams the hub was about to recover).
- **After, the in-app node** (`emulator`, 07:10-07:54Z, each run 5 cycles; "quick" = a first Home and back, then the
  measured Home 1.5-3 s later, inside the hub's pause, the case that froze):

| build | run (5 cycles asked) | picked up by itself | ended with the code | frozen |
|---|---|---|---|---|
| watch only, 6 s | 5 s between | 1 | 1 → RESUME showed the menu's stream, but the hub had ended the game's session: the rest not counted | 0 |
| + kept keyframe, 6 s | 5 s between / 1 s between / quick 3 s | 5 / 5 / 0 | 0 / 0 / 2 (RESUME: picture, then none) | 0 |
| + 15 s bound | quick 3 s / quick 1.5 s | 5 / 0 | 0 / 1 → RESUME: no picture | 0 |
| + a reset at 1.5 s (dropped: it threw away the hub's restart keyframe) | quick 1.5 s | 0 | 1 → RESUME: no picture | 0 |
| + kept-only give-way rule | quick 1.5 s / 5 s between | **5** (0.75-0.82 s by the app's count) / 0 | 0 / 1 → RESUME: no picture | 0 |
| **final** (any decoder not yet picked up gives way) | 5 s between / quick 1.5 s | 0 / 0 | 1 / 1, the first cycle each → RESUME: no picture | 0 |

  (A run stops when RESUME brings no picture. "Picked up" = the hub's heartbeats show 30 more frames shown and the
  screen's picture moving.) **Never frozen after the change: all 29 counted returns picked up (21) or ended with the code (8)
  within the bound.** The final build's two runs both met the hub's stall handover on their first cycle (the hub's own pause at
  about 13 s into each stream); in one the hub sent no frame at all for 14.5 s and resumed just as the watch ended.
- **Not right yet — RESUME after the code in that case:** the hub's session ends while it is still recovering; the
  next stream receives frames at 60 a second and shows 1-4 (`stuck_checking_stability` / `stuck_starting_decoder`
  on the stream screen): the hub's frames after its stall handover cannot be decoded without a keyframe, and the hub
  ignores the keyframe request (its loss guard is off). The app cannot fix that alone; see "what I would change".
- **Without the node: not shown.** In the emulator the direct path (the hub's own name as Hub host, the setting off)
  is refused by the hub: `endpoint-class-mismatch` on every request (the emulator's own setup: what it declares is not
  the class the hub sees). The change is in the stream screen and the same on either path. The emulator's settings
  were put back (`<hub>.local`, the setting on).
- Tests `B307ResumeWatchTest` (11: the watch's four outcomes, the 15-s case, a fresh decoder counting from zero, the
  kept keyframe, too much after it, no parameter sets, the activity's wiring), three runs.

## B308 — the settings window on a TV
- **Why:** the window's custom panel took every pixel its rows asked for and left the buttons none; an EditText
  first took the focus and opened the keyboard.
- **Now** (`SettingsLayout.kt`, `MainActivity`): the rows sit in a scroll view bounded at the screen's height less
  230 dp (never under 96 dp); the window starts with the keyboard hidden (`SOFT_INPUT_STATE_ALWAYS_HIDDEN`, it opens
  when a field is chosen); every row is chained for the D-pad, the last row's down is Cancel (a scroll view whose rows
  overflow kept that press for scrolling at 1080 px / 320 dpi and at 720 px).
- **Shown in the emulator** (`wm size` / `wm density`, reset after; build `a7bb3e02…`):

| screen | density | Save / Cancel / Diagnostics on screen | keyboard at open | first focus | D-pad down reaches |
|---|---|---|---|---|---|
| 1920×1080 (the onn's panel) | 213 | yes | no | the Hub host row | all 9 rows, then Cancel |
| 1920×1080 | 320 | yes | no | the Hub host row | all 9 rows, then Cancel |
| 1200×2000 (the tablet's) | 240 | yes | no | the Hub host row | all 9 rows, then Cancel |
| 1200×2000 | 320 | yes | no | the Hub host row | all 9 rows, then Cancel |
| 1280×720 (the emulator) | 213 | yes | no | the Hub host row | all 9 rows, then Cancel |

  The keyboard stayed closed through each walk. Before the change (CN, 12-03) Save sat below the 720-px screen.
- Tests `B308SettingsLayoutTest` (2: the bound at five screens and the floor; the wiring), three runs.

## B309 — the hub's name, never a loopback address
- `OverlayInApp.shownHost`: a loopback dial host shows "<the hub's name>, through PrivyHub's own connection" (the
  name from the app's own setting; "the hub" when empty); every other host as before. The three "Connected: …" lines
  in the menu use it. **Shown in the emulator:** "Connected: PrivyHub, through PrivyHub's own connection" (the
  emulator's hub name setting). JVM test `B306B309B310Test`.

## B310 — late frames per heartbeat
- The app sends `stale_output_drops` and `queue_overflow_drops` on each heartbeat (next build); the hub keeps them
  (`plugins/games.py` whitelist, `native_stream_heartbeat.py` LOSS_FIELDS) once the companion restarts with this tree.
  `session_review.py`: the heartbeat rows carry `late` / `overflow`; `minute_late` (pairwise, skipping a counter reset,
  None for an older app) and a "late frames" column in the minutes table. Tests `tests/b310_late_frames` (10), three runs.
  With it, a part's halves can be read (12-03's rule 3 could not).

## B311 — the home trial
- `data/home_trial_state.json`: 3 draws (`fec` 2, `today` 1), the last 12-02 03:30Z, one pending entry;
  `session_review.py trial`: "today 0 play (0 slow-link), fec 2 (1); not yet" (the rule: 20 play sessions of 5 minutes
  or more an arm, 5 on a slow link). It draws only direct-path sessions from a tv; since 12-03 the onn plays through
  PrivyHub's own connection (an overlay session), the tablet is a handheld: no one is left to draw.
  `handoffs/HOME_TRIAL_OFF_TASK.md`: line 22 out at the user's word, the rows and state kept, every count −1 with the two.

## B312 — the in-app connection's cost
- **Read from** the two sitting reports' `press_timing` (stage p50s) and `decoder`, and the sampler's rows
  (`logs/games/onn_samples.jsonl`, 05:46-05:55Z and 05:58-06:08Z):

| | Part I (in-app) | Part S (the Tailscale app) |
|---|---|---|
| press to shown p50 / p95 | 86.5 / 112.1 ms | 73.6 / 103.9 ms |
| stage p50 uplink = downlink | 7.5 ms | 5.8 ms |
| stage p50 hub apply to forward | 31.0 ms (9,740 tags with a known capture) | 27.0 ms (3,001) |
| stage p50 send wait / dispatch / receive to shown | 17.3 / 12.3 / 28.1 ms | 18.2 / 13.2 / 28.4 ms |
| control round trip | 341 ms | 61 ms |
| late (stale) / overflows | 106 / 30 (11.8 / 3.3 a minute) | 50 / 13 (5.1 / 1.3) |
| the app's receive socket queue, sampler median / max | 9,856 / 47,360 bytes | 0 / 60,672 bytes |
| PrivyHub's CPU p50 | 170.9 % of a core | 118.1 % (the Tailscale app 45.8 %) |

- **Where the 13 ms is:** not in the app's own stages (equal). Between the hub's forward and the app's receive: +1.7 ms
  each way at the p50 (soft: I's clock offset is ± 170 ms from its 341-ms control round trip), and a frame's worth of
  packets waiting in the app's receive socket at a typical sample in I (none in S). The hub's 4.1 ms more from apply to
  forward is on different press samples, not the TV's. **Where the late frames are:** the node hands packets on in
  bursts and the receive thread shares four cores with the node's own work (the whole box 275 % of 400 %); a frame read
  late decodes behind its successor and is dropped as stale; overflows follow the same clumps. Likely, not proven: one
  stream a part; p50s of stages do not sum.
- **The candidates, each its own property, absent = tonight's build** (`streaming/InAppCost.kt`; the report's
  `inapp_cost` names what was used; all five in `BuildIdentity.DEBUG_PROPERTIES`): `debug.privyhub.recv_priority` and
  `feed_priority` (`display` / `urgent_display` / `audio` / `urgent_audio`: the video receive and decoder feed threads),
  `debug.privyhub.input_queue` (2-32; tonight 4), `debug.privyhub.inapp_gogc` (25-1000 or `off`) and
  `inapp_gomaxprocs` (1-8), set as the Go runtime's environment before the node's library loads — whether the runtime
  reads it in the app's process is unproven; a library-side setting needs a rebuild and a new pin, not made. Tests
  `B312InAppCostTest` (3).
- **Shown harmless in the emulator** (build `a7bb3e02…`, 08:06-08:18Z; one short stream each through the in-app node,
  read back before each, all five empty before and after):

| set | length | shown | overflows | late | code | `inapp_cost` / `debug_properties` |
|---|---|---|---|---|---|---|
| none | 17.8 s | 98.2 % | 6 | 13 | none | absent / empty |
| `inapp_gogc=200` | 16.4 s | 97.8 % | 5 | 16 | none | gogc 200 / that one |
| `inapp_gomaxprocs=2` | 17.7 s | 98.2 % | 2 | 16 | none | gomaxprocs 2 / that one |
| `recv_priority=urgent_display` | 17.8 s | 96.4 % | 8 | 20 | none | recv_priority -8 / that one |
| `feed_priority=urgent_display` | 17.7 s | 98.2 % | 5 | 14 | none | feed_priority -8 / that one |
| `input_queue=8` | 16.4 s | 97.7 % | 0 | 22 | none | input_queue 8 / that one |
| all five | 16.3 s | 97.8 % | 1 | 20 | none | all five / all five |

  Harmless only: 16-18-s streams in an emulator say nothing about the onn's cost.
- `handoffs/ONN_INAPP_COST_TASK.md`: the 60-second check first; the onn's adb as B306 leaves it (unread; the setup with
  the Tailscale app on, off for each stream, if the far end does not answer); one candidate at a time against none.

## Rules kept
- **Checked first:** only `privyhub-companion` and `privyhub-diag` active, and the session-review timer; the
  companion's lines read: **twenty-two** `PRIVYHUB_*` (read again at the close: 22); `git status --short` clean but for
  the prompt files; nobody playing.
- No config, flag or drop-in of the live hub changed; no unit restarted; no sudo, no nft; the Opal untouched. Nothing
  installed on the onn or the tablet; **no device APK built** (every build x86_64, for the emulator only:
  `80d1a7dc…` before, then `3398fd86…`, `89072049…`, `58c6b7ee…`, `c51fb6f1…`, `2ccc96ff…`, `f6164591…`, `41b036a2…`,
  `a7bb3e02…` — the last is the tree). **No adb to the onn or the tablet:** B306's one try was refused by this
  session's permission layer before it ran.
- **The emulator, under queue CM's rules** (nobody playing read before each stream): about 25 streams 06:5x-08:18Z,
  each ended with "Don't Save" (RetroArch writes the game's own battery file and the hub its recovery state at close, as
  every stream; no user slot touched, no SAVE); its display size and density changed for B308 and reset; the debug
  properties set for B312 and cleared (read back empty); the Hub host set to the hub's plain name for the direct-path
  try and put back to `<hub>.local` with the setting on. Off at 08:19:04Z, its adb server stopped.
- **Redact check OK** (`~/privyhub_toolchains/tmp/co_redact.py`: CN's check, the pad ids read from the live and the
  rotated heartbeat logs) over every added line of the tree's diff, the new files, this record and the handoffs. One
  address-like line found in a source comment (the overlay's shared range) and reworded before the check passed. The
  hub's name was read into variables, never written.
- **Goes live without a commit:** the hand-run tools (`e1_suite`, `e3_state`, `diag_check`, `trip_check`,
  `session_review`) read from the tree. The companion's changes (B305's read, B306/B310's heartbeat fields) at its next
  restart; B305's read only with the twenty-third line. The app's at the next build.
- **Nothing deleted by hand.** Left under `~/privyhub_toolchains/tmp/`: the scripts (`co_nav.py`, `co_home.py`,
  `co_home_quick.py`, `co_dialog.py`, `co_b312.sh`, `co_suites.sh`, `co_redact.py`), their results (`co_home_*.json` /
  `.err`, `co_b312_*`, `co_suites_out.txt`, `co_ki_lines.txt`, `co_added_lines.txt`), the build and test logs
  (`co_build_*.log`, `co_jvm_*.log`) and the nine test APKs (`co_*_x86_64.apk`, 168 MB). **`co_home_after_inapp.json`
  holds the menu's text after one ended stream, a game's title among it** (the script kept only the buttons' words
  after that run); outside the tree, never copied in. `PrivyHub/app/build/` holds the x86_64 build (git-ignored).
