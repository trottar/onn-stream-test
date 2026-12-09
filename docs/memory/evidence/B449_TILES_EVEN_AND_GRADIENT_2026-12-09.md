---
memory_schema: 1
as_of: 2026-12-09
status: EVIDENCE — queue DS (session B), B449 the tiles line up and B450 the gradient; built in the tree, tested on the JVM, seen on no device; nothing installed; nothing committed
---

# B449 / B450 — the tiles line up; the raised surfaces' gradient (queue DS, 2026-12-09)

1. **B449 built** behind `debug.privyhub.tiles_even` (on unless `0`, only with `debug.privyhub.look` on): every tile of a screen one height, every row one top edge, words from one left inset centred top to bottom, a list's arrow at the right edge.
2. **Why the tile sat low (read from the code, not seen):** the grid aligned its rows on the first line's baseline (GridLayout's default); a name on two lines raised its first baseline, so the tile was pushed down and its row grew. B449 aligns rows at their top.
3. **The words are not changed:** a list's text keeps its "  >"; it is drawn as nothing and the arrow is drawn in its place. A name past two lines is cut at its end; a screen reader still hears the whole text.
4. **B450 built** behind `debug.privyhub.look_gradient` (on unless `0`, only with the look on): tiles, rows, the NOW PLAYING card and its frame, the boxes and the sheet lit from the top left with the queue's three stops; the background's faint lift in the top-left corner.
5. **Flat stays flat:** the outline buttons, the cyan main action and selected fills, the cyan outline, every text. Drawables only, dithered; no view, bitmap or drawing code added per tile.
6. **Left as it was:** Live's channel result lists (one column; rows of up to four lines), said below.
7. **Tests:** 15 new, three forced runs 15/15; the whole JVM suite 927 / 0 (two of DQ's assertions extended for the new pickers).
8. **Not shown:** nothing was seen on a device. The grid as Android lays it out, the gradient's look and any banding are only on the devices. The hub needs nothing.

## B449 — the tiles line up

**Built** (`LookAndroid.tileEven`, `TilesEven.kt`, two calls in `MainActivity`), only with `look` and `tiles_even` on:
- **One height a screen.** Each tile's need is today's height for its kind, or the height of two name lines plus its second line, whichever is more. The line arithmetic is Android's: each line ascent to descent, plus the font's room above the first line and below the last. After the page's loop, every tile gets the screen's tallest need.
  - Today's kinds: a list or item 78 dp, a Resume tile 90, a game with art 118.
  - So a games list that mixes art and no art is 118 throughout. Screens of lists only stay at 78: two lines of 18 sp fit in it.
- **One top a row.** Each tile's row is aligned at its top (`GridLayout.TOP`), where it was on the first baseline.
- **One left inset.** Every tile is from the left and centred top to bottom (`START | CENTER_VERTICAL`). A list's tile was centred before. The padding is today's 18 dp on both sides.
  - The one exception is a game with art: its words start after the art, as today.
- **Two lines, then the cut.** The name breaks at words (simple breaking, no hyphens), so a count such as "(61)" wraps whole with the name. The name is cut with an ellipsis only past two lines, and only at its end.
  - The cut is measured once, with the tile's own width and the semibold face.
  - For a game with art, room for the widest art (72 dp + 12) is kept before the art arrives.
  - The view's own end ellipsis stays on as a fallback.
- **The second line (Resume …, Recently failed).** It stays under the name in the same height: two name lines plus the second line. Neither is cut to nothing:
  - the name is cut to two lines first;
  - the second line always has its own line (the view's lines = 2 + 1);
  - the tile is as tall as the three lines need.
- **The arrow.** It is drawn at the tile's right edge (a 16 dp chevron in the secondary text colour, `look_tile_arrow`), centred top to bottom, and only on a tile that opens a list: a category whose text ends in "  >".
  - **How:** the text is not touched. The tile's text stays "<name>  >".
  - A display-only transformation draws the "  >" as nothing (a zero-width span), and the chevron is the tile's right-hand compound drawable.
  - A list's capitals are made in that transformation with the tile's locale, as the build's capitals were, so the letters are the same. (The build's own capitals method is understood to drop styling before Android 9; making them here keeps the semibold face on every version. Not checked on a device.)
- **What a screen reader hears.** The text is unchanged, and the shown letters are the same characters the build's capitals gave, "  >" included. So whichever of the two a version hands to the reader, it is today's. (Which one each Android version hands over is from memory of the platform, not checked; TalkBack's speech is only on the devices.)
  - Only a name that had to be cut gets a description: the whole words it had, so it is heard whole as before.
- **The highlight.** The focused tile's outline and 1.04 growth (B443) stay. By arithmetic the growth stays inside the 6 dp margins, across (a TV tile grows ~5 dp a side) and down (118 dp grows ~2.4 dp a side).
- **The TV's margins (B443)** are untouched: the same widths, the same 48/27 dp padding.
- **Scrolling is left as it was.** By arithmetic (not seen), a TV screen of more than four rows of 78 dp has its fifth row cut by the lower edge, and it scrolls as today.

**Screens that draw tiles:**

| Screen | B449 |
|---|---|
| The top screen's sources | lined up |
| Games and every list under it (systems, Continue playing, Favorites, Saved states, …) | lined up |
| VOD and every list under it | lined up |
| Live's category tiles | lined up |
| Live's channel result lists | **left as it was:** one column of channel rows of up to four lines (channel and programmes) under group headings 58 dp tall. Rows cannot be out of line with each other, and the two-line rule would cut the programme lines. Back to the chat if these rows should follow too. |
| Camera's lists | lined up |
| Continue Watching (Resume line) | lined up (three lines' height where the need is above 90 dp) |
| The guide's categories outside a result list | lined up |
| Every class (TV 3 columns, tablet 2, phone 1) | lined up; the column counts are untouched |

**Not shown:**
- the grid as Android lays it out on any device;
- the Inter metrics' real heights;
- the arrow's look;
- whether the TV's fifth row is cut where the arithmetic says.

## B450 — the gradient

**Built**, only with `look` and `look_gradient` on. Each surface is an XML `GradientDrawable`: linear, angle 315 (the top-left corner to the bottom-right corner), three stops, `android:dither="true"`.

| Surface | B450 |
|---|---|
| Tiles and cards at rest | gradient `#30303B` → `#1D1D24` → `#131318` (`look_tile_background_g`) |
| Tiles focused and pressed | gradient `#3B3B48` → `#26262E` → `#1A1A20`, with the cyan outline and growth as before |
| A tile selected (the active source) | **flat** cyan fill with near-black words: a cyan fill stays flat |
| The row of another device's game or movie | as the tile (`look_row_background_g`) |
| The NOW PLAYING card | gradient (`look_card_background_g`) |
| Its picture frame where no picture is drawn | gradient (`look_frame_background_g`) on the frame and the game picture's frame. A movie's own picture keeps its black around it: it is the picture. |
| The placeholder behind a tile's art | **there is none:** the art is drawn on the tile, which is the gradient |
| The boxes | gradient window (`look_dialog_window_g`, through a theme `Theme.PrivyHub.Look.Gradient`) |
| The handhelds' sheet | its surface gradient, its own 28 dp top corners (`look_sheet_background_g`); its buttons as before |
| The background | `#0B0B0F` with one radial lift from `#16161D` at the top-left corner (`look_screen_lift`), gone by ~60 % across |
| The outline buttons, the cyan main action, the cyan outline, every text | flat, as the queue says |
| The movie's full screen | flat: the lift is taken off while it is up, back after |
| The game's screens (playing, between-screens) | untouched: their own activity takes no look theme |

**How the lift is drawn.** It is the root's background, so it shows behind everything on the menu's screens. The top row's flat fill is removed so the corner shows. A radial gradient's size is a fraction of the shorter side, so:
- upright, the radius is 60 % (of the width);
- lying, `drawable-land`, it is 107 % (of the height): on a 16:9 screen that is 60 % of the width.

**Smooth, not banded.** `android:dither="true"` is set on every gradient shape. `GradientDrawable` reads it on every Android version the app runs on (7.0, API 24, and later) and passes it to its paint. Whether the device's GPU pipeline honours it is the device's. **Banding can only be judged on the devices.**

**Cost.** Nine XML drawables, one theme and seven colours: no drawing code, no view, no bitmap.
- Each tile's selector inflates its gradient states as it inflated its flat ones.
- A gradient's shader is made when its size changes, not per frame.
- The arrow is one small vector per list tile.

**Contrast (section 6), computed in the tests from the stops:**
- **Main text:** 8.84 at its worst (the focused lightest corner), 14.04 at its best.
- **Secondary text:** 5.16 / 5.76 on the lightest corners, 7.18 on the darkest.
- **Cyan words:** 7.83 or better.
- **The cyan focus outline:** 7.83 or better.
- **The buttons' outline `#7A7A85`:**
  - 3.07 on a box's lightest corner;
  - 4.24 on the lift;
  - 4.63 on the background.
- **Found, not gated (the queue names main and secondary):** the warning red `#FF5252` is 4.08 on a box's lightest corner and 3.45 on a focused tile's.
  - The look draws no red text on a tile.
  - The only place it can meet a gradient is a Material error text inside a box, if one is ever shown in its top-left corner.

**Not shown:** the gradient's look, banding, the sheet's corners against Material's own, and the lift's reach. All only on the devices.

## The files by name

New:
- `PrivyHub/app/src/main/java/streaming/TilesEven.kt`
- `PrivyHub/app/src/main/java/streaming/LookGradient.kt`
- `PrivyHub/app/src/main/res/drawable/look_tile_background_g.xml`
- `PrivyHub/app/src/main/res/drawable/look_row_background_g.xml`
- `PrivyHub/app/src/main/res/drawable/look_card_background_g.xml`
- `PrivyHub/app/src/main/res/drawable/look_dialog_window_g.xml`
- `PrivyHub/app/src/main/res/drawable/look_sheet_background_g.xml`
- `PrivyHub/app/src/main/res/drawable/look_frame_background_g.xml`
- `PrivyHub/app/src/main/res/drawable/look_screen_lift.xml`
- `PrivyHub/app/src/main/res/drawable-land/look_screen_lift.xml`
- `PrivyHub/app/src/main/res/drawable/look_tile_arrow.xml`
- `PrivyHub/app/src/test/java/streaming/B449B450TilesGradientTest.kt`

Changed:
- `PrivyHub/app/src/main/java/MainActivity.kt`:
  - `lookTileEven` and `lookTilesEvenRows` (new);
  - one call in `createSourceButton`;
  - one call in `renderCurrentPage`;
  - `lookInstall`'s background, card and frame lines;
  - one call in `setFullscreenMode`;
  - one call in `lookRowMenuShow`.
- `PrivyHub/app/src/main/java/streaming/LookAndroid.kt`: the two flags, the pickers, the lift, frame and sheet, and the tile's drawing.
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt`: two properties listed.
- `PrivyHub/app/src/main/res/values/look_colors.xml`: seven colours.
- `PrivyHub/app/src/main/res/values/look_themes.xml`: the gradient theme and its box overlay.
- `PrivyHub/app/src/test/java/streaming/B439B447LookTest.kt`: two assertions extended for the new pickers and the one added line.

Also: `docs/brand/design/privyhub-look-gradient.png` (the user's, the direction; looked at first) and `docs/memory/handoffs/QUEUE_2026-12-09DS.md`.

## What the device builds must contain

One build for all three devices, from this tree once committed:
- the two new Kotlin files;
- the nine drawables (`drawable-land` included);
- the colours and theme;
- `BuildIdentity.DEBUG_PROPERTIES` with `debug.privyhub.tiles_even` and `debug.privyhub.look_gradient`.

Both items are on by default and draw only while `debug.privyhub.look` is on. Nothing is needed from the hub (no line, no restart; it stays on 37 lines).

## How each is turned off on a device

From the hub over adb (not at the TV): `setprop debug.privyhub.tiles_even 0` or `setprop debug.privyhub.look_gradient 0`, then restart the app. Each is read once a process.
- `tiles_even 0` = the tiles as build 307ff5b8.
- `look_gradient 0` = the flat surfaces as 307ff5b8.
- `look 0` = neither, and the whole look off as before.

## What to look at first

1. Games on the TV box: "CONTINUE PLAYING (61)" on two lines, level with its neighbours, every tile the same height.
2. The arrows: at each list tile's right edge, none on "Game Session" or "Search Games"; every name starts at the same left edge.
3. Any tile and the boxes: a soft light from the top left. Look for bands across a wide tile or box on the TV panel.
4. The top-left corner of the menu: a faint lift, gone before the middle; none behind a movie in full screen.
5. A long name (a movie or a Resume tile): two lines then "…", the Resume line still under it.

## Tests

`B449B450TilesGradientTest`, 15 JVM tests (no device, no emulator):

**B449:**
- one height a screen and one top a row: the arithmetic, the top alignment and the rows' call after the loop;
- the long name on two lines, whole, its count with it;
- a longer one cut at its end only, never to nothing;
- one left inset;
- the arrow only on a list's tile, in the secondary colour;
- the text never set, so what is heard is today's;
- the order and count of tiles: `renderCurrentPage` is 307ff5b8's but for the one call;
- the growth inside the margins;
- `tiles_even 0` = 307ff5b8's `createSourceButton` but for the one call that returns at once.

**Both:** `look 0` draws neither; both properties are listed.

**B450:**
- main, secondary and cyan text ≥ 4.5 against both ends of every gradient and the lift;
- the focus and button outlines ≥ 3 against the lightest stop they can sit on;
- no white on cyan, the cyan fills flat;
- the stops and the dither in every file;
- `look_gradient 0` = 307ff5b8's `lookInstall`, `setFullscreenMode` and `lookRowMenuShow` but for the added calls, and every picker's 0 branch;
- the two items independent: neither reads the other's flag;
- drawables only.

**Runs:**
- Three forced runs (`--rerun`): 15/15, 15/15, 15/15 (03:14:41Z, 03:14:43Z, 03:14:44Z).
- **The whole JVM suite:**
  - First run 925 passed, 2 failed: DQ's look test pinned the exact theme and tile-picker lines and `renderCurrentPage`.
  - Those two assertions were extended to the new lines; the look-off branch is still checked.
  - Then, once, forced: **927 tests, 0 failures, 0 errors** (116 classes, 03:15:05Z).
- Old suites outside the JVM: none loads a changed file (no hub file changed).

**What the tests cannot show:** Android's real layout, the real line heights and line breaks, the gradient and banding, and TalkBack's speech.

## The checks

**At the start (read line 03:03:28Z):**
- `git status --short` showed only the two prompt files and the user's new picture;
- HEAD was `ee8da043` ("The look and the named row on the TV box: …").

**The companion, at the start and at 03:15:13Z:**
- 37 `PRIVYHUB_` lines;
- the same process since 00:12:15Z (19:12:15 Eastern), 0 restarts, one companion;
- no drop-in newer than queue DQ's file.

The session-review timer, the self-heal timer and `link-watch.service` were active as expected and were left alone.

**Not done:**
- no hub file changed;
- no config, flag, drop-in or unit of the live hub touched;
- no adb, no device APK, nothing installed on a device, the emulator not started;
- nothing downloaded;
- no sudo, no nft; the Opal untouched;
- no pairing made or removed; no second companion;
- nothing reverted, stashed, reset, checked out or committed;
- the other chat's app work left as it is.

**Left outside the tree:** `~/b449_runs/` (Gradle's temporary folder and the console outputs).

## Redact check

These files were searched for addresses, MACs, SSIDs, serials, pad ids, tokens, paths outside the repo, device names and sign-in links:
- this record;
- the new tests;
- the new code and resources;
- the status line;
- the issues line;
- the done file.

None was found (see `logs/b449_git_status.txt`). Devices are named by class. The test names are made up. The one tile name quoted, "CONTINUE PLAYING (61)", is a list's heading, not a title.
