B359-B364 (queue DA): a switch built toward three seconds — nothing adopted, nothing committed, no live line changed.
1. B359: the bar's label is drawn over the paused picture when the game is elsewhere, and a tap on a game moving away says only "It's moving to <name>." (the hub answers "moving"; no refusal opens a stream). Both are under PRIVYHUB_SWITCH_INFLIGHT.
2. B360 (SAVE_ASIDE): the first device's notice now goes out first; the pause and the stream's stop follow outside the broker's lock. The 2.6-2.8 s cases had been waiting on the old sound capture's 2-s SIGTERM wait (B153's cause); the stop now kills at once.
3. B361 (ONE_CALL): the join's 1.2-1.4 s was four new virtual pads, each waiting on udev, plus a 0.35-s sleep. The pads are now re-aimed in place (under 50 ms in the test), and each part is timed on the `switch_one_call` row.
4. B362 (new line PRIVYHUB_SWITCH_WARM=1, only with SAVE_ASIDE): the capture and encoder keep running through a switch; the stream, sound and pads are re-aimed to the second device; the rate drops to the floor by B32's splice; any failure falls back to a fresh start.
5. A TV's and a handheld's streams are the same in the encoder (one 1280x720 profile). They differ by address and app: the FEC scheme, the start rung, the marks and the sound codec. All four class pairs are warm unless the second device declared a different sound codec.
6. B363: a warm join resumes after two clean ticks; `debug.privyhub.warm_gate=0` puts it back to three. A non-warm join keeps three; a fresh start keeps six.
7. Budget, by the code (not by a run): told, join and the stream's re-aim are each built to fit 0.3 s. The resume cannot fit 1.0 s: two ticks at the app's 500-ms cadence make 1.0-1.5 s after the picture.
8. Tests: 29 new hub tests and 7 new JVM tests, three runs each, all OK. All 12 mutations were caught. The whole JVM suite is 641/641. Two old B357 assertions were updated for the new `switch_paused` row.
9. B364: handoffs/SWITCH_3S_PROOF_TASK.md written (not run). The emulator was not used (both checks need a second paired device, and no pairing may be made on the live hub). Only a real run can show the seconds, the decoder taking a re-aimed stream at its next IDR, and the splice's time.

---
memory_schema: 1
as_of: 2026-12-05
status: BUILT (session B, queue DA; read line 17:59:39Z). Behind PRIVYHUB_SWITCH_INFLIGHT / _SAVE_ASIDE / _ONE_CALL (the three that stayed out) and the new PRIVYHUB_SWITCH_WARM; absent = tonight's hub byte for byte. Not shown in the emulator. Nothing adopted; nothing committed
---

## The budget (from the press; the first device's Wi-Fi or the hub's own)

| stage | 12-05 proof | budget | now built to meet (the code's line) |
|---|---|---|---|
| the first device told | 0.75-1.4 s; 2.6-2.8 s in 6 of 16 | ≤ 0.3 s | **the hub: ms** — the notice right after the checks, before the pause (`switch.py` 397, B360; `told_ms` on `switch_started`). The device reads it at its next read: the stream's watch or the menu's poll, each 1.0 s (`Cast.kt` 204, 20), so its screen closes up to 1.0 s later. The hub meets 0.3 s; the screen does not, because of the read interval. |
| the join | 1.15-1.41 s | ≤ 0.3 s | **its own work: tens of ms** — the pads re-aimed (`native_session_io.py` 2170) instead of four new pads (each up to 2 s of udev wait in python-evdev's `_find_device_linux`) and the sleep (2167). With ONE_CALL the join starts after the switch's pause and stop (B360: the fast stop, or the hold under WARM): `switch_paused` gives `pause_ms` and `stop_ms`; the RetroArch pause has not been measured. |
| the stream reaching the second device | 1.24-1.36 s (a fresh capture and encoder) | ≤ 0.3 s | **warm: the re-aim (ms) + the next IDR ≤ 0.25 s** (GOP 15 at 60 fps, `native_stream.py` 136; no runtime IDR, `keyframe_request.py`) — `switch_warm.py` 204/236. The start reads the pause's status while the save runs (`games.py` 4331). Fresh (a fall-back): as before, including the 0.75-s check (`native_stream.py` 1896). |
| the first picture | 2.2-2.8 s | ≤ 1.0 s | **warm: the IDR at ≤ 0.25 s plus the device's decode** — the encoder never stopped. Built to fit, but the device's decoder start is not shown by any test. |
| the game resumed | 1.5-2.0 s after the picture | ≤ 1.0 s after | **1.0-1.5 s:** a baseline tick at the first frame, then two clean ticks (`Cast.kt` 532) at the app's 500-ms cadence (`NativeStreamActivity.kt` 398), plus the ready call. **This stage cannot meet 1.0 s** without a faster tick on a warm join (not built: the queue asked for two clean ticks). |
| **press → resumed** | **7.28 s median, 9.88 s worst** | **≤ 3.0 s** | **not shown.** By the code, a warm pair is about told 0 + pause + join 0.05 + the app's own stream-screen open (not measured) + 0.3 + decode + 1.0-1.5. |

## What was found and changed
- **B359, the bar** (`MainActivity.kt` `showGameSessionBannerUi` → `Cast.barDrawn`, `Cast.kt` 485): with the in-flight
  hub, a game owned elsewhere draws its label over the paused picture (its own dim backing). Before, the label was
  hidden whenever a paused picture existed. Older hub: today's drawing.
- **B359, the tap** (`Cast.tapAction` 502, `castTapBar`, `castSwitchHere`): while the status's moving word says
  "away", a tap says only "It's moving to <name>." and never presses Switch here. The hub (`switch.py` 388) answers
  the first device's Switch here during its own switch away with `refused: moving` and those words. Before, it answered
  `owned_here`, and the app (B351) opened a stream. With the line, no refusal opens a stream
  (`Cast.onSwitchRefused`).
- **B360** (`switch.py` 397-441, `games.py` 4708): under SAVE_ASIDE the notice goes first. The pause and the stream's
  stop now run outside the broker's lock, with B153's kill at once (`native_stream.py` 2783 `stop(fast=True)`).
  **The 2.6-2.8-s cases were waiting for** the old sound capture's stop (`native_session_io.py` 857/885 →
  `_kill_process`, `timeout=2.0` at 190: the reader stops draining its pipe and the capture blocks until SIGKILL at
  2 s, as B153 settled), and all of it ran under the broker's lock (`switch.py` `_switch`), so the notice and every
  poll waited. The 12-05 journal shows no call answered between the pause's start (17:01:02.29Z) and `switch_started`
  (17:01:05.03Z). If the pause fails, the game goes back to the first device with words and RESUME. A resume still
  never happens before the kept save ends (B357's wait, unchanged).
- **B361** (`games.py` `_cast_join`, `native_stream.py` `reaim_game_controller`, `native_session_io.py` 2170):
  the one call's join re-aims the running pads at the joining device (the first device's packets are refused from that
  assignment on; the four pads go neutral). Each part is timed on `switch_one_call` (`status_ms`, `pads_ms`, `pads`,
  `pause_ms`, `answer_ms`). **What is left and why:** the status read (from the pause, ms), the answer's
  `native_stream.status()` (a few path lookups and a temperature read). If the pads are not running on the port,
  today's new pads are made.
- **B362** (`companion/switch_warm.py`; `switch.py` `Switch.warm`, the status's `warm: 1`; `games.py`
  `_cast_pause_and_stop`, the stream start). At the switch: the relay's destination is cleared and the sound held, so
  the first device's packets stop first; the encoder keeps running. At the second device's start: the relay is
  re-aimed (its FEC scheme by the new address, its mark), then the sound (`_warm_target`, the sequence going on), then
  the pads, then the port. **The floor** is the rate a fresh start would use for this device (`START_RUNG`, else the
  profile's), reached by B32's splice beside the answer (its first frame an IDR). It needs PRIVYHUB_STEP_IN_PLACE,
  which is kept. The ladder climbs from it as on any start. **Pairs** (read in the code): every class pair is warm,
  because the profile is one for all devices and the app's start sends no size. A pair falls back to a fresh start
  when the second device declared another sound codec, the home trial or the impairment shim sets the relay, the game
  window changed, the encoder died, the rate must fall without the splice, a sized rung is in use, the hold expired
  (50 s), or the re-aim raised. Each fall-back is written on `warm_start` with its `why`. An unclaimed hold ends at
  50 s (the stream stopped as B360 stops it).
- **B363** (`Cast.kt` 532, `NativeStreamActivity.kt` `requiredCleanTicks`): only when the hub's answer to this
  stream's start says `warm` (a key only the warm line sends). `debug.privyhub.warm_gate` was added to
  `BuildIdentity.DEBUG_PROPERTIES`.

## Tests
- New hub suite `tests/b359_switch_three_seconds` (29 tests), three runs, OK. It replays the proof's rows 1, 5 and 7.
  It covers the notice read while the stop still runs, the fast stop, the failed pause, the pads re-aimed on the real
  bridge, and, with stand-ins for the capture/encoder, relay, sound and pads: the order (first device's packets stopped
  → re-aimed → the floor splice's IDR), the floor, eight fall-backs, the give-back and absent = today. The real PCM and
  Opus senders run tick by tick: held = nothing sent, re-aimed = the new device, the sequence going on.
- **Mutations:** 12 hooks mutated out (the moving refusal, the notice first, the failed pause's give-back, the fast
  stop, the one call's re-aim, the pads' neutral, the warm hold, the floor, a fall-back, the plugin's hold, the PCM
  hold, the Opus target). Each anchor matched once, each was caught, and each file was restored and compared.
- JVM `B359SwitchThreeSecondsTest` (7 tests), three runs, OK. **The whole JVM suite once: 641 / 641.**
- **Old suites, once:** the 87 folders that cover a changed file (`switch.py`, `games.py`, `native_stream.py`,
  `native_session_io.py`, `audio_codec.py`): all OK (`b111_party_board` 2 skipped, `b148` 1, `b157_add_game` 1,
  `input_hold_rewind` 2, as before). `stall_resume_speed` printed its own lines after "OK", so the runner did not
  catch the result; run again, 7 OK.
  `tests/b357_switch_fast`: two assertions on its exact row lists now include B360's `switch_paused`.

## What only a real run can show
The seconds, stage by stage. Whether the second device's decoder takes a re-aimed RTP stream (a sequence it never
saw begin) at the next IDR, and its sound a sequence taken mid-way. How long the B32 splice to the floor takes on
the hub. The RetroArch pause's ms. The app's own time from the switch's answer to its stream start. Whether the old
sound's capture, SIGKILLed, leaves its null sink tidy (as B153's planned switch does).
