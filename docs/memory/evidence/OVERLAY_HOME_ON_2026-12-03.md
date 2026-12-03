---
memory_schema: 1
as_of: 2026-12-03
status: EVIDENCE — session A, at the user's word ("Yes to both", 16:42Z), handoffs/OVERLAY_HOME_ON_TASK.md run as written, together with HOME_TRIAL_OFF (one restart, 16:43:27Z). The line on; the onn's stream read at home (same_public), started at 7000. Nothing committed
---

THE TWENTY-THIRD LINE, AT THE USER'S WORD: PRIVYHUB_OVERLAY_HOME_START=1 — an overlay session whose far end the hub reads as at home (`overlay_home.at_home`) starts at the home rung, class `overlay-home`, instead of the floor; every other overlay session as before.

1. **On:** `overlay-home.conf` (`[Service]`, `Environment=PRIVYHUB_OVERLAY_HOME_START=1`) written 16:43Z; with HOME_TRIAL_OFF's
   move, one `daemon-reload` and **one restart 16:43:27Z**, nobody playing; the journal since: no error, exception or traceback.
2. **Counts:** before 22 lines / 22 drop-ins; after 22 / 22 (this line in, the home trial's out). Every count that names the
   companion's lines ends where it began, so none was edited (the numbers in `ONN_LIVING_WITH_2026-12-03.md` §7): `party_add_game`
   22 / 24, `range(22)` ×6, `test_b157` 24 / 22 / (24, 22), the "twenty-two" words. `grep -rn "range(22)\|twenty-two adopted"
   tools tests`: 7 left (the six folders and `party_add_game`'s bar), right as they are: the count is still twenty-two.
3. **Names:** `tools/e1_suite.py` `OVERLAY_HOME = "PRIVYHUB_OVERLAY_HOME_START=1"` beside `HOME_TRIAL`, in `ADOPTED`; the comment
   says the environ is again exactly twenty-two names. `CURRENT.md` row **23** added; the heading's words changed, its count not.
4. **Suites, once each:** `e1_suite --self-test` OK; `tools/test_e1_remote.py` OK; `tests/diag_check` OK; `tests/trip_check` OK;
   `tests/b157_add_game` OK (1 skipped, as before); `b305` / `b289` OK (before); `e3_state --check` after the stream: `ok` **true**,
   `apk` UNREAD, `adb` false, `onn_own_connection` true. (Right after the restart it read `apk` MISMATCH: the onn's last report
   was the step-two test build, taken off; it cleared with the next stream from 6b7a1d66.)
5. **§3, the stream** (16:47:55-16:49:45Z, 110 s, the onn on 6b7a1d66, the stored setting, the Tailscale app off): the
   `remote_config` row **class `overlay-home`**, `overlay_home` `at_home` **true**, `why` at_home, **`how` same_public**, `direct`
   true, `private` false, `upstream` false, `same_public` true, **`rtt_ms` 5.0**. The row's `why` words still say "a private far end
   on the hub's upstream network" — the old wording for every at-home case (for Cowork).
6. **The start rung: 7000** (the adaptive log's every sample at 7000; the floor 4000 not used); no step up or down (already at the
   top). The session table's row has no path or rung (the review's keeper does not match an overlay-home session: for Cowork).
7. **The report:** `path` overlay_in_app, `lan_silent`, `overlay_decided_by` setting, direct → direct, no `overlay_fail`; frames
   shown **83.57 % at 60.6 s** (bar 79.7 %), 87.96 % at the end; max gaps 285 / 284 ms; late 40 (21.9 a minute), overflows 10
   (5.5 a minute); **lost 1,978 packets, all in the first ~13 s** (FEC recovered 20, 3 unrecoverable groups), none after;
   press to shown p50 / p95 96.5 / 158.3 ms (19 presses), downlink 11.7 ms.
8. **The user: "The same"** (against the step-two game at 4000). Kept on.
9. **The way back** (not taken): `overlay-home.conf` to `~/privyhub_dropins_off/overlay-home.conf.2026-12-03`, daemon-reload, one
   restart; `OVERLAY_HOME` out of `ADOPTED`; `CURRENT.md` row 23 dropped.
10. One KNOWN_ISSUES insertion. Nothing committed. No address written (the far end's class read in memory).

## Side by side (for Cowork): the step-two game (4000) and this one (7000)
| | step two, 16:00:59Z (8a13a134, 4000) | §3, 16:47:55Z (6b7a1d66, 7000) |
|---|---|---|
| hub's read | `remote-direct` (the line off) | `overlay-home`, `same_public`, 5 ms |
| frames shown at ~60 s | 85.39 % | 83.57 % |
| lost packets | 53 (by 56 s), FEC recovered 22, 0 unrecoverable | 1,978 in the first 13 s, 3 unrecoverable, then 0 |
| late / overflows a minute | 9.5 / 9.9 (the last decoder only, after Home: the report's counters reset with the decoder) | 21.9 / 5.5 |
| press to shown p50 / p95 | 88.2 / 157.6 ms (13 presses) | 96.5 / 158.3 ms (19) |
| arrivals over 50 ms | 3.22 % | 2.67 % |
| the user | (no line asked) | "The same" |
