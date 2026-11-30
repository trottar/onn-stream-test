---
memory_schema: 1
as_of: 2026-11-30
status: EVIDENCE — session A, the onn's confirmation on D, then the counts for the two kept switches, 07:56Z and 17:42-17:55Z. D NOT CONFIRMED on the onn (O2: 7 min 35 s of the 10 asked); the onn on `ca53df0d…`, read back; the pin unchanged. The counts are twenty-one (e1_suite ADOPTED, its preflight, the add-a-game bars 21 / 23, CURRENT.md rows 20-21); every suite run OK. Nothing else adopted; nothing committed.
---

# ONN CONFIRM D, 2026-11-30

1. D `e74c1ade…` (2cf187c6 / 360) hash read again, not rebuilt; the pinned `ca53df0d…` file hash read again first.
2. Pre-registration (`1686b0d1…`) hashed 07:57:08Z, before the install; O1 D installed and read back 07:57Z.
3. The onn's session: 17:24-17:31Z at home, one pad, PS2, **455 s (7 min 35 s)**.
4. The user: **"I mean about the same. I guess there was only one frame tear and a few drops".**
5. **O2 NOT MET: 2 min 25 s short of the 10 minutes.** O3 met (2cf187c6, tv / tv, guard off "default: tv", only the two measuring properties). O4 met (late frames 3.30 a minute, no pause).
6. **D NOT CONFIRMED on the onn.** `ca53df0d…` back on (`install -r -d`, read back 17:43Z, no uninstall); all 22 `debug.privyhub.*` cleared and read back empty. The pin did not move.
7. That session on D: press_to_shown **p50 68.1 ms, p95 106.0 ms** (608 presses); shown_pace **723.6 refreshes missed a minute, 3.1 % of gaps over 50 ms, longest 285 ms**; loss 170.7 packets a minute after FEC; guard off.
8. The counts to twenty-one: `e1_suite` `ADOPTED` + the two names and two preflight checks (live: `ok` true); add-a-game bars 21 / 23; six test fixtures 21 lines; CURRENT.md rows 20 and 21.
9. Suites once: e1_suite self-test, test_e1_remote, test_c3_l4_nft_night, test_c5_m1_profile_selector, test_ps1_look_helper, test_ps1_look, diag_check, trip_check, b157_add_game — all OK.
10. Left: D on the onn still unconfirmed (a full 10 minutes needed); the onn and the tablet on different builds.

## Before
- 07:56Z: `git status --short` empty, ONN_GUARD's record committed (dd5b18a4); no game, no stream; only
  privyhub-companion, privyhub-diag and the session-review timer; 21 companion lines.
- D `PrivyHub/app/build/one_build_2cf187c6/app-debug.apk` hash read again: `e74c1ade70d03545d780fac1f2b032a231a14baadc5cc5aee247eb4054758f0b` (not rebuilt).
- The way back: `one_build_previous/onn_ca53df0d_app-debug.apk` hash read again: `ca53df0dac787607af749492393b5f343e3df775cd4581d44342a1a81ecd590d`; `adb install -r -d`, never an uninstall.

## Part 1 — the confirmation
- Pre-registration `onn_confirm_d_2026-11-30/preregistration.md` sha256
  `1686b0d1cf8bb65875336b2194771757efe8658555fa571eeeca0cd54cb0c26a`, hashed 07:57:08Z, before the install.
- **O1** 07:57Z: before, the onn on `ca53df0d…` (1.0 / 1); `adb install -r` D "Success"; read back `e74c1ade…`,
  2cf187c6 / 360, one path. `shown_pace` 1 and `press_timing` 1 set; every other `debug.privyhub.*` (20) empty. **Met.**
- The hand step sent 07:57Z. The user asked "Better to what?"; told: compared with how games usually play on the onn,
  on the version it has had for weeks, and the step again.
- Between (not this test): five tablet sessions 08:18-09:03Z (`60cfd801`, "handheld", remote-direct).
- **The onn's session:** 17:24:14-17:31:30Z at home (lan), one pad, PS2; report 17:31:31Z, 455 s; then a 6-s false
  start 17:31:52Z. The user, 17:42Z: **"I mean about the same. I guess there was only one frame tear and a few drops".**
- **O2: NOT MET** — 7 min 35 s of the 10 minutes asked (2 min 25 s short). The user's line "about the same", with "one
  frame tear and a few drops" (the pre-registration counts frame drops as not met; not needed to decide, the length does).
- **O3: met** — `app_version` 2cf187c6, "tv" / "tv", `loss_guard_mode` "off", `loss_guard_why` "default: tv",
  `debug_properties` the two measuring ones only, no `handheld` block; in a copy of the table `device_from` "report".
- **O4: met** — late frames 3.30 a minute (limit 13.79); pauses 0.
- Valid: D read back at the start; at the close only `shown_pace` and `press_timing` set.
- **Verdict: not met (O2). D NOT CONFIRMED on the onn. The pin did not move.**
- **The way back, 17:43Z:** `adb install -r -d` the pinned file "Success"; read back `ca53df0d…`, 1.0 / 1, one path;
  `shown_pace` and `press_timing` cleared; all 22 `debug.privyhub.*` read back empty. No uninstall.

**That session's figures (on D):**

| measure | value |
|---|---|
| press_to_shown p50 / p95 | 68.1 / 106.0 ms (608 presses) |
| stage p50 (ms) | send_wait 18.6, uplink 5.5, hub_apply 0.09, apply_to_capture 7.6, capture_to_forward 23.6, downlink 5.5, rx_to_shown 12.4; control round trip 34 |
| shown_pace: refreshes missed a minute | 723.6 (5,486 in 455 s) |
| shown_pace: share of frame gaps over 50 ms | 3.1 % (846 of 27,059) |
| shown_pace: longest gap | 285 ms |
| late frames a minute | 3.30 |
| loss | 1,294 lost packets (170.7 a minute after FEC, 172.8 before) |
| guard | off, "default: tv" |
| decoder max output gap; rendered | 216 ms; 59.6 fps |
| hub small frames a minute | 207.1 |

## Part 2 — the counts to twenty-one (as ADOPT_STEP_HOLD / B235)
- `tools/e1_suite.py`: `SHOWN_PACE = "PRIVYHUB_SHOWN_PACE=1"`, `PRESS_TIMING = "PRIVYHUB_PRESS_TIMING=1"` in `ADOPTED`
  (21); the preflight gains `drop_in_shown_pace` and `drop_in_press_timing` (both in `ok`). Read live: environ ==
  `ADOPTED`, both drop-ins found, `ok` true.
- `tools/party_add_game.py` BARS: `flag_lines_found` 19 → 21 ("the twenty-one adopted lines"), `flag_lines_task`
  21 → 23 (its label "twenty-three lines with the two flags").
- Tests' made-up folders 19 → 21 lines: `tests/b157_add_game/test_b157.py` (and its folder counts 21 → 23, 19 → 21,
  the bars' check (23, 21)), `b157_scenario.py`, `tests/b162_solo_safe/b162_scenario.py`,
  `tests/b178_score_kind/b178_scenario.py`, `tests/b214_variants/test_b214.py`, `tests/b171_more_saves/test_b171.py`.
- Counts in comments / banners: `tools/e1_remote.py`, `tools/test_e1_remote.py`, `tools/e3_state.py` (the list also
  names the two), `docs/REMOTE_TRUST.md`; CURRENT.md: TWENTY-ONE in the headings, rows 20 and 21, the switches' note,
  the installed-where row.
- Suites, once each: `e1_suite --self-test` OK; `test_e1_remote` 21 OK; `test_c3_l4_nft_night` 33 OK;
  `test_c5_m1_profile_selector` 14 OK; `test_ps1_look_helper` 11 OK; `test_ps1_look` 13 OK; `tests/diag_check` 4 OK;
  `tests/trip_check` 8 OK; `tests/b157_add_game` 17, OK (1 skipped, its own: no kept rules folder). Not run: b162,
  b171, b178, b214 (fixtures changed only). Nothing failed; nothing undone.
- The `ADOPTED` dicts inside `tests/b114…b178` are those tests' own flag sets, not `e1_suite`'s; unchanged.

**Outside git, left:** `~/onn_confirm_work/` (a copy of the session table, TMPDIR for the runs). Nothing deleted.
