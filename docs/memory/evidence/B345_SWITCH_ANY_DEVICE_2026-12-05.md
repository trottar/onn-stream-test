# B345-B350 — switch between any devices: what was found, what was built (queue CX, 2026-12-05)

1. **B345.1 What ended the phone's game at 02:19:45.7Z:** the tablet's own `POST /plugins/games/stop` at 02:19:46.9Z (hub receipt), sent by END → "Don't Save" in the tablet's menu bar (`showGameEndDialog` → `stopGameOnCompanion`). The hub's `stop` has no owner check under PRIVYHUB_CAST (only the stream's start/stop are guarded), so no question was asked, `on_stopped()` writes no row and leaves no notice, and the phone was never told; its stream simply lost its source (desync `output_silence` at 47.1Z, frozen until its user left at 53.6Z).
2. **B345.2 How the tablet came to start a stream on the phone's game:** its menu's now-playing bar (the preview / title, shown for *any* running game the hub reports, owner or not) opens the stream screen with no ownership check (`gameSessionPreview`/`nowPlayingTitle` → `openNativeGameStream`); the hub refused the start (503, `stream_not_owner`) and the screen sat on a black picture with "Host start response unavailable; stream receiver remains active: …" for 12 s until its user backed out (stop ignored, 39.4Z). Back on the menu the bar still offered END.
3. **B345.3 The four pause/resume pairs in 01:50:37.45-37.69Z:** four stall messages (seq 60-63, frame 1601, ages 483-648 ms: one silence, sent 55 ms apart) reached the hub's stall worker after it had already resumed that silence via `stall_quiet` (37.317Z); each was taken as a new stall while PLAYING (pause), and the quiet check resumed it at once because the message had been received > 300 ms earlier; no stall save in between → `rewind_skipped` "no scratch state". **B324's PRIVYHUB_CLIENT_PAUSE_EXIT=1 would not have stopped it:** it holds only the app's HTTP `native-stream-desync` reports, never the stall datagrams. Its rule (a report whose age is longer than the time since the last resume describes a silence already ended) would have held all four.
4. **B345.4 The PS2 load that failed at 02:13:43Z:** on the quick restart, B334's start wait read PCSX2's status as "paused" at its first poll (0.0 s) and so sent no pause press, but PCSX2 had not paused (its log has no "Pausing" before the load; the good start 46 s earlier paused at the press after 0.4 s). The load landed on a running game ("Loaded state from slot 1", PCSX2 3.27 s); the load's check then pressed resume — a toggle — which *paused* it (3.46 s), so the picture stayed still 5 s → "did not resume". The game then started (02:13:59Z) from slot 1's state, plus about 0.2 s of running: the right save, wrongly reported as failed.
5. **B346 built (hub behind PRIVYHUB_SWITCH=1, read only with PRIVYHUB_CAST=1; the app shown only when the status says `cast.switch`):** Switch here from any paired device (one press, the move's own keep-and-join, "Moved to <name>" to the first, RESUME back if no picture in 45 s), every call that ends / saves / loads / swaps / restarts another device's game refused in words from a non-owner (B345.1 can no longer happen), the stream's reports from a non-owner ignored, the target list with each device's reason; the app's Switch here (menu bar, END, the game page), Play on / Move to any class always there, the reasons in words, the stream's watch every second. Not shown in the emulator (time).
6. **B347 built (PRIVYHUB_STALL_STALE=1):** a stall describing a silence that began before the last resume is not a new pause for 0.5 s after it; the 01:50:36-37Z replay: 5 pauses today, 1 with the flag.
7. **B348 built (PRIVYHUB_PS2_READY_CHECK=1, its own line because PRIVYHUB_CAST is kept and must not change at a restart):** the start's "paused" read before the game boots is not taken; a load that finds PCSX2 running pauses it first or says "The game is still starting. Try again in a moment."
8. **B349 written:** `handoffs/SWITCH_PROOF_TASK.md` (not run).
9. **B350:** the phone's 120/60 Hz flips are Android's own choice around the app's 60-fps hint (no frames lost in the counts); the ~125 `shown_missed` per heartbeat is every frame counted against the 120-Hz period, not the flips. A switch keeps the running game's launch options (only the PS2 widescreen patch differs by class).
10. Tests: hub 19 + 5 + 6 new (three runs each, OK); the old suites of each changed hub file OK but `b178_score_kind` (not confirmed: output cut, rerun over its bound) and `client_contract` (OK once `cast-switch` was listed and served); JVM 7 new (three runs), the whole JVM suite once 608/608. Nothing adopted, nothing committed, no restart.

Read line 2026-12-05 02:52Z (the user's "There's time just start" after the window check answered "no time"); a hard stop at 03:45Z (the hub's nightly window).

## B345 — the rows (no address, title, game id or serial; devices by class)

Device labels below come from the source addresses in the companion's journal, mapped in memory only: the phone launched (`display=handheld`) at 02:19:10.5Z; the tablet's app (re)connected at 02:19:16.7Z (`/session/nonce`, `/session/setup`).

| Time (Z) | Device | Call | Answer |
|---|---|---|---|
| 02:19:10.5 | phone | launch, handheld display | 200 |
| 02:19:13.97 | phone | load-state slot 1 | 200 |
| 02:19:15.37 | phone | native-stream-start | 200 |
| 02:19:16.7-23.1 | tablet | session setup; cast-poll menu=1 every 1 s | 200 |
| 02:19:23.6-25.5 | tablet | status ×5, /sources (menu left: polls stop) | 200 |
| 02:19:27.05 | tablet | native-stream-start | **503** (`stream_not_owner`, start) |
| 02:19:28-38 | tablet | cast-status every 2 s (its stream screen) | 200 |
| 02:19:39.36 / 39.41 | tablet | decoder-session-log; native-stream-stop | 200 (`ignored: not_owner`) |
| 02:19:40-45 | tablet | cast-poll menu=1 (back on the menu) | 200 |
| 02:19:43.97 | tablet | cast-targets class=tv (END's dialog reading Move to TV) | 200 |
| **02:19:46.90** | **tablet** | **stop** | **200 — the phone's game ended** |
| 02:19:47.10 | phone | native-stream-desync output_silence 1,104 ms | 200 |
| 02:19:47-53 | phone | heartbeats: rendered frames stuck at 1,883, picture age 1.1 → 7.2 s | — |
| 02:19:54.18 | phone | native-stream-stop (its user backed out) | 200 |

Why no question and no row: `companion/plugins/games.py` `action == "stop"` calls `CastBroker.on_stopped()` (owner cleared, open moves failed) with no caller check; `CastBroker.stream_guard` covers only `native-stream-start` / `native-stream-stop`; the app's `showGameEndDialog` checks only `gameSessionActive`, not `cast.owned_here`. Two app paths do check `owned_here` (the game page's Launch and the "running game" status read at 7153 / 7339 of `MainActivity.kt`); the menu bar's preview/title and END do not.

### B345.3 rows (recovery log, 01:50:36.3-37.8Z)

`client_stall` seq 59 frame 1601 age 428 → pause 36.352; `resumed via stall_quiet` 37.317; then seq 60/61/62/63, frame 1601, ages 483/538/593/648, pauses at 37.456/37.524/37.592/37.658 and `resumed via stall_quiet` 37.492/37.558/37.626/37.692 (65-67 ms paused each, `rewind_skipped` each); `stall_end_after_gate` frame 1602 at 37.692. `on_datagram` stamps `last_stall_rx` at receipt; the worker handles the queue in order and calls `check_quiet` after each item, so a backlog older than `QUIET_S` (0.30 s) pauses and resumes once per message.

### B345.4 rows

| PCSX2 time (s) | good start 02:12:50Z | failed start 02:13:35Z |
|---|---|---|
| PINE first clients | 1.508, 1.511 | 1.488, 1.490 |
| ELF loading | 1.767 | 1.760 |
| hub: "pause: hotkey after the start's wait" | 0.4 s | **0.0 s** |
| "(VMManager) Pausing..." before the load | 1.795 | **none** |
| "Loaded state from slot 1" | 4.458 | 3.273 |
| after the load | Resuming 4.631 (the check's press) | **Pausing 3.458** (the same press, on a running game) |
| hub verdict | picture ok 0.9 s | picture static 5.0 s → "The game did not resume from the save" |

`PS2Session.await_pine_pause` returns True at once when PINE's status reads paused (`st == PINE_PAUSED`), sending no press; the start's status read came before PCSX2 had booted the game, and nothing checked again.

## B346 — what was built

### Hub (`companion/switch.py`; four guarded lines in `companion/plugins/games.py`)

Imported only when `PRIVYHUB_CAST=1` and `PRIVYHUB_SWITCH=1`; absent, the plugin's module global `_switch` is `None`
and every added branch is skipped: tonight's hub byte for byte (no status key, no route, no row).

- `cast-switch` (the caller pulls the game): paired only; refused in words for no game, the caller's own game, a move
  already open ("The game is moving to <name>. Try again in a moment."), a pause that fails. Otherwise
  `_cast_pause_keep_and_stop` (the move's: paused, the hub's recovery save, the stream down), a move request owner →
  caller opened already picked up, the owner's notice "Moved to <name>". The caller's own launch of the same title then
  takes B336's join; its `native-stream-ready` closes the move and makes it the owner. The move's 45-s bound unchanged:
  no picture → the first device's notice with RESUME, the game still its own.
- **Owner-only** (`OWNER_ONLY`), each refused from a non-owner with "This game is playing on <name>. Choose Switch here
  to play it on this device." and a `switch` row: `stop`, `save-state`, `load-state`, `disc-swap`, `player-mode`,
  `ps1-multitap`, `native-stream-relaunch-ports`, the four `party-minigame-*`, `h7-start`, `h7-stop`,
  `c3-recovery-restart`, `recovery-resume`, `recovery-copy`, `recovery-discard` (each of the last three ends whatever
  game runs first). The stream's reports from a non-owner (`native-stream-heartbeat`, `-desync`, `-ready`) are ignored
  (`ignored: not_owner`) except from the device a move / switch is going to. `native-stream-start` / `-stop` stay
  B332's guard; `launch` stays B332's question (a different title ends a game, so it stays a question).
- `cast-targets?all=1`: `targets` (any class: on its menu, its setting on, its app says `sw=1`) and `unable`, each with
  `reason` and `text`: "<name> — open PrivyHub on it" / "— Let other devices start games here is off" / "— its PrivyHub
  needs updating" / "— playing a game".
- The poll's `sw=1` marks a device whose app knows the switch; the status's `cast` gains `switch: {v: 1}`.

### App (`streaming/Cast.kt`; `MainActivity.kt`; `NativeStreamActivity.kt`)

Everything new runs only when `castSwitch` (the status's `cast.switch` and a pairing); otherwise today's app.
- The menu bar's preview / title / label: another device's game shows "Playing on <name>" / "SWITCH HERE"; a press is
  Switch here (`castSwitchHere`: the call, then the app's own launch of the kept game, which joins it).
- END on another device's game: the words and Switch here, never Don't Save. END on its own game: "Move to TV" /
  "Move to <name>" / "Move to…" always there; with nobody able to take it, the reasons per device.
- The game page: Resume on another device's game is Switch here, no question; "Play on TV" / "Play on <name>" /
  "Play on…" always there, any class; nobody able → the reasons.
- The poll says `sw=1` only to a hub with the switch; the stream's cast watch reads every 1 s (2 s without).

### Not done in B346
- **The emulator showing** (today's screens with the live hub, nothing new offered): not run — time before the hub's
  nightly window. The JVM's `switchOffered(…, hubHasSwitch = false)` is the logic it would show.
- **"An app too old to be told still closes its stream when the hub ends it":** not built. The phone at 02:19:47Z (an
  app that has the watch, but every 2 s and only for `moved` / `ended` notices, which a plain `stop` never left) sat
  frozen 7 s. With the switch a non-owner cannot end the game at all, and every hand-over leaves a notice; an older app
  still relies on its own silence handling.
- The owner's SAVE / LOAD refused words reach the app as the hub's error text; the app's slot dialogs were not changed to
  show them as plain words (they show what the hub says today).
- The banner's owner name comes from the status read the banner already makes; a change of owner shows at the next read.

### How long a switch takes (from the 12-04 sitting's moves, 8-9 s press to picture)
| Step | Try 2 (tablet → TV box) | Try 3 (TV box → tablet) | With the switch |
|---|---|---|---|
| END → the dialog → Move pressed (the person) | — | ~7 s | gone: one press on the device that wants it |
| the call: pause + the recovery save + stream down | inside `move_started` | inside `move_started` | the same (a PS2 PINE save ~1 s; not cut: it is the game kept) |
| pickup (the target's 1-s poll) | 0.0 s (same row) | 0.23 s | gone: the caller asked |
| the join (the target's launch call) | 1.33 s | 1.35 s | the same |
| stream start → first picture → ready → resumed | 8.01 s | 5.96 s | the same: the stream still starts low and climbs |

Taken out: the pickup wait and the second device's own dialog. Left, and written down: the stream's start-to-ready
(6-8 s) is the bulk — the encoder's start at the floor, the first keyframe, the app's ready gate — none of it safe to
cut tonight; a measurement with the switch's own rows (`switch_started` → `move_joined` → `cast_done`) belongs in the
proof.

## B347 — the pause flicker

Not B324 (it holds only the HTTP report). Built in `companion/stall_signal.py` behind **`PRIVYHUB_STALL_STALE=1`**
(absent: the module's handling unchanged): a stall while PLAYING whose silence began before the last resume
(receipt − age < resume) is skipped (`stall_stale_skipped`, seq, age, since_resume_ms) for **0.5 s** after a stall
resume. The bound from the rows: the stale four came 139-341 ms after the resume; the client stalls every 50 ms, so a
silence still going on is paused again at 0.5 s; a new silence (onset after the resume) is taken at once.
`tests/b347_stall_stale` replays 01:50:36.352-37.692Z: today 5 pauses / 5 resumes, with the flag 1 / 1 and four skips.

## B348 — the PS2 load after a quick restart

Built behind **`PRIVYHUB_PS2_READY_CHECK=1`** (`companion/ps2_session.py`, `companion/games/emulator_manager.py`). Why
its own line: B334's start wait sits under `PRIVYHUB_CAST`, a kept line; changing it there would change the live hub at
its next restart without the user's word. (1) The start's wait does not take a "paused" read before PCSX2 has logged
"ELF Loading" (the boot): it keeps waiting, then presses pause once the game runs. (2) A load that finds PCSX2 running
pauses it first ("PCSX2 was running: paused first"), or, if the pause will not hold, refuses with the app's own words
"The game is still starting. Try again in a moment." and sends nothing — the game does not start from somewhere else.
`tests/b348_ps2_ready_check` replays 02:13:35-43Z: today the load lands on a running game and is called failed; with the
flag it is paused first, loaded and confirmed.

## B350 — read and written down
- **The phone's 120 / 60 Hz.** The stream screen asks `setFrameRate(60, FIXED_SOURCE)` on its surface (Android R+), a
  hint, not a mode; the phone's own policy flipped 120 ↔ 60 (02:19:14-53Z, five changes). The rendered frames per
  heartbeat stayed ~121 across the flips (no loss in the counts). The ~125 `shown_missed` per 2-s heartbeat is there at
  120 and at 60 Hz alike and from the start: it is every 60-fps frame counted as one missed refresh against a 120-Hz
  period, not the flips and not lost frames. A later read: count it against the mode in force at each frame.
- **Launch options by class.** The only class-dependent launch option is PS2's `display=handheld`: the widescreen patch
  off for that launch only. A game moved or switched keeps the options it was launched with (the running PCSX2 cannot
  change its patch without a restart). What a switch should do: keep them and say nothing; a relaunch from the kept
  save with the new class's options is possible later, at the user's word (it costs the start again).

## The redact check
`grep` of this record, the proof task, the status line and the done file for addresses, MACs, serial-like strings, game
ids, the PS2 title's code and sign-in links: see `SESSION_B_DONE_2026-12-05CX.md`.
