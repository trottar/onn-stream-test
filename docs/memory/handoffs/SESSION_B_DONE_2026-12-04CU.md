# SESSION B — done, 2026-12-04 CU (QUEUE_2026-12-04CU: B336-B339; read line 22:29Z, limit 23:59Z)

**Finished:** about 22:38Z (minute 9), inside the 90 minutes and outside the nightly window.
**Record:** `evidence/B336_MOVE_SECOND_HALF_2026-12-04.md`.

**The marks** (minutes from the read line): reading done and the first edit at about minute 2; B336 built with its
tests by about minute 4; B337 by minute 4 (its test is in B336's file); B338 by minute 6; B339 by minute 7. None missed.

**Checked first:** only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer. **Twenty-one**
`PRIVYHUB_*` lines, read (no cast line); 21 again at the close, and `status` still without `cast`. `git status --short`
clean (the prompt files are ignored). Nobody playing (`active` and `paused` false), and the same at the close. `git
log` since `ac6df7cd` read (G6-ARM64, G6-PHONE1, G6-PHONE2 and their builds, the next-build sitting, queue CT, B332-B335,
the proof part one); nothing of it undone; no app file touched.

**Rules kept:** no config, flag or drop-in of the live hub changed; no unit restarted; no adb to any device; nothing
installed; no APK built; the emulator not used; no sudo, no nft; the Opal untouched; no second companion. Everything new
is behind `PRIVYHUB_CAST=1` (absent: `cast` is never imported, and the launch's two new branches need it). No address,
title, game id or path in any record or row (the new rows tested for it).

**Done:**
- B336: `companion/cast.py` (`join`), `companion/plugins/games.py` (`_cast_join`, the busy line in words). New
  `tests/b336_move_join` 15 tests, three runs OK; the old answer put back fails 5 of them (both directions).
- B337: slot 0 is the hub's scratch; the hash test is in B336's file.
- B338: `handoffs/CAST_PROOF_TASK.md`, insertions only (37 lines added, 0 removed), not run.
- B339: two tests fixed (`tests/b71_disc_swap/test_b71.py`, `tests/input_hold_b8/test_hold_ownership.py`); both had
  failed the same on an untouched HEAD (a temporary git worktree, removed afterwards with `git worktree remove`).
- Covering suites (34 that load `games.py` or `cast`), once: 32 OK + the two of B339; both OK after B339.
- Redact check: all OK but `tests/b71_disc_swap/test_b71.py`, which already failed the check at HEAD; the lines I
  added pass it.
- `KNOWN_ISSUES.md` 3 lines inserted; `logs/b336_git_status.txt`; `SESSION_B_STATUS.txt` one line.

**Not done:** nothing on the hub with the flag; the join is shown only by tests. Session A's "Again: cases 7, 8
and 9" is the proof.

**Left on disk, not deleted:** `~/tmp_b336` (the runs' TMPDIR on the main disk): 199 temporary folders the old suites
left there (they don't clean up after themselves), the suite list and results, and the proof task's copy from before.
