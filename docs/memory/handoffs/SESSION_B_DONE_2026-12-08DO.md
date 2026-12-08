# SESSION B — done, 2026-12-08 DO (QUEUE_2026-12-08DO: B431, B432)

**Read line:** 20:27:52Z (12-08). **Closed about 21:10Z**, inside the 60 minutes (B431 built by about 20:34Z, inside minute 40). The closed time 16:30-16:45Z was not near.

**Record:** `evidence/B431_REMOTE_END_TEARDOWN_2026-12-08.md`. It holds:
- the six lines;
- the states' table;
- per item: the evidence, the cause, what is built and behind what, what is not shown;
- the files by name;
- what the device builds must contain and what the hub needs;
- the tests and the redact check.

## The six lines

1. B431 cause: a row's End ended the session 1 ms after the call. The TV box, told nothing, posted a desync 1.17 s later and sat on "Reconnecting" 54 s, while reading `cast-status` about once a second.
2. B431 built (hub + app, under PRIVYHUB_MOVIE_MOVE / `debug.privyhub.movie_move`): the playing device's own read carries "Game ended from <name>" (and "Saved to slot N"). The hub holds the stop until that device acknowledges, or 1.5 s. The screen closes with no reconnect path. The asker sees "Ended on <name>".
3. B432 cause: every backend's load refuses a running core; a row on another device had no pause step before it.
4. B432 built (hub; app words): a row's Load on a playing game is paused → the same load and picture check → resumed. One answer. A failed load is resumed, with words.
5. The hub needs the companion's restart; no new line (37 stay). One device build carries DI-DO.
6. Tests: hub 12 new ×3, 8/8 mutations caught; JVM 6 new ×3, whole suite 863/0; old hub suites all OK except `client_contract`'s 1 failure, which is from before this queue.

## The checks

**At the start (20:27:52Z):**
- HEAD `64e11515` ("TV box on the Queue DN build"); "Queue DN" at `5ce8b3e8`;
- `git status --short` empty (the two prompt files are not listed).

**The companion:**
- at the start: 37 `PRIVYHUB_` lines, the same process since 19:54:27Z, 0 restarts, one companion;
- at 20:40Z: the same — 37 lines, the same process, 0 restarts, one companion, no drop-in file newer than this queue's file;
- a last read at about 21:09Z was refused by the permission check and not repeated;
- the drop-ins and the running hub were not touched.

**The units, as expected:** link-watch.service (user, active), the session-review timer (user, active), hub-selfheal.timer (active).

**The other chat's commits:** 64 since `ac6df7cd`; none undone. Queue DM's B429 line for the End's call is kept exactly; the slot is appended after it.

## Done

**B431 (hub and app):**
- `remote_end.py` (new). The states: asked → told → acknowledged or timed out → ended → shown.
- The channel is the stream screen's own `cast-status` read: every 1 s with the switch, at once on a quiet picture.
  - It is the only channel the app reads while playing that already closes the screen without a reconnect.
  - The heartbeat's answer is not read by the app.
  - The stream has no end word of its own.
- The ack is `cast-status?re=1&ack=<request>`, sent after the screen's closing flag is set.
- An older build (never said `re=1`) is ended as today.
- A movie's Stop and Restart from a row were read, not changed: the holder runs its own STOP / RESTART; no reconnect or error path.

**B432 (hub; app words):**
- `row_load.py` (new): pause, the same load and check, resume. "Loaded slot N on <name>" to the asker; a `said` notice "Loaded slot N from <name>" to the playing screen.
- A failed load is resumed and says so (`ok` false, words, `resumed`).
- A paused game is unchanged.
- The rule kept: the check runs on a paused core; no input reaches it while paused.

**The tablet's 10-s tap (20:24):**
- no call reached the hub slower than 3,984 ms in that minute;
- the connect time-out is 5 s, so this reads as two 5-s connect time-outs, which fits the same minute's failed poll;
- which request it was can't be read from the hub (it never arrived);
- not fixed: the cause is not in this queue's code.

## Tests

- **New hub tests:** `tests/b431_do`, 12, three forced runs (no bytecode), 12/12 each. The playing device's reads run on a real second thread.
- **New JVM tests:** `B431RemoteEndTest`, 6, three forced runs, 6/6 each.
- **The whole JVM suite:** 863/0.
  - The first whole run failed one old test: B429's source check of the End's exact call text, which my first edit had wrapped.
  - I put that line back exactly and appended the slot after it. B429's test was not edited.
  - Then the new tests ran three times again and the whole suite once: 863/0.
- **Old hub suites that load a changed file** (found by a search of `tests/`): 78, once each.
  - 74 OK as run.
  - `b397_dg` and `stall_resume_speed` only printed after their result; alone: 34/34 and 7/7 OK.
  - `b178_score_kind` hit my 300-s time-out (it is a 6-12-minute scenario). Alone with 20 minutes: 23/23 OK in 743 s.
  - **`client_contract`: 1 failure from before this queue.** `calls.json` lacks `/plugins/games/movie-remote`, called by queue DM's `RowMenu.kt` (`1f50d53a`). Neither file was changed here. Not fixed.
  - The 78 ran 8 one at a time, then 70 four at a time to stay inside the hour. No suite was run on a mutated file.
- **Hub mutations:** 8 of 8 caught, on a scratch copy of `companion/` and the five rig folders, never the tree. Each anchor matched exactly once. They covered:
  - the pause;
  - the resume;
  - the resume after a failed load;
  - the hold;
  - the tell;
  - the ack match;
  - the switch's hook;
  - the plugin's routing.

## Redact check

Clean. Searched the added lines and the new files for:
- dotted quads, MAC forms and hex of 12 characters or more: none;
- `game_`: function names only;
- `/home/`: the record's own search list only;
- `token`: the code's `token_hex` and the record's words only;
- `http`: the app's `http://$host` only;
- the real device names seen in the rows: none present.

## Not done, or not shown

- **Nothing is shown on a device:**
  - the TV box's close with no "Reconnecting" frame;
  - the ack's real time;
  - both sides' words;
  - the pads at the close;
  - the rows gone within one poll;
  - the load's picture check with the stream running;
  - a held button across the resume;
  - the playing screen's "Loaded" toast.
- An older build is still ended as today.
- `client_contract`'s missing `movie-remote` entry is left as found.
- The last companion read (about 21:09Z) was refused. The latest reading is 20:40Z.
- **Left in place:** the scratch folder `/home/privyhub/tmp_b431` (51 MB, 214 entries). It holds:
  - my Gradle and test-run outputs;
  - the mutation script and its scratch copy of `companion/` and five test folders;
  - the leftovers of old suites run with TMPDIR there.

  I deleted only the `__pycache__` folders inside my own scratch copy, right after copying. Nothing else was deleted.

## Needs

- One build for all three devices carrying DI-DO.
- **The hub: the companion's restart** for both items. No new line; 37 stay.

## This queue's files

- `companion/remote_end.py` (new)
- `companion/row_load.py` (new)
- `companion/switch.py`
- `companion/plugins/games.py`
- `PrivyHub/app/src/main/java/streaming/RemoteEnd.kt` (new)
- `PrivyHub/app/src/main/java/streaming/NativeStreamActivity.kt`
- `PrivyHub/app/src/main/java/MainActivity.kt`
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt`
- `PrivyHub/app/src/test/java/streaming/B431RemoteEndTest.kt` (new)
- `tests/b431_do/test_b431_b432.py` (new)
- `docs/memory/evidence/B431_REMOTE_END_TEARDOWN_2026-12-08.md` (new)
- `docs/memory/handoffs/QUEUE_2026-12-08DO.md` (new)
- `docs/KNOWN_ISSUES.md` (one line inserted)
- `logs/b431_git_status.txt` (new)
- `docs/memory/handoffs/SESSION_B_STATUS.txt` (one line appended)
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-08DO.md` (this, written last)

Nothing committed, nothing adopted, nothing installed. No device, no adb, no APK, no restart, no emulator.
