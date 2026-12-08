1. B423 (`debug.privyhub.movie_move`, the app only; no hub change): a movie's Move to now lives inside its STOP box, as a game's lives inside its END box. The box holds **Move to** (left, in the game's words: "Move to TV" for one TV, "Move to <name>", "Move to…" then the game's own "Choose a device"), **Cancel**, and **Stop** (right). On the TV the focus starts on Stop, so STOP then OK still stops.
2. The Move to button beside STOP is gone on every device class. With a movie playing, the TV's top row holds BACK, the breadcrumb, REFRESH, SETTINGS and STOP only. Queue DI's rows stay on their own rows under it.
3. With no device able to take the movie, STOP stops at once with no box. This is where a movie differs from a game: a game's box carries its two ending choices (Save, Don't Save) even with no target, while a movie's would hold only Stop and Cancel, a press for nothing.
4. The box closes by itself when its movie ends here or is pulled away. While it is open, the targets are read every second, so a target that leaves loses its button at the next read. The game's END box is byte-identical to HEAD.
5. Tests: the new JVM class has 13 tests, three forced runs, green; the whole JVM suite has 800, 0 failures. No hub file changed, so there were no old hub suites and no hub mutations.
6. Nothing shown on a device; nothing adopted, installed or committed; the live hub untouched (36 lines, the same process, 0 restarts); the emulator not started.

---
memory_schema: 1
as_of: 2026-12-08
status: EVIDENCE — queue DJ (B423), session B, read line 08:19:25Z (12-08). Built and tested in JVM tests only. Nothing adopted, installed or committed; no device APK built; the emulator not started; no adb; no sudo; the live hub unchanged.
---

# B423 — a movie's Move to inside its STOP box

**The checks:**
- On the committed tree, HEAD `5cc1dda9` ("Queue DI: …"), with `git status --short` empty. Read line 08:19:25Z;
  limit 60 minutes, clear of 16:30-16:45Z.
- The companion: 36 lines read from its running process, all nine of `move-on.conf` among them. The same process,
  0 restarts, at the start and the end.
- Units: the companion, diag, the session-review timer and the link watch; the self-heal timer (system, dry run).
- No active source at the start or the end.
- The other chat's commits since `ac6df7cd`: read, none undone.

## The game's END box, written down (MainActivity `showGameEndDialogWith`, unchanged)
- **Title** "End Game"; **question** "Save a state before ending?".
- **Buttons, left to right as Android places them:**
  - neutral (left): **Move to**;
  - negative: **Don't Save**, which ends the game;
  - positive (right): **Save**, which picks a slot and then ends the game.
- **How it names the targets** (`Cast.moveToLabel`):
  - one TV: "Move to TV";
  - one other device: "Move to <name>";
  - several: "Move to…", one button, whose press opens "Choose a device" (a list and Cancel, `castChooseThen`).
  - With the switch and no target, "Move to…" is still shown, and its press says why per device.
- **First focus:** the app sets none; it is Android's own.
- **Closing:** Back closes it with nothing done; each button closes it.
- **In flight:** the status line says "Moving to <name>…", then the hub's words ("Moved to <name>"). A refusal is the
  hub's words; a give-back is the hub's notice with RESUME.

## What is built, behind what
Behind `debug.privyhub.movie_move` (`0`: no movie moves at all, as before queue DF).
- **New `streaming/MovieStopBox.kt`, the rules:**
  - `onStop`:
    - box: the property on, the hub offering, a movie playing here, and a target;
    - at once: no target, or the hub not offering;
    - as before: no movie here, or the property off;
  - `buttons`: Move to (left, `Cast.moveToLabel`, the game's own function), Cancel, Stop (right);
  - `firstFocus`: Stop on the TV, none on touch;
  - `press`: Stop stops; Cancel does nothing; Move to sends the move to one target, or opens the game's chooser for
    several;
  - `moveLabelAfter`: the label after the targets are read again, or its button gone;
  - `lookMs`: 1 s with the box open, 10 s otherwise.
- **`MainActivity.kt`:**
  - STOP's press, when no game box applies, goes to `movieStopPressed`. Queue DI's rule is kept: with a movie playing
    here, STOP never opens the game's End Game box.
  - `movieStopBoxShow` draws the box as the game's: title "Stop Movie", "Stop the movie here?", Move to / Cancel /
    Stop. On the TV class it puts the focus on Stop when shown.
  - Move to is today's movie move (`movieMoveSend(id, "move")`): the first device is told at once and closes by
    itself, and the second begins one second before the place (B409). Several targets go through the game's
    `castChooseThen`.
  - The box closes itself when the targets' look stops, that is when the beat ends: the movie ends here, or another
    device's Switch here pulls it away.
  - While the box is open, the targets are read every second. A target that leaves loses the Move to button, and the
    focus moves to Stop; one that comes changes the label.
  - The B403 button beside STOP is removed: `movieMoveButtonView`, `movieMoveDrawMoveButton`, `movieMoveMovePress`.
  - The movie's targets are now read with their class (`Cast.Target`), so one TV reads "Move to TV", as the game
    says it. This answers queue DI's note.
  - The long-press Play on list reads the same targets. Its words are unchanged.
- **`BuildIdentity.kt`:** `movie_move`'s comment notes B423. No new property.
- **Not changed:**
  - `MovieStopControls.kt`, B403's rules. `TARGETS_LOOK_MS` and `targetsLookDue` are still used; its `controls()`
    and `moveLabel()` are no longer drawn by anything. Left so B403's test stays as it was.
  - The hub: the box needs nothing new from it.
- **Kept from queue DI:**
  - STOP never opens the game's End Game box on a playing movie;
  - the playing movie's title is never the game's Switch here;
  - the rows;
  - Play on by the long press. A game's Play on lives on its page (its tile's box), and a movie has no page of its
    own (its tile starts it), so the long press stays.

## What is not shown
On any device:
- the box's look;
- where Android really puts the first focus on the TV (the code asks for Stop);
- a press on each button;
- the box closing while open when the movie is pulled away;
- a target leaving while the box is open;
- the TV's top row with a movie playing.

Also not tested:
- The targets used at STOP's press are the last read, at most 10 s old. A device that became able in the last 10 s
  is not in the box (STOP then stops at once if it was the only one). A device that left in those 10 s keeps its
  button until the box's first read, one second.

## The files this queue added or changed
- Added:
  - `PrivyHub/app/src/main/java/streaming/MovieStopBox.kt`
  - `PrivyHub/app/src/test/java/streaming/B423MovieStopBoxTest.kt`
- Changed:
  - `PrivyHub/app/src/main/java/MainActivity.kt`
  - `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt`
- Records:
  - `docs/memory/handoffs/QUEUE_2026-12-08DJ.md` (saved unchanged from the prompt)
  - this record
  - `docs/KNOWN_ISSUES.md` (one insertion)
  - `logs/b423_git_status.txt` (git ignores it, as before)
  - `docs/memory/handoffs/SESSION_B_STATUS.txt` (one line)
  - `docs/memory/handoffs/SESSION_B_DONE_2026-12-08DJ.md`

## What the device builds must contain (queue DI's and this queue's together, one build)
One build of HEAD-after-this-commit for each device: the phone and the tablet arm64-v8a, the TV box armeabi-v7a. It
must carry:
- **B423:**
  - `MovieStopBox.kt`;
  - `MainActivity.kt` with `movieStopPressed` / `movieStopBoxShow` and no `movieMoveButtonView`.
- **B417-B419:**
  - `PlayingLines.kt`, `MovieMove.kt`'s holder;
  - `MainActivity.kt`'s rows, STOP's movie rule, the title tap, the listener while a movie plays.
- **B420:**
  - `PadKeepsSurface.kt`;
  - the manifest's `configChanges` on both stream activities;
  - `NativeStreamActivity`'s `onConfigurationChanged`.
- **B421:** `ConnWord.kt` and the six connection files.
- **Both queues:** `BuildIdentity`'s list with `debug.privyhub.pad_keeps_surface`.
- No property set: every one empty, which means on.

**The hub:** queue DI's B417/B418 hub code (`movie_move.py`, `games.py`, under the live `PRIVYHUB_MOVIE_MOVE`) runs
only after the companion's next restart. The companion is the same process as before queue DI. Until then:
- a movie's row pulls the newest movie, not the one named;
- a wrong press gets the game's bare words.
This queue needs no hub change.

## The second sitting's script, whole and corrected, in plain words

**Before you start:**
- The phone, the tablet and the TV box are all on the new build, PrivyHub open on each, nothing playing.
- The hub has been restarted once since queue DI. Without that, step 8's row pulls the newest movie, which is still
  the right one in this script.
- **STOP** is the right-most button of the top row on each device:
  - on the phone and the tablet, tap it;
  - on the TV, press UP until the top row is lit, RIGHT to STOP, then OK.
- **"The row"** is the grey row just under the top row, reading "Playing on <device> · SWITCH HERE":
  - on the phone and the tablet, tap it;
  - on the TV, press UP from the menu until it is lit, then OK.

**A game, first:**
1. **The phone:** Games → a normal game → Launch. Play a few seconds, then pause it and press **END**, as you do to
   end a game. A box "End Game" opens with three buttons. Tap the left one, **Move to TV**. The phone closes by
   itself, saying it moved, and the game comes up on the TV.
2. **The tablet:** its menu shows the row "Playing on <the TV's name> · SWITCH HERE". Tap it. The TV closes by itself
   and the game comes up on the tablet.
3. **The TV:** press UP to the row "Playing on <the tablet's name> · SWITCH HERE" and press OK. The game comes back
   to the TV. At the top, you should see the row on its own line and nothing crowded over the small picture.
4. **The phone:** Games → the same game's tile. Its box shows **Switch here** where it shows Resume. Press it, and the
   game comes to the phone. Leave it playing there for the movie part.

**Then a movie:**
5. **The tablet:** VOD → Movies → a movie's tile. It starts. Let it play in the small window. If it went full screen,
   press BACK once to see the top row.
6. **The tablet:** look at the top row. It is BACK, the place name, REFRESH, SETTINGS and STOP, with no Move to
   button.
7. **The tablet:** tap **STOP**. A box "Stop Movie" opens with three buttons:
   - **Move to…** (left; it says "Move to TV" if the TV is the only device that can take it);
   - **Cancel**;
   - **Stop** (right).
   Tap **Move to…**; if a list "Choose a device" opens, tap the TV. The tablet stops by itself, saying it moved. The
   movie comes up on the TV about a second before where it was. The phone's game must not stop or pause.
8. **The tablet:** its menu now has two rows: the phone's (the game) and the TV's (the movie). Tap **the TV's row**.
   The movie comes to the tablet; the TV stops by itself within about a second. The phone's game goes on.
9. **The tablet:** tap **STOP**, then **Cancel**. The box closes and the movie goes on playing. Tap **STOP** again,
   then **Stop**. The movie stops at once: no "End Game" box, even though the game plays on the phone.
10. **The TV:** start the movie again on the TV (VOD → Movies → its tile, OK). Press UP to the top row, RIGHT to
    **STOP**, then OK. The "Stop Movie" box opens with the focus already on **Stop**: press OK once more and the
    movie stops. (STOP then OK stops, as before.)
11. **The TV:** start the movie again. Press STOP, then LEFT to **Move to…** (or "Move to <the tablet's name>") and
    OK; pick the tablet if a list opens. The movie goes to the tablet.
12. **No one to take it:** on the phone, end the game (pause → END → Don't Save, or Save first as always). Close
    PrivyHub on the TV and on the tablet (Home). Start a movie on the phone and tap **STOP**. It stops at once with no
    box, because no device can take it.
13. **Play on:** open PrivyHub on the TV again. On the tablet, press and hold a movie's tile. A list "Play on <name>"
    opens; choose the TV. The movie starts on the TV from its start, and the tablet stays on its menu.
14. **Two movies and the rows:** with a movie on the TV, start another on the tablet. The phone's menu shows two rows,
    every name in full. Tap the tablet's row: only that movie comes to the phone, and the TV's goes on.
15. **The box closes by itself:** on the TV (its movie playing) press STOP so the box is open, and leave it. On the
    phone, tap the TV's row. The TV's box closes by itself as its movie leaves.
16. End everything with STOP → Stop (movies), and END (the game).

**Tell me afterwards, in your words:**
- any box whose buttons or words differed from the above;
- where the TV's focus was when the Stop Movie box opened;
- any row with a name cut off;
- any press that did something other than what it said;
- any "There's no game running" message, and what it said;
- how long each move took to show its picture.

## Tests
- `B423MovieStopBoxTest`, 13 tests, three forced runs (`--rerun`), all green. It covers:
  - the box by state: one target, several, none, the hub not offering, no movie here, property off;
  - the buttons, their order and places against the game's;
  - "Move to TV" for one TV;
  - the first focus by class, and its wiring;
  - each button's request and wiring;
  - the box closing by itself (the rule and its wiring);
  - a leaving target (the 1-s read, the button gone);
  - the TV's top row in the layout: BACK, breadcrumb, REFRESH, SETTINGS, STOP only, and nothing added beside STOP;
  - queue DI's rules kept;
  - the game's END box unchanged.
- The whole JVM suite, once: 800 tests, 0 failures.
- The game's `showGameEndDialog`, `showGameEndDialogWith` and `castChooseThen` were compared against HEAD:
  identical.
- Old hub suites: none. No hub file changed, so none loads a changed file. Hub mutations: none, because there is no
  hub item.

## Redact check
The check ran over every added line of `git diff`, the two new files, the queue and this record, before the
paperwork. It looked for:
- an IPv4 address;
- a MAC;
- an overlay host name;
- the words SSID and password;
- a token in a URL;
- the sitting's pad id and the movie's hash;
- each of the 9 device names the hub's recovery log has ever recorded.
Found: none. Devices are named by class only; the test's names are made up ("Living room", "Tablet", "Phone").

## Left outside the repo (not deleted)
`~/b423_scratch/` holds:
- `MainActivity.kt.before`;
- the edit script;
- the redact input;
- the test outputs;
- an empty `tmp/`.
