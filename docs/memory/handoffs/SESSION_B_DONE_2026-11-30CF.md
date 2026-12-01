# SESSION B — done, 2026-11-30 CF (QUEUE_2026-11-30CF: B266-B269; read line 23:50:35Z, limit 01:50:35Z)

**Finished:** 00:25Z, inside the limit. All four items done, in order.

**Checked first:**
- At the first read the tree was not clean (queue CE's work uncommitted). I stopped and said so.
- Read again at 23:50:35Z: clean, HEAD `ff5a20cc`.
- Only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer.
- The companion's lines: twenty-one.

**Rules kept:**
- No config, flag or unit of the live hub changed; no unit restarted.
- No title, stream or adb. Nothing installed, and no APK built.
- Nothing deleted. No sudo, no nft. The Opal untouched.
- No trial state file written in the repo; the tests use temp folders.
- The redact check is OK on every new file and every added line. `games.py` and `native_fec_relay.py` already
  hit at HEAD.

## B266
- `PRIVYHUB_HOME_TRIAL=fec`, absent = today byte for byte.
- One arm a direct-path tv stream, drawn at its start: today or fec (xor8_2). Balanced random pairs; a stream within
  10 minutes keeps its arm.
- Never drawn: the overlay path, the handheld, an unknown device, and the first stream after a companion restart.
- No restart is needed per session: the relay takes the arm at each start.
- Recorded in a start row, the heartbeats, the report's hub side and the table. Nothing on the screen.

## B267
- `session_review.py trial`, plus one catchup line once a trial session exists.
- The rule is written in the tool and the record before any trial session. It writes a proposal only.

## B268
- `handoffs/HOME_TRIAL_ON_TASK.md`, not run.

## B269
- `handoffs/ONN_BUILD_F_AND_CLUMPS_TASK.md`, not run.

## Not done
- Nothing from the queue.
- Known gaps:
  - The first stream after a companion restart is never drawn (the device class is learnt from the heartbeat).
  - Two old suites fail at HEAD as well: `b71_disc_swap` (a line count) and `input_hold_b8` (1347 ≠ 1348 ms).

**Record:** `evidence/B266_HOME_TRIAL_2026-11-30.md`.
