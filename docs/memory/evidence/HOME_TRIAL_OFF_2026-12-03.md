---
memory_schema: 1
as_of: 2026-12-03
status: EVIDENCE — session A, at the user's word ("Yes to both", 16:42Z), handoffs/HOME_TRIAL_OFF_TASK.md run as written, together with OVERLAY_HOME_ON (one restart, 16:43:27Z). Line 22 off; its rows and state kept. Nothing committed
---

THE HOME TRIAL OFF AT THE USER'S WORD, NOT DECIDED: it drew 3 sessions (fec 2, today 1; the review counts today 0 and fec 2 play sessions of 5 minutes or more against the rule's 20 a side and 5 on a slow link); nobody is left to draw (the onn plays through PrivyHub's own connection); its rows and state kept.

1. **Before:** `home-trial.conf` exactly `[Service]` + `Environment=PRIVYHUB_HOME_TRIAL=fec`; 22 lines; nobody playing; the two
   units and the timer only. `session_review.py trial`: "trial fec: today 0 play (0 slow-link), fec 2 (1); not yet".
2. **Off:** `home-trial.conf` moved to `~/privyhub_dropins_off/home-trial.conf.2026-12-03` (never deleted); with OVERLAY_HOME_ON's
   drop-in, one `daemon-reload` and **one restart 16:43:27Z**; `PRIVYHUB_HOME_TRIAL` absent; the journal since: no error.
3. **Counts:** 22 → 22 (one in, one out); none edited — each ends where it began (`ONN_LIVING_WITH_2026-12-03.md` §7).
4. **Names:** `tools/e1_suite.py` `HOME_TRIAL` out of `ADOPTED`, the constant kept with "OFF at the user's word, 2026-12-03";
   `CURRENT.md` row 22 kept as history, "off, 2026-12-03, at the user's word".
5. **Suites, once each:** `e1_suite --self-test`, `tools/test_e1_remote.py`, `tests/diag_check`, `tests/trip_check`,
   `tests/b157_add_game` (1 skipped), **`tests/b266_home_trial`**: all OK; `e3_state --check` at the close `ok` true.
6. **Kept, not touched:** `data/home_trial_state.json` (sha256 `7757a07a…` before and after), the heartbeat rows'
   `trial_arm` / `trial_draw`, the reports' `host.home_trial`, the table's `trial_arm`.
7. **Read after:** `session_review.py trial`: "trial fec: today 0 play (0 slow-link), fec 2 (1); not yet" — the same.
8. **The way back** (not taken): `HOME_TRIAL_ON_TASK.md` §1-§2 — the file back from `~/privyhub_dropins_off/`, one restart,
   `HOME_TRIAL` back in `ADOPTED`, `CURRENT.md`'s row 22 back.
9. One KNOWN_ISSUES insertion. Nothing committed.
10. The Opal not touched.
