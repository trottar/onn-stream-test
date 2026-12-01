# SESSION B — done, 2026-12-01 CG (QUEUE_2026-12-01CG: B270-B274; read line 01:43:34Z, limit 04:13:34Z)

**Finished:** 01:56Z, inside the limit. All five items done, in order.

**Checked first:**
- Only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer.
- The companion's lines: **twenty-two**. The home trial is on (`PRIVYHUB_HOME_TRIAL=fec`, since 01:11:58Z).
- `git status --short` clean; HEAD `9ed7a124`.
- Read first, as the queue asks: `ONN_BUILD_F_2026-12-01.md` and `HOME_TRIAL_ON_2026-12-01.md`.

**Rules kept:**
- No production code, config, flag or unit of the live hub changed; no unit restarted.
- No title, stream or adb. Nothing installed, no APK built, nothing deleted. No sudo, no nft. The Opal untouched.
- The hub's session table not written: the table copies are session A's, read only.
- The web: three upstream repositories shallow-cloned into `~/b270_work/upstream/` (outside git), read only, no code run. Nothing copied into the tree.
- The redact check is OK on every new file and on the added `KNOWN_ISSUES` and status lines. No pad id, address or title in any record.

## B270
- One table of 29 claims: 7 supported, 11 need a qualifier, 4 superseded, 5 already built, 2 not done.
- **Cowork's reading corrected in two places:**
  - B262 is not waiting. F and the restart read it: the clumps are on the air, and the hub sends evenly.
  - "per-frame sending never measured" no longer holds.

## B271
- PS2's unchanged pictures beat at 16.6-17.2 s (59.94 grabbed at 60), about 15 a minute.
- Dolphin's per-frame vblank times are already kept per launch. An emulator-speed row is designed (`--emu-speed`), not built.
- The 21:36Z back-out was the link: its burst ended 4 s before; the rung reset went the other way.

## B272
- At pinned commits.
- No Realtek decoder key exists upstream.
- Theirs and not ours: DSCP marking, a keyframe on request, Reed-Solomon FEC, the display mode at the stream's rate.

## B273
- `handoffs/PRESS_TO_PHOTON_TASK.md`, not run.
- The direct part keeps the pad on the onn: the TV is switched to the hub's own output while the stream runs.

## B274
- `architecture/NEAR_NATIVE_LOCAL_ASSESSMENT.md`, A-G, not adopted.
- First action: a DSCP marking flag and one drawn sitting.

## Not done
- Nothing from the queue.
- **Not known:**
  - whether the Opal maps DSCP to its video queue;
  - whether the onn's Realtek decoder declares low-latency support;
  - the beat on other systems (only PS2 has the count).

**Record:** `evidence/B270_NEAR_NATIVE_REVIEW_2026-12-01.md`.
