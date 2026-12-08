1. The NOW PLAYING card now shows only on the device playing the game or the movie. Every other device shows the row ("Playing on <device> · SWITCH HERE") and nothing else: no name, no status, no picture box, no SAVE, LOAD or END.
2. A press on a row opens a small menu. For a game it is "The game on <device>" with Switch here, Save, Load, End, Cancel. For a movie it is "The movie on <device>" with Switch here, Restart, Stop, Cancel. On the TV the focus starts on Switch here.
3. Switch here from a row now takes two presses, by the user's choice: the row, then Switch here (on the TV: OK, then OK).
4. Save, Load and End in a game's menu act on the game where it plays, with the same slot list and the same End Game box (Don't Save / Save). Restart and Stop in a movie's menu act where the movie plays, as that device's own RESTART and STOP do. Nothing is moved.
5. Move to is gone from the END box and from the movie's STOP box. STOP on a playing movie stops it at once, one press. By the user's choice there is now no way to push a game or movie away from the device playing it: go to the device you want it on, press its row, then Switch here. Play on stays.
6. The empty dark box in the picture was the card's black 184×104 picture frame. Queue DK's B427 hid only the picture inside it. With the card gone, the frame goes with it.
7. Built under `debug.privyhub.movie_move` (app) and PRIVYHUB_MOVIE_MOVE (hub, already one of the 37 lines). One build for all three devices and one companion restart are needed. No new line.
8. Tests: 11 hub and 18 JVM, three runs each, green. The whole JVM suite (846/0) and 13 old hub suites (272 tests), green. Nothing shown on a device. Nothing adopted, installed or committed.

---
memory_schema: 1
as_of: 2026-12-08
status: EVIDENCE — queue DM (B429), session B, read line 19:24:28Z (12-08). Built and tested on the hub's tests and JVM tests only. Nothing adopted, installed or committed; no device APK built; the emulator not started; no adb; no sudo; the live hub unchanged (37 lines, the same process since 19:07:17Z, 0 restarts, no unit touched).
---

# B429 — NOW PLAYING only where it plays; the row's menu; Move to gone from END and STOP

## The user's words (12-08, from 19:14Z)

- With a picture of the phone's menu, on today's build, while its game played on the tablet: "Also there is still the
  now playing banner. This should only be on the active device (movie or game)."
- Told that SAVE, LOAD and END would then be out of reach from a device that is not playing: "That's a good point.
  Compromise, remove it still but when small banner is hit (any device) it opens a menu to select switch, save, end".
- "Then also remove the move to on hitting end. We combined here".
- Of the menu: "Movie should have restart also, and load for game of course".

## What the picture and the code showed

**The picture** (the phone, upright, its game moved to the tablet a moment before), top to bottom:
- the top row;
- the row "Playing on <the tablet> · SWITCH HERE";
- the line "Moved to <the tablet>";
- the whole NOW PLAYING card: the game's name, RUNNING, the stream's lines, "Controller: Connected", a large empty
  dark box, then SAVE, LOAD, END.

**The card** is one bar, `now_playing_bar` in `activity_main.xml`. It holds:
- the title;
- the status text;
- a picture frame, `now_playing_preview_host`: a `FrameLayout` 184×104 dp with a black background (`#000000`). The
  handheld's stacked layout makes it larger;
- SAVE, LOAD, (disc) and END, added in code.

`showGameSessionBannerUi` draws it whenever a game is active (`gameSessionActive`) and no movie plays here, wherever
the game is. Nothing asked whether this device held the game.

**Why B427's hidden box was still drawn:**
- `PlayingLines.previewBoxShown` hid `gameSessionPreview`, the `ImageView` *inside* the frame.
- The frame itself kept its black background and its size. That was the "large empty dark box".
- The state matched B427's rule: RUNNING, not paused, so there was no paused picture. The game's row was shown, so
  the rule said "hide", and the ImageView was hidden. The frame was never part of the rule.
- So no flag stayed wrongly true. The card asked no "playing here" question at all, and B427 hid the wrong view.

**What SAVE, LOAD and END did from a device that is not playing (before this queue):**
- **SAVE and LOAD** were greyed out unless the game was paused (`isEnabled = gameSessionPaused`). A game playing on
  another device is RUNNING, so they did nothing there.
- When they were enabled (the game paused elsewhere), the hub refused them: `switch.py` `OWNER_ONLY`, `not_owner`.
- The app reads no `ok` on a save or load answer. A refused SAVE showed "Saved <slot>".
- **END** opened B346's box ("This game is playing on <name>…" with Switch here) and ended nothing.

So none of the three worked from another device. This queue makes the menu's words true (see below).

**The movie's Start Over** (`beginPlayback(…, startPositionMs = 0L, clearSavedProgress = true)`) is used for a movie
that is not yet playing. For a playing movie, the card's own RESTART (`restartCurrentVod`) does the same thing in
place: it clears the place kept for Resume (`clearProgress`), seeks to 0 and plays. The remote Restart reuses
`restartCurrentVod`.

## What is built, behind what

### The app, under `debug.privyhub.movie_move` (with the hub's `cast.movie`; `0`, or an older hub: the app before this queue)

New file `streaming/RowMenu.kt` holds the rules; `MainActivity.kt` holds the wiring.

**The card, "playing here" (`RowMenu.gameCardShown`, `RowMenu.card`):**
- A game's card is shown only when all of these hold:
  - a game is active;
  - the hub's owner word does not say another device;
  - this device's own game is not moving away.
- With the hub's owner word unknown (`null`), or the switch off, the card is shown as before.
- A movie's card is still the device's own player's only. Another device's movie was already a row only (queue DI).
- `showGameSessionBannerUi` asks this first. When the answer is no, the whole bar goes (`hideNowPlaying`): the title,
  the status, the black frame, SAVE, LOAD and END. Only the row is left.
- `playingLinesRedraw` asks the same question on every redraw. The menu's poll reads the game's state and ends in a
  redraw, so after a move away the card goes at the latest at the next poll.
- The card comes back by itself only if this code took it away (`rowMenuHidCard`). Another screen that hides the bar
  on purpose is left alone.
- On the TV, if the card held the focus when it left, the focus goes to the first row.

**The row's menu (`RowMenu.items`, `RowMenu.action`):**
- Any row opens a box named for it: "The game on <device>" or "The movie on <device>". This works on every device;
  on the TV it is OK on the row.
- A game's buttons: **Switch here, Save, Load, End**, then **Cancel**.
  - Switch here is the row's old press (`castTapBar`).
  - Save and Load are the card's own slot list (`showGameSlotDialog`).
  - End is the END box (`showGameEndDialog(fromRow = true)`): its question, Don't Save, Save.
- A movie's buttons: **Switch here, Restart, Stop**, then **Cancel**.
  - Switch here is the row's old press (`movieMoveSwitchHere(holder)`).
  - Restart and Stop are the hub's new `movie-remote` call.
- If the hub says this device cannot take the thing, the row has no Switch here, but it still opens the menu without
  that button (before, such a row could not be pressed).
- The buttons are a list with Cancel under it. On the TV the focus starts on the first item, Switch here, so OK then
  OK still switches.
- The box closes by itself when its row goes, or names another device (`RowMenu.stillThere`): the thing ended or
  moved.
- The game's own tile keeps its Switch here. That code is unchanged.

**Save, Load and End reach the game where it plays:**
- From a device that does not hold the game (`castOwnedHere == false`), the same calls carry `row=1`:
  `save-state?slot=N…&row=1`, `load-state?slot=N&row=1` and `stop?row=1`.
- The holder's own calls are unchanged.
- An answer with `ok: false` now shows the hub's words, never "Saved", "Loaded" or "Game ended"
  (`RowMenu.refusedWords`). This also covers a hub not yet restarted.

**A movie's Restart and Stop on the device playing it:**
- The poll says `rm=1`.
- The hub's "remote" notice comes on the device's beat (every 2 s) or on its poll, whichever is first. It is acted on
  once per request (`rowMenuOnRemote`):
  - Stop: `stopPlaybackAndRemoteSource()`, as its own STOP does;
  - Restart: `restartCurrentVod()`, as its own RESTART does: the place cleared, back to 0, playing.
  - Either way, a toast says "Stopped from <device>" or "Restarted from <device>".
- `movieMoveOnNotice` ignores the kind `remote`, so an older path never shows only the words.

**Move to gone:**
- **The END box:** with the property on and the hub's `cast.movie`, `showGameEndDialog` reads no targets. It opens
  `showGameEndDialogWith(emptyList())`: "End Game", "Save a state before ending?", **Don't Save**, **Save**, and Cancel
  in the third place. This is the same on every class.
- **The STOP box:** `movieStopPressed` stops at once (`stopPlaybackAndRemoteSource`), one press, on every class.
- Left in place but unused when offered:
  - queue DJ's `MovieStopBox.kt` and `movieStopBoxShow`;
  - B333/B346's Move to inside `showGameEndDialogWith`;
  - `castMove` and `movieMoveSend`.

  All of these still run with the property `0`. The targets read while a movie plays (`movieMoveTargetsStart`, B403)
  still runs, with nothing reading it now.
- **Play on stays:** a movie's long press, and the tile's box for a game.
- **The hub's Move to fast path of queue DK** (`move_fast.py`, `cast-move`) stays in place. The app no longer sends a
  move when offered.

**Unchanged:**
- The top row's STOP on a device that is not playing the game still opens B346's box ("This game is playing on
  <name>…", Switch here). It ends nothing. Only the row's End ends the game from another device.
- Queue DI's rules still hold: STOP on a playing movie never opens the game's END box (`stopStopsMovie`), and a
  playing movie's title is never the game's Switch here.

### The hub, under PRIVYHUB_MOVIE_MOVE (absent: the hub before this queue, byte for byte in behaviour)

**`switch.py`:**
- A paired device's `save-state`, `load-state` or `stop` that says `row=1` passes the owner rule while another device
  holds the game (`ROW_MENU_CALLS`, `row_menu_call`). It writes one `switch` row, `row_menu_call`, with the classes
  and names.
- Every other owner-only call is still refused (disc, ports, party tools, recovery).
- Without `row=1`, or without the line, the answer is `not_owner` as before.
- The in-flight gate still runs on a row's `stop`: kept saves are dropped with the game, as for any end.

**`movie_move.py`:**
- `movie-remote` (`holder`, `do` = `stop` | `restart`) sets a "remote" notice for the device playing that movie. It is
  told on that device's next beat (or poll) and said once.
- A Stop drops the hub's play at once. A Restart leaves the movie playing there.
- Refused in words when:
  - the call is not a Stop or a Restart;
  - no other device plays that movie any more;
  - the holder's poll did not say `rm=1` (an older build);
  - the movie is moving at that moment.
- Rows: `movie_remote` (asked) and `movie_remote_told` (told, after how many ms).

## What is not shown

- **Nothing is shown on a device.** These need the devices:
  - the card's absence, and the row standing alone;
  - the menu's look and the TV's first focus;
  - the box closing by itself;
  - the remote Stop and Restart (at most one beat, about 2 s, by the rule);
  - the layout with no empty block.

  The JVM tests pin the rules and the source's wiring only.
- **Whether the TV's AlertDialog list takes the focus on its first item as the code asks** (`listView.requestFocus()`,
  `setSelection(0)`).
- **A save or load of a game that is running, not paused.** The hub's `save_state` has no pause check and the fakes
  save. Whether RetroArch's save of a running game on the real hub is as good as a paused one is not shown. Before,
  the app only allowed SAVE while paused.
- **Restart for a stream that is not a movie file** (`playback.type != "vod"`): `restartCurrentVod` does nothing for
  it. The hub's rows have only movie files.
- The game's "moving away" moment: the card goes while `castMovingAwayTo` is set, and comes back if the move fails.
  This is only as quick as the app's existing moving word.
- **Before the hub's restart:**
  - a row's Save, Load or End is refused, and the app now shows "This game is playing on <name>. Choose Switch here…";
  - a movie's Restart or Stop is answered 400 ("Unknown movie action"), and the app shows "Couldn't reach that
    device."

## The files, by name

**Changed:**
- `PrivyHub/app/src/main/java/MainActivity.kt`: the card's question, the row's menu, the END box, STOP, `row=1`, the
  refusal words, the remote notice, `rm=1`.
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt`: a comment on `debug.privyhub.movie_move` only.
- `companion/switch.py`: `ROW_MENU_CALLS`, `row_menu`, `row_menu_call`.
- `companion/movie_move.py`: `movie-remote`, `remote_capable`, the beat's remote notice.

**New:**
- `PrivyHub/app/src/main/java/streaming/RowMenu.kt`
- `PrivyHub/app/src/test/java/streaming/B429RowMenuTest.kt` (18)
- `tests/b429_dm/test_b429_row_menu.py` (11)

**Paperwork:**
- this record;
- `docs/memory/handoffs/QUEUE_2026-12-08DM.md`;
- `docs/KNOWN_ISSUES.md` (insertions only);
- `docs/memory/handoffs/SESSION_B_STATUS.txt` (one line);
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-08DM.md`;
- `logs/b429_git_status.txt` (ignored by git).

## What the device builds must contain, and what the hub needs

**One build of this tree, for all three devices (the phone, the tablet and the TV box).** It must carry:
- queue DI: B417-B421, `movie_move`, `pad_keeps_surface`, ConnWord;
- queue DJ: B423 (its STOP box is now not drawn when offered; its code stays);
- queue DK: `move_fast`, `class_names`, `tap_lane`, the `menu` counters, B427;
- queue DL: B428 (the start words, the late picture's stop, the kept index and its read ahead);
- queue DM: B429, all under `debug.privyhub.movie_move`.

All three devices are now on the G6 build of `bafb9e90` (queue DL). It carries DI-DL, not DM, so a new build is
needed. No property needs setting: each is on unless `0`.

With mixed builds:
- **A device on the old build:** it still draws the card everywhere and Move to.
- **A row's Stop or Restart aimed at a device on the old build:** refused in words (its poll does not say `rm=1`).

**The hub:**
- **One restart of the companion is needed**, for B429's two hub files. The running process (since 19:07:17Z) has
  queues DI-DL's hub code.
- **No new line.** B429 runs under `PRIVYHUB_MOVIE_MOVE=1`, already in `move-on.conf`. The hub stays at 37 lines.
- A hub with this code and a device on an older build: nothing new is sent to it. A device on the new build and a hub
  without this code: refusals in words, as above.

## The sitting's script, whole and corrected, in plain words

**Before you start:**
- The phone, the tablet and the TV box are all on the new build, PrivyHub open on each, nothing playing.
- The hub has been restarted once (no new line).
- Below, the TV box is called **TV**. The phone and the tablet are called by the names you gave them.
- **STOP** is the right-most button of the top row:
  - on the phone and the tablet, tap it;
  - on the TV, press UP until the top row is lit, RIGHT to STOP, then OK.
- **"The row"** is the grey row just under the top row, reading "Playing on <device> · SWITCH HERE":
  - on the phone and the tablet, tap it;
  - on the TV, press UP from the menu until it is lit, then OK.
- **A row now opens a small menu.** It does not switch at once. "Tap the row, then Switch here" means two presses.
  On the TV: OK on the row, then OK again, because the menu opens with Switch here lit.
- **There is no Move to any more**, in END or in STOP. To move a thing, go to the device you want it on, tap its row,
  then Switch here.
- **Only the device playing a thing shows its NOW PLAYING card.** Every other device shows just the row.

**A game, first:**
1. **The phone:** Games → a normal game → Launch. Play a few seconds, then press BACK to the menu (the game pauses).
   The phone shows the game's NOW PLAYING card with its picture and SAVE, LOAD and END. There is no row: the game is
   here.
2. **The tablet:** its menu shows the row "Playing on <the phone's name> · SWITCH HERE", and **no** NOW PLAYING card,
   no dark box, no SAVE, LOAD or END. Tap the row. A menu "The game on <the phone's name>" opens: **Switch here, Save,
   Load, End**, and **Cancel** under them. Tap **Cancel**. The menu closes and nothing happens.
3. **The tablet:** tap the row, then **Switch here**. The phone goes back to its menu by itself, and the game comes up
   on the tablet. **Count the seconds from Switch here to the picture.**
4. **The phone:** within a moment its NOW PLAYING card is gone. Only the row "Playing on <the tablet's name> · SWITCH
   HERE" is left, and the line "Moved to <the tablet's name>".
5. **The TV:** press UP to the row "Playing on <the tablet's name> · SWITCH HERE" and press OK. The menu opens with
   **Switch here** lit. Press OK again. The game comes to the TV.
6. **The phone (not playing):** tap the row "Playing on TV", then **Save**. The slot list opens as it always does.
   Pick a slot (and Replace if it asks). The phone says "Saved …". The game on the TV goes on.
7. **The phone:** tap the row, then **Load**, then the slot you just saved. The TV's game goes back to that moment.
8. **The tablet (not playing):** on the TV, play on a little. On the tablet, tap the row "Playing on TV", then
   **End**. The usual box opens: "End Game", "Save a state before ending?", with **Don't Save** and **Save**, and
   Cancel. There is no Move to. Tap **Save**, pick a slot: the game is saved and ends on the TV. The TV goes back to
   its menu.
9. **The phone:** start the game again (Games → the same game → Launch). Pause it, press END. The same box, with
   **no Move to**. Tap **Don't Save**. The game ends.

**Then a movie:**
10. **The tablet:** VOD → Movies → a movie's tile. It starts. If it went full screen, press BACK once to see the top
    row. The tablet shows the movie's own card. The phone and the TV show only a row, "Playing on <the tablet's name> ·
    SWITCH HERE", and no card.
11. **The TV:** OK on the tablet's row. The menu "The movie on <the tablet's name>" opens: **Switch here, Restart,
    Stop**, and **Cancel** under them. Press DOWN to **Restart**, then OK. Within about two seconds the movie on the
    tablet starts again from its beginning, still on the tablet. The tablet shows "Restarted from TV".
12. **The phone:** tap the tablet's row, then **Switch here**. The movie comes to the phone about a second before
    where it was, and the tablet stops by itself.
13. **The tablet:** tap the row "Playing on <the phone's name>", then **Stop**. Within about two seconds the phone's
    movie stops, saying "Stopped from <the tablet's name>". The rows go on every device.
14. **STOP is one press:** start a movie on the tablet and tap **STOP**. It stops at once. No box opens on any device.
    On the TV: start a movie, press UP, RIGHT to STOP, OK. It stops at once.
15. **The menu closes by itself:** start a movie on the TV. On the phone, tap the TV's row so its menu is open, and
    leave it open. On the TV, press STOP. The phone's menu closes by itself as the row goes.
16. **A game and a movie:** start the game on the phone and leave it playing. Start a movie on the TV. The tablet
    shows two rows and no card. The phone (back on its menu) shows its own game's card and the TV's movie row. The
    TV, with its movie in the small window, shows its own movie's card and the game's row.
17. **Play on is still there:** on the tablet, press and hold a movie's tile, then choose **Play on TV**. The movie
    starts on the TV from its start, and the tablet stays on its menu.
18. End everything with STOP (movies) and END (the game), on the device playing each, or from another device's row
    with Stop or End.

**Tell me afterwards, in your words:**
- any device that showed a NOW PLAYING card, or a dark box, for a thing playing somewhere else;
- where the TV's focus was when a row's menu opened;
- whether Save, Load and End from a device that was not playing did what they said, on the device that was;
- how long a row's Restart and Stop took to show on the playing device;
- any box with a Move to button;
- any press that did something other than what it said.

## Tests

**New hub tests:** `tests/b429_dm/test_b429_row_menu.py`, 11 tests on B346's and B394's rigs (the real games plugin,
the real broker, switch and movie moves over fakes):
- Save, Load and End from the tablet reach the phone's game with `row=1`;
- without `row=1`, the owner rule as before;
- without the line, `row=1` changes nothing;
- the other owner-only calls are still refused with `row=1`;
- the owner's own End: no row;
- a movie's Stop is told at the holder's beat and its play dropped, and said once;
- Restart is told and the movie stays where it is (no `movie_started`);
- the holder's poll carries it too;
- refusals in words (a bad call, gone, its own, an older build);
- a movie moving away is not stopped from a row;
- `rm=1` counts only with `mm=1`.

Three runs: 11/11, 11/11, 11/11. The fake emulator's probe row and disc step are stubbed in the test; they are not
B429's.

**New JVM tests:** `B429RowMenuTest`, 18 tests:
- the card by state, for a game and a movie: playing here; moved away a moment ago; elsewhere; nothing; a game here
  and a movie elsewhere; the reverse; two things elsewhere;
- property off: as before;
- the card is the whole bar, and the guard comes before `showNowPlaying`;
- the card gone at the redraw;
- the TV's focus to the row;
- the menu's buttons by kind and in order, and its titles;
- the first focus;
- each button's request;
- a row's press opens the menu;
- the menu closing by itself;
- `row=1` on the three calls;
- the refusal words;
- a movie's remote parse, and its Stop and Restart done as STOP and RESTART, moving nothing;
- the END box with no Move to on each class, with its two buttons;
- STOP one press;
- no move sent from the menu;
- queue DI's rules;
- the rows at 360, 411, 800 and 960 dp with no card.

Three forced runs (`:app:testDebugUnitTest --rerun --tests …B429RowMenuTest`): 18/18, 18/18, 18/18.

**The whole JVM suite:** 845 tests, 0 failures (19:33Z), before the refusal words and their test were added. Run
again after the last code edit: 846 tests, 0 failures, 108 classes (19:34Z). The comment-only line in
`BuildIdentity.kt` was written as that run began.

**The old hub suites that load `switch.py` or `movie_move.py`, once each, all OK:**

| Suite | Tests |
|---|---|
| b346 | 19 |
| b352 | 8 |
| b356 | 21 |
| b357 | 12 |
| b359 | 29 |
| b365 | 23 |
| b372 | 11 |
| b388 | 38 |
| b397 | 34 |
| b407 | 18 |
| b417 | 21 |
| b424 | 25 |
| b428 | 13 |

No mutations were run on this queue.

## Redact check

The script is `~/tmp_b429/redact.py`. It scanned:
- the diff's added lines;
- `RowMenu.kt`, `B429RowMenuTest.kt` and the new hub test;
- the queue and this record.

It looked for:
- IPv4 and IPv6 addresses, and MACs;
- URLs;
- the words SSID, token, serial, password, secret and key;
- 12-or-more hex strings (hashes, ids);
- the 3 real device names found in the hub's recovery rows (counted, never printed).

The hits, none of them a real value:
- the app's own URL template, `http://$host:$CONTROL_PORT${…REMOTE_PATH}`;
- the code word `key` (`Remote.key`, the once-only key).

No device name, address, title, movie, game id, path, serial or request id from the rows appears. The tests' names
are made up: Tablet, Phone, TV, `dev-tv`, `dev-tab`, `r1`.

## Left outside the repo (not deleted)

`~/tmp_b429/` holds:
- the TMPDIR for the tests;
- the two whole-suite outputs;
- the redact script.
