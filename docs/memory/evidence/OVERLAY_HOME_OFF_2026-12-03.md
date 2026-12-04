---
memory_schema: 1
as_of: 2026-12-03
status: EVIDENCE — session A, at the user's word given to Cowork tonight (read line 23:24:50Z). The way back of handoffs/OVERLAY_HOME_ON_TASK.md taken: PRIVYHUB_OVERLAY_HOME_START=1 off, one restart 23:25:29Z, every count down by one. Nothing committed
---

THE OVERLAY-HOME START OFF AT THE USER'S WORD: the tablet's streams got worse the evening it went on; the TV box's user saw no difference with it; the read of who is at home (B305) stays built for a start that is right for each device.
1. **Off:** `overlay-home.conf` moved to `~/privyhub_dropins_off/overlay-home.conf.2026-12-03` (not deleted); `daemon-reload`; **one restart 23:25:29Z**, nobody playing (read first). Lines **22 → 21**, drop-ins 22 → 21, `PRIVYHUB_OVERLAY_HOME_START` absent; the journal since: no error, exception or traceback; units as before (companion, diag, the session-review timer).
2. **Counts moved down by one, all 17 edits on anchors that matched once each (none missed):** `party_add_game` `BARS` 22 → 21 / 24 → 23 (with their words); `range(22)` → `range(21)` in the six test files; `test_b157` 24 → 23, 22 → 21, `(24, 22)` → `(23, 21)`; `e1_suite` `OVERLAY_HOME` out of `ADOPTED` (constant kept), its words say twenty-one; `CURRENT.md` heading and "the same twenty-one", row 23 marked off with the date and why (kept as history).
3. **Suites, once each, all OK:** `e1_suite --self-test`; `tools/test_e1_remote.py` (21); `tests/diag_check` (4); `tests/trip_check` (8); `tests/b157_add_game` (17, 1 skipped, as before); `tests/b305_overlay_home_beyond` (12); `tests/b289_overlay_home` (17); `tools/e3_state.py --check` `ok` **true** (`apk` UNREAD).
4. **Counts left behind (grep), right as they are:** `e1_suite.py` lines 194 / 202 (history: "was twenty-two"); `tests/b153_party_switch_length/test_b153.py` 146 (a docstring about its own fixed setup, no count checked); `CURRENT.md` line 16 (the 2026-11-30 status line's "TWENTY-ONE", history).
5. **The tablet since 16:43Z: 7 streams, 1,444 s, on build 6b7a1d66** — 6 classed `overlay-home` started at **7000, no step**; 1 (23:05:03Z) `remote-relayed` at 4000 → 5000 after 3 min. Lost after FEC **32,012** (29,936 of them in the 22:32:37Z stream's 37-s silence), unrecoverable groups about 92, **stalls 3, pauses 6**.
6. **The tablet's two days before (12-01 to 12-03 03:41Z): 34 streams, 4,721 s, build 248b88a4** — all `remote-direct` (3 short 12-01 ones without a path), started at **4000**, 12 steps up (to 5000; once on to 7000); lost after FEC about 103, unrecoverable groups about 50, **stalls 0, pauses 0**. Per minute, the overlay-home streams without the silence: lost about 24 and unrecoverable about 4.9, against about 1.3 and 0.6 before.
7. **Not only the line changed:** the tablet's build also changed (248b88a4 → 6b7a1d66, the in-app overlay) between the two sets: for Cowork, the start rate and the build are read together here, not apart.
8. **A correction to `RETURN_KEYFRAME_PROOF_2026-12-03.md`'s last section:** the 22:34:54Z silence, the pause that stuck after it and the "frozen" report were **the tablet's**, not the TV box's: every heartbeat 22:34-22:38Z (97) reads `handheld`, screen handheld, build 6b7a1d66. That record is left as written.
9. No stream asked; no adb to the TV box or the tablet; no sudo, no nft; the Opal untouched; the emulator not started; no address written. Nothing committed.

## The numbers, written before any change (one line out: every count down by one)
- The companion's lines 22 → **21**; drop-ins 22 → **21** (`overlay-home.conf` out); `PRIVYHUB_OVERLAY_HOME_START` absent after.
- `tools/party_add_game.py` `BARS`: `flag_lines_found` 22 → **21** ("the twenty-one adopted lines"); `flag_lines_task` 24 → **23**
  ("PP-H4: twenty-three lines with the two flags").
- The made-up folders `range(22)` → **`range(21)`** in six files: `tests/b157_add_game/test_b157.py` (line 140),
  `tests/b157_add_game/b157_scenario.py` (13), `tests/b162_solo_safe/b162_scenario.py` (10), `tests/b178_score_kind/b178_scenario.py`
  (14), `tests/b214_variants/test_b214.py` (142), `tests/b171_more_saves/test_b171.py` (105).
- `tests/b157_add_game/test_b157.py`: the folder with the two flags 24 → **23** (line 203); the folder without 22 → **21** (line 253);
  the pair check `(24, 22)` → **`(23, 21)`** (line 282).
- `tools/e1_suite.py`: `OVERLAY_HOME` out of `ADOPTED` (the constant kept for the way back); the words "again exactly twenty-two names"
  → "twenty-one names" (lines 194, 202).
- `docs/memory/CURRENT.md`: the heading "The twenty-two lines: rows 1-21 and row 23" → "The twenty-one lines: rows 1-21"; "the same
  twenty-two" → "the same twenty-one"; row 23 marked off with the date and why (kept as history, as row 22).

## The way back (the line on again)
- Move `~/privyhub_dropins_off/overlay-home.conf.2026-12-03` back to `~/.config/systemd/user/privyhub-companion.service.d/overlay-home.conf`
  (exactly `[Service]` + `Environment=PRIVYHUB_OVERLAY_HOME_START=1`); `systemctl --user daemon-reload`; one `systemctl --user restart
  privyhub-companion` with nobody playing; read back 22 lines, the line present, no journal error.
- Every count above moved back up by one (each edit reversed, the diff read back empty for those files); `OVERLAY_HOME` back in
  `ADOPTED`; `CURRENT.md` row 23's "off" words dropped and the heading back to twenty-two.

## The tablet's streams (times Z; no title or address)
Sources: the diag keeper's `sessions.jsonl` (class, start, steps, length, lost after FEC, stalls, pauses), the review table
`logs/session_review/sessions.jsonl` for the days before (its newest row is 16:00:59Z: tonight's are not in it yet; counts there are
its per-minute rates × length), and the live heartbeats in send order for tonight's unrecoverable groups (the device's counter).

| start | class | start rate, steps | length s | lost after FEC | unrecoverable groups | stalls | pauses |
|---|---|---|---|---|---|---|---|
| 22:32:18 | overlay-home | 7000, none | 13 | 0 | 0 | 0 | 0 |
| 22:32:37 | overlay-home | 7000, none | 187 | 29,936 (the 37-s silence) | 3 | 0 | 2 |
| 22:36:05 | overlay-home | 7000, none | 77 | 0 | 0 | 0 | 0 |
| 22:37:49 | overlay-home | 7000, none | 476 | 170 | 17 | 0 | 1 |
| 23:05:03 | remote-relayed | 4000 → 5000 at 3 min | 237 | 1,670 | 5 | 0 | 0 |
| 23:09:27 | overlay-home | 7000, none | 307 | 141 | 48 (2 decoders) | 0 | 0 |
| 23:14:48 | overlay-home | 7000, none | 147 | 95 | 19 | 3 | 3 |
| **12-01 to 12-03 03:41, 34 streams** | remote-direct | 4000; 12 steps up (to 5000, once to 7000) | 4,721 | about 103 | about 50 | 0 (31 matched) | 0 |

- Before: 22 of the 34 counted as played; the unrecoverable groups were all on 12-02 08:24-10:17Z (10 streams), none on 12-02 evening
  or 12-03 morning.
- The scratch folders: the user's "Yes" → `~/privyhub_toolchains/tmp/cq_hub/` (729 MB, with session B's copy of the pairing folder) and `cq_tmp/` (181 MB) deleted, after reading that neither is a link and both sit under that tmp folder (their 8 inner links removed as links). The rest of session B's `cq_*` files left.
