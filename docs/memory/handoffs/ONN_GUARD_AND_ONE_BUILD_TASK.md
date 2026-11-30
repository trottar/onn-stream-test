---
memory_schema: 1
as_of: 2026-11-30
status: TASK HANDOFF — session A, on the user's go, the onn at home. Written by session B (queue CA, B245); NOT RUN. Settle whether the client loss guard is what made C look bad on the onn; if it is, confirm the one build D on the onn in the same sitting. The pin moves only on a pass. Read first evidence/B240_ONN_ON_C_AND_WHAT_THE_EYE_SEES_2026-11-30.md and evidence/B244_GUARD_DEFAULT_BY_DEVICE_2026-11-30.md
---

# ONN GUARD AND ONE BUILD — one sitting on the onn

**Before anything:** queue CA committed; `git status --short` empty; no game running; only `privyhub-companion` and
`privyhub-diag` active (and the session-review timer); `e1_suite` reads nineteen lines. Else stop and say so. No
address, serial, pad id, title or game path in the record. A step that does not go as written: stop, the way back,
say why.

## 0. The way back, written first
- The onn's pinned `ca53df0d…`: `PrivyHub/app/build/one_build_previous/onn_ca53df0d_app-debug.apk` (sha256 read again
  first). D is versionCode ~360 against its 1: going back is `adb install -r -d`, **never an uninstall** (it would lose
  the pairing and the profiles); `-d` refused → stop and tell the user.
- The pin (`tools/e1_suite.py` `EXPECT_APK`, `tools/c3_l4_nft_night.py` `ADOPTED_APK_SHA256`, its test) moves only
  on §4's pass. Every other ending: `ca53df0d…` back on, read back, the pin unchanged.
- The hub's two switches (§2) are drop-ins written for this sitting; off = each moved to `~/privyhub_dropins_off/`,
  daemon-reload, one restart with no game running; `e1_suite` reads nineteen again.

## 1. Build D, its hash first
- H = `git rev-parse --short=8 HEAD`; `cd PrivyHub && sh ./gradlew :app:assembleDebug --offline --no-daemon`;
  `output-metadata.json` versionName **H exactly** ("+dirty" → stop); `git status --short` still empty.
- Copy to `PrivyHub/app/build/one_build_<H>/app-debug.apk`; its sha256 = **D**, into the record before any install.

## 2. Pre-register, then the switches
- Write `onn_guard_preregistration.md`: §3's parts, their drawn order (draw with `python3 -c "import random; print(random.sample('ABP', 3))"`, recorded, not told to the user) and §3's rule and §4's rows, as here; sha256 it **before any install**.
- Hub, no game running: `PRIVYHUB_SHOWN_PACE=1` and `PRIVYHUB_PRESS_TIMING=1`, each its own drop-in in
  `~/.config/systemd/user/privyhub-companion.service.d/`; `systemctl --user daemon-reload`; one companion restart.

## 3. Three parts of 5 minutes (the onn, home, one pad, the same PS2 save the user picks), in the drawn order
- **A:** D as built (`adb install -r` D, read back D). Properties: `debug.privyhub.shown_pace=1`,
  `debug.privyhub.press_timing=1`; `debug.privyhub.loss_guard` **not set**. The report must say `loss_guard_mode` "off",
  `loss_guard_why` "default: tv".
- **B:** D with `debug.privyhub.loss_guard=1` (and the two above). The report must say "guard", "property".
- **P:** the pinned `ca53df0d…` (`install -r -d`, read back); every property empty (it has no shown_pace / press timing).
- Each part, recorded: the user's one line; the guard's counts (`loss_guard_episodes`, `_frames_held`, `_max_hold_ms`);
  `shown_pace` (refreshes missed a minute, the share over 50 ms); `small_frames` a minute; B240's counts
  (`b240_2026-11-30/b240_compare.py` on a copy of the table).
- **The rule (before the data):** **the guard is the cause** if part B, and only part B, has the user's "frame drops",
  guard holds, and refreshes missed a minute over twice part A's. **Not the guard** if A and B read alike to the eye
  and in the counts → stop after the three parts, `ca53df0d…` back on, say so. Anything between → not settled; the
  pinned build back on; say what each part showed.

## 4. Only if the guard is the cause and the user's line for part A is "smooth": the onn's confirmation on D
- D back on (`install -r`, read back), guard property cleared, shown_pace and press timing still on.
- ONE_BUILD_TASK's **O1-O4**: O1 D read back; O2 part A's five minutes count toward the ten, plus five more of normal
  play with the pause menu once, SAVE and LOAD, the user's line "same as before"; O3 the report's `app_version` H,
  `device_class` "tv", `screen` "tv"; O4 late frames a minute at or under 13.79, no pause the user did not cause.
  Valid only with D read back and every property but the two measuring ones empty.
- **All met → D CONFIRMED on the onn:** the pin moves in its three places, tests green (`e1_suite --self-test`,
  `test_c3_l4_nft_night`, `test_e1_remote`); the tablet takes D by file at the user's next convenience (said, not done
  here). **Not met → `ca53df0d…` back on.**

## 5. Press timing and the close
- From the parts on D: the onn's first `press_to_shown` p50 / p95 and `stage_p50_ms`, by part.
- After: every `debug.privyhub.*` set in this sitting cleared (`setprop … ""`), read back empty; the two drop-ins off
  (§0) unless the user says keep; `e1_suite` nineteen lines (or 21 if kept, said so).

## Hand steps for the user (one line each; the reply must contain what is named)
1. "Go": the onn at home, no game running, the hub may restart once. **Reply: "go".**
2. Pick the PS2 game and save where the new build looked bad. **Reply: "ready" when it is loaded at that spot.**
3. Part 1 of 3: play 5 minutes from that save, then end. **Reply: "smooth" or "frame drops" (and anything else you noticed).**
4. Part 2 of 3: the same save, 5 minutes, then end. **Reply: "smooth" or "frame drops".**
5. Part 3 of 3: the same save, 5 minutes, then end. **Reply: "smooth" or "frame drops".**
6. (Only if §4 runs) 5 more minutes of normal play: open the pause menu once, SAVE, LOAD, then end. **Reply: "same as before", or what was different.**
7. Keep the two measuring switches on the hub? **Reply: "off" (the default) or "keep".**

## The record
`evidence/ONN_GUARD_<date>.md`: ten lines first (the drawn order, each part's line and counts, the rule's verdict, §4's
verdict, press timing), then the tables; the installed-where table in CURRENT.md updated; KNOWN_ISSUES insertions
only. Nothing committed but on the user's word.
