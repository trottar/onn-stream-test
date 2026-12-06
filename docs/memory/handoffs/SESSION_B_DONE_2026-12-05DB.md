# SESSION B — done, 2026-12-05 DB (QUEUE_2026-12-05DB: B365-B371)

**Read line:** 19:39:59Z (14:39 Eastern; outside 03:45-05:30Z). **Closed 20:40Z.** Limit 150 minutes (to 22:09:59Z);
about 60 used. **Record:** `evidence/B365_SWITCH_LAST_SECONDS_2026-12-05.md` (ten lines first, the budget table).
The proof's task: `handoffs/SWITCH_3S_PROOF_TASK.md`, amended (43 lines inserted, none removed; not run).

**The marks** (minutes from 19:39:59Z): first edit about minute 3 (15 allowed); B365 and B366 built with their tests
about minute 7 (45 allowed); B367 and B368 about minute 13 (85 allowed); B369 and B370 about minute 17 (130 allowed);
B371 about minute 27. Then the mutations, the runs, the old suites (about 35 minutes) and the paperwork. None missed.

**Checked first:** only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer (installed,
waiting). **Twenty-seven** `PRIVYHUB_*` lines, read from the companion's unit (none of INFLIGHT, SAVE_ASIDE, ONE_CALL
or WARM). The companion started at 14:27:41 Eastern. `git status --short` clean; HEAD `e7cc1dbf`. Nobody playing.
`git log` since `ac6df7cd` was read (the other chat's G6 builds, queues CT-DB, the proofs); nothing undone.
**At the close:** the same companion process and start time (no restart), 27 lines, 27 drop-ins, the same three user
units (no system `privyhub-*` unit), nobody playing (`active` False), no emulator process, HEAD unchanged.

**Rules kept:** no config, flag or drop-in of the live hub changed; no unit restarted; no adb to any real device;
nothing installed; no device APK built (JVM compile and tests only); no sudo, no nft; the Opal untouched; no pairing made
or removed; no second companion. **The emulator was not started:** B365 and B366 need a second paired device pulling the
game away, and B367-B370 need the hub's WARM line on, which this queue does not allow. **Absent, the hub is tonight's:**
- the take-over branch runs only under INFLIGHT;
- the warm start, its gate, the step and the fall-back's hub half exist only in `Warm`, which exists only with WARM and
  SAVE_ASIDE;
- the ready reads the stream's status as before when there is no `Warm`, and `resumed()` is called only with one;
- the two sound senders read `_warm_restart`, which only the warm re-aim sets (False otherwise: tonight's counters).

**App:** three new properties, each on unless `0` and listed in `BuildIdentity.DEBUG_PROPERTIES`:
`debug.privyhub.quiet_read` (B365), `debug.privyhub.warm_tick_ms` (B369, 250 ms; `500` puts it back) and
`debug.privyhub.warm_fall_back` (B370). The fast tick and the fall-back act only when the hub's start answer says `warm`.

**Redact check** (addresses, MACs, links, 16+-hex strings, home paths, the companion's and the stream's ports, SSIDs,
keys, tokens, serials, e-mail addresses, game file names), run over every added line of the diff and the new files
(1,383 lines, including the record and the task's insertions): nothing. The tests use DA's documentation-range addresses
by name and an overlay address built from an integer. Devices and games are made up ("Tablet", "Phone", "g-one",
"g-two").

**Tests:**
- Hub `tests/b365_switch_last_seconds` (23 tests), three runs, OK. JVM `B365SwitchLastSecondsTest` (6 tests), three runs,
  OK.
- **Mutations:** 19 hub hooks and 6 app hooks mutated out, each caught. Each anchor matched once; each file was restored
  and compared byte for byte.
  - One hub mutant first deadlocked the suite. That counts as caught; its anchor was then moved outside the lock, and it
    failed as expected.
  - One sound check was too loose. It was tightened, and the original code passed it, before the mutation that counts.
- **The whole JVM suite: 647 / 647**, run after the last app change (646 / 646 before the two properties).
- **Old suites that cover a changed file, once:** 88 folders, all OK (the skips as before). `stall_resume_speed` was run
  again by hand (7 OK), because it prints after its "OK".
- `tests/b359_switch_three_seconds/test_b362_warm.py` (DA's): its stand-ins and four tests were updated to the new
  order. The video's destination is now set at a keyframe, the floor is a real LAN level, and a step up waits for the
  resume. Each change is listed in the record; no assertion was dropped.

**Left outside the tree, not deleted:** the scratch folder `~/b365_scratch` (7.0 MB). It holds the runners, both
mutation scripts and their file copies, the JVM and suite logs, the redact input, and a copy of DA's test file from
before its update. Its `tmp/` holds 254 entries the suites left (TMPDIR pointed there, on the main disk).
`PrivyHub/app/build/` holds the JVM build (git-ignored). DA's `~/b359_scratch` is as DA left it.

**Logs:** `logs/b365_git_status.txt`; one line in `handoffs/SESSION_B_STATUS.txt`; one `KNOWN_ISSUES.md` insertion.
Nothing adopted; nothing committed.
