---
memory_schema: 1
as_of: 2026-11-30
status: EVIDENCE — session A, with the user, the onn at home, 20:57-21:53Z. handoffs/ONN_FRAME_PACE_TASK.md run in its order. The rule: NOT SETTLED (parts 2 and 3 short). The user's choice "the smoother one": E `990770b1…` (ab5d6aea / 367) stays on the onn with debug.privyhub.frame_pace=1; the pin moved to E in its three places, three suites OK. No hub change. Nothing committed.
---

# ONN FRAME PACE — frames on the display's beat, one sitting on the onn (2026-11-30)

1. **E** `990770b1…` (ab5d6aea / 367) built from the committed tree (a first build read "+dirty" from this record alone: set aside, not installed), hashed and pre-registered (`9963a12b…`) before the install; installed 21:19Z on the user's "Yes".
2. **The drawn order: 2, off, 1.** One PS2 game, one pad, save 1, in every part; the onn at 1920 x 1080 at 59.94 Hz.
3. **Part 1 (2, two refreshes held), 4.6 min:** "pretty rough" → asked: frame drops. Long gaps 313 a minute; press to shown p50 / p95 110 / 257 ms; 194 lost a minute after FEC.
4. **Part 2 (off), 2.4 min, SHORT:** "a few drops every 20-30 seconds" → asked: smooth. Long gaps 889 a minute; 74 / 150 ms; 41 lost a minute.
5. **Part 3 (1, one refresh held), 3.65 min, SHORT, in two streams:** "unplayable at first", then after backing out to the menu "the smoothest" → asked: "After backing out smooth, before frame drops". Long gaps 945 then 386 a minute (≈ 595 in all); 106 / 666 then 87 / 480 ms; 1,313 then 21 lost a minute.
6. **The panel's times could be trusted:** the trust line read "panel" in every report (render times on the vsync grid, 100 %).
7. **The rule: NOT SETTLED.** Part 3's long gaps (≈ 595) were not under half part 2's (445), and the unpaced part was the user's smooth one. Parts 2 and 3 were short. The user's frame drops fell in the two streams with heavy loss on the link.
8. **The cost of pacing, in ms against off:** `rx_to_shown` p50 +30 (2), +15 (1); press to shown p50 +36 (2), +13 to +32 (1); added delay p50 16.7 (2), 0-16.7 (1); release to panel 29.0 against 23.2.
9. **The user's choice (hand step 6): "The smoother one"** → E stays with `frame_pace` 1; the pin moved to E (`e1_suite` `EXPECT_APK`, `c3_l4_nft_night` `ADOPTED_APK_SHA256`, its test); `e1_suite --self-test`, `test_c3_l4_nft_night` (33), `test_e1_remote` (21) OK. **A reboot of the onn clears the property** (for Cowork: a default needs a later build). The tablet takes E by file when convenient.
10. **For Cowork:** the pacer's own drops and empty beats ran 285-943 a minute, far above B251's made-up 15: the long gaps left under pacing are beats with no frame to show, so frames arrive bunched; and the rough streams are the lossy ones (link loss, not the release path). n 1 per part.

## Before anything (20:57Z)
- 20:57Z: outside 03:45-05:30Z. `git status --short` empty at HEAD `ab5d6aea`; `frame_pace` in `FramePace.kt` (4).
- Active: `privyhub-companion`, `privyhub-diag`, the `privyhub-session-review.timer` only. No game running.
- Twenty-one drop-ins, twenty-one lines; `e1_suite` `ADOPTED` (21) equals the companion's live environ.
- The onn: one device; the app read back `e74c1ade…` (D), 2cf187c6 / 360. `debug.privyhub.shown_pace` 1,
  `press_timing` 1, `loss_guard` empty, `frame_pace` absent. The onn asleep at the start (its display read later).

## 0. The way back (written before any build or install)
- D `e74c1ade70d03545d780fac1f2b032a231a14baadc5cc5aee247eb4054758f0b` =
  `PrivyHub/app/build/one_build_2cf187c6/app-debug.apk` (sha256 read again 20:58Z: `e74c1ade…`, matches).
- Back = `adb install -r -d` that file, then read back (one path, its sha256 `e74c1ade…`, 2cf187c6 / 360).
  **Never an uninstall** (it would lose the pairing and the profiles). If `-d` is refused: stop and tell the user.
- `debug.privyhub.frame_pace` cleared (`setprop debug.privyhub.frame_pace ""`, read back empty). `shown_pace` and
  `press_timing` stay 1.
- The pin (`tools/e1_suite.py` `EXPECT_APK`, `tools/c3_l4_nft_night.py` `ADOPTED_APK_SHA256`,
  `tools/test_c3_l4_nft_night.py`) moves only if the user chooses E in hand step 6. Every other ending: D back on, the
  pin unchanged. No hub flag, config or unit is changed in this sitting.

## 1. Build E (20:58Z)
- H = `ab5d6aea`. The first build read versionName **`ab5d6aea+dirty`**: the only change in the tree was this record
  itself (untracked; the build counts untracked files). That APK was set aside, **not installed**
  (`~/onn_bg_work/dirty_build_E/`). The record was moved out of the tree, the build run again with
  `git status --porcelain` empty before and after, and the record put back.
- **E** = `PrivyHub/app/build/one_build_ab5d6aea/app-debug.apk`, versionName **ab5d6aea**, versionCode 367,
  sha256 **`990770b10af6d6a9bdf7261a20d3a92ec35a69b17966ebe006716284281e6172`** (recorded before any install).

## 2. Pre-registered (20:59Z, before any install)
- `onn_frame_pace_2026-11-30/onn_frame_pace_preregistration.md`, sha256 `9963a12b…` (beside it in `.sha256`).
- The drawn order: recorded there; not told to the user until §4 is read.

## 3. The sitting
- Hand step 1, 21:19Z: the user: "Yes". No game running. The onn awake: active mode 1920 x 1080 at **59.9402 Hz**
  (a read during the wake showed "59.0" once; read again: 59.9402, the default mode).
- 21:19:28Z `adb install -r` E: "Success". Read back: one path, sha256 `990770b1…` (E), ab5d6aea / 367.
  `shown_pace` 1, `press_timing` 1 (kept over the install), `frame_pace` empty.
- Before part 1 (no game running): `debug.privyhub.frame_pace` set to part 1's value, read back.
- Hand step 2: the user asked whether the game was needed (told: no; the same game all three times), then "Loaded
  slot 1": they had already started the game (PS2, launched 21:20:52Z) and loaded save 1, after part 1's value was set
  (21:19:30Z) — so this game is part 1. Hand step 3 given as "you've already started … play about 5 minutes, end it".
- **Part 1** (21:21:12Z, 277 s = 4.6 min, not short; played; report `debug_properties` frame_pace `2`): the user:
  "Started off good but got worse then balanced and sort of went back and forth . Overall pretty rough". Not plainly
  smooth or frame drops: asked once which it is closer to (below).
- Hand step 2: the user asked whether the game was needed (told: no; the same game all three times), then "Loaded
  slot 1": they had already started the game (PS2, launched 21:20:52Z) and loaded save 1, after part 1's value was set
  (21:19:30Z) — so this game is part 1. Hand step 3 given as "you've already started … play about 5 minutes, end it".
- **Part 1** (21:21:12Z, 277 s = 4.6 min, not short; played; report `debug_properties` frame_pace `2`): the user:
  "Started off good but got worse then balanced and sort of went back and forth . Overall pretty rough". Not plainly
  smooth or frame drops: asked once which it is closer to (below).
- 21:28:21Z, no game running: `frame_pace` set to part 2's value (empty), read back empty.
- Asked once: the user: "Frame drops". Part 1 = frame drops.
- **Part 2** (launched 21:29:35Z; the report 21:32:28Z; **145 s = 2.4 min: SHORT**, under 4 minutes, recorded as short,
  not replayed; report `debug_properties` without frame_pace): the user: "Better than the last one. Smooth gameplay not
  as smooth but no of the extreme frame drops like the last one. A few drops every 20-30 seconds seemed like". Not
  plainly smooth or frame drops: asked once which it is closer to (below).
- Asked once: the user: "Smooth". Part 2 = smooth.
- 21:33:32Z, no game running: `frame_pace` set to part 3's value, read back.
- **Part 3** (one launch 21:34:36Z; two streams: 21:34:43Z 82 s, then the user backed out to the PrivyHub menu and
  went back in, 21:36:06Z 137 s; **219 s = 3.65 min of stream: SHORT**, recorded as short, not replayed; both reports'
  `debug_properties` frame_pace `1`): the user: "That one was weird. Unplayable at first then I backed to PrivyHub menu
  then back into game and it played the smoothest". Mixed: asked once which it is closer to (below).
- Asked once: the user: "After backing out smooth, before frame drops". Part 3 = frame drops in its first stream,
  smooth in its second.

## 4. The rule, read (21:41Z)

| | part 1 | part 2 | part 3, first stream | part 3, second stream |
|---|---|---|---|---|
| frame_pace (drawn order 2, off, 1) | 2 | off | 1 | 1 |
| stream length | 277 s (4.6 min) | 145 s (2.4 min) **short** | 82 s | 137 s (part 3 in all 219 s, 3.65 min: **short**) |
| the user | frame drops ("pretty rough") | smooth ("a few drops every 20-30 seconds") | frame drops ("unplayable at first") | smooth ("the smoothest") |
| trust | panel | panel | panel | panel |
| **long gaps** (panel refreshes shown twice a minute) | **313** | **889** | **945** | **386** (part 3 in all ≈ 595) |
| panel frames never shown a minute | 9.7 | 886 | 5.9 | 4.8 |
| panel gaps over 50 ms | 1.8 % | 7.7 % | 9.1 % | 4.0 % |
| frame_pace dropped / empty beats a minute | 285 / 299 | — | 692 / 943 | 381 / 383 |
| frame_pace added delay p50 / p95 | 16.7 / 33.4 ms | — | 0 / 16.7 ms | 16.7 / 16.7 ms |
| release to panel p50 / p95 | 29.0 / 29.0 ms | 23.2 / 30.6 ms | 29.0 / 29.0 ms | 29.0 / 29.0 ms |
| `rx_to_shown` p50 | 43.2 ms | 13.0 ms | 28.0 ms | 28.5 ms |
| press to shown p50 / p95 (presses) | 110.1 / 256.6 ms (42) | 73.9 / 150.1 ms (26) | 106.1 / 665.6 ms (15) | 86.6 / 479.7 ms (35) |
| late frames a minute (the review) | 30.8 | 10.3 | 205.6 | 6.1 |
| lost packets a minute after FEC (the review) | 194 | 41 | 1,313 | 21 |
| unrecoverable FEC groups | 76 | 18 | 146 | 9 |
| decoder `input_waits` | 0 | 20 | 15 | 17 |

Sources: `tools/frame_pace_read.py` on each report; `tools/session_review.py ingest` into a table copy
(`~/onn_bg_work/fp_sessions_copy2.jsonl`); the reports' `video` and `debug_properties`.

- **The trust line begins "panel" in all three parts** (every report: render times on the vsync grid, 100 %, echo
  0-0.02 %): the counts may be used.
- **Pacing helps? No — not met.** Half the unpaced part's long gaps is 445. Part 1 (2): 313, under. Part 3 (1): 595 in
  all (945 then 386), not under. And the user's line for the unpaced part is **smooth**, not frame drops, while the
  paced part 1's is frame drops: the line condition is not met either way.
- **Not shown? No:** the three lines differ.
- **Verdict: NOT SETTLED.** Parts 2 and 3 are **short** (2.4 and 3.65 min). What each showed: part 1 (two held) the
  fewest long gaps but frame drops by the user, with heavy loss on the link; part 2 (off) the most frames never
  shown, the user smooth, little loss; part 3 (one held) frame drops in a first stream with very heavy loss, then the
  smoothest by the user in a second stream with little loss.
- **Seen, not part of the rule:** the user's "frame drops" fall exactly in the streams with heavy loss (194 and 1,313
  lost a minute, against 21-41 in the smooth ones). The pacing did what it was built for on the panel (frames never
  shown 886 a minute off, 5-10 paced), but its own drops and empty beats were 285-943 a minute, not B251's made-up 15;
  the long gaps that remain are beats with no frame to show. n 1 per part.
- **The cost, in ms (paced minus off):** `rx_to_shown` p50 +30.2 (2), +15.0 / +15.5 (1); press to shown p50 +36.1 (2),
  +32.2 / +12.7 (1); p95 +106.5 (2), +515.6 / +329.6 (1; 15 and 35 presses); added delay p50 16.7 (2), 0 / 16.7 (1);
  release to panel p50 29.0 paced against 23.2 off (+5.8).

## 5. The user's choice and the close (21:44-21:53Z)
- Hand step 6 asked after §4 was read, with the three named (which game had which setting, the user's words, long gaps
  a minute, press to picture). The user: **"The smoother one"** = E with `frame_pace` 1 (part 3's setting).
- `frame_pace` already 1 from part 3; read back 1. E stays (no install).
- The pin moved to E in its three places (a comment line above each constant names this record); D's file kept at
  `PrivyHub/app/build/one_build_2cf187c6/`. `tools/e1_suite.py --self-test` E1_SUITE_SELF_TEST_OK;
  `tools/test_c3_l4_nft_night.py` 33 OK; `tools/test_e1_remote.py` 21 OK.
- `CURRENT.md`: the onn's APK lines and the installed-where row.
- **A reboot of the onn clears `debug.privyhub.frame_pace`** (then E runs today's release path until it is set again).
- The tablet: unchanged; it can take E (`app-debug.apk`, `PrivyHub/app/build/one_build_ab5d6aea/`, `990770b1…`) by the
  tablet chat when convenient; the user was not asked.
- At 21:52Z: the onn E `990770b1…` ab5d6aea / 367; `frame_pace` 1, `press_timing` 1, `shown_pace` 1, `loss_guard`
  empty. The hub: twenty-one drop-ins and lines, `e1_suite` `ADOPTED` = the live environ; the companion, diag and the
  timer only; no game running. No hub config, flag or unit changed in this sitting.

## Outside git
- `~/onn_bg_work/` (the "+dirty" APK set aside in `dirty_build_E/`, the build logs, the table copies). Nothing deleted.
