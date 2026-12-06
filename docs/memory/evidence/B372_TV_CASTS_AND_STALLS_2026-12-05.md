1. **B372 (hub, the kept PRIVYHUB_SWITCH's own code):** a device whose app knows casts but not the switch is a target again (`cast-targets?all=1`: in `targets`, `switch: 0`); Play on and Move to it as on 12-04; only its own Switch here is refused, in words ("needs updating"). Takes effect at the companion's next restart; nothing else changes then.
2. **B373 (app, warm joins only):** after the first frame, 0.5 s of quiet → a keyframe ask at once, and the decoder may rebuild on the next keyframe. A fresh start comes only if no frame follows within 1.0 s. A join with no first frame keeps the 2.5-s fall-back.
3. **The running encoder cannot answer a keyframe ask** (ffmpeg `-g 15` is fixed at launch; `keyframe_request.py` 33). On the live hub the ask is not even read (`native_session_io.py` 2814, only with LOSS_GUARD). What brings the picture back is the next natural keyframe (≤ 0.25 s) and the decoder rebuilt on it. That is the emulator's 2.8 s, now about 1.3 s earlier.
4. **B374 (app):** at the resume (the ready sent and answered), every fall-back and give-back bound of the join is cancelled for good. While a ready is in flight, every bound holds. The 21:29:30Z order (a stall after `cast_done` → link recovery → the 6-s give-back) is now a test, and it waits.
5. **B375 (app, under INFLIGHT):** the menu polls every 250 ms while it owns the game or its game is moving away, so the bar should come at about 0.3-0.5 s, not 1.01-1.02 s. In the stream, once a "moved" notice is read, link recovery and desync stop, so no "Reconnecting…" is drawn.
6. **B376: no keyframe at the re-aim, and why:** the same encoder (`native_stream.py` 1425-1426, `native_stream_profiles.py` 145). A restart for an IDR has a 287-318-ms gap, longer than the ≤ 250-ms wait. The step down's splice is already that keyframe (194-222 ms). Not changed.
7. **B377:** the proof's task amended (43 lines inserted, none removed). It says plainly: the emulator's decoder stalls on fresh starts too, so the first-picture and resume stages and the three seconds are judged on the real devices at home, not here.
8. **Tests:** hub 11 and JVM 20 new tests, three runs each, OK; 13 mutations, 12 caught. The 13th was a redundant line, removed. Whole JVM suite 667 / 667; 10 old hub suites OK (B346's one targets check updated to B372).
9. **Not shown by any test:** what the emulator's or a device's decoder does after the ask; the close's own 0.7 s; the activity wiring (JVM covers the rules only). Not run: the emulator (not allowed), any device, any restart.
10. **Nothing adopted; nothing committed; no line changed; no unit restarted.** On the hub, only B372 changes, at the next restart. In the app (built for no device): B373 acts only on warm joins (WARM) and the 250-ms poll only under INFLIGHT. B374's latch and B375's stop-on-notice act on any move's stream under CAST alone: with WARM off no bound exists for the latch to cancel, and a stream that read the notice was already closing.

---

# B372-B377 — the TV box takes casts again, and a stall that is only a stall (queue DC, session B, 2026-12-05)

Read line 22:04Z (17:04 Eastern). Closed about 22:25Z. Limit 150 minutes (to 00:34Z). Ran on an uncommitted tree at the
user's word: HEAD `e7cc1dbf`, plus queue DB's work, session A's second proof record, and the prompt files.

## The files this queue added or changed, by name

**Added (untracked):**
- `docs/memory/handoffs/QUEUE_2026-12-05DC.md` — the queue, saved unchanged from the prompt.
- `docs/memory/evidence/B372_TV_CASTS_AND_STALLS_2026-12-05.md` — this record.
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-05DC.md` — written last.
- `tests/b372_tv_casts_and_stalls/test_b372_cast_only.py` — the hub tests (11).
- `PrivyHub/app/src/test/java/streaming/B372TvCastsAndStallsTest.kt` — the JVM tests (20).

**Changed, files queue DB had not changed:**
- `PrivyHub/app/src/main/java/streaming/ResumeWatch.kt` — `onJoinStall`, `joinStalls`, a give-way wait for each stop.
- `PrivyHub/app/src/main/java/MainActivity.kt` — the menu's poll interval (`Cast.menuPollMs`), `castOwnerPollOn`.
- `tests/b346_switch/test_switch.py` — one assertion in `Targets.test_every_device_with_a_reason`: the older PrivyHub
  ("Phone") is now a target with `switch: 0`, not "needs updating". No other line.

**Changed on top of queue DB's uncommitted changes in the same file:**
- `companion/switch.py` — B372: the docstring, `NEEDS_UPDATE_WORDS`, the refusal in `_switch`, the targets list.
- `PrivyHub/app/src/main/java/streaming/Cast.kt` — B373-B375: `STALL_*`, `JoinLook`, `JoinWatch`, `OWNER_POLL_*`,
  `menuPollMs`, `desyncCheckOn`. Appended at the end of the object.
- `PrivyHub/app/src/main/java/streaming/NativeStreamActivity.kt` — `castClosingOnNotice`, `castJoinWatch`,
  `castStallAsk`, the join tick's look, the latch at the ready's answer, and the guard in `maybeEnterLinkRecovery`.
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt` — `debug.privyhub.owner_poll` and `debug.privyhub.stall_ask`
  in `DEBUG_PROPERTIES`.
- `docs/memory/handoffs/SWITCH_3S_PROOF_TASK.md` — B377, 43 lines inserted, none removed (compared with a copy taken
  before).
- `docs/KNOWN_ISSUES.md` — one insertion.
- `docs/memory/handoffs/SESSION_B_STATUS.txt` — one line.

**Outside git (ignored):** `logs/b372_git_status.txt`; `tests/b372_tv_casts_and_stalls/__pycache__/`; `PrivyHub/app/build/`.

**Not this queue's:** everything else in `git status`: queue DB's files, `SESSION_B_DONE_2026-12-05DB.md`,
`SWITCH_3S_PROOF_2_2026-12-05.md`, and `_cowork_prompt*.txt`.

## B372 — exactly what changes at the companion's next restart

The live companion has `PRIVYHUB_CAST=1` and `PRIVYHUB_SWITCH=1` (and FAIL_FAST), so `switch.py` is loaded. At its next
restart, these two answers change and nothing else does:
1. **`cast-targets?all=1`:** a paired device that is on its menu (fresh) with its setting on, and that is not playing,
   is listed in `targets` whatever its polls say of `sw`. Each target now carries `switch` (1 = its polls say `sw=1`,
   0 = not). `unable` no longer has a `needs_update` reason. The other reasons are as before: not open, setting off,
   playing. The app reads only `id`, `name` and `class` from a target, so the new key changes nothing in today's builds.
2. **`cast-switch`** from a device whose last poll did not say `sw=1` is refused `needs_update` with
   "This device's PrivyHub needs updating to use Switch here. Play on and Move to still work with it." The refusal
   writes a `switch_refused` row; nothing is paused, kept or told. A device the hub has not seen poll since its start is
   let through as before.

Unchanged at that restart: Play on (`cast-request`) and Move to (`cast-move`) were never gated on `sw`; only the list
was. The switch-aware phone asks only the list (`MainActivity.castReadAll`), which is why Play on TV to the TV box was
refused. Every other path in `switch.py` and every line is as it is today. Tests: a cast-only TV box listed (`switch: 0`)
and Played on / Moved to with the four switch lines off and with INFLIGHT on; its Switch here refused with the words and
nothing paused; a switch-aware device's Switch here as today; a device that later polls with `sw=1` can switch; an
unseen device let through.

**A small window, said plainly:** a switch-aware app whose first poll after a start went out before it read the hub's
status (so without `sw=1`) is refused Switch here until its next poll, about one second later.

## B373 — the stall ask, and what the ask can do

- **What happened (proof 2):** the emulator's decoder gave one frame, then held its output. The play watch noticed only
  after 2.0 s of nothing shown (`PlayWatch.stuckMs`). The resume watch then let the decoder give way, at once, since its
  1.5 s had already passed. The decoder was rebuilt on the next in-band SPS/PPS, which come with every keyframe (every
  15 frames, 0.25 s), and the picture was back at first frame + about 2.0 + 0.25 s, which is the "about 2.8 s".
  The warm fall-back at 2.5 s came just before.
- **Now** (`Cast.JoinWatch`, a warm join or its fallen-back fresh start, before the resume):
  - At 0.5 s of quiet after the first frame (`STALL_QUIET_MS`), the app sends the keyframe ask at once. It is the resume
    watch's own PHK1 request, on the controller socket. It hands the stop to the resume watch with a give-way wait of
    0 (`ResumeWatch.onJoinStall`), so the decoder rebuilds on the very next parameter sets.
  - A warm join falls back to a fresh start only if no frame follows inside `STALL_ASK_BOUND_MS` = **1,000 ms**. That
    is the next natural IDR (≤ 250 ms) plus the emulator's fresh decoder's first output (360-550 ms), rounded up to the
    gate's 250-ms tick.
  - Two asks a join; then B370's rule (quiet past 2.5 s → a fresh start). The fallen-back fresh start asks too, but
    keeps its 6-s give-back. A join with no first frame keeps B370's 2.5-s fall-back.
  - `debug.privyhub.stall_ask=0` gives B370's rule unchanged. A test checks every combination against `noPicture`.
- **Expected on the emulator's 12-05 pattern** (a frame at 0.82-1.10 s, then a stop): the ask at about 1.3-1.6 s, the
  rebuild at the next keyframe (≤ 0.25 s), and the picture at about 1.9-2.4 s. That is about 0.5-0.9 s sooner than the
  decoder's own 2.8 s, and with no 1-s fresh restart in between. If the decoder still shows nothing, the fall-back
  comes at about 2.3-2.6 s. **Estimated from the code and the proof's times; not shown: the emulator was not run.**
- **Can the running encoder answer a keyframe ask at once? No.**
  - The encoder is an `ffmpeg h264_vaapi` process with `-g 15` fixed at launch (`native_stream.py` 1425-1426, and
    1595-1596 for NVENC). It has no runtime keyframe command (`keyframe_request.py` 33, `NO_RUNTIME_IDR`). Its only path
    to a forced IDR is an encoder restart, whose 287-318-ms output gap is longer than the ≤ 250-ms wait for the next
    natural IDR.
  - **On the live hub the ask is not read at all:** the PHK1 datagram is parsed only when `PRIVYHUB_LOSS_GUARD=1` wires
    `KeyframeRequests` (`native_session_io.py` 2814). Today it is dropped as a bad packet.
  - **So the ask does nothing at the hub today.** What brings the picture back is the app's own decoder rebuilt on the
    next natural keyframe, which is why B373 lets the decoder give way at once.
  - **What it would take:** an encoder that takes a keyframe on demand, for example GStreamer's VA-API encoder (a
    `force-key-unit` event) or libavcodec in-process (a frame flagged as a keyframe), in place of the ffmpeg CLI. Then
    wire PHK1 to it. With GOP 15 at 60 fps it would save at most 0.25 s.

## B374 — no bound after the resume

**The cause, from the code.** Once the ready is answered, `gameplayReleased` is true. But a later stall enters the link
recovery (`enterLinkRecovery`), which sets `gameplayReleased = false` again and re-enters the gate. The no-picture check
then read "not released": past 6 s from the answer, with a quiet picture, it gave the game back
(`cannotStart(... "no_picture")`) after the hub had already moved it.

**Now:**
- The ready's answer (`released`) latches `JoinWatch.onResumed()` and sets `castNoPictureDone`. From then on, no
  fall-back or give-back of that join fires, whatever the gate says.
- A ready in flight (`releaseRequestInFlight`) holds every bound too, so nothing fires between the hub's resume and the
  app reading its answer.
- The hub side was already right: a "failed" answer for a closed move is not a give-back.
- **Tests:** the 21:29:30Z order (a resume, then a stop, then a gate re-entered), with no bound through 12 s; the same
  look without the latch gives back (the old order); and a ready in flight.

## B375 — the bar from the menu and from the stream

- **From the menu:**
  - The 12-05 bar came at 1.01-1.02 s because the notice rides on the menu's 1-s poll.
  - Now, on a hub whose status says `inflight` (the line), the menu polls every **250 ms** while it owns the running game
    or its game is moving away. Otherwise it keeps the 1-s poll. `debug.privyhub.owner_poll=0` puts it back.
  - The bar is expected at about the told time (0.02-0.06 s) + ≤ 0.25 s + the poll's answer: about 0.3-0.5 s.
    **Not shown on a screen.** The cost is four polls a second from one device while it sits on its menu owning a game.
- **From the stream:**
  - When the watch reads a "moved" or "ended" notice, it sets `castClosingOnNotice` before the close is posted.
  - `maybeEnterLinkRecovery` returns at once from then on, so no link recovery, no `native-stream-desync`, and no
    "Reconnecting…" drawn over the closing screen.
  - **The close's own time** (12-05: asked at 0.48 s, gone at 1.22 s) is not changed. Its cause is in the activity's
    teardown, which this queue did not measure.

## B376 — a keyframe at the re-aim: it cannot be asked, and why

- **There is no keyframe to ask for.** The re-aim (`switch_warm.py` `_reaim_locked`, 412-448) sets the video's
  destination at the next packet that starts a keyframe (`KeyframeGate`). The encoder makes no keyframe on demand
  (`keyframe_request.py` 33; `-g` at `native_stream.py` 1425-1426; `gop_frames=15` at `native_stream_profiles.py` 145).
- **What the gate costs:** at most 250 ms (GOP 15 at 60 fps), 125 ms on average. That fits the measured 0.27-0.38 s
  against 0.14-0.18 s.
- **Why not force one:**
  - A restart to force one has a 287-318-ms output gap, longer than the wait it would save.
  - On a step down, the floor's splice is already a fresh encoder whose first frame is an IDR (`video_held_ms`
    194-222).
- **No hub code changed for B376.** "What you would change" in the reply names a way.

## B377

`SWITCH_3S_PROOF_TASK.md`: 43 lines inserted, none removed (`diff` with the copy taken before: 0 lines removed). It now
covers:
- the new suites;
- the plain word on the emulator: its decoder stalls on fresh starts too (3 of 5 lost), so it cannot judge the
  first-picture and resume stages or the three seconds; part two is where they are judged; part one judges the hub's
  stages, the bar, the tap, the give-backs, the fall-back's order and the casts to a cast-only device;
- screenshots from the emulator's own `screencap`, in a loop on the device;
- each fresh start beginning with the emulator back in its own stream;
- the refused pause by the process the hub's status names (RetroArch's runner, not RetroArch's own process);
- B373's and B374's lines to read;
- B372's cast-only scripted device (polls without `sw=1`);
- B372 not being a line;
- part two: Play on TV from the phone to the TV box first.

Not run.

## Tests and checks

**New tests:**
- Hub `tests/b372_tv_casts_and_stalls`: 11 tests, three runs, OK.
- JVM `B372TvCastsAndStallsTest`: 20 tests, three runs, OK. Each run was forced with `--rerun`; the timestamps differ.

**Mutations:** 13, each anchor matched once, each file restored and compared byte for byte.
- Hub: 3 of 3 caught: the old targets branch; no refusal; an unseen device refused.
- App: 9 of 10 caught: the resume latch, the ready-in-flight hold, the fall-back after the ask, the quiet bound, a frame
  after the ask, the give-way at 0, the give-way reset, the 250-ms poll, and the desync stop.
- The 10th, "no 2.5-s fall-back while asks remain", was not caught. That line was redundant: every path to it is
  already a WAIT under B370's rule, with the same quiet test. It was removed and replaced by a comment, then the tests
  were re-run.

**The whole JVM suite: 667 / 667,** after the last app change (647 + 20).

**Old hub suites that cover a changed file, once:** `b114_party_minigame_hang`, `b346_switch`, `b352_switch_fail_fast`,
`b356_switch_inflight`, `b357_switch_fast`, `b359_switch_three_seconds`, `b365_switch_last_seconds`, `client_contract`,
`b332_cast`, `b343_cast_targets`: all OK.

**The activity's wiring** (`castStallAsk`, the latch's place, the guard's place) is compiled but has no JVM test. Only
a device run shows it.

**Redact check:** run over every added line of `git diff HEAD` and over this queue's new files. It looked for
addresses, MACs, links, 16+-hex strings, home paths, the companion's port, SSIDs, keys, tokens, serials, e-mail
addresses and game file names. Result: nothing. Of 1,618 lines, the only hits were the word "SSID" in the
rules' own text (the prompt files and the queue).

## Rules kept

- No config, flag or drop-in of the live hub changed; no unit restarted.
- No adb to any device; nothing installed; no device APK built (JVM compile and tests only).
- No sudo, no nft; the Opal untouched; no pairing made or removed; no second companion; the emulator not started.
- Nothing reverted, stashed, reset, checked out or committed.
- The tests use made-up devices and games ("Living room", "Tablet", "Phone", "g-one").
