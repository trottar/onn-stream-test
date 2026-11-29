---
memory_schema: 1
as_of: 2026-11-29
status: B233 ADOPTED (the user's "Yes let's put on", 2026-11-29): PRIVYHUB_STEP_HOLD_STARVED=1 is the NINETEENTH companion line (step-hold.conf). Session A 2026-11-29 22:28-22:34Z, on the hub only; nobody at the TV, no stream, no adb. Nothing else adopted; nothing committed
---

# Adopting the step hold (B233), 2026-11-29

What the line does (queue BW's B233): no bitrate step up while a starved window (wan_telemetry's window test) lies
in the last 180 s. A step down is never blocked.

## The rules, checked first (22:28Z)

- Time 22:28Z: outside 04:30-05:30Z and the 45 minutes before it.
- `git status --short` clean; `grep -c PRIVYHUB_STEP_HOLD_STARVED companion/adaptive_bitrate_live.py` = 2.
- No session live: the hub's health read `game_active` false and `native_stream_active` false; no runner running;
  no emulator process.
- Active units: privyhub-companion, privyhub-diag, and the user's privyhub-session-review.timer; nothing else.

## Counts

| | Before | After |
|---|---|---|
| `Environment=PRIVYHUB_` lines in the companion's drop-in folder | 18 | 19 |
| `PRIVYHUB_` names in the running companion's environment | — | 19, the flag among them |
| add-a-game bars `flag_lines_found` / `flag_lines_task` | 18 / 20 | 19 / 21 |

## What was done

1. `tests/b233_step_hold` before: 8 tests, OK.
2. Wrote `~/.config/systemd/user/privyhub-companion.service.d/step-hold.conf` with exactly `[Service]` and
   `Environment=PRIVYHUB_STEP_HOLD_STARVED=1`; `systemctl --user daemon-reload`; `systemctl --user restart
   privyhub-companion` at **2026-11-29T22:29:37Z**. The hub's status answered 200 after 2 s.
3. After: 19 lines; the running companion's environment shows `PRIVYHUB_STEP_HOLD_STARVED` (names only read); the
   units as before (companion and diag active running, the review timer active waiting); the companion's log since the
   restart (33 lines) has no error, exception, traceback or failure.
4. The add-a-game tool and its tests moved to nineteen lines (files below); `tests/b157_add_game` once: 17 tests, OK,
   1 skipped (its own skip: no kept rules folder here).

## Files changed

- `~/.config/systemd/user/privyhub-companion.service.d/step-hold.conf` (new; on the hub, not in the repo)
- `tools/party_add_game.py`: BARS `flag_lines_found` 18 -> 19 ("the nineteen adopted lines"), `flag_lines_task`
  20 -> 21 (its label "twenty-one lines with the two flags")
- `tests/b157_add_game/test_b157.py`: the made-up folder's lines 18 -> 19, the folder counts 20 -> 21 and 18 -> 19,
  the bars' check (21, 19)
- `tests/b157_add_game/b157_scenario.py`, `tests/b162_solo_safe/b162_scenario.py`,
  `tests/b178_score_kind/b178_scenario.py`, `tests/b214_variants/test_b214.py`, `tests/b171_more_saves/test_b171.py`:
  the made-up folder's lines 18 -> 19 (only b157 was run)
- `docs/memory/CURRENT.md`: row 19 in the adopted lines table
- this record

`docs/memory/handoffs/ADD_GAME_*.md` hold no line count; unchanged.

## Not changed (outside this job)

`tools/e1_suite.py` `ADOPTED` still lists eighteen names, so its preflight (and `diag_check` / `trip_check` /
`e3_state.py --check`, which read it) will report the step hold as an extra line until the name is added there.
The "eighteen" in CURRENT.md's headings and in comments in `tools/e1_suite.py`, `tools/e1_remote.py`,
`tools/test_e1_remote.py` and `tools/e3_state.py` are as they were.

## How to turn it off

Remove `step-hold.conf`, `systemctl --user daemon-reload`, restart the companion; then put the counts back to 18 and
20 (`tools/party_add_game.py` BARS and the tests above) and drop row 19 from CURRENT.md.
