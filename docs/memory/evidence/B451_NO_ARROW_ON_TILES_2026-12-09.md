---
memory_schema: 1
as_of: 2026-12-09
status: EVIDENCE — queue DT (session B), B451 no arrow and no " >" on any tile; built in the tree, tested on the JVM, seen on no device; nothing installed; nothing committed
---

# B451 — no arrow and no " >" on any tile (queue DT, 2026-12-09)

1. **Built** behind `debug.privyhub.tiles_plain` (on unless `0`; only with `look` and `tiles_even` on): no tile draws the arrow, list or item; the "  >" stays drawn as nothing, as queue DS left it, and is now drawn as nothing on Live's channel lists too.
2. **The width goes back to the name:** with no drawable at the right, the name is measured and drawn on the tile's whole width inside its insets.
3. **Unchanged:** the tile's text, what a screen reader hears, the tiles' order and count, the title's " > ", the even rows, the two-line cut and the gradient.
4. **Code:** the arrow's branch in `LookAndroid.tileEven`, plus one call for Live's channel lists. `tiles_plain 0` = queue DS's tiles.
5. **Tests:** 9 new, three forced runs 9/9; the whole JVM suite 936 / 0.
6. **Not shown:** nothing was seen on a device. The hub needs nothing.

## What is built, behind what

**Queue DS's way, followed.** Queue DS kept the "  >" in each list tile's text, so what code and a screen reader read did not change. It drew those letters as nothing (a zero-width span) and drew a chevron as the tile's right-hand drawable.

B451 keeps the text and the invisible span exactly as they are and stops drawing the chevron. `TilesPlain.arrowDrawn(plain, opensList)` is `opensList && !plain`:
- with the item on, no tile, list or item, gets the arrow;
- with it `0`, the branch is queue DS's.

**The name's width.** Queue DS's transformation measures the name on the width less the insets and less whatever stands at the right (`compoundPaddingRight - paddingRight`). With no arrow, that is nothing, so the arrow's 16 dp plus 12 dp of padding go back to the name. A name that was on two lines only for that room fits on one. This is read from the code; the real line breaks are only on the devices.

**Where it applies:** every screen whose tiles queue DS lines up, on every class, because the tile code has no class branch:
- the top screen's sources;
- Games and the lists under it;
- VOD and the lists under it;
- Live's category tiles;
- Camera's lists;
- Continue Watching;
- the guide's categories outside a result list.

**Live's channel result lists.** Queue DS left these as they were, so their list tiles (the group headings) still showed 307ff5b8's " >". With the item on, those tiles now draw their name without the " >" (`LookAndroid.tilePlainLeftAsWas`, one call at the top of `MainActivity.lookTileEven`).
- It uses the same zero-width span, with every letter kept and the builder's capitals.
- Nothing else on that page changes: its heights, centring, line counts and padding are 307ff5b8's.
- The centred name moves by the width of the hidden "  >"; this is read from the code, not seen.

**Not touched:** the screen title's " > " ("PrivyHub > Games", `buildBreadcrumb`), every button's words, every row, menu and box. `MainActivity.kt` is byte for byte queue DS's but for the one call.

**Turned off and on:**
- `debug.privyhub.tiles_plain` is read once a process, as `TilesPlain.active(tilesEven, …)`.
- `tiles_even 0` or `look 0` makes it false, and the tile's drawing returns before the arrow's branch.
- **On a device:** from the hub over adb (not at the TV), `setprop debug.privyhub.tiles_plain 0`, then restart the app. That gives queue DS's arrows back.

## What is not shown

Nothing was seen on a device:
- the tiles without the arrow;
- a name going back to one line;
- Live's group headings without the " >";
- the right-hand space now empty.

The JVM tests show:
- the one branch;
- the drawn words;
- the measured width's expression;
- that the rest is queue DS's line for line.

## The files by name

New:
- `PrivyHub/app/src/main/java/streaming/TilesPlain.kt`
- `PrivyHub/app/src/test/java/streaming/B451NoArrowOnTilesTest.kt`
- `docs/memory/handoffs/QUEUE_2026-12-09DT.md`

Changed:
- `PrivyHub/app/src/main/java/streaming/LookAndroid.kt`: `tilesPlain`, the arrow's branch in `tileEven`, and `ArrowUnseen` / `tilePlainLeftAsWas` for Live's channel lists.
- `PrivyHub/app/src/main/java/MainActivity.kt`: one call in `lookTileEven`.
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt`: `debug.privyhub.tiles_plain` listed.
- `PrivyHub/app/src/test/java/streaming/B449B450TilesGradientTest.kt`: queue DS's one assertion on the arrow's `if` line, extended to the wrapped line. With `tiles_plain 0` it is the same test.

`res/drawable/look_tile_arrow.xml` stays: it is used when `tiles_plain` is `0`.

## What the device builds must contain

One build for all three devices, from this tree once committed:
- `TilesPlain.kt`;
- the changed `LookAndroid.kt` and `MainActivity.kt`;
- `BuildIdentity.DEBUG_PROPERTIES` with `debug.privyhub.tiles_plain`;
- on top of queue DS's build.

The item is on by default and draws only while `look` and `tiles_even` are on. The hub needs nothing: no line, no restart, 37 lines.

## Tests

`B451NoArrowOnTilesTest`, 9 JVM tests:
- no tile draws the arrow, list or item (the only drawable set in the tile's drawing is behind the item's test);
- no tile's drawn name ends in ">" (the "  >" is shown only under the zero-width span);
- the same drawing on every class (no class branch);
- the name's width is the tile's less its insets, with nothing at the right;
- what a screen reader hears is today's (the text never set; queue DS's transformation unchanged);
- the order and count of tiles and the title's " > " are queue DS's (`MainActivity.kt` identical to 7ea48846 but for the one call);
- `tiles_plain 0` = queue DS's `tileEven`, and `LookAndroid.kt` is DS's but for the item's declaration, its branch and its Live block, which returns at once with the item `0`;
- Live's channel lists: their list tiles' "  >" drawn as nothing; no height, gravity, lines, padding, drawable, text or description set there;
- `tiles_even 0` or `look 0`: no change from this item; the property is listed.

**Runs:**
- A first count of 8 tests and a suite of 935 / 0 was redone after the Live fix:
  - three forced runs (`--rerun`): 9/9, 9/9, 9/9 (03:22:35Z, 03:22:37Z, 03:22:38Z);
  - the whole JVM suite once, forced: **936 tests, 0 failures, 0 errors** (117 classes, 03:22:59Z).
- Old suites outside the JVM: none loads a changed file.

## The checks

**At the start (read line 03:19:24Z):**
- `git status --short` was empty;
- HEAD was `7ea48846` ("Queue DS: …").

**The companion, at the start and at 03:23Z:**
- 37 `PRIVYHUB_` lines;
- the same process since 00:12:15Z, 0 restarts, one companion;
- no drop-in newer than queue DQ's file.

The session-review timer, the self-heal timer and `link-watch.service` were active and were left alone.

**Not done:**
- no hub file changed;
- no config, flag, drop-in or unit touched;
- no adb, no APK, nothing installed, the emulator not started;
- nothing downloaded;
- no sudo, no nft; the Opal untouched;
- no pairing made or removed; no second companion;
- nothing reverted, stashed, reset, checked out or committed.

## Redact check

These files were searched for addresses, MACs, SSIDs, serials, pad ids, tokens, paths outside the repo, device names and sign-in links:
- this record;
- the new code and test;
- the status line;
- the issues line;
- the done file.

None was found (`logs/b451_git_status.txt`). Devices are named by class. The test names are made up.
