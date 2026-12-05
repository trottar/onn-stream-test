---
memory_schema: 1
as_of: 2026-12-05
status: TASK HANDOFF — session A. NOT RUN. The proof of queue DA (B359 the bar and the tap under PRIVYHUB_SWITCH_INFLIGHT; B360 the notice first under PRIVYHUB_SWITCH_SAVE_ASIDE; B361 the join's pads re-aimed under PRIVYHUB_SWITCH_ONE_CALL; B362 the stream kept warm under the new PRIVYHUB_SWITCH_WARM; B363 the app's warm gate) against the user's three seconds — part one with nobody at a TV, part two only at the user's "ready". Written by session B (queue DA); the record is evidence/B359_SWITCH_THREE_SECONDS_2026-12-05.md.
---

# SWITCH 3 S PROOF — a switch held to its budget, stage by stage

Words to the user: "the TV box", "the tablet", "the phone", "a game", every wait with its length. Nothing about adb.

## Before anything
- The tree committed (the commit that holds queue DA's work); outside 03:45-05:30Z; nobody playing; only
  `privyhub-companion`, `privyhub-diag` and the session-review timer active. **Read the `PRIVYHUB_*` lines and write the
  count down** (twenty-seven on 12-05; do not assume it); none of the four lines below in a kept drop-in.
- `tests/b359_switch_three_seconds`, `b356_switch_inflight`, `b357_switch_fast`, `b346_switch`, `b352_switch_fail_fast`
  → OK; the JVM `B359SwitchThreeSecondsTest`, `B356SwitchInFlightTest`, `B238BuildIdentityTest` → OK.
- **Slots 1-3 and the index hashed** (every slot 1-3 file of every system, the states folder, the index), written down.

## Part one — nobody at a TV
1. **ONE proof drop-in** `switch-3s-proof.conf`: `PRIVYHUB_SWITCH_INFLIGHT=1`, `PRIVYHUB_SWITCH_SAVE_ASIDE=1`,
   `PRIVYHUB_SWITCH_ONE_CALL=1`, `PRIVYHUB_SWITCH_WARM=1`; `daemon-reload`, **one restart while nobody plays**, the count
   read back (+4). The status once: `cast.switch` says `fail_fast`, `inflight`, `save_aside`, `one_call`, `warm`.
2. The emulator under queue CM's rules (headless, its own adb server and serial; this commit's x86_64 test build;
   `logcat` to the scratch folder, **restarted with `-T` from the gap after any `adb root`**, which ends it) and one
   scripted second device, both under a test pairing (`paired_devices.json` copied first). No property set (the warm
   gate on: two clean ticks; `debug.privyhub.warm_gate=0` is three).
3. **The two in-flight checks that failed, as written in `SWITCH_FAST_PROOF_TASK.md` 3:** **1 / 3 the bar** — the
   script's Switch here → "Playing on <script>" / SWITCH HERE **inside 1.5 s of `switch_started`, over the paused
   picture** (a screenshot shows the label on the picture), from the menu and from inside the stream, and after the
   take-over's notice; twice each. **5 the tap** — the script's join held; the preview, the title, the game page's
   Resume tapped: **"It's moving to <script>." and nothing else**, never a stream screen; no `not_owner
   call=native-stream-start` row (a `switch_refused reason=moving` row if a press reached the hub).
4. **Twenty switches, ten each way** (END → Switch here and the bar mixed), the last proof's table **beside the
   budget, stage by stage**: told (`switch_started` `told_ms`; ≤ 0.3 s) · join (`switch_one_call` ms with its parts
   `status_ms`, `pads_ms`, `pads=reaimed`; ≤ 0.3 s) · the stream reaching the second device (`warm_start` `reaim_ms`,
   and the access log's `native-stream-start`; ≤ 0.3 s) · first picture (≤ 1.0 s) · game resumed (`cast_done`; ≤ 1.0 s
   after the picture) · **press → resumed (≤ 3.0 s)**. **The warm rows on every one:** `switch_paused` (`stream=held`,
   `stop_ms`), `warm_hold`, `warm_start` (`warm` true, or false with its `why`), `warm_floor` (`in_place`, ms). The
   emulator's own lost pictures counted apart. Say which stages met their budget and which did not, with the numbers.
5. **Every give-back** with its row and the first device's RESUME working: the held join's bound (`cast_failed` 45 s;
   then `warm_hold_ended` at 50 s and the next start fresh), the taken port (`switch_join_failed`), a refused pause
   (`switch_refused reason=pause_failed` with RESUME), a failed kept save if one happens. Every game ended Don't Save.
6. **The drop-in out**, unless the user's own words on the read line say to keep lines: moved to
   `~/privyhub_dropins_off/`, one restart while nobody plays, the count back. **Kept line by line, each only by those
   words and only with its own check met** (each its own drop-in, the count moved once everywhere it is written, as the
   last proof did): `switch-inflight.conf` ← 3's bar and tap; `switch-save-aside.conf` ← told ≤ 0.3 s in all twenty,
   never resumed before `switch_kept` (and only with INFLIGHT); `switch-one-call.conf` ← one `move_joined`, no launch
   call, `pads=reaimed` in all twenty (and only with INFLIGHT); `switch-warm.conf` ← every switch of a warm pair
   `warm_start warm=true`, each fall-back with its `why`, no picture lost that a fresh start would have shown (and only
   with SAVE_ASIDE). The test pairing removed (`cmp` with the copy); the emulator off, its adb server stopped; the
   hashes again: the same.

## Part two — only at the user's "ready" (about twenty minutes)
The three devices on builds from that commit (the TV box's by session A; the phone's and the tablet's through the
user's other chat). **The only gate: a game starts and shows a picture — no percent, no bar.** Then Switch here **the
phone → the tablet → the TV box → the phone**, each timed stage by stage against the budget above from the app's
`switch mark` lines and the hub's rows (warm or fresh, and why), **the user's word after each**.
