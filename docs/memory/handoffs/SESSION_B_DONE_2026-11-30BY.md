# SESSION B — done, 2026-11-30 BY (QUEUE_2026-11-30BY: B237 the device in the table, B238 the groundwork for one build, B239 session A's task; read line 00:52:11Z, limit 02:52:11Z)

**Finished:** 01:21Z, inside the limit. All three items done, in order, B237 first and whole.

**Checked first:**
- only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer (waiting);
- `git status --short` clean;
- HEAD `8d2d101f`.

**Rules kept:**
- No config, flag or unit changed; no unit restarted.
- No title, stream or adb. Nothing installed, and no APK built: the JVM tests compile, and the APK folder still holds only BW's 11-29 file.
- No sudo, no nft.
- No address, serial, pad id, title, game id or game path in any record. The redact check is OK on every file but `companion/plugins/games.py`, which already hits at HEAD; the lines added pass.
- `tools/session_review.py` stayed safe:
  - the backfill ran once, at 00:56Z;
  - it copies the old file aside first and replaces the table in one rename;
  - it refuses while a session is live, in the nightly window, a second time, or if the table changed while it ran.

## B237

- Every row has a device class (the onn's, the tablet's, or not known), a screen, and the line of the rule that gave them.
- The review scores against the same device. The proposals and the step hold's replay are made again per device.
- **The onn alone:** 6.99 late frames a minute; 55 of 186 bad; not better away or by week.
- **The tablet:** 0.0; 4 of 159 bad.
- **BV's "better away", its away bad shares and its one-pad 0.0 were the tablet's.**
- For the onn, lateness does not rise with the rung.
- 69 of the step hold's 75 blocked steps were the onn's.

## B238

- The build names itself: versionName the short hash (+dirty), versionCode the commit count. It shows on the Diagnostics screen.
- Every report and heartbeat carries `app_version`, `device_class` and `screen`; the reports also carry `debug_properties`.
- A touch press is noted for press timing.
- The hub passes the fields through. The four pairings are tested.

## B239

`handoffs/ONE_BUILD_TASK.md` is written, not run. The installed-where table is in CURRENT.md.

## Not done

- The past reviews (`logs/session_review.jsonl`) were not re-scored per device.
- BV's "83 % the onn's decoder" was not recomputed by device.
- The keeper-row test checks the expression, not a full keeper run.

Records:
- `evidence/B237_DEVICE_AND_ONE_BUILD_GROUNDWORK_2026-11-30.md`
- `KNOWN_ISSUES.md` (one insertion)
- `logs/b237_git_status.txt`
- `handoffs/SESSION_B_STATUS.txt`
