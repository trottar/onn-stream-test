# SESSION B — done, 2026-12-01 CH (QUEUE_2026-12-01CH: B275-B279; read line 02:14:01Z, limit 04:14:01Z)

**Finished:** 03:14Z, inside the limit. All five items done, in order.

**Checked first:**
- Only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer.
- The companion's lines: **twenty-two** (with the home trial).
- `git status --short` clean; HEAD `0a90f614`.

**Rules kept:**
- No config, flag or unit of the live hub changed; no unit restarted. The new hub code is absent until its flag is set and the companion is restarted.
- No title, stream or adb. Nothing installed. No APK built: JVM tests only, in a scratch clone.
- No sudo, no nft.
- The Opal was read over the hub's existing key with read-only commands; nothing changed on it; the output was masked.
- Nothing deleted. Two `rm -rf` ran on my own scratch paths before use: an empty new folder, and a clone path that did not exist yet.
- The hub's session table was not written: B278 ran on a copy, and its command refuses the live table.
- The redact check is OK on every new file and every added line.

## B275
- `PRIVYHUB_DSCP=1`: on the direct path, video 40, audio 48, and the pad channel's tags 40. The overlay is unmarked (WireGuard would drop the mark anyway).
- A `dscp` start row and `host.dscp` give what was asked and what each socket read back.
- The Opal: WMM on, its own QoS off, no DSCP rule or map. That the radio honours the mark is likely, not shown.

## B276
- `PRIVYHUB_CAPTURE_SOURCE_RATE=1`: PS2 / GameCube at 60000/1001; every other system as today.
- The ladder, the on-time rule, the RTP clock, the GOP and the cap all hold.
- The 60-Hz desktop grid is still crossed once a cycle. Only the desktop at 59.94 removes that.

## B277
- `rx_sock_drops` in each heartbeat, inside shown pace. At API 37 the app likely cannot read it; it then says "unreadable".
- `debug.privyhub.wifi_lock=both`; its test caught a lock leak, which is fixed.
- The hub keeps the field; an older hub ignores it.

## B278
- `session_review.py ingest --emu-speed` and `emu-speed --table <copy>`.
- Run over a copy: 35 of 2,344 rows filled. The bad sessions show no sign of a slow emulator.
- The one GameCube play session was not full speed (one 598-ms stall).

## B279
- `handoffs/ONN_AIR_TASK.md`, not run.
- A restart before each part keeps the home trial from drawing, so no count moves.

## Tests
- The four new hub suites: three runs OK (b275 16 more after a flaky row comparison was fixed).
- JVM `B277Test`: three real runs OK.
- The 84 old suites that cover a changed file: 82 OK; `input_hold_b8` and `b71_disc_swap` fail as they do at HEAD.
- The whole JVM suite once: 445 OK.

## Not done
- Nothing from the queue.
- **Not known:**
  - whether the Opal's radio queues DSCP 40 as video (needs an air capture or the sitting);
  - whether the onn lets the app read `/proc/net/udp` (likely not).

**Record:** `evidence/B275_THE_AIR_2026-12-01.md`.
