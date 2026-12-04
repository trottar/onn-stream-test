# SESSION B — done, 2026-12-04 CR (QUEUE_2026-12-04CR: B323-B328; read line about 00:56Z, limit 03:45Z)

**Finished:** about 02:20Z, inside the 180 minutes and before the nightly window. **Record:**
`evidence/B323_LAST_FROZEN_RETURN_AND_LADDER_2026-12-04.md`.

**The marks** (minutes from the read line):
- B323 with its tests and the ten cases by about minute 30 (01:26Z).
- B324 and B325's rule with their tests, and B326 read and said, inside their marks.
- B327 read and B328 written after.
- No mark missed.

**Checked first:**
- Only `privyhub-companion`, `privyhub-diag` and the session-review timer active.
- **Twenty-one** `PRIVYHUB_*` lines, read; read again at the close: 21.
- `git status --short` clean but for the prompt files.
- Nobody playing (`active` and `paused` false; again at the close).
- The live companion's process the same from start to end (up since 23:25:29Z).

**Rules kept:**
- No config, flag or drop-in of the live hub changed; no unit restarted.
- **No adb to the onn or the tablet**; nothing installed on either; no device APK.
- Two x86_64 test builds, the emulator only:
  - `f36aeef5…` (the gate only);
  - `756ce54b…` (the gate and the software decoder on the second RESUME).
  - Both built after the library's hash matched `AAR_PIN`.
- No sudo, no nft; the Opal untouched; no second companion.
- **The emulator under CM's rules:**
  - each run was ended Don't Save (`cr2_end.py` where a driver left a game up);
  - no save written; no `debug.privyhub.*` property set;
  - it is off, and its adb server stopped.
- Redact check OK over the diff's added lines, the new files, the record and KNOWN_ISSUES.

## Items
- **B323:**
  - Built: the clean start, the decoder count, and the software decoder on the second RESUME after two codes.
  - Tests: JVM 10, three runs.
  - Ten "twice in ten seconds" cases: 8 by themselves, 1 by one RESUME, 1 by a second RESUME; **none frozen**.
  - The gate's wait was 0 ms in all ten. Its waiting path is shown only by the tests.
  - Three emulator first starts stuck before any return, one on session A's own 12-03 build; counted apart.
- **B324:** `PRIVYHUB_CLIENT_PAUSE_EXIT=1`; tests 12 from that night's rows, three runs. Not live.
- **B325:** `PRIVYHUB_LADDER_CLIMB=1`; tests 16, three runs; absent = HEAD on B233's sessions. `LADDER_CLIMB_ON_TASK.md` written, not run.
- **B326:** read and said. `debug.privyhub.pad_unbuffered=1` built (tests 4, three runs); not shown on a device.
- **B327:** yes, something differs: 6b7a1d66 ran the tablet's streams through the in-app overlay.
- **B328:** `RETURN_PROOF_2_TASK.md` written, not run.
- **Tests:**
  - The whole JVM suite once: 533, 1 failure. `B238BuildIdentityTest`'s property list lacked the new property; it was added, and B238, B307, B319, B323 and B326 then ran twice more, OK.
  - The hub's old suites covering a changed file once: all pass but `b71_disc_swap` (fails the same at HEAD, CO).
  - `step_in_place` failed once and passed alone.
  - `b178_score_kind` (737 s) and `stall_resume_speed` hit the script's 600 s bound and passed alone.

## Not done
- B323 shown on a device or with the hub's half on: `RETURN_PROOF_2_TASK.md`.
- B324, B325 and B326 shown live.
- Why the emulator's first starts at 4000 stick.

## Left outside the tree (nothing deleted by hand)
- `~/privyhub_toolchains/tmp/`:
  - the `cr2_*` drivers and results;
  - two test APKs;
  - the `cr_*` logs and suite lists;
  - `cr_tmp/` (the helper's scripts, 72 K).
- In the live logs: the emulator's streams, as in CM-CQ.

## Paperwork
The record; five KNOWN_ISSUES insertions; `logs/b323_git_status.txt`; one line in `SESSION_B_STATUS.txt`; this file, last.
Nothing adopted; nothing committed.
