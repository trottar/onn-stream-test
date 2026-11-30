# SESSION B — done, 2026-11-30 CD (QUEUE_2026-11-30CD: B256-B260; read line 21:55:50Z, limit 00:25:50Z)

**Finished:** 22:09Z, inside the limit. All five items done, in order, B256 and B257 first.

**Checked first:**
- Only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer.
- The companion's lines: twenty-one.
- `git status --short` clean; HEAD `9d566403`.

**Rules kept:**
- No config, flag or unit of the live hub changed; no unit restarted.
- No title, stream or adb. Nothing installed, and no APK built (JVM unit tests only, in a fresh clone).
- Nothing deleted. No sudo, no nft. The Opal untouched: what I would have the user change is named in the record.
- The redact check is OK on every new file. `SESSION_B_STATUS.txt` and `companion/native_fec_relay.py` already hit at HEAD; the lines added pass.
- One command was refused: a stash and checkout in my earlier scratch clone. I made a fresh clone instead.

## B256
- The hub sends alike on both paths but the rate.
- In the record the direct path always ran on channel 36. The better overlay sessions ran on other channels: a different Wi-Fi, which the user has to name.

## B257
- The onn's loss at home comes in bursts on a slow link, at stream starts and in the evening.
- It does not follow the keyframe bursts or the pad. It is decided by session.

## B258
- Built, absent = today: `PRIVYHUB_LAN_START_RUNG` and `PRIVYHUB_FEC_SCHEME_LAN=xor8_2`.
- Designed, not built: the 4000 rung at home, per-path sender pacing, a longer GOP.

## B259
- The pacer's drops are arrival clumps (frames 45-80 ms late), not the decoder.
- A fitted clock reproduces the sitting's counts.

## B260
- `handoffs/ONN_HOME_PATH_TASK.md` written, not run.

## Not done
- Nothing from the queue.
- Not known: whether the arrival clumps come from the hub's sending or from Wi-Fi delivery (the hub keeps no per-frame send time).

**Record:** `evidence/B256_HOME_PATH_AND_LOSS_2026-11-30.md`.
