1. B397: `tools/proof_guard.py` ends a proof by itself (runner silent 10 min, limit passed, or the runner's own `stop-now`) in the queue's order, and restarts the companion once, never while a real device plays or watches. A tool; no hub behaviour.
2. B398 (MOVIE_MOVE + movie_move): a movie call's source, hash and place travel in a form body. Every movie call's access row was grepped: it carries the action only.
3. B399 (movie_report + conn_fallback): a read counts as stalled, and `read_gap` is written, only while the player buffers or holds under 3 s. **`conn_fallback` is now off by default on the TV class** (unset = off there; `1` = on).
4. B400 (MOVIE_MOVE + movie_move): every `movie_move` row names its movie by the range rows' 12-hex hash. A long-press Play on sends it, and the hub works it out from its own catalog when a device sends none.
5. B401 (SAVE_ASIDE): a move's kept save goes in the switch's own place. Neither a move nor a switch writes or removes the recovery index, shown byte for byte, done and given back.
6. B402 (MOVIE_MOVE + movie_move): Switch here and a pickup hand over the file's place, so the device opens it at once. The proof's 465-ms start call is no longer waited for. The rest of the 3.15 s is the player's own reads (head, tail, tail again, the place); a budget is written down. **Only devices show the time.**
7. B403 (movie_move): STOP stops at once. **Move to <name>** is its own button beside STOP while a movie plays and a target exists.
8. B404 (device_health + the new `debug.privyhub.main_watchdog`): the beat keeps its minute and reads the hub's word at most every 10 min. The menu's watchdog and its `PrivyHub-Watchdog` line run whatever `device_health` says. The SQLite leak line is not from queue DF.
9. B405: `tools/hub_selfheal.py` with its unit and timer, **written and tested, not installed**: link bounce at 3 min, network restart at 5, one clean restart at 10 if nobody is playing (with guards). On 12-06 it would have restarted the hub at about 21:10Z instead of 23:08Z. The card's settings and three pastes are below.
10. B406: the proof task amended (insertions only, "Queue DG (inserted)"; not run). Tests: new 20+14+18 hub ×3 OK, 4+14 JVM ×3 OK; whole JVM 740/740; 78 old hub suites OK; mutations 53/53 caught; nothing adopted, installed or committed; the live hub unchanged (27 lines).

---
memory_schema: 1
as_of: 2026-12-06
status: EVIDENCE — queue DG (B397-B406), session B, read line 23:53:02Z (12-06). Built and tested on the hub and in JVM tests only. Nothing adopted, installed or committed; no device APK built; the emulator not started; no adb; no sudo; the live hub unchanged (27 lines, no restart, no unit touched).
---

# B397-B406 — a proof that stops itself, the proof's fixes, a hub that heals itself

Ran on the committed tree, HEAD `02a08b70` ("Hub cut off during the move-anything proof: …"); `git status --short` held
only `_cowork_prompt_b.txt`. Units: only `privyhub-companion` and `privyhub-diag` active, with the session-review timer
waiting. The companion's lines: **27**, read from its running process. None of them is one of the four switch lines
(INFLIGHT, SAVE_ASIDE, ONE_CALL, WARM) or one of queue DF's four. Nobody playing (`/status` active_source none, no game
or movie process). The other chat's app commits since `ac6df7cd` were read; none was undone.

Work split: the main session did B398, B400, B401, B402 and B406, the merge, the suites and this record. Three helper
agents did B397, B405, and the app's B399/B403/B404, each on its own files. Their sections are kept in
`~/b397_scratch/sections/`.

## B397 — a proof stops itself (`tools/proof_guard.py`; a tool, no hub behaviour)

- **Built:** run as the user, no sudo.
  - **Runner's side:**
    - `start` (before the proof's restart): reads and prints the last run's rows first, refuses (exit 2) if a fired
      teardown did not finish, and notes the companion's `PRIVYHUB_*` names as "before".
    - `register`: the emulator (pid, its own adb port and serial); scripted devices, sinks, listeners and watchers by pid
      with their start times; the proof's device names.
    - `beat` touches the heartbeat. It exits 3 if the guard is not running.
    - `wait --seconds N` is a long wait that beats every 30 s.
    - `end`: the proof's own end ran; the guard changes nothing.
    - `stop-now` (added for B406): the guard fires at its next tick.
  - **Guard's side:** `watch` ticks every 30 s. It fires on a heartbeat older than 10 minutes, a passed limit, or
    `stop-now`. Each step runs once, in this order:
    1. the proof's game is ended the ordinary way (only if its owner is a proof name);
    2. the emulator's movie gets its stop key;
    3. `adb emu kill`, then its process;
    4. its adb server is ended;
    5. every registered process is ended (a pid whose start time changed is never signalled);
    6. `paired_devices.json` is written back from the copy and read back equal;
    7. the drop-in is moved to `~/privyhub_dropins_off/<name>.<time>`;
    8. `daemon-reload`;
    9. **one** companion restart, only when no real device plays a game or watches a movie. Until then it looks again
       every minute. An unreadable games status counts as busy.
    10. the lines are read back: count, and whether the names are the same.
  - Every step is a row with its UTC time in `guard_actions.jsonl`. A guard killed and started again skips done steps;
    a restart once begun is never begun again. The rows name no address, serial, port, pid, title or device name
    (tested).
- **What it cannot stop:**
  - a hub that hangs or loses power;
  - a guard killed and not started again (`beat` tells a live runner; nothing tells a dead one);
  - anything not registered;
  - a real device's game or movie (by design: a real device that plays for hours delays the restart for hours);
  - a companion that stops answering (an unreadable status counts as busy, so it never restarts it);
  - a real device watching through the companion but not through the movie server's log.
- **Not shown:** never run against a live proof. One CLI smoke run in a scratch folder only read the hub (the
  companion's environment names, one games status, the movie log's tail) and answered "ended".

## B398 — a movie's id never in a URL (hub and app; under PRIVYHUB_MOVIE_MOVE and `debug.privyhub.movie_move`)

- **Built:**
  - **App:** `MovieMove.beatCall` / `moveCall` / `startedCall` return a path that names the action only, plus a form
    body. `httpPost` takes an optional form body; null means no body, byte for byte as before.
  - **Hub:** `privyhub_service.py` reads a form body only for the games plugin's movie actions, and only while
    `_movie_moves` exists (MOVIE_MOVE on). It uses `movie_move.query_with_body`: at most 4 KiB, the body's fields placed
    in front of the URL's. Absent: no body read, today's code path.
- **Shown:** a real HTTP server on loopback answers all eight movie calls (beat, targets, move, started, beat, switch,
  started, ended) through the real games plugin. Every access row is `"POST /plugins/games/movie-<action> HTTP/1.1"
  200 -`. A grep of the rows for the source id, the hash, the path, the name's words and the year found none.
- **Not shown:**
  - the live companion's own access row on a device (the test serves through the same reader, not the companion
    process);
  - **an app of queue DF's build** still sends the fields in the URL. The hub still reads them, but its access rows
    carry them. Only the emulator's test build ever had DF's app.

## B399 — a full buffer is not trouble (app; under movie_report and conn_fallback)

- **Built:**
  - `MovieReport.waitingForData(buffering, bufferedAheadMs)`: waiting means buffering, or ready with under 3 s ahead.
    It is fed from the player's state changes and once a second from `totalBufferedDuration`.
  - `readStalled` (B395's trouble) is true only while waiting. `read_gap` is written only if the player waited since
    the last byte. A start counts as waiting until the player says otherwise.
  - Tests use the proof's 15-36 s gaps with 15-30 s buffered.
- **The TV class decision: off by default.** `ConnFallback.onFor(value, class)`:
  - `0`: off everywhere;
  - `1`: on;
  - unset: off on the TV class, on elsewhere (as queue DF).
  - Why: the TV box has the Tailscale app, so any false probe answers and moves a healthy movie.
- **Not shown:** what `totalBufferedDuration` reads on a device; whether 3 s is right; that healthy play no longer
  probes. Only the emulator or the TV box shows these.

## B400 — a movie's rows name it (app and hub; under PRIVYHUB_MOVIE_MOVE)

- **Built:**
  - **App:** a long-press Play on sends `MovieMove.playOnHash(type, path)`, the range rows' hash of the catalog path
    (the same as `MovieReport.movieHash` gives once it plays).
  - **Hub:** `movie_move.movie_hash` accepts only 12 lowercase hex characters. When a device sends none, the hub uses
    `movie_hash_of_source`, which is `vod_log.opaque_id` of the catalog source's `playback.path`, read under
    MOVIE_MOVE only. Anything else is "unknown". A switch inherits the hash from the holder's beat.
- **Shown:** a Play on with no hash, and a switch from a beat with no hash, give rows that all carry the hash. A lookup
  that answers a name gives "unknown", never the name. With no lookup, a sent hash is kept.
- **Not shown:** the live catalog's ids (tested on a made-up catalog).

## B401 — a move's kept save in the switch's own place (hub; under PRIVYHUB_SWITCH_SAVE_ASIDE)

- **Built:**
  - `switch.before_post` handles `cast-move` when SAVE_ASIDE is on and the plugin hands in
    `pause_keep_aside_and_stop` (the new `GamesPlugin._cast_pause_keep_aside_and_stop`: pause, `save_switch_state`,
    stream down).
  - The move's id is added to `aside_ids`, so its done, a RESUME after a give-back, and Don't Save (INFLIGHT) all
    discard from the switch's own place.
  - Without SAVE_ASIDE: today's recovery save. INFLIGHT alone: also today's.
- **Shown:**
  - **Routing** (B346's rig): done, given back with RESUME, and Don't Save after a failed move. The recovery save is
    never written or discarded, and the user's recovery save stays.
  - **Files** (the real EmulatorManager): the plugin's own move keep, then the discard the done or the RESUME chooses.
    The user's recovery file, its picture and the recovery index are byte for byte the same before, between and after,
    for another game's save (done) and this game's own (given back). With no recovery save, none is ever written.
  - Queue DF's test that pinned "a move under ASIDE keeps today's recovery save" now pins the opposite, because the
    requirement changed.
- **Not shown:**
  - on the live hub;
  - **a move's kept save is not offered at a next start.** The recovery index was what offered it. A failed move
    whose game then ends loses that offer under SAVE_ASIDE, as a switch's already does (B389).

## B402 — a movie's Switch here inside three seconds (app and hub; under PRIVYHUB_MOVIE_MOVE)

**Where the 3,154 ms went** (the proof's Switch here; the press at 20:49:51.970Z, from `logs/vod_range.jsonl` and the
app's stage line):

| stage | from the press | what |
|---|---|---|
| told | 20 ms | the hub's answer |
| start | 485 ms | the app's `POST /sources/<id>/start`, waited for, then the player given the URL |
| head read | 487-704 ms | 217 ms, the file's head |
| tail read | 722-1,345 ms | 623 ms, the file's last 8.3 MB (its index) |
| pause | 1,345-2,022 ms | 677 ms, the player parsing before its next read |
| tail again | 2,022-2,336 ms | 314 ms, 760 bytes earlier than the first tail read |
| the place and the picture | 2,336-3,154 ms | about 820 ms, the read at 27 s in and the first frame |

The ordinary start at 0 (19:55:55Z) made the same four reads: head 154 ms, tail 574 ms, pause 581 ms, tail again
246 ms, then a read from byte 48. Its picture came at 1.94 s. A start at the place costs the read there; the rest is the
same.

- **Built (what can be taken out on our side):**
  - The hub's Switch here answer, and a pickup's `movie_pickup`, carry `playback: {type: vod, port, path}` from the
    catalog (`movie_playback_of_source`; answers only, never a row).
  - The app opens a movie file at once at its place from that, or from the menu's catalog node. It sends
    `/sources/<id>/start` beside it, not waited for. For a movie file that call only names the active source.
  - Expected saving: about 465 ms of the proof's 3,154.
  - Otherwise today's order.
  - "Do not wait for the first device's stop": already so. The hub answers the press at once, and the holder is told at
    its next beat.
- **Not built:** the player's own head / tail / tail-again reads. They are the player's Matroska reader finding the
  file's index. Skipping them would make the file unseekable. The hub's range server could keep a file's head and tail
  in memory, but its reads were not the slow part (8 MB in about 600 ms on loopback).
- **The budget** (`MovieMove.SWITCH_BUDGET_MS`, 3,000 ms in all): told 100, start 150, the player's head and tail reads
  and parse 1,700, the place and the picture 1,050.
- **Not shown: only devices show the time.** On the proof's emulator figures the change would land near 2.7 s. That
  is an estimate, not a measure.

## B403 — Stop is one press (app; under movie_move)

- **Built:**
  - STOP calls today's stop at once. The DF dialog "Stop / Move to… / Cancel" is gone.
  - **Move to <name>** (or "Move to…" for several targets) is a separate button made beside STOP in the top bar,
    reached with the remote's left and right arrows.
  - The button shows only while a movie plays here, movies are offered, and a target exists. Targets are read every
    10 s while a movie plays; that is one small hub call.
  - It hides at the movie's end, with the focus back on STOP.
  - The rule is `MovieStopControls.kt`.
- **Not shown:**
  - the button's look and D-pad focus on a device;
  - the phone's compact top bar (`HandheldMenuFit` does not list the new button).

## B404 — the beat while unattended, and a like-for-like menu measure (app; under device_health and `debug.privyhub.main_watchdog`)

- **Why the beats were 14-35 minutes apart** (read, not shown on a device):
  - The beat read the hub's `/status` before each beat (3-s time-out) and sent nothing if that failed.
  - After the cut-off, the previous boot's journal shows 8-9 of every ~110 `/status` answers per 10 minutes taking
    9.2-10.0 s (none over 276 ms before).
  - The movie report, which reads `/status` once, kept its 30 s. The screen asleep is ruled out: the movie played on.
  - The emulator's own `/status` rows are not in that journal, so its share is not shown.
- **Built:**
  - The hub's word is read at most every 10 minutes. A failed read keeps the last word and is tried again the next
    minute.
  - The beat is fixed-rate, and kept while a movie plays.
  - `debug.privyhub.main_watchdog` (on unless `0`; in `BuildIdentity.DEBUG_PROPERTIES`): the main-thread watchdog and
    one `PrivyHub-Watchdog: main thread held over_100_ms=… over_700_ms=… over_3000_ms=… worst_ms=… pings=…` line a
    minute while in front. It runs whatever `device_health` says; `device_health=0` stops only the gathering and the
    sending.
  - With the defaults, the app now writes one more log line a minute, and the beat no longer reads `/status` every
    minute.
- **The leak line** (`SQLiteConnection … privyhub_tv.db was leaked`): **not new with queue DF.**
  - `MainActivity.onCreate` makes a `TvRepository` (an `SQLiteOpenHelper`) per activity and never closes it.
  - When an old activity is collected, Android logs the line.
  - Those files were last changed 09-18 and 10-16; DF touched no database code.
  - Not fixed.
- **Not shown:** the minute on a device while `/status` is slow; the watchdog line on a device; the Android wiring
  (install split, lifecycle, ping), which no JVM test can hold.

## B405 — the hub heals itself (`tools/hub_selfheal.py`, `tools/systemd/hub-selfheal.service`, `.timer`; NOT installed)

- **Built:**
  - Runs once a minute as root, from its own root-owned copy `/usr/local/sbin/hub_selfheal.py`. It is **a dry run
    unless a drop-in sets `HUB_SELFHEAL_ACT=1`**.
  - **Signs:**
    - a name lookup (`getent ahosts`, 5 s);
    - the overlay's relay (`tailscale status --json`: Running, `Self.Online`, no relay or connectivity warning);
    - the router (the gateway from `/proc/net/route`, one ping). The router is in the rows only and never decides.
  - **Verdict:** both outside signs failing = lost. One failing = "doubtful", which neither starts nor stops the clock
    (12-06's relay flapped 44 times an hour).
  - **The ladder:**
    - lost 3 min: `ip link set eno1 down` / `up`;
    - +2 min: NetworkManager restarted (found read-only to manage eno1);
    - 10 min in all: one `systemctl reboot`, only if no game is active or paused and no other device holds a connection
      to the movie server's port 8000 (loopback not counted). An unreadable games status while 8765 is open counts as
      busy. Never more than one restart in 6 h; nothing at all between 03:45Z and 05:30Z; no restart within 30 min of
      16:37Z.
  - Its state is saved (`/var/lib/hub-selfheal`) before the reboot is asked for.
  - Rows go to `logs/hub_selfheal.jsonl` only on a change or an action. Each has the UTC time, plain words and the
    signs as yes/no/unknown, and no address.
- **The three pastes** (the user's own; each needs root):
  - Install, dry run:
    `sudo install -o root -g root -m 755 /home/privyhub/Projects/onn-stream-test/tools/hub_selfheal.py /usr/local/sbin/hub_selfheal.py && sudo install -o root -g root -m 644 /home/privyhub/Projects/onn-stream-test/tools/systemd/hub-selfheal.service /home/privyhub/Projects/onn-stream-test/tools/systemd/hub-selfheal.timer /etc/systemd/system/ && sudo systemctl daemon-reload && sudo systemctl enable --now hub-selfheal.timer`
  - Make it act:
    `sudo mkdir -p /etc/systemd/system/hub-selfheal.service.d && printf '[Service]\nEnvironment=HUB_SELFHEAL_ACT=1\n' | sudo tee /etc/systemd/system/hub-selfheal.service.d/act.conf >/dev/null && sudo systemctl daemon-reload`
    (back to a dry run: `sudo rm /etc/systemd/system/hub-selfheal.service.d/act.conf && sudo systemctl daemon-reload`)
  - Remove it:
    `sudo systemctl disable --now hub-selfheal.timer && sudo rm -rf /etc/systemd/system/hub-selfheal.service /etc/systemd/system/hub-selfheal.timer /etc/systemd/system/hub-selfheal.service.d /var/lib/hub-selfheal /usr/local/sbin/hub_selfheal.py && sudo systemctl daemon-reload`
  - A later change to the script takes effect only when the first paste's `install` of it is run again.
- **What it would have done on 12-06** (the real code replayed in dry run on a fake hub). The sign times are assumed
  from `HUB_DOWN_2026-12-06.md`: lookups fail from 20:50Z; the relay is down from 20:59:45Z, 2 minutes in 3; the router
  answers; nobody busy (the emulator's movie came over loopback).

  | UTC | Eastern | it would have |
  |---|---|---|
  | 20:37-20:49 | 15:37-15:49 | nothing: lookups still answered |
  | 20:50 | 15:50 | written "doubtful": the relay still answered; not counted |
  | 21:00 | 16:00 | written "outside lost"; the clock starts |
  | 21:03 | 16:03 | taken the link down and up |
  | 21:05 | 16:05 | restarted NetworkManager |
  | 21:10 | 16:10 | restarted the hub once: nobody playing; not in either window |
  | after | | if not cured: link at +3, NetworkManager at +5, then a hold row (no second restart before 03:10Z, which is in the nightly window anyway) |

  About two hours sooner than the hand restart at 23:08Z, and the emulator's unattended movie would have ended with it.
- **The network card (r8169, eno1), read without sudo at about 00:00Z 12-07:**

  | setting | reads now | read without sudo | the one paste (persistent) | risk | undo |
  |---|---|---|---|---|---|
  | Energy-efficient ethernet | enabled, inactive | yes, `ethtool --show-eee eno1` | `printf '#!/bin/sh\n[ "$1" = eno1 ] && [ "$2" = up ] && /usr/sbin/ethtool --set-eee eno1 eee off\nexit 0\n' \| sudo tee /etc/NetworkManager/dispatcher.d/50-eno1-eee-off >/dev/null && sudo chmod 755 /etc/NetworkManager/dispatcher.d/50-eno1-eee-off && sudo /usr/sbin/ethtool --set-eee eno1 eee off` | a second's renegotiation drop (not during a game); being inactive, it may change nothing | `sudo rm /etc/NetworkManager/dispatcher.d/50-eno1-eee-off && sudo /usr/sbin/ethtool --set-eee eno1 eee on` |
  | Flow control | autoneg on, RX on, TX on | yes, `ethtool -a eno1` | `printf '#!/bin/sh\n[ "$1" = eno1 ] && [ "$2" = up ] && /usr/sbin/ethtool -A eno1 autoneg off rx off tx off\nexit 0\n' \| sudo tee /etc/NetworkManager/dispatcher.d/51-eno1-pause-off >/dev/null && sudo chmod 755 /etc/NetworkManager/dispatcher.d/51-eno1-pause-off && sudo /usr/sbin/ethtool -A eno1 autoneg off rx off tx off` | under a burst the router drops instead of pausing (TCP retries; a stream may lose a packet); a renegotiation drop | `sudo rm /etc/NetworkManager/dispatcher.d/51-eno1-pause-off && sudo /usr/sbin/ethtool -A eno1 autoneg on rx on tx on` |
  | Link power saving (ASPM) | kernel policy `default`; **the BIOS owns it** (12-06: "OS doesn't have ASPM control") | the policy yes; the link's own state needs sudo (`lspci -vv`) | **none safe from the OS**: turn PCIe ASPM off in the BIOS setup. `pcie_aspm=force` would fight the BIOS, so not advised | slightly more idle power | the BIOS setting back |
  | Card runtime power | `on` (never suspended) | yes | none needed | — | — |
  | Offloads (TSO/GSO/SG) | already off | yes, `ethtool -k eno1` | none needed | — | — |
  | Counters this boot | tx errors 0, rx errors 68 | yes, `ethtool -S eno1` | — | — | — |

  Order if hardened by hand: the BIOS ASPM setting first, then flow control. Change one at a time, days apart.
- **Not shown:**
  - that a link bounce, a network restart or a restart cures this card;
  - the real signs during a real cut-off (the replay's times are assumed);
  - that each probe finishes inside the unit's 50 s on a cut-off hub;
  - that a TV's movie always holds a connection to port 8000.
  - As written, the gentle steps are not held for a busy device: a local game would see a few seconds' cut at 3 and
    5 minutes.

## B406 — the proof's task (`handoffs/MOVE_ANYTHING_PROOF_TASK.md`, insertions only, "Queue DG (inserted)"; not run)

Inserted:
- **Before anything:**
  - the outside first: the relay (`tailscale status --json`) and a time server (`timedatectl show-timesync`) must both
    answer, both read without sudo; either unanswered for over 5 minutes → `proof_guard.py stop-now`;
  - the guard started before the restart, every item registered, a `beat` at every step, `wait` for long waits, `end`
    at the end;
  - no movie left playing unattended;
  - `tests/b397_dg` and the new JVM tests in the before-checks.
- **In part one:**
  - 8's (b), (d), (e), (f), (g);
  - B398's grep of every movie access row;
  - B400's hash on every row;
  - B402's stage line and the file's place;
  - B403's STOP and Move to button;
  - B392's 10-s cut;
  - B399's zero `read_gap` in healthy play;
  - B404's ten unattended beats;
  - B401: a move never touches the recovery index (the file watcher);
  - the ordinary evening read by the same `PrivyHub-Watchdog` line in both passes.
- **In part two:** `conn_fallback` stays unset on the TV box unless the user asks for its check.

## Tests and mutations

**New tests, three forced runs each:**
- `tests/b397_dg/test_b398_b401.py`: 20 OK ×3.
- `tests/b397_dg/test_proof_guard.py`: 14 OK ×3 (13 by the helper, plus `stop-now`).
- `tests/b405_dg/test_hub_selfheal.py`: 18 OK ×3.
- JVM (`--rerun`): `B398B402MovieTest` 4 and `B399B403B404Test` 14, 0 failures ×3.

**The whole JVM suite, once:** 740 tests, 0 failures (`:app:testDebugUnitTest --rerun`).

**Old suites:**
- `tests/b388_df` (38): OK, with the one assertion B401 changed.
- `B391B395DiagMoveTest` (20, its path test now pins the calls' bodies) and `B238BuildIdentityTest` (7): OK.
- The hub suites that cover a changed hub file, once: see "the old suites" below.

**Mutations: 53 of 53 caught.** Each mutant was written in place, the tests run with no bytecode (`-B`, a fresh
`PYTHONPYCACHEPREFIX`), and the original written back. Hashes were equal afterwards and the file times bumped.
- **Hub items, 15/15:**
  - B398: body ignored; size unchecked; hook on other actions; hook without the movie line.
  - B400: lookup skipped; any 12 chars taken; the lookup gives the path; the move row keeps the sent value.
  - B401: move not aside; aside without SAVE_ASIDE; move id not marked; the plugin keeps the recovery save.
  - B402: switch answer without the place; a non-file handed; pickup without the place.
- **The self-stop, 12/12:** the helper's 10 (the real-device check dropped, the 10-min threshold, the pairing restore,
  a restart remembered, pid reuse, the normal end, only the proof's game, done steps skipped, the limit, the drop-in),
  and `stop-now` ignored, and `stop-now` left over at a new start.
- **The self-heal, 16/16:** the 6-h cap, the nightly window, the catch-up window, a busy device ignored, an unreadable
  status as not busy, movies not counted, 3 → 2 min, settle 2 → 1, 10 → 9 min, dry run forced to act (two ways), back
  not clearing, doubtful as up, reboot before the state is saved, a hold row every minute, a new boot not restarting
  the ladder.
- **App items, 10/10** (by the helper): B399 ×4, B403 ×2, B404 ×4.
- Not mutated: the Android wiring of B403/B404/B399, and the app halves of B398/B400/B402. JVM tests cover their pure
  rules; no JVM test can hold the views.

## The old suites

- **The covering set:** the 77 suite folders under `tests/` that import or read `movie_move`, `switch`, the games
  plugin or `privyhub_service`, less this queue's own two. Each was run once from its own folder, with TMPDIR in
  `~/b397_scratch/tmp`.
- **The full sweep was stopped:** I first started a sweep of all 176 folders. At about 30 s a folder it would have run
  past the time limit, so I stopped it after 10 folders (all OK) and ran the covering set instead.
- **Result: 78 folders, all OK.** That is the covering set plus the sweep's first ten, which overlap it. They include:
  - `b388_df` 38, `client_contract` 5, `session_identity` 88;
  - the switch suites (`b346_switch`, `b356_switch_inflight`, `b357_switch_fast`, `b359_switch_three_seconds`,
    `b365_switch_last_seconds`) and `b332_cast`.
  - `stall_resume_speed` prints its own summary after the result, so it was run again to read it: 7 OK.
- **Outside the covering set:** `b306_onn_own_connection` (failing on HEAD, per queue DF) is not among it and was not
  run. The other 98 folders touch no changed file and were not run.
- The list and results: `~/b397_scratch/covering_suites.txt`, `old_suites.txt`.

## Redact check

- **The redactor:** `h2_prep_redact.py --check` was run over every added file, this record, the amended task and the
  added lines of every changed file. Results:
  - **OK:** the queue, the units, `test_proof_guard.py`, `test_hub_selfheal.py`, the Kotlin files, this record, the
    task, and the changed files' added lines.
  - **Hits:** `tools/proof_guard.py` 1, `tools/hub_selfheal.py` 1 and `tests/b397_dg/test_b398_b401.py` 2. All four
    are the loopback address the hub uses for its own API (this machine only), not a private address.
- **A grep of the same files** for private ranges, MACs, overlay addresses and overlay names: none.
- **What appears instead:** the movie in the tests is made up, `bf195269988e` being the hash of a made-up path.
  Devices are named only by the rigs' made-up names. The interface name `eno1` appears, which is not an address.

## Files this queue added or changed

Added:
- `docs/memory/handoffs/QUEUE_2026-12-06DG.md` (the queue, unchanged from the prompt)
- `tools/proof_guard.py` (B397, with B406's `stop-now`)
- `tools/hub_selfheal.py`, `tools/systemd/hub-selfheal.service`, `tools/systemd/hub-selfheal.timer` (B405)
- `tests/b397_dg/test_proof_guard.py`, `tests/b397_dg/test_b398_b401.py`, `tests/b405_dg/test_hub_selfheal.py`
- `PrivyHub/app/src/main/java/streaming/MovieStopControls.kt` (B403)
- `PrivyHub/app/src/test/java/streaming/B398B402MovieTest.kt`, `B399B403B404Test.kt`
- `docs/memory/evidence/B397_SELF_STOP_AND_FIXES_2026-12-06.md` (this record)
- `logs/b397_git_status.txt` (`logs/` is ignored by git)
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-06DG.md` (written last)

Changed:
- `companion/movie_move.py` (B398 `query_with_body`; B400 `movie_hash`, `hash_of`; B402 `playback_of`)
- `companion/privyhub_service.py` (B398 the body hook; B400 `movie_hash_of_source`; B402 `movie_playback_of_source`)
- `companion/switch.py` (B401)
- `companion/plugins/games.py` (B401 `_cast_pause_keep_aside_and_stop` and its hand-in)
- `PrivyHub/app/src/main/java/MainActivity.kt` (B398 `httpPost` form body and the movie calls; B400 Play on's hash;
  B402 open at once; B403 STOP and the Move to button; B399 the fallback by class)
- `PrivyHub/app/src/main/java/streaming/MovieMove.kt` (B398 calls; B400 `playOnHash`; B402 `VodFile`, `openAtOnce`,
  the budget)
- `PrivyHub/app/src/main/java/streaming/MovieReport.kt`, `MovieReportAndroid.kt` (B399)
- `PrivyHub/app/src/main/java/streaming/ConnFallback.kt`, `ConnFallbackAndroid.kt` (B399)
- `PrivyHub/app/src/main/java/streaming/DeviceHealth.kt`, `DeviceHealthAndroid.kt` (B404)
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt` (`main_watchdog`; two comments)
- `PrivyHub/app/src/test/java/streaming/B391B395DiagMoveTest.kt` (its path test: B398's calls)
- `tests/b388_df/test_b389_b390.py` (one assertion: B401)
- `docs/memory/handoffs/MOVE_ANYTHING_PROOF_TASK.md` (B406, insertions only)
- `docs/KNOWN_ISSUES.md` (insertions only)
- `docs/memory/handoffs/SESSION_B_STATUS.txt` (one line appended)

Outside the repo (not deleted): `~/b397_scratch/`, which holds the helpers' sections, the mutation scripts and outputs,
the guard's CLI smoke folder, the start status, the suites' outputs and their temporary folders (TMPDIR). One of those
is a temp folder the helper's first guard test run left when it hung (`tmp/b397_41a1g5os`).
