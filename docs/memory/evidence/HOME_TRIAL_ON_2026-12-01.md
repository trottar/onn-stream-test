---
memory_schema: 1
as_of: 2026-12-01
status: EVIDENCE — session A, on the hub, 01:05Z. handoffs/HOME_TRIAL_ON_TASK.md STOPPED at "Before anything": the check `grep -c PRIVYHUB_HOME_TRIAL companion/plugins/games.py` → 1 read 3. NOT switched on; nothing changed for this task; the twenty-one lines as before; nothing committed
---

# HOME TRIAL ON — stopped before anything (2026-12-01)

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
