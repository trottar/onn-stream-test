---
memory_schema: 1
as_of: 2026-12-01
status: EVIDENCE — session A, on the hub (and one short stream from the onn), 01:11-01:27Z. handoffs/HOME_TRIAL_ON_TASK.md run again with Cowork's correction to its first check. The home trial ON: 22 lines (21 + home-trial.conf), one restart 01:11:58Z; an arm drawn on the second quick start (draw 1), recorded in the recovery row, the heartbeats, the report's hub side and the table; the trial line "not yet". A test in progress, not an adoption. Nothing committed
---

A TEST IN PROGRESS, NOT AN ADOPTION: PRIVYHUB_HOME_TRIAL=fec draws one arm (today / fec) for each direct-path tv session; the daily review reads it (`session_review.py trial`); adopting an arm is the user's, later.

# HOME TRIAL ON — the twenty-second line, a test in progress (2026-12-01)

## Before anything (01:11Z)
- 01:11Z: outside 03:25-05:30Z. `git status --short` empty at HEAD `8db4b22f` (task one and the stopped record
  committed).
- The corrected check (Cowork): `grep -c 'os.environ.get("PRIVYHUB_HOME_TRIAL")' companion/plugins/games.py` → **1**
  (the one line of code); the plain `grep -c PRIVYHUB_HOME_TRIAL` → 3, as expected (a comment and a docstring).
- `python3 -m unittest discover -s tests/b266_home_trial` → OK.
- Active: `privyhub-companion`, `privyhub-diag`, the review timer only.
- No game running: health `game_active` false, `native_stream_active` false; no emulator process.
- **The companion's lines before: 21** (21 drop-ins, 21 `PRIVYHUB_*` lines in the live environ).
- `PRIVYHUB_FEC_SCHEME` and `PRIVYHUB_FEC_SCHEME_LAN` absent; `PRIVYHUB_LINK_REPORT=1` present.
- The onn: F `b35e7179…`; every `debug.privyhub.*` empty. Left as it is.
- `data/home_trial_state.json` absent (no trial has run).

## 0. The way back (written before any change)
- **Off** = move `~/.config/systemd/user/privyhub-companion.service.d/home-trial.conf` to `~/privyhub_dropins_off/`,
  then `systemctl --user daemon-reload` and one `systemctl --user restart privyhub-companion`, **no game running**.
  A stream already running keeps the arm it started with until it ends.
- Then every count in §2 put back as it was (`git checkout` is not used: each edit reversed by hand, the diff read
  back empty for those files), and the `CURRENT.md` row 22 dropped.
- `data/home_trial_state.json` (git-ignored; counts, the pair's next arm, the last arm, no address) left as it is.

## 1. On (one restart)
- `home-trial.conf` written with exactly `[Service]` and `Environment=PRIVYHUB_HOME_TRIAL=fec`.
- daemon-reload, then **one** `systemctl --user restart privyhub-companion` at **01:11:58Z**, no game running
  (health idle, no emulator process).
- **After:** active; **22 drop-ins, 22 lines** (21 + 1); the live environ names `PRIVYHUB_HOME_TRIAL` (names read
  only); the units as before (the companion, diag, the timer); the companion's journal since the restart: no error,
  exception or traceback.

## 2. Every count that names the companion's lines, moved together (+1) (01:12-01:20Z)
- `tools/e1_suite.py`: `HOME_TRIAL = "PRIVYHUB_HOME_TRIAL=fec"` beside `PRESS_TIMING` (a comment above it: a test in
  progress, not an adoption, naming this record), added to `ADOPTED` (22); the comment "these twenty-one names" →
  "with HOME_TRIAL … these twenty-two names".
- `tools/party_add_game.py` `BARS`: `flag_lines_found` 21 → **22** ("the twenty-two adopted lines");
  `flag_lines_task` 23 → **24** ("PP-H4: twenty-four lines with the two flags").
- The made-up folders' `range(21)` → `range(22)` in `tests/b157_add_game/test_b157.py` (and its check `(23, 21)` →
  `(24, 22)`), `tests/b157_add_game/b157_scenario.py`, `tests/b162_solo_safe/b162_scenario.py`,
  `tests/b178_score_kind/b178_scenario.py`, `tests/b214_variants/test_b214.py`, `tests/b171_more_saves/test_b171.py`.
- **Two counts the task's list left out, moved as the step-hold adoption moved them** (`414f3743`, and again
  `3c924757`): `tests/b157_add_game/test_b157.py` line 203 (the made-up folder with the two flags) 23 → **24**, and line
  253 (the folder without) 21 → **22**. Found because the first run of `tests/b157_add_game` failed on exactly these
  two (24 ≠ 23, 22 ≠ 21); the task's heading ("every count … moved together, as the step-hold adoption did")
  covers them.
- `docs/memory/CURRENT.md`: row **22** (`PRIVYHUB_HOME_TRIAL=fec`, `home-trial.conf`, "a test in progress, not an
  adoption"); the heading "The twenty-one adopted lines" → "The twenty-two lines: twenty-one adopted, and row 22 a
  test in progress". (Its older paragraph "21 companion lines, rows 20 and 21" about the two measuring switches is
  history and left as it is.)
- **The suites, once each:** `e1_suite --self-test` E1_SUITE_SELF_TEST_OK; `tools/test_e1_remote.py` OK;
  `tests/diag_check` OK; `tests/trip_check` OK; `tools/e3_state.py --check` `"ok": true` (the live environ, 22 names,
  `PRIVYHUB_HOME_TRIAL=fec` among them; every drop-in present; apk CONFIRMED). `tests/b157_add_game`: first run
  **FAILED 2** (the two counts above), then, after moving them, **OK (17, 1 skipped)**: run twice in all.
- `grep -rn "range(21)\|twenty-one adopted" tools tests` → **empty**.
- The test runs used `TMPDIR=~/onn_f_work/tmp`; 11 small leftover dirs (260 kB) from the first, failed b157 run stay
  there (not cleaned by hand).

## 3. One short direct stream (01:22-01:23Z, the quick way)
- The user started a game, backed out to the PrivyHub menu, started it again at once, then ended it ("Done").
  Health after: `game_active` false, `native_stream_active` false; no emulator process.
- **The arm drawn is not written here** (the user is not told which). It is in the rows below, the same in each.
- **The recovery log's `home_trial` rows** (`logs/games/native_stream_recovery.log`):
  - 01:22:54Z, the first start: `arm` null, `draw` null, **why "device class not known yet"**;
  - 01:23:09Z, the second start: **why "drawn"**, `arm` set, **`draw` 1**, `kept` false.
- **The heartbeat rows:** the first stream's 3 rows carry no trial fields; the second stream's 5 rows after its
  first carry `trial` fec, `trial_arm` (the drawn arm), `trial_draw` 1 (its first row came before the fields).
- **The reports' hub side:** the first stream's report (01:23:02Z) has no `host.home_trial` (not drawn: the code adds
  nothing); the second's (01:23:19Z, 10.3 s) `host.home_trial` = `trial` fec, the drawn arm, `draw` 1, `kept` false.
- **The table after `session_review.py ingest --settle-min 0` into a copy** (`~/onn_f_work/trial_sessions_copy.jsonl`;
  the hub's own table untouched): the first stream `trial` / `trial_arm` / `trial_draw` empty; the second `trial` fec,
  `trial_arm` the drawn arm, `trial_draw` 1; both `device_class` tv, `slow_link` false, not play (seconds long).
- **`session_review.py trial`** on the copy: **"trial fec: today 0 play (0 slow-link), fec 0 (0); not yet"** (the two
  streams are not play, so no arm counts yet).
- `data/home_trial_state.json` now exists (keys: counts, draws, last arm and draw, last seen, pending, schema,
  trial; no address).
- Asked "did anything look different?": the user: **"Nope"**.

## 4. The close (01:27:39Z)
- **The companion's lines: 21 before, 22 after** (the twenty-one + `PRIVYHUB_HOME_TRIAL=fec`); the restart 01:11:58Z.
- Active: the companion, diag and the timer only; no game running. The onn: F, every `debug.privyhub.*` empty
  (untouched). The Opal not touched.
- `docs/KNOWN_ISSUES.md`: one line inserted (insertion only).
- Changed in the tree: this record; `tools/e1_suite.py`, `tools/party_add_game.py`, the six test files,
  `docs/memory/CURRENT.md`, `docs/KNOWN_ISSUES.md`. Nothing committed.
- **The trial runs from now on** at every direct-path tv stream (not the first after a companion restart); the daily
  review reads it. Off: §0.

## Outside git
- `~/onn_f_work/` (the table copy, the stopped record's copy, `tmp/` with the 11 leftover test dirs). Nothing deleted.

---

**Run again (above).** The first attempt, stopped at 01:05Z, kept as it was:

> status: EVIDENCE — session A, on the hub, 01:05Z. handoffs/HOME_TRIAL_ON_TASK.md STOPPED at "Before anything": the check `grep -c PRIVYHUB_HOME_TRIAL companion/plugins/games.py` → 1 read 3. NOT switched on; nothing changed for this task; the twenty-one lines as before; nothing committed

### HOME TRIAL ON — stopped before anything (2026-12-01, the first attempt)

1. **Not switched on.** The task's first line ("A TEST IN PROGRESS, NOT AN ADOPTION: …") is not used: no trial runs.
2. **The step that did not go as written:** `grep -c PRIVYHUB_HOME_TRIAL companion/plugins/games.py` → the task
   expects **1**; it read **3** at HEAD `248b88a4`:
   - line 67, a comment ("B266: the home trial, … (PRIVYHUB_HOME_TRIAL=fec). Absent = today: nothing imported.");
   - line 69, the one line of code that reads the switch (`os.environ.get("PRIVYHUB_HOME_TRIAL") … == "fec"`);
   - line 4530, a docstring ("… only under PRIVYHUB_HOME_TRIAL=fec").
   The code is what B266 describes; the expected count looks like it counts the code line only. Per the prompt
   ("if any step does not go as written: stop"), stopped. **For Cowork:** correct the check (for example, 3, or
   a count of the code line only) and send the read line again.
3. **The other checks, read before stopping (all as the task expects):**
   - the tree: nothing but task one's record and pin (`ONN_BUILD_F_2026-12-01.md`, its pre-registration, the three
     pin files, one `KNOWN_ISSUES` insertion) — the prompt's replacement for "git status empty";
   - `python3 -m unittest discover -s tests/b266_home_trial` → OK;
   - 01:05Z: outside 03:45-05:30Z;
   - active: `privyhub-companion`, `privyhub-diag`, the review timer only;
   - health: `game_active` false, `native_stream_active` false;
   - **the companion's lines: 21** (21 drop-ins, 21 `PRIVYHUB_*` lines in the live environ);
   - `PRIVYHUB_FEC_SCHEME` and `PRIVYHUB_FEC_SCHEME_LAN` absent; `PRIVYHUB_LINK_REPORT=1` present.
4. **The home trial was not on during task one's parts** (no `home-trial.conf`; no `PRIVYHUB_HOME_TRIAL` line live
   at any point).
5. **The way back:** nothing to take back — no drop-in written, no restart, no count moved, no `CURRENT.md` row.
   `data/home_trial_state.json` not created by this session.
