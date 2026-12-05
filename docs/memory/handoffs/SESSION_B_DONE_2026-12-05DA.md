# SESSION B — done, 2026-12-05 DA (QUEUE_2026-12-05DA: B359-B364)

**Read line:** 17:59:39Z (12:59 Eastern; outside 01:00-05:30Z). **Closed 18:52Z.** Limit 180 minutes (to 20:59:39Z);
about 53 used. **Record:** `evidence/B359_SWITCH_THREE_SECONDS_2026-12-05.md` (ten lines first, the budget table).
The proof's task: `handoffs/SWITCH_3S_PROOF_TASK.md` (written, not run).

**The marks** (minutes from 17:59:39Z): first edit about minute 3 (15 allowed); B359 built with its tests about minute
10 (40 allowed); B360 and B361 about minute 11 (85 allowed); B362 about minute 14 (150 allowed); B363 minute 15; B364
minute 17; then the old suites (about 35 minutes) and the paperwork. None missed.

**Checked first:** only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer (installed,
waiting). **Twenty-seven** `PRIVYHUB_*` lines, read from the companion's unit (`PRIVYHUB_SWITCH_FAIL_FAST` and
`PRIVYHUB_PS2_BOOT_WAIT` among them; none of INFLIGHT, SAVE_ASIDE, ONE_CALL or WARM). The companion started 12:33:08
Eastern. `git status --short` clean. Nobody playing (`active_source` none, no emulator process). `git log` since
`ac6df7cd` read (the other chat's G6 builds up to `51e2125c`, queues CT-DA, the proofs, `eca3d4ac`); nothing undone.
**At the close:** the same companion process and start time (no restart), 27 lines, 27 drop-ins, the same three units,
nobody playing, no emulator process.

**Rules kept:** no config, flag or drop-in of the live hub changed; no unit restarted; no adb to any real device;
nothing installed; no device APK built (JVM compile and tests only); no sudo, no nft; the Opal untouched; no pairing made
or removed; no second companion. **The emulator was not started:** B359's bar and tap both need a second paired device
pulling the game away, which this queue does not allow, and B360-B363 need the hub's lines on. The six kept lines' code
paths are unchanged. **Absent, the hub is tonight's:** `switch.py`'s non-aside path keeps its order (pause, open, notice,
row); the "moving" answer runs only under INFLIGHT; `_cast_pause_and_stop` runs only under SAVE_ASIDE; the join's
re-aim only in the one call's join; the warm object exists only with WARM and SAVE_ASIDE; `stop(fast=False)` is
today's stop; and the two sound senders send to the same destination every tick when `_warm_held` is False and
`_warm_target` is None (the PCM test asserts 30 of 30 ticks to the start's device).

**Redact check** (addresses, MACs, links, 16+-hex strings, serials, home paths, the companion's and the stream's ports,
SSIDs, keys, tokens, game file names) over the record, the task, the new tests and module, and every added line of the
diff (1,665 lines): nothing apart from the loopback and made-up documentation-range addresses in the tests, and
`~/privyhub_dropins_off/` (the folder the earlier tasks use). The stand-in ports in `test_b362_warm.py` were changed
from the stream's real numbers to made-up ones. Devices and the game are made up ("Phone", "Tablet", "Proof script",
"g-one").

**Tests:** hub `tests/b359_switch_three_seconds` (29 tests), three runs, OK. JVM `B359SwitchThreeSecondsTest` (7 tests),
three runs (the first with the 5 B359 tests, before B363's two were added), OK. **Mutations:** 12 hooks mutated out,
each caught; each anchor matched once; each file restored and compared byte for byte. **The whole JVM suite once:
641 / 641** (634 + 7). **Old suites that cover a changed file, once:** 87 folders, all OK (the skips as before);
`stall_resume_speed` was run again by hand (7 OK) because it prints after its "OK", which the runner did not catch.
`tests/b357_switch_fast`: two exact row-list assertions now include B360's `switch_paused` (a new row, not a lost one).

**Left outside the tree, not deleted:** the scratch folder `~/b359_scratch` (6.9 MB: the runners, the mutation script
and its file copies, the JVM and suite logs, the redact input). Its `tmp/` holds 254 entries the suites left (TMPDIR
pointed there, on the main disk). `PrivyHub/app/build/` holds the JVM build (git-ignored).

**Logs:** `logs/b359_git_status.txt`; one line in `handoffs/SESSION_B_STATUS.txt`; one `KNOWN_ISSUES.md` insertion.
Nothing adopted; nothing committed.
