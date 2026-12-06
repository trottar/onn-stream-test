# SESSION B — done, 2026-12-05 DE (QUEUE_2026-12-05DE: B383-B387)

**Read line:** 05:57:36Z on 12-06 (00:57 Eastern), the user's "Try again". The first read at 03:12:42Z was answered
only "there isn't time before the hub's nightly window" by the prompt's 03:00-05:30Z rule. **Closed about 06:09Z**,
about 12 of the 45 minutes. **Record:** `evidence/B383_SWITCH_BAR_AND_REBUILDS_2026-12-05.md` (ten lines first, then
the files by name). Ran on an uncommitted tree at the user's word: HEAD `e7cc1dbf` + queues DB, DC, DD + session A's
proofs 2-5 + the prompt files.

**The checks before anything:**
- **Units:** only `privyhub-companion` and `privyhub-diag` running; `privyhub-session-review.timer` waiting.
- **The companion's lines,** read from its running process's environment: **27**, none of `PRIVYHUB_SWITCH_INFLIGHT`,
  `SAVE_ASIDE`, `ONE_CALL` or `WARM`.
- **The tree:** `git status --short` was exactly `logs/b378_git_status.txt`'s list plus `SESSION_B_DONE_2026-12-05DD.md`,
  `SWITCH_3S_PROOF_4` and `SWITCH_3S_PROOF_5`; HEAD `e7cc1dbf`.
- **Nobody playing:** no runner (the status's `active_source` empty) and no emulator process.
- **The other chat's commits:** `git log ac6df7cd..HEAD` read; none undone.
- **Start status and hashes** in `~/b383_scratch/start_status.txt` before anything else; the end's in
  `end_status.txt`.

**The marks** (minutes from 05:57:36Z):
- The queue was not in the repo, so it was saved unchanged from the prompt first.
- Reading before the first edit about 4 minutes (8 allowed).
- B385 built with its tests about minute 4 (20). B383 and B384 about minute 7 (32). B386 read by about minute 9 (40).
  B387 about minute 9.
- None missed.

**Done:**
- B385, B383 and B384 in the app, each behind its own property, on unless `0`, all three in
  `BuildIdentity.DEBUG_PROPERTIES`:
  - B385: `debug.privyhub.one_rebuild`.
  - B383: `debug.privyhub.hand_notice`.
  - B384: `debug.privyhub.not_owner_notice`.
- B386 read only; no code changed.
- B387: insertions only in `SWITCH_3S_PROOF_TASK.md`, marked "Queue DE (inserted)".
- `KNOWN_ISSUES.md`: one line inserted (checked: 0 lines removed).
- **Tests:** the new `B383SwitchBarAndRebuildsTest` 11 tests ×3 forced (`--rerun`), all OK; the whole JVM suite once,
  95 classes and 694 tests, 0 failures (the old suites for the changed files are in it).
- **No hub file changed,** so no hub suite (`companion/` and `tests/` untouched since the start, by mtime).

**Not done:**
- No mutation runs: not asked, and skipped for the time.
- No device run. The menu's first frame (B383), a real codec's release and the media server's (B385), and B384 on a
  live move are only shown on a device: proof task part one and part two.

**Kept to:**
- No config, flag or drop-in of the live hub changed; no unit restarted (the companion's pid the same at the start and
  the end).
- No adb, the emulator not started, nothing installed, no device APK built (JVM compile and tests only).
- No sudo, no nft; the Opal untouched; no pairing made or removed; no second companion.
- Nothing reverted, stashed, reset, checked out or committed. Nothing adopted.

**Redact check:** 421 lines (this queue's added files, its inserted lines in the proof task and KNOWN_ISSUES, the
decoder's added lines) against addresses, MACs, URLs, SSIDs, serials, 12-hex ids, home paths, game files and keys:
no hits.

**Left outside the tree, not deleted:** `~/b383_scratch`, holding:
- the start and end status and hashes;
- the test runs' output;
- the redact input;
- copies of the proof task and KNOWN_ISSUES as they were before the insertions;
- the Gradle temp dir (`tmp/`).

**The tree at the end:** as at the start plus this queue's files: `AvcLowLatencyDecoder.kt` modified (first touched
here), `B383SwitchBarAndRebuildsTest.kt`, `B383_SWITCH_BAR_AND_REBUILDS_2026-12-05.md`, `QUEUE_2026-12-05DE.md`, and
this file. `logs/b383_git_status.txt` is git-ignored, as `logs/b378_git_status.txt` was. The earlier untracked files
hash the same as at the start.
