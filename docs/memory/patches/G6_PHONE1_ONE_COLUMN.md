---
memory_schema: 1
as_of: 2026-12-04
baseline_commit: 07dffc59
---

# G6-PHONE1 — the phone's upright menu: one column, the top bar fitting, clear of the system bars (client source)

**Result:** `evidence/G6_PHONE1_ONE_COLUMN_2026-12-04.md`. Stage 1: code and tests only, no APK (stage 2 builds it).

- **Files:**
  - `streaming/HandheldInput.kt` (`HandheldGeometry`): `catalogColumns` gives **1** below `CATALOG_TWO_COLUMN_DP` = 648
    (handheld + touchscreen), 2 below 960 as before, else 3. New: `catalogCardWidthDp`, `compactTopBar`,
    `topBarButtonWidthDp` / `topBarTextRoomDp` and their constants, `menuTakesSystemBarInsets`.
  - `streaming/HandheldMenuFit.kt` (new): the menu's root takes the system bars' insets (and a cutout's) as padding.
    The top bar's four buttons get equal weights with the same gaps and 4 dp text padding. Their text stays on one
    line and shrinks from its own size only as needed (auto-size, floor 10 sp). The title is hidden. Every view's own
    values are kept and put back when the handheld choice is turned off.
  - `MainActivity.kt`: three additions and no line removed:
    - `applyHandheldMenuFit()`, which returns at once without the handheld choice;
    - its call at the top of `renderCurrentPage()`;
    - in `createSourceButton`, one-column cards on the handheld screen get the width less the list's padding and
      margins.
  - `G6Phone1Test.kt` (new, 6 tests).
- **Not changed:**
  - the layout `activity_main.xml` (the TV's top bar, 3 columns, 300 dp cards);
  - `NativeStreamActivity.kt`, `HandheldStreamActivity.kt`, the manifest, `PadSlots.kt`, `PointerGuard.kt`;
  - `companion/`, `tools/`, `data/`, the pins.

  No restart.
- **Diff:** `evidence/g6_phone1_2026-12-04/g6_phone1.diff` (predecessor / after sha256 beside it).
- **APK:** none in stage 1. The onn keeps its pin.
- **Rollback:** `git apply -R docs/memory/evidence/g6_phone1_2026-12-04/g6_phone1.diff` (checked with `--check`), or
  revert the commit.
