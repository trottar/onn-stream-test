# SESSION B — done, 2026-11-30 CA (QUEUE_2026-11-30CA: B244 the guard's default by device, B245 session A's sitting; read line 06:55:05Z, limit 07:40:05Z)

**Finished:** 06:59Z, inside the limit. Both items done.

**Checked first:**
- only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer;
- `git status --short` clean;
- HEAD `d9a538fc`.

**Rules kept:**
- No config, flag or unit changed; no unit restarted.
- No title, stream or adb. Nothing installed, and no APK built: the APK folder still holds session A's 11-30 01:44Z build.
- Nothing deleted. No sudo, no nft.
- The redact check is OK on every file.

## B244

- With `debug.privyhub.loss_guard` not set, the guard is off on "tv": no guard object, as the onn's builds since 10-29 ran, so B29 never runs. It stays on for "handheld" and for a class not known, byte for byte as today.
- The property decides on either device, as before.
- The report says the mode and why.
- The cost is recorded as a choice: a brief smear instead of a freeze.

## B245

`handoffs/ONN_GUARD_AND_ONE_BUILD_TASK.md` is written, not run.

## Not done

Nothing of the queue. What the guard does to the onn is settled only by session A's sitting.

Records:
- `evidence/B244_GUARD_DEFAULT_BY_DEVICE_2026-11-30.md`
- `KNOWN_ISSUES.md` (one insertion)
- `logs/b244_git_status.txt`
- `handoffs/SESSION_B_STATUS.txt`
