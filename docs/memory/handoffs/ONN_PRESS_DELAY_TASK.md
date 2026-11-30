---
memory_schema: 1
as_of: 2026-11-30
status: TASK HANDOFF — session A, on the user's go, the onn at home. Written by session B (queue CE, B263); NOT RUN. Do the press's two built switches (send on event; the encoder's depth at one) shorten press to shown? Read first evidence/B246_ONN_BACKGROUND_AND_WAITS_2026-11-30.md (B249) and evidence/B261_CHOICES_STICK_AND_CLUMPS_2026-11-30.md
---

# ONN PRESS DELAY — the press's two switches, one sitting on the onn

**Before anything:**
- Queue CE committed; `git status --short` empty; no game running. Read the companion's lines; do not assume a count.
- Only `privyhub-companion` and `privyhub-diag` are active (and the session-review timer).
- `PRIVYHUB_PRESS_TIMING=1` and `PRIVYHUB_SHOWN_PACE=1` are in the live environ.
- B262's histograms need two things. If either is missing, the parts still run and the histograms are "not read".
  - The hub: the companion restarted (no game running) on a commit that holds `companion/send_pace.py`.
  - The app: the next build (B261 + B262) on the onn, if Cowork has had it built and installed. On today's E,
    `frame_pace`, `shown_pace` and `press_timing` must still read 1.

## 0. The way back, written first
- **The hub:** the switch's drop-in is `~/.config/systemd/user/privyhub-companion.service.d/enc-depth.conf`
  (`PRIVYHUB_ENC_ASYNC_DEPTH=1`), only in parts D and B.
  - **Off** = move it to `~/privyhub_dropins_off/`, then `systemctl --user daemon-reload` and one
    `systemctl --user restart privyhub-companion` **with no game running**.
  - Done when the drop-ins and lines are back at the count read before anything, and `e1_suite` `ADOPTED` equals
    the live environ.
- **The onn:** `debug.privyhub.send_on_event` is set to 1 only in parts E and B.
  - **Off** = `setprop debug.privyhub.send_on_event ""`, read back empty.
  - Nothing installed by this task. The other properties are left as found.
- No other hub config, flag or unit is changed. The Opal is not touched.

## 1. Pre-register (before any change)
- Write `onn_press_delay_<date>/onn_press_delay_preregistration.md` with its sha256 beside it: the four parts, the
  drawn order, the rule below, and the measures.
- **The draw:** shuffle the four parts with `python3 -c "import random; ..."`. The order is recorded there and not
  told to the user until the rule is read.

## 2. The hand steps (one PS2 game, one pad, save 1 in every part, about 5 minutes each)
The four parts:
- **A, as today** (neither switch);
- **E, send on event** (the onn property);
- **D, the encoder's depth at one** (the hub drop-in);
- **B, both.**

Each switch is set before its part, with no game running, and read back. Each part runs the same way:
1. The user plays the save for 5 minutes, pressing as in normal play.
2. The user backs out to the PrivyHub menu.
3. The user gives one line: "How did the controls feel?"
4. Record the report's time and the line verbatim.

A part under 4 minutes is recorded as short and not replayed.

## 3. Read in every part (from the report and the table; each number names its file and field)
- **Press to shown:** p50 / p95 and the presses (`press_timing`), and each stage's p50 (`send_wait`, `dispatch`,
  `loop_wait`, `uplink`, `hub_apply`, `apply_to_capture`, `capture_to_forward`, `downlink`, `rx_to_shown`).
- **The panel's counts:** never shown and shown twice, a minute (`shown_pace.panel`, trust "panel"). **Late
  frames:** `stale_per_min`.
- **B262's histograms:** `hub_send_gap_hist`, `hub_send_gaps_over_25`, `hub_cap_to_send_hist`, `arr_first_hist` /
  `arr_last_hist`, `shown_hist` and `clumps_at`. Also loss after FEC and unrecoverable groups.
- **The user's one line.**

## 4. The rule (written before the data)
- **A switch is kept if** its own part's press to shown p50 is **3 ms or more below part A's**, and **nothing else
  is worse beyond its own spread**.
- **Worse beyond its own spread:** for each other measure (p95, late frames, never shown, shown twice, unrecoverable
  groups, the share of hub sends over 50 ms), the part's value exceeds part A's by more than the difference between
  the two parts not being compared. The user's line must be no worse than part A's.
- **Part B** is kept only if both switches are kept alone, or if it beats the better single part by 3 ms itself.
- **Not shown** = every switch stays off. Fewer than 15 presses in a part = that part's p50 "not read".

## 5. The close
- The way back (§0) before anything else.
- Then the record: `evidence/ONN_PRESS_DELAY_<date>.md`, ten lines first, the table, the rule read, and the user's
  four lines (verbatim, minus swear words).
- Nothing adopted; nothing committed.
