# SESSION B — done, 2026-12-08 DH (QUEUE_2026-12-08DH: B407-B416)

**Read line:** 01:00:50Z (12-08). **Closed about 02:51Z**, inside the 120 minutes, clear of 16:30-16:45Z.
**Record:** `evidence/B407_TRIP_FIXES_2026-12-08.md` (ten lines first, then each item, then the files by name, what the
device builds must contain, the redact check, tests and mutations). On the committed tree, HEAD `13f6720c`.

**The checks, at the start and the end:**
- Units: only `privyhub-companion` and `privyhub-diag` active among `privyhub-*`. The self-heal timer is in dry run.
- The companion: 27 lines, the same process, 0 restarts. None of them is a switch line or one of queue DF's four.
- `/status`: no active source at the start or the end (`~/b407_scratch/start_status.json`, `end_status.json`).
- The other chat's 42 commits since `ac6df7cd`: read, none undone.

**The marks** (minutes from the read line):
- B407-B410 by about 18 (mark 55).
- B411-B412 by about 13 (mark 85).
- B413-B415 by about 9 (mark 100).
- B416 by about 9.
- The whole JVM suite at 19.
- Missed: **the old suites.** A run of every folder under `tests/` used minutes 18-108 and got through 47 of 178
  folders. That was my plan mistake; only the 25 suites that load a changed file were needed, and all 25 are OK.

**Done:**
- B407-B416 as the record says, split among four helper agents, each on its own files. The main session did the checks,
  B416's START_LOCAL read-back, the suites, the redact check and the paperwork.
- New lines and properties:
  - one new hub line: `PRIVYHUB_START_LOCAL`, built off;
  - two new app properties: `debug.privyhub.offer_fresh` and `debug.privyhub.menu_redraw`.
- **Tests:**
  - new tests, three forced runs, green: hub 18, 24 and 12; JVM 10 and 7;
  - the whole JVM suite: 757, 0 failures;
  - the 25 old hub suites that cover a changed file: all OK;
  - mutations: 54 of 54 caught.

**Not done, or not shown:**
- Nothing is shown on a device.
- B407: why the 12-07 card tap went nowhere is not found.
- B408: the property is new. No app property showed the refusal's words, so none could hold it.
- B410: `/status` still waits on the overlay's network check.
- B412 is not installed.
- B413 has never been run in a live proof.
- B416 has not been run.
- The other 131 test folders were not run. None of them loads a changed file.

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
- Real contact with the outside: B412's cost run sent 5 pings to the router, one a second, and made one relay read.

**Left outside the repo (not deleted):** `~/b407_scratch/`. It holds:
- the sections, the mutation scripts and their outputs;
- the suite lists;
- the start and end status;
- `tmp/`, with the helpers' empty `tmp.*` folders and whatever the four timed-out party suites and the stopped run left
  there. Those were not cleaned by hand.
