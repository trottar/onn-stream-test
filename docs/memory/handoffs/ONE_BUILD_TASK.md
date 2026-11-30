---
memory_schema: 1
as_of: 2026-11-30
status: TASK HANDOFF — session A, on the user's go, both devices at home. Written by session B (queue BY, B239); NOT RUN. One APK from one committed tree on the onn and the tablet; the onn's pin moves only on the onn's pass. Read first evidence/B237_DEVICE_AND_ONE_BUILD_GROUNDWORK_2026-11-30.md
---

# ONE BUILD — one APK, the onn and the tablet

**Before anything:** queue BY committed; `git status --short` empty; no game running; only `privyhub-companion` and
`privyhub-diag` active (and the session-review timer). Else stop and say so. No hub config, flag or unit changed but
step 5's press-timing line (on, then off). Nothing deleted (old builds copied, never moved). No address, serial, pad
id, title or game path in the record; a device is "the onn" or "the tablet". A step that does not go as written: stop,
take the way back, say why.

## 0. The way back, written first (before any install)
- Copy, hash and keep: the onn's CONFIRMED `ca53df0d…` (`PrivyHub/app/build/home12v_installed/app-debug.apk`) and the
  tablet's `0a631e79…` (`PrivyHub/app/build/g6_swap1_candidate/app-debug.apk`) into `PrivyHub/app/build/one_build_previous/`.
- **Both old builds are versionCode 1; the new one is the commit count (355 or more): going back is a downgrade.**
  The onn: `adb install -r -d <apk>` (debug builds allow it; the app's data is kept). If `-d` is refused: **stop, never
  uninstall** (that loses the pairing and the profiles). The tablet takes files, not adb, and its installer refuses a
  downgrade: its way back is either wireless debugging turned on once (then `install -r -d`) or an uninstall that
  loses the tablet's pairing and settings. **Hand step 2 asks which, before the tablet's install.**
- The pin (`tools/e1_suite.py` `EXPECT_APK`, `tools/c3_l4_nft_night.py` `ADOPTED_APK_SHA256`, its test
  `tools/test_c3_l4_nft_night.py`) moves **only** on §4's pass. §4 not met or not valid → `ca53df0d…` back on, read back.

## 1. What is installed now (read only)
- The onn: `adb shell pm path com.safeiot.privyhub`, `sha256sum` of that path, `dumpsys package` versionName and
  versionCode; every `debug.privyhub.*` property in `BuildIdentity.DEBUG_PROPERTIES` read (expected all empty).
- The tablet (no adb): its newest session report's `handheld.layout_version` ("ps2-swap1" = `0a631e79…`, the only build
  that sends it) and its absent `app_version` (an old build).
- Into the record's table: device, sha256, built from, versionName / versionCode, how it was read.

## 2. One APK from the committed tree, its hash pinned for this task
- H = `git rev-parse --short=8 HEAD`. `cd PrivyHub && sh ./gradlew :app:assembleDebug --offline --no-daemon`.
- `app/build/outputs/apk/debug/output-metadata.json`: versionName **H exactly** ("+dirty" → stop: the tree was not
  clean), versionCode = `git rev-list --count HEAD`. `git status --short` still empty.
- Copy to `PrivyHub/app/build/one_build_<H>/app-debug.apk` (and `PrivyHub-<H>.apk` for the tablet); its sha256 = **C**,
  written into the record before any install.

## 3. The tablet first (it carries no pin)
- Pre-register: SWAP1's `evidence/g6_swap1_2026-11-21/preregistration.md` copied, changing only the candidate's hash (C)
  and "Which session" (a report with `app_version` H); hash it before the install.
- The user installs C (hand step 3), then runs SWAP1's steps (hand step 4). Hub reads: the report's `app_version` H,
  `device_class` "handheld", `screen` "handheld"; the session in the table as the tablet's (`device_from` "report").
- c1–c14 met → the tablet keeps C. Not met → §0's way back for the tablet, as hand step 2 chose.

## 4. The onn's confirmation (pre-registered: hash §4 as written, before the install)
Valid only with C read back on the onn and every `debug.privyhub.*` property empty at the start and the close.
- **O1** `adb install -r` C; read back C.
- **O2** the user plays a normal game at home, 10 minutes or more, with their pads; the pause menu once; SAVE; LOAD; end
  (hand step 5). The user's line: everything as before (picture, sound, pads, SAVE, LOAD).
- **O3** that session's report: `app_version` H, `device_class` "tv", `screen` "tv", `debug_properties` {}; no
  `handheld` block. Read with `tools/session_review.py ingest --table <a copy of the table>` (the live table untouched).
- **O4** that session's late frames a minute at or under 13.79 (the onn's home play p90, B237), and no pause the user
  did not cause.
- All four met → **C CONFIRMED**: the pin moves in the three places, tests green (`e1_suite --self-test`,
  `test_c3_l4_nft_night`, `test_e1_remote`), CURRENT.md's APK line says C. Else §0's way back for the onn.

## 5. Press timing, one short session on each device (after §3 and §4; hand step 6)
- On: `printf '[Service]\nEnvironment=PRIVYHUB_PRESS_TIMING=1\n' > ~/.config/systemd/user/privyhub-companion.service.d/press-timing.conf`,
  `systemctl --user daemon-reload`, restart the companion with no game running (this restart also starts BY's
  heartbeat pass-through). The onn: `adb shell setprop debug.privyhub.press_timing 1`. The tablet: needs adb (not
  set without it: say so; its run is then skipped).
- Hand steps 7 and 8. Read each report's `press_timing`: presses, `press_to_shown` p50 / p95, `stage_p50_ms`, by device.
- Off (unless hand step 9 says keep): `setprop debug.privyhub.press_timing ""`; the drop-in moved to
  `~/privyhub_dropins_off/`; daemon-reload; companion restart; `e1_suite` reads nineteen lines again.

## Hand steps for the user (one line each; the reply must contain what is named)
1. "Go": both devices at home, no game running. **Reply: "go".**
2. The tablet's way back if its run fails: wireless debugging once, or uninstall and re-pair. **Reply: "debugging" or "uninstall".**
3. On the tablet, install the file `PrivyHub-<H>.apk` the way SWAP1's file came. **Reply: "installed", or the message shown.**
4. On the tablet, SWAP1's steps as listed in its pre-registration. **Reply: yes / no for each row, and how the right side feels.**
5. On the onn, a normal game at home for 10 minutes with your pads: pause once, SAVE, LOAD, then end. **Reply: "same as before", or what was different.**
6. Press timing on (the hub restarts once; no game running). **Reply: "go" or "skip".**
7. On the onn, 5 minutes of a normal game, pressing buttons often, then end. **Reply: "done", and anything that felt different.**
8. On the tablet, 5 minutes with the touch controls, pressing often, then end. **Reply: "done".**
9. Press timing off again now? **Reply: "off" (the default) or "keep on".**

## The record
`evidence/ONE_BUILD_<date>.md`: ten lines first, then the table (device | before | after | confirmed by | way-back
file) and the press-timing figures by device. **The table goes into CURRENT.md's "The client"**, replacing B239's
records-only table. KNOWN_ISSUES insertions only. Nothing committed but on the user's word.
