---
memory_schema: 1
as_of: 2026-11-30
status: TASK HANDOFF — session A, on the user's go, on the hub (and one short stream from the onn). Written by session B (queue CF, B268); NOT RUN. Switch the home trial on (B266, PRIVYHUB_HOME_TRIAL=fec), the twenty-second companion line. Read first evidence/B266_HOME_TRIAL_2026-11-30.md
---

# HOME TRIAL ON — the twenty-second line, a test in progress

**The record's first line must say:** "A TEST IN PROGRESS, NOT AN ADOPTION: PRIVYHUB_HOME_TRIAL=fec draws one arm
(today / fec) for each direct-path tv session; the daily review reads it (`session_review.py trial`); adopting an
arm is the user's, later."

**Before anything:**
- Queue CF committed (`git status --short` empty).
- `grep -c PRIVYHUB_HOME_TRIAL companion/plugins/games.py` → 1.
- `python3 -m unittest discover -s tests/b266_home_trial` → OK.
- Outside 03:45-05:30Z.
- Only `privyhub-companion` and `privyhub-diag` are active (and the session-review timer).
- **No game running:** the hub's health reads `game_active` false and `native_stream_active` false.
- Read the companion's lines and write the count down (twenty-one expected; do not assume it).
- `PRIVYHUB_FEC_SCHEME` and `PRIVYHUB_FEC_SCHEME_LAN` are **absent** from the live environ (the trial stands aside if
  either is set). `PRIVYHUB_LINK_REPORT=1` is present (the slow-link split needs the receive rate).

## 0. The way back, written first
- **Off** = move `~/.config/systemd/user/privyhub-companion.service.d/home-trial.conf` to `~/privyhub_dropins_off/`,
  then `systemctl --user daemon-reload` and one `systemctl --user restart privyhub-companion`, **no game
  running**. A stream already running keeps the arm it started with until it ends.
- Then put every count in §2 back as it was, and drop the row from `docs/memory/CURRENT.md`.
- The trial's state file `data/home_trial_state.json` (git-ignored) is left as it is: it holds counts, the
  pair's next arm and the last arm, no address. A later run continues the pairs.

## 1. On (one restart)
- Write `home-trial.conf` with exactly `[Service]` and `Environment=PRIVYHUB_HOME_TRIAL=fec`.
- `systemctl --user daemon-reload`, then **one** `systemctl --user restart privyhub-companion`, with no game running.
  Note the time.
- **After:** the drop-in lines are the count read before + 1. The running companion's environment shows
  `PRIVYHUB_HOME_TRIAL` (read names only). The units are as before. The companion's log since the restart has no
  error, exception or traceback.

## 2. Every count that names the companion's lines, moved together (+1), as the step-hold adoption did
- `tools/e1_suite.py`: a `HOME_TRIAL = "PRIVYHUB_HOME_TRIAL=fec"` beside `PRESS_TIMING`, added to `ADOPTED`.
  Then `e1_suite --self-test` and the suites that read it, once: `tools/test_e1_remote.py`, `tests/` for
  `diag_check` / `trip_check` / `e3_state --check`.
- `tools/party_add_game.py` `BARS`: `flag_lines_found` 21 → 22 ("the twenty-two adopted lines") and
  `flag_lines_task` 23 → 24.
- The made-up folders' `range(21)` → `range(22)` in:
  - `tests/b157_add_game/test_b157.py` (and its check `(23, 21)` → `(24, 22)`);
  - `tests/b157_add_game/b157_scenario.py`, `tests/b162_solo_safe/b162_scenario.py`,
    `tests/b178_score_kind/b178_scenario.py`;
  - `tests/b214_variants/test_b214.py`, `tests/b171_more_saves/test_b171.py`.
- Run `tests/b157_add_game` once.
- `docs/memory/CURRENT.md`: row 22, marked "a test in progress".
- `grep -rn "range(21)\|twenty-one adopted" tools tests` must come back empty, or list what is left and why.

## 3. One short direct stream (the onn at home, the user's hands, about 2 minutes)
- **The first stream after the restart is never drawn:** the hub learns the onn is a tv from its first heartbeat.
  - The user starts any game, plays 30 s, backs out to the PrivyHub menu, and starts it again more than 10 minutes
    later.
  - Or, quicker: start, back out, and start again at once. The second start is drawn, and a third start within 10
    minutes keeps its arm.
- Read, with no address written down:
  - the recovery log's `home_trial` rows: the first "device class not known yet", the next "drawn" with `arm` and
    `draw` 1;
  - the heartbeat rows' `trial_arm` / `trial_draw`;
  - the report's `host.home_trial`;
  - after `session_review.py ingest`, the table row's `trial_arm`;
  - `session_review.py trial`: "today N play …; not yet".
- **Nothing on the screen** says the arm. Ask the user only "did anything look different?" and record the answer.

## 4. The close
- The record `evidence/HOME_TRIAL_ON_<date>.md`, starting with the first line above: the counts before and after,
  the restart's time, the rows read in §3, and the way back.
- `KNOWN_ISSUES` gets an insertion only.
- Nothing else changed; nothing committed.
