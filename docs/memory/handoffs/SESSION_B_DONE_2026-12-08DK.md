# SESSION B — done, 2026-12-08 DK (QUEUE_2026-12-08DK: B424-B427)

**Read line:** 17:36:09Z (12-08). **Closed about 17:55Z**, inside the 90 minutes and clear of 16:30-16:45Z.

**The marks:**
- the reading: done by about 17:42;
- B424: by about 17:42 (mark 18:26);
- B425 and B427: by about 17:50 (mark 18:41);
- B426: after them.

None was missed.

**Record:** `evidence/B424_MOVE_TO_FAST_2026-12-08.md`. It holds:
- the eight lines;
- per item: the evidence, the cause, what is built and behind what, and what is not shown;
- each move's stages against the stages they would now have;
- the files by name;
- what one build must carry for queues DI, DJ and DK, and what the hub needs;
- the second sitting's script, whole, with the new names;
- the tests and the redact check.

**The checks, at the start and the end:**
- HEAD `51195656`, "Ready for the second sitting: …"; `git status --short` empty at the start.
- The companion: 36 lines at the start and 36 at the end, with the nine of `move-on.conf`.
  - The same process, since 10:15:16Z, with 0 restarts.
  - The drop-in was not touched: no file in it is newer than this queue's file.
- The units as expected: link-watch, the session-review timer, and the self-heal timer (dry run).
- The other chat's commits since `ac6df7cd` were read; none was undone.

**Done:**
- **B424, the hub:** `move_fast.py`, under SWITCH_SAVE_ASIDE, ONE_CALL and WARM (already live as trial lines):
  - the menu stop is held warm while another device can take the game;
  - the move's pause and hold run inside it, and its save runs beside it;
  - the join re-aims the pads.
- **B424, the app:** the TV box's decoder is warmed once as a target (`debug.privyhub.move_fast`). The poll stays at
  1 s.
- **B425:** a default name is shown by its class word:
  - on the hub, behind the new line `PRIVYHUB_CLASS_NAMES=1` (built off);
  - in the app, under `debug.privyhub.class_names`, with the form sent on the poll.
- **B426:**
  - the cause the evidence singles out: presses queued behind menu reads that were not getting through while the
    phone's path kept changing;
  - built: the reads on their own thread (`debug.privyhub.tap_lane`), and the menu minute's counters (under
    `device_health`).
- **B427:** one banner, under `movie_move`:
  - no label over the small picture beside the row, on every class;
  - no empty dark box.

**Tests:**
- new hub tests: 25, three forced runs, green;
- new JVM tests: 15, three forced runs (`--rerun`), green;
- the whole JVM suite once: 815 tests, 0 failures;
- the old hub suites that load `games.py` or `switch.py`: 58, once, all OK;
- one old JVM line changed: B419's handheld label;
- no hub mutations.

**Redact check:** clean over the diff's added lines, the new files, the queue and the record. The only hits:
- the app's own default name, in `ClassNames.kt` and `test_b425_class_names.py`, which is B425's subject;
- the words "SSID and password" in the record's own redact section.

One real device name, used in two tests as a "given name" example, was replaced with a made-up one before the final
runs.

**Not done, or not shown:**
- Nothing is shown on a device. The milliseconds are only estimates from the rows.
- The hub needs the companion's restart, for B424 and for queue DI's hub part, and the new line for B425's words.
- A move more than 50 s after its device left the game stays cold.
- Nothing is built for a movie's 5.8 s to the TV.
- The TV box's first-stream cost past its decoder is not split (it needs the TV's logcat).
- Why the phone's path changed about once a minute is not found.

**Kept as they were:**
- nothing adopted, installed or committed;
- no config, drop-in or unit touched, and no restart;
- no adb, no device, no device APK;
- no sudo, no nft;
- the Opal untouched;
- no pairing made or removed;
- no second companion;
- the emulator not started;
- nothing reverted, stashed, reset or checked out.

**Left outside the repo:** `~/b424_scratch/`: the analysis and redact scripts, the old suites' results and the
TMPDIR.
