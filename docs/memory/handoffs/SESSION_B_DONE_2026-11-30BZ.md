# SESSION B — done, 2026-11-30 BZ (QUEUE_2026-11-30BZ: B240-B243, the onn on C; read line 05:50:15Z, limit 07:20:15Z)

**Finished:** 06:14Z, inside the limit. All four items done, in order.

**Checked first:**
- only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer;
- `git status --short` clean;
- HEAD `a594ce6f`.

**Rules kept:**
- No config, flag or unit changed; no unit restarted.
- No title, stream or adb. Nothing installed, and no APK built: the APK folder still holds session A's 01:44Z build.
- Nothing deleted. No sudo, no nft.
- No address, serial, pad id, title, game id or game path in any record. The redact check passes; two hub files already hit at HEAD, and the lines added pass.
- The live session table was not touched: the comparison ran on a copy.

## B240-B242

- **Why the onn looked bad on C: likely the client loss guard.**
  - It is on by default in C (B27, with B29) and was absent from every onn build since 10-29: those were built from a tree without B27 / B29 (B90's tree check).
  - In C's session it held the picture 9 times (99 frames, up to 424 ms). None of the 328 onn reports from 10-30 to 11-26 has a guard key.
- Everything else sits in the onn's own spread. The queue's exact comparison set is empty.
- The "two pauses" are one stall during the SAVE.
- The game on the hub is not shown to be worse, and the hub records no emulator speed.
- The committed diff is inert on the display path; B27 / B29 are not.

## B243

- `debug.privyhub.shown_pace=1` (the app): the time between frames shown, and display refreshes missed.
- `PRIVYHUB_SHOWN_PACE=1` (the hub): frames under 400 bytes a second; the heartbeat keeps the app's window.
- The table and the review read both. With both switches absent, everything is as before, tested against the commit before.

## The settling run

The run for session A is written into the record, not run: D with the guard off, D as built, and the pinned build, on the same save.

## Not done

- When each guard hold happened (the report keeps counts only).
- The emulator's own speed: no interface gives it.
- The display's own scan-out time: the app cannot see it, so B243 times the release to the screen.

Records:
- `evidence/B240_ONN_ON_C_AND_WHAT_THE_EYE_SEES_2026-11-30.md` (with `b240_2026-11-30/`)
- `KNOWN_ISSUES.md` (one insertion)
- `logs/b240_git_status.txt`
- `handoffs/SESSION_B_STATUS.txt`
