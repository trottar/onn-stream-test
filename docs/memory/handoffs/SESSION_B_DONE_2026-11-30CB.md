# SESSION B — done, 2026-11-30 CB (QUEUE_2026-11-30CB: B246-B250; read line 19:02:51Z, limit 21:32:51Z)

**Finished:** 19:38Z, inside the limit. All five items done, in order, B246 first.

**Checked first:**
- only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer;
- the companion's lines: twenty-one;
- `git status --short` clean;
- HEAD `eee3064a`.

**Rules kept:**
- No config, flag or unit changed; no unit restarted.
- No title, stream or adb. Nothing installed, and no APK built: the APK folder still holds session A's D build.
- Nothing deleted. No sudo, no nft.
- Other apps on the onn are named only in git-ignored logs, and by kind in the record.
- The redact check is OK on every file; three hub files already hit at HEAD, and the lines added pass.

## B246
- `PRIVYHUB_ONN_SAMPLER=1` and `PRIVYHUB_ONN_QUIET=1` built, both absent; tests use a stand-in adb.
- `handoffs/ONN_BACKGROUND_TASK.md` written, not run.
- The product's half page is in the record.

## B247
- The display's mode in every report and heartbeat (the next app build); the hub keeps it, the table reads it.

## B248 (read only)
- D's heavy loss was the paused start's resyncs; in play, D lost 2-3 a minute, like C.
- Whether the app's own socket drops packets: not known until the sampler runs (it reads that now).
- `shown_missed` is release jitter.

## B249
- `send_wait` is split into `dispatch` and `loop_wait` inside press timing.
- `debug.privyhub.send_on_event=1` (tested).
- `PRIVYHUB_ENC_ASYNC_DEPTH=1` (tested).

## B250
- Design only, in the record.

## Not done
- None of the new switches has run live.
- Why the stream resyncs during a paused start.
- What the panel shows at each late release.

Records:
- `evidence/B246_ONN_BACKGROUND_AND_WAITS_2026-11-30.md`
- `KNOWN_ISSUES.md` (one insertion)
- `logs/b246_git_status.txt`
- `handoffs/SESSION_B_STATUS.txt`
