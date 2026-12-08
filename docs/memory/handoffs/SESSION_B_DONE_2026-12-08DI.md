# SESSION B — done, 2026-12-08 DI (QUEUE_2026-12-08DI: B417-B422)

**Read line:** 06:39:10Z (12-08). **Closed about 06:55Z**, inside the 120 minutes, clear of 16:30-16:45Z.
**Record:** `evidence/B417_MOVIE_LIKE_A_GAME_2026-12-08.md`. It holds:
- the ten lines;
- each item;
- the files by name;
- what the device builds must contain;
- the second sitting's script;
- the tests, mutations and redact check.

**The checks, at the start and the end:**
- HEAD `56a84f28`, "Moving on for a sitting: …"; `git status --short` empty at the start.
- The companion: 36 lines at the start and 36 at the end, with the nine of `move-on.conf`. The same process
  (pid unchanged) and 0 restarts. The drop-in was not touched.
- Units: the companion, diag, the session-review timer and the user's link watch; the self-heal timer (system) in
  dry run.
- `/status`: no active source, no runner, at the start and the end.
- The other chat's commits since `ac6df7cd`: read, none undone.

**The marks** (minutes from the read line):
- the reading, by about 10;
- B417-B418 by about 15;
- B419 by about 17;
- B420-B422 by helpers, back by about 14;
- the whole JVM suite at about 15.
None was missed.

**Done:** B417-B422 as the record says.
- Main session: B417-B419, the checks, the suites, the mutations and the paperwork.
- Helpers: one for B420, one for B421-B422, each on its own files.
- New lines and properties:
  - no new hub line;
  - one new app property, `debug.privyhub.pad_keeps_surface`;
  - B417-B419 under `debug.privyhub.movie_move` and `PRIVYHUB_MOVIE_MOVE`;
  - B421 under `device_health`, `overlay_in_app` and the setting, and `movie_report`.
- **Tests:**
  - new tests, three forced runs, green: hub 21; JVM 16, 7 and 7;
  - the whole JVM suite: 787, 0 failures;
  - the 58 old hub suites that load a changed hub file: all OK;
  - hub mutations: 9 of 9 caught.

**Not done, or not shown:**
- Nothing is shown on a device.
- The hub's B417/B418 code runs only after the companion's next restart (not done here).
- B417: a one-TV Move to still says the TV's name for a movie, where a game says "TV".
- B420: what took the handheld's window for 9.1 s on 12-08 is not found.
- B421: the TV box's own connection is still not started while the Tailscale app is up and the hub answers; that is
  the user's decision. `conn_fallback`'s TV default is unchanged.
- B422: nothing removable without a new line (the TV's read speed; its first stream's warm-up).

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

**Left outside the repo (not deleted):** `~/b417_scratch/`. It holds:
- the suite lists and outputs, the mutation script and its output;
- the helpers' sections;
- `MainActivity.kt.before`;
- `tmp/`, which holds the B421 helper's 41-MB test copy and its run logs.
