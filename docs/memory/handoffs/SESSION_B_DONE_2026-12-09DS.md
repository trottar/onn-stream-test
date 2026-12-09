# SESSION B — done, 2026-12-09 DS (QUEUE_2026-12-09DS: B449 the tiles line up, B450 the gradient)

**Read line:** 03:03:28Z (12-09). **Closed about 03:18Z**, well inside the 60 minutes. Both marks were met: B449 at about minute 10, B450 at about minute 12; the tests and the suite were done by minute 12. The closed time, 16:30-16:45Z, was not near.

**Record:** `evidence/B449_TILES_EVEN_AND_GRADIENT_2026-12-09.md`. It holds:
- the eight lines;
- per item, what is built, behind what, and what is not shown;
- every screen and every surface;
- the files by name;
- what the device builds must contain;
- how each is turned off;
- what to look at first;
- the tests and the redact check.

## The eight lines (short)

1. **B449**, behind `debug.privyhub.tiles_even` (with the look): every tile of a screen one height, every row one top, one left inset, a list's arrow at the right edge.
2. **Why the tile sat low (from the code):** the rows were aligned on the first line's baseline, so a two-line name pushed its tile down. Now the rows are aligned at their top.
3. **The words are not changed:** the "  >" stays in the text, drawn as nothing, with the arrow in its place. A name past two lines is cut at its end and is still heard whole.
4. **B450**, behind `debug.privyhub.look_gradient` (with the look): the queue's stops on the tiles, the rows, the card and its frame, the boxes and the sheet; the background's lift.
5. **Flat stays flat:** the outline buttons, the cyan fills and outline, every text. Drawables only, dithered.
6. **Left as it was:** Live's channel result lists (one column, rows of up to four lines).
7. **Tests:** 15 new, three forced runs 15/15; the whole suite 927 / 0.
8. **Not shown:** nothing was seen on a device. The hub needs nothing.

## What is not done

- **B449:**
  - nothing seen on a device: the grid's real layout, the real line heights in Inter, the arrow;
  - Live's channel result lists not lined up (said why; back to the chat);
  - a game with art keeps its words after the art, not at the common inset;
  - TalkBack's speech not heard.
- **B450:**
  - nothing seen on a device: the gradient, banding (only the panels can judge it), the sheet's corners, the lift's reach;
  - the warning red is under 4.5:1 on the lightest corners (4.08 a box, 3.45 a focused tile); the look draws no red there, and it is not a gate of this queue.

## This queue's files

- `docs/memory/handoffs/QUEUE_2026-12-09DS.md`
- `docs/memory/evidence/B449_TILES_EVEN_AND_GRADIENT_2026-12-09.md`
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-09DS.md`
- `docs/memory/handoffs/SESSION_B_STATUS.txt` (one line appended)
- `docs/KNOWN_ISSUES.md` (one line inserted)
- `docs/brand/design/privyhub-look-gradient.png` (the user's picture)
- `logs/b449_git_status.txt` (ignored by git)
- `PrivyHub/app/src/main/java/streaming/TilesEven.kt` (new)
- `PrivyHub/app/src/main/java/streaming/LookGradient.kt` (new)
- `PrivyHub/app/src/main/res/drawable/look_tile_background_g.xml` (new)
- `PrivyHub/app/src/main/res/drawable/look_row_background_g.xml` (new)
- `PrivyHub/app/src/main/res/drawable/look_card_background_g.xml` (new)
- `PrivyHub/app/src/main/res/drawable/look_dialog_window_g.xml` (new)
- `PrivyHub/app/src/main/res/drawable/look_sheet_background_g.xml` (new)
- `PrivyHub/app/src/main/res/drawable/look_frame_background_g.xml` (new)
- `PrivyHub/app/src/main/res/drawable/look_screen_lift.xml` (new)
- `PrivyHub/app/src/main/res/drawable-land/look_screen_lift.xml` (new)
- `PrivyHub/app/src/main/res/drawable/look_tile_arrow.xml` (new)
- `PrivyHub/app/src/test/java/streaming/B449B450TilesGradientTest.kt` (new)
- `PrivyHub/app/src/main/java/MainActivity.kt`
- `PrivyHub/app/src/main/java/streaming/LookAndroid.kt`
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt`
- `PrivyHub/app/src/main/res/values/look_colors.xml`
- `PrivyHub/app/src/main/res/values/look_themes.xml`
- `PrivyHub/app/src/test/java/streaming/B439B447LookTest.kt`
