# SESSION B — done, 2026-12-08 DL (QUEUE_2026-12-08DL: B428)

**Read line:** 18:35:11Z (12-08). **Closed about 18:50Z**, inside the 60 minutes and clear of 16:30-16:45Z.

**Record:** `evidence/B428_MOVIE_TO_TV_2026-12-08.md`. It holds:
- the six lines;
- the evidence and the cause;
- the states' table;
- where the TV box's seconds went, as a table of ten starts;
- what is built and behind what, and what each is worth;
- what is not shown;
- the files by name;
- what one build must carry for queues DI, DJ, DK and DL, and what the hub needs;
- the tests and the redact check.

**The checks, at the start and the end:**
- HEAD `4db5220a`, "Queue DK: …"; `git status --short` empty at the start.
- The companion: 36 lines at the start and 36 at the end, with the nine of `move-on.conf`.
  - The same process, since 10:15:16Z, with 0 restarts; one companion.
  - The drop-in was not touched: no file in it is newer than this queue's file.
- The units as expected: link-watch, the session-review timer, and the self-heal timer.
- The other chat's commits since `ac6df7cd` were read; none was undone.

**Done:**
- **B428 part one, the hub** (`companion/movie_move.py`, under PRIVYHUB_MOVIE_MOVE):
  - the second device's start words are read from its beat;
  - it is given back only on 5 s of silence (never before 6 s), on failure, or at a ceiling of 16 s;
  - a device that says nothing is given back at 6 s, as today;
  - a late picture after a give-back is answered `given_back`.
- **B428 part one, the app** (under `debug.privyhub.movie_move`):
  - the beat says `opened`, `reading`, `buffering`, `picture` or `failed`, with the bytes read;
  - the started call says `gb=1`;
  - a `given_back` answer stops the movie here with "Given back to <the first device>";
  - a stale request never answers for another start.
- **B428 part two** (`streaming/MovieIndex.kt`, under `debug.privyhub.movie_move`):
  - a movie's index is kept on the device once read;
  - it is read ahead on the menu while another device plays a movie this one could take;
  - no player and no decoder are used ahead.

  Not built:
  - the hub handing the index's place (not worth it; why is in the record);
  - a player prepared on the menu (memory);
  - any change to the player's buffer (no measure of a stall-free trade).

**Tests:**
- new hub tests: 13, three runs, green;
- new JVM tests: 13, three forced runs (`--rerun`), green;
- the whole JVM suite: the first run had 1 failure, a pinned line for the started call's form; after that line was updated,
  828 tests, 0 failures;
- the old hub suites that load `movie_move.py`: 89, once, all OK;
- hub mutations on `movie_move.py`: 7, all killed.

**Redact check:** clean. No address, device name, real hash, request id or path. The only hits:
- the code word "key";
- "token" in comments and a made-up URL;
- made-up test paths.

Two values were replaced in the JVM test before the final runs: a real request id and a loopback address.

**Not done, or not shown:**
- Nothing is shown on a device. The milliseconds are arithmetic from the rows.
- The TV box's 1.9-3.9 s after the index is not taken out. That it is the player's parse is a reading of the reads' order.
- The 760-byte-earlier re-read is not explained.
- The read ahead needs the movie in the device's own catalog.
- The kept index's read path has no JVM test (no Android `Uri` in the tests).
- Whether the running process has queue DI's hub code is unsettled. It started after DI's commit; DK's record says it lacks
  it.
- The hub needs the companion's restart. No new line is needed.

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

**Left outside the repo:**
- `~/b428_scratch/`: the scripts, the results and the TMPDIR;
- `/tmp`: four pre-edit copies (`*.orig.*`);
- the test runs' `companion/__pycache__/movie_move.cpython-313.pyc`, which git ignores.
