---
memory_schema: 1
as_of: 2026-12-04
status: EVIDENCE — session G6, 2026-12-04 19:51Z– (G6-PHONE2_PAUSED_BAR_TASK.md, stage 1). On the handheld screen the menu's paused/resume bar stacks (status; the preview with RESUME PLAYING; SAVE · LOAD · (DISC) · END sharing the width) when its row does not fit; code and tests, 560 tests 0 failures, the onn's seven checks OK. No APK, no adb, no device touched, no hub change. Part 2 (20:07Z): 4253d8da / 405 built arm64-v8a, `be3c7917…`, not installed (the user's, by file). Nothing adopted; nothing committed by G6
---

# G6-PHONE2 — the paused/resume bar on the phone (2026-12-04)

The user's words, with two screenshots of 1a7e7e9f on the phone upright: "Menus look good but resume banner is still off".

## Part 1 — the change (stage 1)

### Preflight

- **Tree:** on main at `894047f2` (G6-PHONE1's part 2), `git status --porcelain` empty
  (`g6_phone2_2026-12-04/git_status_at_start.txt`: empty; `started_at.txt`).
- **Running:** no game, no gradle. Session A's session was open but idle, with no child process (the task: an idle open
  session is not running). 19:51Z, outside 03:45–05:30Z.

### Why: the model's figures before (`model_figures.txt`, `PausedBar.layout(PausedBar.plan(fit, …), w)`)

The bar is one horizontal row (`activity_main.xml`'s `now_playing_bar`, 116 dp):
- start padding 24, a title column (weight 1), the status text 280 dp;
- the preview 184 x 104 with 8-dp margins (RESTART is hidden during a game);
- SAVE / LOAD / (DISC) / END at 104 dp, each after an 8-dp margin; end padding 20.

| Width, buttons | The row (dp from the left edge) | Fits? |
|---|---|---|
| 384, three (today's) | status 24–304, preview 312–496, SAVE 512–616, LOAD 624–728, **END 736–840** | no: the preview is cut at 384 and all three buttons are off the screen, as in the screenshot |
| 384, four (B73's plan) | status 24–184, preview 192–376, SAVE 390–470 … **END 648–728** | no: all four buttons are off |
| **800 (the tablet), three** | the same row: **END 736–840** | **no: the tablet has the same fault upright** (END is 40 dp past its edge; a third of END is off) |
| 800, four (B73's plan) | status 24–184, preview 192–376, SAVE 390–470, LOAD 476–556, DISC 562–642, **END 648–728** | yes: the row stays |

### The change: shared code, handheld only

1. **When it applies:**
   - `PausedBar.stacks(handheld, plan, w, side)` is true only with the handheld choice **and** when
     `PausedBar.layout(plan, w − side)`'s last span ends past `w − side`.
   - `plan` is B73's own plan for that width, so B73's four-button fit is tried first.
   - `w` is the same width B73 uses (`widthPixels / density`); `side` is the root's side padding (G6-PHONE1's insets).
   - The TV's bar, and a handheld bar that fits (the tablet's four-button bar), are today's.
2. **Stacked** (`HandheldPausedStack`, the same views rearranged, nothing duplicated):
   - The bar turns vertical with its height wrapping (today 116 dp). The title column ("NOW PLAYING" and the title)
     comes first, then the status text, both full width; the status may wrap.
   - The preview host (the paused frame, with **RESUME PLAYING** inside it as before) is 4:3, centred, 6 dp below.
     Its width is `min(the bar's inner width, 200)`, so it is **no taller than 150 dp**.
   - **Why 150:** on the phone upright (853 dp), the stack's other rows take about 204 dp (padding 12, title 38,
     status about 90 at six lines, two 6-dp gaps, buttons 52). With 150 dp of preview, the system bars (about 64),
     the top bar (64) and the status line (26) still leave about 345 dp of catalog below: three or more cards.
   - SAVE · LOAD · (DISC) · END move into one new horizontal row, 6 dp below. They share the width with equal weights
     and keep today's 8-dp margins, as PHONE1's top bar does: 4-dp text padding, minimum width 0, one line, each
     button's own 13 sp kept, shrinking (floor 10 sp) only if a font scale demands it.
   - DISC reads B73's "DISC". A GONE DISC (a one-disc session) takes no share.
3. **Kept as they were:**
   - Every button keeps its own click, focus, enabled and visibility rules (the same views): DISC only for a multi-disc
     session, SAVE / LOAD only while paused. RESUME PLAYING keeps its tap.
   - Before stacking, any applied B73 plan is put back; when the row fits again, the stack is undone and B73 runs as
     today.
   - `restorePausedBar()` (the bar hidden, media playback) undoes the stack first. Turning the handheld choice off
     undoes it on the next banner update.
4. **The TV:**
   - `applyHandheldPausedStack()` returns false at once without the handheld choice. It is called at the top of B73's
     `applyPausedBarPlan`, whose body is unchanged.
   - The unstack at the top of `restorePausedBar()` is a no-op unless the stack was made, and it is never made on the
     TV.
   - The layout, B73's `plan()` and `layout()`, and `debug.privyhub.paused_bar_fit` are unchanged.

### The model's figures after (`model_figures.txt`)

| Width, buttons | The stack (dp) |
|---|---|
| 384, three | status 24–364; preview **200 x 150** at 94–294; SAVE 32–137.3, LOAD 145.3–250.7, END 258.7–364 (105.3 each) |
| 384, four | status 24–364; preview 200 x 150 at 94–294; SAVE 32–109, LOAD 117–194, DISC 202–279, END 287–364 (77 each) |
| 800, three | status 24–780; preview 200 x 150 at 302–502; SAVE 32–276, LOAD 284–528, END 536–780 (244 each) |
| 800, four | the row (B73's plan fits): END ends at 728 |

The labels at 13 sp in DejaVu Sans Bold, the widest bold sans face on the hub, plus 2 x 4 dp of padding: SAVE 46.4,
LOAD 48.2, DISC 42.5, END 38.6 dp. All fit in 77 dp, so nothing shrinks on the phone.

Files: `MainActivity.kt` (3 hunks, 46 lines added, 0 removed), `streaming/PausedBar.kt` (49 lines added after
`layout()`, 0 removed), `streaming/HandheldPausedStack.kt` (new), `G6Phone2Test.kt` (new).
Predecessor and after sha256: `predecessor_sha256.txt` and `after_sha256.txt`.
- `MainActivity.kt`: `b275d651…` → `6be0c3e8…`.
- `PausedBar.kt`: `f8f866d6…` → `06bd59bf…`.

### Tests (`tests_jvm.txt`)

- `gradlew --offline --no-daemon :app:testDebugUnitTest`: **BUILD SUCCESSFUL, 560 tests, 0 failures, 0 errors,
  0 skipped**. The run built no APK.
- **New, `G6Phone2Test` (6):**
  - At 384 dp, both rows (3 buttons, and B73's 4) fail to fit, with the buttons starting off the screen, so the stack
    is chosen.
  - Every part of the 384-dp stack lies inside 384 dp (3 and 4 buttons, and with 48 dp of side insets). The preview is
    4:3, 200 x 150, and centred. The buttons are 77 / 105.3 dp.
  - The labels fit the stacked buttons at 13 sp.
  - **800 dp:** three buttons stack (END was at 840) and the stack is on screen; four buttons keep B73's row (END 728),
    on screen.
  - **Without the handheld choice, never a stack:** at 320–1920 dp, with 3 or 4 buttons and the fit on or off. B73's
    plan is unchanged (today's for three buttons; END 880 for four at 960; `TODAY` with the fit off).
  - **The hooks:**
    - The stack is tried only with the handheld choice, and the unstack runs at the top of `restorePausedBar`.
    - RESUME PLAYING is a child of the preview host, and the stack moves only the buttons out of the bar, so it stays
      on the preview.
    - No view is created apart from the button row.
    - The layout's bar is still 116 dp and horizontal, with the 280-dp status and the 184-dp preview.
  - The first run failed one assertion in this new test: its "no new Button" text check matched `SavedButton(`. It now
    uses a word boundary; the code was not changed for it.
- Every earlier test is unchanged and passing, B73's six and G6-PHONE1's six among them.

### Checks

- **The onn unchanged** (`onn_unchanged_checks.txt`, by `onn_checks_phone2.py`, against HEAD): **ALL SEVEN OK.**
  1. The manifest's NativeStreamActivity element `4d36c0bb…` is as pre-G6; the manifest is unchanged.
  2. `NativeStreamActivity` is unchanged, with hook defaults 10 / 10.
  3. `PadSlots.kt` and `PointerGuard.kt` are unchanged since pre-G6.
  4. `MainActivity` changed in 3 hunks with 0 lines removed. The stack is behind `useHandheldGameScreen()`, B73's code
     is unchanged after it, and the earlier G6 statements are still inside the guard.
  5. Nothing under `companion/`, `tools/` or `data/` changed.
  6. **The TV's menu** (PHONE1's check):
     - the layout is unchanged;
     - columns 3 and the guide list 1;
     - the card is 300 dp otherwise;
     - no insets listener in `MainActivity`;
     - `G6Phone1Test.theTvMenuIsUnchanged` passed.
  7. **The paused bar:**
     - the layout's now-playing bar is unchanged;
     - `PausedBar.kt` has no line removed, and everything before `parse()` is as at HEAD (`plan()`, `layout()`, the
       constants);
     - every `B73PausedBarTest` passed;
     - `G6Phone2Test.withoutTheHandheldChoiceTheBarIsTodaysAtEveryWidth` passed.
- **The diff** (`g6_phone2.diff`, this task's four files): `git diff --check` is clean, the new files have no trailing
  whitespace, and `git apply -R --check` is OK.
- **The redaction check** (`redaction_check.txt`, `h2_prep_redact.py --check` per file): all 15 files OK (this folder, the
  record, the patch note, the index, the two new source files).
- **`tools/check_memory_health.py`** (`memory_health.txt`): exit 0. "maintenance_recommended" only because `CURRENT.md`
  is at its SOFT_LIMIT, as before this task (not touched by it). The other files are healthy and the structure checks
  are True.
- The onn keeps its pin. No restart. No adb, no install, no device touched, no stream, nothing fetched.
- **Not done in stage 1:** no APK, and no look on a device. Stage 2 builds arm64-v8a. The user's look at a paused game
  on the phone and on the tablet (three buttons, which now stacks too) is the runtime check.

## Part 2 — the build (stage 2, 2026-12-04 20:07–20:08Z)

### Preflight

- **HEAD** `4253d8da` (main), stage 1's commit, level with `origin/main`. Its four code files equal `after_sha256.txt`
  (`sha256sum -c`: all OK). `git status --porcelain` was empty.
- **The library:** `~/privyhub_toolchains/out/privyoverlay.aar` is `8e45a2be4ff51ee0939652bfb4cae51cb82dd9c9bfa48571771d6e586fb5b1a2`
  = `AAR_PIN`.
- **Running:** no game, no gradle. Two other Claude Code sessions were open but idle (no child process, a few CPU
  ticks in 8 s). 20:07Z, outside 03:45–05:30Z.

### The build

- `bash ./gradlew --offline --no-daemon :app:assembleDebug -Pprivyhub.overlayAar=$HOME/privyhub_toolchains/out/privyoverlay.aar
  -Pprivyhub.abi=arm64-v8a`, in the committed tree, with TMPDIR on the main disk: BUILD SUCCESSFUL in 18 s (38 tasks,
  12 executed). The console and the figures are in `logs/g6_phone2_build_console.txt` and
  `logs/g6_phone2_build_figures.txt` (git-ignored).
- `git status --porcelain` was empty after the build, before this record was edited.

| | |
|---|---|
| Path | `PrivyHub/app/build/g6_phone2_4253d8da/PrivyHub-4253d8da-arm64.apk` (git-ignored) |
| sha256 | `be3c7917a80249ae6300475eec68eabf17ef120e037fa7f39c584842722ba362` |
| Size | **18,501,319 bytes** (G6-PHONE1's `0af1b938…`: 18,494,411) |
| versionName / versionCode | `4253d8da` / `405` (`aapt2 dump badging`; no "+dirty") |
| native-code | `'arm64-v8a'` |
| `lib/` | `lib/arm64-v8a/libgojni.so` 21,981,544 bytes, the only entry |

### Install and the way back

- **Install:** the user's, by file, over the existing app on the phone and the tablet; never uninstall. Not installed
  at this writing; G6 touched no device.
- **The way back:** G6-PHONE1's `0af1b938…` (1a7e7e9f / 403) cannot be reinstalled over 405 from a file (a lower
  versionCode). So the way back is the next build, not a downgrade. On the bar itself, turning the handheld choice off
  puts today's row back on the next banner update (part 1, item 3).
- **Still to do:** the user's look at a paused game is the runtime check:
  - on the phone upright: the status, then the preview with RESUME PLAYING, then SAVE · LOAD · END whole and on screen,
    the catalog still below;
  - on the tablet upright: three buttons now stack too (part 1: END was at 840 dp of 800); a multi-disc game keeps
    B73's four-button row.
  CURRENT.md is not edited; the install is recorded after it happens.
- The onn keeps its pin. No adb, no install, no stream, no restart, no hub change, nothing fetched.
