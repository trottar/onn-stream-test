---
memory_schema: 1
as_of: 2026-12-01
status: TASK HANDOFF — session A, on the user's go, the onn at home on F. Written by session B (queue CH, B279); NOT RUN. Does marking the stream's packets for the Wi-Fi's queues (PRIVYHUB_DSCP=1, B275) take the clumps away? And, only if the user can move the Opal, are the clumps the distance? Read first evidence/B275_THE_AIR_2026-12-01.md and evidence/ONN_BUILD_F_2026-12-01.md
---

# ONN AIR — the marking off and on, and the Opal near, one sitting on the onn

**Before anything:**
- Queue CH committed; `git status --short` empty. No game running.
- Only `privyhub-companion` and `privyhub-diag` active (and the review timer). Read the companion's lines; do not assume a count (twenty-two with the home trial).
- The onn on F `b35e7179…`, every `debug.privyhub.*` empty: left as it is.
- Ask the user, in plain words, **whether the Opal can be moved for one part** (near the TV, by their hand, put back after). The answer decides whether part N runs.

**The parts** (one PS2 game, one pad, save 1 each time; **7 minutes each, told by the clock**: "play until <time>"):
- **M0, the marking off:** today's lines.
- **M1, the marking on:** the sitting's drop-in `dscp.conf` with exactly `[Service]` and `Environment=PRIVYHUB_DSCP=1`. It is the sitting's, not a line: no count moves. `e3_state --check` reads 23 while it is in, as expected.
- **N, the Opal near** (only if the user said yes): the marking off. The Opal set by the user within a few steps of the TV, then put back after. **Not blind:** the user sees it moved; say so in the verdict.

**The drawn order:** M0 and M1 drawn, written in the pre-registration, not told to the user. N, when it runs, always last.

**Each part starts the same way, no game running:**
- set its drop-in (in or out); `systemctl --user daemon-reload`; **one** `systemctl --user restart privyhub-companion`;
- read back the drop-ins and the lines;
- then the user starts the game.

**The home trial held aside, cleanly:** the trial never draws the first stream after a companion restart (the device class is not known yet; `HOME_TRIAL_ON_…` §3). The restart before each part therefore keeps every part on today's 8+1 with no drop-in moved.
- **One stream a part.** If the user backs out and goes back in, the later stream may be drawn. Write its `home_trial` row's arm beside the part and in the verdict.

**Read per part** (`session_review.py ingest --settle-min 0` into a table copy; `frame_pace_read.py`; the rows):
- the user's one line; if it is mixed, ask once which it is closer to, "smooth" or "frame drops";
- **the arrivals over 50 ms** (`arr_last_over_50_share`), the hub's send gaps (`hub_send_over_50_share`, `hub_send_gaps_over_25`), `clumps_at`;
- late frames a minute, lost after FEC a minute, unrecoverable groups a minute;
- the link: `link_rssi_p50`, receive rate p50 and the rows at ≤ 58 Mbps, channel;
- press to shown p50 / p95;
- the `dscp` start row: M1 `video.read_back` 40 and `pad.read_back` 40; M0 and N no row. The report's `host.dscp` holds audio 48 when its socket opened.
- F has no `rx_sock_drops` (that is the next build's).

**The rules (written in the pre-registration before any data):**
- **The marking is better** if M1's arrivals over 50 ms are **under half of M0's** and the user's line for M1 is no worse than M0's. Otherwise "not shown".
- **The clumps are the distance** if N's arrivals over 50 ms are under half of the unmarked part's (M0). Otherwise "not the distance", and the verdict says the part was not blind.
- A part under 4 minutes is "short" and is not replayed. The verdict says so.
- **Nothing is adopted in the sitting.**

**The way back (written before any change):**
- `dscp.conf` moved to `~/privyhub_dropins_off/`; daemon-reload; one restart with no game running. Twenty-two drop-ins and lines.
- The Opal back where it was (the user).
- The onn untouched.

**The record:** `evidence/ONN_AIR_<date>.md`, ten lines first. Include:
- the pre-registration and its hash;
- per part: the readings above;
- the two rules' verdicts;
- each part's trial arm, if any drawn;
- the way back done.

One `KNOWN_ISSUES` insertion. Nothing committed. No address, channel owner, title or pad id in the record.
