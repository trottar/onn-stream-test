# SESSION B — done, 2026-12-08 DJ (QUEUE_2026-12-08DJ: B423)

**Read line:** 08:19:25Z (12-08). **Closed about 08:23Z**, inside the 60 minutes, clear of 16:30-16:45Z.
**Record:** `evidence/B423_MOVIE_STOP_BOX_2026-12-08.md`. It holds:
- the six lines;
- the game's END box, written down;
- what was built;
- what is not shown;
- the files by name;
- what one build must carry for queues DI and DJ;
- the second sitting's script, whole and corrected;
- the tests and the redact check.

**The checks, at the start and the end:**
- HEAD `5cc1dda9`, "Queue DI: …"; `git status --short` empty at the start.
- The companion: 36 lines at the start and 36 at the end, with the nine of `move-on.conf`. The same process, 0
  restarts. The drop-in was not touched.
- Units as expected.
- Active source: none at the start, "None" at the end.
- The other chat's commits since `ac6df7cd`: read, none undone.

**Done:** B423, one change, under `debug.privyhub.movie_move`, with no hub change and no new property.
- Tests:
  - the new JVM class: 13 tests, three forced runs, green;
  - the whole JVM suite: 800 tests, 0 failures;
  - no old hub suite loads a changed file;
  - no hub mutations.

**Not done, or not shown:**
- Nothing is shown on a device.
- Queue DI's hub part still needs the companion's next restart (not done here).
- STOP's box uses the targets read at most 10 s before.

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

**Left outside the repo:** `~/b423_scratch/`.
