---
memory_schema: 1
as_of: 2026-12-04
status: EVIDENCE — session B, queue CT (B332-B335; read line 20:56Z). B332 built (hub, behind PRIVYHUB_CAST=1), B333 built (app) and shown absent in the emulator, B334 built (hub behind the same flag, app unflagged), B335 written, not run. Nothing adopted; nothing committed; nothing installed on a real device
---

1. **B332 (hub, `PRIVYHUB_CAST=1`; absent: `cast` never imported, today's launch, stop, stream and status):** the game belongs to the paired device that launched it. Another device asking gets the question (take it over / leave it), and nothing ends without `take_over=1`. Play on TV: held 15 s for the TV to pick it up, 5 s on the TV to cancel, 90 s to answer. Move: the game paused, the hub's own recovery save kept (never a user slot), the first device's stream ended, 45 s for the second device's picture, or RESUME on the first. Every request, answer and move is a `cast` row. Tests 31, three runs.
2. **Found while building:** after a move, the first device's screen closing sends a stream stop that would end the second device's stream. With the flag, only the owner starts or stops the stream; the device a game is moving to may start it.
3. **"On its menu":** the device's own `cast-poll` with `menu=1` inside the last 3 s. The app polls once a second while its menu is in front, and sends `menu=0` while live TV or a video plays in it. Today nothing polls the status on a timer (the banner reads it once per resume and on each action).
4. **B333 (app; only when the status carries `cast` and the device is paired):** Play on TV in Close's place on a game's page; Move to … in Cancel's place in END's dialog; the ownership question; the TV's "Starting … — sent from …" with Cancel; the stream screen's 2-s watch closing on "Moved to …"; the setting "Let other devices start games here" (default on for a TV, off for a handheld). JVM 9, three runs.
5. **Shown in the emulator** (x86_64 test build `98703cde…`, the live hub, no flag): the game page had Options / Close / Launch on Companion; Settings had no cast line; 0 of 52 hub calls were cast calls. The listener picking up a request needs the flag: B335.
6. **B334:** in the 12-04 rows the launch's pause stopped PCSX2 (SIGSTOP) 2.2 s in, before PINE answered, and the load 3 s later gave it 1 s. With the flag, the start runs it until PINE answers and its own pause holds (20 s, then "The game is still starting. Try again in a moment."), and a load finding it stopped does the same. The app shows the hub's refusals in its own words, never a code or a body, and a refused load gets Try again. Hub 10 + JVM 3, three runs each.
7. **B335:** `handoffs/CAST_PROOF_TASK.md` written, not run (part one: 12 cases with the emulator and a scripted pairing; part two at "ready", the TV box's gate only a picture).
8. **Suites:** the whole JVM suite once, 572, 0 failures. The hub's 48 older suites that cover a changed file, once: 46 pass. Two fail exactly as on an untouched copy of HEAD: `b71_disc_swap` (a source count in `emulator_manager.py`, 8 != 6) and `input_hold_b8` (a 1-ms rounding, 1347 != 1348). After my fixes, `client_contract`, `session_identity` and `wan_telemetry` pass (two causes of mine, fixed; see below). The redact check over every added line had 7 hits, all `http://$host:$CONTROL_PORT` templates, none real.
9. **Rules kept:** no config, flag or drop-in of the live hub changed; no unit restarted (the companion the same process throughout, up since 16:27:15Z; 21 lines at the start and the close); nobody played. No adb to a real device, nothing installed on one, no device APK (one x86_64 build for the emulator, which is off with its adb server stopped). No sudo, no nft; the Opal untouched; no second companion.
10. **Marks:** reading before the first edit about 4 min; B332 built with its tests by about minute 11; B333 by minute 16; B334 by minute 19; B335 written by minute 21; none missed.

## B332 — the hub's side (`companion/cast.py`; hooks in `plugins/games.py` and `privyhub_service.py`)
- **Identity:** the service sets the call's caller from G3-S1's decision (a paired device's id and its `display_name`; an unpaired LAN client is the one `legacy-lan`, the hub itself `host-local`). Casts and moves: paired only ("Pair this device with the hub first.").
- **Calls (POST, flag only):** `cast-poll` (class, menu, takes → a pickup, a notice), `cast-targets`, `cast-request` (id, target, take_over), `cast-answer` (started / cancelled / failed), `cast-result`, `cast-move` (target), `cast-status` (the notice, with its age). `status` and `details` carry `cast` {v, cancel_s, paired, owner_name, owned_here}.
- **The launch:** `check_launch` before today's "a different title ends the first". The verdicts: go; ask (the question returned, nothing ended); end (a different title taken over: today's stop, the first device told why); move (the same title taken over: its stream stopped, the game kept). A picked-up cast whose sender owns the game counts as consent.
- **A TV that is playing:** a cast to it is the question; taken over, its game ends the normal way and its app picks up the request once back on its menu (hence the 15 s hold).
- **PS2 (B334):** `ps2_session.Session.await_pine_pause` (SIGCONT, PINE and the hotkey polled every 0.25 s, 20 s, else SIGSTOP again); `EmulatorManager.ps2_await_ready` called inside the launch; `_pcsx2_load_state` waits on a stopped PCSX2 instead of today's 1 s. A `ps2_start_wait` row.
- **Old tests changed:** `tests/client_contract`: the seven calls added to `calls.json`, and its server check now served with `PRIVYHUB_CAST=1` (the app makes them only when the hub says so). The handler hook reads `_CAST` through `globals()`, as the impairment gate does, so the handler replays in `session_identity` and `wan_telemetry` run unchanged.

## B333 — the app (`streaming/Cast.kt`, `MainActivity.kt`, `NativeStreamActivity.kt`)
- The hub's word comes from the status read the banner already makes; with no `cast` field there is no new call and no timer. The stream screen's watch runs only with the extra the menu sets.
- A cast or move opens the stream even with "Open games automatically" off; the TV answers started / failed after its own launch, and cancelled on "Leave it".
- Resume on a game another device is playing (the game page and the TV's Game Session node) asks first ("Move it here").

## B334 — the 12-04 sitting's rows (from the live logs; no title)
- Start 1: launch 16:21:31Z; PCSX2 paused by SIGSTOP at 16:21:33.63Z; slot-1 load at 16:21:36.7Z refused ("did not answer PINE"); the menu's LOAD answered at 16:22:16.7Z, "still starting" (the ELF not seen in 30 s). Start 3: paused by its hotkey 1.7 s in, the load ok 5.8 s in.
- The live log also has "did not answer PINE" on slot loads at 17:03, 18:27 and 20:17Z.

## Not done
- The cast UI present, a request picked up, and every case against the live hub: these need the flag (B335 part one). The TV box, the phone and the tablet: B335 part two.
- END's dialog was not opened in the emulator, because that needs a running game. It reads the same `castOffered` as the page.
