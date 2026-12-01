---
memory_schema: 1
as_of: 2026-11-30
status: TASK HANDOFF — session A, on the user's go, the onn at home. Written by session B (queue CF, B269); NOT RUN. Put build F (B261 + B262 from the committed tree) on the onn over E, make the hub's send histograms live, and read where the clumps are, with the Wi-Fi lock tried. Read first evidence/B261_CHOICES_STICK_AND_CLUMPS_2026-11-30.md
---

# ONN BUILD F AND THE CLUMPS — one build, one restart, one sitting

**Before anything:**
- Queue CF committed; `git status --short` empty; outside 03:45-05:30Z; no game running.
- Only `privyhub-companion` and `privyhub-diag` are active (and the session-review timer). Read the companion's
  lines and write the count down.
- `grep -c chooseFromSystem PrivyHub/app/src/main/java/streaming/FramePace.kt` → 1; `ls companion/send_pace.py`.
- The onn: one device. Read back its build (E `990770b1…`, ab5d6aea) and every `debug.privyhub.*` property. Expected:
  `frame_pace` 1, `shown_pace` 1, `press_timing` 1, `wifi_lock` empty. Write them down.

## 0. The way back, written first
- **The onn:** E is `PrivyHub/app/build/one_build_ab5d6aea/app-debug.apk` (read its sha256 again first; it must
  be `990770b1…`).
  - Going back: `adb install -r -d` E, read back. **Never an uninstall** (it would lose the pairing and the
    profiles). If `-d` is refused, stop and tell the user.
  - Then set E's three properties back to 1, and `wifi_lock` back to what was read, each read back.
- **The pin** (`tools/e1_suite.py` `EXPECT_APK`, `tools/c3_l4_nft_night.py` `ADOPTED_APK_SHA256`, its test) moves
  to F only at the user's word at the close. Without that word, E goes back on and the pin is unchanged.
- **The hub:** no config changes in this task. The restart only loads committed code. Nothing to undo.

## 1. Build F, its hash first
- H = `git rev-parse --short=8 HEAD`. Run `cd PrivyHub && sh ./gradlew :app:assembleDebug --offline --no-daemon`.
- `output-metadata.json` versionName must be **H exactly** ("+dirty" → stop), and `git status --short` still empty.
- Copy the APK to `PrivyHub/app/build/one_build_<H>/app-debug.apk`. Its sha256 is **F**; write F and the
  versionCode (above E's 367) into the record before any install.

## 2. Pre-register (before any install)
- Write `onn_build_f_<date>/onn_build_f_preregistration.md` and sha256 it. It holds the two parts and their order,
  drawn with `python3 -c "import random; print(random.sample(['as_today','low_latency'], 2))"` (**not told to
  the user**), and §5's rules.

## 3. F on the onn, then the hub (session A's steps; no hand needed but the yes)
1. Ask the user: "May the onn take the next build? The one it has now can go back on after." **No** = stop.
2. `adb install -r` F, then read back F.
3. Clear every `debug.privyhub.*` property set before (`setprop … ""`), reading each back empty.
4. Start one short stream, end it, and read its report:
   - `frame_pace_why` "default: tv" and `frame_pace_target` 1;
   - `shown_pace_why` / `press_timing_why` "default: on";
   - `shown_pace.arrival` present.
   Anything else → the way back.
5. **The hub:** one `systemctl --user restart privyhub-companion` with **no game running**, so `send_pace.py`
   loads. The next stream's 1-s frame rows must carry `send_gap_hist`.

## 4. The sitting (the onn at home, one PS2 game, one pad, save 1 in every part, 5 minutes each)
- Before each part, with no game running: `setprop debug.privyhub.wifi_lock` to the part's value (`as_today` = the
  value read before anything; `low_latency`), then read it back.
- **Each part:**
  1. The user plays the save for 5 minutes.
  2. The user backs out to the PrivyHub menu.
  3. The user gives one line: "How did that one play?"
  4. Record the report's time and the line verbatim.
- **Read per part** (`session_review.py ingest` on a copy of the table, or the report and rows directly; each
  number names its field):
  - `clumps_at`;
  - the shares over 50 ms of the three histograms (`hub_send_over_50_share`, `arr_last_over_50_share`,
    `shown_over_50_share`), and `hub_send_gaps_over_25`;
  - late frames `stale_per_min`, the panel's never-shown a minute;
  - loss after FEC a minute and unrecoverable groups;
  - the link's receive rate p50 and its rows at ≤ 58 Mbps;
  - press to shown p50 / p95.

## 5. The rules (written before the data)
- **Where the clumps are:** each part's `clumps_at`, said as it reads. Sent / air / app / not clumped.
- **The lock is better** if its part's `arr_last_over_50_share` is under half the as-today part's, **and** the
  user's line is no worse. The lock is **worse** if the reverse holds. Otherwise not shown.
- **Short parts:** a part under 4 minutes is short and recorded as such, not replayed. A short part's numbers are
  said with "short".
- Nothing is adopted in the sitting but F at the user's word. The Wi-Fi lock is only reported; a default for it
  is a later build's.

## 6. The close
- `wifi_lock` goes back to the value read before anything, read back.
- Ask the user: "Should the onn keep the new build?"
  - **Yes:** F stays, and the pin moves to F in its three places, then `e1_suite --self-test`,
    `test_c3_l4_nft_night` and `test_e1_remote`.
  - **Anything else:** §0's way back to E.
- The record `evidence/ONN_BUILD_F_<date>.md`: ten lines first, then the table and the rules read. The user's
  lines go in verbatim, minus swear words. `KNOWN_ISSUES` gets an insertion only. Nothing committed.
