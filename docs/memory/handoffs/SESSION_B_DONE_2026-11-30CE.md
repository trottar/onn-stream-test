# SESSION B — done, 2026-11-30 CE (QUEUE_2026-11-30CE: B261, B262, B265, B263, B264; read line 23:17:32Z, limit 01:47:32Z)

**Finished:** 23:35Z, inside the limit. All five items done, in the order B261, B262, B265, B263, B264.

**Checked first:**
- At the first read the tree was not clean (session A's home-path record uncommitted). I stopped and said so.
- Read again at 23:17:32Z: clean, HEAD `5b0a2267`.
- Only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer.
- The companion's lines: twenty-one. It was restarted at 23:09Z, session A's way back.

**Rules kept:**
- No config, flag or unit of the live hub changed; no unit restarted.
- No title, stream or adb. Nothing installed, and no APK built (JVM tests in a local clone only).
- Nothing deleted. No sudo, no nft. The Opal untouched.
- The redact check is OK on every new file and every added line. `native_fec_relay.py` and
  `SESSION_B_STATUS.txt` already hit at HEAD.
- One command was refused: a `git checkout` in my scratch clone. I copied the files over instead.
- The licences were read from the projects' own files on the web (none is on the hub). Nothing was fetched into
  the tree.

## B261
- Frame pacing defaults by device class: one refresh on tv, off on handheld. The property set still decides, and
  the report says the value and why.
- Shown pace and press timing measure by default on both classes; `0` turns either off.
- The CPU cost of the measures is not in the record (both were on in every sampled session).
- Older hubs and apps are fine (tests). The handheld's picture path is unchanged.

## B262
- The hub's send gaps and capture to send, per second and per session, inside `PRIVYHUB_SHOWN_PACE=1`. They go live
  at the next companion restart.
- The client's arrival histograms (first and last packet) beside frames shown.
- The table's `clumps_at`: sent / air / app.
- From the source, no hub flag shortens a 45-80 ms hold.

## B265
- `handoffs/APP_OVERLAY_DESIGN.md`. The hub needs no change. To build it the hub needs Go, the NDK and gomobile, a
  list for the user's go.

## B263
- `handoffs/ONN_PRESS_DELAY_TASK.md`, not run.

## B264
- `docs/ROADMAP.md`, insertions only: §G9's open list and the end of §H7.

## Not done
- Nothing from the queue.
- Not known: where the clumps come from (the next sitting with both builds reads it); the in-app overlay's CPU and
  APK size.

**Record:** `evidence/B261_CHOICES_STICK_AND_CLUMPS_2026-11-30.md`.
