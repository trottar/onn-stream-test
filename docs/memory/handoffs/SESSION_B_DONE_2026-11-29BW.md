# SESSION B — done, 2026-11-29 BW (QUEUE_2026-11-29BW: B232 keep the raw rows, B233 no step up while starved, B234 a press timed end to end; read line 19:45:17Z, limit 22:45:17Z)

**Finished:** 20:25Z, inside the limit. B232, B233 and B234 are all done as written.

**Checked first:**
- only `privyhub-companion` and `privyhub-diag` active, plus your `privyhub-session-review.timer` (enabled, waiting; read only);
- `git status --short` clean;
- queue BV committed (`4a4fe018`).

**Rules kept:**
- No config, flag or unit of the live hub changed; no unit restarted. No title, stream or adb; nothing installed.
- Nothing of the hub's deleted. One `rm -rf` over my own just-created, empty scratch folder removed nothing.
- No sudo, no nft; the Opal not touched.
- Every change to the hub's running code or the app is behind an absent switch, and absent is today byte for byte (tested against HEAD's code).
- No address, MAC, SSID, endpoint, serial, pad id, title, game id or game path in any record. The three companion files already hit the redactor at HEAD; the lines this queue added pass.

## What was built (nothing adopted, nothing installed)

- **B232:** `catchup` keeps each play session's raw rows in `logs/session_review/raw/<id>.jsonl.gz`. Backfilled now: 346 sessions with raw rows, 0 summary only, 10.1 MB.
- **B233:** `PRIVYHUB_STEP_HOLD_STARVED=1` (`companion/step_hold.py`, 5 guarded lines in `companion/adaptive_bitrate_live.py`); the replay is `tools/step_hold_replay.py`.
- **B234:** `PRIVYHUB_PRESS_TIMING=1` (`companion/press_timing.py`, guarded hooks in `native_session_io.py` / `native_fec_relay.py`) and `debug.privyhub.press_timing=1` (`PressTiming.kt` and null hooks in the sender, receiver, decoder and activity); the table reads `press_timing`.
- **The APK** is built and **not installed**: sha256 `124a954c025c7d119ee9983decacd1ce27e7afb8c0030b35b9caad8ff9487465`. Installing it is session A's task, on your go.

## Tests

- New: 5 + 8 + 13 Python tests and 5 JVM tests, each OK in three runs. Mutations caught: 5 of 5.
- Old suites that cover a changed file, once, all OK: every JVM suite (394 tests) and 28 Python suites (named in the record).

## Not done

- Nothing of the queue.
- Not measured: a live press, which needs the APK installed and both switches on.
- A client-side mutation run was not made.

Records: `evidence/B232_KEEP_RAW_STEP_HOLD_PRESS_TIMING_2026-11-29.md` (the ten lines first), `KNOWN_ISSUES.md` (one insertion), `logs/b232_git_status.txt`, `handoffs/SESSION_B_STATUS.txt`.
