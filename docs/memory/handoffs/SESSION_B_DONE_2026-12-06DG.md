# SESSION B — done, 2026-12-06 DG (QUEUE_2026-12-06DG: B397-B406)

**Read line:** 23:53:02Z (12-06). **Closed about 00:35Z (12-07)**, about 42 of the 120 minutes, outside the nightly
window. **Record:** `evidence/B397_SELF_STOP_AND_FIXES_2026-12-06.md` (ten lines first, then each item, then the files
by name). Ran on the committed tree, HEAD `02a08b70` ("Hub cut off during the move-anything proof: …").

**The checks:**
- **Units:** only `privyhub-companion` and `privyhub-diag` active, and the session-review timer waiting. Neither was
  restarted.
- **The companion's lines:** 27, read from its running process at the start and the end. It was the same process, with
  0 restarts. None of them is one of the four switch lines or one of queue DF's four.
- **Nobody playing:** `/status` showed no active source at the start or the end. The emulator was never started.
- **The other chat's app commits since `ac6df7cd`:** read; none undone.
- **Status at the start and the end:** `~/b397_scratch/start_status.json` and `end_status.json`.

**The marks** (minutes from the read line):
- B397 by about 7 (30).
- B398-B401 by about 12 (55).
- B402-B404 by about 21 (85).
- B405 by about 7, done by a helper alongside (110).
- B406 by about 12.
- None missed. The old suites ran to about minute 41.

**Done:** B397-B406 as the record says. The work was split with three helper agents (B397; B405; the app's B399, B403
and B404); the main session did the rest, the merge, the suites and the record.
- Hub changes sit behind their own lines: MOVIE_MOVE (B398, B400, B402) and SWITCH_SAVE_ASIDE (B401).
- App changes sit behind their properties: `movie_move`, `movie_report` / `conn_fallback` and `device_health`. The
  new `debug.privyhub.main_watchdog` is in `BuildIdentity.DEBUG_PROPERTIES`.
- B397 and B405 are tools; B405 is not installed.

**Tests:**
- New tests, three forced runs: hub 20, 14 and 18 OK ×3; JVM 4 and 14 OK ×3.
- The whole JVM suite once: 740 tests, 0 failures.
- 78 old hub suites (those covering a changed hub file): all OK.
- Mutations: 53 of 53 caught.
- Two old tests were changed where the requirement changed: B401's assertion in `b388_df`, and B398's calls in
  `B391B395DiagMoveTest`.

**Not done:**
- Nothing shown on a device: B402's 3 s, B399's buffer rule, B403's button, B404's minute and the watchdog line.
- B397's guard was never run against a live proof.
- B405 is not installed. Its gentle steps are not held for a busy device, as written.
- B406 not run.
- Not fixed, and not new with DF: the SQLite leak line.
- Not looked into: the hub's 9-10 s `/status` answers while the outside was lost.
- Under SAVE_ASIDE, a failed move's kept save is not offered at a next start.

**Kept as they were:**
- nothing adopted, installed or committed;
- no config, drop-in or unit touched, and no restart;
- no adb, no device, no device APK;
- no sudo, no nft;
- the Opal untouched;
- no pairing made or removed;
- no second companion;
- nothing reverted, stashed, reset or checked out.
- Read-only contact with the live hub: the checks, one guard smoke run (reads only), and one self-heal `--show` (one
  ping to the router, one lookup, one read of the relay).

**Left outside the repo (not deleted):** `~/b397_scratch/`: the helpers' sections, the mutation scripts and outputs, the
guard's smoke folder, the suites' outputs, and TMPDIR. That includes one temp folder a helper's hung first test run
left (`tmp/b397_41a1g5os`) and whatever temp folders the old suites left.

**Files:** as listed at the end of the record. `logs/b397_git_status.txt` (30 entries; `logs/` is ignored by git) holds
the tree's status before this file.
