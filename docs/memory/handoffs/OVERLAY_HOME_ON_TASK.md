---
memory_schema: 1
as_of: 2026-12-03
status: TASK HANDOFF — session A, on the user's word, on the hub (and one short stream from the onn). Written by session B (queue CO, B305); NOT RUN. Switch on B289's overlay-home start (PRIVYHUB_OVERLAY_HOME_START=1), the twenty-third companion line, with B305's read (the house one step beyond the Opal) in the tree
---

# OVERLAY HOME ON — the twenty-third line: the onn on the house's Wi-Fi starts like home

**The record's first line must say:** "THE TWENTY-THIRD LINE, AT THE USER'S WORD: PRIVYHUB_OVERLAY_HOME_START=1 — an
overlay session whose far end the hub reads as at home (`overlay_home.at_home`) starts at the home rung, class
`overlay-home`, instead of the floor; every other overlay session as before."

Words to the user: "a normal game", one plain step at a time, every wait with its length. Nothing about adb.

**Why:** on 12-03 both parts and the close's stream started at the floor (4000): the hub read the onn as not at home
(`why: not_upstream`; `private` false). B305 (`evidence/B305_INAPP_LIVING_WITH_2026-12-03.md`): its far end was the
house's public address, which is the hub's own; the read now counts that (`how: same_public`), and a private far end
reached direct beyond the Opal (`beyond_upstream`), under the same 25 ms ping bound. A phone far away reads its own
public address or a relay: not at home.

## Before anything
- Queue CO committed; `git status --short` empty. Outside 03:45-05:30Z.
- `python3 -m unittest discover -s tests/b305_overlay_home_beyond` and `-s tests/b289_overlay_home` → OK.
- Only `privyhub-companion` and `privyhub-diag` active (and the session-review timer).
- **Nobody playing:** `/plugins/games/status` `active` and `paused` false.
- **Read the companion's lines and write the count down** (twenty-two expected with the home trial; do not assume
  it). If the home trial was switched off first (`HOME_TRIAL_OFF_TASK.md`), the count is twenty-one and every number
  below is one lower: write the numbers you will use before any change.
- `PRIVYHUB_REMOTE=1` present in the live environ (the umbrella: the line is read only with it);
  `PRIVYHUB_OVERLAY_HOME_START` absent.

## 0. The way back, written first
- **Off** = move `~/.config/systemd/user/privyhub-companion.service.d/overlay-home.conf` to `~/privyhub_dropins_off/`
  (as `overlay-home.conf.<date>`), `systemctl --user daemon-reload`, **one** `systemctl --user restart
  privyhub-companion` with nobody playing. Read back: the count before.
- Then every count in §2 put back as it was (each edit reversed by hand, the diff read back empty for those files), and
  the `CURRENT.md` row dropped.

## 1. On (one restart)
- Write `overlay-home.conf` with exactly `[Service]` and `Environment=PRIVYHUB_OVERLAY_HOME_START=1`.
- `systemctl --user daemon-reload`; **one** `systemctl --user restart privyhub-companion`, nobody playing. To the user
  first, if they are near the TV: "The hub restarts — about a minute; the TV may say the hub is away." Note the time.
- **After:** drop-ins and `PRIVYHUB_*` lines = the count before + 1 (names read only); the units as before; the
  companion's journal since the restart: no error, exception or traceback.

## 2. Every count that names the companion's lines, moved together (+1)
As HOME_TRIAL_ON did (`evidence/HOME_TRIAL_ON_2026-12-01.md` §2), **with the two it missed**:
- `tools/e1_suite.py`: `OVERLAY_HOME = "PRIVYHUB_OVERLAY_HOME_START=1"` beside `HOME_TRIAL`, added to `ADOPTED`; the
  comment "these twenty-two names" → "with OVERLAY_HOME these twenty-three names".
- `tools/party_add_game.py` `BARS`: `flag_lines_found` 22 → **23** ("the twenty-three adopted lines");
  `flag_lines_task` 24 → **25** ("PP-H4: twenty-five lines with the two flags").
- The made-up folders' `range(22)` → `range(23)` in `tests/b157_add_game/test_b157.py`,
  `tests/b157_add_game/b157_scenario.py`, `tests/b162_solo_safe/b162_scenario.py`,
  `tests/b178_score_kind/b178_scenario.py`, `tests/b214_variants/test_b214.py`, `tests/b171_more_saves/test_b171.py`.
- **The two HOME_TRIAL_ON missed at first:** `tests/b157_add_game/test_b157.py` the made-up folder with the two flags
  (`glob("*.conf")` … 24 → **25**, today line 203) and the folder without (22 → **23**, today line 253); and its check
  `(24, 22)` → **`(25, 23)`** (line 282).
- `docs/memory/CURRENT.md`: row **23** (`PRIVYHUB_OVERLAY_HOME_START=1`, `overlay-home.conf`, B289 + B305, "at the
  user's word, 2026-…"); the heading's count moved.
- **The suites, once each:** `e1_suite --self-test`; `tools/test_e1_remote.py`; `tests/diag_check`;
  `tests/trip_check`; `tests/b157_add_game` (if it fails, read which count, move it, run once more and say so);
  `tools/e3_state.py --check` (`ok` true needs B306's change live — see B305's record; if it reads false only for the
  onn's adb, say so, not a stop).
- `grep -rn "range(22)\|twenty-two adopted" tools tests` → empty, or list what is left and why.

## 3. One short stream from the onn (the user's hands, about two minutes)
- To the user: "Please start a normal game on the TV and play for about a minute; I will tell you when to stop." Then
  "Thank you — please go back to the PrivyHub menu and choose Don't Save."
- Read, with no address written: the recovery log's `remote_config` row for the session — **class `overlay-home`**,
  `overlay_home.at_home` true, its `how` (`same_public` expected on the house's Wi-Fi) and `rtt_ms`; the start rung
  (`lan_start_rung` in the row / the live controller's start in the recovery log) — **not the floor (4000)**; the
  raw client report's `path: overlay_in_app`, direct.
- **Not at home** (`at_home` false): its `why` and the five booleans into the record; the line stays on (every other
  session is as before) unless the user says otherwise; one KNOWN_ISSUES line.
- `slow`: the `rtt_ms` into the record (the onn's Wi-Fi may ping over 25 ms at times; a bound change is Cowork's).

## 4. The close
- The record `evidence/OVERLAY_HOME_ON_<date>.md`, the first line above, then: the counts before and after, the
  restart's time, §3's rows, the way back. One KNOWN_ISSUES insertion. Nothing committed.
