---
memory_schema: 1
as_of: 2026-12-04
status: TASK HANDOFF — session A, on the user's word only. Written by session B (queue CR, B325); NOT RUN. Switch on B325's one ladder (PRIVYHUB_LADDER_CLIMB=1): every path starts at the floor and climbs while clean. The line would be the twenty-second (twenty-one today: read it, do not assume it)
---

# LADDER CLIMB ON — start low, climb while clean (one line, one restart, one game from each device)

**The record's first line must say:** "THE LADDER CLIMB, AT THE USER'S WORD: PRIVYHUB_LADDER_CLIMB=1 — every stream
starts at the floor (the hub's own Wi-Fi at 5000, the private network at 4000) and climbs while clean: about 20 s,
then 36 s, 66 s and 126 s a step; a step followed by trouble goes back at once and that rung waits 5 minutes."

Words to the user: "a normal game", one plain step at a time, every wait with its length. Nothing about adb. What
they should see: the first seconds a little softer, sharper within the first minute or two; never a start that
stutters because it asked for too much.

## Before anything
- Queue CR committed; `git status --short` empty. Outside 03:45-05:30Z. Nobody playing (`/plugins/games/status`
  `active` and `paused` false).
- Only `privyhub-companion`, `privyhub-diag` and the session-review timer active.
- **Read the companion's `PRIVYHUB_*` lines and write the count down** (twenty-one on 12-04; do not assume it).
  `PRIVYHUB_REMOTE=1` present (the start at the floor rides the umbrella); `PRIVYHUB_LAN_START_RUNG`,
  `PRIVYHUB_START_RUNG` and `PRIVYHUB_LADDER_CLIMB` absent (an explicit start rung wins over the climb's floor).
- `python3 -m unittest discover -s tests/b325_ladder_climb` and `-s tests/b233_step_hold` → OK.

## 0. The way back, written first
- **Off** = move `~/.config/systemd/user/privyhub-companion.service.d/ladder-climb.conf` to `~/privyhub_dropins_off/`
  (as `ladder-climb.conf.<date>`), `systemctl --user daemon-reload`, **one** restart with nobody playing; read back
  the count before. Then every count of §2 put back (each edit reversed, the diff read back empty for those files).

## 1. On (one restart)
- `ladder-climb.conf`: exactly `[Service]` and `Environment=PRIVYHUB_LADDER_CLIMB=1`; `daemon-reload`; **one**
  `systemctl --user restart privyhub-companion`, nobody playing (to the user first, if near a screen: "The hub
  restarts — about a minute."). After: lines = before + 1; the journal since: no error, exception or traceback; the
  ladder log's newest `ladder_climb_config` row `ignored` false, `lan_start` "floor (with the umbrella)".

## 2. The counts, moved together (+1)
As `OVERLAY_HOME_ON_TASK.md` §2 did, every place that names the companion's lines: `tools/e1_suite.py` (a
`LADDER_CLIMB` name in `ADOPTED`, its words); `tools/party_add_game.py` `BARS` (`flag_lines_found`,
`flag_lines_task`); the six made-up folders' `range(N)`; `tests/b157_add_game/test_b157.py`'s two folders and its
pair check; `docs/memory/CURRENT.md` (a row for the line, the heading's count). Write each number before the change.
Suites once each: `e1_suite --self-test`, `tools/test_e1_remote.py`, `tests/diag_check`, `tests/trip_check`,
`tests/b157_add_game`, `tests/b325_ladder_climb`; then `grep` for the old count left behind.

## 3. One normal game from each device (the user's hands, about five minutes each)
- The TV box (on the house's Wi-Fi), then the tablet: "Please start a normal game and play for about five minutes;
  I will tell you when to stop." Then "Thank you — please go back to the PrivyHub menu and choose Don't Save."
- Read for each, no address or title written: the start rung (`start_rung` on the first `sample` row; `remote_config`'s
  class); every `transition` row with a `climb` object — when (`session_elapsed_ms`), from, to, `trigger` (`climb` or
  `climb_take_back` and its `why`); any `climb_retry_hold` refusal; any step down and its trigger; loss after FEC and
  unrecoverable groups per minute in the first minute and after; the user's own words.
- **Pass** = each started at its floor, climbed at least one rung inside its first minute where the stream was clean,
  and every take-back named its trouble. Anything else: say what, keep the line on unless the user says otherwise.

## 4. The close
The record `evidence/LADDER_CLIMB_ON_<date>.md` (the first line above, the counts before and after, the restart's
time, §3's rows); one KNOWN_ISSUES insertion. Nothing committed.
