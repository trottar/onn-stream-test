---
memory_schema: 1
as_of: 2026-12-08
status: BUILT, not adopted, not installed, not committed — queue DO (session B), B431 and B432
---

# B431 / B432 — a nicer teardown; Load from a row (queue DO, 2026-12-08)

1. **B431 cause:** a row's End ended the session 1 ms after the call (20:25:02.140 → .141Z), and the TV box was told nothing. Its stream died, it posted a desync 1.17 s later ("Reconnecting"), and it stayed there 54 s, reading `cast-status` about once a second with no notice to close on.
2. **B431 built (hub + app, under PRIVYHUB_MOVIE_MOVE / `debug.privyhub.movie_move`):** the hub puts "Game ended from <name>" (and "Saved to slot N") on the playing device's own stream-screen read. It holds the stop until that device acknowledges, or 1.5 s. The screen closes on queue DD's close-on-notice (no reconnect path). The asker sees "Ended on <name>".
3. **B432 cause:** every backend's load refuses a running core; a row on another device has no pause step before it, unlike the card's own menu.
4. **B432 built (hub; app words):** a row's Load on a playing game is paused → the same load and check by picture → resumed. One answer, "Loaded slot N on <name>". The playing screen shows "Loaded slot N from <name>". A failed load is resumed, and the words say so.
5. **The hub needs a restart** for both items (`companion/` changed); no new line (both run under PRIVYHUB_MOVIE_MOVE, already on; 37 lines stay 37). One device build carries queues DI-DO.
6. **Tests:** hub 12 new (3 forced runs, 12/12), 8 of 8 mutations caught; JVM 6 new (3 forced runs, 6/6), whole JVM suite 863/0; old hub suites that load a changed file, once (below). Nothing is shown on a device.

## The states (B431)

| state | where | what happens | row |
|---|---|---|---|
| asked | hub | a row's End (`stop`, `row=1`) from a device that does not play the game; who asked (class, shown name), `saved=N` if the END box's Save came first | `remote_end` `asked` |
| told | hub → playing device | an `ended` notice ("Game ended from <name>" [". Saved to slot N"]) with a request id, set on the cast broker; the playing screen's next `cast-status?re=1` read carries it (every 1 s with the switch on; at once on a quiet picture, B365) | `remote_end` `told` (`after_ms`) |
| acknowledged | playing device → hub | the screen sets its closing flag (desync and link recovery off, B375), starts its close (B378, no transition), then posts `cast-status?re=1&ack=<request>`; the hub's hold wakes | `remote_end` `acknowledged` (`after_ms`) |
| timed out | hub | no ack in 1.5 s (`told: told` or `not_read`); or an older build that never said `re=1` (`told: older_build`, no notice, no wait — ended as today) | `remote_end` `timed_out` |
| ended | hub | the plugin's ordinary stop: owner cleared, recovery `session_ended()` before the emulator's stop, the stream's end; no hold, no recovery save, nothing paused | `remote_end` `ended` |
| shown | asker; playing device | asker: `ended_text` "Ended on <name>" [". Saved to slot N"] in place of "Game ended"; playing device: the notice's words as its close's toast, then its menu (B383 hands the notice to the menu's first frame) | — (device only) |

**Why this channel:** the stream screen's `cast-status` read is the only channel the app reads while it plays that already closes the screen without a reconnect (queues DB-DE). The heartbeat's answer is not read by the app. The stream has no end word of its own. The poll queue DI keeps running is the menu's, not the stream screen's. It is the quickest sure one: told within one read (≤ 1 s), the ack one round trip after. The 12-08 journal shows the TV box reading it about once a second even while stuck.

## B431 — evidence, cause, built, not shown

**Evidence (recovery log, journal; Z on 12-08):**
- 20:25:02.140 `row_menu_call` `stop`, handheld → TV;
- 20:25:02.141 `session_ended`;
- 20:25:03.312 the TV box's `native-stream-desync` (its link-recovery entry: "Reconnecting");
- 20:25:03.472 the stop answered (1,332 ms);
- 20:25:01-20:26:00: 56 `cast-status` reads, 27 heartbeats;
- 20:25:56.9 the TV box's report and `native-stream-stop` (the screen closed, 54.8 s after the end);
- 20:25:55.9 its `target_on` (back on its menu).

No hold, recovery save or ended-after-link-loss row was written for this end: the plugin's stop already ends the hub's side cleanly. The lost link was only the screen's. Read again at 20:56Z, more than 30 minutes after the end: no `ended_after_link_loss` row; only 6 `cast` rows since 20:26.

**Cause:** `switch.row_menu_call` (queue DM) let the row's `stop` through to the plugin's stop, which ends the game and the stream at once. Nothing put a notice for the playing device: `cast.on_stopped` only clears the owner. So the playing screen saw only its picture stop and did what it does for a lost link.

**Built:**
- `companion/remote_end.py` (new): the states above; `HOLD_S` 1.5; a device counts as this build for 10 s after its `re=1` read.
- `companion/switch.py`:
  - builds it only under the line;
  - notes `re=1` / `ack=` on `cast-status`;
  - holds a row's `stop` after the inflight gate passes it, on both paths;
  - `remote_end_words` for the plugin.
- `companion/plugins/games.py`: the stop adds `ended_text` (none without the line).
- App:
  - `streaming/RemoteEnd.kt` (new);
  - `streaming/NativeStreamActivity.kt`: the read with `re=1`; on an `ended` notice the close first, then the ack (the handheld's screen extends this one);
  - `MainActivity.kt`: the END box's Save passes its slot to the End (`&saved=N`, appended after queue DM's unchanged line); "Ended on <name>" shown.

**Behind what:** the hub's part is under PRIVYHUB_MOVIE_MOVE (the Switch's `row_menu`). Absent line: `remote_end` is never built, no `ended_text` key, and `re=1` / `ack=` are ignored. The app's part is under `debug.privyhub.movie_move` (`MovieMove.fromSystem()`). Off: the read has no `re=1`, nothing is acknowledged, and the words are as before.

**A movie's Stop and Restart from a row** (read, not changed): the holder is told on its beat and runs its own STOP (`stopPlaybackAndRemoteSource`) or RESTART (`restartCurrentVod`). The hub does not cut the movie's file. So no reconnect or error path is entered: the movie player's "reconnecting…" (B35) runs only on an IO error. Not shown on a device.

**A device already on "Reconnecting" when a clean end arrives:** the stream watch keeps reading during the link recovery (it runs while the screen is not finishing). The notice closes it at once, through the same path. If its link is really down, the read fails, the hub's 1.5 s passes, and it is ended as today.

**Not shown (only the devices can show):**
- the TV box closing to its menu with "Game ended from <name>", with no "Reconnecting" frame;
- the ack's real time (expected ≤ 1 s + one round trip);
- the asker's "Ended on <name>";
- the pads released by the close as at an ordinary END;
- the rows and an open row's menu gone on every device within one poll. The hub's owner is cleared at the stop, so the next poll has no game; queue DM's `stillThere` closes an open menu. This is tested on the hub only.

## B432 — evidence, cause, built, not shown

**Evidence:**
- 20:24:19.519 and 20:24:27.093, `row_menu_call` `load-state`: `state_reply` `ok` false, "Load State requires the game to be paused" (answered in 1 ms; nothing was sent to the game);
- 20:24:30.968 the TV box's own menu (its bye; the game held at 20:24:31);
- 20:24:34.6 the third call loaded (`paused` true, verification `picture`, 1,453 ms);
- 20:24:55.1 a row's Save on the playing game: ok, `paused` false (the save has no pause check).

**Cause:** `emulator_manager` refuses a load while `_paused` is false, on every backend (RetroArch, PCSX2's PINE, Dolphin). The rule protects two things:
- the load's check by picture (the manager compares the picture before and after on a still core);
- the pads (a paused core reads no input, so nothing pressed lands half-way through a load).

The card's LOAD always follows its own menu's pause; a row on another device had no such step.

**Built:**
- `companion/row_load.py` (new):
  - pause (the manager's own `pause()`, as the menu's);
  - the same `load_state` and `disc_after_load`, with the same `state_reply` row;
  - resume;
  - a failed load is resumed, and answered `ok` false with "Couldn't load slot N on <name>. The game goes on as it was." (not a raise, so the app shows the words; a failed resume is said in `resumed` false and the row).
- `companion/plugins/games.py`:
  - `_row_load_holder`: only `row=1`, under the line, from a device that does not own the game, the game not paused;
  - `_row_load_playing`, which also puts a `said` notice "Loaded slot N from <name>" for the playing device. A game already paused (its own menu up) takes today's load, unchanged.
- App:
  - the playing screen's read shows a `said` notice once (a toast) and closes nothing;
  - the asker shows the hub's "Loaded slot N on <name>" when the answer says `resumed`.

**What the rule protects, kept:** the check runs on a paused core, as before. The pause is the manager's own. While the hub holds the core paused, no input reaches it.

**Not shown:**
- the load's picture check on a stream that keeps running through the pause (the capture is the hub's, so it should be as on the card; not seen);
- a load and resume on the real PCSX2 / RetroArch / Dolphin;
- the TV box's toast;
- whether a person holding a button across the resume sees it land.

**The tablet's 10-second tap (20:24, `tap_worst_ms` 10,049):**
- `MenuCounters.Timed` measures from queued to done on the one presses' thread.
- No call reached the hub slower than 3,984 ms in that minute. The slowest was the launch at 20:23:46.
- The app's connect time-out is 5 s (`CONTROL_CONNECT_TIMEOUT_MS`). So 10,049 ms reads as two 5-s connect time-outs: a press that never reached the hub, or one queued behind another. The same minute's one failed poll (on its own lane) agrees: no path to the hub for a few seconds.
- Which request it was cannot be read from the hub, since it never arrived. Not fixed: the cause is not in this queue's code.

## The files

- `companion/remote_end.py` (new)
- `companion/row_load.py` (new)
- `companion/switch.py`
- `companion/plugins/games.py`
- `PrivyHub/app/src/main/java/streaming/RemoteEnd.kt` (new)
- `PrivyHub/app/src/main/java/streaming/NativeStreamActivity.kt`
- `PrivyHub/app/src/main/java/MainActivity.kt`
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt` (the property's note)
- `PrivyHub/app/src/test/java/streaming/B431RemoteEndTest.kt` (new)
- `tests/b431_do/test_b431_b432.py` (new)
- `docs/memory/evidence/B431_REMOTE_END_TEARDOWN_2026-12-08.md` (this)
- `docs/memory/handoffs/QUEUE_2026-12-08DO.md`
- `docs/KNOWN_ISSUES.md` (one inserted line)
- `logs/b431_git_status.txt`
- `docs/memory/handoffs/SESSION_B_STATUS.txt` (one appended line)
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-08DO.md`

## What the device builds must contain, and what the hub needs

- **One build for all three devices** (TV box, phone, tablet) carrying queues DI to DO together:
  - DI-DN's app work, as committed;
  - B431's read with `re=1` and its ack;
  - the END box's `saved=N`;
  - the asker's words;
  - B432's `said` toast and the asker's "Loaded … on …".
- A TV box on an older build is ended as today (never told). A handheld on an older build that asks still gets the hub's End; it shows "Game ended".
- **The hub: yes, a restart** of the companion is needed for B431 and B432 (`companion/remote_end.py`, `row_load.py`, `switch.py`, `plugins/games.py`). **No new line:** both run under PRIVYHUB_MOVIE_MOVE, already among the 37.
- Order: the hub can restart before or after the builds. With the hub first and old builds, nothing is told: no device says `re=1`, so today's End is kept, and a row's Load works at once. With the builds first and the old hub, the read's `re=1` is ignored and nothing changes.

## Tests

- **New hub tests:** `tests/b431_do`, 12 tests, three forced runs (no bytecode), 12/12 each.
  - B431:
    - told → acknowledged → ended, with no stop before the ack;
    - the time-out (0.3 s in the test) ends anyway;
    - save-then-end words to both;
    - an older build gets no notice and no wait;
    - nothing held, saved or paused after; owner cleared; stream down;
    - the owner's own End, and the line absent, as before;
    - an ack for another request does nothing.
  - B432:
    - pause → load → resume, with the words and the `said` notice;
    - a failed load is resumed and says so;
    - a paused game is unchanged;
    - without the row, the line, or from the owner: unchanged.
  - The playing device's reads run on a real second thread.
- **New JVM tests:** `B431RemoteEndTest`, 6 tests, three forced runs, 6/6 each:
  - the read and the ack's paths;
  - the screen's steps (ended → close and ack; off → close only; moved → close; closing → nothing; old → nothing; closing turns the desync check off);
  - a `said` notice is shown and closes nothing;
  - `saved=N` only on a row's call;
  - the words;
  - the source's order (close before ack; the flag set before the toast).
- **The whole JVM suite once:** 863 tests, 0 failures. The first whole run failed one old test: B429's source check for the End's exact call text, which my first edit had wrapped. I put B429's line back exactly and appended the slot after it. B429's test was not edited. The new tests were then re-run three times, and the whole suite once, 863/0.
- **Old hub suites that load a changed file** (`switch.py` or the games plugin, by a search of `tests/`): 78 suites, once each (8 one at a time, then 70 four at a time).
  - 74 OK as run.
  - Two only printed after their result; run again alone: `b397_dg` 34/34 OK, `stall_resume_speed` 7/7 OK.
  - `b178_score_kind` (a 6-12-minute scenario through the real service on loopback) hit my 300-s time-out twice. Run again alone with 20 minutes: 23/23 OK in 743 s.
  - **`client_contract`: 1 failure from before this queue.** `calls.json` lacks `/plugins/games/movie-remote`, which queue DM's `RowMenu.kt` calls (last changed in `1f50d53a`). This queue changed neither file, and its new calls use the already listed `cast-status`. Not fixed here.
- **Hub mutations** (on a scratch copy of `companion/` and the five rig folders, never the tree; each anchor matched exactly once): 8 of 8 caught:
  - M1 no pause;
  - M2 no resume;
  - M3 a failed load not resumed;
  - M4 the stop not held;
  - M5 the device not told;
  - M6 any ack accepted;
  - M7 the switch's hold removed;
  - M8 the plugin's Load routing removed.

## Redact check

- No address, MAC, SSID, endpoint, serial, pad id, title, movie name, game id, path to a game, key, token, device id or sign-in link in the new files or the added lines.
- Devices are named by class. The shown names in the words are the hub's shown names, and the tests use made-up ones ("Phone", "Tablet", "Living room").
- Searched: the added lines and new files for dotted quads, MAC forms, long hex, `game_`, `/home/`, `token`, `http`; see the done file.
