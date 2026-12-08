# SESSION B — done, 2026-12-08 DM (QUEUE_2026-12-08DM: B429)

**Read line:** 19:24:28Z (12-08). **Closed about 19:38Z**, inside the 60 minutes and clear of 16:30-16:45Z.

**Record:** `evidence/B429_NOW_PLAYING_ONLY_WHERE_IT_PLAYS_2026-12-08.md`. It holds:
- the eight lines;
- what the picture and the code showed (the empty box was the card's black picture frame);
- what is built and behind what;
- what is not shown;
- the files by name;
- what one build must carry for queues DI-DM, and what the hub needs;
- the sitting's script, whole and corrected;
- the tests and the redact check.

**The checks, at the start and the end:**
- HEAD `9c013d43` ("TV box on the Queue DL build…"), with "Queue DL" at `bafb9e90`; `git status --short` empty at
  the start.
- The companion:
  - 37 lines at the start and 37 at the end, in the drop-ins and in the process's environment; `move-on.conf` holds
    the nine and PRIVYHUB_CLASS_NAMES;
  - the same process since 19:07:17Z, with 0 restarts;
  - one companion;
  - no drop-in file newer than this queue's file.
- The units as expected: link-watch (user), the session-review timer (user), the self-heal timer.
- The other chat's commits since `ac6df7cd` (56) were read; none was undone.

**Done:** B429, the app under `debug.privyhub.movie_move` and the hub under PRIVYHUB_MOVIE_MOVE:
- **The card:** NOW PLAYING only where the thing plays. Elsewhere the whole bar goes, at the latest at the next poll,
  and only the row is left.
- **The row's menu:**
  - a game: Switch here, Save, Load, End, Cancel;
  - a movie: Switch here, Restart, Stop, Cancel;
  - on the TV the focus starts on Switch here;
  - the menu closes by itself.
- **Save, Load and End** reach the game where it plays (`row=1`). A refusal now shows the hub's words, never
  "Saved" or "Game ended".
- **A movie's Restart and Stop** are done on the playing device at its next beat.
- **Move to gone:** the END box is Don't Save / Save; STOP on a movie is one press.

**Tests:**
- new hub tests: 11, three runs, green;
- new JVM tests: 18, three forced runs, green;
- the whole JVM suite: 845/0 before the last edit, then 846/0 after it;
- the old hub suites that load `switch.py` or `movie_move.py`: 13 suites, 272 tests, once, all OK;
- no mutations run.

**Redact check:** clean. The only hits were the app's own URL template and the code word `key`. None of the 3 real
device names from the rows appears.

**Not done, or not shown:**
- Nothing is shown on a device: the card's absence, the menu, the TV's focus, the remote Stop and Restart, the layout.
- The hub needs the companion's restart for B429. No new line is needed; the hub stays at 37.
- A Save of a running (not paused) game from a row is new. It is not shown on the real hub.
- Left in the code, unused when offered:
  - queue DJ's STOP box;
  - the END box's Move to;
  - the hub's Move to fast path;
  - the targets read while a movie plays.
- The top row's STOP on a device that is not playing the game still shows B346's words.

**Kept as they were:**
- nothing adopted, installed or committed;
- no config, flag, drop-in or unit touched, and no restart;
- no adb, no device, no device APK;
- no sudo, no nft;
- the Opal untouched;
- no pairing made or removed;
- no second companion;
- the emulator not started;
- nothing reverted, stashed, reset or checked out.

Left outside the repo, not deleted: `~/tmp_b429/` (the TMPDIR, the two whole-suite outputs, the redact script).
