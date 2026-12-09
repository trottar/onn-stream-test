---
memory_schema: 1
as_of: 2026-12-09
status: EVIDENCE — queue DR (session B), B448 the row names the game or the movie. Built in the tree for no device; nothing adopted, installed or committed; the hub untouched (no hub file changed, no hub line needed)
---

# B448 — the row names the thing (queue DR, 2026-12-09)

1. **Built, the first way (the app alone):** the row of another device's game or movie reads "[GAME] <the game's name> · on <device>" / "[MOVIE] <the movie's name> · on <device>", SWITCH HERE at the right; no new call, no hub change.
2. **Where the names come from:** the game's, the `game.title` of the status answer the app already reads at every poll (the field the playing device's NOW PLAYING card shows). A movie's, the app's own catalog (`/sources`, loaded at its top screen) matched to the hub's 12-letter hash of the movie's path, which the poll already carries.
3. **The menu's title:** two lines, the small "THE GAME ON <DEVICE>" / "THE MOVIE ON <DEVICE>" and the name under it (two lines at most, then an ellipsis), with the look on and at `0`.
4. **Behind one new property, `debug.privyhub.row_name`, on unless `0`** (in `BuildIdentity.DEBUG_PROPERTIES`). With `0` no name is read and the row and the title are queue DQ's.
5. **A name not known** (catalog not loaded, not in it, empty, "null"): today's words exactly. When it arrives, only the row's words change in place: the same view, the focus where it was.
6. **Long names:** one line; only the name is shortened, at its end; below 12 letters beside SWITCH HERE, SWITCH HERE goes under. A screen reader hears "Game, <name>, playing on <device>, switch here".
7. **Tests:** JVM 14 new, three forced runs 14/14; the whole JVM suite 912 / 0 (one line of DQ's look test extended, below). No hub suite loads a changed file.
8. **Not shown:** nothing was seen on a device. **The hub needs nothing:** no line, no restart; the device builds need this tree.

## Which way, and why

**The first way: the app alone.** What I read first:

- **The game.** The hub's games status (`emulator_manager.status()`) answers every caller with `game: {id, title, system}`. The app already reads that answer at every poll (`castReadOffer`, from the card's read and the owner read). The playing device's NOW PLAYING card draws `gameSessionTitle` from the same `game.title`. So the game's name is in hand with no new call; the row takes it from the same read.
- **A movie.** The hub's poll names each other device's movie as `movie`: the beat's 12-letter hash of the movie's path (`MovieReport.movieHash`). The app's own catalog, the `/sources` answer its top screen already loads, holds every movie: the hub expands each movie folder into `source` nodes with `playback.type = "vod"`, `playback.path` and the list's name. `MovieMove.playOnHash("vod", path)` already turns a catalog path into the same hash. So the name is the list's name for the hash, with no new call.
- **When the name arrives:** if the catalog is not loaded when the row is first drawn, the row draws today's words. At the next redraw after the catalog arrives (the poll redraws the rows), the name is used. A row's identity is its kind and holder (`RowsHold.identity`), so the plan is a retext in place, never a remove and add.

**The second way (a hub line) was not taken,** because the first is enough.

## What is built, behind what

| Part | Built | Behind |
|---|---|---|
| The names | `RowName.gameName` (the status's `game.title`, JSON null or absent = ""); `RowName.movieIndex` (catalog path -> hash -> name, made again only when the catalog is a new list); `RowName.movieName`; `RowName.clean` (blank, "null", line breaks: not known) | `row_name` (0: none read, the index not made) |
| The row's words | `PlayingLines.Line` gains `thing` (default ""; "" = today's text and key exactly). Known: "<name> · on <device>" (+ " · SWITCH HERE"). `LookAndroid.rowTextNamed` draws it: the look on, the label, the name semibold, the device part, SWITCH HERE in cyan; the look at `0`, the same words with no label in the old drawing | `row_name`; the look as it is |
| One line | `RowName.fit` / `RowName.shorten`: only the name is measured down, cut at its end with "…"; the label, " · on <device>" and SWITCH HERE are measured whole; when fewer than 12 letters of the name (or the whole name, if shorter) fit beside SWITCH HERE, SWITCH HERE goes under and the name is fitted to line one. No room for one letter: today's words. On the TV the room is the row's width inside the look's margins (`lookRowWidthPx`) | `row_name` |
| Heard | the row's `contentDescription` = "Game, <name>, playing on <device>, switch here" (a movie: "Movie, …"; no Switch here: without ", switch here"); taken away when the name goes | `row_name` |
| The menu's title | `RowName.titleLines`: the small line `RowMenu.title(line).uppercase()` and the name. The look's box: two views in place of the one. The old box (look `0`): `setCustomTitle` with the same two lines; no name: `setTitle` as today | `row_name` |

Unchanged: every request the app sends; the rows' identities, order and focus rules; the menu's buttons, their order and actions; `RowMenu.stillThere` (an open menu stays open when the name arrives); the label's words (GAME / MOVIE).

## What is not shown

- **Nothing was seen on a device:** no APK, no emulator, no adb. The row's words and how they fit, the title's two lines, the sheet and the TV box are for the user on the devices.
- **The measure is the device's.** The tests check the fitting with a made-up width per letter. The narrowest phone's real fit, in Inter semibold, is not shown.
- **A moved movie's card.** The row uses the catalog's name for the movie. That this is the same word the receiving device's own NOW PLAYING card shows after a Move to or a Switch here is not checked; a started-from-the-list movie's card uses the same `node.name`.
- **A movie outside the catalog** (a file not under a movie folder the hub lists) has no name: today's words.
- **The cost of the index.** It is one SHA-256 per catalog movie, once per catalog load, on the main thread at the first redraw after it. Its time on the TV box is not measured.
- **The menu does not update while open.** If the name arrives while the row's menu is open, the title keeps the words it opened with until it is opened again.

## The files by name

- New: `PrivyHub/app/src/main/java/streaming/RowName.kt`, `PrivyHub/app/src/test/java/streaming/B448RowNameTest.kt`.
- Changed:
  - `PrivyHub/app/src/main/java/MainActivity.kt`: the game's name in `castReadOffer`; `playingLinesRedraw` passes the names; `playingLinesRowWords` / `playingLinesRowPress`; the B448 block with `rowNameMovies` and `rowNameTitleView`; the title in `lookRowMenuShow` and `rowMenuShow`.
  - `PrivyHub/app/src/main/java/streaming/PlayingLines.kt`: `Line.thing`; `lines(…, gameThing, movieThing)` with defaults.
  - `PrivyHub/app/src/main/java/streaming/LookAndroid.kt`: `rowTextNamed`.
  - `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt`: the property listed.
  - `PrivyHub/app/src/test/java/streaming/B439B447LookTest.kt`: one assertion extended. It still takes DQ's added line out of `rowMenuShow` and compares it to c3e5324f's; it now also takes out B448's two lines (the `named` value and the custom title), so the old menu is still proven c3e5324f's byte for byte apart from them.
- Paperwork: `docs/memory/handoffs/QUEUE_2026-12-09DR.md` (the queue, saved unchanged); this record; `docs/KNOWN_ISSUES.md` (one line inserted); `logs/b448_git_status.txt`; `docs/memory/handoffs/SESSION_B_STATUS.txt` (one line appended); `docs/memory/handoffs/SESSION_B_DONE_2026-12-09DR.md`.
- No hub file changed.

## What the device builds must contain

**One build for all three devices,** from this tree (queue DQ's commit plus this queue's files): `RowName.kt` and the four changed app files above. Nothing else is new. The property is unset on every device, which is on. To see queue DQ's row and title on a device, set `debug.privyhub.row_name` to `0` (by whoever sets the device's properties).

## Whether the hub needs anything

**No.** No new hub line, no drop-in, no restart. It reads what it already sends: the games status's `game.title`, the poll's `movies[].movie` and `/sources`. The live hub stays on its thirty-seven lines.

## Tests

- **New (`B448RowNameTest`, 14):**
  - a game's row and a movie's row each carry their own name (three rows at once);
  - the movie's name by the hub's hash of its path (an encoded path too);
  - the title's two lines;
  - what a screen reader hears;
  - a name not known = today's words, text and key exactly (blank, "null", a line break, not in the list, the list not loaded);
  - never an id, a file name, a hash or a stray separator;
  - a long name shortened at its end with the label, the device and the action whole;
  - the narrowest phone: SWITCH HERE under, not the label or the device;
  - `shorten` from the front only;
  - the name arriving = a retext in place (no row removed, added or reordered; the focus stays; the open menu stays);
  - `row_name` `0` = queue DQ's lines and title;
  - the look `0` with `row_name` on draws no label;
  - no request carries a name, and no new call or log line;
  - the names used only in the row's words, what is heard and the title (no log, beat, report, health or form line).
- **Three forced runs:** 14/14 at 02:06:32Z, 02:06:33Z and 02:06:35Z.
- **The whole JVM suite (`testDebugUnitTest --rerun`), run twice:**
  - First: 912 / 1 failure. It was DQ's `b444_the_rows_label_and_the_menus_actions`, which pins `rowMenuShow` byte for byte to c3e5324f and so caught the title change.
  - Then, with that assertion extended as above: **912 / 0** (115 classes).
- **Hub suites:** none run. No hub file changed, so no hub suite loads a file this queue changed.
- **Gradle's temporary folder:** `~/b448_runs/tmp`, outside the tree (left, disclosed).

## Redact check

I searched this record, the new test, the new code and the paperwork for addresses, MACs, SSIDs, endpoints, real serials, pad ids, titles, movie names, game ids, paths, keys, tokens, device ids, device names and sign-in links: none.

- The tests use only made-up names and paths:
  - games and movies: "Zorbo Quest Nine", "The Lantern Orchard", "Pebble Harbour";
  - paths: `/Films/lantern_orchard_rip.mkv`, `/Films/pebble%20harbour.mp4`;
  - holders: `dev-t`, `dev-tv`;
  - host: `hub:8090`.
- Devices appear by class only: Phone, Tablet, TV.
- No log line was added anywhere.
