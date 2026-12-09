# SESSION B — done, 2026-12-09 DR (QUEUE_2026-12-09DR: B448, the row names the thing)

**Read line:** 02:00:52Z (12-09). **Closed about 02:10Z**, well inside the 60 minutes. The closed time, 16:30-16:45Z, was not near.

**Record:** `evidence/B448_ROW_NAMES_THE_THING_2026-12-09.md`. It holds:
- the eight lines;
- which way was taken and why;
- what is built, behind what, and what is not shown;
- the files by name;
- what the device builds must contain;
- whether the hub needs anything;
- the tests and the redact check.

## The eight lines (short)

1. **Built, the first way (the app alone):** "[GAME] <name> · on <device>" / "[MOVIE] <name> · on <device>", SWITCH HERE at the right.
2. **The names:** the game's from the status's `game.title` the app already reads; a movie's from the app's own catalog matched to the hub's hash of the path. No new call, no hub change.
3. **The menu's title:** "THE GAME ON <DEVICE>" / "THE MOVIE ON <DEVICE>", the name under it (two lines at most).
4. **Behind `debug.privyhub.row_name`,** on unless `0`; `0` = queue DQ's row and title.
5. **Not known:** today's words exactly. The name arriving changes only the row's words, in place.
6. **Long names:** one line, only the name shortened; SWITCH HERE goes under below 12 letters. Heard: "Game, <name>, playing on <device>, switch here".
7. **Tests:** JVM 14 new, three forced runs 14/14; the whole suite 912 / 0 (one assertion of DQ's look test extended).
8. **Not shown:** nothing was seen on a device. The hub needs nothing.

## The checks

**At the start (02:00:52Z):**
- HEAD `99a10644` ("Queue DQ: …");
- `git status --short` was empty (the two prompt files are not tracked).

**The companion, at the start and at 02:08:50Z:**
- 37 `PRIVYHUB_` lines;
- the same process since 00:12:15Z (19:12:15 Eastern), 0 restarts, one companion;
- no drop-in newer than queue DQ's file.

The session-review timer, the self-heal timer and `link-watch.service` were active as expected and were left alone.

**Not done:**
- no hub file changed;
- no config, flag or drop-in of the live hub changed;
- no unit restarted, installed or enabled;
- no adb, no device APK, nothing installed on a device, the emulator not started;
- nothing downloaded;
- no sudo, no nft; the Opal untouched;
- no pairing made or removed; no second companion;
- nothing reverted, stashed, reset, checked out or committed;
- the other chat's app work left as it is.

**Left outside the tree:** `~/b448_runs/` (Gradle's temporary folder and the suite's console output).

## What is not done

- **Nothing seen on a device:**
  - the words;
  - the fit at the narrowest phone in Inter;
  - the title's two lines;
  - the sheet and the TV box.
- **A moved movie:** the receiving device's own card is not checked against the row's name.
- **A movie outside the catalog** keeps today's words.
- **The index's one-time cost** on the TV box is not measured.
- **An open menu** keeps the title it opened with if the name arrives while it is open.

## This queue's files

- `docs/memory/handoffs/QUEUE_2026-12-09DR.md`
- `docs/memory/evidence/B448_ROW_NAMES_THE_THING_2026-12-09.md`
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-09DR.md`
- `docs/memory/handoffs/SESSION_B_STATUS.txt` (one line appended)
- `docs/KNOWN_ISSUES.md` (one line inserted)
- `logs/b448_git_status.txt` (ignored by git)
- `PrivyHub/app/src/main/java/streaming/RowName.kt` (new)
- `PrivyHub/app/src/test/java/streaming/B448RowNameTest.kt` (new)
- `PrivyHub/app/src/main/java/MainActivity.kt`
- `PrivyHub/app/src/main/java/streaming/PlayingLines.kt`
- `PrivyHub/app/src/main/java/streaming/LookAndroid.kt`
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt`
- `PrivyHub/app/src/test/java/streaming/B439B447LookTest.kt`
