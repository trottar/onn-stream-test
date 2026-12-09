---
memory_schema: 1
as_of: 2026-11-24
baseline_commit: ef8a0ce5 (T92 second run; audit)
---

# Current State

Headings are fixed by `tools/check_memory_health.py`; do not rename. The history to 2026-11-03 is in
`archive/current/CURRENT_HISTORY_2026-11-02.md` (verbatim, newest first).

## Active Objective

**Phase H CLOSED at its checkpoint 2026-11-09** on the user's "Close H" (`evidence/H5_CHECKPOINT_2026-11-09.md`).
**H6 (feature parity) OPEN**: the first parity queue met (B76-B81, B84-B92; HOME-12V); its rest on the user's pick. The G track CLOSED (G9, 2026-11-07). Phase E stays ACTIVE (E1 FROZEN,
E2 MEASURED, E3 / E4 CLOSED). The adopted environ is **TWENTY-SEVEN lines** (the two measuring switches, 2026-11-30; the cast, 2026-12-05; the switch, the stale-stall bound and the PS2 ready check, 2026-12-05; the switch's fail-fast give-back and the PS2 boot wait, 2026-12-05, `evidence/SWITCH_FAST_PROOF_2026-12-05.md`). APK on the TV box (the onn) **`768e26bb…`** (`da340162` / 413, armeabi-v7a), kept on the user's word 2026-12-05 (`evidence/CAST_SITTING_2_2026-12-04.md`; every `debug.privyhub.*` read empty, so `frame_pace` is no longer set); the tablet and the phone `50440982…` (`ff6245c3` / 412, arm64-v8a; B344, 2026-12-05).
**H7 (PrivyParty) OPEN**: hub side since 2026-11-11; PC side in a separate repo (`docs/ROADMAP.md` §H7, §PrivyParty).
**G6 (the tablet handheld) OPEN** 2026-11-19 at secondary priority: G6-S1 met (`architecture/G6_HANDHELD_PLAN_2026-11-19.md`).

## Current Work Item

- **Adding mini games** (`tools/party_add_game.py`, B157 on): T88 / T89 (PP-H4 MET); **T90 (score) and T91 (letters)
  added** and proven by real matches (2026-11-21 / 23), offered only under the two bench flags; **T92 (score) open** —
  stopped at label twice (2026-11-23 / 24). Cowork's audit (`handoffs/AUDIT_ADD_GAME_2026-11-24.md`): freeze the old
  score path; queue BP rebuilt the front of the path once around the user's five steps (`survey`, `plan`, `train`;
  `handoffs/SESSION_B_DONE_2026-11-24BP.md`). Nothing adopted; eighteen lines.

## Verified State

**The twenty-seven lines: rows 1-21, row 24 (the cast, on since 2026-12-05), rows 25-27 (the switch, the stale-stall bound, the PS2 ready check, on since 2026-12-05) and rows 28-29 (the switch's fail-fast give-back, the PS2 boot wait, on since 2026-12-05); row 22, the home trial, off since 2026-12-03 (HOME_TRIAL_OFF), and row 23, the overlay-home start, off since 2026-12-03 (OVERLAY_HOME_OFF), kept as history.** Each one is
its own drop-in under `~/.config/systemd/user/privyhub-companion.service.d/`. `tools/e1_suite.py` `ADOPTED` lists the
same twenty-seven, and
`e3_state.py --check` reads them back.

| # | Line | Drop-in | Gate (record) |
|---|---|---|---|
| 1 | `PRIVYHUB_ADAPTIVE_BITRATE_MODE=live` | `adaptive.conf` | C3-L4-D1 (`C3_L4_…_2026-10-01`) |
| 2 | `PRIVYHUB_EPG_GUIDE_INDEX=cached` | `epg-index.conf` | E3-S6A (`E3_S6A_…_2026-10-07`) |
| 3 | `PRIVYHUB_SNES_CORE=snes9x` | `snes-core.conf` | E3-A2 (`E3_A2_…_2026-10-07`) |
| 4 | `PRIVYHUB_RECOVERY_TRIGGER=v2` | `recovery.conf` | E3-A3B (`E3_A3B_…_2026-10-09`) |
| 5 | `PRIVYHUB_SNES_CAPTURE_FIX=output_rate` | `snes-capture.conf` | E4-S5D (`E4_S5D_…_2026-10-15`) |
| 6 | `PRIVYHUB_OVERLAY_PROVIDER=tailscale` | `overlay.conf` | G-A1 (`G_A1_…_2026-10-16`) |
| 7 | `PRIVYHUB_SESSION_IDENTITY=v2` | `session-identity.conf` | G-A1 (same) |
| 8 | `PRIVYHUB_AUDIO_CODEC=opus` | `audio-codec.conf` | G-A2 (`G_A2_…_2026-10-19`) |
| 9 | `PRIVYHUB_LINK_REPORT=1` | `link-report.conf` | G-A3 (`G_A3_…_2026-10-23`) |
| 10 | `PRIVYHUB_LINK_RECOVERY=1` | `link-recovery.conf` | G-A4 (`G_A4_…_2026-10-24`) |
| 11 | `PRIVYHUB_RESTART_FAST=1` | `restart-fast.conf` | G-A5 (`G_A5_…_2026-10-26`) |
| 12 | `PRIVYHUB_RESTART_FAST_UNLOCK=1` | `restart-fast-unlock.conf` | G-A7 (`G_A7_…_2026-10-27`) |
| 13 | `PRIVYHUB_REMOTE=1` | `remote.conf` | G-A9 (`TRIP_PREP_2026-10-29.md`) |
| 14 | `PRIVYHUB_STEP_IN_PLACE=1` | `step-in-place.conf` | G-A10 (`G_A10_…_2026-11-02`) |
| 15 | `PRIVYHUB_VOD_LOG=1` | `vod-log.conf` | G-A13 host (`G_A13_…_2026-11-07`) |
| 16 | `PRIVYHUB_PS2=1` | `ps2.conf` | G-A14 (`HOME_6_…_2026-11-08`) |
| 17 | `PRIVYHUB_N64=1` | `n64.conf` | G-A15 (`HOME_7_…_2026-11-08`) |
| 18 | `PRIVYHUB_GAMECUBE=1` | `gamecube.conf` | G-A16 (`HOME_9_GC_2026-11-09`) |
| 19 | `PRIVYHUB_STEP_HOLD_STARVED=1` | `step-hold.conf` | B233, the user's "Yes let's put on" (`ADOPT_STEP_HOLD_2026-11-29`) |
| 20 | `PRIVYHUB_SHOWN_PACE=1` | `shown-pace.conf` | B243, kept at the user's "Keep" (`ONN_GUARD_2026-11-30`; counts `ONN_CONFIRM_D_2026-11-30`) |
| 21 | `PRIVYHUB_PRESS_TIMING=1` | `press-timing.conf` | B234, kept at the user's "Keep" (same) |
| 22 | `PRIVYHUB_HOME_TRIAL=fec` | `home-trial.conf` | B266, **a test in progress, not an adoption**: one arm drawn a direct-path tv session; read by `session_review.py trial` (`HOME_TRIAL_ON_2026-12-01`) — **off, 2026-12-03, at the user's word** (`HOME_TRIAL_OFF_2026-12-03`; not decided: 3 draws, "not yet"; its rows and state kept) |
| 23 | `PRIVYHUB_OVERLAY_HOME_START=1` | `overlay-home.conf` | B289 + B305, at the user's word, 2026-12-03 (`OVERLAY_HOME_ON_2026-12-03`): an overlay session the hub reads as at home starts at the home rung — **off, 2026-12-03, at the user's word** (`OVERLAY_HOME_OFF_2026-12-03`: the tablet's streams got worse the evening it went on; the TV box's user saw no difference; B305's read stays built) |
| 24 | `PRIVYHUB_CAST=1` | `cast.conf` | B332-B336 + B340, at the user's "Yes" at the cast sitting, 2026-12-05 (`CAST_SITTING_2_2026-12-04`; `handoffs/CAST_ON_TASK.md`): Play on TV, Move a running game, the take-it-over-or-leave-it question, the PS2 start wait; the twenty-second line |
| 25 | `PRIVYHUB_SWITCH=1` | `switch.conf` | B346, at the user's "I want all on" (each line by its own check), 2026-12-05 (`SWITCH_PROOF_AND_ON_2026-12-05`; `handoffs/SWITCH_PROOF_TASK.md` SWITCH_ON): Switch here between any paired devices; stop, SAVE, LOAD, the disc and the other owner-only calls refused in words from a device that does not own the game; the target list with reasons; the twenty-third line |
| 26 | `PRIVYHUB_STALL_STALE=1` | `stall-stale.conf` | B347, the same word (on its tests and B347's replay; no error from it in the proof's journal): a stall describing a silence that began before the last resume is not a new pause for 0.5 s; the twenty-fourth line |
| 27 | `PRIVYHUB_PS2_READY_CHECK=1` | `ps2-ready-check.conf` | B348, the same word (the PS2 quick-restart case met in the proof): a PS2 load that finds PCSX2 running pauses it first, or says "The game is still starting. Try again in a moment."; the twenty-fifth line |
| 28 | `PRIVYHUB_SWITCH_FAIL_FAST=1` | `switch-fail-fast.conf` | B352, at the user's "keep all" (each line by its own check), 2026-12-05 (`SWITCH_FAST_PROOF_2026-12-05`; `handoffs/SWITCH_FAST_PROOF_TASK.md` step 7): a switch whose join cannot start (its video port taken) gives the game back to the first device at once with words and RESUME (`switch_join_failed`), not at the 45-s bound; the twenty-sixth line |
| 29 | `PRIVYHUB_PS2_BOOT_WAIT=1` | `ps2-boot-wait.conf` | B353, the same word (the PS2 quick start met twice in the proof): a PS2 start's pause is pressed after PCSX2's "ELF Loading" boot line, one press, so no "paused first" at the load; the twenty-seventh line |

Records under `evidence/`. Line 10 implies the input hold, B6, B8, the `state` path, the stall signal and resume (B33
live inside it); line 13 acts only on a remote-class session (floor start and climb, remote ladder, 7000 cap, WAN
telemetry; the LAN as before); line 14 splices each ladder step onto the same stream at one IDR (2-s fallback);
line 15 writes one redacted row per movie range request and a retrying client's rows; line 16 offers PS2 (PCSX2); line 17 N64 (RetroArch); line 18 GameCube (Dolphin).
**The off switch, every line:** delete its drop-in, `systemctl --user daemon-reload`, restart the companion, and take
the name out of `tools/e1_suite.py` `ADOPTED`. Each record names its exceptions; `docs/REMOTE_TRUST.md` has the G lines.

**The client.**
- **The devices' builds (B344, 2026-12-05, from the records only; supersedes the E line and the 2026-11-30 table below):**
  - the TV box (the onn): **`cdd577bb…`**, `2b87cfd1` / 477, armeabi-v7a — built from HEAD (queue DS's even tiles and gradient B449-B450 and queue DT's no arrow B451, with queue DQ's look, queue DR's row name and queues DI-DP) and installed
    over the app (`adb install -r`) 2026-12-09 03:46:03Z, read back equal over adb (`evidence/LOOK_TV_2_2026-12-09.md`); the way back is `307ff5b8` / 474 (`adb install -r -d`);
    before it `b2f48f99…`, `307ff5b8` / 474 (2026-12-09 02:23:37Z, `evidence/LOOK_TV_2026-12-09.md`); before that `691783a0…`, `2a977e1e` / 470 (2026-12-09 00:10:48Z, `evidence/MOVE_ON_8_2026-12-08.md`); before that `7a72d727…`, `5c535397` / 466 (2026-12-08 22:34:20Z, `evidence/MOVE_ON_7_2026-12-08.md`); before that `9dfc858c…`, `b874fe58` / 462 (20:18Z, `evidence/MOVE_ON_6_2026-12-08.md`); before that `d5f59565…`, `f992e86c` / 458 (19:52:44Z, `evidence/MOVE_ON_5_2026-12-08.md`); before that `fa0e23c6…`, `75ddbd5f` / 455 (19:14:48Z, `evidence/MOVE_ON_4_2026-12-08.md`); before that `c92ecc9f…`, `ad8a179b` / 450 (10:12:43Z, `evidence/MOVE_ON_2_2026-12-08.md`); before that `924e1a05…`, `770c9b23` / 445 (06:06:51Z, `evidence/MOVE_ON_2026-12-08.md`); its settings kept,
    no `debug.privyhub.*` property set; **the pin not moved** (still `768e26bb…` / `da340162`, kept on the user's word
    2026-12-05, `evidence/CAST_SITTING_2_2026-12-04.md` items 2 and 9);
  - the phone and the tablet: **`aff5adae…`**, `70443fa7` / 443, arm64-v8a — built 2026-12-08
    (`evidence/G6_BUILD_70443fa7_2026-12-08.md`), installed by the user by file, read back 05:59Z (the phone) and
    06:00Z (the tablet) from the hub's decoder-session reports (`app_version` 70443fa7 / 443) and their streams'
    heartbeats (`apk_sha256` `aff5adae…`);
  - the way back for the TV box: `~/onn_living_work/prev_6b7a1d66_app-debug.apk` (`cb1500bc…`, 6b7a1d66 / 389; the
    sitting's record, item 9); for the phone and the tablet the way back is a newer build (Android refuses a lower
    versionCode from a file).
- *(2026-11-30, superseded 2026-12-05 by the line above)*
- APK **E `990770b1…`** (ab5d6aea / 367) on the onn with `debug.privyhub.frame_pace=1` (one refresh held), **the user's
  choice "the smoother one" 2026-11-30, the rule NOT SETTLED** (`evidence/ONN_FRAME_PACE_2026-11-30.md`), pinned in the three
  places; **a reboot of the onn clears the property** (a default needs a later build). Before it D `e74c1ade…` (2cf187c6 / 360,
  adopted on the user's word 2026-11-30, `evidence/ONN_D_ADOPTED_2026-11-30.md`), kept in `one_build_2cf187c6/`; before D `ca53df0d…` CONFIRMED
  (HOME-12V, queue AH), kept in `one_build_previous/`; `218d9a82…` (HOME-12U) in `home12v_previous/`. Not confirmed: `de6682db…`, `c801caab…`, `3f21e2c6…`.
- **Installed where** (2026-11-30, read on the devices; `evidence/ONE_BUILD_2026-11-30.md`, `evidence/ONN_GUARD_2026-11-30.md`, `evidence/ONN_CONFIRM_D_2026-11-30.md`, `evidence/ONN_D_ADOPTED_2026-11-30.md`, `evidence/ONN_FRAME_PACE_2026-11-30.md`):

  | device | before | after | confirmed by | way-back file |
  |---|---|---|---|---|
  | the onn | D `e74c1ade…` (2cf187c6 / 360), pinned — adopted on the user's word 2026-11-30 | **E `990770b1…`** (ab5d6aea / 367) with `frame_pace` 1, pinned — the user's choice in ONN_FRAME_PACE 2026-11-30 (the rule not settled; parts 2 and 3 short) | the user's word; read back over adb 21:19Z | `PrivyHub/app/build/one_build_2cf187c6/app-debug.apk` (`adb install -r -d`), `frame_pace` cleared |
  | the tablet | `0a631e79…` candidate (1.0 / 1) | **C `7e244f82…`** (60cfd801 / 357) | its 01:55Z report (`app_version` 60cfd801); c1–c14 13 met, c4 not (292 ms), kept on the user's "Keep" | `…/one_build_previous/tablet_0a631e79_app-debug.apk` (by uninstall + re-pair only) |
  | the phone | `751b8e01…` (eaacd12f / 423), its 00:49Z heartbeat and report | **`aff5adae…` (70443fa7 / 443), no `debug.privyhub.*` property set** | its 05:59Z row (`app_version` 70443fa7, decoder report 05:59:49Z; heartbeat `apk_sha256` `aff5adae…`) | a newer build (no file way back) |
  | the tablet | ff6245c3 / 412, its 00:43Z report (that row carries no hash; no heartbeat from it) | **`aff5adae…` (70443fa7 / 443), no `debug.privyhub.*` property set** | its 06:00Z row (`app_version` 70443fa7, decoder report 06:00:36Z; heartbeat `apk_sha256` `aff5adae…`) | a newer build (no file way back) |
  | the TV box | `768e26bb…` (da340162 / 413), read over adb 06:05Z, no `debug.privyhub.*` property set, its own connection | **`924e1a05…` (770c9b23 / 445), armeabi-v7a, no `debug.privyhub.*` property set** | `adb install -r` "Success" 06:06:51Z; one path, sha256 read back `924e1a05…`, versionName 770c9b23 / 445 (`evidence/MOVE_ON_2026-12-08.md`) | `PrivyHub/app/build/cast_sitting_da340162/PrivyHub-da340162-armeabi-v7a.apk` (`768e26bb…`, `adb install -r -d`) |
  | the TV box | `924e1a05…` (770c9b23 / 445), read over adb 10:12Z, no `debug.privyhub.*` property set, its own connection | **`c92ecc9f…` (ad8a179b / 450), armeabi-v7a, no `debug.privyhub.*` property set** | `adb install -r` "Success" 10:12:43Z; one path, sha256 read back `c92ecc9f…`, versionName ad8a179b / 450 (`evidence/MOVE_ON_2_2026-12-08.md`) | the first sitting's TV box build, 770c9b23 armeabi-v7a (`924e1a05…`), kept in its build folder (`adb install -r -d`) |
  | the TV box | `c92ecc9f…` (ad8a179b / 450), read over adb 19:14Z, no `debug.privyhub.*` property set, its own connection | **`fa0e23c6…` (75ddbd5f / 455), armeabi-v7a, no `debug.privyhub.*` property set** | `adb install -r` "Success" 19:14:48Z; one path, sha256 read back `fa0e23c6…`, versionName 75ddbd5f / 455 (`evidence/MOVE_ON_4_2026-12-08.md`) | the second sitting's first TV box build, ad8a179b armeabi-v7a (`c92ecc9f…`), kept in its build folder (`adb install -r -d`) |
  | the TV box | `fa0e23c6…` (75ddbd5f / 455), read over adb 19:52Z, no `debug.privyhub.*` property set, its own connection | **`d5f59565…` (f992e86c / 458), armeabi-v7a, no `debug.privyhub.*` property set** | `adb install -r` "Success" 19:52:44Z; one path, sha256 read back `d5f59565…`, versionName f992e86c / 458 (`evidence/MOVE_ON_5_2026-12-08.md`) | the second sitting's second TV box build, 75ddbd5f armeabi-v7a (`fa0e23c6…`), kept in its build folder (`adb install -r -d`) |
  | the TV box | `d5f59565…` (f992e86c / 458), read over adb 20:17Z, no `debug.privyhub.*` property set, its own connection | **`9dfc858c…` (b874fe58 / 462), armeabi-v7a, no `debug.privyhub.*` property set** | `adb install -r` "Success" 20:18Z; one path, sha256 read back `9dfc858c…`, versionName b874fe58 / 462 (`evidence/MOVE_ON_6_2026-12-08.md`) | the second sitting's third TV box build, f992e86c armeabi-v7a (`d5f59565…`), kept in its build folder (`adb install -r -d`) |
  | the TV box | `9dfc858c…` (b874fe58 / 462), read over adb 22:33Z, no `debug.privyhub.*` property set, its own connection | **`7a72d727…` (5c535397 / 466), armeabi-v7a, no `debug.privyhub.*` property set** | `adb install -r` "Success" 22:34:20Z; one path, sha256 read back `7a72d727…`, versionName 5c535397 / 466 (`evidence/MOVE_ON_7_2026-12-08.md`) | the second sitting's fourth TV box build, b874fe58 armeabi-v7a (`9dfc858c…`), kept in its build folder (`adb install -r -d`) |
  | the TV box | `7a72d727…` (5c535397 / 466), read over adb 2026-12-09 00:10Z, no `debug.privyhub.*` property set, its own connection | **`691783a0…` (2a977e1e / 470), armeabi-v7a, no `debug.privyhub.*` property set** | `adb install -r` "Success" 2026-12-09 00:10:48Z; one path, sha256 read back `691783a0…`, versionName 2a977e1e / 470 (`evidence/MOVE_ON_8_2026-12-08.md`) | the second sitting's fifth TV box build, 5c535397 armeabi-v7a (`7a72d727…`), kept in its build folder (`adb install -r -d`) |
  | the TV box | `691783a0…` (2a977e1e / 470), read over adb 2026-12-09 02:23Z, no `debug.privyhub.*` property set, its own connection | **`b2f48f99…` (307ff5b8 / 474), armeabi-v7a, no `debug.privyhub.*` property set (the look and the row name on)** | `adb install -r` "Success" 2026-12-09 02:23:37Z; one path, sha256 read back `b2f48f99…`, versionName 307ff5b8 / 474 (`evidence/LOOK_TV_2026-12-09.md`) | the second sitting's sixth TV box build, 2a977e1e armeabi-v7a (`691783a0…`), kept in its build folder (`adb install -r -d`) |
  | the TV box | `b2f48f99…` (307ff5b8 / 474), read over adb 2026-12-09 03:45Z, no `debug.privyhub.*` property set, its own connection | **`cdd577bb…` (2b87cfd1 / 477), armeabi-v7a, no `debug.privyhub.*` property set (the look, the row name, the even tiles, the gradient and the plain tiles on)** | `adb install -r` "Success" 2026-12-09 03:46:03Z; one path, sha256 read back `cdd577bb…`, versionName 2b87cfd1 / 477 (`evidence/LOOK_TV_2_2026-12-09.md`) | the look's first TV box build, 307ff5b8 armeabi-v7a (`b2f48f99…`), kept in its build folder, 2a977e1e (`691783a0…`) beside it (`adb install -r -d`) |

  The tablet can take D by file from `PrivyHub/app/build/one_build_2cf187c6/` (through the tablet chat) whenever convenient.

  From queue BY on, a build names itself (versionName the commit's short hash, versionCode the commit count), so the
  next install on either device is a version-code upgrade and every way back to these two is a downgrade.
- **The hub's two measuring switches are ON, kept on the user's word (ONN_GUARD, 2026-11-30):** `shown-pace.conf`
  (`PRIVYHUB_SHOWN_PACE=1`) and `press-timing.conf` (`PRIVYHUB_PRESS_TIMING=1`): 21 companion lines, rows 20 and 21
  above (`e1_suite` `ADOPTED` 21 since ONN_CONFIRM_D). Off: move both to `~/privyhub_dropins_off/`,
  daemon-reload, one restart with no game running.
- The twenty client properties are empty. Three devices are paired, with `identity_v2` on: the onn, the tablet
  (`dev-954a…`, the CONFIRMED APK unchanged) and a stale first tablet pairing (`dev-c320…`) awaiting removal.

**Units.** `privyhub-companion` and `privyhub-diag` are running. `privyhub-diag` is the B36 keeper:
`tools/diag_keeper.py`, read with `tools/diag_read.py` and `tools/diag_check.py`.

**Live inside an adopted line:** B33. A release under 1 s with no loss in its window resumes without the state load;
the save is still made. Off: `PRIVYHUB_REWIND_NEEDS_LOSS=0` (`evidence/B33_NO_REWIND_WITHOUT_LOSS_2026-10-31.md`).

**Built, not adopted** (flags absent unless a record says otherwise):
- G-A6 SHELVED (B23's WAN thresholds).
- G-A8 (`PRIVYHUB_LOSS_GUARD=1`): PREPARED and never applied. The guard is out, and B27 / B29 are not in the confirmed
  APK.
- Host bench flag `PRIVYHUB_VOD_DROP_TEST` (B40 / B43, never a line).
- `PRIVYHUB_WAN_ADAPTATION` (G5-S2; its live smoke G5-S2-L never ran) and `PRIVYHUB_ENCODER_RC` (G8-S4).
- The 1080p rung (`PRIVYHUB_ADAPTIVE_BITRATE_TOP`) and `PRIVYHUB_PS1_LOOK` (C5).
- The dormant E3 / E4 flags (`TOOLS.md`).

**Profile** `native_game_720p60_reference`: 1280x720@60, GOP 15, 8+1 FEC, cap 90,000 B (`P6a`), cushion 12/17 (`P9`),
redundancy 2/4 (`P10`); the live ladder's top 7000; the PS1 source 1920×1080 at 4x (C5-M4A). The D-BASE close-out table
(`evidence/D_BASE_CLOSEOUT_2026-09-23.md`) must stay met; the E4 reference: idle 1.2 % CPU / 5.3 W, PS1 10.9 % / 20.1 W.

**Art (ART-1R 2026-11-10, no knob in the companion):** N64 — art 13 / 13, full details, cheats for 12 of 13.
PS2 — art 100 / 115 (10 ambiguous, 5 no picture); no year / genre / players in RetroArch.
GameCube — art 24 / 27 (1 no match, 2 no picture); the same.

**ABSENT:** Live TV, browser / camera sources, NES / Genesis coverage, a power meter.

## Next Action

1. **H7:** T92 through the rebuilt path (survey → label → plan → train → bench → solo → close), session A's one-page
   task from Cowork (`ADD_GAME_STEPS.md`); a drawn mini game pays half (PC side, pending). Adoption only on the user's go.
2. H6's rest on the user's pick: the PS2 disc change (designed); a second source for PS2 / GameCube details, art
   misses; the user's cheat files; the rejected N64 list; a core-side cheat check. **Open:** G-A8; a real "insert disc" prompt; the H5 checkpoint's open items.
3. G6 (secondary): G6-JOIN1 NOT MET as scored (c4 one 283-ms gap; c7 / c12 the right stick short) with the hold-to-join itself met (c5; the user: "worked just as expected"; `evidence/G6_JOIN1_…` §6); G6-SWAP1 part 1 done: face buttons up, right stick down (the user reversing HM1b's choice), candidate `0a631e79…` tablet only, its run pre-registered (`evidence/G6_SWAP1_…`); next: the user's run; never beside another run; the stale pairing's removal.

**Open, not blocking** — the full list is `docs/KNOWN_ISSUES.md`'s open index: G8-S6 and G5-S2-L (`handoffs/QUEUE_2026-10-19N.md`,
never run); the nightly watch's nights not written up; the overlay-down local check never scored; the reconnect over
the overlay to read; the handheld (G6 open) and Steam / external compute (deferred); the client's 1–3-s output stalls;
the host-CPU band gate (CL-B2 R3); `privyhub-diag`'s session row 5 s past its 150-s bound in the G-A10 window.

## Success Criteria

Phase C: met (C7, `docs/ROADMAP.md`). **Phase E** (`docs/ROADMAP.md`):

- E1 froze the workload suite before any measurement.
- Every later change is measured with that suite
  (`architecture/E1_WORKLOAD_SUITE.md`) and against the D-BASE close-out
  table, which must stay met.
- No perceptual gate unless the user sets one.

**The G adoption rule** (G-A1 … G-A15): a line is adopted only on the user's word, after a pre-registered, hashed
confirmation window with every row met, through its own drop-in, with `--check` ok on the new count. An APK is
CONFIRMED only by its pre-registered rule (CL-B7 §6); otherwise the previous CONFIRMED goes back on.

## Do Not Reopen Without New Evidence

- **`D-BASE` is closed** — reopen only if the close-out table fails on the
  adopted profile. Its settled findings (curated in `MEMORY.md`): client
  latency (`C3.L2c`, `P1`), the audio startup burst (`P2a`), the loss is
  the frame-size tail (`P6`/`P6a`; not pacing, the air or the onn's
  receive path), the audio holes are the path's (`P7`/`P8`), the
  warm-state loss is between the ends (`T3`). **Do not derive loss as
  host-sent minus client-received** (`P4`); use `R5`'s counters.
- The adopted values: cap 90 KB (60 KB and VBV measured, not rejected —
  reopen on a picture complaint), cushion 12/17, redundancy 2/4.
- The host display path (`H2-PREP`/`H2`): the plug is X `DisplayPort-1`
  = DRM `card0-DP-2`, 1920x1080@60 by EDID; re-run the inventory, don't
  re-derive.
- The synthetic UDP pathology is **PAUSED** (`M1`), never seen post-`B2`.
- The onn's thermal zones / radio counters are absent (`T1`, `P4`); its
  status is 0 always; its CPU temperature is `dumpsys thermalservice`.
- D4/D5 restoration; the Windows-era C3 record; `C3.L3a` Part 1 (chained
  ladder transitions are clean).
- **C5 is closed** (C5-CLOSE, 2026-10-05): the rung and `remaster` not
  adopted, the 4x source adopted. Reopen only with a 1080p-detail source
  or a different client. **Phase C is closed.**
- **`C3.L3a` is closed** (four sessions, the user's reading): single
  transitions are not reliably noticed, ramps are. Do not re-run the gate;
  build to the decision. **C4 is closed** for Phase C (8+1 stays).
- **G-A6 is SHELVED** (CL-B13; B23's WAN thresholds built and off): reopen only with a remote-path signal that today's
  thresholds misfire (`evidence/CL_B13_RESTART_FAST_AND_WAN_CLASS_2026-10-25.md`).

## Relevant References

- G adoptions: `evidence/G_A1_…`, `G_A2_…`, `G_A3_…`, `G_A4_…`, `G_A5_…`, `G_A7_…`, `TRIP_PREP_2026-10-29.md` (G-A9),
  `G_A10_…_2026-11-02.md`, `G_A13_…_2026-11-07.md`, `G9_CHECKPOINT_2026-11-07.md`; `docs/REMOTE_TRUST.md`. Client / trip: `CL_B14_…` (`fcd924c2…`), `CL_B16_…`, `TRIP_R2_…`,
  `HOME_1_…` … `HOME_8_…`, `IMPORT_1_…`, `H2_P1_…_2026-11-09`, queue N's `B41_…` / `B42_…` / `B43_…` and `handoffs/SESSION_B_DONE_2026-11-06N.md`.
- Closers: `evidence/E4_CLOSEOUT_2026-10-15.md`, `E2_S1_…`, `E1_S1_…`, `C5_CLOSE_2026-10-05.md`,
  `D_BASE_CLOSEOUT_2026-09-23.md`; `architecture/E1_WORKLOAD_SUITE.md`.
- Indexes: `handoffs/README.md`, `patches/PATCH_INDEX.md`, `archive/INDEX.md`; `docs/ROADMAP.md`, `docs/KNOWN_ISSUES.md`,
  `docs/RUNBOOK.md`, `TOOLS.md`; history: `archive/current/CURRENT_HISTORY_2026-11-02.md`.
