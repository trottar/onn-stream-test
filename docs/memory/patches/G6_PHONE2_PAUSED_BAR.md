---
memory_schema: 1
as_of: 2026-12-04
baseline_commit: 894047f2
---

# G6-PHONE2 — the paused/resume bar stacks on the handheld screen when its row does not fit (client source)

**Result:** `evidence/G6_PHONE2_PAUSED_BAR_2026-12-04.md`. Stage 1: code and tests only, no APK (stage 2 builds it).

- **Files:**
  - `streaming/PausedBar.kt`: added after `layout()`:
    - `rowFits`, and `stacks` (handheld and the row, B73's plan included, ending past the width less the side insets);
    - `stack(...)` (the status full width; the preview 4:3, centred, at most 150 dp tall; the buttons sharing the width
      after today's 8-dp margins);
    - `STACK_PREVIEW_MAX_HEIGHT_DP` 150, `STACK_GAP_DP` 6.

    Nothing before is changed.
  - `streaming/HandheldPausedStack.kt` (new): rearranges the same views (the bar vertical; the title, the status, the
    preview with RESUME PLAYING; the four buttons moved into one row with equal weights and compact text). It keeps
    every view's own values and places, and puts them back.
  - `MainActivity.kt`: three additions and no line removed:
    - `applyHandheldPausedStack()`, which returns false at once without the handheld choice;
    - its call at the top of B73's `applyPausedBarPlan`;
    - an unstack at the top of `restorePausedBar()`.
  - `G6Phone2Test.kt` (new, 6 tests).
- **Found:** the tablet's three-button bar was off too (END ends at 840 dp on 800); it stacks now. Its four-button bar
  (B73's plan, END 728) stays a row.
- **Not changed:**
  - the layout `activity_main.xml`, and B73's `plan()` / `layout()` / `debug.privyhub.paused_bar_fit`;
  - `NativeStreamActivity.kt`, `HandheldStreamActivity.kt`, the manifest, `PadSlots.kt`, `PointerGuard.kt`;
  - `companion/`, `tools/`, `data/`, the pins.

  No restart.
- **Diff:** `evidence/g6_phone2_2026-12-04/g6_phone2.diff` (predecessor / after sha256 beside it).
- **APK:** none in stage 1. The onn keeps its pin.
- **Rollback:** `git apply -R docs/memory/evidence/g6_phone2_2026-12-04/g6_phone2.diff` (checked with `--check`), or
  revert the commit.
