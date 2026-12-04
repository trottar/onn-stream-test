---
memory_schema: 1
as_of: 2026-12-04
status: TASK HANDOFF — session A, on the user's word only (asked at the end of the cast sitting, or later). NOT RUN. Switch on Play on TV, Move a running game, the take-it-over-or-leave-it question and the PS2 start fix for good (PRIVYHUB_CAST=1; B332-B336, B340). The line would be the twenty-second (twenty-one on 12-04: read it, do not assume it)
---

# CAST ON — Play on TV and Move, kept (one line, one restart)

**The record's first line must say:** "PLAY ON TV AND MOVE, AT THE USER'S WORD: PRIVYHUB_CAST=1 — a paired phone or
tablet can start a game on a TV that has PrivyHub open, a running game can be moved between two paired devices, a
second device asking for a game while another plays is asked take it over or leave it, and a PS2 game's start waits
for its emulator; absent, all of it is off and the hub is as before."

Words to the user: "the TV box", "the tablet", "the phone", "a game", every wait with its length. Nothing about adb.

## Before anything
- The tree committed but for this sitting's own record; outside 03:45-05:30Z; nobody playing (`/plugins/games/status`
  `active` and `paused` false).
- Only `privyhub-companion`, `privyhub-diag` and the session-review timer active.
- **Read the companion's `PRIVYHUB_*` lines and write the count down** — the count **without** the proof's
  `cast-proof.conf` (twenty-one on 12-04; do not assume it). `PRIVYHUB_CAST` is in no kept drop-in.
- `python3 -m unittest discover -s tests/b332_cast`, `-s tests/b334_ps2_continue`, `-s tests/b336_move_join` → OK.
- The cast proof's records exist and read met: `evidence/CAST_PROOF_2026-12-04.md` (11/12),
  `evidence/CAST_PROOF_AGAIN_2026-12-04.md` (3/3), and this sitting's three tries at the TV with the user's words.

## 0. The way back, written first
- **Off** = move `~/.config/systemd/user/privyhub-companion.service.d/cast.conf` to `~/privyhub_dropins_off/` (as
  `cast.conf.<date>`), `systemctl --user daemon-reload`, **one** restart with nobody playing; read back the count
  before. Then every count of §2 put back (each edit reversed, the diff read back empty for those files).
- Off loses nothing: no save, no pairing, no setting; the apps show today's screens again at their next status read.

## 1. On (one restart)
- `cast.conf`: exactly `[Service]` and `Environment=PRIVYHUB_CAST=1`. If the proof's `cast-proof.conf` is still in
  place, it comes out **in the same change**, so one restart covers both. `daemon-reload`; **one**
  `systemctl --user restart privyhub-companion`, nobody playing (to the user first: "The hub restarts — about a
  minute.").
- **After:** lines = the count before + 1 (names read only); no `cast-proof.conf`; `status` carries `cast`; the
  journal since the restart: no error, exception or traceback.

## 2. The counts, moved together (+1)
As `OVERLAY_HOME_ON_TASK.md` §2 lists them and `LADDER_CLIMB_ON_TASK.md` §2 repeats — every place that names the
companion's lines: `tools/e1_suite.py` (a `CAST` name in `ADOPTED`, its words); `tools/party_add_game.py` `BARS`
(`flag_lines_found`, `flag_lines_task`); the six made-up folders' `range(N)`; `tests/b157_add_game/test_b157.py`'s
two folders and its pair check; `docs/memory/CURRENT.md` (a row for the line, the heading's count). **Write each
number before the change.** If another line goes on in the same sitting, the counts move once, to where both leave
them. Suites once each: `e1_suite --self-test`, `tools/test_e1_remote.py`, `tests/diag_check`, `tests/trip_check`,
`tests/b157_add_game`, `tests/client_contract`, `tests/b332_cast`, `tests/b334_ps2_continue`,
`tests/b336_move_join`; then `grep` for the old count left behind; `e3_state --check` read at the close.

## 3. The close
In the sitting's record (or `evidence/CAST_ON_<date>.md` if run on its own): the first line above, the counts before
and after, the restart's time, which devices have a build that knows casts (class, commit, the start of the hash).
One KNOWN_ISSUES insertion. Nothing committed.
