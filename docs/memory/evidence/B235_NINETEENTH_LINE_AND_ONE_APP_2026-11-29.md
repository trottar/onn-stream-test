---
memory_schema: 1
as_of: 2026-11-29
status: EVIDENCE — queue BX (B235, B236), session B, software only. Read line 23:48:30Z, limit 00:48:30Z. B236 read only. Nothing adopted; nothing committed; no unit restarted; no adb.
---

# B235 the nineteenth line everywhere; B236 one app on the onn and the tablet (2026-11-29)

1. **B235:** `tools/e1_suite.py` `ADOPTED` now holds 19 names (`STEP_HOLD = "PRIVYHUB_STEP_HOLD_STARVED=1"`), and its preflight checks a `drop_in_step_hold`. The counts in the comments, CURRENT.md's headings and REMOTE_TRUST.md's banner now say nineteen (six files, listed below).
2. **The preflight now** (its non-adb half, read live): the companion's environment equals `ADOPTED` (19, none extra, none missing), all 19 drop-ins present, the e3 / e4 drop-ins absent. With the old list it would have reported the step hold as an extra line. `trip_check`, `diag_check` and `e3_state.py --check` read the same list, but they were not run: each goes through the preflight, which calls `adb devices`.
3. **The suites:** 19 of 19 suites OK (the four session A changed, then every suite that reads `ADOPTED`); no count needed fixing.
4. **B236, Cowork's reading corrected:** one tree and one app id, yes; but the handheld screen is a **subclass** of the TV screen (`HandheldStreamActivity : NativeStreamActivity`) with ten hook overrides, not a copy. Receiver, decoder, audio, sender, recovery, reports and BW's press-timing hooks are all shared.
5. **What the handheld lacks:** a touch press is never noted for press timing (`writePlayerState` has no note; 2 lines). It has no touch layout but PS2's.
6. **Neither has a device class.** A tablet session does land in the table: 158 of the 346 play sessions (46 %). Only the decoder's name (`OMX.Exynos` against `c2.realtek`) and the `handheld` block tell the devices apart.
7. **Split by device, BV's trend was the tablet arriving (from 11-19), not an improvement.** The onn: 6.9 (home) / 7.3 (away) late frames a minute, 55 of 186 bad. The tablet: 0.0 away, 4 of 159 bad. BV's pad contrast away was mostly tablet against onn.
8. **Installed (records only):**
   - the onn: `ca53df0d…` CONFIRMED, built from `6595152b`;
   - the tablet: candidate `0a631e79…` from `45e8ec97` + the SWAP1 diff, its install unrecorded but evident from its reports.
   - 73 commits and 9 app files separate them, and both report "1.0" / "0.12.3": no build names itself.
9. **The plan to one build,** smallest first:
   - record both installs;
   - a version from the commit in the app and its reports;
   - a device class in the reports and the table;
   - the touch press noted;
   - one APK from one commit, with the onn's confirmation run and the tablet's SWAP1 run;
   - the debug properties reported;
   - the statistics again by device.
10. **The tablet's chat from now on:** build only from a committed tree; every device difference a setting or hook in shared code; the hash in the same table as the onn's; never move the onn's pin without the onn's own run.

## B235 — what was changed

| File | Change |
|---|---|
| `tools/e1_suite.py` | `STEP_HOLD = "PRIVYHUB_STEP_HOLD_STARVED=1"` with its comment ("the adopted environ is exactly these nineteen names"), added to `ADOPTED`; preflight `drop_in_step_hold` and it in `ok` |
| `tools/e1_remote.py:168` | comment "eighteen lines since G-A16" → "nineteen lines since the step hold, 2026-11-29" |
| `tools/test_e1_remote.py:136` | the same comment |
| `tools/e3_state.py:2` | docstring "since G-A16, eighteen: …" → "since the step hold, 2026-11-29, nineteen: … the step hold" |
| `docs/memory/CURRENT.md` | line 16 "**EIGHTEEN lines**" → "**NINETEEN lines** (the step hold, 2026-11-29)"; line 30 "The eighteen adopted lines." → nineteen; line 31 "lists the same eighteen" → nineteen (row 19 was session A's) |
| `docs/REMOTE_TRUST.md:3` | the superseded banner's count: "…eighteen lines (seventeen until G-A16), nineteen since the step hold (B233, 2026-11-29)" |

**Left as they are, on purpose:**
- `CURRENT.md:26` ("Nothing adopted; eighteen lines.", queue BP's state then);
- every dated "eighteen" in `docs/KNOWN_ISSUES.md` (history; insertions only);
- `tools/party_add_game.py` and the tests session A already moved.

No count needed changing in a test: the suites that read `ADOPTED` read the list (`len(over) == len(ADOPTED)`, `trip_check`'s own made-up three).

**Suites run once** (session A's four, then every suite that reads `ADOPTED`): 

| suite | result |
|---|---|
| b162_solo_safe | OK |
| b178_score_kind | OK |
| b214_variants | OK |
| b171_more_saves | OK |
| b114_party_minigame_hang | OK |
| b127_party_cheat_setups | OK |
| b131_party_save_load | OK |
| b133_party_prepare_go | OK |
| b137_party_no_press | OK |
| b139_party_clean_window | OK (skipped=1) |
| b155_party_keys_written | OK |
| b158_winner_only | OK |
| trip_check | OK |
| diag_check | OK |
| tools/test_c3_l4_nft_night.py | OK |
| tools/test_c5_m1_profile_selector.py | OK |
| tools/test_e1_remote.py | OK |
| tools/test_ps1_look_helper.py | OK |
| tools/test_ps1_look.py | OK |


## B236 — one app on the onn and the tablet (read only; no code changed)

### Cowork's reading, checked

| Cowork's line | The source / the record | Verdict |
|---|---|---|
| one source tree, one application id | one Gradle project `PrivyHub/` (`app/build.gradle.kts`: `applicationId` and `namespace` `com.safeiot.privyhub`, `versionCode` 1, `versionName` "1.0") | confirmed |
| the tablet work added `HandheldStreamActivity`, `HandheldInput`, `TouchPadState`, `TouchPlayerRules` beside `NativeStreamActivity` | added (`git diff 6595152b 45e8ec97`: those four new, plus `MainActivity`, `NativeStreamActivity`, `NativeControllerSender`, `PlayerPrompt`, the manifest) — but **not beside it: `HandheldStreamActivity` is a subclass** (`HandheldStreamActivity.kt:42`, `class HandheldStreamActivity : NativeStreamActivity()`) that overrides ten hooks the TV screen declares as no-ops (`NativeStreamActivity.kt:4753-4777`) | **corrected: one screen and a subclass, not two copies** |
| each device has a different build installed | the onn: `ca53df0d…` CONFIRMED and pinned (`tools/e1_suite.py` `EXPECT_APK`; `CURRENT.md`); the tablet: candidate `0a631e79…` (`evidence/G6_SWAP1_…_2026-11-21.md` §3), its run "not run yet" in the record — but 212 tablet reports since 2026-11-21 01:06Z carry `handheld.layout_version` "ps2-swap1", which only that build sends | confirmed (the tablet's hash from the records is a candidate; no record confirms it installed) |

### What the TV screen and the handheld screen share

Shared = the same code (the subclass inherits it); override = the handheld replaces a hook; copy = none found.

| Feature | Where | TV screen | Handheld screen |
|---|---|---|---|
| receiver (RTP, FEC, loss guard hook) | `RtpH264Receiver.kt`, `FecRs82.kt` | shared | shared |
| decoder (queue 4, stale 60 ms, slow events) | `AvcLowLatencyDecoder.kt` | shared | shared |
| audio (Opus, track buffer) | `NativeAudioReceiver.kt`, `OpusDecodePipeline.kt` | shared | shared |
| controller sender (PHI1) | `NativeControllerSender.kt` | pads (key / motion handlers) | pads, plus the touch pad through `writePlayerState` (`TouchPadState.kt`, `HandheldInput.kt`) |
| recovery: stall signal, loss guard, surface hold, restart guard / fast restart | `StallSignal.kt`, `LossGuard.kt`, `SurfaceHold.kt`, `RestartGuard.kt`, `RestartFast.kt` | shared | shared; the 5-s rule's hook overridden (`onGameplayReleased`) |
| session report, heartbeat, client health, link report | `NativeStreamActivity.kt` (report ~2400-2570), `LinkReport.kt` | shared | shared, plus a `handheld` block (`putHandheldReport`, `HandheldStreamActivity.kt:215`) |
| pause bar, SAVE, LOAD, cheats, disc change | `PausedBar.kt`, `NativeStreamActivity.kt`, `CheatPicker.kt`, `DiscChange.kt` | shared | shared; the paused picture cropped (`pausedFramePreview`), Back swallowed / End (`dispatchKeyEvent`) |
| mapping (Input Profiles, the picture) | `MainActivity.kt`, `MappingPicture.kt`, `MappingEditorLayout.kt` | shared | shared (it is the main screen's, not the game screen's) |
| the player prompt | `PlayerPrompt.kt`, `PadSlots.kt` | shared | shared, plus `joinAsP1WithoutHold` for the touch pad and the hold-to-join (`TouchPlayerRules.kt`) |
| picture box | `NativeStreamActivity.kt` / `HandheldGeometry` | landscape full screen | portrait, 4:3 or fill by system (`onGameSystem`, `onGameWidescreen`, `wrapStreamLayer`) |
| the pointer guard | `PointerGuard.kt` | shared | touch events exempt (`exemptFromPointerGuard`) |

### What each lacks that the other has, and whether it matters

- **Press timing (queue BW) on the handheld:** the hooks are in `NativeStreamActivity` (sender, receiver, both decoder builds, the report), so they reach the handheld screen. **But a touch press is not noted:** the touch pad writes through `NativeControllerSender.writePlayerState` (`:786`), which has no `pressTiming?.noteEvent` — only the key and motion handlers do. On the tablet a touch press would stamp nothing (a Bluetooth pad on the tablet would). Matters there: the touch controls are the tablet's main input. A 2-line fix in shared code (the next app build).
- **The session reports and every diagnostic the table reads** (the client report's decoder / video / audio / thermal / controller blocks, the heartbeat, the hub's WAN rows, recovery events, frame sizes): all shared code, all sent from the tablet. **A tablet session does land in the session table:** 158 of the 346 play sessions (46 %) are handheld-screen sessions (the client report's `handheld` block).
- **The table cannot tell the devices by a device class** — there is none anywhere in the app or the reports. It can tell them only indirectly: the decoder's `codec_name` (`OMX.Exynos.avc.dec` on the tablet, 285 reports; `c2.realtek.video.avc.decoder` on the onn, 1,178) and the `handheld` block (absent when the tablet is set to the TV screen: 2 such reports). Neither is a serial; both are fragile as a class.
- **This changes BV's reading (B227), and it must be said:** split by device, the onn's play sessions have late frames median 6.91 a minute at home (n 136) and 7.26 away (n 47), with 55 of 186 bad; the tablet's: 0.0 away (n 152), 2.79 at home (n 7), 4 of 159 bad (`logs/session_review/sessions.jsonl` `stale_per_min`, joined to each report's `decoder.codec_name`). **BV's "better away from home since W47" was the tablet arriving (its first report 2026-11-19), not an improvement; BV's one pad against three or four pads away was mostly the tablet (151 of its 152 away sessions one pad) against the onn.** The onn has not improved. 2026-11-26 07:10Z and 2026-11-22 19:27Z are both the onn. Not changed here (read only); the table needs a device column before any statistic is read again.
- **The TV screen lacks** only what the onn does not need (touch, portrait, the crop). The handheld lacks nothing of the TV screen's features in the code; whether the touch layout suits N64 / GameCube is a separate question: `TouchPadState(TouchPadState.Kind.PS2)` is the one layout (`HandheldStreamActivity.kt:56`).

### What is installed where (the records only; no adb)

| Device | Build (sha256) | Built from | Record |
|---|---|---|---|
| the onn | `ca53df0dac787607af749492393b5f343e3df775cd4581d44342a1a81ecd590d`, CONFIRMED (HOME-12V, 2026-11-11), pinned in `tools/e1_suite.py` `EXPECT_APK` and `tools/c3_l4_nft_night.py` | `6595152b` (queue AH's tree; HOME-12V stage 1 `head.txt`) | `evidence/HOME_12V_PARITY_2026-11-11.md` |
| the tablet | `0a631e7939821a1b673603ef738a95a9b2219a2d558eb9e6531bf1d3f58e59b7`, a candidate ("tablet only"; its part 2 not written) | `45e8ec97` + the G6-SWAP1 diff (`g6_swap1_2026-11-21/baseline_head.txt`, `g6_swap1.diff`) | `evidence/G6_SWAP1_RIGHT_SIDE_SWAP_2026-11-21.md` |
| neither | `124a954c…7465` (queue BW: press timing), built, not installed | this session's tree before BW's commit | `evidence/B232_…_2026-11-29.md` |

**What separates them:** 73 commits from `6595152b` to `45e8ec97`; in the app, 9 files (the four handheld files new, `MainActivity` +50, `NativeStreamActivity` +69 (the ten hooks, each defaulting to the code it replaced), `NativeControllerSender` +27 (`writePlayerState`), `PlayerPrompt` +39, the manifest +6). From `45e8ec97` to HEAD, 7 more app files (SWAP1's `TouchPadState`, BW's press timing). The two devices also report the same `client_profiler_version` "0.12.3" and `versionName` "1.0": **nothing in the app or its reports says which build is running.**

### Every place the two differ on purpose

| Difference | How | Shared code or a copy |
|---|---|---|
| which game screen | `MainActivity.useHandheldGameScreen()`: a touchscreen **and** the saved choice "handheld" (Settings: "Handheld game screen") | a setting plus a device check in shared code |
| portrait, the picture box (4:3 / fill by system, PS2 / PS1 fill) | `HandheldStreamActivity` overrides (`streamOrientation`, `wrapStreamLayer`, `onGameSystem`, `onGameWidescreen`), `HandheldGeometry` | subclass overrides of shared hooks (not a copy) |
| touch controls (live, the PS2 layout, swap1) | `TouchPadState`, `HandheldInput`, `TouchPadView` in `HandheldStreamActivity` | handheld-only code; `writePlayerState` shared |
| the default player (touch joins P1, hold-to-join) | `TouchP1Rule`, `TouchHoldJoin`, `PlayerPrompt.joinAsP1WithoutHold` | shared `PlayerPrompt`, handheld-only callers |
| the PS2 widescreen patch off for a handheld launch | hub: `companion/ps2_patches.py:205-225` (`display=handheld` on the launch) | a request field in shared code on both sides |
| the paused picture cropped, Back / End | `pausedFramePreview`, `dispatchKeyEvent` overrides | subclass overrides |
| the twenty debug properties | `SystemProperties` per device (`debug.privyhub.*`) | per-device state, not in the build — **a drift source**: the two devices can run the same build differently |

### The plan to one build (smallest first)

| # | Step | Cost | Tested on |
|---|---|---|---|
| 1 | Record what is installed on each device: hash `pm path` on both (session A, adb on the user's go), into one table in CURRENT.md | 15 min, no code | both |
| 2 | One version shown in the app and in every report: `versionName` = the commit's short hash, `versionCode` from the commit count; the report and heartbeat carry `app_version` | ~20 lines (Gradle + 2 report keys), one test | either (JVM) |
| 3 | A device class in the reports and the table: `device_class` = "tv" (leanback feature) / "handheld" (touchscreen, no leanback), plus the screen in use ("tv" / "handheld"); `session_review.py` reads it (empty for older rows; older rows classed by `codec_name` with that rule written down) | ~25 lines app, ~15 hub, tests | both (one short session each) |
| 4 | The touch press noted for press timing (`writePlayerState` → `pressTiming?.noteEvent`) | 2 lines + a test | the tablet |
| 5 | One APK from one commit for both (HEAD today has the handheld work and BW's hooks; the onn already ignores the handheld code unless chosen on a touchscreen): build, then the onn's confirmation run as its pre-registered rule says (CL-B7 §6), then the tablet's SWAP1 part 2 on the same build | a build (12 s) + two runs | the onn (its full confirmation), the tablet (SWAP1's rows) |
| 6 | The debug properties as one list both devices share (a "properties" row in each report: names set, never values that identify) | ~15 lines | both |
| 7 | Then the statistics again with the device column (B227's tables per device) | the review tool, read only | none |

**What the tablet's own chat must do from now on:** build only from a committed tree on the main branch (no uncommitted diff under a candidate); name each candidate with its commit; never change `NativeStreamActivity` behaviour except through a hook whose default is today's code, with the onn's unchanged-checks run (as SWAP1 did); put any device difference behind the device class or the screen setting in shared code, never a copy; write its install and the hash into the same CURRENT.md table as the onn's; and leave the onn's pin alone unless the onn's own confirmation run passes on that same build.

## Rules kept

- Checked first:
  - only `privyhub-companion` and `privyhub-diag` active, plus your `privyhub-session-review.timer` (waiting);
  - `git status --short` clean;
  - BW and the step hold committed (`414f3743`).
- No config, flag or unit changed; no unit restarted. No title, stream or adb: the preflight's adb term was not run. Nothing installed or deleted. No sudo, no nft.
- B236 changed no code.
- The redact check: `logs/b235_git_status.txt`.
