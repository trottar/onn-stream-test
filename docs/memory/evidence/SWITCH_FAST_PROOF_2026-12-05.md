SWITCH FAST PROOF: 8/11 checks as written (not met: 1/3 the bar, 5 a stream screen on a game moving away, the first device told inside 0.5 s); press → game resumed median 7.28 s (was 8.87 s), worst 9.88 s (was 10.62 s; 17.79 s with one slow climb); lines kept: PRIVYHUB_SWITCH_FAIL_FAST, PRIVYHUB_PS2_BOOT_WAIT | not met: PRIVYHUB_SWITCH_INFLIGHT, PRIVYHUB_SWITCH_SAVE_ASIDE, PRIVYHUB_SWITCH_ONE_CALL; the companion's lines 25 → 27

---
memory_schema: 1
as_of: 2026-12-05
status: EVIDENCE — session A, handoffs/SWITCH_FAST_PROOF_TASK.md part one (_cowork_prompt.txt; read line 16:51Z, 11:51 Eastern, on befc6405; closed 17:41Z). The emulator and a scripted second device; nobody at a TV. Part two (the three devices) not run: it waits for the user's "ready". The user's message said "keep all": each line kept only by its own check (task step 7) — two kept, three not. Nothing committed by session A
---

## The checks, one line each (seconds from the press unless said; the table below)

Step 3 (the menu read by screenshots a quarter-second apart, never a REFRESH):
1. **NOT MET — 1 / 3, the bar.** Six tries, each 4.4-4.7 s from `switch_started` (or the take-over's notice) to "Playing on Proof script" / SWITCH HERE on the bar, each 0.6-1.1 s after the script's game resumed: from the menu 4.46 s, 4.69 s; from inside the stream 4.68 s, 4.42 s (the stream itself closed with "stream cannot start why=not_owner" at the hub's word); the take-over ("Move it here", `ownership_taken`) 4.64 s, 4.42 s. "Moved to Proof script" (the status line) showed by +0.7 s every time, and the hub's word for the emulator was "away" (owned_here false; the take-over's owner word changed 1.2 s after its notice). **Cause, read in the code:** the bar does set its label to "Playing on <name>\nSWITCH HERE" from the moving word, but `MainActivity.kt` (`showGameSessionBannerUi`, `gameSessionPreviewLabel.visibility = if (hasPausedFrame) GONE`) hides the label whenever a paused picture exists — and a game being switched is paused until the other device resumes it. Screens `shots/165719.720Z.png`-`165723.464Z.png`, `170256.142Z`-`170302.396Z`.
2. **NOT MET — 5, no stream on a game moving away.** The script's Switch here held (the join in its answer, no stream start; 17:04:44Z). The emulator's preview, title and the game's page Resume, each tapped: **each opened a stream screen** ("Stabilizing game… Starting encoder") for about 1.3 s, which then closed itself with "This game is playing on Proof script, so it can't open here. Choose Switch here on the menu to play it here." The rows, three times: `switch_refused reason=owned_here` (the app pressed Switch here, because the hub had said "away"; the hub still holds the first device as owner until the other's picture, so it refused), then `not_owner call=native-stream-start moving=1` (the app's answer to `owned_here` opens the stream), then `not_owner call=native-stream-stop moving=1`. No question shown. The script then joined (stream start, ready; `cast_done`). Screens `shots/170448.170Z`-`170449.900Z.png`.
3. **Met — 10, a refused stream closes itself with words inside 2 s.** Produced as written: the script's switch held (17:06:16Z); `adb root` on the emulator; `am start` of `.streaming.NativeStreamActivity` with the menu's extras (the app's own stored hub host, read from its settings in scratch and never printed; `EXTRA_CAST_WATCH`, `EXTRA_CAST_SWITCH`). The hub refused the start `not_owner … moving=1` at 17:06:21.60Z; "This game is playing on Proof script, so it can't open here. Choose Switch here on the menu to play it here." up by 21.97Z; the screen gone by 23.25Z: **1.65 s**. Screens `170620.678Z`-`170623.251Z.png`.
4. **Met — 10, the restarted app.** The emulator's bar SWITCH HERE (17:06:53Z): one `switch_started`, **one `move_joined`** (in the switch's own answer, `switch_one_call` 1189 ms); `am force-stop` **3.7 s after its `switch mark answer`, not right after** (my wait read a log capture that had stopped: see the run); the app started again: its first poll (17:07:06.5Z) "cast join dropped: a switch this run did not press for" — not joined, no second `move_joined`; the hub's bound `cast_failed` at **45.04 s**; the script told "PrivyHub emulator test didn't start it. The game is paused here." with RESUME; its RESUME played.
5. **Met — 17, Don't Save after a failed switch.** The emulator's video port taken inside the emulator (`nc -u -l`, the last proof's listener); its bar SWITCH HERE (17:08:28.8Z): bind failed at 17:08:31.88Z (hub clock), **`switch_join_failed` + `cast_failed` 0.04 s later**, the script told with RESUME at 17:08:32.11Z (3.15 s from the press). The script ended Don't Save (`stop`, 17:08:44Z): **`kept_dropped` requests 1, dropped true**; no recovery index, `save_available` false. The listener stopped (no `nc` left). The emulator's next start of that game (17:11:31Z, after the app's restart and one REFRESH to load its list): "Start from the game's normal boot, or load one of its PrivyHub save states?" — **no** "Recovery Save — The stream was lost…".

Step 4 (twenty switches; 17:12-17:24Z):
6. **Met — one join each, no launch call.** The script's Switch here ten times, each `switch_started`, one `move_joined`, `switch_one_call` ok, `cast_done`, no launch call, the script's own launch never needed (the join came in the answer). The emulator's Switch here fourteen times (END → Switch here seven, the bar's SWITCH HERE seven): each one `switch_started`, one `move_joined` (`join_in_answer` in the app's log, no launch call), no `join_refused`, no `FATAL`, no press or join dropped; **9 showed the game, 5 lost the picture to the emulator's own decoder** (`resume_no_picture`, counted apart: the bound gave each back to the script at 45.9-46.3 s with RESUME). Every kept save finished before its game resumed (`switch_kept` 219-418 ms, ok, each before `switch_resume_waited`, which was **0 ms** every time).
7. **NOT MET — the first device told inside 0.5 s (B357's SAVE_ASIDE check).** In step 4: 0 of 24 (0.80-2.76 s); in the whole run 4 of 40 (0.03 s, each where the game was already paused on the emulator's menu). The save is beside now (its 0.2-0.4 s no longer holds the answer), but the pause and the stop of the first device's stream are still before the notice: about 0.9-1.4 s, **2.6-2.8 s in 12 of 40** (either direction).

Step 5:
8. **Met — every give-back with its row and RESUME.** The bound (`cast_failed` 45.0-46.3 s: the restarted app's switch and the 6 lost pictures), the taken port (`switch_join_failed`, 0.04 s after the failed bind), the refused stream (the script's game untouched, its stream started when it joined); each time the script's notice "PrivyHub emulator test didn't start it. The game is paused here." with RESUME and its RESUME played. No failed kept save happened (`switch_kept ok=false` never).

Step 6 (`PRIVYHUB_PS2_BOOT_WAIT=1`; a PS2 game with slot 1 and no other slot; Load Save → Slot 1; END → Don't Save):
9. **Met — two quick starts.** The first start: "PS2 pause: hotkey after the boot 0.3s (booted True; presses 1, pressed again 0)"; PCSX2's log ELF Loading 2.01 s → Pausing 2.12 s; "PS2 load: slot 1 … ok; picture ok 0.9s". Quick start 1 (Launch 16 s after the end): the same line, one press, ELF 1.84 s → Pausing 1.94 s, no "paused first", picture ok 0.9 s. Quick start 2 (Launch 6.2 s after the end): one press, ELF 1.87 s → Pausing 1.97 s, no "paused first", picture ok 0.9 s. Each ended Don't Save.

The run:
10. **Met — saves.** Every game ended Don't Save by its owner (the switched SNES game twice by the script, the PS2 game three times on the emulator's END); no SAVE pressed. Slots 1-3, their pictures and the index: the same hashes before and after (209 lines; `diff` shows only the four below). **Scratch, changed:** one SNES game's slot 0 and its picture (17:24:09Z, the last switch's keep) and its slot 9 and its picture (17:02:15Z, a stall save in step 3). No recovery save left (no recovery index at the end; the only one made, in 17, was dropped by Don't Save).
11. **Met — the close.** Kept as below (two lines, the proof drop-in out, one restart with nobody playing, 27 lines); the test pairing removed (`cmp` equal before and after the restart; the script's setup refused `unknown-device`); no listener left; the emulator off and its adb server stopped.

## The table of seconds (from the press)
Sources: the press — the app's `switch mark press` (the emulator; its clock 0.106 s behind the hub's, measured three times, corrected) or the script's own stamp; the first device told — `switch_started` (the notice in the same step); the join — `switch_one_call` (the join in the switch's answer; `move_joined` 0-7 ms before it); the stream's start — the hub's access log, `native-stream-start` answered from the joining device; the first picture — the app's "resume watch: picked up after …" line, else "≤" the first heartbeat reporting output; the game resumed — `cast_done`. The script's stream is a null sink (ready 1 s after its start).

| case | switch (hub, Z) | joins | press → call | → first device told | → join (in the answer) | → stream's start | → first picture | → game resumed | switch_kept ms | switch_resume_waited ms | move_joined | launch calls |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3, 1/3 away from the menu, try 1 | 16:57:19 | script | 0.00 | 0.03 | 1.39 | 2.69 | n/a (null stream) | 3.80 | 367 | 0 | 1 | 0 |
| 3, back (bar), try 1 | 16:58:52 | emulator | 0.00 | 0.89 | 2.06 | 3.50 | no picture (the emulator's decoder) | cast_failed 45.94 (the bound) | 278 | — | 1 | 0 |
| 3, back (bar), try 2 | 17:00:11 | emulator | 0.00 | 1.37 | 2.65 | 3.93 | ≤ 5.50 | 5.53 | 301 | 0 | 1 | 0 |
| 3, 1/3 away from the stream, try 1 | 17:01:05 | script | 0.00 | 2.76 | 4.05 | 5.35 | n/a (null stream) | 6.47 | 323 | 0 | 1 | 0 |
| 3, back (bar) | 17:01:28 | emulator | 0.00 | 2.69 | 3.97 | 5.24 | ≤ 6.72 | 6.84 | 395 | 0 | 1 | 0 |
| 3, 1/3 away from the stream, try 2 | 17:01:46 | script | 0.00 | 2.73 | 4.23 | 5.26 | n/a (null stream) | 6.38 | 399 | 0 | 1 | 0 |
| 3, back (bar) | 17:02:03 | emulator | 0.00 | 1.06 | 2.37 | 3.63 | 6.40 | 8.35 | 219 | 0 | 1 | 0 |
| 3, 1/3 away from the menu, try 2 | 17:02:23 | script | 0.00 | 0.03 | 1.37 | 2.67 | n/a (null stream) | 3.78 | 270 | 0 | 1 | 0 |
| 3, back (bar); then take-over 1 | 17:02:42 | emulator | 0.00 | 0.75 | 2.10 | 3.39 | 5.88 | 7.56 | 418 | 0 | 1 (+1, the take-over's) | 0 (+1, the take-over's) |
| 3, back (bar); then take-over 2 | 17:03:19 | emulator | 0.00 | 0.98 | 2.26 | 3.60 | 5.83 | 7.29 | 265 | 0 | 1 (+1, the take-over's) | 0 (+1, the take-over's) |
| 3, back (bar) | 17:04:20 | emulator | 0.00 | 0.91 | 2.12 | 3.45 | ≤ 4.93 | 6.57 | 333 | 0 | 1 | 0 |
| 3, 5: held, the taps, then the script's stream | 17:04:44 | script | 0.00 | 0.03 | 1.47 | 41.20 | n/a (null stream) | 42.31 | 280 | 0 | 1 | 0 |
| 3, back (bar) | 17:05:56 | emulator | 0.00 | 0.96 | 2.17 | 3.43 | ≤ 4.98 | 5.10 | 250 | 0 | 1 | 0 |
| 3, 10: held, the direct open, then the script's stream | 17:06:16 | script | 0.00 | 0.03 | 1.21 | 23.24 | n/a (null stream) | 24.34 | 302 | 0 | 1 | 0 |
| 3, 10: the restarted app (force-stopped after its answer) | 17:06:56 | emulator | 0.00 | 0.82 | 2.01 | 3.28 | none (the app force-stopped) | cast_failed 45.85 (the bound) | 230 | — | 1 | 0 |
| 3, 17: the port taken | 17:08:30 | emulator | 0.00 | 1.33 | 2.54 | 3.92 | none (the port taken) | switch_join_failed 3.15 | 344 | — | 1 | 0 (+1, the next start's) |
| 4, round 1 | 17:12:15 | script | 0.00 | 0.95 | 2.39 | 3.42 | n/a (null stream) | 4.54 | 271 | 0 | 1 | 0 |
| 4, round 1 (END) | 17:12:29 | emulator | 0.03 | 0.93 | 2.36 | 3.66 | no picture (the emulator's decoder) | cast_failed 45.96 (the bound) | 274 | — | 1 | 0 |
| 4, round 2 (bar) | 17:13:52 | emulator | 0.00 | 1.23 | 2.40 | 3.70 | no picture (the emulator's decoder) | cast_failed 46.31 (the bound) | 219 | — | 1 | 0 |
| 4, round 2 again (bar, the app restarted) | 17:15:06 | emulator | 0.00 | 1.31 | 2.56 | 3.92 | ≤ 5.43 | 5.58 | 284 | 0 | 1 | 0 |
| 4, round 3 | 17:15:26 | script | 0.00 | 2.68 | 3.90 | 4.93 | n/a (null stream) | 6.04 | 362 | 0 | 1 | 0 |
| 4, round 3 (END) | 17:15:40 | emulator | 0.00 | 0.94 | 2.14 | 3.45 | no picture (the emulator's decoder) | cast_failed 45.97 (the bound) | 248 | — | 1 | 0 |
| 4, round 5 (END) | 17:17:19 | emulator | 0.02 | 1.04 | 2.30 | 3.64 | ≤ 5.16 | 5.29 | 305 | 0 | 1 | 0 |
| 4, round 6 | 17:17:59 | script | 0.00 | 2.70 | 4.14 | 5.17 | n/a (null stream) | 6.28 | 318 | 0 | 1 | 0 |
| 4, round 6 (bar) | 17:18:09 | emulator | 0.00 | 2.76 | 4.11 | 5.37 | ≤ 6.95 | 7.01 | 352 | 0 | 1 | 0 |
| 4, round 7 | 17:18:37 | script | 0.00 | 0.88 | 2.10 | 3.13 | n/a (null stream) | 4.24 | 322 | 0 | 1 | 0 |
| 4, round 7 (END) | 17:18:50 | emulator | 0.00 | 0.92 | 2.18 | 3.44 | 5.71 | 7.67 | 314 | 0 | 1 | 0 |
| 4, round 8 | 17:18:59 | script | 0.00 | 0.88 | 2.06 | 3.09 | n/a (null stream) | 4.22 | 276 | 0 | 1 | 0 |
| 4, round 8 (bar) | 17:19:09 | emulator | 0.00 | 2.76 | 4.00 | 5.30 | ≤ 6.82 | 7.42 | 295 | 0 | 1 | 0 |
| 4, round 9 | 17:19:18 | script | 0.00 | 2.72 | 4.19 | 5.23 | n/a (null stream) | 6.34 | 379 | 0 | 1 | 0 |
| 4, round 9 (END) | 17:19:32 | emulator | 0.01 | 0.98 | 2.39 | 3.68 | ≤ 5.25 | 7.40 | 297 | 0 | 1 | 0 |
| 4, round 10 | 17:19:43 | script | 0.00 | 2.63 | 3.91 | 4.94 | n/a (null stream) | 6.05 | 348 | 0 | 1 | 0 |
| 4, round 10 (bar) | 17:19:53 | emulator | 0.02 | 2.74 | 3.89 | 5.18 | ≤ 6.69 | 7.28 | 246 | 0 | 1 | 0 |
| 4, round 11 | 17:20:05 | script | 0.00 | 0.99 | 2.40 | 3.71 | n/a (null stream) | 4.82 | 295 | 0 | 1 | 0 |
| 4, round 11 (END) | 17:20:19 | emulator | 0.00 | 1.01 | 2.33 | 3.62 | no picture (the emulator's decoder) | cast_failed 46.05 (the bound) | 311 | — | 1 | 0 |
| 4, round 12 (bar) | 17:21:18 | emulator | 0.00 | 0.91 | 2.21 | 3.47 | no picture (the emulator's decoder) | cast_failed 45.97 (the bound) | 283 | — | 1 | 0 |
| 4, round 13 (END) | 17:22:35 | emulator | 0.02 | 2.60 | 3.83 | 5.11 | ≤ 6.62 | 6.75 | 353 | 0 | 1 | 0 |
| 4, round 14 | 17:23:38 | script | 0.00 | 1.11 | 2.37 | 3.41 | n/a (null stream) | 4.51 | 316 | 0 | 1 | 0 |
| 4, round 14 (bar) | 17:23:51 | emulator | 0.00 | 2.76 | 3.93 | 5.17 | 7.93 | 9.88 | 271 | 0 | 1 | 0 |
| 4, round 15 | 17:24:09 | script | 0.00 | 0.80 | 2.09 | 3.11 | n/a (null stream) | 4.22 | 320 | 0 | 1 | 0 |

**Beside the last proof** (`SWITCH_APP_PROOF_2026-12-05.md`, its table; good switches only, i.e. ended `cast_done`):

| | this run, step 4 | this run, all | last proof |
|---|---|---|---|
| the emulator joins: press → game resumed, median | **7.28 s** (9) | 7.15 s (16) | **8.87 s** (11) |
| the emulator joins: worst | **9.88 s** | 9.88 s | **10.62 s** (17.79 s with its slow climb) |
| the emulator joins: best | 5.29 s | 5.10 s | 6.71 s |
| the script joins (null stream): median / worst | 4.68 / 6.34 s (10) | 4.68 / 6.47 s (14) | 4.53 / 6.34 s (11 switches) |
| → first device told | 0.80-2.76 s | 0.03-2.76 s | 0.9-1.3 s; 2.8-3.2 s in 6 of 30 |
| told → join | 1.15-1.47 s (in the answer) | 1.15-1.50 s | 1.1-1.5 s (the separate launch call) |
| join → stream's start | 1.03-1.36 s | 1.03-1.44 s | 1.0-1.4 s |
| the emulator's lost pictures | 5 of 14 | 6 of 22 with a free port | 3 of 14 |

- **Median, both runs:** the emulator's good joins 7.28 s now (step 4; 7.15 s over the run) against 8.87 s; the script's 4.68 s against 4.53 s.
- **Worst, both runs:** 9.88 s now against 10.62 s (17.79 s counting the last proof's slow climb); the script's 6.34-6.47 s against 6.34 s.
- **Where the remaining seconds sit** (the emulator's good joins): **the first device told 0.75-1.4 s, 2.6-2.8 s in 6 of 16** — the pause and the stop of the first device's stream, still before the notice (the kept save itself now runs beside in 0.22-0.42 s and was always done before the ready); **the join 1.15-1.41 s** — the same cost as the separate launch call it replaced: one call saves the app's round trip, not the join's own work in the hub (`switch_one_call` 1172-1442 ms); **the stream's start 1.24-1.36 s** after the join — the capture and encoder spawned and their first frame; **the first picture 2.2-2.8 s** after the start where the app logged it (≤ 1.5-1.6 s where only a heartbeat bounds it); **the app's join gate 1.5-2.0 s** after a logged first picture (three clean ticks). So a typical emulator switch is about 1.0 + 1.3 + 1.3 + 2.5 + 1.7 s; the hub-side half (told, join, start ≈ 3.6-5.4 s) is unchanged by the two cuts, and the 3 s the user wants needs the stream kept warm across a switch (B357.4) and a shorter gate.
- **The emulator's own lost pictures** (`resume_no_picture`, its `goldfish` decoder): 6 in the run (5 in step 4; one after "picked up" then "the picture stopped"), each given back by the 45-s bound; not the hub's. One app restart after the second (as in the last proof); the rest went on without one.

## Before
- Read line 16:51Z (11:51 Eastern), just outside 14:35-16:50Z; nothing near 03:45Z; the 16:37Z catch-up already run (16:37:35Z); the 120 minutes to 18:51Z.
- Nobody playing at the first read (`active` and `paused` false); nobody played after: the run's own watcher (the hub's owner word once a second, an alarm on any owner but the two test devices) never raised; read again before both restarts and every game start.
- Only `privyhub-companion` and `privyhub-diag` active (the `privyhub-session-review` timer installed and waiting). **25** companion `PRIVYHUB_*` lines (names read only); none of the five in any (25 drop-ins).
- `git status --short` empty. HEAD `befc6405` (queue CZ: `tests/b356_switch_inflight`, `tests/b357_switch_fast` tracked).
- `tests/b356_switch_inflight` 21, `b357_switch_fast` 12, `b346_switch` 19, `b352_switch_fail_fast` 8, `b353_ps2_boot_wait` 8, all OK; JVM in a clean worktree of HEAD: `B356SwitchInFlightTest` 8, `B351MenuFollowsOwnerTest` 8, `B352JoinOnceTest` 10, all OK.
- **The ways back** written first (scratch `ways_back.txt`). **Slots:** 209 lines hashed (every slot file the index names, the states folder, the index; no recovery index). `paired_devices.json` copied (`c6e0c10d…`, the same as the last proof's copy). The counts that name the companion's lines written down (scratch `counts_before.txt`).
- **The build:** the overlay library `8e45a2be…` = `AAR_PIN`; built in a clean detached worktree of HEAD (`local.properties` copied in; `git status --porcelain` empty; removed and pruned): x86_64 test build `befc6405` / 425, `d6d264b5…`, 19,291,788 bytes (`PrivyHub/app/build/switch_fast_proof_befc6405/`, git-ignored); installed on the emulator over its test copy (`9f687792` / 422), read back `d6d264b5…`. No property set (`debug.privyhub.join_gate` empty: the join gate on).

## Set-up
- The emulator: headless, its own adb server and serial, its network on throughout; on 16:52:54Z; its log kept with `logcat` to scratch. **The capture stopped at 17:03:53Z when `adb root` (check 10) restarted the emulator's adbd; the gap was filled from the device's own log buffer from that second at 17:07Z (the app's lines of checks 5 and 10 are there)**, but my force-stop in the restarted-app case waited on the stopped file (3.7 s late).
- "Proof script" paired (signed setup, its media host declared, a local null sink bound), polled with `sw=1` as a handheld every 0.25 s. The emulator's app kept its pairing "PrivyHub emulator test" (handheld). Its list was empty after the install, after the restarted-app case and after leaving the app once: one REFRESH each to load it, never to read an owner.
- The script's Switch here took the join from the switch's answer (`join` present: no launch call); the take-over is the same game's launch with `take_over=1`.

## The proof drop-in
`switch-fast-proof.conf`: exactly `[Service]` and the five lines; daemon-reload; one restart **16:54:23Z**, nobody playing: **30** lines (25 + the five), `status` `cast.switch` = `{v: 1, fail_fast: 1, inflight: 1, save_aside: 1, one_call: 1}`; the journal from then to 17:33Z (read with its zone): no error, exception or traceback.

## THE KEEPING (as CAST_ON_TASK.md; the user's "keep all", each line by its own check)
- **Kept:** `PRIVYHUB_SWITCH_FAIL_FAST=1` (its check, 17's `switch_join_failed`, met) and `PRIVYHUB_PS2_BOOT_WAIT=1` (step 6 met both times).
- **Not kept, one sentence each:** `PRIVYHUB_SWITCH_INFLIGHT` — its checks 1/3 (the bar 4.4-4.7 s) and 5 (a stream screen on each tap) were not met, though 10 and 17 were. `PRIVYHUB_SWITCH_SAVE_ASIDE` — the first device was never told inside 0.5 s in step 4 (0.80-2.76 s), though it never resumed before its save; and it keeps only with `PRIVYHUB_SWITCH_INFLIGHT`. `PRIVYHUB_SWITCH_ONE_CALL` — its own check was met (no launch call, one `move_joined`, in all twenty-four of step 4), but it keeps only with `PRIVYHUB_SWITCH_INFLIGHT`.
- **On (17:33:07.7Z):** nobody playing (read twice); `paired_devices.json` written back from the copy first; `switch-fail-fast.conf` and `ps2-boot-wait.conf` written (each exactly `[Service]` and its one line) and `switch-fast-proof.conf` moved to `~/privyhub_dropins_off/switch-fast-proof.conf.2026-12-05`, in one change; daemon-reload; **one** restart. After: **27** lines (the 25 and the two; names read only), 27 drop-ins, no proof drop-in, `cast.switch` = `{v: 1, fail_fast: 1}`, no error, exception or traceback in the journal.
- **The counts before (each moved once, 25 → 27):** `tools/e1_suite.py` `ADOPTED` 25 names; `tools/party_add_game.py` `BARS` `flag_lines_found` 25, `flag_lines_task` 27; `range(25)` in the six made-up folders (`tests/b157_add_game/test_b157.py`, `tests/b157_add_game/b157_scenario.py`, `tests/b162_solo_safe/b162_scenario.py`, `tests/b178_score_kind/b178_scenario.py`, `tests/b214_variants/test_b214.py`, `tests/b171_more_saves/test_b171.py`); `test_b157.py` the folder with the two flags 27, the folder without 25, its pair check (27, 25); `docs/memory/CURRENT.md` "TWENTY-FIVE lines", rows 1-27; "twenty-five" in `tools/e3_state.py`, `tools/e1_remote.py`, `tools/test_e1_remote.py` and the two made-up folders' comments.
- **The counts after:** `SWITCH_FAIL_FAST`, `PS2_BOOT_WAIT` with their words, in `ADOPTED` (27 names); `flag_lines_found` 27 ("the twenty-seven adopted lines"), `flag_lines_task` 29; `range(27)` in the six folders; `test_b157.py` 29 / 27 and (29, 27); `CURRENT.md` "TWENTY-SEVEN lines", rows 28-29 (`switch-fail-fast.conf`, `ps2-boot-wait.conf`); the words moved in the three tools (and the two lines named in `e3_state.py`'s list) and the two comments.
- **Suites once each (17:34-17:37Z):** `e1_suite --self-test` OK; `tools/test_e1_remote.py` 21 OK; `tests/diag_check` 4 OK; `tests/trip_check` 8 OK; `tests/b157_add_game` 17 OK (1 skipped); `tests/client_contract` 5 OK; `tests/b332_cast` 31 OK; `tests/b334_ps2_continue` 10 OK; `tests/b336_move_join` 15 OK; `tests/b346_switch` 19 OK; `tests/b347_stall_stale` 5 OK; `tests/b348_ps2_ready_check` 6 OK; this queue's `b352_switch_fail_fast` 8, `b353_ps2_boot_wait` 8, `b356_switch_inflight` 21, `b357_switch_fast` 12 OK. `grep` for `range(25)`, "twenty-five adopted", `(27, 25)`, `TWENTY-FIVE`, "same twenty-five" in `tools`, `tests` and `CURRENT.md`: nothing left but `e1_suite.py`'s 25-second stop wait (not a count).
- One KNOWN_ISSUES insertion.

## The close
- **The test pairing** ("Proof script") removed: `paired_devices.json` written back from the copy before the restart, `cmp` equal after it; the script's setup refused, `unknown-device`.
- **The taken-port listener** killed 17:08:53Z (no `nc` left). **The emulator** un-rooted and off 17:32:5xZ (a clean power-off), its adb server stopped; the hub's other adb server untouched.
- **`e3_state --check`** (17:37Z): `ok` true, `apk` CONFIRMED, preflight `ok` true, environ 27, no game, retroarch 0, encoder 0, the TV box on its own connection (not read over adb).
- No adb to a real device; nothing installed on one; no device APK built; no sudo, no nft; the Opal untouched; no second companion; no source file edited but the counts above.
- Left outside the tree, not deleted: the scratch folder `~/sa_switch_fast_1205` (the scripts, the dead key and token of the test pairing, the app's settings copy with the hub host, the emulator's log, 1,313 screenshots that show titles, the table's inputs, the build and JVM logs, 18 temp folders the suites left in its `tmp`; 367 MB).

## What I would change (for session B)
1. **The bar during a switch (1/3):** show the "Playing on <name>" / SWITCH HERE label over the paused picture (or hide the picture) whenever the owner word says not here — today `hasPausedFrame` hides the label, so the moving word has no effect until the game resumes on the other device.
2. **A tap on a game moving away (5):** the hub should answer the first device's Switch here during its own switch away with the moving words (not `owned_here`), or the app should not turn `owned_here` into a stream open while the status says "away"; either removes the 1.3-s stream screen.
3. **The first device told (SAVE_ASIDE):** notice first, then pause and stop: the stop of the first device's stream (0.9 s, or 2.6-2.8 s in 12 of 40) is now the whole wait before the notice.
4. **The join (ONE_CALL):** the 1.2-1.4 s is the join's own work in the hub; one call saves only the round trip. Worth a timing line inside the join to see which part it is.
5. **The 3 s:** with told ~1.0, join ~1.3 and start ~1.3 before any picture, 3 s needs B357.4's warm encoder and a shorter gate; the emulator cannot judge the last two stages (its decoder lost 6 of 22): part two's real devices are the measure.
6. **The task:** a proof that roots the emulator should restart the log capture after `adb root` (it ends the capture); say whether the take-over counts as one of 1/3's tries "twice each" (I did two of each kind).
