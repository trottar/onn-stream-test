---
memory_schema: 1
as_of: 2026-11-30
status: TASK HANDOFF — session A, on the user's go, the onn at home. Written by session B (queue CC, B254); NOT RUN. Does releasing frames on the display's beat (B252, `debug.privyhub.frame_pace`) take away the "frame drops" the user sees, and at what cost in milliseconds? Then the user's choice of what the onn keeps. Read first evidence/B251_FRAME_PACE_2026-11-30.md
---

# ONN FRAME PACE — one sitting on the onn

**Before anything:** queue CC committed; `git status --short` empty; no game running; only `privyhub-companion` and
`privyhub-diag` active (and the session-review timer); `e1_suite` reads twenty-one lines (shown pace and press timing
already on at the hub: no hub change in this sitting). Else stop and say so. No address, serial, pad id, title or game
path in the record. A step that does not go as written: stop, take the way back, say why.

## 0. The way back, written first
- D `e74c1ade…`: `PrivyHub/app/build/one_build_2cf187c6/app-debug.apk` (sha256 read again first). E's versionCode is
  above D's 360, so going back is `adb install -r -d` D, read back; **never an uninstall** (it would lose the pairing
  and the profiles); `-d` refused → stop and tell the user.
- `debug.privyhub.frame_pace` cleared (`setprop … ""`, read back empty). `shown_pace` / `press_timing` stay as set.
- The pin (`tools/e1_suite.py` `EXPECT_APK`, `tools/c3_l4_nft_night.py` `ADOPTED_APK_SHA256`, its test) moves only on
  §5's choice of E. Every other ending: D back on, read back, the pin unchanged.

## 1. Build E, its hash first
- H = `git rev-parse --short=8 HEAD`; `cd PrivyHub && sh ./gradlew :app:assembleDebug --offline --no-daemon`;
  `output-metadata.json` versionName **H exactly** ("+dirty" → stop); `git status --short` still empty.
- Copy to `PrivyHub/app/build/one_build_<H>/app-debug.apk`; its sha256 = **E**, into the record before any install.

## 2. Pre-register (before any install)
- Write `onn_frame_pace_preregistration.md`: the three parts, their order drawn with
  `python3 -c "import random; print(random.sample(['off','1','2'], 3))"` (recorded, **not told to the user**), §4's
  rule and rows as here; sha256 it.

## 3. The hand steps (the onn, home, one pad; the same save in every part)
Session A's own steps, no hand needed: after hand step 1's yes, `adb install -r` E, read back E, `getprop
debug.privyhub.shown_pace` and `press_timing` read `1`; before each part, no game running, `setprop
debug.privyhub.frame_pace` to the part's value (`""` off, `1`, `2`), read back.
1. "May the onn take a new test build for three short games? The one it has now can go back on after." — reply **yes** or **no** (no → stop, nothing installed).
2. "Pick one of your PrivyHub saves to use for all three games." — reply **which save (1, 2 or 3)**.
3. "Start your game, LOAD that save, play about 5 minutes, end the game; how did it look?" — reply **one line**.
4. "The same again: LOAD the same save, about 5 minutes, end it; how did it look?" — reply **one line**.
5. "Once more, the same save, about 5 minutes, end it; how did it look?" — reply **one line**.
6. "Which should the onn keep: as before, the smoother one, or the smoothest one (a little more delay)?" — reply **one of the three** (asked after §4 is read and the three are named to the user).

Each part, recorded: the user's line; `python3 tools/frame_pace_read.py` on its report (shown pace; B251's panel
counts with the trust line; `frame_pace` dropped a minute and added delay; press to shown; `rx_to_shown`); late frames a
minute from the session review as in earlier sittings; the report's `debug_properties` showing the part's value.

## 4. The rule (written before the data)
- **Long gaps** = the panel's refreshes shown twice a minute (`panel.shown_twice_per_min`), usable only if the trust
  line begins "panel" in all three parts. Otherwise the counts cannot see the panel: **not settled by counts**, the
  user's lines recorded, say so.
- **Pacing helps** if the two paced parts, and only they, each have fewer than half the unpaced part's long gaps
  **and** the user's line says smooth for each paced part where the unpaced part's says frame drops.
- **Not shown** if the user's three lines do not differ. Anything else: not settled; say what each part showed.
- **The cost beside it, in ms:** each paced part's `rx_to_shown` p50 and press to shown p50 / p95, minus the unpaced
  part's; `frame_pace.added_delay_p50_ms`; `release_to_panel` p50 by part.

## 5. The user's choice and the close
- "As before" → D back on (§0). "Smoother" / "smoothest" → E stays with `frame_pace` `1` / `2`; the pin moves to E in
  its three places, tests green (`e1_suite --self-test`, `test_c3_l4_nft_night`, `test_e1_remote`); **a reboot clears
  the property** (say so to Cowork: a default needs a later build). The tablet takes E by file when convenient (the
  tablet chat: the file name, the hub path, the hash's start).
- After: `e1_suite` twenty-one lines; the record `evidence/ONN_FRAME_PACE_2026-11-30.md` (or the sitting's date).
