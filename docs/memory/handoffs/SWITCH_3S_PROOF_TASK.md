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
- **Queue DB (inserted):** also `tests/b365_switch_last_seconds` → OK and the JVM `B365SwitchLastSecondsTest` → OK. The
  emulator's test build is built from the commit that holds queue DB's work (B365's quiet read, B369's mark and tick,
  B370's fall-back are in the app). No new hub line: B366-B368 and the hub's half of B370 are under INFLIGHT and WARM.
- **Slots 1-3 and the index hashed** (every slot 1-3 file of every system, the states folder, the index), written down.
- **Queue DC (inserted):** also `tests/b372_tv_casts_and_stalls` → OK and the JVM `B372TvCastsAndStallsTest` → OK;
  the emulator's test build from the commit that holds queue DC's work (B373's stall ask, B374's bounds cancelled at
  the resume, B375's quarter-second menu poll and the stream's stop on the notice). **B372 has no line:** it is the kept
  PRIVYHUB_SWITCH's own fix and takes effect at the first restart below (a cast-only device listed as a target).
- **Queue DC (inserted) — a plain word on the emulator before anything is judged:** in the second proof its decoder
  stalled after its first frame on warm joins (20 of 22) **and on fresh starts too** (3 of the 5 step-4 fresh starts
  lost; others came back only at about 2.8 s). So **the emulator cannot judge the first-picture and resume stages, nor
  the three seconds**: part two, on the real devices at home, is where they are judged, and this task says so in its
  record. **Part one judges** the hub's stages (told, join, the start answered, the re-aim), the bar, the tap, the
  give-backs, the fall-back's order (B373 / B374) and the casts to a cast-only device (B372).
- **Queue DD (inserted):** also the JVM `B378SwitchCloseAndAsksTest` → OK (and `B321LineAndLedgerTest`, whose count
  of the decoder's closes is now four); the emulator's test build from the commit that holds queue DD's work (B378's
  close with no transition on a notice, B379's give-way at every ask, B380's 100-ms look). No hub change in queue DD.
- **Queue DE (inserted):** also the JVM `B383SwitchBarAndRebuildsTest` → OK; the emulator's test build from the
  commit that holds queue DE's work (B385 one decoder rebuild at a time, B383 the notice handed to the menu, B384 a
  `not_owner` in a move read as the notice). No hub change in queue DE.

## Part one — nobody at a TV
1. **ONE proof drop-in** `switch-3s-proof.conf`: `PRIVYHUB_SWITCH_INFLIGHT=1`, `PRIVYHUB_SWITCH_SAVE_ASIDE=1`,
   `PRIVYHUB_SWITCH_ONE_CALL=1`, `PRIVYHUB_SWITCH_WARM=1`; `daemon-reload`, **one restart while nobody plays**, the count
   read back (+4). The status once: `cast.switch` says `fail_fast`, `inflight`, `save_aside`, `one_call`, `warm`.
2. The emulator under queue CM's rules (headless, its own adb server and serial; this commit's x86_64 test build;
   `logcat` to the scratch folder, **restarted with `-T` from the gap after any `adb root`**, which ends it) and one
   scripted second device, both under a test pairing (`paired_devices.json` copied first). No property set (the warm
   gate on: two clean ticks; `debug.privyhub.warm_gate=0` is three).
   **Queue DB (inserted):** `debug.privyhub.warm_tick_ms` not set either (a warm join's gate ticks every 250 ms;
   `500` puts it back). Each start's lines from the emulator's logcat: `switch warm start: the gate ticks every 250 ms`,
   `switch mark first_frame ms_since_open=… ms_since_answer=… warm=…`, `switch mark ready_sent … ms_since_first_frame=…`.
   **Queue DC (inserted):** `debug.privyhub.stall_ask` and `debug.privyhub.owner_poll` not set either (both on). New
   lines: `switch join stall: keyframe asked at once since_answer_ms=… output_age_ms=… ask=… decoder_may_give_way=…`
   and `switch join resumed: its bounds cancelled`. **Screenshots from the emulator's own `screencap`**, in a loop run
   on the device (0.25 s apart), never a loop on the hub (0.45 s, and one cost a picture on 12-05).
   **Queue DD (inserted):** `debug.privyhub.notice_close`, `debug.privyhub.ask_give_way` and
   `debug.privyhub.join_look_ms` not set either (all on; `join_look_ms=250` puts the gate's tick back). New line:
   **Queue DE (inserted):** `debug.privyhub.one_rebuild`, `debug.privyhub.hand_notice` and
   `debug.privyhub.not_owner_notice` not set either (all on; each `0` puts queue DD's app back). New lines:
   `decoder rebuild resets=N codecs_alive=N one_at_a_time=true`, `decoder rebuild waits why=…`, `switch close on
   notice: handed to the menu kind=…`, `switch bar from the handed notice: …`, `stream not_owner: the notice read
   first`, `stream not_owner read as the notice why=moving`.
   `switch close on notice: no transition`.
3. **The two in-flight checks that failed, as written in `SWITCH_FAST_PROOF_TASK.md` 3:** **1 / 3 the bar** — the
   script's Switch here → "Playing on <script>" / SWITCH HERE **inside 1.5 s of `switch_started`, over the paused
   picture** (a screenshot shows the label on the picture), from the menu and from inside the stream, and after the
   take-over's notice; twice each. **5 the tap** — the script's join held; the preview, the title, the game page's
   Resume tapped: **"It's moving to <script>." and nothing else**, never a stream screen; no `not_owner
   call=native-stream-start` row (a `switch_refused reason=moving` row if a press reached the hub).
   **Queue DE (inserted) — the tap, named:** the game page's Resume can no longer be reached while the game moves
   (proof 5), so **the tap is the game's row in the game list**: tapped while the script's join is held, it answers
   at once with "It's moving to <script>." and opens no game page and no stream screen; the preview and the title as
   above.
   **Queue DB (inserted) — the bar timed three ways, each apart, twice each, from `switch_started` (or the take-over's
   `switch_started by=take_over`) to the emulator's bar on its menu (a screenshot's time) — ≤ 1.0 s each:**
   (a) **from the menu** (the emulator on its menu, the script's Switch here); (b) **from inside the stream** (the
   emulator's stream open): its stream screen closes on "Moved to <script>" — logcat `switch quiet read age_ms=…`
   then the screen's finish — and **never "Reconnecting…"** (a screenshot every 0.25 s from the press to the bar);
   (c) **after a take-over**: the script's `launch take_over=1` of the running game: the rows `switch_started
   by=take_over`, `switch_paused`, `warm_hold`, `switch_one_call by=take_over ok=true`; **no `ownership_taken` row**;
   the launch's answer has `cast_joined` and `take_over: switch`. Once, a take-over of **another** game: the question's
   path as before (`ownership_taken`, the emulator's game ended with words), not a switch.
   **Queue DC (inserted):** (a) **from the menu**: the menu now polls every 250 ms while it owns the game (B375), so
   the bar is expected at about 0.3-0.5 s, not 1.01-1.02; (b) **from inside the stream**: after `switch quiet read`,
   no "Reconnecting…" in any screenshot and **no `native-stream-desync` from the emulator** in the access log after
   the notice was read (B375: the desync check stops on it); the close's own time (12-05: 0.48 → 1.22 s) written down.
   **Queue DD (inserted) — B378's check:** (b) **from inside the stream, twice, the bar ≤ 1.0 s** from
   `switch_started`, **with the close's own time written down** (from the close asked — logcat `switch close on notice:
   no transition` — to the first frame of the menu; the window's close transition ran 1.13 s and 0.54 s in proof 3 and
   is expected to be gone). Only this run shows it: the JVM tests cover which closes are "on a notice", not the time.
   **Queue DE (inserted) — B383's check:** after each close on a notice, **the menu's first frame already has the bar**
   ("Playing on <script>" / SWITCH HERE) — the first on-device screenshot after the close, not the one 0.29-0.36 s
   later at the menu's own status read; logcat `switch bar from the handed notice: moved last_status=true` before the
   menu's first frame. The bar then stays (the next read confirms it). Only this run shows the frame.
   **Queue DE (inserted) — B384's check:** in no move does the moving device show "This game is playing on <name>, so
   it can't open here…"; a `stream cannot start why=not_owner` in the moment of a move is now `stream not_owner: the
   notice read first` followed by the close on the notice ("Moved to <name>"). Count each.
4. **Twenty switches, ten each way** (END → Switch here and the bar mixed), the last proof's table **beside the
   budget, stage by stage**: told (`switch_started` `told_ms`; ≤ 0.3 s) · join (`switch_one_call` ms with its parts
   `status_ms`, `pads_ms`, `pads=reaimed`; ≤ 0.3 s) · the stream reaching the second device (`warm_start` `reaim_ms`,
   and the access log's `native-stream-start`; ≤ 0.3 s) · first picture (≤ 1.0 s) · game resumed (`cast_done`; ≤ 1.0 s
   after the picture) · **press → resumed (≤ 3.0 s)**. **The warm rows on every one:** `switch_paused` (`stream=held`,
   `stop_ms`), `warm_hold`, `warm_start` (`warm` true, or false with its `why`), `warm_floor` (`in_place`, ms). The
   emulator's own lost pictures counted apart. Say which stages met their budget and which did not, with the numbers.
   **Queue DB (inserted):** **each switch goes to the device not holding the game** — Switch here pressed on the
   holder is refused `owned_here` and is not one of the twenty (session A's first rounds did this). **The table gains
   a column, first picture by the app's own mark**: `switch mark first_frame ms_since_answer` (the emulator's; the
   script's picture by its own first packet), and **picture → resumed** from `ready_sent ms_since_first_frame` beside
   `cast_done`. **The warm rows now say more:** `warm_start` `floor_step` (`none`, `down_held` — the video held until
   the floor's keyframe — or `up_after_resume`), `target_kbps` and `levels` (the second device's path: 5000-7000 on a
   LAN; 4000-7000 to an overlay address with PRIVYHUB_REMOTE_LADDER); `warm_floor` `video_held_ms` and `video_gate`
   (`keyframe`; `bound` = no keyframe in 3 s). Never a `warm_floor` with `from_kbps` 4000 and `ok=false` on a LAN.
   **Five fresh starts on the emulator, beside the warm ones:** five times, the emulator's stream closed from its own
   game (Back: the game paused), then its Resume: a fresh start (no `warm_start` row); each counted with the same rule
   for a lost picture (no picture by 3 s, or the picture stopping before the resume), so the emulator's losses on warm
   and fresh starts are set side by side in the table.
   **Queue DC (inserted):** **each of the five fresh starts begins with the emulator back in its own stream** (its
   game resumed and its picture moving, by a screenshot) before its Back — not from a switch's leftover state.
   **B373, on every warm join that stalls after its first frame:** `switch join stall: keyframe asked at once` at
   about 0.5 s of quiet (never the 2.5-s `no picture … a fresh start` while asks remain); then either the picture back
   (no fall-back; `resume watch: picked up` and a decoder reset in the report's `resume_watch`) or `… a fresh start`
   1.0 s after the ask, at the earliest. Write down, for each, the ask's time and what followed. The hub's
   `warm_floor` still says `video_gate=keyframe`; the encoder makes no keyframe on the ask (none is asked of it).
   **Queue DD (inserted) — B379's and B380's lines to read:** every `switch join stall: keyframe asked at once` says
   **`decoder_may_give_way=true`, the second ask of a join too** (proof 3: all four fall-backs followed a second ask
   with `false`); a `… a fresh start` only after an ask with no frame inside 1.0 s. The ask's `output_age_ms` **500-599**
   (the join looked at every 100 ms; proof 3 on the gate's 250-ms tick: 509-751). Write down each ask's
   `output_age_ms`, its `ask=` number, its `decoder_may_give_way` and what followed.
   **Queue DE (inserted):** **the ask's band is 500-600 ms** (proof 5: three asks read 600 exactly).
   **Queue DE (inserted) — B385's lines to read:** after each ask, **each `decoder rebuild` comes after the decoder it
   replaces was released** (no `decoder rebuild waits for the release` left unanswered; `codecs_alive=1` at each
   build: the new one only) and **at least 300 ms after the one before it unless that one showed a frame**; no burst of three inside
   0.1 s; **no `MediaCodec: Released by resource manager` inside an ask's rebuilds** (proof 5: six). Write down the
   rebuilds per ask (still 3 at most, 2 asks a join) and their spacing.
5. **Every give-back** with its row and the first device's RESUME working: the held join's bound (`cast_failed` 45 s;
   then `warm_hold_ended` at 50 s and the next start fresh), the taken port (`switch_join_failed`), a refused pause
   (`switch_refused reason=pause_failed` with RESUME), a failed kept save if one happens. Every game ended Don't Save.
   **Queue DB (inserted) — how to make a refused pause:** RetroArch stopped for 3 s (`kill -STOP` on its process, the
   other device's Switch here pressed inside those 3 s, then `kill -CONT`), as session A did on 12-05 at 19:26:09Z; the
   game plays on after it. **B370's two, if the emulator loses a warm picture:** the app's `switch warm join: no
   picture in … ms; a fresh start` at 2.5 s, then a second `native-stream-start` from it answered fresh (no
   `warm_start` row) inside the same switch (the move still open; `cast_done` at its picture); if that start has no
   picture by 6 s: `stream cannot start why=no_picture`, `switch_join_failed`, the script told with RESUME at once —
   never the 45-s `cast_failed`. Each with its times; say plainly if the emulator lost no warm picture (then neither
   was shown).
   **Queue DC (inserted):** **the process to stop for a refused pause is the one the hub's status names**
   (`active_source.pid`: RetroArch's runner). Stopping RetroArch's own process lets the pause through (no
   `pause_failed`: not a refused pause). **B374:** after `switch join resumed: its bounds cancelled`, no `no picture`
   line, no `stream cannot start why=no_picture` and no `switch_join_failed` for that switch, even when the picture
   stops later and the stream reconnects (12-05 21:29:30Z gave a moved game back at the 6-s bound).
   **Queue DD (inserted):** the process to stop for a refused pause is the **`pid` of `/plugins/games/status`**
   (in proof 3 `/status` `active_source` was empty), read just before the `kill -STOP`.
   **B372, the casts to a cast-only device:** a second scripted device paired under the test pairing, whose polls
   **never say `sw=1`** (its setting on, on its menu). From the script's switch-aware device: `cast-targets?all=1`
   lists it among `targets` with `switch: 0` and nowhere "needs updating"; **Play on** it (`cast-request` → its poll's
   pickup → its launch with `cast=` → `cast-answer started` → "Started on <name>.") and **Move to** it (`cast-move` →
   its pickup → its launch → its `native-stream-ready` → `cast_move` `done`) as on 12-04; its own `cast-switch`
   refused `needs_update` with the words, nothing paused (no `switch_paused` row). Each ended Don't Save.
   **Queue DD (inserted):** **after the last restart, the cast-only scripted device's poller is started again
   before `cast-targets?all=1` is read** (a restarted hub lists a device only once it has polled again).
6. **The drop-in out**, unless the user's own words on the read line say to keep lines: moved to
   `~/privyhub_dropins_off/`, one restart while nobody plays, the count back. **Kept line by line, each only by those
   words and only with its own check met** (each its own drop-in, the count moved once everywhere it is written, as the
   last proof did): `switch-inflight.conf` ← 3's bar and tap; `switch-save-aside.conf` ← told ≤ 0.3 s in all twenty,
   never resumed before `switch_kept` (and only with INFLIGHT); `switch-one-call.conf` ← one `move_joined`, no launch
   call, `pads=reaimed` in all twenty (and only with INFLIGHT); `switch-warm.conf` ← every switch of a warm pair
   `warm_start warm=true`, each fall-back with its `why`, no picture lost that a fresh start would have shown (and only
   with SAVE_ASIDE). The test pairing removed (`cmp` with the copy); the emulator off, its adb server stopped; the
   hashes again: the same.
   **Queue DB (inserted): a line is kept only when the user's own words on the read line name it, and only with its
   own check met in this run, each check apart:** INFLIGHT ← the bar ≤ 1.0 s in all three ways of 3 (from the menu,
   from inside the stream, after the take-over) and the tap; SAVE_ASIDE ← told ≤ 0.3 s in all twenty and never resumed
   before `switch_kept`; ONE_CALL ← one `move_joined`, `pads=reaimed`, no launch call; WARM ← every warm pair's
   `warm_start warm=true`, no `warm_floor ok=false`, and the emulator's warm losses no more than its five fresh ones.
   Anything not met, or not named: out, with the number that missed.
   **Queue DC (inserted):** B372 is not a line and is not taken out with the drop-in: it stays with the kept
   PRIVYHUB_SWITCH from its first restart. Its check (5's casts to a cast-only device) is still written down.
   **Queue DD (inserted) — WARM's last check moves to part two.** "The emulator's warm losses no more than its fresh
   ones" cannot be judged on this emulator (queue DC's own word: its decoder stalls). **Part one keeps WARM's other
   parts:** `warm_start warm=true` on every warm pair, and no `warm_floor ok=false`. **Part two, on the real devices,
   judges the last part: no warm switch loses a picture.** A line is still kept only by the user's own words on the
   read line, and only with its own checks met.

## Part two — only at the user's "ready" (about twenty minutes)
**Queue DB (inserted):** each device's `switch mark first_frame` and `ready_sent` lines are read with the hub's rows;
a warm join that falls back (B370) is timed as one switch, its fresh start inside it.
**Queue DD (inserted) — WARM's last part, judged here:** no warm switch loses a picture (none with no picture by
3 s, none whose picture stops before the resume and is not back by the ask; any `… a fresh start` is counted as a
loss). WARM is still kept only by the user's own words, and only with this and part one's WARM parts met.
**Queue DE (inserted) — the rebuilds on each real device:** for the phone, the tablet and the TV box, the count of
`decoder rebuild` lines per ask (and per join), their spacing, any `decoder rebuild waits` line, and **any
`Released by resource manager` line** (a real device has few hardware decoder slots: one there is a finding, said
with its time and what the picture did).
**Queue DC (inserted):** **here, not on the emulator, the first picture, the resume and the three seconds are
judged.** Before the switches, **Play on TV from the phone to the TV box** once (the user's 12-04 case, refused since
PRIVYHUB_SWITCH went on): the TV box listed, the game started there; then Move to the TV box once. Each device's
`switch join stall` lines read with the rest: on a real device a stall after the first frame is expected rarely; if
one happens, the ask's time and what followed, as on the emulator.
The three devices on builds from that commit (the TV box's by session A; the phone's and the tablet's through the
user's other chat). **The only gate: a game starts and shows a picture — no percent, no bar.** Then Switch here **the
phone → the tablet → the TV box → the phone**, each timed stage by stage against the budget above from the app's
`switch mark` lines and the hub's rows (warm or fresh, and why), **the user's word after each**.
