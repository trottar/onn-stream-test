# SESSION B — done, 2026-12-05 DC (QUEUE_2026-12-05DC: B372-B377)

**Read line:** 22:04Z (17:04 Eastern; outside 01:30-05:30Z). **Closed about 22:20Z**, about 16 of the 150 minutes.
**Record:** `evidence/B372_TV_CASTS_AND_STALLS_2026-12-05.md` (ten lines first, then the files by name). Ran on an
uncommitted tree at the user's word: HEAD `e7cc1dbf` + queue DB + session A's proof 2 record + the prompt files.

**The marks** (minutes from 22:04Z): first edit about minute 1 (15 allowed), after saving the queue unchanged from the
prompt; B372 built with its tests about minute 2 (30 allowed); B373 and B374 about minute 8 (80); B375 about minute 8
and B376 (no code: the reason from the code) about minute 9 (125); B377 about minute 9. Then the mutations, the runs,
the old suites and the paperwork. None missed.

**Checked first:** only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer (installed,
waiting); no system `privyhub-*` unit. **Twenty-seven** `PRIVYHUB_*` lines read from the companion's environment
(PRIVYHUB_SWITCH and FAIL_FAST among them; none of INFLIGHT, SAVE_ASIDE, ONE_CALL, WARM). The companion started
16:53:43 Eastern. `git status --short` was exactly queue DB's files (`logs/b365_git_status.txt`), DB's done note,
proof 2's record and the two prompt files; HEAD `e7cc1dbf`. Nobody playing (`active_source` none, no runner). The
`git log` since `ac6df7cd` (28 commits: the other chat's G6 builds, queues CT-DB, the proofs) was read; nothing undone.
The status, the sha256 of `git diff HEAD` and the untracked files' hashes were written to `~/b372_scratch/start_status.txt`
before anything else, and again at the end (`end_status.txt`).
**At the close (22:18Z):** the same companion process and start time (no restart), 27 lines, the same user units,
nobody playing, no emulator process, HEAD unchanged. Every file that is not this queue's has the same hash, or no change
since the start.

**Rules kept:** no config, flag or drop-in of the live hub changed; no unit restarted; no adb to any device; nothing
installed; no device APK built (JVM compile and tests only); no sudo, no nft; the Opal untouched; no pairing made or
removed; no second companion; the emulator not started. Nothing reverted, stashed, reset, checked out or committed.
**Absent lines:** on the hub, only B372 changes, at the companion's next restart: the `cast-targets?all=1` list and a
cast-only device's own Switch here. That is the queue's one exception, in the kept line's own code. Everything else is
under INFLIGHT / WARM or in the app.

**App:** two new properties, each on unless `0`, listed in `BuildIdentity.DEBUG_PROPERTIES`:
`debug.privyhub.stall_ask` (B373) and `debug.privyhub.owner_poll` (B375).

**Redact check:** run over every added line of `git diff HEAD` plus this queue's new files (1,618 lines). It looked for
addresses, MACs, links, 16+-hex strings, home paths, the companion's port, SSIDs, keys, tokens, serials, the emulator's
serial form, e-mail addresses, game file names and sign-in hosts. Result: nothing. The only hits were the word "SSID"
in the rules' own text (the prompt files and the queue). The tests use made-up devices and games.

**Tests:**
- Hub `tests/b372_tv_casts_and_stalls` (11 tests): three runs, OK.
- JVM `B372TvCastsAndStallsTest` (20 tests): three runs, OK, each forced with `--rerun` (the first plain runs were
  Gradle's "up to date", so they were not counted).
- **Mutations:** 13, each anchor matched once, each file restored and compared byte for byte. Hub: 3 of 3 caught. App:
  9 of 10 caught. The 10th was a redundant line (every path to it was already a WAIT); it was removed, and the tests
  were run again.
- **The whole JVM suite: 667 / 667**, after the last app change.
- **Old suites that cover a changed file, once:** `b114_party_minigame_hang`, `b346_switch`, `b352_switch_fail_fast`,
  `b356_switch_inflight`, `b357_switch_fast`, `b359_switch_three_seconds`, `b365_switch_last_seconds`,
  `client_contract`, `b332_cast`, `b343_cast_targets`: all OK.
  - `b346_switch`: one assertion was updated to B372 (the older PrivyHub is now a target with `switch: 0`). That is
    the intended change, and it is listed in the record.

**Left outside the tree, not deleted:** `~/b372_scratch`. It holds the start and end status, the mutation script, its
file copies and results, the JVM and suite logs, the redact input, the task's and KNOWN_ISSUES' copies from before, and
`tmp/` (TMPDIR for the suites). `PrivyHub/app/build/` holds the JVM build (git-ignored).
`tests/b372_tv_casts_and_stalls/__pycache__/` is git-ignored.

**Logs:** `logs/b372_git_status.txt`; one line in `handoffs/SESSION_B_STATUS.txt`; one `KNOWN_ISSUES.md` insertion
(insertions only, checked against a copy). Nothing adopted; nothing committed. Commit tomorrow, together with queue DB
and the proofs.
