# SESSION B — done, 2026-12-04 CT (QUEUE_2026-12-04CT: B332-B335; read line 20:56Z, limit 23:56Z)

**Finished:** about 21:24Z (minute 28), inside the 180 minutes and outside the nightly window.
**Record:** `evidence/B332_CAST_AND_OWNERSHIP_2026-12-04.md`.

**The marks** (minutes from the read line): the first edit at about minute 4; B332 built with its tests by about
minute 11; B333 by minute 16; B334 by minute 19; B335 by minute 21; the emulator's showing by minute 25. None missed.

**Checked first:** only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer. **Twenty-one**
`PRIVYHUB_*` lines, read; 21 again at the close. `git status --short` clean (the prompt files are ignored). Nobody
playing, and the same at the close. The companion was the same process throughout (up since 16:27:15Z). `git log`
since `ac6df7cd` read (G6-ARM64, G6-PHONE1, G6-PHONE2); nothing of it undone. The handheld bar's stacked layout was
left alone: Move went into END's dialog instead of a fifth bar button.

**Rules kept:**
- No config, flag or drop-in of the live hub changed; no unit restarted.
- No adb to a real device, nothing installed on one, no device APK. One x86_64 test build (`98703cde…`) went on the
  emulator only.
- The emulator ran under CM's rules: nobody playing, no game started, no save; it is off and its adb server stopped.
- No sudo, no nft; the Opal untouched; no second companion.

## Items
- **B332:** built, hub tests 31 ×3.
- **B333:** built, JVM 9 ×3, shown absent in the emulator.
- **B334:** built, hub 10 ×3, JVM 3 ×3.
- **B335:** `handoffs/CAST_PROOF_TASK.md` written, not run.

## Tests
- The whole JVM suite once: 572, 0 failures.
- The hub's 48 older suites that cover a changed file, once: 46 pass. The two failures (`b71_disc_swap`,
  `input_hold_b8`) are the same on an untouched copy of HEAD.

## Not done
- Anything with the flag on against the live hub (B335 part one).
- The TV box, the phone and the tablet (B335 part two).
- END's dialog in the emulator (it needs a running game).

## Left outside the tree (nothing deleted by hand)
- `~/privyhub_toolchains/tmp/ct/`: the suite lists, `run_old.sh`, the logs, and `base/` (a 15 MB code copy of HEAD
  for the comparison).
- `~/privyhub_toolchains/tmp/ct_b333_x86_64.apk` and `ct_show.py`.
- The emulator's app is now the CT test build.

## Paperwork
The record; three KNOWN_ISSUES insertions; `logs/b332_git_status.txt`; one line in `SESSION_B_STATUS.txt`; this
file, last. Nothing adopted; nothing committed.
