---
memory_schema: 1
as_of: 2026-12-06
status: TASK HANDOFF — NOT RUN. The proof of queue DF (B388 the join's two fix-ups; B389 a switch's kept save in its own place under SAVE_ASIDE; B390 a pull from an older build refused at once in the kept PRIVYHUB_SWITCH; B391 the device's health under the new PRIVYHUB_DEVICE_HEALTH; B392 a movie's own report under the new PRIVYHUB_MOVIE_REPORT; B393 the missing rows under the new PRIVYHUB_ROWS_MORE; B394 a movie moves like a game under the new PRIVYHUB_MOVIE_MOVE; B395 the built-in connection first with the Tailscale app as its fallback, app only). Part one with nobody at a TV; part two only at the user's "ready". Written by session B (queue DF); the record is evidence/B388_MOVE_ANYTHING_AND_DIAGNOSTICS_2026-12-06.md.
---

# MOVE ANYTHING PROOF — a game and a movie between every device, and a night's diagnostics

Words to the user: "the TV box", "the tablet", "the phone", "a game", "a movie", every wait with its length. Nothing
about adb. A movie is named in every record only by its 12-hex hash; a device by its class and its user's name.

## Before anything
- The tree committed (the commit that holds queue DF's work); outside 03:45-05:30Z; nobody playing; only
  `privyhub-companion`, `privyhub-diag` and the session-review timer active. **Read the `PRIVYHUB_*` lines and write the
  count down** (do not assume it); none of the four new lines below in a kept drop-in.
- `tests/b388_df` (38) → OK; `tests/b346_switch`, `b356_switch_inflight`, `b357_switch_fast`, `b359_switch_three_seconds`,
  `b365_switch_last_seconds`, `b372_tv_casts_and_stalls`, `client_contract` → OK. The JVM `B388JoinAsksTest`,
  `B391B395DiagMoveTest`, `B238BuildIdentityTest` → OK.
- **The recovery save and slots hashed** (B389): every slot 1-3 file of every system, the states folder, the recovery
  index `data/games/retroarch/privyhub_recovery_save.json` (absent on 12-06: write "absent") and **the PS2 slot-8
  file of the 06:54Z save with its `.backup`** (the one the user may want offered again; see the record). Written down.
- **B390 is not a line:** it is the kept PRIVYHUB_SWITCH's own code and takes effect at the first restart below. Until
  then the live hub still lets an older build's game be pulled (the 12-06 06:5xZ failures).
- The emulator's test build from that commit; the TV box's by this session; the phone's and the tablet's through the
  user's other chat. **No `debug.privyhub.*` property set anywhere** (each new one is on unless `0`):
  `rebuild_not_yet`, `fall_back_after_ask`, `device_health`, `movie_report`, `movie_move`, `conn_fallback`.

- **Queue DG (inserted) — the outside first, and the guard.** The run begins only when **the overlay's relay and a
  time server both answer on the hub**: `tailscale status --json` shows the hub's own relay (its `Self` has a relay and
  `Online` true), and `timedatectl show-timesync -p NTPMessage -p PollIntervalUSec` shows a server's answer whose
  receive time is inside one poll interval of now (both read without sudo; no address written down; "answered" or
  "not"). Either not: no start, said, and asked again later. If either goes unanswered
  for more than 5 minutes once the run is going, the run stops at once: `python3 tools/proof_guard.py stop-now --dir <D>`, and the
  guard's own end does the rest (below). `HUB_DOWN_2026-12-06.md` is why.
- **Queue DG (inserted) — the guard before the restart.** `python3 tools/proof_guard.py start --dir <D> --limit-min 120
  --dropin <the proof drop-in> --pairings <paired_devices.json> --pairings-copy <the copy>` reads the last run's
  rows first (and refuses while one fired and did not finish); then `setsid nohup python3 tools/proof_guard.py watch --dir <D> &`.
  Each thing the run starts is registered the moment it starts (`register --kind emulator|pid|device`); **every step
  below begins with `beat`**, and any wait over a minute is `wait --seconds N`. At the run's own end, `end` (the
  guard changes nothing). If the runner goes quiet for 10 minutes or the limit passes, the guard ends the movie and
  the game the ordinary way, the emulator, its adb server, every scripted device, sink and watcher, writes the
  pairings back, moves the drop-in off, daemon-reloads and restarts the companion once — never while a real device
  plays or watches. Its rows (`guard_actions.jsonl`) are read at the next run's start. **No movie is ever left
  playing unattended: a movie a check starts is stopped by that check.**
- **Queue DG (inserted) — the before-checks add** `tests/b397_dg` (the guard and B398-B402's hub tests) and the JVM
  `B398B402MovieTest` and queue DG's app tests → OK; and `debug.privyhub.main_watchdog` among the properties never set.

## Part one — nobody at a TV
1. **ONE proof drop-in** `move-anything-proof.conf`: `PRIVYHUB_DEVICE_HEALTH=1`, `PRIVYHUB_MOVIE_REPORT=1`,
   `PRIVYHUB_ROWS_MORE=1`, `PRIVYHUB_MOVIE_MOVE=1` (MOVIE_MOVE needs the kept PRIVYHUB_CAST); `daemon-reload`, **one
   restart while nobody plays**, the count read back (+4). The status once: `diag` says `device_health: 1` and
   `movie_report: 1`; `cast.movie` says `{"v": 1, "beat_s": 2.0}`.
2. The emulator under queue CM's rules (headless, its own adb server and serial; `logcat` to the scratch folder,
   restarted with `-T` after any `adb root`) and **three scripted devices** under a test pairing (`paired_devices.json`
   copied first): S1 switch-aware and movie-aware (polls `sw=1&mm=1`), S2 an older build (polls with neither), S3
   movie-aware only for the two-movie check. **After the restart, every scripted poller is started again** before any
   target list is read.
3. **B390 — the refused pull, twice.** S2 holds a game (its launch; its polls without `sw=1`). The emulator's Switch
   here (its bar) → at once, no pause: the words **"<S2's name>'s PrivyHub needs updating before its game can be
   switched here. End the game there, or use Move to on <S2's name>."**; a `switch_refused reason=holder_needs_update`
   row; **no `switch_paused` row, no kept save**; S2's game still running. Then S1's own Move to S2 (today's path):
   it goes, as before. Ended Don't Save.
4. **B389 — the recovery save unchanged.** Five switches emulator ↔ S1 under SAVE_ASIDE: each `switch_kept` writes
   `<state>.switch` and `privyhub_switch_save.json` (never the recovery index); each done drops them. Then one failed
   pull (S1 never joins: the 45-s bound) with RESUME on the emulator, and one ended Don't Save after a failed switch.
   **The hashes again: every slot, the states folder, the recovery index (or its absence) and the PS2 slot-8 file the
   same.** A PS2 game once: its switch save in the scratch slot 9, never slot 8.
5. **B391 — the beat.** The emulator in front 5 minutes (menu, a game, a movie): **one `device_health` row a minute**
   in `logs/device_health.jsonl` (class, user's name, `why=beat`, `screen`), never two inside 10 s; the game's report
   and the movie's records carry the same block. Grep the file for every address, the network's name, every device
   id, every title: none. The block's `cpu.app_pct_one_core` written down per beat (the emulator's, not the TV box's).
6. **B392 — a movie's record.** A movie 3 minutes on the emulator: a row every 30 s and a `final: true` row at its
   end, in `logs/movie_sessions.jsonl`, each by its hash (the same as its `vod_log` range rows' id). Once, its reads cut
   for 10 s (the emulator's network off and on): a `read_timeout` error with `retry_by: app`, the reads' `read_gap`
   and a `reopen_behind` if the retry opens behind — each with its time.
7. **B393 — the rows.** Access rows end in ` ms=N`; `logs/overlay_peers.jsonl` once a minute (class, user's name,
   `direct`/`relayed`/`gone`, the unnamed counts; no address); a `start_steps` row on each start (old stream, stop,
   spawn, prepare, check, session); a `move_left` row on 3's refusal and on 4's failed pull (who holds the game,
   whether an old stream runs).
8. **B394 — a movie moves, on the emulator and S1/S2/S3:**
   (a) **Play on** — a movie's long-press on the emulator → "Play on <S1>" → S1's poll has `movie_pickup` at 0 →
   S1's `movie-started` → `movie_done`. (b) **Move to** — the emulator's movie, its stop button → "Move to <S1>" → the
   emulator stops at once with "Moved to <S1>"; S1's pickup `pos_ms` within 1 s before the emulator's place. (c)
   **Switch here** — S1 beats a movie; the emulator's menu shows "Playing on <S1> · SWITCH HERE"; pressed: S1's next
   beat answers `moved`; the emulator starts at S1's place less 0.5 s; logcat `movie move stages told_ms=… start_ms=…
   picture_ms=… budget_ms=3000 within=…`. (d) **Give-backs at once:** S1 never picks up → at 2.5 s
   `move_failed` with RESUME on the emulator, and RESUME plays from its place; S1 picks up and never starts → at 6 s the
   same. (e) **Older builds refused at once:** Move to S2 → "…needs updating before a movie can be moved there."; S2
   beating a movie → the emulator's bar names it without SWITCH HERE and a press says S2 needs updating, S2 untouched.
   (f) **Two movies named**: S1 and S3 each beating → two rows in the bar; Switch here takes the newest (said, not
   chosen). (g) **Never the game's owner:** a game on the emulator, a movie moved to it → refused "playing a game";
   `cast-status` owner unchanged throughout. **The emulator cannot judge the 3 s or the place on a real picture**
   (queue DC's own word on its decoder): part two does.
   **Queue DG (inserted) — the movie moves of 12-06 that never ran, and DG's checks:**
   (b), (d), (e), (f) and (g) above, as written. **B398:** after every movie call of (a)-(g), the companion's access
   rows of `movie-*` are grepped for the movie's hash, its source id, its file's name and year: none (each row is the
   action and ` ms=N` only). **B400:** every `movie_move` row's `movie` is the 12-hex hash of its `vod_range` rows —
   including (a)'s Play on and (c)'s Switch here — never `unknown`. **B402:** (c)'s logcat stage line, and whether the
   pickup and the Switch here answer carried the file's place (the emulator opened it without a start call first:
   `start_ms` under 150); the emulator's 3 s is not the judgement. **B403:** with a movie target present, STOP stops
   at once with no question; **Move to <S1>** is its own control beside STOP, reached with the arrows; with S1 gone
   from the menu it is not shown. The movie a check starts is stopped by the check.
9. **B388 on the emulator:** every warm join's `switch join stall` with `decoder_may_give_way`; no fall-back sooner
   than 1.0 s after the join's last ask; a rebuilt decoder with no frame is "not yet" for 300 ms (no ask inside it).
   **Queue DG (inserted) — B392's 10-s cut** (6 above, never made on 12-06): made, with its rows. **B399:** in the
   3-minute movie of 6 (uncut), `read_gap` rows **0** and no `read_stalled` fallback ask (the player's buffer full is
   not trouble); in the 10-s cut, `read_gap` and a stall only while the player buffers. **B404:** the emulator in
   front with a movie playing and nobody touching it for 10 minutes (the screen allowed to sleep): one `device_health`
   beat a minute (10 ± 1), then the movie stopped by the check. **B401:** the task's own Move to (3's) and every move
   of 8: **the recovery index is never written or removed** (the file watcher on
   `data/games/retroarch/privyhub_recovery_save.json`, 0.1 s), and each move's kept save is the switch's own
   `<state>.switch` with `privyhub_switch_save.json`, dropped at its done or RESUME.
   **Queue DG (inserted) — the ordinary evening, like for like** (as 12-06's prompt 6): both passes, every line on and
   the four properties `0`, are read by **the same `PrivyHub-Watchdog` log line** (`debug.privyhub.main_watchdog` left
   unset in both: on), the over-100-ms holds a minute side by side; the beats' own counts are not compared across
   passes. The `SQLiteConnection … was leaked` line counted in both passes.
10. **The drop-in out**, unless the user's own words on the read line name lines to keep: moved to
    `~/privyhub_dropins_off/`, one restart while nobody plays, the count back. A line is kept only by those words and
    only with its own check met: DEVICE_HEALTH ← 5; MOVIE_REPORT ← 6; ROWS_MORE ← 7; MOVIE_MOVE ← 8 (a)-(g). B390 stays
    (not a line). The test pairing removed (`cmp` with the copy); the emulator off, its adb server stopped; the
    hashes again: the same.

## Part two — only at the user's "ready" (about forty minutes)
The three devices on builds from that commit; the drop-in of part one back in for this part (or the kept lines). **The
only gate: a game starts and shows a picture; a movie starts and plays — no percent, no bar.**
1. **A game: the phone → the tablet → the TV box → the phone**, Switch here each time, timed stage by stage from each
   device's `switch mark` lines and the hub's rows (told, join, first picture, resumed; press → resumed ≤ 3.0 s);
   **the user's word after each**. Then the hashes of 4 again: the recovery save unchanged.
2. **A movie: the phone → the tablet → the TV box → the phone**, first **Play on** the tablet from the phone's
   long-press, then **Move to** (the stop button) and **Switch here** (the menu's line) in turn. For each: the hub's
   `movie_move` rows (`movie_started`, `movie_picked`, `movie_done` with `picture_ms`), the device's `movie move
   stages` line, **the place** (the second device's start against the first's last beat: within 1 s, before rather
   than after) and **press → picture ≤ 3.0 s**; the user's word after each ("did it pick up where it was?").
3. **B390 on real devices** only if one of them is still on an older build (else said: shown in part one only).
4. **A 20-minute movie on the TV box** on PrivyHub's own connection, the Tailscale app on (the fallback):
   `logs/movie_sessions.jsonl` about 40 rows and a final; `logs/device_health.jsonl` about 20 beats from the TV box
   (`connection.in_use`, its changes with times); any fallback change (`fallback_tailscale_app` / `fallback_own`)
   with its time and why, and whether the picture stalled across it. **The TV box's `cpu.app_pct_one_core` from the
   beats: under 1% of one core is B391's own bar** — the JVM measure is not the TV box's. The user's word at the end.
   **Queue DG (inserted):** `conn_fallback` stays unset on the TV box for this part (B399: unset is off on the TV
   class), unless the user asks for the fallback check; then `debug.privyhub.conn_fallback=1` for it alone, and the
   20 minutes read for `read_stalled` asks with the player's buffer: none while it holds more than 3 s.
5. The drop-in out as in part one's 10 (unless kept by the user's words); the hashes the same.
