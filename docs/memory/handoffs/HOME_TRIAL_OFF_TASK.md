---
memory_schema: 1
as_of: 2026-12-03
status: TASK HANDOFF — session A, on the user's word, on the hub only (no stream). Written by session B (queue CO, B311); NOT RUN. Switch the home trial off (PRIVYHUB_HOME_TRIAL=fec, line 22): it draws only direct-path sessions from a tv, and the onn no longer plays on the hub's own Wi-Fi; the trial's rows kept
---

# HOME TRIAL OFF — line 22 out, its rows kept

**The record's first line must say:** "THE HOME TRIAL OFF AT THE USER'S WORD, NOT DECIDED: it drew 3 sessions (fec 2,
today 1; the review counts today 0 and fec 2 play sessions of 5 minutes or more against the rule's 20 a side and 5
on a slow link); nobody is left to draw (the onn plays through PrivyHub's own connection); its rows and state kept."

**What the trial holds (B311, read 2026-12-03):**
- `data/home_trial_state.json` (git-ignored; counts, the pair's next arm, no address): draws **3** — `fec` 2, `today`
  1; the last draw 12-02 03:30Z; one pending entry.
- `session_review.py trial`: "today 0 play (0 slow-link), fec 2 (1); **not yet**" — the rule (B267) needs 20 play
  sessions an arm (≥ 300 s) and 5 slow-link sessions an arm. No verdict is near: at the onn's 12-01/12-02 pace it was
  weeks away, and since 12-03 there is no one to draw.
- **Why no one:** line 22 draws a stream on the direct path (a client address that is not an overlay address) from a
  "tv". Since 12-03 the onn plays on the house's Wi-Fi through PrivyHub's own connection: every stream is an overlay
  session (`overlay_in_app`), never drawn ("not the direct path"). The tablet is a handheld: never drawn.

## Before anything
- Queue CO committed; `git status --short` empty. Outside 03:45-05:30Z. Nobody playing (`/plugins/games/status`
  `active` and `paused` false).
- Only `privyhub-companion` and `privyhub-diag` active (and the session-review timer).
- **Read the companion's lines and write the count down** (twenty-two expected; do not assume it). If
  `OVERLAY_HOME_ON_TASK.md` ran first, twenty-three: every number below one higher; write the numbers you will use
  before any change.
- `~/.config/systemd/user/privyhub-companion.service.d/home-trial.conf` holds exactly `[Service]` and
  `Environment=PRIVYHUB_HOME_TRIAL=fec`.

## 0. The way back, written first
- **On again** = `HOME_TRIAL_ON_TASK.md` §1-§2 (the file put back from `~/privyhub_dropins_off/`, one restart, every
  count +1, the `CURRENT.md` row back). The state file was never touched: a later run continues the pairs.

## 1. Off (one restart)
- Move `home-trial.conf` to `~/privyhub_dropins_off/home-trial.conf.<date>` (never deleted).
- `systemctl --user daemon-reload`; **one** `systemctl --user restart privyhub-companion`, nobody playing. Note the
  time.
- **After:** drop-ins and `PRIVYHUB_*` lines = the count before − 1 (names read only); `PRIVYHUB_HOME_TRIAL` absent;
  the units as before; the companion's journal since the restart: no error, exception or traceback.

## 2. Every count that names the companion's lines, moved back together (−1)
The reverse of HOME_TRIAL_ON's §2 (`evidence/HOME_TRIAL_ON_2026-12-01.md`), **with the two it missed at first**:
- `tools/e1_suite.py`: `HOME_TRIAL` out of `ADOPTED` (the constant may stay, with a comment "off at the user's word,
  <date>"); the comment's count "twenty-two names" → "twenty-one".
- `tools/party_add_game.py` `BARS`: `flag_lines_found` 22 → **21**; `flag_lines_task` 24 → **23**.
- `range(22)` → `range(21)` in `tests/b157_add_game/test_b157.py`, `tests/b157_add_game/b157_scenario.py`,
  `tests/b162_solo_safe/b162_scenario.py`, `tests/b178_score_kind/b178_scenario.py`, `tests/b214_variants/test_b214.py`,
  `tests/b171_more_saves/test_b171.py`.
- **The two:** `tests/b157_add_game/test_b157.py` the made-up folder with the two flags 24 → **23** (today line 203),
  the folder without 22 → **21** (line 253); its check `(24, 22)` → **`(23, 21)`** (line 282).
- `docs/memory/CURRENT.md`: row 22 kept as history with "off, <date>, at the user's word" (not deleted); the heading's
  count back to twenty-one.
- **The suites, once each:** `e1_suite --self-test`; `tools/test_e1_remote.py`; `tests/diag_check`;
  `tests/trip_check`; `tests/b157_add_game`; `tests/b266_home_trial` (the trial's own tests do not need the line);
  `tools/e3_state.py --check` (`ok` true with B306 in the tree).
- `grep -rn "range(22)\|twenty-two adopted" tools tests` → empty, or what is left and why.

## 3. Kept, not touched
- `data/home_trial_state.json`; the heartbeat rows' `trial_arm` / `trial_draw`; the reports' `host.home_trial`; the
  session table's `trial_arm` column; `session_review.py trial` still reads them ("not yet", the same counts).

## 4. The close
- The record `evidence/HOME_TRIAL_OFF_<date>.md`, the first line above, then the counts before and after, the
  restart's time, `session_review.py trial`'s line read after. One KNOWN_ISSUES insertion. Nothing committed.
