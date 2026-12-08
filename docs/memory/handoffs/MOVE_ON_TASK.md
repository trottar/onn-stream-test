---
memory_schema: 1
as_of: 2026-12-08
status: TASK HANDOFF — session A, on the user's word only (Tuesday, before the trip). NOT RUN. Written by session B (queue DH, B416). Puts moving a game and a movie between the phone, the tablet and the TV box on for a sitting on real devices: ONE drop-in with nine lines (the four switch lines, queue DF's four, and B410's PRIVYHUB_START_LOCAL), ONE restart; then the sitting's read from the hub's rows. Twenty-seven lines on 12-08 (read it, do not assume it); thirty-six with the drop-in. No emulator. Trial lines are kept only by the user's own words
---

# MOVE ON — moving a game and a movie between real devices, for a sitting (nine lines, one restart)

**The record's first line must say:** "MOVING ON FOR A SITTING, AT THE USER'S WORD: nine trial lines in move-on.conf —
a game switches between the phone, the tablet and the TV box with its save kept beside it, a movie moves like a game,
each device sends its health and its movie's report, the hub writes its missing rows and an index of the devices'
session reports, and a movie's start never waits on the outside; absent, all of it is off and the hub is as before.
Kept after the sitting: <the lines the user's own words kept, or none>."

Words to the user: "the TV box", "the tablet", "the phone", "a game", "a normal game", "a movie", "the Tailscale app",
every wait with its length. Nothing about adb. In every record a movie is named only by its 12-hex hash, a device only
by its class (phone / tablet / TV); no address, network name, device id, game id, title or path.

## The nine lines (exact names, each `=1`)
| line | what it does | needs |
|---|---|---|
| `PRIVYHUB_SWITCH_INFLIGHT` | a switch in flight: the first device told at once, one join per switch | the kept `PRIVYHUB_SWITCH` |
| `PRIVYHUB_SWITCH_SAVE_ASIDE` | the switch's save kept beside it, in its own place (never the recovery save) | INFLIGHT |
| `PRIVYHUB_SWITCH_ONE_CALL` | the switch's own answer carries the join | INFLIGHT |
| `PRIVYHUB_SWITCH_WARM` | the stream kept warm across a switch | SAVE_ASIDE |
| `PRIVYHUB_DEVICE_HEALTH` | a device's health beat once a minute (`logs/device_health.jsonl`) | — |
| `PRIVYHUB_MOVIE_REPORT` | a movie's own report every 30 s and at its end (`logs/movie_sessions.jsonl`) | — |
| `PRIVYHUB_ROWS_MORE` | access rows with ` ms=N`, `overlay_peers`, `start_steps`, `move_left`, and (B411) one index line per saved device report (`logs/games/decoder_sessions_index.jsonl`) | — |
| `PRIVYHUB_MOVIE_MOVE` | Play on, Move to and Switch here for a movie | the kept `PRIVYHUB_CAST` |
| `PRIVYHUB_START_LOCAL` | (B410) a movie on the hub's own disk starts without waiting on the outside | — |

## Before anything (the gates; any one not met: no start, said to the user, asked again later)
- **The tree committed** but for this sitting's own record, and the commit holds queue DH's work: `grep -rl` of each of
  the nine names under `companion/` finds every one (`PRIVYHUB_START_LOCAL` included). If one is missing, stop: no
  half drop-in.
- **Nobody playing:** `/plugins/games/status` `active` and `paused` false.
- **No movie watched:** no `logs/vod_range.jsonl` row and no non-final `logs/movie_sessions.jsonl` row in the last
  3 minutes (the same 3 minutes the guard uses).
- **The outside answering** (both read without sudo; written "answered" or "not", no address): `tailscale status
  --json` shows the hub's own relay (`Self` has a relay and `Online` true), and `timedatectl show-timesync -p
  NTPMessage -p PollIntervalUSec` shows a server's answer inside one poll interval of now.
- Outside 03:45-05:30Z. Only `privyhub-companion`, `privyhub-diag` and the session-review timer active.
- **Read the companion's `PRIVYHUB_*` lines and write the count down** (twenty-seven on 12-08; do not assume it), names
  only. `PRIVYHUB_SWITCH`, `PRIVYHUB_SWITCH_FAIL_FAST` and `PRIVYHUB_CAST` among them; none of the nine in any kept
  drop-in; no proof drop-in in place.
- **The saves hashed, written down** (sha256, no path in the record): every slot 1-3 file of every system, the states
  folder, the recovery index `data/games/retroarch/privyhub_recovery_save.json` (or "absent"), and the user's kept PS2
  slot-8 file with its `.backup`.
- The suites once each, OK: `tests/b388_df`, `tests/b397_dg`, queue DH's tests, `tests/b346_switch`,
  `tests/b356_switch_inflight`, `tests/b357_switch_fast`, `tests/b359_switch_three_seconds`, `tests/client_contract`.
- The devices: each on a build from that commit (put there by the user's other chats, not by this task); **no
  `debug.privyhub.*` property set on any of them** (each new one is on unless `0`). Each device's build read from its
  own heartbeat (`app_version`, the start of `apk_sha256`): class, commit, hash start.

## 0. The way back, written first
- **Off** = move `~/.config/systemd/user/privyhub-companion.service.d/move-on.conf` to `~/privyhub_dropins_off/` (as
  `move-on.conf.<date>`), `systemctl --user daemon-reload`, **one** restart with nobody playing and no movie watched
  (the gates above, read again); the count read back equal to the count before, the same names.
- Off loses nothing: no save, no pairing, no setting. A switch's own kept save (`<state>.switch` with
  `privyhub_switch_save.json`) left from a failed switch is read and said before the restart, never deleted by hand.
- If the user's words keep some lines: `move-on.conf` moves off as above and, **in the same change**, a new drop-in
  holds only the kept lines (their needs kept with them); still one restart. The counts in the source then move once,
  as `CAST_ON_TASK.md` §2 lists them, by the number kept — a later step, its own record.

## 1. On (one restart)
- `move-on.conf`: exactly `[Service]` and the nine lines of the table, each `Environment=<name>=1`. `systemctl --user
  daemon-reload`; **one** `systemctl --user restart privyhub-companion`, the gates read again just before (to the user
  first: "The hub restarts — about a minute.").
- **The lines read back: thirty-six** (the count before + 9; names only, read from the companion's own environment).
  The journal since the restart: no error, exception or traceback.
- **Each feature's own read-back** (once, after the restart):
  - `/plugins/games/status` `cast.switch` = `{"v": 1, "fail_fast": 1, "inflight": 1, "save_aside": 1, "one_call": 1,
    "warm": 1}` (INFLIGHT, SAVE_ASIDE, ONE_CALL, WARM — each key only with its line).
  - `/plugins/games/status` `cast.movie` = `{"v": 1, "beat_s": 2.0}` (MOVIE_MOVE).
  - `/status` `diag` = `{"device_health": 1, "movie_report": 1}` (DEVICE_HEALTH, MOVIE_REPORT).
  - ROWS_MORE: the journal's access rows since the restart end in ` ms=N`; a new `logs/overlay_peers.jsonl` row within
    2 minutes; the index (`logs/games/decoder_sessions_index.jsonl`) gets its next line at the next saved device report
    — said "not yet" until a device has played.
  - START_LOCAL (B410's record names no status key for it; this is its read-back): the line in the running process's
    lines, and the first movie start of the sitting read for its hub time — its access row, which with MOVIE_MOVE on
    reads `POST /sources/<12-hex>/start … ms=N` (B414, ROWS_MORE's ` ms=N`), under 1,000 ms — said then.
  - The devices: after the restart each device's next poll and its first health beat read (class only).
- No count in the source moves for the sitting (a trial drop-in, like a proof's).

## 2. The sitting (the user's; this task does not run it)
The user moves a game and a movie between the phone, the tablet and the TV box: Move to, Play on, Switch here, in the
order the user likes. Nothing is asked of the user but their word after each ("did it pick up where it was?").

## 3. The sitting's read (after the user has moved a game and a movie; from the hub's rows only)
Read only: `logs/games/native_stream_recovery.log` (the `switch`, `cast` and `movie_move` events, each with its `step`),
`logs/movie_sessions.jsonl`, `logs/device_health.jsonl`, `logs/games/decoder_sessions_index.jsonl` (B411),
`logs/link_watch.jsonl` (B412, **only if the user installed it**; else "not installed"), `logs/vod_range.jsonl`, the
journal's access rows, and the saves' hashes. The rows carry the devices' own names: the record writes the class only.
The hub sees a press as its request's first row; the device's own press-to-request time is on the device, not here.

**One row per move**, in time order:

| # | time (Z, to the second) | a game / a movie | kind | from → to (class) | press → picture, ms by stage | the place right? | the save right? | refused / given back (the reason, the hub's words) | stall | connection, from / to (B411) | the hub's link misses inside (B412) | health beats around, from / to | the user's word |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

How each cell is read:
- **kind:** a game's Switch here = `switch_started`; its Move to = `move_started`; its Play on = `cast_requested`. A
  movie's `movie_move` rows' `kind`: `play` = Play on, `move` = Move to, `switch` = Switch here.
- **press → picture, by stage** (each from its own row, ms after the request's first row):
  a game's Switch here: told (`switch_started` `told_ms`), paused (`switch_paused` `ms`), kept (`switch_kept` `ms`),
  joined (`switch_one_call` `ms` / `move_joined`), warm (`warm_start` `warm`, `reaim_ms`), resumed (`cast_done`);
  a game's Move to / Play on: `move_started` or `cast_requested` → `cast_picked` → `move_joined` → `cast_done`;
  a movie: `movie_started` (`told_ms`) → `movie_picked` (`ms`) → `movie_done` (its stages, `picture_ms`). The total
  beside the budget, 3,000 ms.
- **the place:** a movie: the new device's start (`movie_started` `pos_ms`) against the first device's last beat
  (`beat_age_ms`, or its last `movie_sessions` row by the same hash): within 1 s, before rather than after. A game:
  resumed only after its kept save (`switch_kept ok=true` before `switch_resume_waited` and `cast_done`).
- **the save:** a game: `switch_kept ok=true`; the switch's own `privyhub_switch_save.json` gone after its done or
  RESUME; at the end, every hash of the "before" the same (the recovery index unchanged, or still absent). A movie: "—".
- **refused / given back:** `switch_refused`, `move_refused`, `cast_refused`, `join_refused`, `movie_refused`,
  `cast_failed`, `switch_join_failed`, `move_failed`, `movie_given_back`: the `reason` / `why`, and the hub's words
  where its answer carries them, a device's name written as its class.
- **stall:** a game: the index line's stall and loss counts for that device's session, and any stall row in the
  recovery log inside the move; a movie: its `movie_sessions` rows inside (`read_stalled`, errors, `read_gap`).
- **connection** (B411): each device's index line around the move: `device_class`, `path`, `path_why`,
  `overlay_decided_by`, `overlay_conn`. For a movie with no saved device report: the device's health beat's
  `connection.in_use`. No address.
- **the hub's link misses inside** (B412): the missed seconds in `logs/link_watch.jsonl` from 5 s before the move's
  first row to 5 s after its last; the longest run; the relay's state. "not installed" if B412 is not.
- **health beats around:** each device's `device_health` rows from 2 minutes before to 2 minutes after: how many,
  any gap over 90 s, `screen`, a change of `connection.in_use`, the TV box's `cpu.app_pct_one_core`.

Under the table, one line each: the moves by kind and what (how many of each met the 3,000 ms), the places right,
the saves right, the refusals, the stalls, the minutes the hub's link missed with nothing playing.

## 4. The lines kept or not, each by its own check
**A trial line is kept only by the user's own words**, and only with its own check met in this sitting and its needs
kept with it. No words, or a check not met: out with the rest (§0).
- `PRIVYHUB_SWITCH_INFLIGHT` ← every game's Switch here: `switch_started` with the first device told (`told_ms` under
  300), one join per switch (a second only as `join_refused`), no switch left half-done.
- `PRIVYHUB_SWITCH_SAVE_ASIDE` ← `switch_kept ok=true` in every switch, never resumed before it, the recovery index and
  every slot hash unchanged at the end. Kept only with INFLIGHT.
- `PRIVYHUB_SWITCH_ONE_CALL` ← one `move_joined` per switch (`pads=reaimed`), `switch_one_call ok=true`, no second
  launch call. Kept only with INFLIGHT.
- `PRIVYHUB_SWITCH_WARM` ← `warm_start warm=true` on every switch it could hold, no `warm_floor ok=false`, no
  `warm_hold_ended why=not_claimed` on a switch that joined. Kept only with SAVE_ASIDE.
- `PRIVYHUB_DEVICE_HEALTH` ← one beat a minute from each device in front (± 1); the file grepped for every address,
  the network's name, every device id and title: none; the TV box's `cpu.app_pct_one_core` under 1% of one core.
- `PRIVYHUB_MOVIE_REPORT` ← every movie watched: a row every 30 s and a `final` row, by hash, a RESUME's movie too.
- `PRIVYHUB_ROWS_MORE` ← access rows with ` ms=N`; `overlay_peers` once a minute; a `start_steps` row on each start;
  a `move_left` row on each refusal; one index line per saved device report, naming no id, name, title or address.
- `PRIVYHUB_MOVIE_MOVE` ← every movie move done with `picture_ms` within 3,000 ms and the place within 1 s before; a
  give-back, if any, at its bound with RESUME; every `movie_move` row's `movie` a 12-hex hash, never `unknown`; the
  `movie-*` access rows name no movie. Kept only with the kept `PRIVYHUB_CAST`.
- `PRIVYHUB_START_LOCAL` ← every movie start's hub time under 1,000 ms, including any started while B412 (if
  installed) saw the hub's link missing; never the 5,000-ms shape of a name lookup's timeout.

## 5. The close
In `evidence/MOVE_ON_<date>.md`: the first line above, the gates as read, the count before (27) and after (36), the
restart's time, each feature's read-back, each device's build (class, commit, hash start), §3's table, §4's lines with
the user's words quoted (verbatim but for swear words), and the off (or the kept drop-in) with its count read back.
The saves' hashes before and after. A redact check (no address, network name, device id or name, game id, title, path
or key). One KNOWN_ISSUES insertion. Nothing committed.
