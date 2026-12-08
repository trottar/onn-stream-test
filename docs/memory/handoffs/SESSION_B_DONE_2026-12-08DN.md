# SESSION B — done, 2026-12-08 DN (QUEUE_2026-12-08DN: B430)

**Read line:** 20:02:39Z (12-08). **Closed about 20:09Z**, inside the 45 minutes and clear of 16:30-16:45Z.

**Record:** `evidence/B430_ROWS_HOLD_STILL_2026-12-08.md`. It holds:
- the six lines;
- the counters' minutes beside what they should now read;
- the cause read from the code;
- what is built and behind what;
- what is not shown;
- the files by name;
- what one build must carry for queues DI-DN, and what the hub needs;
- the tests and the redact check.

**The checks, at the start and the end:**
- **Start:**
  - HEAD `068a2c9b` ("All three devices on the Queue DM build; hub restarted"), with "Queue DM" at `f992e86c` / `1f50d53a`;
  - `git status --short` empty.
- **The companion:**
  - 37 `PRIVYHUB_` lines in the process's environment at the start and at the end;
  - the same process since 19:54:27Z, with 0 restarts;
  - one companion;
  - no drop-in file newer than this queue's file;
  - the drop-ins and the running hub not touched.
- **The units as expected:** link-watch (user), the session-review timer (user), the self-heal timer.
- **The other chat's commits:** 60 since `ac6df7cd` (counted; the B429/DM ones read in the code). None was undone.

**Done:** B430, in the app only, under `debug.privyhub.movie_move`.
- **The cause:** queue DM's `rowMenuCardLeaves()` ran at every poll while a game was active and not playing here. It blanked the rows' compare, so every row was made again once a second. The TV read 60 of 60 in the minute to 19:59:52Z. Nothing in the hub's answer changed.
- **The fix:**
  - The leave path is a no-op once the card is gone.
  - The rows are named by kind and holder (`RowsHold.kt`). They change in place only when the set or a row's words change.
  - The focus stays on its row. When the focused row goes, it moves to the next row, else the row before, else STOP.
  - A press is delivered to its row by identity.
  - The open menu is untouched by a poll.
  - `rows_rebuilt` counts real changes only. A new counter, `focus_moved`, counts the focus moved by the app itself.

**Tests:**
- new JVM tests: 11, three forced runs, 11/11 each. The first run had one failure in my own source check (it also matched the field's declaration); I narrowed the check, then made the three runs;
- the whole JVM suite once: 857/0;
- no hub file changed, so no old hub suite loads a changed file, and none was run;
- no mutations run.

**Redact check:** clean, searched for:
- addresses, MAC forms, long hex, paths and sign-in words: no hits;
- the 4 real device names from the health rows: none present in the new files or the added lines.

**Not done, or not shown:**
- Nothing is shown on a device:
  - the TV's focus across polls;
  - the focus to the next row or STOP;
  - a finger's press across a poll;
  - the counters' new readings.
- The reorder path is tested in the plan only.
- An open row's menu still closes if the holder's shown name changes (queue DM's `stillThere`).
- Not read: why the tablet's menu counted 58 rebuilds while on its game screen.
- The scratch folder `/home/privyhub/tmp_b430` (TMPDIR for the Gradle runs, 4 KB) is left in place. It holds four empty run-output files.

**Needs:** one build for all three devices carrying DI-DN. **The hub needs nothing:** no restart, no new line; it stays at 37.

**This queue's files:**
- `PrivyHub/app/src/main/java/streaming/RowsHold.kt` (new)
- `PrivyHub/app/src/main/java/MainActivity.kt`
- `PrivyHub/app/src/main/java/streaming/MenuCounters.kt`
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt`
- `PrivyHub/app/src/test/java/streaming/B430RowsHoldTest.kt` (new)
- `docs/KNOWN_ISSUES.md` (one line inserted)
- `docs/memory/evidence/B430_ROWS_HOLD_STILL_2026-12-08.md` (new)
- `docs/memory/handoffs/QUEUE_2026-12-08DN.md` (new, the prompt's text unchanged)
- `docs/memory/handoffs/SESSION_B_STATUS.txt` (one line)
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-08DN.md` (this file)
- `logs/b430_git_status.txt` (ignored by git). It was written before the status line and this file, so it does not list them.

Nothing committed, nothing adopted, nothing installed; no stream, no restart, no adb, no emulator.
