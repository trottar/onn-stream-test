---
memory_schema: 1
as_of: 2026-12-05
status: TASK HANDOFF — session A. NOT RUN. The proof of queue CZ (B356 a switch in flight, PRIVYHUB_SWITCH_INFLIGHT; B357 a faster switch, PRIVYHUB_SWITCH_SAVE_ASIDE / PRIVYHUB_SWITCH_ONE_CALL and the app's join ready gate) with the two waiting lines (PRIVYHUB_SWITCH_FAIL_FAST, PRIVYHUB_PS2_BOOT_WAIT) — part one with nobody at a TV, part two only at the user's "ready". Written by session B (queue CZ); the record is evidence/B356_SWITCH_INFLIGHT_AND_FAST_2026-12-05.md.
---

# SWITCH FAST PROOF — the game says it is moving, one join, a faster switch

Words to the user: "the TV box", "the tablet", "the phone", "a game", every wait with its length. Nothing about adb.

## Before anything
- The tree committed (the commit that holds queue CZ's work); outside 03:45-05:30Z; nobody playing.
- Only `privyhub-companion`, `privyhub-diag` and the session-review timer active. **Read the `PRIVYHUB_*` lines and
  write the count down** (twenty-five on 12-05; do not assume it). None of the five lines below in a kept drop-in.
- `tests/b356_switch_inflight`, `tests/b357_switch_fast`, `tests/b346_switch`, `tests/b352_switch_fail_fast`,
  `tests/b353_ps2_boot_wait` → OK; the JVM `B356SwitchInFlightTest`, `B351MenuFollowsOwnerTest`, `B352JoinOnceTest` → OK.
- **Slots 1-3 and the index hashed** (every slot 1-3 file of every system, the states folder, the index), written down.

## Part one — nobody at a TV
1. **ONE proof drop-in** `switch-fast-proof.conf`: `PRIVYHUB_SWITCH_INFLIGHT=1`, `PRIVYHUB_SWITCH_SAVE_ASIDE=1`,
   `PRIVYHUB_SWITCH_ONE_CALL=1`, `PRIVYHUB_SWITCH_FAIL_FAST=1`, `PRIVYHUB_PS2_BOOT_WAIT=1`; `daemon-reload`, **one
   restart while nobody plays**, the count read back (+5). The status read once: `cast.switch` says `inflight`,
   `save_aside`, `one_call`, `fail_fast`.
2. The emulator under queue CM's rules (headless, its own adb server and serial; the build from this commit, x86_64,
   test only; `logcat` kept in the scratch folder — the `switch mark` lines, now with `join_in_answer`) and one scripted
   second device, both under a test pairing (`paired_devices.json` copied first; removed at the end). No property set:
   the join's ready gate is on (three clean ticks).
3. **The four checks the last proof did not meet, each as written there** (each game ended Don't Save by its owner;
   the menu read by screenshots a quarter-second apart, never a REFRESH):
   - **1 / 3 — the bar.** The emulator on its menu with its own game's bar: the script's Switch here → "Playing on
     <script>" / SWITCH HERE **inside 1.5 s of `switch_started`**, both from the menu and from inside the stream; the
     script's take-over (launch with `take_over=1`) → the same **inside 1.5 s of its notice**. Twice each.
   - **5 — no stream on a game moving away.** The script presses Switch here and **holds its join** (no launch: the
     move stays open up to 45 s). On the emulator, the preview, the title, the game's page Resume, each tapped: the
     Switch here question or nothing, **never a stream screen**; then the script joins.
   - **10 — a refused stream closes itself with words inside two seconds.** Made producible: with the script's join
     held as above, the emulator's stream screen opened directly (`adb root`, then `am start` of
     `.streaming.NativeStreamActivity` with the extras the menu's own open passes — the companion host,
     `EXTRA_CAST_WATCH`, `EXTRA_CAST_SWITCH`; see its companion object): the hub answers its start `stream_not_owner`
     (the row `not_owner … moving=1`), the screen shows "This game is playing on <script>…" and closes **inside 2 s**.
     If the image refuses root: the emulator in its stream when the script presses Switch here — its heartbeat or ready
     answered `not_owner` closes it with words inside 2 s (`stream cannot start why=not_owner`). And **the restarted
     app:** the emulator's Switch here, `am force-stop` right after its `switch mark answer`, the app started again:
     its first poll's pickup (`switch: 1`) **not joined** ("cast join dropped: a switch this run did not press for"),
     **one `move_joined`** for the switch; the hub gives the game back at its bound, the script told with RESUME.
   - **17 — Don't Save after a failed switch.** The emulator's video port taken (the last proof's one-line listener)
     → `switch_join_failed` inside 2 s; the script ends Don't Save → the row `kept_dropped`, no recovery save in the
     index, and the emulator's next start of that game shows **no** "Recovery Save — The stream was lost…". The
     listener stopped.
4. **Twenty switches, ten each way** (the script ↔ the emulator, END → Switch here and the bar's SWITCH HERE mixed):
   the same table as `evidence/SWITCH_APP_PROOF_2026-12-05.md` — press → first device told (`switch_started`) → join
   (`switch_one_call`, or the app's `join_in_answer` mark; no separate launch call in the access log) → stream's start
   → first picture → game resumed (`cast_done`) — **beside the last proof's** (6.7-10.6 s press → resumed). Also
   per switch: `switch_kept` ms and `switch_resume_waited` ms (the game never resumed before its save: the rows' order).
   The emulator's own lost pictures (`resume_no_picture`) counted apart, not as the hub's.
5. **Every give-back** said with its row and the first device's RESUME working: the held join's bound (`cast_failed`
   45 s), the taken port (`switch_join_failed`), the refused stream; a failed kept save if one happens
   (`switch_kept ok=false`, "The hub couldn't keep the game to switch it…" with RESUME).
6. **A quick PS2 start twice** (`PRIVYHUB_PS2_BOOT_WAIT`, as the last proof's 15-16): the press after "ELF Loading",
   no "paused first", the load confirmed by picture; each ended Don't Save.
7. **The drop-in out**, unless the user's own words on the read line say to keep lines: moved to
   `~/privyhub_dropins_off/`, `daemon-reload`, one restart while nobody plays, the count back (twenty-five). **Kept
   line by line, each only by those words and only with its own check met**, as `CAST_ON_TASK.md` does it — each line
   its own drop-in (`switch-inflight.conf` ← checks 1/3, 5, 10, 17; `switch-save-aside.conf` ← told ≤ 0.5 s in all
   twenty, never resumed before `switch_kept`; `switch-one-call.conf` ← no launch call and one `move_joined` in all
   twenty; `switch-fail-fast.conf` ← 17's `switch_join_failed`; `ps2-boot-wait.conf` ← step 6), the proof drop-in
   out, one restart, the count moved once and said everywhere it is written. The test pairing removed (`cmp` with the
   copy). The emulator off, its adb server stopped. The hashes again: the same.

## Part two — only at the user's "ready" (about twenty minutes)
The three devices on builds from that commit: the TV box's by session A; the phone's and the tablet's through the
user's other chat. **The only gate: a game starts and shows a picture — no percent, no bar.** Then Switch here
**the phone → the tablet → the TV box → the phone**, each timed press → game resumed from the app's own `switch mark`
lines and the hub's rows, **the user's word after each**; on the device left behind, "Playing on <name>" by itself.
Every game ended Don't Save; the hashes the same.
