# SESSION B — done, 2026-12-05 DD (QUEUE_2026-12-05DD: B378-B382)

**Read line:** 00:20:57Z on 12-06 (19:20 Eastern; outside 02:15-05:30Z). **Closed about 00:35Z**, about 14 of the 80
minutes. **Record:** `evidence/B378_SWITCH_CLOSE_AND_ASKS_2026-12-05.md` (ten lines first, then the files by name).
Ran on an uncommitted tree at the user's word: HEAD `e7cc1dbf` + queue DB + queue DC + session A's proof 2 and proof 3
records + the prompt files.

**The marks** (minutes from 00:21Z): the queue was not in the repo, so it was saved unchanged from the prompt first.
First edit about minute 3 (10 allowed). B378 built with its tests about minute 6 (25). B379 and B380 about minute 6
(45). B381 read by about minute 11 (60). B382 about minute 12. Then the mutations, the runs, the record and the
paperwork. None missed.

**Checked first:** only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer (installed,
waiting); no system `privyhub-*` unit. **Twenty-seven** `PRIVYHUB_*` lines were read from the companion's environment;
none of INFLIGHT, SAVE_ASIDE, ONE_CALL or WARM. The companion started 17:53:30 Eastern, after proof 3's own close. The
`git status --short` was exactly `logs/b372_git_status.txt`'s list plus `SESSION_B_DONE_2026-12-05DC.md` and
`SWITCH_3S_PROOF_3_2026-12-05.md`, and HEAD was `e7cc1dbf`. Nobody was playing (`active` false, no pid). The `git log`
since `ac6df7cd` (28 commits) was read, and nothing was undone. The status, the sha256 of `git diff HEAD` and the
untracked files' hashes were written to `~/b378_scratch/start_status.txt` before anything else, and again at the end
(`end_status.txt`).

**At the close (00:34Z):** the same companion process and start time (no restart), 27 lines, the same units, nobody
playing, no emulator process, HEAD unchanged. The files changed since the start are only this queue's (listed in the
record). Every other file has the same hash.

**Rules kept:** no config, flag or drop-in of the live hub changed; no unit restarted; no adb to any device; nothing
installed; no device APK built (JVM compile and tests only); no sudo, no nft; the Opal untouched; no pairing made or
removed; no second companion; the emulator not started. Nothing reverted, stashed, reset, checked out or committed.
**No hub file changed.** The app's three new properties are each on unless `0`, and each is listed in
`BuildIdentity.DEBUG_PROPERTIES`: `debug.privyhub.notice_close` (B378), `debug.privyhub.ask_give_way` (B379), and
`debug.privyhub.join_look_ms` (B380; `0` or `250` = tonight's).

**Redact check:** run over every added line of `git diff HEAD` plus this queue's new files (1,559 lines). It looked for
addresses, MACs, links, 16+-hex strings, home paths, the companion's port, SSIDs, keys and tokens, serials, the
emulator's serial form, e-mail addresses, game file names and sign-in hosts. Result: nothing. The only hits were the
identifier `teardownToken` and the word "SSID" in the rules' own text.

**Tests:** JVM `B378SwitchCloseAndAsksTest` (16), three runs forced with `--rerun`: OK. **7 mutations, all caught.**
The first pass restored files by rename, which the build's file watch missed, so 4 tests failed on a stale constant.
That was found and fixed with a forced compile, and every mutation was run again with in-place restores and a forced
compile each: all caught, each file byte-equal after. **The whole JVM suite: 683 / 683**, after the last change. One
old assertion was updated: `B321LineAndLedgerTest` counts four decoder closes now (B378's off-main stop), not three. No
hub suite was needed (no hub file changed).

**Left outside the tree, not deleted:** `~/b378_scratch`. It holds the start and end status and hashes, the mutation
script and both passes' results, the JVM logs, the redact input, the copies from before of the task, KNOWN_ISSUES,
the status file and B321's test, and `tmp/` (TMPDIR for Gradle). `PrivyHub/app/build/` holds the JVM build
(git-ignored; its old test-result XMLs were removed before the whole-suite count).

**Logs:** `logs/b378_git_status.txt`; one line in `handoffs/SESSION_B_STATUS.txt`; one `KNOWN_ISSUES.md` insertion
(insertions only, checked against a copy). Nothing adopted; nothing committed. Commit tomorrow, together with queues DB
and DC and the proofs.
