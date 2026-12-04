---
memory_schema: 1
as_of: 2026-12-04
status: EVIDENCE — session G6, 2026-12-04 18:30Z– (G6-PHONE1_ONE_COLUMN_TASK.md, stage 1). The handheld menu on the phone upright is one column, its top bar fits, and it stays clear of the system bars, only behind the handheld choice; code and tests, 554 tests 0 failures, the onn's six checks OK. No APK, no adb, no device touched, no hub change. Part 2 (19:34Z): 1a7e7e9f / 403 built arm64-v8a, `0af1b938…`, not installed (the user's, by file). Nothing adopted; nothing committed by G6
---

# G6-PHONE1 — the phone's upright menu: one column, nothing cut off (2026-12-04)

The user's words: "Phone UI gets cut off so I have to rotate to landscape to use PrivyHub menu"; "I think just one row
for everything on phone would work".

## Part 1 — the change (stage 1)

### Preflight

- **Tree:** on main at `07dffc59` (G6-ARM64's commit), `git status --porcelain` empty
  (`g6_phone1_2026-12-04/git_status_at_start.txt`, `started_at.txt`: 18:33:35Z, outside 03:45–05:30Z).
- **Running:** no game, no gradle. Session A's Claude Code session was open but idle (its last turn ended ~16:30Z). As
  in G6-ARM64, where the user said to go on ("nothing is running"), an idle session was not taken as running.

### What the code showed (confirming the task)

- **The phone:** `native_decoder_20261204_170805_030.json` shows `width` 1080, `height` 2400, `density` 2.8125, `sdk` 35,
  which is **384 x 853 dp**.
- **Every list was 2 columns upright:**
  - G6-HM4's `catalogColumns` gave 2 below 960 dp with the handheld choice.
  - Each card is a fixed `dp(300)` (`createSourceButton`), plus 6 dp margins in a list padded 12 dp.
  - At 384 dp, one card (312) leaves 48 dp, and the second card runs off the edge.
- **The top bar (`activity_main.xml`):**
  - BACK 104 dp, a title (weight 1), REFRESH 112, SETTINGS 122 and **STOP 104**, with 10 dp gaps and 16 dp padding.
  - That is 504 dp of fixed widths, so on the phone the title got 0 dp, SETTINGS was cut, and STOP was off the
    screen. The task named three buttons; STOP is always shown (nothing in `MainActivity` hides it), so the bar holds
    four.
- **The system bars:**
  - `targetSdk` 37, and `MainActivity` applies no insets, so Android 15 draws the menu edge to edge under the status
    and gesture bars.
  - The tablet runs Android 13, which does not force this.

### The change: shared code, handheld only

1. **One column below 648 dp:**
   - `HandheldGeometry.catalogColumns` gives 1 when handheld + touchscreen and `widthDp` < `CATALOG_TWO_COLUMN_DP` = 648.
   - **Why 648:** two cards need 2 x (300 + 2 x 6) + 2 x 12 = 648 dp, the same rule as G6-HM4's 960 for three
     (3 x 312 + 24). Below 648, a second 300-dp card would be cut.
   - The devices: the phone 384 gives 1, the tablet 800 gives 2 (unchanged), the phone on its side (853) gives 2.
   - A plain "600 dp" bound would have left 600–647 dp cut.
   - Every source-grid list follows it: the home menu, a system's list, the catalog, Camera/Live. The TV guide list
     stays 1, as before.
2. **The card's width is derived:** in one column on the handheld screen, a card is `catalogCardWidthDp(1, w)` = w − 36
   (the list's 12 + the card's 6, each side), less the root's side padding from the insets. On the phone that is
   348 dp. In 2 or 3 columns the card keeps its 300 dp.
3. **The top bar fits** (`compactTopBar`: handheld + touchscreen + below 648 dp, so the tablet's bar is unchanged):
   - BACK, REFRESH, SETTINGS and STOP get equal weights and keep their gaps (10 dp, 16 dp padding): **80.5 dp each** at
     384 dp. Text padding is 4 dp each side (MaterialButton's own 24 dp was too wide), the minimum width is 0, and the
     text stays on one line.
   - **The text size chosen:** each button's own size (14 sp; BACK and STOP 15 sp) is kept, so nothing shrinks at
     384 dp. It shrinks only as far as needed (auto-size, floor 10 sp), and only when a wider face or a larger font
     scale demands it.
   - **Measured on the hub (fontTools):** bold "SETTINGS" is 4.746 em in Noto Sans and 5.000 em in Liberation Sans
     (Arial's metrics), so 66.4–70.0 dp at 14 sp, inside the 72.5 dp of room. Roboto's own file is not on the hub.
   - The title (it already got 0 dp on the phone) is hidden there. The status line below it is unchanged.
4. **Clear of the system bars:** with the handheld choice, the menu's root takes the system bars' and a cutout's insets
   as padding and consumes them (`HandheldMenuFit`). Without the choice, it keeps its own padding and passes the
   insets on. The tablet, which is not forced edge to edge, receives what Android gives it.
5. **When it applies:**
   - Everything is behind `useHandheldGameScreen()`, which needs a touchscreen, so the onn never has it.
   - `applyHandheldMenuFit()` returns at once without the choice, and the fit is made the first time the choice is
     on. Turning the choice off puts every view's own values back.
   - The card's width keeps today's `dp(300)` branch as its default.
   - The layout file is not changed. `HandheldStreamActivity` is not touched.

Files: `MainActivity.kt` (3 hunks, 33 lines added, 0 removed), `streaming/HandheldInput.kt`,
`streaming/HandheldMenuFit.kt` (new), `G6Phone1Test.kt` (new). Hashes:

- Predecessor and after: `g6_phone1_2026-12-04/predecessor_sha256.txt` and `after_sha256.txt`.
- `MainActivity.kt` `b7f3b4f9…` → `b275d651…`; `HandheldInput.kt` `0706bccd…` → `f0c8e795…`.

### Tests (`tests_jvm.txt`)

- `gradlew --offline --no-daemon :app:testDebugUnitTest`: **BUILD SUCCESSFUL, 554 tests, 0 failures, 0 errors,
  0 skipped**. The run built no APK.
- **New, `G6Phone1Test` (6):**
  - `catalogColumns`: 1 at 384 dp and 2 at 800 dp (handheld), 2 at 853; the edge at 647 / 648.
  - Today's values without the choice: 3 everywhere, the guide list 1.
  - One card at 384 dp is 348 dp, and 348 + 36 ≤ 384; 2 and 3 columns keep 300 dp.
  - The top bar's four buttons share 384 dp: 80.5 dp each, with 72.5 dp of room, which holds the 70 dp bound for
    SETTINGS at 14 sp. Compact only on the phone with the choice. Today's fixed 504 dp overflowed 384.
  - The insets apply only with the handheld choice and a touchscreen; without it, the listener restores the root's
    padding and passes the insets on.
  - **The TV's menu:** columns 3. The layout's top bar keeps 16 dp padding, 104 / 112 / 122 / 104 dp and three 10 dp
    gaps, with no `fitsSystemWindows`. The fit's guard and the `dp(300)` default are in `MainActivity`, which has no
    insets listener, and the handheld choice still needs a touchscreen.
- Every earlier test is unchanged and passing (G6-HM4's `catalogColumns` cases among them).

### Checks

- **The onn unchanged** (`onn_unchanged_checks.txt`, by `onn_checks_phone1.py`, against HEAD): **ALL SIX OK.**
  1. The manifest's NativeStreamActivity element `4d36c0bb…` is as pre-G6; the manifest is unchanged.
  2. `NativeStreamActivity` is unchanged, with hook defaults 10 / 10.
  3. `PadSlots.kt` and `PointerGuard.kt` are unchanged since pre-G6.
  4. `MainActivity` changed in 3 hunks, 0 lines removed, each behind `useHandheldGameScreen()`; the earlier G6 statements
     are still inside it.
  5. Nothing under `companion/`, `tools/` or `data/` changed.
  6. **The TV's menu:**
     - the layout is unchanged;
     - columns 3 and the guide list 1, as today;
     - the card is 300 dp otherwise;
     - no insets listener or `fitsSystemWindows` in `MainActivity`;
     - `G6Phone1Test.theTvMenuIsUnchanged` passed.
- **The diff** (`g6_phone1.diff`, this task's four files): `git diff --check` is clean, the new files have no trailing
  whitespace, and `git apply -R --check` is OK.
- **The redaction check** (`redaction_check.txt`, `h2_prep_redact.py --check` per file): all 13 files OK. That is
  this folder, the record, the patch note, the index, and the two new source files.
- **`tools/check_memory_health.py`** (`memory_health.txt`): exit 0. "Overall: maintenance_recommended", because
  `CURRENT.md` is at its SOFT_LIMIT (180 lines, 14,745 bytes). That was already true; this task does not touch
  `CURRENT.md`. `CURRENT_HANDOFF.md` and `MEMORY.md` are healthy; the structure checks are True.
- `PATCH_INDEX.md`: the row is added after G6_SWAP1's. Its count line ("244 rows") was already out of date before this
  task, and was left as it was.
- The onn keeps its pin. No restart. No adb, no install, no device touched, no stream, nothing fetched.
- Not done in stage 1: no APK, and no look on a device (a JVM test is not the screen). Stage 2 builds arm64-v8a. The
  user's look on the phone and the tablet is the runtime check.

## Part 2 — the build (stage 2, 2026-12-04 19:33–19:35Z)

### Preflight

- **HEAD** `1a7e7e9f` (main), stage 1's commit. Its four code files equal `after_sha256.txt` (`sha256sum -c`: all
  OK). `git status --porcelain` was empty.
- **The library:** `~/privyhub_toolchains/out/privyoverlay.aar` is `8e45a2be4ff51ee0939652bfb4cae51cb82dd9c9bfa48571771d6e586fb5b1a2`
  = `AAR_PIN`.
- **Running:** no game, no gradle. Session A's session was still open and idle, as in part 1. 19:33Z.

### The build

- `bash ./gradlew --offline --no-daemon :app:assembleDebug -Pprivyhub.overlayAar=$HOME/privyhub_toolchains/out/privyoverlay.aar
  -Pprivyhub.abi=arm64-v8a`, in the committed tree: BUILD SUCCESSFUL in 19 s (38 tasks, 12 executed). The console
  and the figures are in `logs/g6_phone1_build_console.txt` and `logs/g6_phone1_build_figures.txt` (git-ignored).
- `git status --porcelain` was empty after the build, apart from this record.

| | |
|---|---|
| Path | `PrivyHub/app/build/g6_phone1_1a7e7e9f/PrivyHub-1a7e7e9f-arm64.apk` (git-ignored) |
| sha256 | `0af1b938ad88e3f33b0259845b4d6bd26c0d732f08d498612e759549a997dc41` |
| Size | **18,494,411 bytes** (G6-ARM64's `58f40b36…`: 18,489,423) |
| versionName / versionCode | `1a7e7e9f` / `403` (`aapt2 dump badging`; no "+dirty") |
| native-code | `'arm64-v8a'` |
| `lib/` | `lib/arm64-v8a/libgojni.so` 21,981,544 bytes, the only entry |

### Install and the way back

- **Install:** the user's, by file, over the existing app on the phone and the tablet; never uninstall. Not installed
  at this writing; G6 touched no device. The phone's report `native_decoder_20261204_170805_030` (17:08Z) shows
  `ac6df7cd` there.
- **The way back:** G6-ARM64's `58f40b36…` (ac6df7cd / 400) cannot be reinstalled over 403 from a file (a lower
  versionCode). So the way back is the next build, not a downgrade. On the menu itself, turning the handheld choice off
  puts today's menu back (part 1, item 5).
- **Still to do:** the user's look on the phone upright and on the tablet is the runtime check (one column, the four
  buttons whole, nothing under the status or gesture bar; the tablet's two columns and bar unchanged). CURRENT.md is not
  edited; the install is recorded after it happens.
- **A note on part 1:** `git_status_at_start.txt` lists this task's own folder. It was written into that folder just
  after the folder was made; the tree was otherwise clean.
- The onn keeps its pin. No adb, no install, no stream, no restart, no hub change, nothing fetched.
