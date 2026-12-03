# SESSION B — done, 2026-12-03 CP (QUEUE_2026-12-03CP: B313-B317; read line 17:43:25Z, limit 20:43Z)

**Stopped at a clean point 20:12Z, inside the 180 minutes, with B313 diagnosed and nothing built.** Reading the records,
the recovery's source and the rows took the session to 20:11Z; the code, its tests and the twenty returns could not
fit in what was left, so no code was edited (no half-built change in the tree).
**Record:** `evidence/B313_HOME_AND_BACK_WHOLE_2026-12-03.md`.

**Checked first:** only `privyhub-companion`, `privyhub-diag` and the session-review timer active; **twenty-two**
`PRIVYHUB_*` lines (read: `PRIVYHUB_OVERLAY_HOME_START` in, `PRIVYHUB_HOME_TRIAL` absent; read again at the close: 22);
`git status --short` clean; nobody playing (`active` and `paused` false, at the start and at the close).

**Rules kept:** no config, flag or drop-in of the live hub changed; no unit restarted; no adb at all; nothing installed
on the onn or the tablet; no APK built; no sudo, no nft; the Opal untouched; **the emulator not started**. Redact check
over the added lines and the record: no match. Nothing deleted (one temporary file of this session's redact check,
made and removed in the same command).

## Items
- **B313:** diagnosed only (record lines 2-6): the recovery's encoder restart needs the client's picture age ≥ 1,000 ms
  and rising, and a returning app reads −1, so no restart; the paused game sends almost no video (17-113 packets per
  2 s); the keyframe request is dropped (loss guard off, no runtime keyframe); the app's give-way rule rebuilt the
  decoder at every in-band SPS / PPS (60 = one per 250-ms tick, the counter saturated). The hub's half and the app's
  half written as I would build them; **not built; twenty returns not run.**
- **B314:** read from the rows only: 1,978 lost in three bursts (3.5-5.6 s, 5.6-7.6 s, 11.8-13.9 s; holes up to 100
  packets), the path direct from the start by the hub's row and the app's report, the rate 7000 throughout. Not a
  relayed start by the rows; the place of the loss unread. The flag not built.
- **B315, B316:** not done. **B317:** not written (B313's returns did not pass — not run).

## Not done
- B313's hub flag, the app's half, tests (three runs), the emulator's twenty returns (and the test companion they need:
  the live companion holds only TCP 8765 while idle, so a second companion on another control port, reached through a
  test build whose in-app forwarder dials that port — `forwardTcpOut`'s remote port — is the way I found; not tried).
- B314's floor-first start; the session table's path / start rung / moment at the home rung.
- B315's menu line; B316's ledger, row words and `e3_state --check`'s report choice; B317's task.

## Paperwork
The record; three KNOWN_ISSUES insertions; `logs/b313_git_status.txt`; one line in `SESSION_B_STATUS.txt`; this file,
last (so not in the git-status log). Nothing adopted; nothing committed.
