# Known issues and deferred work

as_of: 2026-11-07. Open items only. The closed and superseded sections were moved verbatim on 2026-11-03 to
`docs/memory/archive/docs/KNOWN_ISSUES_CLOSED_2026-11-02.md` (with the B-queue / CL-B chronology that had grown under LAN-R1); their text is unchanged there.
Sections below keep their text unchanged and their order.

## Open items

One line per open item: date — item — status — where it lives.

**Sections below (file order):**
- 2026-12-09 — Queue DT B451, **no arrow and no " >" on any tile** (in the tree, not committed; `evidence/B451_NO_ARROW_ON_TILES_2026-12-09.md`). Behind `debug.privyhub.tiles_plain` (on unless `0`; only with the look and the even tiles): queue DS's arrow not drawn, its width back to the name; Live's channel lists' group headings also drawn without the "  >"; the text, what is heard, the order and the title's " > " unchanged; `0` = queue DS's tiles. Built for no device; the hub needs nothing (37 lines). Open: nothing seen on a device.
- 2026-12-09 — Queue DS B449-B450, **the tiles line up; the raised surfaces' gradient** (in the tree, not committed; `evidence/B449_TILES_EVEN_AND_GRADIENT_2026-12-09.md`). App only, with the look on: B449 behind `debug.privyhub.tiles_even` (every tile of a screen one height, rows aligned at their top where they sat on the first baseline, words from one left inset, a list's arrow at the right edge, a name cut past two lines; the text unchanged); B450 behind `debug.privyhub.look_gradient` (tiles, rows, the card and frame, the boxes and the sheet lit from the top left with the queue's stops, the background's lift; drawables only, dithered). Each `0` = build 307ff5b8. Built for no device; the hub needs nothing (37 lines). Open: nothing seen on a device (the grid's real layout, the gradient, banding); Live's channel result lists left as they were (one column, rows of up to four lines; back to the chat); the warning red is 4.08 / 3.45 on the lightest corners of a box / focused tile (not drawn there by the look; not a gate).
- 2026-12-09 — Queue DR B448, **the row names the game or the movie, and so does its menu's title** (in the tree, not committed; `evidence/B448_ROW_NAMES_THE_THING_2026-12-09.md`). App only, the first way (no new call, no hub change): the game's name from the status's `game.title` the app already reads, a movie's from its own catalog matched to the hub's hash; behind `debug.privyhub.row_name` (on unless `0`; `0` = queue DQ's row and title). Built for no device; the hub needs nothing (no line, no restart, 37 lines); nothing installed. Open: nothing seen on a device (the words, the fit at the narrowest phone in Inter, the title's two lines); a moved movie's name on the receiving device's own card not checked against the row's; a movie outside the catalog keeps today's words; the index's one-time cost on the TV box not measured; an open menu keeps its title until opened again.
- 2026-12-09 — Queue DQ B439-B447, **the look: icon, banner, dark always, the palette, Inter, the wordmark, the TV's highlight, the rows, boxes, lists and between-screens** (in the tree, not committed; `evidence/B439_THE_LOOK_2026-12-09.md`). App only, behind `debug.privyhub.look` (on unless `0`; `0` = drawn as before), except the launcher icon, the TV banner and Inter's licence (the build's). Built for no device; the hub needs nothing (no restart, 37 lines); nothing installed. Open: nothing seen on a device (the look, the TV's focus as drawn, the label on the narrowest phone, the handhelds' sheet); the restyling walk runs at every layout of the menu and its cost on the TV box is not measured; the row's menu title stays one line (the thing's own name is not on the row without a new call); no kind line under a tile's name and no spacing for lines between groups; the concept's four tiles in a row not drawn (the TV grid is 3 columns today); Inter's licence is on the licences screen only in a build carrying the overlay library (else the asset alone); the stream screen's prompts and the handheld game screen keep the system face.
- 2026-12-08 — Queue DP B433-B438, **the TV box's starts and menu; the phone's path** (in the tree, not committed; `evidence/B433_TV_STARTS_AND_PHONE_PATH_2026-12-08.md`). App: a join says ready at its first picture (`debug.privyhub.join_first_picture`); a screen told its game moved sends nothing more for it (`debug.privyhub.switch_quiet`); the beat's connection changes per reader, other VPN / wifi and mobile, the processor's share by thread and the stream threads left on the menu (`device_health`); the movie report's start stages (`movie_report`) and the index kept 64 KB earlier (`movie_move`). Hub (`device_diag.py`, `movie_move.py`, `rows_more.py`): a movie record keeps its changes, every row's Stop / Restart has its told row, one access row a line. Built for no device; **the hub needs the companion's restart** (no new line, 37 stay); nothing installed. Open: nothing shown on a device; not singled out: the TV box's 4.3 s between its movie's head and its index, its menu's steady 11-20% of a core with its own connection up, why the phone's direct path lapses, and which press waited 7-12.6 s on the phone (no tap time limit or retry built).
- 2026-12-08 — Queue DO B431 / B432, **a game ended from another device's row closes cleanly where it played; a row's Load works on a playing game** (in the tree, not committed; `evidence/B431_REMOTE_END_TEARDOWN_2026-12-08.md`). Hub (`remote_end.py`, `row_load.py`, `switch.py`, the games plugin) and app, under PRIVYHUB_MOVIE_MOVE / `debug.privyhub.movie_move`: the playing device is told "Game ended from <name>" on its stream screen's own read and the stop held until it acknowledges or 1.5 s; a row's Load pauses, loads, checks and resumes. Built for no device; **the hub needs the companion's restart** (no new line, 37 stay); nothing installed. Open: nothing shown on a device (the TV box's close with no "Reconnecting", the ack's real time, the words, the pads at the close, the load's picture check with the stream running, a held button across the resume); an older build is still ended as today (never told); the 10-s tap at 20:24 read as two 5-s connect time-outs (a moment with no path to the hub), not fixed.
- 2026-12-08 — Queue DN B430, **the rows hold still** (in the tree, not committed; `evidence/B430_ROWS_HOLD_STILL_2026-12-08.md`). Cause: queue DM's card-leaves path ran at every poll while a game played elsewhere and blanked the rows' compare, so every row was made again once a second (the TV's focus jumped off the row; a handheld's press could be lost). Built for no device, app only under `debug.privyhub.movie_move`; the hub needs nothing (no restart, 37 lines); nothing installed. Open: the TV's focus held across polls, the focus to the next row or STOP, a finger's press across a poll and the new `focus_moved` counter shown on no device; the rows' reorder path tested in the plan only; an open row's menu still closes if the holder's shown name changes.
- 2026-12-08 — Queue DM B429, **NOW PLAYING only where it plays; the row's menu; Move to gone from END and STOP** (in the tree, not committed; `evidence/B429_NOW_PLAYING_ONLY_WHERE_IT_PLAYS_2026-12-08.md`). Built for no device; the live hub unchanged (needs the companion's restart; no new line, it runs under PRIVYHUB_MOVIE_MOVE); nothing installed. Open: there is no way to push a playing game or movie away from the device playing it (the user's choice: go to the other device, its row, Switch here); Switch here from a row is two presses (the user's choice); a row's Save of a game that is running, not paused, is new (the hub's save has no pause check; not shown on the real hub); a row's Restart does nothing for a stream that is not a movie file; queue DJ's STOP box, the END box's Move to and the hub's Move to fast path stay in the code, unused when offered, and the targets read while a movie plays still runs; the top row's STOP on a device not playing the game still shows B346's words and ends nothing; the TV's first focus in the menu and everything on screen shown on no device.
- 2026-12-08 — Queue DL B428, **a movie onto the TV box: never given back while it is starting, and starting sooner** (in the tree, not committed; `evidence/B428_MOVIE_TO_TV_2026-12-08.md`). Built for no device; the live hub unchanged (needs the companion's restart; no new line, it runs under PRIVYHUB_MOVIE_MOVE); nothing installed. Open: the TV box's 1.9-3.9 s with no read after the movie's index (the first start in a sitting the slowest), read as the player's parse, is not taken out and not proven (needs the TV box's own trace); why the player re-reads from 760 bytes before the index is not found; the index read ahead needs the movie in the device's own catalog (the hub does not hand its file on the menu line); a player prepared on the menu as a target not built (memory on a 1.9 GB box); the running process's queue DI hub code is unsettled (it started after DI's commit, DK's record says it lacks it); nothing shown on a device.
- 2026-12-08 — Queue DK B424-B427, **from the second sitting: Move to as fast as Switch here, "TV" not "client", the phone's late taps, one switch banner** (in the tree, not committed; `evidence/B424_MOVE_TO_FAST_2026-12-08.md`). Built for no device; the live hub unchanged (B424 needs the companion's restart; B425's hub words need the new line PRIVYHUB_CLASS_NAMES=1); nothing installed. Open: a Move to more than 50 s after its device left the game is still cold; the TV box's first stream in its app still takes about 5 s more than later ones (first IDR, audio wait, the gate's clean ticks; the decoder warm-up takes on the first only, unmeasured); a movie's 5.8 s to the TV is not changed (about 8 MB read before any picture); with the hub line off the owner's name and the hub's sentences keep the default name; why the phone's path changed relayed/direct about once a minute (17:25-17:30) is not found; the phone's failed reads and press waits then were not counted (counted from this build); nothing shown on a device.
- 2026-12-08 — Queue DJ B423, **a movie's Move to inside its STOP box** (in the tree, not committed; `evidence/B423_MOVIE_STOP_BOX_2026-12-08.md`). Built for no device; no hub change; nothing installed. Open: the box, its first focus on the TV and its closing by itself are shown on no device; STOP's box uses the targets read at most 10 s before (a device that became able since is not in it); B403's `MovieStopControls.controls()` is no longer drawn (left for its test); queue DI's hub part still waits for the companion's next restart.
- 2026-12-08 — Queue DI B417-B422, **from the first sitting: a movie moves like a game** (in the tree, not committed; `evidence/B417_MOVIE_LIKE_A_GAME_2026-12-08.md`). Built for no device; the live hub unchanged (its hub part needs the companion's next restart); nothing installed. Open: the TV box's own connection is never started while the Tailscale app is up and the hub answers (the opposite of the 12-06 rule; the user's decision, not changed); `conn_fallback` stays off on the TV class; what took the handheld's window for 9.1 s on 12-08 is not found (B420 closed the pad re-creation path only); the TV box reads a movie at 13-16 Mbit/s (every movie, about 5 s to the first picture); a movie's one-TV Move to says the TV's name where a game's says "TV"; nothing shown on a device.
- 2026-12-08 — Queue DH B407-B416, **the trip's fixes: moving a game and a movie between real devices** (in the tree, not committed; `evidence/B407_TRIP_FIXES_2026-12-08.md`). Built for no device; the live hub unchanged; nothing installed. Open: B407's 12-07 card that would not rejoin after a failed resume — cause not found (no app log); B408's redraw covers the notices only, not other dialogs, and a games page that failed to load still needs REFRESH; `/status` still waits on the overlay's network check when its cache is old (B410 took it out of a start only, under PRIVYHUB_START_LOCAL); two device reports saved in the same millisecond become one file (older than DH); B412's link watch written, not installed; MOVE_ON_TASK not run; nothing shown on a device.
- 2026-12-06 — Queue DG B397-B406, **a proof that stops itself, the proof's fixes, a hub that heals itself** (in the tree, not committed; `evidence/B397_SELF_STOP_AND_FIXES_2026-12-06.md`). Built for no device; the live hub unchanged; nothing installed. Open: B405's self-heal (`tools/hub_selfheal.py`, unit and timer) is written, not installed — the user's own paste installs it as a dry run, a second makes it act; its link bounce and network restart are not held for a busy device; the hub's network card: ASPM is held by the BIOS (no safe OS change), flow control on, EEE enabled but inactive — hardening by hand is the user's choice; B397's guard (`tools/proof_guard.py`) is never run against a live proof, and cannot stop a hung hub, a guard killed and not restarted, or anything not registered; B402's 3 s, B399's buffer rule, B403's button and B404's minute beat are shown only on devices (`handoffs/MOVE_ANYTHING_PROOF_TASK.md`, amended, not run); `conn_fallback` is now off by default on the TV class; a queue-DF app build still sends a movie's fields in the URL; under SAVE_ASIDE a failed move's kept save is not offered at a next start; the hub's `/status` answered in 9-10 s while the outside was lost (not looked into); the `privyhub_tv.db was leaked` line (an unclosed `TvRepository` per activity, older than queue DF) stays.
- 2026-12-06 — Queue DF B388-B396, **a game and a movie move between devices; the diagnostics of a bad night** (in the tree, not committed; `evidence/B388_MOVE_ANYTHING_AND_DIAGNOSTICS_2026-12-06.md`). Built for no device; the live hub unchanged. Open: B390 (a pull from an older build refused at once in words) takes effect only at the companion's next restart; the 06:54Z PS2 recovery save (about 3 h newer than its own SAVE) is still on disk in slot 8 with no index, so nothing offers it, and any PS2 recovery or a move's kept save overwrites it; B394's 3 s and place, B391's cost on the TV box and B395's change on a device are shown only by `handoffs/MOVE_ANYTHING_PROOF_TASK.md` (not run); B392 sends no user Retry; B395 keeps its own node running while the fallback carries; `b306_onn_own_connection` fails on HEAD (an old pin text).
- 2026-12-05 — Queue DE B383-B387, **one decoder rebuild at a time; the bar on the menu's first frame; the right words on a switch away** (in the tree, not committed; `evidence/B383_SWITCH_BAR_AND_REBUILDS_2026-12-05.md`). The app only, built for no device. A keyframe ask no longer rebuilds the decoder three times inside 0.1 s. A rebuild waits until the decoder it replaces has finished its own release. The next rebuild of the same ask waits for a first frame or 300 ms (`debug.privyhub.one_rebuild`). A close on a "moved" or "ended" notice hands the notice to the menu, which draws the bar from it before its first frame (`debug.privyhub.hand_notice`). A `not_owner` answer reads the hub's notice first, so a move shows "Moved to <name>", not "can't open here" (`debug.privyhub.not_owner_notice`). **Still open:** only a device run shows the menu's first frame and what a real device's codecs do. The media server's own release can lag the app's, so `Released by resource manager` may still appear. The hub's answer carries no `moving` word, so B384 relies on the notice read. The slow RESUME after a give-back (3.4-4.3 s) was read, not changed: the old stream kept running at 60 frames a second for 15 s after each give-back and was stopped only inside the RESUME's start (an encoder stop that may wait up to 5 s), after the start's own pause in the refused-pause case. No row times these steps.
- 2026-12-05 — Queue DD B378-B382, **the stream screen closes at once; every ask may give way** (in the tree, not committed; `evidence/B378_SWITCH_CLOSE_AND_ASKS_2026-12-05.md`). The app only, built for no device: when a "moved" or "ended" notice closes the stream screen, it closes with no window transition, and its pipeline's stop leaves the main thread (`debug.privyhub.notice_close`); proof 3 had a 1.13-s transition once. Every keyframe ask of a warm join lets the decoder rebuild, the second ask too (`debug.privyhub.ask_give_way`). Before, the resume watch's 5-s run refused it, and all four of proof 3's fall-backs followed. The join is looked at every 100 ms, so the ask comes at 0.5-0.6 s of quiet (`debug.privyhub.join_look_ms`). **Still open:** the close's time is shown only on a device. The script's one 6.08-s start (22:36:24Z) was read, not changed: the wait came before the hub's first row of that start, and no lock was held, so the script's own wait is the likely cause. The hub writes no row when a start arrives, so this is not proven. WARM's last check (no warm switch loses a picture) moves to part two, on the real devices (amended `handoffs/SWITCH_3S_PROOF_TASK.md`).
- 2026-12-05 — Queue DC B372-B377, **the TV box takes casts again; a stall is a keyframe ask** (in the tree, not committed; `evidence/B372_TV_CASTS_AND_STALLS_2026-12-05.md`): B372 fixes the kept PRIVYHUB_SWITCH's own list. A cast-only device (its polls do not say `sw=1`) is a target again for Play on and Move to; only its Switch here says "needs updating". **This takes effect at the companion's next restart.** Until then, Play on TV from the switch-aware phone to the TV box is still refused. The app: a warm join's stall after its first frame asks for a keyframe at 0.5 s of quiet and lets the decoder rebuild on the next keyframe, falling back only if no frame follows inside 1.0 s (`debug.privyhub.stall_ask`). No bound of a join fires after its resume. The menu polls every 250 ms while its game may move (`debug.privyhub.owner_poll`). A stream that read "moved" draws no "Reconnecting…". **Still open:** the encoder takes no keyframe on demand (ffmpeg `-g 15` fixed at launch; the hub reads the ask only with LOSS_GUARD), so the re-aim still waits ≤ 0.25 s for the next keyframe. The stream screen's close itself takes about 0.7 s. The emulator's decoder stalls on fresh starts too, so the three seconds are judged on the real devices (amended `handoffs/SWITCH_3S_PROOF_TASK.md`, part two).
- 2026-12-05 — Queue DB B365-B370, **the last seconds of a switch** (in the tree: the hub behind `PRIVYHUB_SWITCH_INFLIGHT` (B366) and `PRIVYHUB_SWITCH_WARM` (B367, B368, B370), absent = tonight's hub; the app's three new properties `debug.privyhub.quiet_read`, `_warm_tick_ms`, `_warm_fall_back`, each on unless `0`; `evidence/B365_SWITCH_LAST_SECONDS_2026-12-05.md`): the first device's stream screen reads the notice after 250 ms of no picture, before the 1-s "Reconnecting…". A same-game take-over is a switch. A warm start is answered before its step, the video held until the floor's keyframe on a step down, a step up after the resume, and every step to a level of the second device's own path (4000 on a LAN goes to 5000 instead of being refused). The warm gate ticks every 250 ms. A re-aimed stream starts at a keyframe with a fresh FEC group, and its sound at (0, 0). A warm join with no picture restarts fresh inside the switch at 2.5 s and gives back at 6 s. **Still open:** a step down's first picture waits for the floor encoder (about 1.2-1.5 s); whether a device's decoder keeps the gated picture is not shown. The seconds wait for the amended `handoffs/SWITCH_3S_PROOF_TASK.md`.
- 2026-12-05 — Queue DA B359-B363, **a switch toward three seconds** (in the tree behind `PRIVYHUB_SWITCH_INFLIGHT`, `_SAVE_ASIDE` and `_ONE_CALL`, and the new `PRIVYHUB_SWITCH_WARM=1` (used only with SAVE_ASIDE), absent = tonight's hub; the app's halves show only when the hub says so; `evidence/B359_SWITCH_THREE_SECONDS_2026-12-05.md`): the bar is drawn over the paused picture, and a tap on a game moving away only says so. The first device is told before the pause; the stop kills at once (the 2.6-2.8 s was the old sound's 2-s stop wait, under the broker's lock). The join re-aims the pads (the 1.2-1.4 s was four new pads waiting on udev plus a 0.35-s sleep). The stream is kept warm and re-aimed, with the rate to the floor by B32's splice and a fall-back to a fresh start. A warm join resumes after two clean ticks. **Still open:** the resume stage is 1.0-1.5 s after the picture (two ticks at 500 ms), not ≤ 1.0 s; the first device's screen reads the notice at its 1-s read. Not shown on a device; the seconds wait for `handoffs/SWITCH_3S_PROOF_TASK.md`.
- 2026-12-05 — SWITCH FAST PROOF (session A, part one, `evidence/SWITCH_FAST_PROOF_2026-12-05.md`), **8/11; two lines kept, three not met**: at the user's "keep all", `PRIVYHUB_SWITCH_FAIL_FAST=1` (`switch-fail-fast.conf`, its taken-port check met) and `PRIVYHUB_PS2_BOOT_WAIT=1` (`ps2-boot-wait.conf`, both quick starts met) are ON — the companion's lines 25 → 27. `PRIVYHUB_SWITCH_INFLIGHT` stays out (1/3: the bar showed "Playing on" 4.4-4.7 s after the press's notice, because the bar hides its label behind the paused picture while the game is paused; 5: a tap on a game moving away pressed Switch here, the hub refused it `owned_here` and the app's answer to that opened a stream screen for about 1.3 s), so `PRIVYHUB_SWITCH_SAVE_ASIDE` (the first device told in 0.75-2.76 s, never inside 0.5 s) and `PRIVYHUB_SWITCH_ONE_CALL` (its own check met) stay out with it. Press → game resumed on the emulator: median 7.28 s (was 8.87), worst 9.88 s (was 10.62; 17.79 with one slow climb). Open, for session B.
- 2026-12-05 — Queue CZ B356, **a switch in flight: the hub kept calling the first device the owner until the other's picture** (in the tree behind `PRIVYHUB_SWITCH_INFLIGHT=1`, absent = tonight's hub; the app's half shows when the status says `inflight`; `evidence/B356_SWITCH_INFLIGHT_AND_FAST_2026-12-05.md`): from `switch_started` the status says the game is moving (away / coming / busy). The first device's stream start is refused and its reports ignored. There is one join per switch, and Don't Save drops a switch's kept save. The app redraws the bar from the notice itself (the late bar's likely cause: two reads took the new word without drawing it), closes a stream screen at the first `not_owner` answer, and does not join a switch it did not press for in this run. Built and tested, not shown on a device (`handoffs/SWITCH_FAST_PROOF_TASK.md`).
- 2026-12-05 — Queue CZ B357, **a switch takes 6.7-10.6 s press → game resumed** (in the tree behind `PRIVYHUB_SWITCH_SAVE_ASIDE=1` and `PRIVYHUB_SWITCH_ONE_CALL=1`, each alone, absent = today; the app's join gate at three clean ticks, `debug.privyhub.join_gate=0` = six; the same record): the save beside the switch (polls answered; never a resume before it ends; a failed save gives the game back) and the join in the switch's own answer. Still open: the second device's stream start waits on the emulator's lock while the save runs. Estimate with all three: about 5-6 s, not ≤ 3 s. A warm encoder is the next line to consider. Not shown on a device.
- 2026-12-05 — Queue CY B351, **the menu follows the owner; no stream opened on a game another device owns** (app, in the tree, the next build; shown only when the status says `cast.switch`; `evidence/B351_SWITCH_APP_SIDE_2026-12-05.md`): the bar read the owner only at a REFRESH and REFRESH stopped the menu's poll; now the owner word every 2 s and at once on a notice, "Playing on <name>" held from a fresh "Moved to", every way into the stream reads the owner first, a refused stream screen closes itself in words. Built and tested, not shown on a device (`handoffs/SWITCH_APP_PROOF_TASK.md`). Open on the phone and the tablet until they carry the next build.
- 2026-12-05 — Queue CY B352, **END → Switch here joined twice and a taken port crashed the app** (app, in the tree, the next build; the hub's half behind `PRIVYHUB_SWITCH_FAIL_FAST=1`, absent = tonight's hub; the same record): the hub hands a switch's own move back as a pickup at the next poll and the app launched it again; now marked, one press / one join / one stream screen; every receiver's failed bind is one retry then words, the hub told. Without the new line the first device still waits for the 45-s bound to get its game back. Not shown on a device.
- 2026-12-05 — Queue CY B353, **the PS2 start's pause press lost to the boot** (in the tree behind `PRIVYHUB_PS2_BOOT_WAIT=1`, absent = today; `PRIVYHUB_PS2_READY_CHECK` unchanged; the same record): the press came 0.14-0.15 s before "ELF Loading", so PCSX2 ran while the status said paused until a load's check paused it. Now the first pause waits for the boot and is read back. Not proved (B355 part one).
- 2026-12-05 — Queue CY B354, **a switch takes 4.4-9.0 s** (read; the same record): the hub's save under its lock (0.9-2.9 s, which also holds every poll), a separate join call (about 1.2 s), the stream screen's start (about 1.1 s), the app's ready gate (at least 3.0 s). The target is ≤ 3 s; what can go is named in order of seconds, none built.
- 2026-12-05 — SWITCH PROOF AND ON (session A, at the user's "I want all on", each line by its own check), **Switch here, the stale-stall bound and the PS2 ready check switched on for good** (`PRIVYHUB_SWITCH=1`, `PRIVYHUB_STALL_STALE=1`, `PRIVYHUB_PS2_READY_CHECK=1` through `switch.conf`, `stall-stale.conf`, `ps2-ready-check.conf`, lines 23-25; `evidence/SWITCH_PROOF_AND_ON_2026-12-05.md`): on the emulator and a scripted device, 10/11 cases met — Switch here both ways for both classes (picture 4.4-9.0 s after the press), during a stall, a switch that never starts (RESUME), a third device refused "moving to", 20 owner-only calls refused, the target reasons, the PS2 quick restart. **Open (the app, session B):** after a switch the menu bar keeps RESUME PLAYING until REFRESH (pressed, it opens a stream the hub refuses); END's own Switch here joined twice and the app crashed (EADDRINUSE in the stream receiver); the PS2 start's pause press still comes just before the boot and is lost (the load's check pauses it first). Off: a line's drop-in out, one restart, the counts back.
- 2026-12-05 — Queue CX B345, **the tablet's END ended the phone's game** (read; `evidence/B345_SWITCH_ANY_DEVICE_2026-12-05.md`): under `PRIVYHUB_CAST=1` the hub's `stop` has no owner check and leaves no notice; the tablet's menu bar opened the phone's game (refused, a black screen with the raw start message), then its END → Don't Save stopped it; the phone froze 7 s untold. Open on the live hub until B346 is switched on.
- 2026-12-05 — Queue CX B346, **Switch here between any devices; only the owner ends, saves or loads a game** (in the tree behind `PRIVYHUB_SWITCH=1`, read only with `PRIVYHUB_CAST=1`, absent = tonight's hub; the app's side in the tree, the next build, shown only when the status says `cast.switch`; the same record): built and tested, not shown in the emulator, not proved (`handoffs/SWITCH_PROOF_TASK.md`). An app too old to be told still relies on its own silence handling when its game ends.
- 2026-12-05 — Queue CX B347, **the pause flicker from late stall messages** (in the tree behind `PRIVYHUB_STALL_STALE=1`, absent = today; the same record): one silence's stall messages that reach the hub after its resume each paused and resumed the game; B324's line does not cover them (HTTP reports only). Skipped for 0.5 s after a stall resume when their silence began before it.
- 2026-12-05 — Queue CX B348, **a PS2 load after a quick restart called failed** (in the tree behind `PRIVYHUB_PS2_READY_CHECK=1`, absent = today; the same record): the start's wait took a "paused" read before the boot for a pause, so the load met a running game and its check's resume press paused it; the game then ran from the right save. Its own line because `PRIVYHUB_CAST` is kept.
- 2026-12-05 — Queue CX B350, **the phone's `shown_missed` ~125 per heartbeat** (read; the same record): every 60-fps frame counted as a missed refresh against a 120-Hz period, at 60 Hz too; not lost frames and not the 120/60 flips (Android's own, around the app's 60-fps hint).
- 2026-12-05 — Queue CW B342, **the app's own connection, failed at its start, now comes back by itself** (in the tree, the next build; the library unchanged; `evidence/B342_OWN_CONNECTION_RETRY_2026-12-05.md`): a failed start had left its node "started", so every later try in that process reused a node with the network-off interfaces. Now a failed start is stopped, and with the menu in front the connection is tried again at each network change, a resume, REFRESH and on a timer (5 s growing to 60 s). The emulator: "Connected: PrivyHub" 13.4 s ×3 and 5.1 s after the network came back, no restart; the dialog once, gone by itself. A one-minute drop under the open menu: back in 6.6 s (the status is read again). Open: on the TV box at the next build.
- 2026-12-05 — Queue CW B343, **a freshly opened app is sometimes listed about 5 s late** (the same record): the 5 s is the node's first contact with the hub (nothing reaches the hub for ~5.3 s after "ready", in sitting 2 and 1 of 3 launches here), not a wait in the app. The app now retries a failed first poll at once and logs its first poll; the other 2 launches were listed 0.16-0.18 s after the connection came up. The hub's `cast` rows `target_on` / `target_off` are in the tree (live at the companion's next restart). Open: why the node's first contact sometimes waits 5 s (library side).
- 2026-12-05 — CAST ON (session A, at the user's "Yes" at the cast sitting), **Play on TV and Move switched on for good** (`PRIVYHUB_CAST=1` through `cast.conf`, the twenty-second line; `evidence/CAST_SITTING_2_2026-12-04.md`): the TV box on `da340162` / 413 (`768e26bb…`, kept at the user's yes, the pin moved); at the TV, Play on TV from the phone, Move to TV from the tablet and Move back to the tablet each went as said. Open: B340 seen on the emulator (listed 9.6 s after a fresh start, by the connection coming up), and the fault sitting 1 found — the app's own connection, failed at its start, does not come back in that process (`evidence/CAST_SITTING_2026-12-04.md`), session B's next task. Off: `cast.conf` out, one restart, the counts back.
- 2026-12-04 — Queue CV B340, **an app started while the hub was unreachable was never listed for Play on TV or Move** (in the tree, the next build; the app's cast side still only when the hub's status carries `cast`; `evidence/B340_MENU_LISTENER_2026-12-04.md`): seen in the cast proof again. The menu's listener started only from a games-status read, which the menu makes only at a resume and after an action, so an app started with "Companion unreachable" stayed unlisted until a force-stop. That is the TV box's usual start. Now every status read that carries `cast` starts it at once with the menu in front; REFRESH and the app's own connection coming up each read the status; three missed polls stop it and read the status once; live TV or a video stops it; it never runs twice. Nothing new on a timer while the hub is unreachable. JVM tests only. Open: `handoffs/CAST_PROOF_TASK.md` part two's emulator check, then the TV box.
- 2026-12-04 — Queue CU B336, **a move's second device joins the kept game** (in the tree behind `PRIVYHUB_CAST=1`, absent = today; `evidence/B336_MOVE_SECOND_HALF_2026-12-04.md`): the cast proof's case 7 — the moved-to device's own launch was refused by the emulator manager ("A PrivyHub game session is already running" on its screen), because B332's tests stood in a fake emulator that took a second start quietly. Now that launch joins the paused game (its pads, no second start, no restart, no slot load) and the manager's line is never shown. Hub tests only — open: `handoffs/CAST_PROOF_TASK.md` "Again: cases 7, 8 and 9" (written, not run). A TV-launched game moved to a handheld keeps the TV's launch options (a PS2 game's widescreen patch).
- 2026-12-04 — Queue CU B337, **slot 0 is the hub's scratch** (the same record): the proof's changed slot-0 file and picture at the moves are RetroArch's working file, which every SAVE, LOAD and recovery save (a stall's too) rewrites; users load and see only slots 1-3, unchanged across a move and a failed move (tested).
- 2026-12-04 — Queue CU B339, **two old suites were stale tests, not faults** (the same record): `b71_disc_swap` counted tagged lines (B108 added two session ends), `input_hold_b8` expected an exact float on a clock based on the machine's uptime; both tests fixed, no behaviour changed.
- 2026-12-04 — Queue CT B332, **who owns the game, Play on TV and Move** (in the tree behind `PRIVYHUB_CAST=1`, absent = today; `evidence/B332_CAST_AND_OWNERSHIP_2026-12-04.md`): the game belongs to the paired device that launched it; another device asking is answered with the question (take it over / leave it) and nothing ends without the answer; a cast is held 15 s for the TV to pick up, the TV gives 5 s to cancel; a move pauses the game and keeps the hub's own recovery save, 45 s for the second device's picture or the first gets RESUME; only the owner starts or stops the stream. Hub tests only — open: `handoffs/CAST_PROOF_TASK.md` (written, not run).
- 2026-12-04 — Queue CT B333, **the app's Play on TV, Move, the question and the setting** (in the tree, the next build; the same record): shown only when the hub's status carries `cast` and the device is paired; Play on TV takes Close's place on a game's page, Move to … takes Cancel's place in END's dialog (Back still closes both). The emulator showed them absent against the live hub (no flag) — open: present and picked up, B335's part one; the TV box and the handhelds, its part two.
- 2026-12-04 — Queue CT B334, **Continue on a PS2 game refused while PCSX2 starts** (in the tree; the hub's wait behind `PRIVYHUB_CAST=1`, the app's words unflagged; the same record): the launch's pause stopped PCSX2 (SIGSTOP) before PINE was up and the load gave it 1 s — the live log's slot loads on 12-04: "did not answer PINE" at 16:21, 17:03, 18:27 and 20:17Z, "still starting" at 16:22Z. With the flag the start waits for PINE and its own pause (20 s, then plain words); the app never shows a status code or a raw body and offers Try again. Open: on the hub with the flag (CAST_PROOF part one, case 12) and a sitting.
- 2026-12-04 — Queue CS B329, **the tablet's silences on PrivyHub's own connection** (in the tree, the next build; library `8e45a2be…`, the pin moved; `evidence/B329_NET_CHANGE_RETURN_WATCH_CONCURRENCY_2026-12-04.md`): the hub read the path relayed inside both silences (37 s, 23 s); the node inside the app was never told of a network change (on Android its own poll is every 10 minutes) — now every change is told at once, as the overlay's own Android client does, and the path is pinged every 2 s while a stream is up, each counted in the report. In the emulator the path came back in 0.3-6.8 s before and after (its networks share the hub's NAT): whether it shortens the tablet's silences is unshown — open: a tablet stream on the next build.
- 2026-12-04 — Queue CS B330, **the return's watch held until the picture runs** (in the tree, the next build; `evidence/B329_NET_CHANGE_RETURN_WATCH_CONCURRENCY_2026-12-04.md`): 5 s with no 1 s gap after the pick-up, a stop goes as no picture (keyframe, decoder reset, then the code with RESUME); the same in play for frames arriving and none shown; `debug.privyhub.decoder=software` for the proof. Forty returns in the emulator, no hub flag: software 20 of 20 by themselves; hardware 14 by themselves, 2 not yet moving when pressed again, 4 needed a RESUME (one a stop the watch caught), none frozen — what is left is the emulator's own decoder; open: the onn's own at a sitting.
- 2026-12-04 — Queue CS B331, **one hub holds one game today** (read only; `evidence/B329_NET_CHANGE_RETURN_WATCH_CONCURRENCY_2026-12-04.md` §B331): launching another title ends the first, the ports, encoder, screen, relay, pads, ladder and recovery are single, and no device is ever told "full" — open: `handoffs/CONCURRENCY_BENCH_TASK.md` (written, not run).
- 2026-12-04 — Queue CR B323, **RESUME after the code is a clean start** (in the tree, the next build; `evidence/B323_LAST_FROZEN_RETURN_AND_LADDER_2026-12-04.md`): the new screen waits until the old one's pipeline, decoder and stop are done (5 s at most), every decoder counted until released, and the second RESUME after two codes in a row builds the software decoder. Ten "twice in ten seconds" cases in the emulator: 8 by themselves, 1 by one RESUME, 1 by a second RESUME, **none frozen**; the wait was 0 ms in all ten (the software decoder is what cleared case 7). Not on a device; three emulator first starts stuck before any return (the emulator's decoder at its new 4000 start) — open: `handoffs/RETURN_PROOF_2_TASK.md`.
- 2026-12-04 — Queue CR B324, **the pause that stuck after a 37-second silence** (`PRIVYHUB_CLIENT_PAUSE_EXIT=1`, absent = today; `evidence/B323_LAST_FROZEN_RETURN_AND_LADDER_2026-12-04.md`): a client pause leaves by itself after two showing heartbeats; a silence report that reaches the hub sooner after a resume than its own age is held 3 s and dropped if pictures show. Tests 12 from 12-03 22:35Z's rows — not live; open: a line at the user's word.
- 2026-12-04 — Queue CR B325, **one ladder: start low, climb while clean** (`PRIVYHUB_LADDER_CLIMB=1`, absent = today; `evidence/B323_LAST_FROZEN_RETURN_AND_LADDER_2026-12-04.md`): every path at the floor (4000 remote, 5000 the hub's own Wi-Fi); steps after 20 s, 30 s, 1 min, 2 min of clean reports; trouble within 30 s takes a step back at once and holds that rung 5 min; a step down on loss as today. Tests 16 — not live; open: `handoffs/LADDER_CLIMB_ON_TASK.md`.
- 2026-12-04 — Queue CR B326, **a press waits on PS2** (the app has no PS2 mode; the wait is Android's batching of the stick's motion to the frame, plus the 8 ms send loop): `debug.privyhub.pad_unbuffered=1` asks for unbuffered pad input (in the tree, the next build, debug only; `evidence/B323_LAST_FROZEN_RETURN_AND_LADDER_2026-12-04.md`) — not shown on a device; open.
- 2026-12-04 — Queue CR B327, **the tablet's two builds differ on a handheld's stream**: on 6b7a1d66 its streams ran through the in-app overlay, on 248b88a4 through the Tailscale app; the bad evening changed the build, the 7000 start and the path together (`evidence/B323_LAST_FROZEN_RETURN_AND_LADDER_2026-12-04.md`) — read only.
- 2026-12-03 — Queue CQ B318, **the hub's fresh picture for a returning client** (`PRIVYHUB_RETURN_KEYFRAME=1`, absent = today; `evidence/B318_HOME_AND_BACK_BUILT_2026-12-03.md`): an encoder restart within a tick of a return inside a held pause, every 3 s at most, 4 a pause, the game paused until the client's ready; tests 18. **Not shown in the emulator** (the emulator's in-app node reaches only the hub's own ports; a test companion elsewhere was never reached) — not live; open: a sitting with the flag, or another way to show it.
- 2026-12-03 — Queue CQ B319, **Home and back, the app's half** (in the tree, the next build): the decoder gives way after 1.5 s with nothing shown, 3 times a return (no more 60 resets); "Could not bring the game back. Code: resume_no_picture" stays on the menu with RESUME and OK (with no picture the menu had no RESUME at all). Twenty returns on the live path without the flag: 17 by themselves, 1 by RESUME, 1 not judged, **1 frozen after RESUME** (the case B318 is for) — open.
- 2026-12-03 — Queue CQ B321, **the menu's line in a word** ("Connected: PrivyHub" / "Tailscale" / "Wi-Fi"), **the frame ledger over a stream's decoders**, **`e3_state` reads the report of the onn's newest build**, **the overlay-home row's words fit B305**: in the tree, not live (the app's next build; the hub's tools read from the tree).
- 2026-12-03 — Queue CP B313, **Home and back during the hub's stall handover gives no picture** (`evidence/B313_HOME_AND_BACK_WHOLE_2026-12-03.md`): the hub's recovery never restarts its encoder for a returning client (it reads the app's −1 "no picture yet" as flowing), the paused game sends almost no video, the keyframe request is dropped; the app's give-way rule rebuilt the decoder at every in-band parameter set (60 resets). Diagnosed only; the fix (a hub flag and the app's half) not built; twenty returns not run — open, next session.
- 2026-12-03 — Queue CP B314, **the first 7000 start lost 1,978 packets in three bursts in its first 14 s** (holes up to 100 packets) with the path read direct from the start: not a relayed start by the rows; where they went unread. The floor-first flag not built — open.
- 2026-12-03 — Queue CP B315-B317, **not done** (the session's limit): the menu's shorter line, the ledger across decoder resets, the overlay-home row's words, the check reading a removed build's report; `ONN_NEXT_BUILD_TASK.md` not written (B313's returns not run).
- 2026-12-03 — OVERLAY_HOME_ON (session A, `evidence/OVERLAY_HOME_ON_2026-12-03.md`): **the twenty-third line on at the user's word** (`PRIVYHUB_OVERLAY_HOME_START=1`, one restart with HOME_TRIAL_OFF; lines 22 → 22): the onn on the house's Wi-Fi read at home (`same_public`, 5 ms), started at 7000; the user "The same"; 1,978 packets lost in the first 13 s (3 unrecoverable groups), none after — open for Cowork; the row's `why` words and the table's empty rung for overlay-home sessions — `evidence/ONN_LIVING_WITH_2026-12-03.md`
- 2026-12-03 — HOME_TRIAL_OFF (session A, `evidence/HOME_TRIAL_OFF_2026-12-03.md`): **the home trial off at the user's word, not decided** (3 draws, "not yet"; no one left to draw); rows and `data/home_trial_state.json` kept; the next build `8a13a134` / 391 tried on the onn the same sitting and **not kept**: Home and back gave a black screen, then the stream ended, no code seen (B307's open case) — `evidence/ONN_LIVING_WITH_2026-12-03.md`
- 2026-12-03 — Queue CO B305, **every in-app stream started at the floor: the hub read the TV at home as away** (`evidence/B305_INAPP_LIVING_WITH_2026-12-03.md`): the onn's far end was the house's public address, the hub's own (the house one step beyond the Opal). The read now counts that (`how: same_public`) and a private far end beyond the Opal (`beyond_upstream`), under the same 25 ms ping; a far phone still reads away. In the tree; read only with `PRIVYHUB_OVERLAY_HOME_START=1` — `handoffs/OVERLAY_HOME_ON_TASK.md` (session A, at the user's word, not run).
- 2026-12-03 — Queue CO B306, **the hub no longer reaches the onn's adb** (the Tailscale app off): nothing scheduled needs it; the hand-run checks now say "the onn is on its own connection: not read over adb" and take the app's own report (`e3_state --check` reads true with nobody playing; the APK `UNREAD` until the next build sends its own hash). The one try at the app node's far end was **not made** (this session's permission layer refused it): the onn's adb reach is unread. A test run (`e1_suite`) still needs adb.
- 2026-12-03 — Queue CO B307, **Home and back froze the picture** (3 of 5 in the emulator): the hub's fresh picture came while the screen was away and was dropped. In the tree: the app keeps it and shows it on return, a decoder that shows nothing gives way to the hub's next one, and after 15 s without a picture the stream ends the clean way with code `resume_no_picture` — never frozen after the change in 29 counted returns (21 picked up, 8 ended with the code). **Open:** after that code during the hub's own stall recovery, RESUME showed no picture (the hub's frames need a keyframe it does not send; it ignores the app's request with its loss guard off) — a hub change for Cowork. Not shown without the node (the emulator's direct path is refused by the hub).
- 2026-12-03 — Queue CO B308-B310, **the settings window fits the TV** (rows scroll, Save and Cancel on screen at 1920×1080 and 1200×2000, no keyboard until a field is chosen, every row and Cancel by the D-pad); **the menu names the hub and PrivyHub's own connection, never a loopback address**; **late frames and overflows on every heartbeat** and a "late frames" column in the minutes table (live at the next companion restart and the next build).
- 2026-12-03 — Queue CO B311, **the home trial has no one left to draw** (3 draws, "not yet" against 20 a side; the onn now plays through PrivyHub's own connection, never drawn): `handoffs/HOME_TRIAL_OFF_TASK.md` (line 22 out at the user's word, rows kept; not run).
- 2026-12-03 — Queue CO B312, **the in-app connection's cost on the onn** (12-03: +12.9 ms press to shown, 11.8 against 5.1 late frames a minute, +52.8 % of a core): the app's own stages equal; a frame's worth of packets waiting in the app's receive socket (none through the Tailscale app) and burstier arrivals from the node sharing the four cores. Five debug properties (absent = tonight's build): receive and feed thread priority, input queue, the node's GOGC / GOMAXPROCS (whether the Go runtime reads them in the app is unproven). `handoffs/ONN_INAPP_COST_TASK.md` for a later sitting.
- 2026-12-03 — Queue CN B301, **the 60-second check's bar was the emulator's, not the onn's** (`evidence/B301_CHECK_BAR_AND_INAPP_STREAM_2026-12-03.md`): the onn's own F streams show 79.7-90.8 % of received frames at 60 s (6 of 7 under 90 %); the bar is now their lowest tenth (79.7 % at 60 s, 80.6 % at 84 s, 82.0 % at 120 s, no picture gap over 2 s) and the third try's 87.6 % passes under it. The pacer's catch-up drops (124-664 a minute on every onn stream, 3.6 expected) are most of the unshown frames; the report now sums every place in `frame_ledger` (in the tree, not on the onn until the next build). Open: why the onn's decoder output clumps enough to need them.
- 2026-12-03 — Queue CN B302, **the decoder's queue overflowed 59 times a minute in the in-app stream with the network clean** (12-02's Tailscale-app stream 22, the hub's Wi-Fi 1-15): arrivals over 50 ms about twice the Tailscale app's; likely the in-app node's own work on the TV's processor (decrypt and a loopback hop in the app's process, 32-bit ARM), not proven from one 84-s stream. Open: read in the sitting's 7-minute parts; candidates (none made) in the record.
- 2026-12-03 — Queue CN B303, **"Use PrivyHub's own connection" in the app's settings** (stored beside the Hub host, off by default; the property, when set, still decides; the report's `overlay_decided_by`): shown in the emulator across two restarts with no property (a 69-s stream through the in-app node, direct). In the tree, not on the onn. Open: with it on, the menu's first load can run before the node is up ("Companion unreachable" until Refresh); and the settings dialog's Save is below the screen on a 720-px display (reached by the D-pad on the onn).
- 2026-12-03 — Queue CM B297-B300, **whole streams through the in-app node in the emulator** (`evidence/B297_OVERLAY_STREAM_PROOF_2026-12-03.md`): from the app's own menu, pictures over 3 minutes under values `1` and `2`, five starts and ends in a row each on the final build (10 of 10: pictures, direct, 0 lost, the game ended), `path: overlay_in_app`, the hub's rows from the app node's own address; library `8c173f0e…`. 12-02's silent stream screen explained and fixed (the screen stopped the node itself on the menu's loopback host; the session declared the Tailscale app's address; the default route named its tunnel), with codes for every give-up. **Open:** all of it unrun on the onn (32-bit ARM, its decoder, the house's Wi-Fi) — `handoffs/ONN_OVERLAY_IN_APP_TASK.md` (third try, a 60-second check stream before any part).
- 2026-12-03 — Queue CM B298, **the emulator's own video decoder stalled in 3 of 21 streams** (`c2.goldfish.h264.decoder`: frames taken, none shown; the network clean): the emulator's, not the onn's; the stream screen now gives `decoder_no_output` (not yet seen live). Open as a note for emulator proofs: read frames shown, not only frames received.
- 2026-12-03 — Queue CM B298, **the hub's press log missed every press of a new stream whose numbers it had already seen** (the app numbers presses from 1 per stream; `companion/press_timing.py` kept the night's numbers): fixed in the tree (test `b298_press_renumber`), **not live until the next companion restart**; until then press to shown reads only on the first stream after a restart.
- 2026-12-02 — ONN_OVERLAY_IN_APP second try (session A, `evidence/ONN_OVERLAY_IN_APP_2026-12-02b.md`): **signed in, then no stream; no verdict** — the onn-only build `0ddbd49c` / 385 (`16499a9f…`, 18.9 MB, `lib/armeabi-v7a/` only) installed over F through the overlay; pre-registered `28993941…`, drawn I, S. **The sign-in worked on 32-bit ARM** (the code on the TV approved from the phone; `state=ready conn=relayed`; no crash; three non-fatal SELinux denials: `/proc/net/route`, a netlink bind, `somaxconn`), and the menu, the launch and save 1's load went through the in-app node. **Part I: the stream screen opened twice and no stream start reached the hub** (no reason code; the user: "It won't stabilize"); box art over the media forwarder refused (loopback port 8000). Stopped; the way back: F back, the property cleared, the two sitting drop-ins out, 22 lines. Also: the onn's Tailscale app went down once mid-setup (not a restart; switched on again by the user). **Open:** why the stream screen under `overlay_in_app=2` never sends its start (B293's emulator proof stopped at the sign-in; a stream through the node was never tried), and the media forwarder on 8000; the in-app node's device left on the overlay for the user to remove.
- 2026-12-02 — Queue CL B291-B296, **the in-app node proven in an Android 14 emulator up to the sign-in** (`evidence/B291_OVERLAY_ON_ANDROID_2026-12-02.md`): the emulator 37.3.10 and the plain x86_64 image (rev 4) in `~/privyhub_toolchains/` (KVM usable; `overlay/emu.sh`); the library `77af13ef…` gives the node Android's own interface list and default route (no netlink), its folders and `TMPDIR`, as the overlay's Android client does; in the emulator (SELinux enforcing) the node reached sign-in needed with the code shown, no denial, its state written, after a reopen and a restart. A failed start now shows its code on the TV, in the log (`PrivyHubOverlay`) and the next report (`overlay_fail`). **Open:** its first run on 32-bit ARM (the onn) is the next sitting; the sign-in against the real server not done (the user's).
- 2026-12-02 — Queue CL B293, **a sign-in wanted with no link showed an empty sign-in box** (the sign-in server unreached: the library said "sign-in needed" and the TV showed no code — the 12-02 "No pairing" shape): fixed — `control_unreachable` from the library after one longer wait, `no_sign_in_code` from the app; shown in the emulator. Closed by the fix; the onn's own run is the sitting.
- 2026-12-02 — Queue CL B296, **the Hub host saved empty on the user's first change** (12-02): the save stores exactly the field's text (one writer), so the field was empty at Save — likely the new name typed as a suggestion into the onn's full-screen keyboard and dropped at the remote's Back. Fixed in the app: no suggestions, no full-screen keyboard, the Done key; clearing a set Hub host takes a second Save. Not reproduced on the onn's keyboard — open until the next change at the TV takes on the first try.
- 2026-12-02 — Queue CL B294, **one ABI per APK** (`-Pprivyhub.abi=…`, required when the library is given; the library packed): the onn's APK ≈ 18.9 MB (was 52.9 MB). The tablet's ABI is still not read (`arm64-v8a` assumed when it is built) — open.
- 2026-12-02 — ONN_OVERLAY_IN_APP (session A, `evidence/ONN_OVERLAY_IN_APP_2026-12-02.md`): **stopped at the sign-in, no verdict** — the new build `66794a09` / 382 (`18bd7ee1…`, 52.9 MB: the two `libgojni.so` stored uncompressed, 43 MB over F, not ~17) installed over F; the onn's ABI list `armeabi-v7a,armeabi` (keep one ABI: armeabi-v7a); pre-registered `fb55af3a…`, drawn S, I; on the house's Wi-Fi with the system app off, **no code showed and nothing reached the hub** ("No pairing"). Likely, not shown: Android 14 denies the app a `netlink_route_socket` bind (three SELinux denials on `overlay-gate`), so the library's node never started (`files/overlay/` made, left empty); it was only ever tested on the hub's Linux. The way back: F back (`-r -d`), the property cleared, the two sitting drop-ins out, 22 lines. The Hub host changed by the user to the hub's one-label name and kept (works through the system app). **Open:** the library needs Android's own interface list instead of netlink (as the overlay's Android client registers one) and a test on a device before the sitting is run again; the start's `path_why` should be readable without a stream (the gate's failure is logged nowhere).
- 2026-12-02 — Queue CK B286-B290, **the overlay built into the app: tools installed, library built, nothing adopted** (`evidence/B286_OVERLAY_IN_APP_2026-12-02.md`, `PrivyHub/overlay/TOOLCHAIN.md`): Go 1.27.4, NDK r29, gomobile and the overlay source v1.106.3 in `~/privyhub_toolchains/` (6.1 GB, one folder); the `.aar` `f284d215…` (both ARM ABIs, ~17 MB more APK) pinned in `overlay/AAR_PIN`; the app behind `debug.privyhub.overlay_in_app=1`, the hub behind `PRIVYHUB_OVERLAY_HOME_START=1`. **Open:** the onn's and the tablet's ABI lists not read (keep one ABI once read); the node never run against the real coordination server; `handoffs/ONN_OVERLAY_IN_APP_TASK.md` for session A on the user's go.
- 2026-12-02 — Queue CK B288, **the session review's raw copy drops the report's `path` / `path_why`** (`tools/session_review.py` `scrub`: every key with "path" in its name but `path_class`): the in-app sitting reads them from the raw client report; renaming the keys or one exception in `scrub` is a choice for the next queue — open.
- 2026-12-02 — Queue CK B289, **one `tailscale ping` per overlay start under `PRIVYHUB_OVERLAY_HOME_START=1`** (`companion/overlay_home.py`): a read beside the provider's two (`status`, `netcheck`), up to ~1 s before an overlay start; its 25 ms bound is set above a house network's ping, not from a measured one (the record holds none) — open until the sitting reads it.
- 2026-12-02 — Queue CJ B283, **updates checked by the hub, nothing installed** (`tools/update_check.py`, `evidence/B283_UPDATE_CHECK_2026-12-02.md`): **222 security packages wait on the hub** (kernel 6.12.111, OpenSSL, curl; LibreOffice and Firefox the bulk) from package lists **47 days old** — nothing refreshes them and automatic updates are off; the Opal is on the newest release (4.8.5); the Android build's pins are behind (none marked security); the onn's Android patch 2026-06-01, the tablet's not known. The catch-up now says one line when something waits and writes the full table weekly (`logs/update_check/`). **Your hand, not done:** choice A (security fixes by themselves outside play, no restart, the encoder's packages held) and B (the rest weekly by hand), the commands in the record; B283 would choose both — open.
- 2026-12-02 — Queue CJ B285, **the air rule's slow-row cut is an 80-MHz cut** (`evidence/B283_UPDATE_CHECK_2026-12-02.md`): 58 Mbps is one-stream MCS 0-1 at 80 MHz but MCS 0-3 at 40 MHz, so after the Opal's 40-MHz change the same air reads more "slow" and `AIR_RULE` leans toward WORSE; left as written (written before the change). The firmware 4.8.5 (03:15:41Z) and 40 MHz (03:20:33Z) landed together; the first session after both is `20261202T032456Z-ps2`; the catch-up's split now starts at that session, not the day (12-02's three earlier sessions stay before) — open until 5 sessions a side.
- 2026-12-02 — Queue CI B282, **the marking's record closed** (H1's diagnostic run once, `evidence/ONN_AIR_2026-12-02.md`): **NOT SHOWN, and the marked part was the worse one** — arrivals over 50 ms 3.62 % marked against 3.48 %; loss after FEC 31.7 against 6.6 a minute; press to shown p95 238 against 125 ms (n 1, the marked part first, a weaker evening: −70 dBm, slow rows). `PRIVYHUB_DSCP=1` stays built and absent. The likeliest reason (likely, not shown): on a weak link the video queue's send-time limit (3.0 ms a turn, the hostapd default the Opal's config leaves in place; best effort sends one bundle of up to ~5.5 ms) carries ~11 KB a turn at the slow rows' 29 Mbps, under one average 7-Mbps frame (~14.6 KB) and an eighth of a 90-KB keyframe, so each frame takes more turns. Not retried unless the Opal's radio settings change — `evidence/B280_OPAL_RADIO_2026-12-02.md`.
- 2026-12-02 — ONN_AIR (session A, `evidence/ONN_AIR_2026-12-02.md`, the second attempt): the Opal "No" (N not run); drawn M1, M0 (8.11 / 6.22 min, neither short); **the marking (`PRIVYHUB_DSCP=1`) NOT SHOWN** — arrivals over 50 ms 3.62 % marked against 3.48 % unmarked; the hub's send gaps 0.0 in both (the clumps on the air); the socket read back video 40, pad 40, audio 48. The user: smooth / smooth; the marked part "a noticable delay", and its press to shown p95 was 238 against 125 ms, its loss after FEC 31.7 against 6.6 a minute (beside the rule, not a verdict; −70 dBm both). Nothing adopted; 22 lines. **Open:** the clumps' cause on the air; the Opal-near test not run.
- 2026-12-01 — ONN_AIR (session A, `evidence/ONN_AIR_2026-12-01.md`): **stopped by the user before any part was played** ("End. We will do in morning") — the Opal "No" (part N not run); pre-registered `2c7dab96…`, the order drawn and not told; part 1 set up (one restart 05:39:54Z), a game started and ended at 08:04Z, not a part; the way back 08:05:22Z (22 lines, `PRIVYHUB_DSCP` absent); the onn untouched. **Open:** the marking off / on, in the morning; no verdict yet.
- 2026-12-01 — Queue CH (the air: the marking, the beat, two app fields, the emulator's speed; a 120-minute limit): **built, not adopted, no APK built** — B275 `PRIVYHUB_DSCP=1` (absent = HEAD byte for byte): the direct path's video DSCP 40, audio 48, the pad channel's tags 40, a `dscp` start row and `host.dscp` (asked and read back); the Opal read without change: WMM on, its QoS off, no DSCP rule or map, the radio's own queue selection (the mark honoured likely, not shown); not on the overlay (WireGuard drops it). B276 `PRIVYHUB_CAPTURE_SOURCE_RATE=1`: PS2 / GameCube at 60000/1001, the rest as today (the desktop's 60 Hz grid still crossed once a cycle: B250 option 1 for the rest). B277 for the next app build: `rx_sock_drops` per heartbeat inside shown pace (likely "unreadable" at API 37), `debug.privyhub.wifi_lock=both`. B278 `session_review.py --emu-speed` / `emu-speed --table <copy>`: 35 of 2,344 rows filled; the bad sessions show no sign of a slow emulator. B279 `handoffs/ONN_AIR_TASK.md` written, not run. My B272 corrected: `xor8_2` is already Reed-Solomon P+Q — `evidence/B275_THE_AIR_2026-12-01.md`.
- 2026-12-01 — Queue CG (the near-native handoff checked against the record; analysis only; a 150-minute limit): **nothing built, nothing adopted** — B270 the handoff's 29 claims: 7 supported, 11 need a qualifier, 4 superseded, 5 already built, 2 not done; F has already read B262 (the clumps on the air). B271: PS2's unchanged pictures beat at 16.6-17.2 s (59.94 grabbed at 60, ~15 a minute); Dolphin's vblank times per launch already on disk; the 21:36Z back-out was the link (its burst ended 4 s before; the rung reset went the other way). B272 upstream from source: no Realtek decoder key; theirs and not ours = DSCP marking, a keyframe on request, Reed-Solomon, the display mode. B273 `handoffs/PRESS_TO_PHOTON_TASK.md` written, not run; B274 `architecture/NEAR_NATIVE_LOCAL_ASSESSMENT.md`, not adopted, first action a DSCP flag — `evidence/B270_NEAR_NATIVE_REVIEW_2026-12-01.md`.
- 2026-12-01 — HOME_TRIAL_ON (session A, `evidence/HOME_TRIAL_ON_2026-12-01.md`): **a test in progress, not an adoption** — `PRIVYHUB_HOME_TRIAL=fec` on (`home-trial.conf`, the twenty-second line; one restart 01:11:58Z, no game running); every count naming the companion's lines moved +1 (e1_suite `ADOPTED` 22, party_add_game BARS 22 / 24, the made-up folders `range(22)`, and two counts in `test_b157.py` the task's list left out, moved as the step-hold adoption did), the suites OK; one quick double start: the first "device class not known yet", the second drawn (draw 1) and recorded in the recovery row, the heartbeats, the report's hub side and the table; `session_review.py trial` "not yet" (0 / 0 play). The first attempt stopped at its count check (corrected by Cowork). **Open:** weeks of play before the counts are met; adopting an arm is the user's, later.
- 2026-12-01 — ONN_BUILD_F (session A, `evidence/ONN_BUILD_F_2026-12-01.md`): F `b35e7179…` (248b88a4 / 372) on the onn over E, no `debug.privyhub.*` property set; its defaults read back (`frame_pace_why` "default: tv", target 1; shown pace and press timing "default: on"; arrivals present); the hub's B262 rows live after one restart. Drawn order as_today, low_latency (7.5 and 6.96 min, neither short); **the clumps are in the air** in both (the hub's send gaps over 50 ms 0.0 %, none over 25 ms; the last packet's arrivals 2.7 / 2.6 % over 50 ms, the shown share the same); **the Wi-Fi lock NOT SHOWN** (0.0263 against 0.0274); the user: smooth / smooth (part 2 "more noticeable issues"). **The user kept F; the pin moved to F.** Open: what in the Wi-Fi delivery bunches the frames (the lock does not change it).
- 2026-11-30 — Queue CF (the home trial: play runs the test; a 120-minute limit): **built, not switched on, not adopted, no APK built** — B266 `PRIVYHUB_HOME_TRIAL=fec` (absent = today byte for byte): each direct-path tv stream drawn `today` or `fec` (xor8_2) at its start, balanced pairs in a random order, a stream within 10 minutes of the last keeping its arm; the overlay path, the handheld and an unknown device never drawn (the first stream after a companion restart is never drawn: the class comes from the heartbeat); recorded in a start row, the heartbeats, the report's hub side and the table; nothing on the screen. B267 `session_review.py trial` + one catchup line once a trial session exists; the rule written first (20 play + 5 slow-link sessions an arm; fec better if its slow-link unrecoverable groups a minute are under half today's and late frames / press to shown no worse beyond today's spread); proposal only, nothing changed. B268 `handoffs/HOME_TRIAL_ON_TASK.md` and B269 `handoffs/ONN_BUILD_F_AND_CLUMPS_TASK.md`, not run. **Open:** the switch-on (session A, the twenty-second line, a test in progress); weeks of play before the counts are met — `evidence/B266_HOME_TRIAL_2026-11-30.md`.
- 2026-11-30 — Queue CE (the user's choices made to stick; where the clumps come from; the overlay in the app, designed; a 150-minute limit): **built, not adopted, no APK built** — B261 for the next app build: frame pacing a default by device class (one refresh on tv, off on handheld; the property set still decides; `frame_pace_target` / `frame_pace_why` in the report), shown pace and press timing measuring by default on both classes (`0` turns either off); their CPU cost on the onn not separable in the record (both were on in every sampled session). B262 inside `PRIVYHUB_SHOWN_PACE=1` (live at the next companion restart): the hub's per-frame send gaps and capture to send, per second and per session; the client's arrival histograms beside frames shown; the table's `clumps_at` (sent / air / app); from the source, no hub flag shortens a 45-80 ms hold (the encoder process's stalls and the relay's Python thread the likeliest; `PRIVYHUB_ENC_ASYNC_DEPTH=1` one frame at most). B265 `handoffs/APP_OVERLAY_DESIGN.md`; B263 `handoffs/ONN_PRESS_DELAY_TASK.md`, not run; B264 three roadmap insertions. **Open:** which place the clumps come from (the next sitting reads it); the in-app overlay's CPU and APK size (step 1); the hosted server's terms for other households; `tests/b71_disc_swap` fails at HEAD (a line count, 8 ≠ 6) — `evidence/B261_CHOICES_STICK_AND_CLUMPS_2026-11-30.md`.
- 2026-11-30 — Queue CD (the loss on the direct path at home; why the overlay path plays better; a 150-minute limit): **two hub flags built, not adopted, no APK built** — B256: the hub sends the same way on both paths but the rate (overlay starts at 4000 and climbs; direct at 7000); in the record the direct path always ran on channel 36 and the overlay sessions that play better on other channels (the tablet 48, the onn 100) — a different Wi-Fi, which only the user can name; the tablet direct was clean only close to the radio. B257: the onn's loss at home comes in 2-12 s bursts when its receive rate falls to 29-58 Mbps (170 lost a minute against 18-27), at stream starts and in the evening, not with keyframe bursts or the pad; 10 of 146 sessions hold 60 % of it. B258: `PRIVYHUB_LAN_START_RUNG` (inside `PRIVYHUB_REMOTE=1`) and `PRIVYHUB_FEC_SCHEME_LAN=xor8_2`, absent = today; the 4000 rung at home, per-path pacing, a longer GOP designed. B259: the pacer's drops are frames arriving 45-80 ms late in clumps (~6 %), not the decoder; a fitted clock gives ~540 a minute at one refresh. B260 `handoffs/ONN_HOME_PATH_TASK.md` written, not run. **Open:** which Wi-Fi each path used; hub sending against Wi-Fi delivery for the clumps (no per-frame send time); the flags live — `evidence/B256_HOME_PATH_AND_LOSS_2026-11-30.md`.
- 2026-11-30 — ONN_FRAME_PACE (session A, `evidence/ONN_FRAME_PACE_2026-11-30.md`): E `990770b1…` (ab5d6aea / 367); drawn order 2, off, 1; trust "panel" in all; long gaps 313 / 889 / 945→386 a minute; the user: frame drops / smooth / frame drops then smooth; **the rule NOT SETTLED** (parts 2 and 3 short; the rough streams were the lossy ones). Cost: press to shown p50 +13 to +36 ms. **The user chose "the smoother one": E on the onn with `debug.privyhub.frame_pace=1`, the pin moved; a reboot clears the property** (a default needs a later build). Open: the pacer's own drops 285-943 a minute (frames arrive bunched); the tablet still on C.
- 2026-11-30 — Queue CC (frames on the display's beat; a 120-minute limit): **built, not adopted, no APK built** — B251 inside `debug.privyhub.shown_pace=1`: the decoder's render time paired with each release (`shown_pace.panel`: frames never shown, refreshes shown twice, release to panel, and a trust line — the onn's decoder is Codec2, so its render times may be the panel's or an echo; the first session says which); B252 `debug.privyhub.frame_pace=1|2|3|4` (absent = today): frames held and released one a refresh, the oldest dropped over the target, the delay bounded (made-up onn jitter: refreshes shown twice 5,407 → 892 at 1 / 181 at 2 in 10 min, at +16.7 / +33.4 ms); `tools/frame_pace_read.py`; B253 read only: the paused start ends at the app's 6-clean-tick gate; D's long starts were packet loss that kept resetting it (the onn falling behind, ~400-600 packets in the first 3 s), not a change in D — cause not known, not built; B254 `handoffs/ONN_FRAME_PACE_TASK.md` written, not run. **Open:** whether the onn's render times are the panel's; whether pacing removes the drops the user sees, and its cost live; why the onn falls behind at some starts — `evidence/B251_FRAME_PACE_2026-11-30.md`.
- 2026-11-30 — ONN_BACKGROUND (session A, `evidence/ONN_BACKGROUND_2026-11-30.md`): one PS2 game with the sampler on (the user: "played pretty smooth"): the onn's other load was **the system only** — the others 98 % of one core at the median, its largest parts the video decoder, the codec, the compositor, sound and Bluetooth; no app among the eight largest in any sample; memory min 648 MB, no kills. **The stop list had nothing to propose: stopped before the quiet switch, the way back taken (the sampler off, twenty-one lines).** The never-touch rule lets the software codec's dotted name through (a gap; not proposed). The sampler names only the eight largest a sample (~24 % unnamed). For Cowork: the app's own thread priorities are the lever left — open.
- 2026-11-30 — Queue CB (the onn on D on the user's word; the user's display-mode hand test; "stop background processes of onn ... non-critical"; a 150-minute limit): **built, not adopted, no APK built** — B246 `PRIVYHUB_ONN_SAMPLER=1` (the onn's CPU by process, memory, kills, network, thermal and the app's own socket drops every 15 s over adb while a tv session is live; the table by kind) and `PRIVYHUB_ONN_QUIET=1` (force-stop a git-ignored list at a session's start; a tested never-touch rule; nothing uninstalled or disabled), session A's `handoffs/ONN_BACKGROUND_TASK.md` written; B247 the display's mode in every report and heartbeat (the next app build) — the refresh rate per session was already in `shown_pace` (18:48 / 18:52Z at 60 Hz); B248 **D did not lose more in play: 99 % of the heavy loss fell in the paused start's resyncs (19 s countdowns), 2-3 a minute after**; `shown_missed` (~12 a second) is release jitter; B249 `send_wait` split (`dispatch` / `loop_wait`), `debug.privyhub.send_on_event=1`, `PRIVYHUB_ENC_ASYNC_DEPTH=1`; B250 the chain's rates (59.94 / 60 / 60 / 59.94) and three options. **Open:** why the stream resyncs during a paused start; whether the app's socket drops packets (the sampler reads it now); what the panel shows for each late release; none of the new switches measured live — `evidence/B246_ONN_BACKGROUND_AND_WAITS_2026-11-30.md`.
- 2026-11-30 — ONN_D_ADOPTED (session A, `evidence/ONN_D_ADOPTED_2026-11-30.md`): **the onn on D `e74c1ade…` (2cf187c6 / 360), adopted on the user's word** (O2's length not met in ONN_CONFIRM_D; the user: about the same), not a pre-registered pass. The pin moved in its three places; e1_suite self-test, test_c3_l4_nft_night, test_e1_remote OK. `debug.privyhub.shown_pace` / `press_timing` set on the onn; a reboot clears them. The display reports 1920x1080 at 59.9402 Hz. Way back: `adb install -r -d` `one_build_previous/onn_ca53df0d_app-debug.apk`.
- 2026-11-30 — ONN_CONFIRM_D (session A, `evidence/ONN_CONFIRM_D_2026-11-30.md`): D `e74c1ade…` on the onn **NOT CONFIRMED** — O2, the session ran 7 min 35 s of the 10 (the user: "about the same … one frame tear and a few drops"); O3, O4 met; the onn back on `ca53df0d…`, the pin unchanged. On D: press_to_shown p50 68.1 / p95 106.0 ms; 723.6 refreshes missed a minute. **The two measuring switches now counted: 21 adopted lines** (`e1_suite` `ADOPTED`, add-a-game bars 21 / 23).
- 2026-11-30 — ONN_GUARD (session A, B245, `evidence/ONN_GUARD_2026-11-30.md`): order A, B, P. D `e74c1ade…` (2cf187c6 / 360) with the guard off (tv default) "Smooth", with the guard on "Smooth", the pinned `ca53df0d…` "Frame drops". **Not the guard**: §4 not run, D not confirmed, the onn back on `ca53df0d…`, the pin unchanged. The frame drops the user sees are not shown to be the new build's (the pinned build had them). B and P ran short of 5 min. Press timing on the onn (D): p50 69.5 / 63.4 ms, p95 110.7 / 97.3 ms. **The two measuring switches (`PRIVYHUB_SHOWN_PACE`, `PRIVYHUB_PRESS_TIMING`) kept on: 21 lines**, not adopted.
- 2026-11-30 — Queue CA (BZ: the onn looked bad on C likely through the loss guard; the user: one consistent app, the differences as settings; a 45-minute limit): **built, not adopted, no APK built** — B244 `debug.privyhub.loss_guard` not set: **off on "tv" (no guard object, as the onn's builds since 10-29; B29 never runs without it)**, B27's on for "handheld" and a class not known (byte for byte today's); the property decides on either device as before; the report's `loss_guard_why` ("default: tv" / "default: handheld" / "property") and `loss_guard_mode` "off". The choice recorded: on the onn a lost reference shows as a brief smear (about one every 40 s at home, at most 250 ms) instead of a freeze of up to 424 ms. B245 `handoffs/ONN_GUARD_AND_ONE_BUILD_TASK.md` written, not run: parts A (D, guard off) / B (guard on) / P (pinned) in a hidden order, the rule first; if the guard is the cause and A is smooth, O1-O4 on D and the pin moves. **Open:** the guard on the onn is not settled until that sitting; the tablet still on C until D — `evidence/B244_GUARD_DEFAULT_BY_DEVICE_2026-11-30.md`.
- 2026-11-30 — Queue BZ (session A's ONE_BUILD: on the onn the user saw "lots of frame drops" on C, `60cfd801`, and it went back to its pin, yet the numbers called the session ordinary; a 90-minute limit): **read and built, not adopted, no APK built** — B240: **likely C, through the client loss guard**: C is the onn's first build since 10-29 with B27's guard on by default (and B29); in that session it held the picture 9 times (99 frames, up to 424 ms), while all 328 onn reports 10-30 → 11-26 carry no guard key (the pinned APK was built from a tree without B27 / B29, `b90_2026-11-11/diffs_apply_in_order.txt`; so `6595152b` is its commit only in part); the losses themselves were usual for the onn at home; everything else sits in the onn's own spread (n 21; the queue's PS2 / home / one-pad set is empty); the "two pauses" were one stall during the SAVE. B241: the game on the hub not shown worse; the hub records no emulator speed. B242: the committed diff is inert on the display path; **B27 / B29 are not**. B243: `debug.privyhub.shown_pace=1` (the time between frames shown, refreshes missed) and `PRIVYHUB_SHOWN_PACE=1` (frames under 400 bytes a second; the heartbeat keeps the app's window); the table and review read both. **Open:** the guard's holds are untimed; the settling run (D with the guard off / as built / the pinned build, the same save) is written, not run; the onn and the tablet again differ by more than a build (the guard's default) — `evidence/B240_ONN_ON_C_AND_WHAT_THE_EYE_SEES_2026-11-30.md`.
- 2026-11-30 — ONE_BUILD (session A, B239, `evidence/ONE_BUILD_2026-11-30.md`): one APK C `7e244f82…` (60cfd801 / 357). **The tablet keeps C** (13 of SWAP1's 14 cells; c4's output gap 292 ms, 42 over 250, as SWAP1's 283; the user's "Keep"). **The onn: C NOT CONFIRMED** — the user: "lots of frame drops" (O2; also 8 min 59 s of the 10 asked; late frames 4.79 a minute, max output gap 526 ms); back on `ca53df0d…`, read back; the pin unchanged, so the two devices run different builds again. Press timing not run (the onn's build has none; the tablet has no adb).
- 2026-11-30 — Queue BY (BX's audit: 158 of the 346 play sessions were the tablet's; BX's plan steps 2, 3, 4, 6, 7 and the paper for 1 and 5; a 120-minute limit): **built, not adopted, not installed, no APK built** — B237 every session row has `device_class` / `screen` / `device_from` / `app_version` (THE DEVICE RULE: the report's own fields, then the heartbeat's, then the `handheld` block, then the decoder's name; the table brought up to date once, the old file set aside); the review scores against the same device; the proposals and the step hold's replay per device. **The onn alone: late frames 6.99 a minute (p90 15.8), 55 of 186 bad, not better away or by week; the tablet 0.0, 4 of 159.** BV's "better away", its away bad shares and its one-pad 0.0 no longer stand; for the onn, lateness does not rise with the rung; 69 of the step hold's 75 blocked steps were the onn's. B238 the build names itself (short hash, "+dirty"; versionCode the commit count), every report and heartbeat carries `app_version` / `device_class` / `screen` (the report also `debug_properties`), a touch press is noted for press timing; the hub passes them through; the four pairings tested. B239 `handoffs/ONE_BUILD_TASK.md` written, not run. **Open:** whether more pads make the onn later is now not known; every way back to the old builds is a version-code downgrade (the tablet takes files, not adb); three old suites fail at HEAD too (`b71_disc_swap`, `input_hold_b8`, `test_c3_f1_recovery_restart`) — `evidence/B237_DEVICE_AND_ONE_BUILD_GROUNDWORK_2026-11-30.md`.
- 2026-11-29 — Queue BX (the step hold adopted as the nineteenth line by session A; the user: one consistent app on the onn and the tablet; a 60-minute limit): B235 **done** — `tools/e1_suite.py` `ADOPTED` 19 (`STEP_HOLD`, preflight `drop_in_step_hold`), the counts in four tool comments, CURRENT.md's headings and REMOTE_TRUST.md's banner at nineteen; the live environ = ADOPTED, 19 drop-ins (the adb term not run). B236 **read only** — the handheld screen is a subclass of the TV screen (shared receiver, decoder, audio, sender, recovery, reports, press-timing hooks), not a copy. **Open:** no device class anywhere (a tablet session lands in the table: 158 of 346 play sessions, told apart only by the decoder's name); **BV's trend and pad contrast were the tablet against the onn** — the onn has not improved (late frames ~7 a minute, home and away; 55 of 186 bad), the tablet is clean (4 of 159); a touch press is not noted for press timing; no build names itself (both report 1.0 / 0.12.3); the tablet's `0a631e79…` install is not recorded; the plan to one build in seven steps — `evidence/B235_NINETEENTH_LINE_AND_ONE_APP_2026-11-29.md`.
- 2026-11-29 — Queue BW (BV's build order, the user's go: keep the raw rows, no step up while starved, a press timed end to end; a 180-minute limit): **built, not adopted, not installed** — B232 catchup keeps every play session's raw rows in `logs/session_review/raw/` (backfilled: 346 sessions, 0 summary only, 10.1 MB; never twice, never removed); B233 `PRIVYHUB_STEP_HOLD_STARVED=1` refuses a step up while a starved window (wan_telemetry's) lies in the last 180 s (absent = HEAD's decisions on recorded sessions); the replay: 75 of 169 steps up blocked in 33 sessions, 1.4 h a rung lower, 11-26 held at 5500 from 07:19; B234 the press stamp in PHI1's unread fields and the PHF1 frame tag, `PRIVYHUB_PRESS_TIMING=1` / `debug.privyhub.press_timing=1`, all four pairings tested, APK `124a954c…7465` built, not installed. **Open:** the replay cannot tell what the onn does at the lower rung; the capture time is not known after an in-place step; the stamp cannot see the pad's radio, the TV or the game's own frames (a per-system calibration would add those); no live press measured yet — `evidence/B232_KEEP_RAW_STEP_HOLD_PRESS_TIMING_2026-11-29.md`.
- 2026-11-29 — Queue BV (the user's guests reported input lag in the four-pad sessions of 11-26; "all sessions played ... a constant optimization process"; a 120-minute limit): **built, not adopted, not installed** — B226 `tools/session_review.py ingest`, one row per session in `logs/session_review/sessions.jsonl` (2,308 rows; 346 play, 24.2 h, from 11-03 — pads are recorded only from then); B227 late frames median 2.45 a minute, p90 12.6, better away from home since W47, the hub on time in every play session, the lateness on the onn (83 % the onn's decoder itself), the live ladder blind to it (171 steps up, 1 down since 11-03); B228 `review` / `catchup` (timer written, not installed; after-session behind `PRIVYHUB_SESSION_REVIEW=1`, absent); B229 the waits by design; B230 / B231 designs. **Open:** input → photon still measured nowhere (B230 needs an APK); 2-s rows 10-22 → 11-02 already gone and the keeper drops 11-03 on 12-03 (keep-raw proposal, 0.30 MB a play hour); the starved step-down (`PRIVYHUB_WAN_ADAPTATION`) not live; three or four pads away n=3 — `evidence/B226_SESSION_REVIEW_2026-11-29.md`.
- 2026-11-25 — Queue BU (BS's change 1: the templates' synthetic glyphs were checked only for "one glyph"; on T92 58 of 192 were joined cuts; a 40-minute limit): **built** — B224 the score path's template stream keeps a synthetic glyph only when valid as a test variant is (one glyph, at least SYN_OWN of its cut ink pasted, its cut box within 2 px of the pasted glyph's size; the same code), redrawn from the same stream up to 24 draws, fewer recorded; a title with no draw thrown away byte for byte as before; letters untouched. B225 in scratch: **T92 (as it stands) plan "Nothing more is needed.", train PASS (23 cells)**, 88 draws thrown away, 192 made, margin_needed 0.2548 (was 0.1968); T90's cells equal BS's. **Open:** T92's real rules were trained before B224 (Cowork decides a retrain); a redraw moves every later draw in the one stream, so one joined cut changes the other glyphs' templates too — `evidence/B224_TEMPLATE_VALIDITY_2026-11-25.md`.
- 2026-11-25 — Queue BS (BR's change 1: T92's two unread 6s were joined cuts, 62 px around a 35 px glyph; a 30-minute limit): **built** — B221 a test variant is valid only when its cut box is within 2 px of the pasted glyph's width and height (besides B214's two conditions); test variants only. B222 in scratch: **T92 (as it stands) plan "Nothing more is needed.", train PASS (23 cells)** — 1, 4, 6 seen once (8 of 8 each); T90 still 6, 7, 8 (its 8: margin misses). **Open:** the templates' synthetic glyphs are not size-checked — on T92 58 of 192 are joined cuts (T90: 0); T90's 8 and the seed (BR) — `evidence/B221_VARIANT_SIZE_2026-11-25.md`.
- 2026-11-24 — Queue BR (T92's 6, once seen, refused by session A's run with 6 of 8 valid variants read; a 45-minute limit): **not built, by the queue's condition** — of the six valid test variants read "?" (T92's 6, T90's 8), five failed on the margin (T90's 8: 0.20-0.22 against 0.2345), so no threshold was widened. T92 (as it stands) plan / train: "Still needed: a final score with a 6 in it (either player)." **Open:** (1) T92's two "?" 6s are cuts ~62 px wide around a 35 px glyph — the pasted 6 joined with leftover ink, passing B214's 85 % own-ink share; the share does not bound the cut's size; (2) a once-seen digit must clear the title's margin_needed, which one more save can tighten (T92: 0.1039 → 0.1968 when 03-01 came in); (3) T90's 8 and 9 turn on the seed — `evidence/B219_ONCE_THRESHOLD_2026-11-24.md`.
- 2026-11-24 — Queue BQ (the once rule's variants fixed as a property of how a variant is made, before any title ran again; a 75-minute limit): **built** — B214 a test variant is valid only when cut as one glyph with at least SYN_OWN 0.85 of its ink pasted (redrawn up to 24 draws, eight needed, never in the templates); B215 plan runs train's gates 2-3, its last line the whole ask (= train's); B216 register passes on begin, other and one ending on the new path and keeps the survey; B217 B181 / B185 back on the pre-BP noise. B218 once each: **T90** plan / train "Still needed: 6, 7, 8" (3 4 9 seen once; 8: 4 of 8 valid variants read as 8, 4 not read); **T92** plan / train "Still needed: a final score with a 1 in it and a final score with a 3 in it" (4 6 seen once; 3: 6 of 8 read as 3, 2 not read). **Open:** a digit learnt from one save has a threshold from that save's glyphs only — valid shifted copies of the same glyph fall outside it (never read as another digit) — `evidence/B214_VARIANTS_AND_WHOLE_ASK_2026-11-24.md`.
- 2026-11-24 — Queue BP (Cowork's audit of BG-BO: T90 / T91 added, T92 stopped at label twice, the tool a stack of per-title rules; the user's five steps; a symbol seen once counts with synthetic checks; a 3-hour limit): **built** — B208 `survey` (the session marks each player's result region once; kept in the binding), B209 `label` on the regions, `plan` (its last line the whole ask), `train` (the once rule: rigidity >= `BARS["rigid_min"]` 0.0995, set from T90 0.5693 / T91 0.1990 before T92), B210 the hub keeps each score / letters result under the title's code (both flags). T92 on the new path: **plan: "Still needed: a final score with a 1 in it (either player)."**; train FAIL — 1 never seen, 3 and 6 seen once and not counted (7 of 8 synthetic variants read). **Open:** one synthetic variant per glyph cuts badly (distance ~0.5-0.95 against ~0.3) and blocks the once rule for T90's 8 / 9 and T92's 3 / 6 — a training artefact, not changed after T92 was seen; plan's ask does not name a once-seen symbol train later refuses (T92: plan asks for 1, train for 1, 3, 6); a region whose box is a whole panel gives the panel as the line (the session then answers with a rectangle); T90 on the new path needs 6 and 7 (finals only); **B212's per-picture noise makes B181 (1 test) and B185 (3 tests) fail, on HEAD's code too** — the made-up font's tight thresholds, no longer hidden by test order (assertions unchanged) — `evidence/B208_SURVEY_PLAN_TRAIN_2026-11-24.md`.
- 2026-11-24 — Queue BO (BN's learn on T92: 5 shown by one save only, and left out end_P2 read right in 14.0 s against 2.0; the user saving one more match meanwhile; a 60-minute limit): **built** — B205 synthetic training for the score kind, B192's way: every labelled real glyph (finals, cells, stats) scaled to the heights its group is drawn at, pasted over the title's own pictures, a fixed seed, held-out glyphs read before training stops; templates only (a digit's synthetic glyphs weigh at most as its real ones), every gate measured on real glyphs. T92 on its six saves: learn FAIL on the two cells about 5 only; **left out end_P2 2.0 s** (met; was 14.0). **Open:** training stopped at its 4-round cap with 25 of 36 held-out glyphs read (training only); learn takes longer (T92 7 min 10 s, was 4 min 04 s); uncapped, the synthetic glyphs lowered the real margin under the bar — the cap is a choice made after the hashed design — `evidence/B205_SYNTHETIC_DIGITS_2026-11-24.md`.
- 2026-11-24 — Queue BN (after BM, T92's learn asked for one more match showing 1, 3, 4 or 5; the user: no more matches, use what the six saves show, synthetic data as agreed; a 90-minute limit): **built** — B204 the label stage reads every number on a score title's final screen (finals, period cells, a stats table's rows after `:`; only the final is the result; the stats have no sum — the two readings, the read-back and the last look guard them); glyphs of the score's font at another size count as their digit when every one-digit pair across sizes is nearer than every two-digit pair (T92: 0.652 against 0.830, the learner's own 0.6745 against 0.8296). T92 from its six saves: register PASS, label PASS, learn FAIL — 1 and 4 learnt from one save each, 3 in two saves, **only 5 short** (one save, once at each size, the two 0.652 apart, neither reading the other back). **Not built:** B205 synthetic training for the score kind (the limit). **Open:** a cross-size sample reads the big digit slowly (T92's left-out end_P2 read 03 right only after 14 s, bar 2 s); a stat misread as a digit no other save shows is caught only by the last look — `evidence/B204_EVERY_NUMBER_2026-11-24.md`.
- 2026-11-23 — Queue BM (T92's first run stopped at label: every number on its final screen is drawn with two digits and a leading 0, the session read them as single numbers, and the tool took the hollow inside each final's leading 0 for the score; `--find` ignored the user's words; the session asked the user to make saves slots 1-3 already held): **built** — B200 a score title's numbers read as drawn, leading zeros included (the value for every check, the glyphs for every count; a title that does not pad unchanged); a place whose glyphs are the same shape in saves labelled with different digits never taken; line-score cells off the final's line (a box of small cells) found where they are, in their own template group, teaching no final's digit; B201 `--find` lists the system's titles and matches the user's words itself (the whole name, the name without its region, or every word), a few candidates named for the chat only; B202 ADD_GAME_TASK: register first, a save asked only when register names it missing, no "other teams / characters" for score and letters, the highest score's later change taken as said. T90's and T91's label and learn verdicts byte for byte the same. B203 T92: register PASS, label PASS, learn FAIL — one more match showing 1, 3, 4 or 5. **Open:** the same-shape rule lets a place stand with one save left out (so one misread save is named by the read-back); with only three saves a junk place can stand that way and the read-back then fails safe; T92 needs each of 1, 3, 4, 5 twice in the finals — at least three more matches; T92's finals sit on a moving background that drops a glyph for 1-3 s in about a third of the pictures (the hub's 3 reads come first today); the running companion reads the changed reader only after its next start — `evidence/B200_DRAWN_PLACES_FIND_2026-11-23.md`.
- 2026-11-23 — Queue BL (the next title, T92, a two-player sport whose short match ends 2-1 or 3-0, rarely more: the `score` kind needed every digit 0-9, so a title whose scores never reach some digit could never pass): **built** — B198 `register --max-score N` (score only, kept in the binding): learn's every-digit cell needs only the digits a number 0..N can show, the others recorded "not expected", its line names only expected digits; the spec carries N and the hub reads a final above N as unreadable, given up by B182's rule, never a guess; without the flag, today; B199 the task asks the highest score and whether a match can end level (a draw: nobody wins, half the winner's coins each, as the PC side's note sets it). **Open:** with every final (and every line-score cell) a single digit, B178's place choice can take another fixed single shape — a panel, a heading bar, a quarter column — for the score, because every reading fits it and the tallest ranks first; label then fails safe on "the numbers at one place in every save" (or the last look shows the tiles are not digits), never a wrong result — T92 may stop there; a lower N asks fewer digits but gives up more matches; the running companion reads `max_score` only after its next start (session A's bench restarts it) — `evidence/B198_SCORE_MAX_2026-11-23.md`.
- 2026-11-21 — Queue BK (T91's second run: solo FAIL — three switches read against four, the user readied 2.3 s after the practice, and S not met at the go; close FAIL — two files changed, which not on record because close ended the befores in the same run): **settled and built** — B195 the two files are T91's slot 9 and its picture, the hub's own hold scratch written during the real match, neither the user's (no user slot changed); B196 close lists each changed file by root, kind and hashed name before it ends the befores, the hub's slots 8 and 9 left out by kind and root; B197 solo needs the real match's go and end read, a practice's switches may be listed, its line says to wait on the load screen. **Open:** T91's solo still stops on S at the go (sound back at 4.05 s against 4.0, a 70-underrun row; the user saw stutters during a large download on the same network) — not investigated; session A runs solo and close again — `evidence/B195_CLOSE_NAMES_SOLO_SWITCHES_2026-11-21.md`.
- 2026-11-21 — Queue BJ (T91 stopped at learn under `winner`: its end screens' backgrounds differ every match, so no whole-screen spec could be learnt — not even the begin was recognised; the user declined more saves and set the design: read each player's letters in its corner, the one who spells the word lost): **built** — B190 settled (the user's own start holds still and serves as the begin, recognised by its own still picture; `winner` failed at the screen gate itself: the mid-match save is the begin's picture with other middle text, 0.093 from the screen reference against the screens' own 0.221); B191 the `letters` result kind behind both bench flags (`register --result letters --word <the word>`, two players; the label stage reads each player's corner; learn reads the real saves only, left-out included, a moving screen never ended; the hub's listing a winner entry); B192 synthetic pictures (the letters' own pixels over patches of the title's other pictures) train the reader until every held-out one is read, never counted toward a pass; B193 the task's words. T91 from its six kept saves in a scratch: label PASS, learn PASS. **Open:** four players are refused (who of the other three won is not on that screen); a letter no save shows is never read (no result for that match); a background in a player's letters' own colours behind its corner is no result at the hub; the reader is in the tools folder, so the running companion reads a letters title only after its next start (session A's bench restarts it); session A has yet to run label and learn T91 for real — `evidence/B191_LETTERS_KIND_SYNTHETIC_2026-11-21.md`.
- 2026-11-21 — Queue BI (T90's second run stopped at label: its overtime save, whose rows add up and whose finals the left-out reader read right, was refused because no other save fills its OT1 column; the ask to the user then named no match and took a final alone): **built** — B185 a column only one save fills is learnt from that save and, read by a reader learnt without it, "shown only here" — never a misread, never read again, never asked of the user; B186 a digit one save shows at least twice is learnt from it when each of its glyphs is read back by that save's other glyphs and the title's across-save glyph spread is within its within-save spread + 0.05 (T90: 0.401 against 0.418); B187 the user is asked only when a save's two readings differ twice or its sum fails twice, by the match (who won, the final as read at run time only, when and where it was saved), for the cells in doubt in the line score's own form, with that one picture in this repo's git-ignored logs/add_game_ask/ (removed by close); B188 the task's words. T90 from its seven kept saves in a scratch: label PASS, learn PASS. **Open:** a digit only one save shows, misread as another digit only that save shows in every glyph with the sums still adding up, is caught only by the last look; a one-save digit drawn differently in other matches is caught only through the title's other digits' spread; B178's made-up title reads its 5s and 8s at some noise seeds only (HEAD too; the new tests pin their seeds); session A has yet to run label and learn T90 for real — `evidence/B185_OVERTIME_ONE_SAVE_ASK_2026-11-21.md`.
- 2026-11-20 — Queue BH (BG's three gaps: a final score with a digit never learnt froze the board up to 900 s; a glyph misread the same way everywhere got through; T90 could not pass on its six saves): **built** — B181 the label stage reads the whole line score (each quarter, overtime and the final) and checks each side's cells add up to its final, the digits learnt from every number, the left-out cell over every number, learn passing only with every digit 0-9 shown by two saves; B182 a final screen read K times with a number not read is given up at once (no result, no winner); B183 the last look at every glyph by the digit it was read as (BG's every-4-read-as-9 now caught); B184 the template's one exception and a final screen's anchor the first picture held 3 s. **Open:** T90 still needs one more saved match whose line score shows 1, 3, 4, 6, 7 or 8 (4 and 6 never shown yet); a title whose screen shows only the final needs 5 end saves at the very best, often the cap, and one whose scores never reach a digit can never pass — `evidence/B181_SCORE_EVERY_DIGIT_2026-11-20.md`.
- 2026-11-20 — Queue BG (T90 stopped at learn: its final screen shows each side's score; the winner kind learns one look per ending and could not read it): **built** — B178 the `score` result kind behind both bench flags: a `label` stage puts two pictures of every end save's final screen (and each side's number cut out) off the repo, the session reads them and passes the numbers, the tool checks every reading (the two the same, the role's player ahead, the numbers at one place in every save, read back by a reader learnt without that save; the misread save named, the user asked only after a second disagreement); learn learns each side's place and the title's own digits (spec version 4, PIL + numpy, a digit never by nearness alone) and reads every save with a spec learnt without it; the hub passes the real numbers, the winner the side ahead, a tie a draw; B179 the task stops at the questions for a way of showing who won the tool has no kind for. **Open:** T90 needs at least one more saved match whose final score shows 1, 3, 8 or 9 (each now shown by one save only); a digit no save has shown is never read on the hub, so such a match waits (no result) until it is ended; one glyph misread the same way in every save gets through; the board pays a tie as two winners ([10, 10]) — the PC side's call; B167's anchor would label a final screen held for less of its run than a later screen on that later screen — `evidence/B178_ADD_GAME_SCORE_KIND_2026-11-20.md`.
- 2026-11-20 — Queue BF (no bar read a match the spec had not learnt from; one save per ending with other characters passed on who was playing): **built** — B175 every save read by a spec learnt without it (one `left out:` cell per save, the replay's own 2.0-s bar, never another ending; the line for one more save follows it; the spec written still from every save; rehearse carries it, bench unchanged); B176 the same match saved twice (64 x 48 grey under 1.0, H7-V1's kept number) named and counted as one, a save in the wrong role named only where a relabel mends the spec from every save, nothing asked until cleared. **Open:** a near-alike title now needs at least three saves per ending (a far-apart one two) and may reach the cap when one match's characters appear under both winners; T88's rehearsal needs three wins each; a title whose end screen never changes between matches would have its second saves named the same match — `evidence/B175_ADD_GAME_LEFT_OUT_2026-11-20.md`.
- 2026-11-20 — Queue BE (rehearse T88 still FAIL on learn's own bars from one still save per ending): **built** — B171 several saves per ending (end_P1, end_P1_2 … end_P1_4, each one more source to the learner; register asks two per ending from the start; when learn's separable / margin / unknown / replay cells are not met its page names in one plain line the next save to add from a different match, and at four saves an ending says the end screens cannot be told apart this way; the same bars every time; rehearse takes a kept extra the real rules end on as a source and keeps the saves it collects); B172 close (and register) end the solo mark and the befores. **Open:** rehearse T88 FAIL as it falls (margin 0.0165) and names end_P1_2 — T88's rehearsal needs the user's end_P1_2 and end_P2_2, each from a match with other characters; learn's bars never test a match the spec did not learn from (a made-up three-look spec missed a fourth look) — `evidence/B171_ADD_GAME_MORE_SAVES_2026-11-20.md`.
- 2026-11-19 — Queue BD (the add-a-game tool's first use on T88: register, learn, solo with all 11 cells and close PASS, B153 proved on the onn — four planned switches 1.06-1.32 s, the sound's gap 69-570 ms; rehearse FAIL "RetroArch exited during startup"; the user: "Board flashed for a second before load screen again", "Which game?"): **built** — B167 learn's picture source starts (RetroArch had no display; now the hub's display, its own core and core options; every failure a name-free reason, RetroArch's log off the repo; learn's labels anchored on the screen that stays; rehearse takes the rules folder's begin); B169 solo's "the board showed one card" cell and the files' before for a title already added; B170 the task asks the game's name once in chat, never slot 1 under a setup. OPEN: **rehearse T88 still FAILs on learn's own bars** — one still save per ending cannot separate T88's two end screens (a small win tally); a new title whose endings differ only a little will need each ending saved in two different matches; the board's second after a practice not found in either board file's code (B168: what to measure on the hub) — `docs/memory/evidence/B167_ADD_GAME_PICTURES_START_2026-11-19.md`, `B169_SOLO_TWO_CELLS_2026-11-19.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-19BD.md`
- 2026-11-19 — Queue BC (Cowork's five gaps in the add-a-game tool before it runs alone; the board check's one FAIL in nine): **built behind the bench flags** — B162 solo's one-title setting (the hub lists the title under test alone for its player count while a solo runs; memory only, cleared by the read, close or any restart), a cell that the mini game played was this title, S with a switch followed within 4 s listed not read (four read), the title's in-game saves recorded at close (never a cell), solo's lines for one person with the pads' own button words; B163 `rehearse` (learn's whole real path on a title already added, into a scratch rules folder; the real one's every sha256 a cell) — **found: T88's and T89's kept folders have no mid-match state and the learner cannot learn without one** (one save by the user, `--collect other=<slot>`; T89 also lacks three results rows); B164 the FAIL was my check's own bookkeeping (a press in the frame between the stand-in hub taking a practice's go and the board's gate, counted against the practice before), fixed in my check; not a fault at the TV. OPEN: A's first use on T88 (learn's real picture source, B153, B155, the PC side's cover and quiet host); adoption on the user's go — `docs/memory/evidence/B162_ADD_GAME_SOLO_SAFE_2026-11-19.md`, `B163_ADD_GAME_REHEARSE_2026-11-19.md`, `B164_BOARD_CHECK_RACE_2026-11-19.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-19BC.md`
- 2026-11-18 — Queue BB (the user: many more duels and mini games by a deterministic scripted path; four-player results "winner only for now"): **built behind the bench flags** — B157 `tools/party_add_game.py` (register, learn, bench, solo, close by a title's code; every bar from T88's / T89's numbers; refused without the stage before; no name written) with `handoffs/ADD_GAME_TASK.md` and its prompt template; B158 a sidecar's `"result": "winner"` (one-hot scores, the winner's seat); B160 my board file says `ELSEWHERE`. OPEN: learn's real picture source not yet run on the hub (the first new title's learn is its first run); A's first use (the solo on T88: B153 / B155 / the PC side's change on the onn); **the board pays [10, 5, 5, 5] for a lone winner's [1, 0, 0, 0]** — a winner-only payout is the PC side's; PS1 four pads untried in a party mini game; PS2 / GameCube need a paused load and frame advance (B159) — `docs/memory/evidence/B157_ADD_GAME_TOOL_2026-11-18.md`, `B158_WINNER_ONLY_2026-11-18.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-18BB.md`
- 2026-11-18 — Queue BA (after PP-H4: "a little jarring during transitions"; "audio lingered 15 seconds" after Home): **built behind the bench flags** — B153: the long planned switches (3.48-3.61 s, 8 of 20) were the old sound's stop running out a 2-s wait (the capture's ffmpeg SIGTERMed after its pipe stopped being drained, blocked on the full pipe until SIGKILL; reproduced with the real ffmpeg); a party's planned switch now kills the old capture and encoder at once and starts the new sound before the encoder's check (expected 1.0-1.4 s, bound 1.6 s; no sound 0.4-0.8 s, bound 1.2 s); B155: the `minigame_launch` row's `"keys_written"`; B154 settled, no code: the sound after Home is the app's 12-s surface hold playing what the hub still sends (the board's sound, its Escape pause not silent) — ending it at once is the app's (stop or mute the audio at a remote's Home), within ~0.6 s the hub's (silence the sender while a client stall holds a party board paused). OPEN: adoption on the user's go; A's solo check of B153; the users' own stop path keeps the 2-s wait — `docs/memory/evidence/B153_PARTY_SWITCH_LENGTH_2026-11-18.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-18BA.md`
- 2026-11-18 — PP-H4 (four people, four pads; the board at `674407d`): **MET** — part 1 and the self-proof's S met; two rounds' ends in T89 and two duels in T88, each the users' winner and the board's credit; five practices all left by Select, the band in exactly those; S met on all 18 switches; Home / RESUME, END; a first two-player start (the onn saw two pads) stopped and relaunched; C's two keys read at 3 of 7 launches. OPEN (the PC side): the host speaks on the load screen — the users: "host should not speak on load screens ever"; the board shown for a second before the load screen; (B) the sound ~15 s after the onn's Home, the switches "a little jarring" — `docs/memory/evidence/PP_H4_2026-11-18.md`
- 2026-11-18 — Queue AZ (before PP-H4: T89 goes on from its character screen only with Start, the button that left a practice, so a four-person T89 practice would have ended at the first try to start the fight; the user's choice: "Select/Share"): **built behind the bench flags** — a practice is left by a Select (Share) press on any pad, one already held at the hand-over counting only once let go and pressed again, or by its 90 s; Start reaches the game as in a real one; Select still never reaches a game before a real go; the row `minigame_practice_end` `"by": "select_button"`; the band says "PRACTICE — press Select (Share) to go back" (rows 36-85, columns 318-960 of 720p, inside the inner 90 %) — OPEN (PP-H4 with these words) — `docs/memory/evidence/B151_PARTY_PRACTICE_LEFT_BY_SELECT_2026-11-18.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-18AZ.md`
- 2026-11-18 — Queue AY (after PP-H3d: the sound back after every switch that could be read; the user's "The practice band was there (maybe a little too high, it was partially cut off)"; the board silent until the PC side's new sounds were imported on the hub; a practice the board never sees playing): **built behind the bench flags** — the app shows the whole frame (no crop: the cut is the TV's overscan), so the band now sits inside the frame's inner 90 %, as wide as its words (rows 36-85 of 720, 3.8 % of a 4:3 picture); at the board's launch the hub tests the board's folder (every `.import` sidecar's imported files and their md5, 22 ms) and, when something is not prepared, runs Godot's own import first, bounded at 20 s, with a `board_import` row (3.8 s cold; it writes only the git-ignored cache); the board takes a practice as come and gone when the hub's practices count rises (the load screen again, the next choice at once) and logs "load screen again" — OPEN (PP-H4, four people, written afresh; the switch's own second or so with no sound) — `docs/memory/evidence/B147_PARTY_BAND_INSIDE_2026-11-18.md`, `B148_PARTY_BOARD_PREPARED_2026-11-18.md`, `B149_PARTY_UNSEEN_PRACTICE_2026-11-18.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-18AY.md`
- 2026-11-18 — Queue AX (after PP-H3c's second try: the user's "Audio was missing for half the fight" and the practice banner they asked for): **built behind the bench flags** — the sound was silent after every planned switch because the hub's audio sender began each stream at sequence 0 and the app drops what is behind what it has already played (only a new client session or the app's own restart starts it over); the rule predicts every silent stretch of the sitting within one heartbeat row; now a planned switch continues the audio's sequence and timestamp (the users' own starts unchanged; the app not changed); a practice's stream carries a band "PRACTICE — press Start to go back" drawn by the encoder only (the title's window untouched; +0.38 ms CPU a frame); Select held through practices; the board's load screen shown again behind a practice and its log lines for each choice and decision — OPEN (PP-H3d, the user alone with two pads, reads the sound from the onn's heartbeat after every switch; then PP-H4; the switch's own ~1.5-3.3 s gap of no sound is unchanged) — `docs/memory/evidence/B143_PARTY_AUDIO_ACROSS_SWITCH_2026-11-18.md`, `B144_PARTY_PRACTICE_BANNER_2026-11-18.md`, `B145_PARTY_SMALL_THINGS_2026-11-18.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-18AX.md`
- 2026-11-18 — PP-H3d (the sound across every switch, the practice band; the user alone, two pads): **NOT MET as pre-registered on one switch only** — S met on every switch the user played through (sound 0.6-1.6 s after each) but not on the self-proof's own switch, which A ended 1.5 s later; B, L, P, LS, F, R, PS, M, E, U, W met; the board had been silent (its new sounds never prepared on the hub; Godot's import run on the user's word); OPEN (Cowork): S's read for a switch followed within 4 s; (B) the band a little high, partly cut off — `docs/memory/evidence/PP_H3D_2026-11-18.md`
- 2026-11-18 — PP-H3c second try: **MET** — the user alone with two pads; part 1, the streamed self-proof, four load screens PAUSED to every go with no reload, practices by Start and by time, two real matches end_P1 [1, 0] credited to seat 1, Home / RESUME, END; files unchanged; OPEN (B): audio missing for part of the second match (the onn's audio queue empty, underrunning) and the user's ask for a practice banner; PP-H4 may be offered — `docs/memory/evidence/PP_H3C2_2026-11-18.md`
- 2026-11-18 — PP-H3c: part 1 MET on the bench (the board's checks PASS, a held T88 start ready, paused, no reload, end_P1 [1, 0]); part 2 not run — the onn refuses the hub's adb key ("unauthorized", no box) and the user stopped the sitting to look into it; flags off, eighteen lines — OPEN (the user: the onn's adb), then PP-H3c again — `docs/memory/evidence/PP_H3C_2026-11-18.md`
- 2026-11-18 — H7-V6b (queue AW's clean window on the bench, unattended, PRIVYHUB_H7=1 and PRIVYHUB_PARTY=1 for the task only): **T88 MET, T89 MET** — every party launch wrote both keys "false"; each preparation one frame-advance row ("changed", "paused"); the start read at the first read (1.0 s) with no mask in all seven preparations; PAUSED at every proof second; no reload at any go; T88's ends [1, 0] / [0, 1], two practices by time; T89's places / scores / seats as H7-V5b; the users' files unchanged; step 5's pictures not taken (A's grabber had no DISPLAY); a practice's way back mutes ~1.15 s (14 frames); the onn's adb "unauthorized" — PP-H3c may be offered — `docs/memory/evidence/H7_V6B_2026-11-18.md`
- 2026-11-18 — Queue AW (a clean window for a party mini game — after H7-V6 not met for both titles: B137's order held, but neither start was read in the paused window; H7-D2's pictures showed RetroArch's own text on it — "Paused.", the launch's notices, a content banner — and, for T89, a begin not yet on the window after two frames; B139 RetroArch's text off, B140 the begin made sure of, B141 Select held, B142 A's bench re-sketched): **built behind the bench flags** — a party mini game's own launch now writes `video_font_enable = "false"` (and `menu_show_load_content_animation = "false"`) into its session config: nothing of RetroArch's on the window, paused or running, while the users' own launches stay as they are; after the paused load the hub advances frames in growing steps until the window has visibly changed (or gives up at once, "the title did not show its starting point"); the pads' Select (RetroArch's hotkey button: with L1 / R1 / Start / R3 it loads, saves, quits, unpauses) no longer reaches a held title; the mask did not make T88 worse on its own pictures (it read the start 54 / 54) — the hub's masked reads came before the begin was on the window — OPEN (H7-V6 again with these; then PP-H3c, then PP-H4; T89's frame count, and so its mute, only the bench shows) — `docs/memory/evidence/B139_PARTY_CLEAN_WINDOW_2026-11-17.md`, `B140_PARTY_BEGIN_SHOWN_2026-11-17.md`, `B141_PARTY_SELECT_HELD_2026-11-17.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-17AW.md`
- 2026-11-17 — H7-D2 (why H7-V6's paused starts were missed: pictures and reads frame by frame, and the board's held start with 30 more frames, unattended, PRIVYHUB_H7=1 and PRIVYHUB_PARTY=1 for the task only): **MET** — T88: the begin is on the window from 2 frames with only RetroArch's "Paused." in a corner; unmasked it reads just out (0.088-0.092 against 0.082) at every frame count, start only running; the party's mask of the corner makes it worse (0.1212) — given up; T89: start unmasked from the 2nd read with 0 frames, and masked with 32 frames ready at 2 s (0.034); the users' files unchanged — OPEN (B): T88's masked paused read; T89's frames — `docs/memory/evidence/H7_D2_2026-11-17.md`
- 2026-11-17 — H7-V6 (B137's order on the bench: each title prepared paused behind the board, unattended, PRIVYHUB_H7=1 and PRIVYHUB_PARTY=1 for the task only): **T88 NOT MET, T89 NOT MET** — each title held under its cheat setup with its begin loaded, one frame advance (2 frames, paused, mute ~0.2 s) and PAUSED at every second, no route before a go — but neither paused start screen was recognised in 15 s (T88's last read 0.1641 against 0.082; T89's 0.2367 against 0.0932; running, H7-V5b read 0.0117 / 0.0257); no picture kept, so what the paused window showed is not known; the users' files unchanged; the onn's adb "unauthorized" — OPEN (B): see the paused window, then the fix for both; H7-V6 again; PP-H3c waits — `docs/memory/evidence/H7_V6_2026-11-17.md`
- 2026-11-17 — Queue AV (no press reaches the title before the go — the fault Cowork found in B133: the title ran behind the board from its load until its start was read, with nobody routed, while the load screen asks every player to press confirm; on T88's select screen that press picks a character and two players readying up sent the title into a fight before its start was read — "not recognised", a draw, every duel; B137 the fix, B138 A's next two tasks sketched): **built behind the bench flags** — from the launch's answer to the go the title is never resumed: paused, every pad held neutral and every report dropped for ~0.2-0.3 s (the board loses those presses too) while the begin is loaded and two frames are advanced (RetroArch's own frame advance: the PS1 core shows a state loaded into a paused core only after a frame; the N64 core's load runs one, reading the pads), then the hub reads the paused window — with RetroArch's "Paused." corner painted out first (its text breaks T88's reading: 0 of 150 kept start pictures read with it, 150 of 150 with it masked); the go starts the title on its begin with no second load; HEAD's code under the same presses gives "not recognised" in the tests — OPEN (H7-V6 on the bench with B137's order, T89's paused read shown there; then PP-H3c, the user alone with two pads, before PP-H4; a title not recognised paused would need the fallback, not built) — `docs/memory/evidence/B137_PARTY_NO_PRESS_BEFORE_GO_2026-11-17.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-17AV.md`
- 2026-11-17 — Queue AU (choose, load, ready or practise — the user's asks: a load screen while things are situated, a mini-game selection, a ready check with no limit, practice from the load screen; B133 the title prepared behind the board, B134 the names and practice, B135 the board's script, B136 A's tasks re-sketched): **built behind the bench flags (the hub) and in my two board files (uncommitted there)** — the onn keeps seeing the board while the title is opened and read above it (the stream grabs the board's window by its id; the hub composites); the title runs behind the board only until its start is read, then waits paused, and the go loads its begin again; practice ends by any pad's Start or after 90 s and the title is made ready again — OPEN (the PC side's selection and load screens; H7-V6 on the bench, then PP-H4 with the screens; a Start press that leaves a practice also reaches the title; with no route set the players' presses on the load screen reach the title for the seconds it runs behind the board (T88 ~9-10 s) — undone by the go's reload; the onn's Home during the load screen gives the mini game up (a draw) before acting on the board) — `docs/memory/evidence/B133_PARTY_PREPARE_AND_GO_2026-11-17.md`, `B134_PARTY_TITLES_AND_PRACTICE_2026-11-17.md`, `B135_BOARD_CHOOSE_LOAD_READY_2026-11-17.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-17AU.md`
- 2026-11-17 — Queue AT (after H7-V5 / H7-D1: B129 the watcher's window, B130 the recognition window under a cheat setup, B131 SAVE / LOAD during a hub mini game, B132 A's H7-V5 re-sketched): **built behind the bench flags** — T89's watcher pictures were the desktop because the watcher kept the first game's window rectangle for the companion's life (T88's full screen, run first); it now takes the window owned by the game's own process, found again for every new game (offline: T89's start read from the 2nd picture, 0 fights read as the screen); under a cheat setup the start may take 15 s (RetroArch's notices kept T88's first start to 9.00 s) — a wrong screen then says so 7 s later; the onn's SAVE / LOAD during a mini game now get a plain mini-game line — **correction: queue AS's line above ("would write / read the users' setup slots") was wrong**, the manager has refused them since B110 (nothing sent, no slot touched) — OPEN (H7-V5 again; a refused SAVE shows the onn's raw "HTTP 4xx: {…}" dialog; a mini game's stop still flushes the title's in-game save into the setup) — `docs/memory/evidence/B129_H7_GAME_WINDOW_2026-11-17.md`, `B130_H7_RECOGNISE_UNDER_SETUP_2026-11-17.md`, `B131_PARTY_SAVE_LOAD_REFUSED_2026-11-17.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-17AT.md`
- 2026-11-17 — Queue AS (everything unlocked, the user's ask: the users' cheat setups for the mini games; B126 the readers on the unlocked screens, B127 the mini games under the setups, B128 A's next two tasks re-sketched): **B126 done, B127 built behind the bench flags** — H7-V3's T88 spec already reads the unlocked start / end P1 / end P2 (with less headroom), B122's T89 spec the unlocked and the locked start and the results; learnt with the new pictures, one spec per title reads locked and unlocked alike (no spec per setup); a mini game's sidecar may name its title's cheat setup (`cheat`: source, indexes, `profile_id`) — the setup checked on the hub before anything (else refused, nothing launched), the title launched with the onn's own Extras call, the setup's begin (`<game id>.<setup prefix>.state`) loaded into the setup's own states folder — OPEN (A's H7-V5 with everything unlocked, then PP-H4; the onn's SAVE / LOAD during a mini game are not taken and would write / read the users' setup slots (a SAVE also rewrites the setup's slot 0); a mini game's stop flushes the title's in-game save into the setup, as any play of it does; C2's T88 pictures 4-7 (RetroArch's notices) labelled `start` make the fold without the live run fail (one live fight read as the screen, as `unknown`) — fine with them `ignore`; the darkest gamma + offset pair drops the 1920 × 1080 unlocked screens to `other`, never a wrong class) — `docs/memory/evidence/B126_H7_UNLOCKED_SCREENS_2026-11-17.md`, `B127_PARTY_CHEAT_SETUPS_2026-11-17.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-17AS.md`
- 2026-11-17 — Queue AR (four players, the user's direction: the two-player title for duels, a four-player one for a round's end; B122 places, B123 T89's N64 start, B124 four seats, B125 A's next two tasks sketched): **built behind the bench flags** — the end-screen learner reads **a place for every player** from labels alone (spec version 3: one screen per class, the row's spacing and cells from the place labels, one reference per place pooled across the columns): on T89's pictures every held-out place right in five folds (eight in columns that never showed them), 0 wrong, no fight read as the screen, replay ended with the right rows 2 s after each Place row; T88 reads exactly as before; `h7-start` loads N64 begin states (into a paused core only); the places sidecar (4, 3, 2, 1 by default), scores in the seats' order; the board takes four pads and four seats, my board script plays two-player titles for duels and four-player ones for a round's end — OPEN (A's H7-V5 on the bench, then PP-H4 with four people; the PC side's one line in `game/minigame_picker.gd` so the hub's game is always taken on the hub — else every other time; one of 19,604 tone readings turned a right row to `unknown` (the darkest gamma + offset pair); a pointer standing on a digit for a whole results screen gives a draw, never a wrong credit; the user to commit the board's two files) — `docs/memory/evidence/B122_H7_PLACES_2026-11-17.md`, `B123_H7_N64_START_2026-11-17.md`, `B124_PARTY_FOUR_SEATS_2026-11-17.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-17AR.md`
- 2026-11-17 — H7-V5b (H7-V5 again after B129-B131, unattended, PRIVYHUB_H7=1 and PRIVYHUB_PARTY=1 for the task only): **MET** — T88 under its cheat setup recognised at 10.0 s, SAVE / LOAD refused during its mini game with the setup byte-equal, end_P1 [1, 0], end_P2 [0, 1], the mid-fight never ended; T89 recognised at 2.0 s with no picture failure, places [1, 2, 3, 4] and scores [4, 3, 2, 1] for seats 1,2,3,4 and 3,1,4,2; every file unchanged — PP-H4 may be offered — `docs/memory/evidence/H7_V5B_2026-11-17.md`
- 2026-11-17 — H7-D1 (why H7-V5's starts were missed: pictures and every read's distances, four passes, unattended, PRIVYHUB_H7=1 for the task only): **MET** — T88: RetroArch's notices cover a corner for ~8 s after the launch, the first start read at 9 s in the board's order (4 s when loaded 15 s later); T89: the watcher's picture is the whole 1920x1080 desktop, not the game's 960x720 window the spec was learnt from — never start in 45 reads, either order; nothing of the users' touched — OPEN (B): the watcher's window for T89; T88's start window after a launch — `docs/memory/evidence/H7_D1_2026-11-17.md`
- 2026-11-17 — H7-V5 (both mini-game titles under their cheat setups from the board's routes, unattended, PRIVYHUB_H7=1 and PRIVYHUB_PARTY=1 for the task only): **NOT MET** — the specs learnt equal to B126's expected numbers; each mini game launched under its setup with the users' unlocked begin loaded — but neither start screen was recognised in the hub's 8-s window (T88 0.0916 vs 0.082; T89 0.3175 vs 0.0932); each stopped, no retry; the users' files unchanged — OPEN (B): a longer window under a setup; what T89's window shows after a setup begin is loaded — `docs/memory/evidence/H7_V5_2026-11-17.md`
- 2026-11-17 — H7-C2 (the two mini-game titles with the users' cheat setups, unattended, PRIVYHUB_H7=1 for the task only): **MET** — each launched by the hub alone with its cheat setup (the onn's own call from loopback); the users' cheat slot 1 and the kept states loaded into the setup's scratch slot 8 (N64 only while paused); T88 141 and T89 102 pictures, no gap; every save-state file unchanged — OPEN, not blocking: T88's kept locked end states show the unlocked grid under the setup, but T89's kept begin stays locked under it, so T89's mini game needs the users' cheat slot 1 as its begin; the readers have not yet seen the unlocked screens — `docs/memory/evidence/H7_C2_2026-11-17.md`
- 2026-11-17 — H7-C1 (the first four-player game's pictures, T89, no flag): **NOT MET by one clause** — four pads joined (four ports); 794 pictures one a second, no gap; the stream normal (59.8 fps, 7000, no stall, no recovery act); the start and the first results screen SAVEd and kept off the repo; M4 played otherwise and kept; the clause: the hub's own `.state` changed with each SAVE (the SAVE goes through slot 0), against the pre-registration — OPEN, not blocking: after a RESUME the fourth pad re-joined ~1.7 min late once; `results_2` has no SAVE (no empty slot) — `docs/memory/evidence/H7_C1_2026-11-17.md`
- 2026-11-16 — PP-H3b (PP-H3 again with queue AQ's fixes, behind PRIVYHUB_PARTY=1 and PRIVYHUB_H7=1 for the task only): **MET** — part 1 on the bench fully met (P11b back to back with Home taken in 0.11 s; P14b END during a mini game taken in 1.09 s, exit 0); in the sitting four hub mini games from inside the board: three matches each the user's winner and the seat the board credited (one with the seats reversed), Home / RESUME inside one, END at the fourth's select screen (exit 0); seven hand-overs planned and switched, no recovery act, no board key, no bitrate step; the onn's held frame 0.46-0.58 s; every route within 2 s (max 1.503 s); Godot 17 % behind the title (was 98 %); the close clean, no SIGKILL — OPEN, not blocking: `ended` → the board's picture 2-3.5 s, one match's switches 3.5 s on the host; `status` 1.5 s at a title's launch — `docs/memory/evidence/PP_H3B_2026-11-16.md`
- 2026-11-16 — Queue AQ (PP-H3's two hub faults and the board at a full core, behind PRIVYHUB_PARTY=1 and PRIVYHUB_H7=1: B114 the hang, B115 the hand-overs, B116 the board idling, B117 A's PP-H3b sketched): **the hang named and gone** — the mini game's start held the manager's lock across the stream switch, whose end waited on the live bitrate controller's lock, held by a client-health report waiting on the manager's lock (a ~1.2-s window in each 2-s report; match 1 missed it, match 2's route landed 12 ms before a report); a test of two mini games back to back through a stubbed live stream with the onn's traffic hangs on HEAD exactly there and passes now: no lock across a launch, a stream start or stop, or a wait on another thread; every route < 2 s while a mini game is on (status from a snapshot; Home / RESUME / END taken at once, acted on in order); a start stuck 30 s given up by the hub; END always works; **the hand-overs planned** — the way back switches the stream to the board before the title stops, and both ways the recovery is told (a window: the client's video stalls and desyncs not taken, no Escape to the board, no escalation or bitrate step), a real stall still handled; **the board at 10 fps while it waits** (its own script; the CPU only the sitting can show) — OPEN (A's PP-H3b: part 1 on the bench with two mini games and the concurrent calls, then the sitting with three hub mini games and END during one; the real switch is still a full stream start, ~3.6 s each way, the last frame held ~4-5.5 s on the onn; the user to commit the board's two files; `tests/input_hold_b8` has one failure on HEAD's own code, 1347 ≠ 1348 ms) — `docs/memory/evidence/B114_PARTY_MINIGAME_HANG_2026-11-16.md`, `B115_PARTY_HANDOVERS_2026-11-16.md`, `B116_PARTY_BOARD_IDLE_2026-11-16.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-16AQ.md`
- 2026-11-16 — PP-H3 (PrivyParty steps 3-4: a mini game on the emulator from inside the board, B110 / B111 / B112 behind PRIVYHUB_PARTY=1 and PRIVYHUB_H7=1 for the task only): **NOT MET** — part 1 on the bench fully met (both kept end states → [1, 0] / [0, 1], the board back each time, its script's draw, F10 quit); in the sitting match 1 was right end to end (the hub end_P1 [1, 0], the board credited player 1, the user agreed) but **the hand-back found the stream down** (the title's stop took it; the recovery brought the board back after ~7 s with an Escape pause / resume to the board and a step to 5,000 kbit/s), and **match 2's start deadlocked the companion** (a lock held between the pads' route and the stream switch; every route timed out; the title stood paused; the onn showed no END) — closed by F10 to the board and the companion's restart (RetroArch SIGKILLed); nothing of the user's touched — OPEN (B: the deadlock, the hand-back's order, a back-to-back test through a live stream; the onn's END while a mini game is stuck; the board at a full core behind the title) — `## 2026-11-16 PP-H3` below
- 2026-11-16 — Queue AP (PrivyParty steps 3 and 4 behind the bench flags: B110 the hub's mini-game session, B111 the board's hub mini game, B112 a bench way with no client, B113 A's PP-H3 sketched): the board reaches a mini game → the hub runs the emulator title beside it, the seats' pads on ports 1-2, the onn's stream switched to it by a capture restart (session kept; the last frame held ~1-2 s, not yet seen on the onn) → the end screen read → the scores in the seats' order back to the board → everything handed back; the board's script swallows the pads while it waits; a bench release / watch with no stream for loopback only — OPEN (A's PP-H3: part 1 on the bench, then the sitting; the picture's hand-over time on the onn; three joins for the user — the onn's, the board's, the title's select; the PC side to commit the board's two new files) — `docs/memory/evidence/B110_PARTY_MINIGAME_SESSION_2026-11-16.md`, `B111_PARTY_BOARD_ADAPTER_2026-11-16.md`, `B112_NO_CLIENT_BENCH_2026-11-16.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-16AP.md`
- 2026-11-16 — PP-H2 (PrivyParty on the hub, step 2: the board game streamed to the onn with the user's pads, B108's launch behind PRIVYHUB_PARTY=1 for the sitting only): **MET** — the board's checks 25 of 25 on the hub (step 19 fixed on the PC side); the hub's own launch: fullscreen 1920 × 1080 window, one sound stream by pid, pads P1-P4, F10 → exit 0; the user started it from the onn, each pad drove its own figure, Home / RESUME paused and resumed (Esc), END quit (F10, exit 0), under Compatibility and Mobile; the stream 59.6-59.8 fps, bitrate never acted, no stall; sound flowing; nothing of the user's touched — OPEN (step 3 the adapter mini game; step 4 the stream switched between the board and the emulator; four pads for the board; SAVE / LOAD / Cheats / Mods shown but refused for the board; the onn's join asked again after every RESUME) — `## 2026-11-16 PP-H2` below
- 2026-11-16 — Queue AO (PrivyParty on the hub: B107 step 19's numbers, B108 the board as a launch behind PRIVYHUB_PARTY=1, B109 A's PP-H2 sketched): step 19 on the hub — the committed body model's Hips piece counts front 9, sides 4, back 18 (the bar: more than four) in every import and read raw with no import, the fifth side corner 0.089 short — the file, not the hub; the board as a game entry the onn starts as it is (no APK change), fullscreen by Godot's own switch, its window / sound by pid, the pads made first, Home / RESUME by its own pause key, SAVE / LOAD refused plainly, END by its quit key (F10) with SIGTERM only after 8 s with no exit — OPEN (the PC side: compare its body model's sha256; A's PP-H2 at the TV; not seen yet: fullscreen over the panel, its sound stream, SDL's pad order, the keys reaching the fullscreen window; the onn's join closes at two pads for the board) — `docs/memory/evidence/B107_PP_STEP19_NUMBERS_2026-11-16.md`, `B108_PARTY_LAUNCH_2026-11-16.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-16AO.md`
- 2026-11-16 — PP-H1 (PrivyParty on the hub, step 1: Godot 4.7.2 fetched and checked, the board game's 25 checks, the game on the hub's display under three renderers; no stream, no flag): **NOT MET by one check** — the fetch's SHA-512 equal to the published line; **24 of 25 checks pass; step 19 fails one of 125 assertions (the body's Hips piece "has a front, sides and a back") deterministically on the hub** though all pass on the PC; Forward+, Mobile and Compatibility each hold 60.0 fps every second in the heaviest scene with vsync on (all fit; headroom 146 / 334 / 370), Compatibility to carry forward; closed by the quit action (F10), exit 0, nine of nine; nothing else touched — OPEN (the PC side: step 19 on the hub; the window is 1920 × 1029 under the desktop panel; step 2 the streamed probe) — `## 2026-11-16 PP-H1` below
- 2026-11-16 — H7-V4 (the hub proves itself on the user's own stream, then three matches judged by T88's own end screen, PRIVYHUB_H7=1 for the sitting only): **MET** — on "ready", with nobody touching the pads, `recognised` true at three starts (4.0 s each) and both kept end states called on the right side 5.9 s after each load line; then three matches with characters the spec never saw as pairs (two other pairs and a mirror): `recognised` true before each, `ended` on the side the user named 2.0 s after the select screen returned and before "back", never during a fight; nothing of the user's touched; the stream undisturbed — OPEN (a watcher with no client for unattended proofs of new games; RetroArch's notice keeps a read `unknown` ~3 s after a load; a draw, a second game, four-player placements not seen) — `## 2026-11-16 H7-V4` below
- 2026-11-16 — H7-V3 part 1 (the whole live path with nobody at the TV, unattended, PRIVYHUB_H7=1 for the task only): **NOT MET — stopped at the stream**: the spec learnt B104's way equals B104's arrangement 3 in every number (score and replay included), and the game launches paused on loopback with no client, but **the stream to nobody is refused by adopted line 8** ("audio codec opus is required by this host … the client did not declare it in session/setup" — only a signed setup from a paired device can declare it, never a loopback one), so the pause cannot be released and `h7-start` refuses "the stream is not up"; no watch, no load; nothing of the user's touched; the flag off, eighteen lines — OPEN (B: a no-client path that leaves the adopted lines and the pairing alone — a watcher-only mode without the stream, or a bench-only loopback stream start; then part 1 again; the sitting waits) — `## 2026-11-16 H7-V3` below
- 2026-11-16 — Queue AN (H7, after H7-V2: B104 the reader made independent of tone, B105 the watcher's gaps behind PRIVYHUB_H7=1, B106 A's next task sketched): `tools/h7_endscreen.py` spec version 2 ranks each picture against its own tone and finds the game's picture inside the window itself — learnt from H7-V1's screenshots alone it reads 495 / 508 of H7-V2's live pictures right (the rest range-edge pictures read `other`), **0 fights read as the screen in every arrangement**, no reading changed under offsets ±30, gains 0.8-1.2, gammas 0.8-1.25 or their pairs, replay says `ended` 2 s after each select screen returns on the user's sides; a version-1 spec is refused ("learn it again"); the watcher: a start over a running watch replaces it, `recognised` true / false / null within 8 s of a start with the load (false = nobody plays), `POST /plugins/games/h7-stop`, `h7-start?keep=1` keeps the pictures it reads under runtime/h7_frames/ (~5 ms a picture), `last` with thresholds and version — OPEN (A's H7-V3 part 1 unattended, then part 2 at the TV only if part 1 is fully met; the mirror match and a draw not seen; at a 1.08 rescale the start reads `unknown`) — `docs/memory/evidence/B104_H7_TONE_INDEPENDENT_READ_2026-11-16.md`, `B105_H7_WATCHER_GAPS_2026-11-16.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-16AN.md`
- 2026-11-16 — H7-V2 (three matches judged by T88's own end screen, PRIVYHUB_H7=1 for the sitting only): **NOT MET — stopped by the user after two matches** ("it's clearly broken. You need to diagnose this first") — the start loaded both times, but the hub never said `ended`: it read every live picture, the select screen included, as `other`; **found after: the live window is ~13 grey levels darker than the headless frames the spec was learnt from** (absolute distances, threshold 14.66, the live select screen 19-20); with the offset taken out the same spec reads all 508 kept pictures right (both ends on the user's sides, no fight as the screen); also `h7-start` refuses after a missed end until the game stops; nothing of the user's touched; the stream undisturbed — OPEN (B: a tone-independent read and/or the spec learnt from this sitting's pictures; then H7-V2 again) — `## 2026-11-16 H7-V2` below
- 2026-11-12 — Queue AM (H7, the result from the game's own end screen: B102 the end-screen learner, B103 the mini game's start and result behind PRIVYHUB_H7=1): `tools/h7_endscreen.py` learns from labelled pictures alone where a mini game starts / ends and which side won — on the user's game's held-out frames the start, the P1 end and the P2 end told apart (576 / 576), 0 fight frames read as the screen; `POST /plugins/games/h7-start` loads the kept start and watches the game's window once a second (~12 ms, no frame lost, nothing written), `GET /plugins/games/h7-result` says `ended` and the side after 3 agreeing reads, sending nothing to the game — OPEN (A's H7-V2 at the TV, ~10 min: three matches, other characters, one mirror match); not seen yet: other characters on the select screen, the stream's own window, a draw, four-player placements — `docs/memory/evidence/B102_H7_END_SCREEN_LEARNER_2026-11-12.md`, `B103_H7_START_AND_RESULT_2026-11-12.md`
- 2026-11-12 — H7-V1 (the first frames for an end-screen detector, T88's five kept states run headless, unattended): 1,186 pictures under runtime/h7_frames/ (git-ignored); the end is announced by a large line of text over the fight, the winner's side by a round light and a post-match tally; OPEN: the "begin" save never reaches a fight (no timer on the select screen); the win line names only the character — `## 2026-11-12 H7-V1` below
- 2026-11-12 — H7-L2 (two timed contests on T88, the saved fight dropped in, 30 s, PRIVYHUB_H7=1 for the sitting only): **MET** — the hub named P1 at 140 / 72 (the user: "Player 1 won") and P2 at 128 / 140 ("player 2 won round 90%"); nothing of the user's touched; the stream undisturbed; OPEN: the end is invisible on the TV — in both contests the game's own round ended and reset the bars before the user read them — `## 2026-11-12 H7-L2` below
- 2026-11-12 — Queue AL (H7: B100 a fold not tested is not passed, B101 the timed contest behind PRIVYHUB_H7=1): a template with a fold over its cap reads at most "weak"; `POST /plugins/games/h7-contest?seconds=N` loads the mini game's kept state into the running PS1 / SNES game, arms when the bars fill, and names the leader when the clock ends — it ends running (the onn cannot resume a pause it did not ask for) — OPEN (A's H7-L2 at the TV, ~10 min) — `docs/memory/evidence/B100_H7_UNTESTED_FOLD_2026-11-12.md`, `B101_H7_TIMED_CONTEST_2026-11-12.md`
- 2026-11-12 — H7-L1 (the live read beside the user's eyes, T88's 2-player fight on the stream, PRIVYHUB_H7=1 for the sitting only): **MET** — at every pause the read's leader was the user's (140 / 110 P1, 110 / 110 even, 110 / 80 P1) and at the knockout 140 / 102 → P1; the stream not disturbed (442 reads, 0 errors, median 38 ms); L0 not run (no Continue: A's stage-1 error) and L5 not run (a menu); OPEN: a timed stop reading the leader when a clock ends; the number never reaches 0 at a knockout — `## 2026-11-12 H7-L1` below
- 2026-11-11 — Queue AK (H7: B98 the acceptance rule in the search, B99 the live read behind PRIVYHUB_H7=1): a (b2) or (c) answer no longer decides; `GET /plugins/games/h7-read` reads the kept rule from the running game (values, leader, "no winner yet"), changing nothing; on fixtures a read once a second leaves the frames unchanged (SNES 3,603 / 3,600, PS1 3,603 / 3,601 per 60 s) — OPEN (A's H7-L1 at the TV, ~10 min) — `docs/memory/evidence/B98_H7_ACCEPTANCE_IN_SEARCH_2026-11-11.md`, `B99_H7_LIVE_READ_2026-11-11.md`
- 2026-11-11 — H7-P3 (five states on T88: the user's two mid-fight saves added, unattended): evidence **"strong"**, decided, template h — **the game's cheat list's per-player pair reads who is ahead** in all five saves, mid-fight included; accepted; the proof met (5 × 3 of 3) → **T88's slots 1-3 erased** (the user's request; checked copies of all five kept); OPEN: the same read on a fight played on the stream (the independent check) — `## 2026-11-11 H7-P3` below
- 2026-11-11 — H7-P2 (the search with folds and cheat-list hints on T88's three states, unattended): the user's three saves held as checked copies off their slots; evidence **"weak"** (each winner seen once), not decided → no proof, **nothing erased**; the game's cheat list points at one per-player level pair that reads right in all three saves; OPEN: two more TV saves (a 2nd P1 end into slot 2, a 2nd P2 end into slot 1) for "strong" — `## 2026-11-11 H7-P2` below
- 2026-11-11 — Queue AJ (H7: B96 "decided" by held-out states and families, B97 hints from the game's own cheat list and a level that need not empty): "decided" = "strong" evidence only (two "end" states per winner, a family naming every held-out winner); on fixtures three states → "weak", five → "strong" and the planted rule; 23 of the hub's 116 cached PS1 cheat lists give hints — OPEN (A's H7-P2 on T88's states, unattended; with today's three states it can reach "weak" only; the user's two further 'end' saves make "strong" possible) — `docs/memory/evidence/B96_H7_HELD_OUT_AND_FAMILIES_2026-11-11.md`, `B97_H7_CHEAT_HINTS_AND_LEVEL_2026-11-11.md`
- 2026-11-11 — H7-P1 (the win-rule search on T88's three real states, unattended): the states checked and copied; the headless load matched the hub; B94's search **NOT DECIDED** (a 8,520 / b 3,084 / c 163,475; would split: a second "end" won by P1) → no proof runs, **nothing erased** (the user's three saves kept); OPEN: one more TV save, or a tie-break among identical-looking candidates — `## 2026-11-11 H7-P1` below
- 2026-11-11 — Queue AI (H7: B94 the win-rule search, B95 a state read as it stands): from labelled save states the tool finds candidate win rules and says "decided" only when one template leaves exactly one; on fixtures begin + one end is never decided, an end won by the other player decides it; a state loaded paused is read exactly (0 frames); the proof's statement corrected (a state replayed headless does not replay the fight) — OPEN (A's H7-P1 on T88's states, unattended) — `docs/memory/evidence/B94_H7_RULE_SEARCH_2026-11-11.md`, `B95_H7_STATE_AS_IS_2026-11-11.md`
- 2026-11-11 — HOME-12V (a short check, then H7's first state): APK `ca53df0d…` installed with every property empty (twenty); C58 the changed rows yellow in the mapping list MET → **`ca53df0d…` CONFIRMED, the pin moved**; C59 an SNES cheat from the list matching the game file MET (~2 s) → B90's SNES part met; HOME-12U's two items closed; `GET active-cheats` rows 0 (they were A's old watcher); H7: a 2-player state made at the TV (a PS1 title, the user's pick), the user asked its saves erased after the proof — `## 2026-11-11 HOME-12V` below
- 2026-11-11 — Queue AH (B92; HOME-12U's three items): the mapping list's changed rows yellow (B92, APK `ca53df0d…` built, NOT installed); the SNES cheat's miss is not the hub — snes9x applies every code form the lists use (bench) — a TV check with a cheat from the list that matches the game file; the `GET active-cheats` 400s were A's own watcher, not the onn — OPEN (A's HOME-12V short check) — `docs/memory/evidence/B92_MAPPING_LIST_CHANGED_ROWS_2026-11-11.md`
- 2026-11-11 — HOME-12U (HOME-12's fourth sitting): APK `218d9a82…` installed with every property empty (twenty); C54 the picker's PS1 cheat, C55 PS2 Patches… (ticked, Save 200), C56 the picture beside the rows ("Looks almost perfect") MET → **`218d9a82…` CONFIRMED, the pin moved**; **C46 the N64 cheat MET in ~2 s** (HOME-12T ~107 s) → B90 / B87 met; **C57 an SNES cheat NOT MET** (staged where snes9x reads, loaded and reported on; the effect not seen); the user's new requirement: changed rows yellow in the list too; HOME-12T's two items closed — `## 2026-11-11 HOME-12U` below
- 2026-11-11 — Queue AG (B90, B91; HOME-12T's two findings): B90 the cheat launch without walking the list — settled headless: RetroArch applies a loaded file's enabled cheats with no command on all three cores (`apply_cheats_after_load`); the hub now stages only the session's cheats, enabled, and verifies in ≤ 2k + 4 pulses (≤ 1.13 s on every fixture size vs today's 93-513 s); SNES cheats never loaded on the hub (snes9x reads `Snes9x/`, the hub staged `bsnes/`) — fixed; a launch whose client has hung up stops the game (`launch_orphaned`) (`PRIVYHUB_CHEAT_STAGED=0` = today); B91 the mapping picture beside the rows, its labels at the rows' text size (34 px vs B89's ~11 px); APK `218d9a82…` built, NOT installed — OPEN (A's HOME-12 fourth sitting) — `## 2026-11-11 Queue AG` below
- 2026-11-10 — HOME-12T (HOME-12's third sitting): APK `3f21e2c6…` installed with every property empty (twenty); C51 the picker's PS1 cheat MET, C52 PS2 Patches → Widescreen → Save MET (**B88 met** — the onn's POST 200, stored, applied), **C53 the picture NOT MET** ("much better" drawn, labels too small to read from the couch) → **`3f21e2c6…` NOT CONFIRMED, `85220f99…` reinstalled**; **C46 the N64 cheat NOT MET** — B87's file name and wait worked on the real title, but the launch took ~107 s, past the onn's 60-s wait → B87 not confirmed; two items OPEN for B — `## 2026-11-10 HOME-12T` below
- 2026-11-10 — Queue AF (B87-B89, HOME-12R's three findings): B87 the N64 cheat launch — the real cause settled headless: RetroArch looks for the cheat file under the content's name with one more dot-suffix stripped, and a title with a dot inside its name never got its cheats (every RetroArch system); plus a cheat pulse sent before the N64 core runs is lost — the hub now stages RetroArch's name and waits for RetroArch's evidence (`PRIVYHUB_CHEAT_READY=0` = today); B88 `ps2-patches` on the onn's POST and **a contract test of all 46 client calls through the hub's real HTTP server** (before 45 / 46 served, now 46 / 46); B89 the mapping picture redrawn, a fifth of the screen's height, rendered off the device; APK `3f21e2c6…` built, NOT installed — OPEN (A's HOME-12 third sitting) — `## 2026-11-10 Queue AF` below
- 2026-11-10 — HOME-12R (HOME-12 resumed): APK `c801caab…` installed with every property empty (twenty); C49 the cheat picker MET on its first real run (Launch at the top, the sections and counts, the filter), C47 a GameCube cheat MET, C50 the mapping picture MET ("Much clearer"; "a big poorly drawn controller"), the PS1 check MET; **C46 not run — the N64 cheat launch failed on the hub** (RetroArch had not loaded the cheat file when the hub toggled), **C48 not met — the onn's Patches Save is a POST the hub only takes as GET** → **`c801caab…` NOT CONFIRMED, `85220f99…` reinstalled**; HOME-12's three requirements met at the TV but not on the confirmed APK; three items OPEN for B — `## 2026-11-10 HOME-12R` below
- 2026-11-10 — Queue AE (B84-B86, HOME-12's three requirements): B84 the cheat picker as PrivyHub's own screen (Launch / Cancel at the top — Left from any row, Start on a pad; a filter; sections with counts; paging); B85 every system's cheat list cleaned on the hub (lone cartridge triggers hidden, "must be on" codes applied with any pick, "Player 1", parts folded, repeats shown as variants; heading rows no longer make 8 N64 and 1 SNES lists fail); B86 the mapping editor's controller picture and one set of letters; APK `c801caab…` built, NOT installed; nothing adopted — OPEN (A's HOME-12 resumed: C49, C46-C48, C50) — `## 2026-11-10 Queue AE` below
- 2026-11-10 — HOME-12: APK `de6682db…` installed with every property empty (eighteen); C44 art / details MET (B76), C45 Input Profiles on PS2 / GameCube MET (B77; swaps of the user's choosing), the drop-in folders present and empty (B81); **C46 stopped by the user at the N64 cheat list** (677 entries, the Launch button after them all: "we need to fix this bloat first"), C47 / C48 not run → **`de6682db…` NOT CONFIRMED, `85220f99…` reinstalled**; three client requirements OPEN for B (the picker's button, the list's clutter, a controller picture in the mapping editor) — `## 2026-11-10 HOME-12` below
- 2026-11-10 — ART-1R (ART-1 again after queue AD): the dry run saw all seven systems; fetched on the user's "fetch" — art N64 13/13, PS2 100/115, GameCube 24/27; N64 cheats for 12 of 13 (one list rejected: cheat count outside the hub's bounds); PS2 / GameCube details carry no year / genre / players (not in RetroArch's database); the records survive a companion start without the art knob (no drop-in); the first ART-1's hidden update made no request and wrote no record — ART-1's defect RESOLVED; two small items OPEN — `## 2026-11-10 ART-1R` below
- 2026-11-10 — Queue AD (B82, B83): B82 the tools' game scan sees every system the hub lists (one systems builder shared with the plugin's constructor) and no longer builds the companion's plugins in the tool's process (HEAD's tools ran the startup reconcile — a full metadata update — inside every tool run); the cheat tool counts systems without a cheat list as not offered; B83 the real-entry-point audit of B76-B81 (broken on the real path: B76 and B78's tool part, both the scan; the rest sound); nothing adopted — OPEN (A's ART-1 again, then HOME-12) — `## 2026-11-10 Queue AD` below
- 2026-11-10 — ART-1: SKIPPED at the user's "Skip" after stage 1; the companion restarted with queue AC (clean); the dry run saw PS1 66/72, SNES 44/44 and **not N64 / PS2 / GameCube** — B76's scan (`scan_privyhub_games`) skips `GamesPlugin.__init__`, so the three systems are never scanned (the N64 cheat tool too); nothing fetched — OPEN for B
- 2026-11-09 — Queue AC (B76-B81, H6's first parity queue): art + details for N64 / PS2 / GameCube (`PRIVYHUB_ART_SYSTEMS=1`, a dry run; nothing fetched by B); Input Profiles on PS2 / GameCube launches; N64 cheats from RetroArch's database; GameCube cheats from Dolphin's bundled codes (no download); PS2 widescreen / no-interlacing / 60-fps per title; the drop-in folders (PS2 `.pnach`, the user's `.cht` on PS1 / SNES, `docs/CHEATS.md`); the PS2 disc change designed only; APK `de6682db…` built, NOT installed — OPEN (A's ART-1, then HOME-12 C44-C48) — `## 2026-11-09 Queue AC` below
- 2026-11-09 — HOME-11: APK `85220f99…` installed with every property empty (seventeen); C40 the four-button bar MET, C41 a set starts on disc 1 MET, C42 the warning once and a change MET, C43 no pointer on this APK MET → **`85220f99…` CONFIRMED** and pinned; queue AA CLOSED; HOME-10's C38 items closed (the bar, the restored disc; the black screen settled as the game's and warned); the user's "Close H" → Phase H CLOSED at its checkpoint; open: a real "insert disc" prompt, the H6 parity ranking — CLOSED (the open items listed in it) — `## 2026-11-09 HOME-11: …`
- 2026-11-09 — Queue AA (B73 / B74): the paused bar fits (SAVE · LOAD · DISC · END, END at 880 of 960 dp); the disc change made safe (the HOME-10 black screens settled as the game's reaction, the sequence unchanged; a set starts on disc 1 by RetroArch's record; the warning once; Extras → "Start on disc…"); APK `85220f99…` built, NOT installed — OPEN (A's HOME-11 C40-C43) — `## 2026-11-09 Queue AA` below
- 2026-11-09 — HOME-10: APK `64d02f31…` installed with every property empty; C37 no pointer MET (N64, PS1, GameCube; the host's `-draw_mouse 0` live), C39 the N64 card MET, B72 (e) only the evdev four MET, the one-disc bar without CHANGE DISC MET; **C38 NOT MET** (five disc changes `ok` true, but the change back left the game black twice; END ~95 % off the screen with CHANGE DISC) → **`64d02f31…` NOT CONFIRMED, `5f72af4b…` reinstalled**; H4: the user's "Keep all games" (every title offered) — OPEN (to B: the bar's width, the black screen after a change) — `## 2026-11-09 HOME-10` below; `docs/memory/evidence/HOME_10_POINTERS_DISC_2026-11-09.md`
- 2026-11-09 — Queue Z (B70-B72): the two pointers (the hub's in the capture → `-draw_mouse 0`; the pads' touchpad swallowed and the onn's pointer hidden and captured in a game), "Change disc" on a multi-disc PS1 session (the host's `disc-swap` over RetroArch's disk commands; CHANGE DISC in the paused bar), the small readings (the N64 card above the details line, `fps (min)`, B66 on dolphin, `gc_frames`' 20 class, SDL off the virtual pads, one slot-9 save per stall, `state_reply` rows): built and tested, applied to the tree uncommitted; APK `64d02f31…` pinned NOT installed — OPEN (A's HOME-10 C37-C39) — `## 2026-11-09 Queue Z` below; `docs/memory/evidence/B70_POINTERS_2026-11-09.md`, `…/B71_CHANGE_DISC_2026-11-09.md`, `…/B72_SMALL_READINGS_2026-11-09.md`
- 2026-11-09 — HOME-9+GC: APK `5f72af4b…` CONFIRMED (C29 / C31) and pinned; the `.m3u` applied ("PlayStation (72)"); C29-C36 all MET — queue X's B65 guard / B66 bar / B67 client items / B68 and B69 through the stream (GameCube plays, pauses, saves and loads from the onn); **G-A16 ADOPTED, `PRIVYHUB_GAMECUBE=1` the eighteenth line**; open: the "Change disc" entry, the two pointers on the TV (the hub's in the capture, the onn's from the pads' touchpads), the N64 card's overlap, diag_read / gc_frames / B66-on-dolphin readings — OPEN (to B, the next queue) — `## 2026-11-09 HOME-9+GC` below; `docs/memory/evidence/HOME_9_GC_2026-11-09.md`
- 2026-11-09 — B69, the GameCube launch kind (Dolphin) behind `PRIVYHUB_GAMECUBE=1`: built and tested on fakes (54 ×3, 5 mutations caught, every host suite as the baseline), applied to the tree uncommitted, NOT adopted; the pad names, the layout, the paused save / load and the first boot's pre-compile through the stream are unread until the TV — OPEN (HOME-9+GC C34-C36; G-A16 on the user's word) — `## 2026-11-09 B69` below; `docs/memory/evidence/B69_GAMECUBE_LAUNCH_KIND_2026-11-09.md`
- 2026-11-09 — H2-P1, the GameCube probe (Dolphin 2609b, the upstream AppImage, Vulkan on RADV, 1x): both titles at full speed with wide margins; P0a-P0c, P0e (hotkey), P0f (state 0.21 s), P1, P3, P4, P5 met on all four runs; P2's minimum NOT MET on T2 run 1 (50 vs 55, capture-side repeats; Dolphin's frames clean); no spin-up; P0d / P7 not this run — OPEN (to B69, then the streamed play) — `## 2026-11-09 H2-P1` below; `docs/memory/evidence/H2_P1_GAMECUBE_PROBE_2026-11-09.md`
- 2026-11-09 — HOME-8: queue W checked — the N64 Home-hold freeze CLOSED (B61; reproduced on the title unattended, gone on the TV), the N64 title's buttons CLOSED (B62), PS1 player 2 under the multitap CLOSED (B63: incapable titles stay at 2 ports; capable keep 4), stale pad rows marked (B64); open: C28's hitch bar (6.6 vs ≤ 2, a Home-return and a link-loss second), a first N64 start whose stream never got ready — OPEN (to B, queue X) — `## 2026-11-09 HOME-8` below; `docs/memory/evidence/HOME_8_N64_FIXES_2026-11-08.md`
- 2026-11-08 — HOME-7+N64: `9aa00ba2…` CONFIRMED (hold-to-join C15-C17 met); PS2 hold through PINE (C18) and the PS2 multitap relaunch (C20) met; **G-A15 ADOPTED, `PRIVYHUB_N64=1` the seventeenth line**; open: the N64 Home hold freezes (C23), an N64 title's buttons, PS1 player 2 under the multitap (C17), the multi-disc `.m3u`; the import bench flag CLOSED (removed) — OPEN (to B61) — `## 2026-11-08 HOME-7+N64` below; `docs/memory/evidence/HOME_7_HOLD_TO_JOIN_N64_2026-11-08.md`
- 2026-11-08 — IMPORT-1: the first real import, from the external drive (a symlinked `PrivyHub-Import/` root): 72 PS1 titles, all DUPLICATE, 0 placed, 1 stray file rejected; no PS1 BIOS on the drive; the drive untouched; the bench drop-in `b56-import.conf` on at the user's decision until HOME-7's C19 — OPEN (HOME-7 C19; slice 1b) — `## 2026-11-08 IMPORT-1` below; `docs/memory/evidence/IMPORT_1_2026-11-08.md`
- 2026-11-08 — HOME-6: PS2 LOAD fixed on the onn (C12'' / C14 MET, `picture ok 0.9s`, 0 TLB Miss); **G-A14 ADOPTED, `PRIVYHUB_PS2=1` the sixteenth line** (`ps2.conf`; the bench flag and HOME-5's load note CLOSED); open: the hold / stall through PINE states (the user's question), the drive read-ahead, a heavy title's long play, the 1-player chooser's extra press — OPEN (the user's questions) — `## 2026-11-08 HOME-6` below; `docs/memory/evidence/HOME_6_PS2_LOAD_2026-11-08.md`
- 2026-11-08 — HOME-5: PS2 SAVE like PS1 MET (C12'a / b / d; the write 0.5 s); LOAD NOT MET (C12'c: black screen, PCSX2 `TLB Miss` after the PINE load); G-A14 not adopted; the user's bench flag `b49-ps2.conf` stays on — OPEN (to B: the PS2 load) — `## 2026-11-08 HOME-5` below; `docs/memory/evidence/HOME_5_PS2_SAVE_2026-11-08.md`
- 2026-11-08 — HOME-4+: queue O's `cfe0211c…` CONFIRMED (C7 / C9 / C8 / C10 met, the off checks met); C11 PS2 two-player MET; C12 PS2 save NOT MET (not run: the user's requirement, PS2 saving like PS1's SAVE button); G-A14 not adopted, fifteen lines — OPEN (to B) — `## 2026-11-08 HOME-4+` below; `docs/memory/evidence/HOME_4_PLUS_2026-11-08.md`
- 2026-11-08 — H3-P2, PS2 streamed to the onn (bench drop-in): T1 / T2 launched, paused / resumed and played (hitch 0.0 / 6.2 per 10 min); the first launch needed A's audio-wait change (uncommitted); P7f / T2's drive second / player 2 open — OPEN (to B49b) — `## 2026-11-08 H3-P2` below; `docs/memory/evidence/H3_P2_PS2_STREAMED_2026-11-08.md`
- 2026-11-08 — H3-P1, the PS2 probe (PCSX2 v2.8.2, Vulkan, 1x): full speed with wide margins; P2's minimums and T1's one slow drive second not met; P6 not run (hub-local pads do not match the user's setup) — OPEN (to B49, then HOME-4 / P7) — `## 2026-11-08 H3-P1` below; `docs/memory/evidence/H3_P1_PS2_PROBE_2026-11-07.md`
- 2026-11-07 — G-A13 (host), `PRIVYHUB_VOD_LOG=1` ADOPTED (the fifteenth line); the client's retry default to B (queue O) — OPEN (to B) — `## 2026-11-07 G-A13` below; `docs/memory/evidence/G_A13_VOD_LOG_ADOPTION_2026-11-07.md`
- 2026-11-07 — HOME-3: C1'' / C4'' met with no property; C6 the prompt NOT MET (valid; the user's requirement: the prompt at every start and unpause); C5'' (b) met, (a) met on behaviour with two rows short; `8ba4d996…` CONFIRMED — OPEN (G-A13 the user's; C6 and two VOD items to B) — `## 2026-11-07 HOME-3` below; `docs/memory/evidence/HOME_3_DEFAULTS_PROMPT_VOD_2026-11-06.md`
- 2026-11-06 — Queue N (B41-B45): the prompt, the two defaults, the movie retry made real, the G9 draft, the H0 design; APK built, not installed — OPEN (HOME-3) — `## 2026-11-06 Queue N` below; `docs/memory/handoffs/SESSION_B_DONE_2026-11-06N.md`
- 2026-11-06 — HOME-2: C1' / C4' met; C5' not met (valid: B40's reset absorbed by the player, B35 never reached); `0132b944…` CONFIRMED, every property empty — OPEN (G-A11 / G-A12 the user's; G-A13 to B) — `## 2026-11-06 HOME-2` below; `docs/memory/evidence/HOME_2_HOLD_PADS_VOD_2026-11-03.md`
- 2026-11-02 — Queue M (B38-B40), HOME-1's C1 / C4 / C5 answered in code; APK `0132b944…` CONFIRMED in HOME-2 (2026-11-06) — OPEN (C5' to B) — `## 2026-11-02 Queue M` below; `docs/memory/handoffs/SESSION_B_DONE_2026-11-02M.md`
- 2026-11-02 — G-A10, `PRIVYHUB_STEP_IN_PLACE=1` ADOPTED (the fourteenth line); B's open items from HOME-1 — OPEN (to B) — `## 2026-11-02 G-A10` below; `docs/memory/evidence/G_A10_STEP_IN_PLACE_ADOPTION_2026-11-02.md`
- 2026-11-02 — HOME-1: C2 / C3 met; C1 / C4 not met; C5 invalid; `554ccf61…` NOT CONFIRMED — OPEN (to B) — `## 2026-11-02 HOME-1` below
- 2026-10-31 — TRIP-R2, off-site play, four episodes — OPEN (to B, queue L) — `## 2026-10-31 TRIP-R2` below
- 2026-10-31 — Queue L (B32-B37), what stays open — OPEN (HOME-1) — `## 2026-10-31 Queue L` below
- 2026-10-24 — G4-S4, off-site free play (Home auto-resumes; the onn off the overlay ~8 min once; underruns 8-20 / min) — OPEN (to B / a watch item) — `## 2026-10-24 G4-S4` below
- 2026-10-21 — LAN-R1, the ladder does not step down on loss on the LAN; the rule behind `PRIVYHUB_LAN_LOSS_RULE=1` BUILT, NOT ADOPTED — OPEN — `## 2026-10-21 LAN-R1` below
- 2026-10-20 — UX-R1 / UX-R2 / UX-R3, the user's evenings; link vs onn not separable — OPEN — `## 2026-10-20 UX-R1` below
- 2026-10-18 — CL-B4, Opus: off-site fixed (CL-B5); underruns a watch item; decoder spikes OPEN — OPEN (kept: its heading still reads "SPIKES OPEN") — `## 2026-10-18 CL-B4` below
- 2026-10-17 — G8-S1, the rate-cap cells never reached PLAYING — OPEN — `## 2026-10-17 G8-S1` below
- 2026-10-16 — G4-S1, the first off-site session, three items — OPEN — `## 2026-10-16 G4-S1` below
- 2026-10-16 — G5-S1 WAN telemetry: no per-session line on a restart-ended run; CPU cost over its bar — OPEN (CL-B3 W) — `## 2026-10-16 G5-S1` below
- 2026-10-16 — the host-CPU band gate fails on the encoder's share — OPEN (a BAR item, CL-B2 R3) — `## 2026-10-16 the host-CPU band gate` below
- 2026-09-18 — C3.L0 audit: Linux host resource telemetry never starts — OPEN as written ("Phase E prerequisite"; no later record closes it) — `## 2026-09-18 C3.L0 audit findings` below
- 2026-09-21/22 — UDP transport: Entry 1 (the synthetic pathology) PAUSED; Entry 2 RESOLVED — kept for Entry 1 — `## UDP transport: two separate entries` below
- 2026-09-24 — controller transport `lost_packets` under real play — observed, not investigated — below
- 2026-09-23 — open after the `D-BASE` close-out: max output gap, warm-state loss, `host_link`, thermal thresholds — OPEN rows — below (the 2026-09-20 baseline-faults section it closes out was moved)
- 2026-09-22 — open items after the baseline chain: the `lost_packets` restart caveat, `host_link` not implemented, the host's SSH / autologin (H2) and others — mixed, some OPEN — below (its "see the entry above" pointer for `host_link` now points into the closed file)
- (undated) — runtime coverage gaps: NES and Genesis — OPEN — below
- (undated) — security / privacy debt — OPEN — below
- (undated) — Windows / Linux portability debt — OPEN — below
- (undated) — maintainability / test debt — OPEN — below
- 2026-09-20 — the launcher banner does not reconcile when the companion is unreachable — OPEN — below
- 2026-09-20 — link-drop resilience `D-BASE-R3` + `D-BASE-R3a`, its "What is still open" list — kept as written — below (its "preserved below" requirement section was moved)
- 2026-09-20 — a terminal stall leaves no evidence in the session report — OPEN — below
- 2026-10-09 — the onn ↔ host link at its worst recorded (E3-A3) — OPEN, a LINK item — `## 2026-10-09` below

**Carried out (no section of their own here):**
- 2026-10-27..29 — the loss guard / stall interaction (the guard's holds draw stall pauses; B29's fix did not take); G-A8 (`PRIVYHUB_LOSS_GUARD=1`) PREPARED, never applied; the guard out since TRIP-PREP (`fcd924c2…` CONFIRMED, no guard default) — OPEN (a B item) — the moved LAN-R1 chronology (B27, CL-B15, B29, CL-B16, TRIP-PREP) in the closed file; `docs/memory/patches/G-A8_LOSS_GUARD_ADOPTION_PREPARED.md`
- 2026-11-02 — HOME-1 C1, the hold's report counter — MET in HOME-2 C1' (B39; `held` 1, `losses` 1, `restarted` 0) — G-A11 the user's question — `docs/memory/evidence/HOME_2_HOLD_PADS_VOD_2026-11-03.md`
- 2026-11-02 — HOME-1 C4, the onn's virtual remote takes a pad slot — MET in HOME-2 C4' (B38; `count` 2, no `google` entry) — G-A12 the user's question — same record
- 2026-11-02 — HOME-1 C5, the VOD drop — INVALID; HOME-2 C5' valid, NOT MET: B40's single reset (`dropped: 1`, `rst`, twice) was absorbed by the player's own reconnect (`bytes=<P>-` 206), no player error, so B35's retry never ran — OPEN (to B: a drop that outlasts the player's own retries) — same record
- 2026-10-19 — G8-S6, three paired cap-6000 cells, control vs `PRIVYHUB_ENCODER_RC=tight` (does `tight` keep a capped stream from going silent?) — QUEUED, NEVER RUN — `docs/memory/handoffs/QUEUE_2026-10-19N.md` §1 (its preconditions are stale)
- 2026-10-19 — G5-S2-L, the first live LAN smoke of the WAN adaptation rules (`PRIVYHUB_WAN_ADAPTATION=1`) — QUEUED, NEVER RUN — `docs/memory/handoffs/QUEUE_2026-10-19N.md` §2
- 2026-10-23 — LINK-N1, the nightly watch (unit `privyhub-link-n1`, ended 2026-10-31): its nights NOT WRITTEN UP — only `docs/memory/evidence/LINK_N1_LAUNCH_2026-10-23.md` and `docs/memory/evidence/link_n1_2026-10-23/` exist — OPEN ("read LINK-N1's nights")
- 2026-10-16 — `docs/memory/handoffs/G4_RUNBOOK_HOTSPOT.md` step 18, the "local behaviour unchanged when the overlay is absent" check — NEVER SCORED — that runbook

## 2026-11-18 H7-V6b: a clean paused window on the bench — T88 MET, T89 MET; the flags off

(`docs/memory/evidence/H7_V6B_2026-11-18.md`, `docs/memory/evidence/h7v6b_2026-11-18/`)

- **Seen:** the list `[(2, True), (4, True)]`; each party launch's config `video_font_enable` /
  `menu_show_load_content_animation` `"false"`; each preparation one `minigame_frame_advance` (`changed` / `paused`
  true; T88 2 frames, mute 332 ms; T89 0 frames, 178 ms), `watching` with no `label_mask`, **`start` at the first read
  (1.0 s)**, `prepare_s` 1.19-1.31 s; **GET_STATUS PAUSED at every second** from each watch row to its go; no route
  before a go; no `minigame_reloaded`. T88 held 180 s, `remembered` / `already`, two practices by time, `end_P1` [1, 0],
  `end_P2` [0, 1]; T89 one practice by time, places [1, 2, 3, 4], scores [4, 3, 2, 1], seats [3, 1, 4, 2]. The board
  quit (exit 0); 228 files before = after; no SIGKILL.
- **Noted:** step 5's window pictures not taken (A's grabber had no `DISPLAY`); a practice's way back runs 14 frames and
  mutes the pads ~1.15 s (B140 compares against the practice's own last picture).
- **OPEN:** PP-H3c (the user alone, two pads) may be offered; **the onn answers adb "unauthorized"** — to be trusted
  again before PP-H3c.

## 2026-11-17 H7-D2: what the paused window shows — MET; T88 the mask, T89 the frames; the flags off

(`docs/memory/evidence/H7_D2_2026-11-17.md`, `docs/memory/evidence/h7d2_2026-11-17/`)

- **T88:** before a frame the window shows the boot frame; from the first 2 advanced frames it shows the unlocked
  select screen with only RetroArch's "Paused." in its top-right corner. Unmasked: 0.088-0.092 against 0.082 at 2-210
  frames, `start` only running (0.0118), 0.089 again when paused after running. **Masked as the party reads: 0.1212**
  (worse) — the board's held start given up, 30 more frames or not.
- **T89:** unmasked, `start` from the 2nd read with no frame advanced (0.0229 → 0.0056); the board's held start with 32
  frames, masked: **ready at 2 s** (0.034) — where H7-V6's 2 frames alone stayed at 0.2367.
- **OPEN (B):** T88's masked paused read (the mask, not the frames); T89's frames after the load; then H7-V6 again;
  PP-H3c waits. The onn's adb still "unauthorized".

## 2026-11-17 H7-V6: prepared paused behind the board — T88 and T89 NOT MET; neither paused start recognised; the flags off

(`docs/memory/evidence/H7_V6_2026-11-17.md`, `docs/memory/evidence/h7v6_2026-11-17/`)

- **Seen:** the list `[(2, True), (4, True)]`; each held start under its cheat setup (`cheat` / `profile_matches`
  true), its begin loaded, one `minigame_frame_advance` (2 frames, paused, mute 164 / 197 ms), `watching`
  `"label_mask": true`, `recognise_s` 15.0; **GET_STATUS PAUSED at all 15 seconds** of each; no route, no stream —
  then **`given_up` "not recognised" at 15.0 s for both**: T88's last read `other`, screen 0.1641 (line 0.082); T89's
  `other`, start 0.2367 (line 0.0932). Steps 6-8, T89's practice and results not run; no retry. The board quit (exit
  0); 228 files before = after; no SIGKILL.
- **Not known:** what the paused window showed — the rows keep only each watch's last read, and this order keeps no
  picture.
- **OPEN (B):** a look at the paused window (pictures of a held start's reads), then the fix for both titles (not only
  T89's fallback); H7-V6 again; PP-H3c waits. **The onn answers adb "unauthorized"** — to be trusted again before
  PP-H3c.

## 2026-11-17 H7-V5b: the mini games under the cheat setups again — MET; the flags off

(`docs/memory/evidence/H7_V5B_2026-11-17.md`, `docs/memory/evidence/h7v5b_2026-11-17/`)

- **Seen:** with B129 (the watcher's own game window), B130 (15.0 s under a setup) and B131 (SAVE / LOAD refused
  during a mini game): T88 recognised at 10.0 s (9.0 s on restarts), SAVE / LOAD on the hub's slot 9 refused with
  T88's setup byte-equal, end_P1 [1, 0], end_P2 [0, 1], the mid-fight never ended; T89 recognised at 2.0 s, no picture
  failure, places [1, 2, 3, 4] / scores [4, 3, 2, 1] for seats 1,2,3,4 and 3,1,4,2; 228 files before = after, no
  in-game save changed; no SIGKILL.
- **Next:** PP-H4 (the four-person sitting) may be offered.

## 2026-11-17 H7-D1: what the window shows after a setup's begin — MET; T88 the notices, T89 the desktop; the flag off

(`docs/memory/evidence/H7_D1_2026-11-17.md`, `docs/memory/evidence/h7d1_2026-11-17/`)

- **T88:** the unlocked select screen at once, RetroArch's notices over its lower-left corner for ~8 s after the launch
  (every read just over the line, 0.083-0.092 against 0.082); the first `start` at 9.00 s in the board's order, 4.00 s
  when the begin is loaded 15 s after the launch.
- **T89:** the watcher's every picture is the whole 1920 × 1080 desktop with the game's 960 × 720 window inside; the
  spec was learnt from the window alone (the keeper's class-`retroarch` window); the watcher takes its process's largest
  visible window. Never `start` in 45 reads, early or late (least 0.2525 against 0.0932).
- **OPEN (B):** the watcher reading T89's game window as the keeper did; T88's start window after a fresh launch (its
  notices); then H7-V5 again; PP-H4 waits.

## 2026-11-17 H7-V5: the mini games under the cheat setups — NOT MET; neither start recognised in 8 s; the flags off

(`docs/memory/evidence/H7_V5_2026-11-17.md`, `docs/memory/evidence/h7v5_2026-11-17/`)

- **Seen:** stage 1 met (both specs equal to `h7v5_expected/` number for number; the setups' begins and the sidecars
  in the rules folder; nothing overwritten). On the bench, each mini game started under its cheat setup
  (`minigame_launch` `"cheat": true, "profile_matches": true`; `watching` `"begin": "setup"`, loaded) — **`recognised`
  false after the hub's 8 s for both**: T88's last read `other`, screen 0.0916 against 0.082; T89's `other`, start
  0.3175 against 0.0932. Each stopped (`party-minigame-end`), no retry; the hand loads not run. The board quit (exit 0);
  228 files before = after; no in-game save changed; no SIGKILL at the close.
- **OPEN (B):** the start's window under a setup (B's named fix, a longer `RECOGNISE_S`); T89's read far from its start
  — what the window shows after a setup begin is loaded, not yet seen (no picture kept); then H7-V5 again; PP-H4 waits.

## 2026-11-17 H7-C2: the unlocked select screens pictured — MET; the flag off

(`docs/memory/evidence/H7_C2_2026-11-17.md`, `docs/memory/evidence/h7c2_2026-11-17/`)

- **Seen:** both mini-game titles launched from loopback with the users' cheat setups (`launch` with `cheat_source` /
  `cheat_indexes`, the setup's `profile_id` in the session, activation verified); seven hand loads into the setup's
  scratch slot 8, each answered and in RetroArch's log, every N64 load while paused, every scratch removed; 243
  pictures, no gap; 173 save-state files before = after.
- **The screens:** both users' cheat slots show the unlocked grid; T88's kept end P1 / end P2 (locked in H7-V1) show
  the unlocked grid under T88's setup; **T89's kept begin stays locked under T89's setup**.
- **OPEN (Cowork / B):** labels for these pictures; the readers taught the unlocked screens; the mini games launched
  with each title's cheat setup, T89's begin from the users' cheat slot 1 (not the kept begin); then H7-V5 and PP-H4
  with everything unlocked.

## 2026-11-17 H7-C1: the first four-player game's pictures — NOT MET by one clause; the pictures and two SAVEs kept

(`docs/memory/evidence/H7_C1_2026-11-17.md`, `docs/memory/evidence/h7c1_2026-11-17/`)

- **Seen:** four people, four Sony pads on the onn; T89 launched with four ports and `pad_slots` 4 joined in each
  stream session; five matches (four in the asked order, M4 played otherwise and kept as played); 794 pictures of the
  game's 960 × 720 window, one a second, no gap; 59.8 frames a second, the level 7000, no stall or recovery act; the
  users' SAVEs into the two empty slots (the start, M1's results) copied to the kept folder with their pictures.
- **Not met:** the pre-registration said the hub's own `.state` would stay unchanged; the hub's SAVE saves to slot 0
  and copies it to the slot, so `.state` follows every SAVE. Slot 1, every other game's saves, the drive and the
  profiles unchanged.
- **OPEN, not blocking:** after SAVE 1's RESUME the fourth pad re-joined ~1.7 min after the other three (during M1);
  `launch_ports` recorded `players_joined` "3" at the launch though four ports were set; the second results screen has
  no SAVE (no empty slot) — pictures only; the keeper's CPU not read.

## 2026-11-16 PP-H3b: four hub mini games from inside the board — MET; every hand-over planned, END always works; the flags off

(`docs/memory/evidence/PP_H3B_2026-11-16.md`, `docs/memory/evidence/pph3b_2026-11-16/`)

- **Seen:** part 1 on the bench fully met, with B's P11b (two back to back with the concurrent calls; Home taken in
  0.11 s and the title paused) and P14b (END during a mini game: taken in 1.09 s, the title and the board gone, exit
  code 0). In the sitting the board drew its hub mini game four times; M1 `end_P1` [1, 0], M2 `end_P2` [0, 1], M3 (the
  board's seats 2,1, Home / RESUME in it) `end_P2` [0, 1] = seat 1 — each the user's winner and the seat the board
  credited; the fourth ended by END at its select screen (exit 0). Seven `minigame_stream` rows switched and planned,
  no recovery act, no board key, no bitrate step, `launch_orphaned` unchanged; the onn held the last frame 0.46-0.58 s
  each way; 6,492 route lines, none ≥ 2 s (max 1.503 s); Godot behind the title 17-18 % (PP-H3 98 %), in front 22-24 %.
  The close: the companion's restart 0.43 s, no SIGKILL; eighteen lines; nothing of the user's touched.
- **OPEN, not blocking (B / Cowork):** from `ended` to the board's picture 2.15 / 3.48 / 2.63 s; M2's two switches took
  3.5 / 3.6 s on the host against 1.7-2.0 s for the others (why not read) — the adopted fast restart for the hand-overs
  is the next step; `status` and `native-stream-status` reach 1.5 s at a title's launch (0.5 s inside the 2-s bar).

## 2026-11-16 PP-H3: a mini game from inside the board — NOT MET; match 1 right, its hand-back by the recovery, match 2 hung the companion

(`docs/memory/evidence/PP_H3_2026-11-16.md`, `docs/memory/evidence/pph3_2026-11-16/`)

- **Seen:** part 1 on the bench fully met. In the sitting the board drew its hub mini game; the TV changed to T88 in
  3.6 s on the host (three short client stalls the recovery caught); the hub said `end_P1` [1, 0]; the board's log
  credited seats 1,2; the user agreed. **The hand-back:** `minigame_stream` "switched": false, "the stream is not up" —
  the title's stop had taken the stream down; the onn's open session stalled; the recovery paused the board (Escape),
  held 5 s, restarted the encoder on it and resumed it (Escape) — the board back ~7.2 s after `ended`; the bitrate's
  recovery escalation stepped to 5,000. **Match 2:** `minigame_start` → launch → route (20:29:19Z) → nothing; every route
  timed out (208 of 214 threads waiting on a lock); the title stood at its launch's pause; the onn's Home bar offered no
  END; the user left from the onn's top bar; the recovery gave up at 20:31:20Z (its save refused for the board).
- **The close:** F10 to the board → exit 0 (a zombie of the stuck companion); RetroArch ignored two `QUIT`s; the
  companion's restart ended it and the encoders with SIGKILL at the 20-s stop timeout. Eighteen lines; the saves,
  pictures and the board's repo unchanged; `launch_orphaned` unchanged.
- **Also:** while the title plays the board keeps drawing at ~98 % of a core; the board's two new files were committed
  without their `.gd.uid` files (none appeared).
- **OPEN (B):** the start's lock (deadlock on a second mini game — the first hand-back had gone through the recovery);
  the hand-back's order (switch the stream to the board before stopping the title); a test of two mini games back to
  back through a live stream; the onn's END while a mini game is stuck; then PP-H3's sitting again.

## 2026-11-16 PP-H2: PrivyParty on the hub, step 2 — MET; the board streamed to the onn with the user's pads; the flag off

(`docs/memory/evidence/PP_H2_2026-11-16.md`, `docs/memory/evidence/pph2_2026-11-16/`)

- **Seen:** the board's checks 25 of 25 on the hub at its new HEAD (PP-H1's step 19 closed by the PC side's change to
  the check). The hub's own launch: the window found by class, fullscreen 1920 × 1080 at 0, 0; one sound stream by the
  board's pid; pads P1-P4 in order (a headless Godot line: devices 0-3 = P1-P4); F10 → exit 0. The sitting: Games →
  PrivyParty → Launch on Companion → Start Fresh; two pads joined; a game into the first mini game; Home → Esc, RESUME
  → Esc; END → F10 → exit 0 in 0.41 s; once more under Mobile. The user: "Each pad works as expected". The stream
  59.6-59.8 fps, 7,000 kbit/s never acted, 5 packets lost, no stall or recovery row; audio packets growing; the encoder
  38 % of a core, Godot 19-22 %, the graphics device 21-27 % busy.
- **Also:** after every RESUME the onn shows its own "Hold any button to join" again and both pads must hold to
  rejoin (the onn clears its slot map at every unpause, as for any game) — on top of the board's own join at launch;
  the onn's join closes at two pads for the board (no player metadata); SAVE / LOAD / Cheats / Mods are still offered
  for the board and answered with a plain refusal (not pressed in the sitting).
- **Held:** eighteen lines at the close; the saves 161 = 161; the pictures folder unchanged; the board's repo clean;
  `launch_orphaned` unchanged; the config file off the repo.
- **OPEN:** step 3 (the adapter mini game behind `play(players) -> scores` calling `h7-start` / `h7-result`); step 4
  (the stream switched between the board's window and the emulator's); four pads; the board's entry's SAVE / LOAD /
  Cheats / Mods (a client change); one join instead of two.

## 2026-11-16 PP-H1: PrivyParty on the hub, step 1 — NOT MET by one check; all three renderers fit

(`docs/memory/evidence/PP_H1_2026-11-16.md`, `docs/memory/evidence/pph1_2026-11-16/`)

- **Seen:** Godot 4.7.2-stable (standard build) fetched, SHA-512 equal; the board game's checks headless on the hub:
  24 of 25 pass; **step 19 fails `the picture wraps round a part's front; its back carries the edges on: Hips has a
  front, sides and a back`** (1 of 125), the same on two re-runs. The game's main scene on `:0` with the owner's
  pictures: Forward+ / Mobile / Compatibility start with no error line, hold 60.0 fps every second with vsync on in
  Witch Hill's darkest space with fog, mist and lamps (vsync off: 146 / 334 / 370); F10 closes each with exit 0.
- **Also:** the window comes up 1920 × 1029 at (0, 51) — the desktop panel keeps its strip and the game's fixed
  1920 × 1080 picture is scaled into it (narrow side bars), which the stream's capture will see; the hub's xdotool
  (3.20160805) has no window close-request command, so the clean close from outside is F10 (the `quit` action).
  Godot made its own user-data, settings and cache folders under home (left in place).
- **Held:** eighteen lines; no stream, companion or keeper restart; the board game's repo clean before and after (only
  its git-ignored cache); the pictures folder unchanged; the hub's saves unchanged; nothing left running.
- **OPEN:** the PC side's look at step 19 on the hub (a count at its limit, or a real difference in the body imported
  here), then the 25 again; step 2, the streamed probe (Compatibility and Mobile under the encoder).

## 2026-11-16 H7-V4: the self-proof, then three matches — MET; the flag off

(`docs/memory/evidence/H7_V4_2026-11-16.md`, `docs/memory/evidence/h7v4_2026-11-16/`)

- **Seen:** H7-V3's spec (B104's arrangement 3) with B105's watcher on the user's own stream. The self-proof on
  "ready" (24.5 s, the user touching nothing): `recognised` true at 4.0 s at three starts; the kept end P1 state
  loaded by hand → `ended` `end_P1` 5.91 s after the load line; end P2 → `end_P2` 5.90 s. Then M1 (another pair, P1),
  M2 (a third pair, P2), M3 (a mirror, P1): `recognised` true at 4.0 s before each; `ended` on the user's side 2.0 s
  after the select screen's first picture, 2.4-3.2 s before "back"; every fight read `other` throughout.
- **Held:** nothing of the user's touched (161 save files identical; no `.state8`); the bitrate never acted; no stall or
  recovery row; `launch_orphaned` 2 → 2; the flag off at the close, eighteen lines, the three routes gone.
- **OPEN:** RetroArch's own notice after a load keeps a read `unknown` for ~3 s (the screen distance under its
  threshold, no margin) — harmless at 8 s / 15 s, but it sets how soon a loaded mini game can be recognised; a watcher
  with no client (H7-V3's gap) so a new game can be proved and its pictures kept unattended; a draw, a second game by
  the labels-only recipe, four-player placements not seen yet.

## 2026-11-16 H7-V3: part 1 unattended — NOT MET; the stream to nobody cannot start under the opus line; the flag off

(`docs/memory/evidence/H7_V3_2026-11-16.md`, `docs/memory/evidence/h7v3_2026-11-16/`)

- **Seen:** stage 1 as expected in every line — the version-2 spec learnt from both sources = B104's arrangement 3
  (screen 0.0902; classes 0.1007 / 0.1032 / 0.0990; margin 0.0929; masks 13,756 / 97 px; H7-V1 1,152 / 1,152; live
  495 / 507, 12 `unknown`; 0 fights as the screen; replay `ended` at 153.0 / 420.0 s). Stage 2: the launch on loopback
  with no client answered 200, paused (as B read); **`native-stream-start` → 503 "audio codec opus is required by this
  host (PRIVYHUB_AUDIO_CODEC) and the client did not declare it in session/setup"**; `native-stream-ready` → 503 "Native
  stream is not active; gameplay remains paused."; `h7-start?keep=1` → 400 "the stream is not up".
- **Cause (the code, read only):** adopted line 8 fails a stream start closed unless the target host declared opus; a
  host declares it only by a successful `/session/setup` — a paired device's HMAC signature, and never a loopback media
  host. A no-client caller cannot make one without signing as the user's onn. B106's sketch (read from the code, not a
  run) did not account for it. No other route releases a game session's pause.
- **Held:** nothing of the user's touched (161 save files identical; no `.state8`); the drive and profiles unchanged;
  `launch_orphaned` 2 → 2; the flag off at the close, eighteen lines, the three routes gone.
- **OPEN (B):** a no-client path for part 1 that leaves the adopted lines and the user's pairing alone — a watcher-only
  mode that does not need the stream (with the launch's pause released for it), or a bench-only stream start to loopback
  that skips the opus declaration; then H7-V3 part 1 again. The sitting with the user waits on part 1.

## 2026-11-16 H7-V2: the end screen read live — NOT MET; the live picture is darker than the learnt one; the flag off

(`docs/memory/evidence/H7_V2_2026-11-16.md`, `docs/memory/evidence/h7v2_2026-11-16/`)

- **Seen:** two matches played (other characters; P1 then P2 won, on the user's words); `h7-start` loaded the kept start
  both times (`seen_start` true), and the hub **never said `ended`** — every read `other`, the select screen at
  01 – 00 / 00 – 01 included (screen distance 19.2-20.2 against the threshold 14.66); no `unknown`. The user stopped
  the sitting before the mirror match: "I mean it's clearly broken. You need to diagnose this first, I'm not playing
  when it doesn't work".
- **Cause (diagnosed after, read only):** the live window's picture is **uniformly ~13 grey levels darker** than H7-V1's
  headless RetroArch screenshots (live ≈ 0.99 × the reference − 12.7); the framing lines up. B102 compares absolute grey
  levels. **With the offset added back (+8 to +20 alike) B102's own reader reads all 508 kept pictures right** — the
  start, `end_P1` / `end_P2` on the sides the user named ~2-3 s after the select screen returned, no fight, "wins" line
  or round intro as the screen. Where the darkening comes from (the screenshot path vs the drawn window) is not settled.
- **Also:** after a match the hub missed, `h7-start` refuses ("a mini game is already being watched") until the game
  stops — the user had to END and relaunch for match 2. The picture keeper found no window for its first 34 s (the
  window belongs to the AppImage's launcher process, not RetroArch's) — fixed in the sitting.
- **Held:** nothing of the user's touched (161 save files identical); the stream undisturbed by the watcher and the
  keeper (one loss burst in the first session, before either ran). The flag off at the close; eighteen lines.
- **OPEN (B):** a tone-independent read (each picture's own offset out before the distances) and/or the spec learnt
  from this sitting's 508 pictures (`runtime/h7_frames/h7v2_20261116_run/`, git-ignored), checked on them; a start after
  a missed end; then H7-V2 again with the mirror match.

## 2026-11-12 H7-V1: the first end-screen frames — the end is on screen; the side shows apart from the names

(`docs/memory/evidence/H7_V1_2026-11-12.md`, `docs/memory/evidence/h7v1_2026-11-12/`)

- **Collected:** the five kept copies run forward headless with no pads (the hub's render scale given), a picture every
  0.5 s — 1,186 pictures in six runs, 113 MB, under `runtime/h7_frames/t88/` (git-ignored; no picture in git).
- **Seen:** a round's end is a large line of text over the fight (a time-out line; then the winning character's name
  with a "wins" word over a winner's pose); a round-win light beside the clock on the winner's side; after a match the
  select screen's per-side win tally. The mid-fight saves run out by time (27.0 s, 35.0 s); no knockout seen.
- **OPEN:** the "begin" save stops on the select screen (no timer, no pads) — no fight, no end, the same both runs; the
  win line names only the character (the same character on both sides would not tell the sides apart) — the side
  light and the tally do not depend on the characters.
- **OPEN (what waits):** Cowork's look at the frames; real fights with other characters (and mirror matches, knockouts,
  a full match) captured from the stream; the labelling; the model.

## 2026-11-12 H7-L2: two timed contests on the real title — MET; the flag off

(`docs/memory/evidence/H7_L2_2026-11-12.md`, `docs/memory/evidence/h7l2_2026-11-12/`)

- **MET:** on "ready" the hub loaded T88's kept "begin" fight into the running game (RetroArch's own load line, 33 / 52
  ms; the first reads 0 / 0), armed when the bars filled (15.7 s, 11.8 s), ran 30 s and named the leader: **P1 140 / 72**
  (the user: "Player 1 won"), **P2 128 / 140** (the user: "player 2 won round 90%"). The hub's 151 save files before =
  after; no scratch file left; the stream's rows as a normal session's (490 reads, 0 errors). Eighteen lines at the close.
- **OPEN (seen, stated beside the verdict):** the end is invisible on the TV and A's "time" reaches the user seconds
  late; in both contests the game's own round ended ~18 s after the hub's clock (pads down, the same leader) and reset
  both bars before the user read them. The user's lines name the round's winner (= the hub's winner); the
  pre-registered fallback (the values at the user's Home) would read 140 / 140. → the onn showing "time's up", or a
  pause at the clock.
- **OPEN (what waits):** arming by a rule-file setting; a knockout / round signal; the 4-player title; PS2 through PINE;
  N64's fixture and launch-with-state; a lighter read path.

## 2026-11-12 Queue AL (B100, B101): a fold not tested is not passed; the timed contest behind its flag

(`docs/memory/evidence/B100_H7_UNTESTED_FOLD_2026-11-12.md`, `B101_H7_TIMED_CONTEST_2026-11-12.md`)

- **B100:** a template with a fold whose training search was over its cap reads at most "weak" (`folds_not_tested`);
  H7-P3's (b2) case (1 of 4 folds run) now reads "weak"; the hinted pair's answer unchanged.
- **B101 (built, not adopted):** `PRIVYHUB_H7=1` → `POST /plugins/games/h7-contest?seconds=N` (PS1, SNES): the kept
  `<game id>.state` loaded into the running game through scratch slot 8 (never the user's 1-3, the hub's slot 0, the
  rewind's 9 or the recovery's file), armed when the values leave the state's, N seconds with a read a second, the
  leader at the clock; `GET` the state or the last answer. Absent / 0 = today (byte for byte).
- **Noted:** the contest **ends running** — during a stream the onn never reads `paused`, and the hold's pause is ended
  by the hub itself; a pause the hub kept would leave a frozen picture until the user left the stream. A mini game's
  end is therefore not visible on the TV by itself (the H7-L2 sketch handles it with the user's own pause).
- **OPEN (A, attended, ~10 min at the TV): H7-L2** — two 30-second contests on T88's kept "begin" state, the hub's winner
  beside the user's leader (`docs/memory/handoffs/SESSION_B_DONE_2026-11-12AL.md`).
- **OPEN (B, later):** a knockout / round signal (the number does not show a knockout; a new round resets it); N64
  needs a fixture whose code lands in memory and a launch-with-state; PS2 through PINE; a lighter read path.

## 2026-11-12 H7-L1: the live read names the leader in a fight being played — MET; the flag off

(`docs/memory/evidence/H7_L1_2026-11-12.md`, `docs/memory/evidence/h7l1_2026-11-12/`)

- **MET:** T88's rule (H7-P3) read once a second through B99's route while the user played; at three pauses the read's
  leader was the user's (140 / 110 P1; 110 / 110 when the user said "equal"; 110 / 80 P1) and at the match's knockout
  140 / 102 → P1, the winner. Round 2 read P2 ahead to 20 / 140 (P2 won it); each new round read 140 / 140 → "no winner
  yet". The stream's rows as a normal session's; 442 reads, 0 errors, `read_ms` median 38.2, worst 53.4. The bench flag
  removed at the close (eighteen lines).
- **Not run:** L0 (the Continue read) — A's stage-1 error: the onn's Continue needs one of slots 1-3 (H7-P3 erased
  T88's), and stage 1 checked RetroArch's own state file instead; L5 — the game went to a menu after the match.
- **OPEN (seen):** the number never reaches 0 at a knockout (round losers at 80, 20, 102): it orders the players at every
  moment but is not the bar's value at a round's end — enough for "who is ahead when time is up", not for "knocked out".
- **OPEN (what waits):** a timed stop that reads the leader when a clock ends; the 4-player title; B's notes — a fold
  skipped as "not testable" should not pass, an N64 fixture whose code lands in memory, a lighter read path.

## 2026-11-11 Queue AK (B98, B99): acceptance in the search; the live read behind its flag

(`docs/memory/evidence/B98_H7_ACCEPTANCE_IN_SEARCH_2026-11-11.md`, `B99_H7_LIVE_READ_2026-11-11.md`)

- **B98:** the search's `decided` needs an accepted answer — template a or b, a hinted family, or a hinted set; (b2) and
  (c) answers are listed as not accepted with the reason; `ranking_pick` says when the answer was one of several
  families passing every fold.
- **B99 (built, not adopted):** `PRIVYHUB_H7=1` → `GET /plugins/games/h7-read` (PS1, SNES, N64): the kept rule
  (`~/privyhub_h7/rules/<game id>.json`) read from the running game — GET_STATUS and READ_CORE_* only, bounded at
  0.6 s, one read per 0.25 s, a row per read in `logs/games/h7_reads.jsonl`. Absent / 0 = today (byte for byte).
- **OPEN (A, attended, ~10 min at the TV): H7-L1** — T88's rule read while the user plays the fight on the stream, the
  read's leader set beside the user's at three pauses and a knockout (`docs/memory/handoffs/SESSION_B_DONE_2026-11-11AK.md`).
- **Noted:** the hub launches a game paused (the stream's start resumes it); the read says `paused: true` until then.
  N64's read form answers on the core, but no N64 value's byte order is anchored (the synthetic ROM leaves RDRAM empty).
- **Noted (B98):** in H7-P3, (b2) read "strong" with 1 of 4 folds run (its training sets over the cap); harmless now
  (a non-hinted (b2) never decides), but a fold skipped as "not testable" still lets a template read "strong".

## 2026-11-11 H7-P3: the cheat list's pair is "who is ahead" — strong, decided, proved; T88's proof slots erased

(`docs/memory/evidence/H7_P3_2026-11-11.md`, `docs/memory/evidence/h7p3_2026-11-11/`)

- **Decided:** with the user's two mid-fight saves ("slot 2: player 1 ahead", "slot 1: player 2 ahead") the search on
  five states is **"strong"**, template h, the hinted pair (P1 0xa961e / P2 0xaaeaa) — accepted by the pre-registered
  rule. It reads 0 / 0 at begin, 140 / 70 and 133 / 140 where each player won, **140 / 100 and 110 / 140 mid-fight** —
  the leader higher every time. The proof met: 5 states × 3 of 3.
- **Erased:** T88's slots 1, 2 and 3 (state + picture; the hub has no slot delete) on the user's HOME-12V request; the
  listing reads them empty; slot 9, the Continue copy and every other game's saves unchanged. **Checked copies of all
  five saves and `rule.json`** stay in the kept folder on the hub's own disk. The hub's slot index still names the three
  files (the listing passes over them; the next SAVE rewrites an entry).
- **OPEN (not shown yet):** the same read on a fight played on the stream — the independent check (the leader sits at
  exactly 140 in all four "end" saves, so the number falling for both players across a fight is not yet seen; a
  finished fight's loser is not at 0).
- **OPEN (B's notes, carried):** (b2) and hinted pairs to answer only when hinted ((b2) here: 29,382 families, 1 of 4
  folds run); some non-hinted (a), (b) and (c) families also pass all four folds — the hinted pair is the answer by
  B97's order.

## 2026-11-11 H7-P2: the hinted pair reads right, the evidence weak — not decided; nothing erased

(`docs/memory/evidence/H7_P2_2026-11-11.md`, `docs/memory/evidence/h7p2_2026-11-11/`)

- **The user's three saves are held as checked copies** (the kept folder on the hub's own disk, read back by hash); the
  user may save over slots 2 and 1.
- **What the cheat list points at:** one per-player level (0 / 0 before the fight; 140 / 70 where P1 won; 133 / 140
  where P2 won) — the only hinted pair that holds; template (h) 1 passing family, but **"weak"**: each winner seen once,
  so no held-out check.
- **OPEN (the user, at the TV, no Code needed):** LOAD slot 3, let P1 win, SAVE into slot 2; LOAD slot 3, let P2 win, SAVE
  into slot 1; then the read line naming both → H7-P2 again with five states (then the proof, and the erase the user asked
  for).
- **OPEN (B's notes):** (b2) and hinted pairs to answer only when hinted ((b2) here: over 200,000 candidates, unrankable);
  a fight played on the stream as the independent check of any rule.
- **Still OPEN:** the erase of T88's proof slots (the user's request, HOME-12V) — waits for a decided, proved rule.

## 2026-11-11 Queue AJ (B96, B97): "decided" redefined; hints from the cheat list; (b2)

(`docs/memory/evidence/B96_H7_HELD_OUT_AND_FAMILIES_2026-11-11.md`, `B97_H7_CHEAT_HINTS_AND_LEVEL_2026-11-11.md`)

- **"decided" = "strong" only:** every winner seen has two "end" states, two winners or more, and a family (one place
  in memory, however it is read) names the winner in every held-out state; the top family by the stated order is the
  answer. "weak" = families hold but a winner was seen once — the tool names the states that would make it strong.
- **OPEN (A, unattended): H7-P2** — the search on T88's states with the hints from its cached cheat list, the folds and
  the evidence level (`docs/memory/handoffs/SESSION_B_DONE_2026-11-11AJ.md` §"A — H7-P2"). With the three states the
  user has saved (begin, one end per winner) the best possible answer is **"weak"**; nothing is erased on "weak".
- **OPEN (the user, at the TV, when they choose):** one more "end" won by each player (saved over slots 2 and 1 once A
  holds copies of the current ones) — what "strong" needs.
- **OPEN (B, proposed):** (b2) — a level whose loser need not be 0 — is the loosest template: on random memory it leaves
  thousands of families passing every fold; as built it answers when no stricter template is strong. Proposed: let (b2)
  and directly tested hint pairs answer only when hinted.
- **Noted:** the hub's SNES cheat lists name no player (no hints for SNES titles today); 23 of 116 PS1 lists give hints.

## 2026-11-11 H7-P1: the win-rule search on the real states — not decided; nothing erased

(`docs/memory/evidence/H7_P1_2026-11-11.md`, `docs/memory/evidence/h7p1_2026-11-11/`)

- **The search on T88's three states (begin / end P1 / end P2) is not decided:** (a) 8,520, (b) 3,084, (c) 163,475
  candidates; `would_split`: "a second 'end' state won by P1". No rule → no `--as-is` proof runs.
- **OPEN (the user, at the TV):** one more save — LOAD the "begin" slot, play the fight, player 1 wins, SAVE into an
  empty slot — then H7-P1 again with four states.
- **OPEN (B, optional):** (b)'s top candidates repeat one health-like pattern (255 / 255 at begin, the loser 0 at each
  end) at several addresses / widths; a tie-break among identical-looking candidates could decide without a new save.
- **OPEN (the user's request, HOME-12V):** erase T88's proof saves (slots 1-3) — not done: the search did not decide.
- **Noted:** the headless PS1 session prints the same "firmware missing" line as the hub's own PS1 launches (no PS1 BIOS
  in either system folder); its core options differ from the hub's game file in one key (the render scale).

## 2026-11-11 HOME-12V: the list's yellow and the SNES cheat met — ca53df0d… CONFIRMED; H7's first state made

(`docs/memory/evidence/HOME_12V_PARITY_2026-11-11.md`, `docs/memory/evidence/home12v_2026-11-11/`)

- **Closed from HOME-12U's list:** **the list's yellow** — the changed buttons' rows yellow in the list as on the
  picture ("Looks great"; B92 on the CONFIRMED app); **the SNES cheat's effect** — a RAM Pro Action Replay code from the
  list that matches the game file worked ("Yep cheat worked"; B90's SNES part met); **the `GET active-cheats` rows** — 0
  this sitting with A's watcher on POST (they were A's own old watcher, not the onn).
- **HOME-12U's C56 note closed:** the user, to Cowork, "Letters were great."
- **Still open (H6):** `activation_verified` reads RetroArch's flag, not the core's (no core check built; a code the core
  drops would still read "verified"); the PS2 disc change (designed); a second source for PS2 / GameCube details and the
  art misses; the user's own cheat files.
- **OPEN (H7, the user's request):** erase the two save states the user made for the proof (slots 2 and 3 of the
  2-player title) once the proof no longer needs them.

## 2026-11-11 HOME-12U: the cheat launch in seconds and the picture readable — 218d9a82… CONFIRMED; the SNES cheat's effect and the list's yellow OPEN

(`docs/memory/evidence/HOME_12U_PARITY_2026-11-11.md`, `docs/memory/evidence/home12u_2026-11-11/`)

- **Closed from HOME-12T's list:** **the N64 cheat launch's length** — the staged path answered T81's launch in ~2 s
  (`activation_mode` "staged", 2 pulses ≤ 8, `activation_verified` true, no `launch_orphaned`; "Game started and cheats
  worked great"); **the picture's size** — beside the rows, readable from the couch ("Looks almost perfect").
- **CONFIRMED on the onn:** `218d9a82…` — the cheat picker, PS2 Patches…, the mapping picture (HOME-12's three
  requirements and B80's screen) now ship.
- **OPEN (client) — the list's yellow (the user's requirement, C56):** "the buttons that are changed are yellow on the
  controller image but also in the list they should be".
- **OPEN (hub / core) — the SNES cheat's effect (C57):** B90 stages SNES cheats where snes9x reads them; RetroArch
  loaded the file, applied it and reported the pick on, the hub verified it — but the effect was not seen ("I was not
  invincible"). The picked code is a ROM-address `address:value` line; whether snes9x's core takes that form, or the
  code fails on its own, is unsettled. `activation_verified` reads RetroArch's state, not the core's.
- **Small (seen in passing):** the onn polls `GET active-cheats` during a game and gets 400 every second (POST-only);
  `activation_mode` / `activation_pulses` are only on `POST active-cheats`, not the status route.
- **The 60-second rule:** no launch without cheats on the hub's rows has come near it (longest 4 s, GameCube).

## 2026-11-11 Queue AG (B90, B91): the cheat launch without the walk, no game left running at a hang-up, the picture beside the rows — OPEN (A's HOME-12 fourth sitting)

(`docs/memory/evidence/B90_CHEAT_STAGED_ENABLED_2026-11-11.md`, `B91_MAPPING_PICTURE_BESIDE_ROWS_2026-11-11.md`,
`docs/memory/handoffs/SESSION_B_DONE_2026-11-11AG.md`)

- **The walk replaced (B90):** RetroArch 1.22.2 applies a loaded `.cht`'s enabled cheats itself when
  `apply_cheats_after_load` is on — measured headless on Mupen64Plus-Next, snes9x and Beetle PSX HW (its `Applying cheat
  changes.` line; the core's memory holds the values). The hub stages only the session's cheats, enabled, and verifies
  from that line plus ≤ 2k + 4 paced index pulses: ≤ 1.13 s on lists up to 2,092 entries (today's walk: 93 s for 677
  entries / 2 picks, 513 s for 2,092 / 4). **OPEN, not measured:** a real title (C46's launch seconds).
- **Found while settling — SNES cheats never loaded on the hub:** the hub runs snes9x, whose cheat folder is `Snes9x/`;
  the hub staged under `bsnes/`; every SNES cheat launch ended in B87's "cheats not ready". Fixed behind the same knob.
- **The hang-up:** a launch answered after the onn has closed its connection (or ≥ 60 s, or the answer cannot be
  written) now stops the game through the onn's own Stop path and writes `launch_orphaned`; the onn's next status read
  shows no game. A launch still working when the onn gives up is not aborted early.
- **The picture (B91):** beside the rows, labels at the rows' 17 sp; renders in `evidence/b91_2026-11-11/render/`.
  **OPEN, by design not measured here:** the onn's density (taken as 2.0) and the user's reading from the couch (C56).
- **A test limit (B91):** at Android's font 1.3× with every control relabelled to the longest label under a wide width
  bound, 4 of 24 labels find no place (left out, never overlapping); not reached at the default font.

## 2026-11-10 HOME-12T: the PS1 cheat and PS2 widescreen work; the picture too small, the N64 cheat launch too slow — 3f21e2c6… NOT CONFIRMED; two items OPEN

(`docs/memory/evidence/HOME_12T_PARITY_2026-11-10.md`, `docs/memory/evidence/home12t_2026-11-10/`)

- **Closed from HOME-12R's list — PS2 Patches… Save (B88):** the onn's `POST ps2-patches` → 200, `ps2_patches.on`
  `ws` read back, the game started in widescreen ("It's widescreen"). The hub half is live and met; the onn's Patches…
  screen ships only in an APK not yet CONFIRMED.
- **Met again:** the picker launching a PS1 cheat (C51; RetroArch-verified, "Yes cheat works").
- **OPEN (hub) — the N64 cheat launch, now its length (replaces HOME-12R's "the cheat file not loaded"):** B87's two
  fixes worked on T81 (`Load game-specific cheatfile` present; the ready probe answered; the picks `on`, read back,
  `activation_verified` true), but the hub selects each cheat by stepping RetroArch's index one answered pulse at a time
  round T81's 677-entry list (each pick enables two indexes) — ~2,000 steps, the launch answered after ~107 s; the onn's
  launch call waits 60 s and had hung up, so the TV stayed on "Launching" and the game ran on unseen until stopped.
  Needed: a selection that does not walk the list, under 60 s on T81 with margin; the hub not leaving a game running
  when the onn hangs up mid-launch. Blocks B87 / B78 (C46).
- **OPEN (client) — the picture's size (B89):** the drawing answered ("looks much better"); at a fifth of the screen's
  height the labels are "hard to read unless up close". Larger, readable from the couch, the rows still visible.
- `85220f99…` stays CONFIRMED (reinstalled at the close). HOME-12's three requirements and B80's widescreen screen stay
  met at the TV but not on the confirmed APK.

## 2026-11-10 Queue AF (B87-B89): the N64 cheat launch, the PS2 Patches route + the client contract, the picture redrawn — OPEN (A's HOME-12 third sitting)

(`docs/memory/evidence/B87_N64_CHEAT_LAUNCH_2026-11-10.md`, `B88_PS2_PATCHES_ROUTE_AND_CONTRACT_2026-11-10.md`,
`B89_MAPPING_PICTURE_REDRAWN_2026-11-10.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-10AF.md`)

- **The N64 cheat launch's cause, settled (B87):** RetroArch's game-specific cheat file is named after the content with
  one more dot-suffix stripped (`X v1.1.v64` → `X v1.cht`); the hub staged `X v1.1.cht`, so **any title with a dot
  inside its name never got its cheats, on every RetroArch system**. Also latent: a cheat pulse sent before the N64
  core runs is lost. Fixed behind `PRIVYHUB_CHEAT_READY` (default on): RetroArch's name staged too; the hub waits for
  RetroArch's cheat-file line and an answered pulse (≤ 10 s); a miss stops the game cleanly with "cheats not ready —
  the game did not finish loading". **OPEN, not measured:** the 10-s bound on a real title (only the fixture's ≤ 0.6 s).
- **`ps2-patches` on POST (B88)** and **a standing contract test** (`tests/client_contract/`): every hub call the
  client's source makes (46, as data), sent with the client's method through the companion's own HTTP server on
  loopback; a source check fails when the client gains a call the list lacks. Only `ps2-patches` POST was unserved.
- **The picture (B89):** one geometry, a fifth of the screen's height at most, labels in non-overlapping boxes; renders
  in `evidence/b89_2026-11-10/render/`.
- **OPEN, next queue (pre-existing):** `tests/input_hold_b8`'s one time-dependent off-by-one (queue AE's note) — see the
  host-suite comparison in `b89_2026-11-10/`.

## 2026-11-10 HOME-12R: the picker and the picture work; the N64 cheat launch and the PS2 Patches save fail — c801caab… NOT CONFIRMED; three items OPEN

(`docs/memory/evidence/HOME_12R_PARITY_2026-11-10.md`, `docs/memory/evidence/home12r_2026-11-10/`)

- **Met at the TV:** B84's picker (its first real run: Launch at the top, the sections with the hub's counts, the
  filter, Left to the top); B85's cleaned lists (N64's sections; a PS1 cheat through the picker, verified by
  RetroArch); B79 a GameCube cheat through the picker; B86's mapping picture ("Much clearer", changes lit yellow).
  **HOME-12's three requirements (the section below) are met at the TV** — they stay open on the onn until an APK
  carrying them is CONFIRMED.
- **OPEN (hub) — the N64 cheat launch:** the launch answers 503 "RetroArch did not report cheat-index navigation
  state"; RetroArch's log has no `[Cheats]` line (the cheat file not yet loaded) and the N64 core still initialising
  when the hub's first `CHEAT_INDEX_PLUS` goes out. Needed: wait for the cheat file's load (or the content running)
  before toggling, tested on a real N64 launch. Blocks B78 (C46).
- **OPEN (client / hub contract) — PS2 Patches… Save:** the onn sends `POST ps2-patches`; the hub accepts the action
  only on GET → 400 "Unknown Games plugin POST action: ps2-patches". B80's and B83's tests called the GET handler
  directly. Blocks B80 (C48); present since queue AC's APK.
- **OPEN (client) — the picture's drawing:** the user: "a big poorly drawn controller at the top" — smaller and
  better drawn.
- `85220f99…` stays CONFIRMED (reinstalled at the close). On it the onn shows the old cheat dialog (now over the
  hub's cleaned lists) and the old editor.

## 2026-11-10 Queue AE (B84-B86): the cheat picker, the cleaned lists, the mapping picture — OPEN (A's HOME-12 resumed)

(`docs/memory/evidence/B84_CHEAT_PICKER_2026-11-10.md`, `B85_CHEAT_LIST_CLEAN_2026-11-10.md`,
`B86_MAPPING_PICTURE_2026-11-10.md`, `docs/memory/handoffs/SESSION_B_DONE_2026-11-10AE.md`)

- **Built, not installed / not adopted:** APK `c801caabe6f121d979afa873668b0c48b47d310067cad8ec57cfa8cbdd48582b` (B84 +
  B86 on `de6682db…`'s sources; pinned `PrivyHub/app/build/queue_ae_built/`); B85 on the hub at the companion's next
  restart. Switches: `debug.privyhub.cheat_picker=0`, `debug.privyhub.mapping_picture=0`, `PRIVYHUB_CHEAT_CLEAN=0`.
- **Found and fixed in B85 (addendum 1):** the hub's cheat reader refused a whole cached list when one entry was a
  heading row (a name with no code) — **N64 8 of 18 and SNES 1 of 13 lists failed on the onn**; with B85 they list.
- **OPEN, honest:** the biggest N64 lists stay long after cleaning (2,092 → 2,072 entries; HOME-12's 677 → 588 with
  282 of them variants): their repeats are real cheats for other targets whose names the source lost. The picker's
  sections, filter and top-fixed Launch are the answer offered; HOME-12's C49 asks the user whether it is usable.
- **OPEN, not proven:** "must be on" codes (N64 17, PS1 15, SNES 6 across the hub's lists) are applied with any pick on
  the lists' own say-so; whether the cores need them is not documented on the hub.
- The client views (the picker's dialog, the picture) are not exercised by the JVM tests (no Robolectric in the
  project) — C49 / C50 at the TV are their checks.
- **OPEN, next queue (pre-existing, not from queue AE):** `tests/input_hold_b8` fails one test (a frame count off by one,
  1347 vs 1348) on HEAD's own export; queue AD's runs passed it — time-dependent.

## 2026-11-10 HOME-12: the first parity sitting — de6682db… NOT CONFIRMED (C46-C48 not run); three client requirements OPEN

(`docs/memory/evidence/HOME_12_PARITY_2026-11-10.md`, `docs/memory/evidence/home12_2026-11-10/`)

- **Met at the TV:** C44 → B76 (art on N64 / PS2 / GameCube; details on N64); C45 → B77 (the assigned profile reached
  PCSX2's and Dolphin's pads; `assigned overrides=1` both; the user: "The input profiles work well"); B81's three
  drop-in folders appeared empty at the first Cheats list.
- **OPEN (client, blocks C46 / C47) — the cheat picker's button:** Extras → Cheats is Android's multi-choice dialog;
  **Launch Cheat Session** comes after every entry in D-pad order. On an N64 list of 677 entries the user held Down a
  minute without reaching it (lists run to 2092; GameCube to 147). Needed: the button reachable without walking the
  list (above it, a jump key, or a filter). The dialog is the same in `85220f99…` (PS1's lists were short).
- **OPEN (client / host) — the cheat list's clutter:** RetroArch's N64 lists merge several collections: on the tested
  title 290 of 677 names repeat, 85 are cheat-cartridge enabler / activator codes (no use on the onn), 461 carry
  P1-P4. The user: "a lot of overlap and ones just called p1 or p2 what does that even mean". Needed: repeats folded,
  enabler / activator entries hidden, "P1" spelled "Player 1".
- **OPEN (client) — the mapping editor:** the user: "it would be much easier to interpret changes if there were a little
  image of a controller with the current mappings showing". Also seen: the rows use the game's (Nintendo-style)
  letters and the choices the pad's (Xbox-style) letters, so the default reads A ← B, B ← A, X ← Y, Y ← X.
- **Not confirmed at the TV (built; tests stand):** B78 (C46 stopped), B79 (C47), B80 (C48, the APK's own cell) —
  run again after the fixes, with a new APK.
- `85220f99…` stays CONFIRMED (reinstalled at the close, read back, paired, every property empty).
- **The user, after the close:** "We need to return to this update once my requests are fixed/implemented" — HOME-12
  resumes (C46-C48 on the next APK) after B builds the three requirements above.

## 2026-11-10 ART-1R: the art, details and N64 cheats fetched — ART-1's defect RESOLVED; two small items OPEN

(`docs/memory/evidence/ART_1R_2026-11-10.md`, `docs/memory/evidence/art1r_2026-11-10/`)

- **ART-1's defect (the section below) — RESOLVED by B82, seen live:** the dry run listed seven systems (N64 13,
  PS2 115, GameCube 27, every folder available); the fetch found the titles. The companion restart's reconcile wrote
  the 155 `provider_unavailable` records as B expected; the fetch replaced them.
- **The first ART-1's hidden update (B82's finding): no harm** — it only rewrote its own status file to `RUNNING`; no
  list, picture or record written (ADDITION 1).
- **Survives without the knob:** a companion start with no `PRIVYHUB_ART_SYSTEMS` keeps every fetched record and
  `box_art_available` (`SKIPPED_CURRENT`; the files byte-identical); a later full update keeps them via
  `preserve_prior` (read from the code). No drop-in for HOME-12's C44.
- **OPEN (small, for B / the user):** one N64 title's cheat list was rejected by the importer's bound check ("cheat
  count outside accepted bounds"), so N64 cheats show for 12 of 13 titles (`n64-cheat-miss-1`).
- **OPEN (expectation, not a defect):** PS2 / GameCube details have no year / genre / players (PS2 a developer for 60
  of 105) — RetroArch's database has no such lists for them (13 lists unavailable, PS1's 4 included). HOME-12's C44
  should expect the picture and name on those systems, not the details line.
- **Noted:** the dry run downloads each new system's catalog **and its detail lists** (9 files for the three, not
  3) — still whole database files, nothing about any title.

## 2026-11-10 Queue AD (B82, B83): the scan sees every system; the real-entry-point audit — OPEN (A's ART-1 again, then HOME-12)

(`docs/memory/evidence/B82_SCAN_ALL_SYSTEMS_2026-11-10.md`, `docs/memory/evidence/B83_REAL_ENTRY_AUDIT_2026-11-10.md`,
`docs/memory/handoffs/SESSION_B_DONE_2026-11-10AD.md`)

- **ART-1's defect, fixed by B82 (not adopted; applied to the tree uncommitted):** `GamesPlugin.listed_systems()` is
  the one systems builder (the constructor and the tools' scan both use it). With the three system flags the scan
  lists PS2 / N64 / GameCube; without them it is today's, byte for byte.
- **Found while settling B82, fixed by B82:** `from plugins.games import …` runs `companion/plugins/__init__.py`, which
  constructs every plugin; so every run of `tools/update_game_metadata.py` or `tools/update_game_cheats.py` built a
  `GamesPlugin()` for the hub's root and ran the startup reconcile (a full metadata update) in the tool's process. The
  hub's `logs/games/game_metadata_startup_reconcile.json` has read `RUNNING` since ART-1's tool runs (00:33:31Z). With
  the scan fixed alone, A's next dry run would have fetched the three systems' art in the background.
- **Also fixed by B82:** a full cheat run stopped with `CheatError("Unsupported game system")` at the first title of a
  system without a cheat list that has a matched record (PS2 / GameCube after ART-1's fetch; N64 with
  `PRIVYHUB_N64_CHEATS=0`, B78's kept refusal — its test changed). They are now counted as `not_offered`.
- **Expected at the companion restart that loads B82:** the startup reconcile finds the three systems' titles new and
  runs one full metadata update; their records read `provider_unavailable` (no request while `PRIVYHUB_ART_SYSTEMS`
  is off in the companion). — OPEN, next queue: those records count as incomplete, so the update repeats at a
  companion start at most once per 7 days until ART-1's fetch replaces them (for good after a "skip").
- **OPEN, next queue (not changed):** a full metadata update drops the records of titles it did not scan, so one run
  while a drive folder is unreachable loses those systems' fetched details until the next fetch.
- **B83:** every item of queue AC now has a test through the entry point A or the hub calls
  (`tests/art_systems/test_b83.py`); B80's own suite missed a wrong bundle path (B83's catches it). B's standing rule
  from now on: every coded item carries at least one test through the entry point A will call.

## 2026-11-10 ART-1: the fetcher does not see N64 / PS2 / GameCube — OPEN (session B)

(`docs/memory/evidence/ART_1_2026-11-10.md`, `docs/memory/evidence/art1_2026-11-10/`)

- **The defect:** `scan_privyhub_games` (`companion/games/metadata_importer.py`) builds `GamesPlugin` with `__new__`,
  skipping `__init__`, where PS2 / N64 / GameCube join the instance's `SYSTEMS`; the scan returns PS1 / SNES only. It
  also feeds `cheat_importer.py` (B78's N64 cheats) and `startup_reconcile.py`. B76's tests used `games=` fixtures.
- **Effect:** the dry run counts none of the three; the art fetch and the N64 cheat fetch would find no titles;
  HOME-12's C44 and C46 have nothing to show until it is fixed and ART-1 is run again.
- **Seen clean at ART-1:** the companion restart with queue AC's host parts (eighteen lines, `--check` ok, the journal
  clean, the counts as before); no list downloaded, nothing about any title sent.

## 2026-11-09 Queue AC (B76-B81): the first H6 parity queue — OPEN (A's ART-1, then HOME-12 C44-C48)

(`docs/memory/evidence/B76_ART_THREE_SYSTEMS_2026-11-09.md` … `B81_CHEAT_DROPINS_2026-11-09.md`; patches
`docs/memory/patches/B76_…` … `B81_…`; `docs/memory/architecture/H6_PS2_DISC_CHANGE_DESIGN_2026-11-09.md`;
`docs/CHEATS.md`)

- **Built, applied to the tree uncommitted, nothing adopted.** Host parts go live at the companion's next restart;
  B80's client part comes with the APK `de6682dbaf00237c2f6477b68df4fa00e320c0a403ccb2d28863344dee86de28` (pinned in `queue_ac_built/`, **NOT installed**;
  property `debug.privyhub.ps2_patches`, `0` = before). `85220f99…` stays CONFIRMED until HOME-12's rule.
- **The knobs:** `PRIVYHUB_ART_SYSTEMS=1` (B76, opt-in; A's ART-1 sets it in the tool's command only);
  default on with `0` = today: `PRIVYHUB_PROFILES_EXT` (B77), `PRIVYHUB_N64_CHEATS` (B78, inside `PRIVYHUB_N64=1`),
  `PRIVYHUB_GC_CHEATS` (B79, inside `PRIVYHUB_GAMECUBE=1`), `PRIVYHUB_PS2_PATCHES` (B80, inside `PRIVYHUB_PS2=1`),
  `PRIVYHUB_CHEAT_DROPINS` (B81).
- **Open, unattended (ART-1, on the user's word):** the dry run per system, then the art fetch (each matched title's
  database name is sent, as PS1's); then the N64 cheat fetch (the same, C46 needs it).
- **Open, at the TV (HOME-12):** C44 art / details on the three; C45 a profile with a swap on PS2 and GameCube; C46 an
  N64 cheat seen; C47 a GameCube cheat seen; C48 PS2 widescreen on a title that has it.
- **Known limits (disclosed in the records):**
  - a PS2 or GameCube cheat session saves into the title's own slots and memory card (PS1 / SNES cheat profiles keep
    their own);
  - a PS2 title's patches and cheat files show only after its first PrivyHub launch (the serial / CRC come from
    PCSX2's own log);
  - with `PRIVYHUB_N64_CHEATS=0` and N64 records present, today's cheat tool run with `PRIVYHUB_N64=1` stops at the
    first N64 title ("Unsupported game system"), as it would without B78;
  - every PS2 / GameCube launch writes one more game-log line (the Input Profile's source) while B77's knob is on;
  - the GameCube pad has no Select / L1 / L3 / R3: a profile's mapping onto those has nothing to drive there.
- **Deferred (the user's answers):** Mods on N64 / GameCube; GameCube two-disc titles; "NEW" (imports deferred).
  The PS2 disc change is designed (a relaunch on the next disc with the memory card carrying the game), not built.

## 2026-11-09 HOME-11: the bar fits, discs start on 1, the warning — 85220f99… CONFIRMED; queue AA CLOSED; Phase H CLOSED

(`docs/memory/evidence/HOME_11_DISC_SAFE_2026-11-09.md`, `docs/memory/evidence/H5_CHECKPOINT_2026-11-09.md`; patch
`docs/memory/patches/HOME-11_APK_PIN.md`)

- **Met at the TV (2026-11-09, every property empty, seventeen):**
  - **C43** no arrow, no dots, the touchpad inert, the one-disc bar SAVE · LOAD · END on `85220f99…` → B70's client half;
  - **C40** SAVE · LOAD · DISC · END all on the screen, END whole, on the set started on disc 4 → B73;
  - **C41** the set left on disc 4 starts on disc 1 (`PS1 start disc: 1 of 4 (record set)`, RetroArch's 1/4) → B74;
  - **C42** the warning once, "I understand", the chooser, the change `ok` (1 → 2, paused until RESUME), no message
    the second time; the game carried on → B74.
- **The rule:** **`85220f99…` CONFIRMED**, pinned in the three places (tests green); `5f72af4b…` kept in
  `home11_previous/`.
- **Closed here:** the queue AA section below (its HOME-11 cells met); HOME-10's C38 items — the bar's width, RetroArch
  restoring the last disc, the black screen after an unprompted change (settled by B74 as the game's reaction; the
  warning now says so). The HOME-10 section's "To B" items are answered by B73 / B74.
- **Disclosed:** C43 was started with LOAD, not Start Fresh (the readings do not depend on it); C42's pop-up text was
  read from the installed APK, not quoted back by the user; after C40's END the record's mtime was the host's launch
  write (RetroArch did not rewrite it at that close).
- **Phase H:** the user's "Close H" → CLOSED at its checkpoint (`H5_CHECKPOINT_2026-11-09.md`).
- **Still open:** a real "insert disc N" prompt (no save near one); the H6 parity matrix waits for the user's ranking
  (`docs/memory/architecture/H6_PARITY_MATRIX_2026-11-09.md`); the H5 checkpoint's open items.

## 2026-11-09 Queue AA (B73 / B74): the paused bar fits; the disc change made safe — OPEN (A's HOME-11 C40-C43)

(`docs/memory/evidence/B73_PAUSED_BAR_2026-11-09.md`, `…/B74_DISC_CHANGE_SAFE_2026-11-09.md`; patches
`docs/memory/patches/B73_PAUSED_BAR.md`, `…/B74_DISC_CHANGE_SAFE.md`)

- **Built, applied to the tree uncommitted, nothing adopted.**
  - The host part (a set starts on disc 1) goes live at the companion's next restart; `PRIVYHUB_DISC_SWAP=0` = today.
  - The client part comes with the APK `85220f99…4864` (pinned in `queue_aa_built/`, **NOT installed**). Its
    properties: `debug.privyhub.paused_bar_fit`, `debug.privyhub.disc_safe` (`0` = before).
  - `5f72af4b…` stays CONFIRMED until HOME-11's rule.
- **Settled:**
  - B71's bar needed 1018 dp on the onn's 960. The four-button bar now ends at 880 dp; one-disc bars are untouched.
  - **The HOME-10 black screens were the game's reaction** to a lid cycle outside its prompt, as on a console. Beetle
    applies the open / the index / the close in its state at once and latches the lid bit for the game. The same
    sequence carried on twice and went black three times, depending on where the game was. **The host's sequence is
    unchanged.**
  - RetroArch's per-set disk index record restored the last disc. The host now sets it before the launch (disc 1, or
    the user's pick). On the hub the record already reads disc 1 (HOME-10's last change was 4 → 1).
- **Open, at the TV (HOME-11):** C40 the bar, C41 the set starting on disc 1 (after "Start on disc…" → 4), C42 the
  warning → a change during the intro, C43 C37's client half on this APK. A real disc prompt stays untested (no save
  near one).

## 2026-11-09 HOME-10: no pointers and the N64 card met; "Change disc" not met; 64d02f31… not confirmed — OPEN (to B, the next APK)

(`docs/memory/evidence/HOME_10_POINTERS_DISC_2026-11-09.md`, `docs/memory/evidence/home10_2026-11-09/to_b.md`)

- **Met at the TV (2026-11-09, every property empty):**
  - **C37** no arrow and no dots in an N64, two PS1 and a GameCube game, the touchpad swiped and pressed on purpose; the
    host's `-draw_mouse 0` read in the encoder's argv with the hub's pointer inside the game window → B70 both halves.
  - **C39** the N64 card above the "Stabilizing" text ("Buttons at the top") → B72 (a).
  - **B72 (e)** Dolphin's log: the four `evdev/0/PrivyHub Virtual Gamepad P1-P4`, no `SDL/` device.
  - The one-disc PS1 bar without CHANGE DISC; no `discs` in its rows.
- **Not met — C38 (B71):** five changes from the paused bar, every `disc_swap` `ok` true (1-3 steps, 0.95-1.86 s),
  the game paused until RESUME. But **2→4 during the intro → black; the change back 4→1 → still black; 4→1 at disc 4's
  title screen → black** (1→2 and 1→4 during the intro carried on). **END ~95 % off the screen** when CHANGE DISC shows.
- **The rule:** `64d02f31…` NOT CONFIRMED; **`5f72af4b…` reinstalled** from `home10_previous/`, read back, paired; the
  pin unchanged. Until the next APK the onn's touchpad pointer is back (the hub's arrow stays out).
- **HOME-9's "To B" items closed here:** the two pointers (item 2: the host half live, the client half met on
  `64d02f31…`, back with the next APK), the N64 card's overlap (item 3, met on `64d02f31…`), Dolphin's `SDL/0-3` (item
  7's first reading). Item 1, "Change disc", stays open (C38).
- **To B:** the bar must fit four buttons; the black screen after an unprompted change and the change back (the game's
  own reaction vs the swap's sequence on Beetle — open); RetroArch restores the last disc at the next launch.
- **H4:** the user's "Keep all games" — every title on the drive offered (B's (a)).

## 2026-11-09 Queue Z (B70-B72): the two pointers, "Change disc", the small readings — OPEN (A's HOME-10 C37-C39)

(`docs/memory/evidence/B70_POINTERS_2026-11-09.md`, `…/B71_CHANGE_DISC_2026-11-09.md`, `…/B72_SMALL_READINGS_2026-11-09.md`;
patches `docs/memory/patches/B70_POINTERS.md`, `…/B71_CHANGE_DISC.md`, `…/B72_SMALL_READINGS.md`)

- **Built, applied to the tree uncommitted, nothing adopted.**
  - The host items go live at the companion's next restart (default on, no drop-in). Their off switches:
    `PRIVYHUB_CAPTURE_POINTER=1`, `PRIVYHUB_DISC_SWAP=0`, `PRIVYHUB_GC_SDL_PADS=1`, `PRIVYHUB_STATE_REPLY_ROWS=0`.
  - The client items come with the APK `64d02f31…85dd` (pinned in `queue_z_built/`, **NOT installed**). Their
    properties: `debug.privyhub.pointer_hide`, `debug.privyhub.disc_change`, `debug.privyhub.n64_card_top` (`0` = before).
  - `5f72af4b…` stays CONFIRMED until HOME-10's rule.
- **Open, at the TV (HOME-10):**
  - **C37** no pointer in a PS1, an N64 and a GameCube game, the touchpad swiped on purpose;
  - **C38** CHANGE DISC on a multi-disc PS1 title (and absent on a one-disc title);
  - **C39** the N64 card above the details line. It is shown once more on the new APK (its own `shown_top` key).
- **Listed, not built:**
  - **The DualShock / DualSense touchpad press** is a pointer click from the touchpad's own device, not a pad button. It
    is swallowed with the touchpad; ask if it is ever wanted as a button.
  - **RetroArch's own notice** ("Setting disc in tray …", with the core's disc label) may show over the picture briefly
    after a disc change. RetroArch's notifications are left as they are for every session.
  - **After a LOAD on a multi-disc session the disc reads unknown** ("4 discs") until the next change. A state can carry
    another disc, and no line says which.
  - **The audio underruns per session** (121 N64 / 4:21; 76-82 GameCube / ~2 min; HOME-9) — not one of B72's seven.
  - Two host suites fail on HEAD's own full export, before and after B70-B72 alike: `tools/test_c3_f1_recovery_restart.py`
    (a source probe for `restart_encoder=(`) and `tools/test_fec_xor8_2.py`. Unchanged by this queue.

## 2026-11-09 HOME-9+GC: queue X confirmed, the `.m3u` applied, GameCube from the onn met, G-A16 adopted — OPEN (to B, the next queue)

(`docs/memory/evidence/HOME_9_GC_2026-11-09.md`; `docs/memory/patches/HOME-9_APK_PIN.md`, `…/G-A16_GAMECUBE_ADOPTION.md`)

- **CLOSED here (the HOME-8 / queue X / B69 items, where met):**
  1. HOME-8 C28's hitch bar — B66's split: N64 bar 0.0 vs PS1 0.0 (C32);
  2. the first N64 start that never got ready — B65's guard (`continue_load` 4 ms, no skip, C30); the onn's re-arm in the
     CONFIRMED APK, not exercised (no drop at a start);
  3. the client items — the N64 layout card once (C29), "This game supports 2 players" with the store capped (C31):
     **`5f72af4b…` CONFIRMED**;
  4. the multi-disc `.m3u` — applied on the user's word, 72 from 80, one entry per set, disc 1 (C33; `undo` the way back);
  5. B69 — the launch, the four pads by name (`evdev/0/PrivyHub Virtual Gamepad P1` … `P4`), the layout, SAVE / LOAD (also
     after a relaunch), the Home hold, 60 fps through the stream (C34-C36); **G-A16 ADOPTED** (the eighteenth line).
- **Open (to B):** the "Change disc" entry; the hub's pointer in the capture (`draw_mouse`) and the onn's touchpad pointer;
  the N64 card overlapping the details line; `diag_read`'s negative `fps (min)`; B66's split on the dolphin kind (a hold
  read as bar 4.5, hold-resume 0); `gc_frames.py`'s missing 20-fps class; the readings (Dolphin's `SDL/0-3` named "… P1",
  a back-to-back slot-9 re-save, the SAVE / LOAD replies not logged, audio underruns per session).

## 2026-11-09 B69: the GameCube launch kind — OPEN (to HOME-9+GC)

(`docs/memory/evidence/B69_GAMECUBE_LAUNCH_KIND_2026-11-09.md`; patch `docs/memory/patches/B69_GAMECUBE_LAUNCH_KIND.md`)

- Built behind `PRIVYHUB_GAMECUBE=1`; absent = today (proof per hunk). Not adopted; no drop-in written.
- **Unread until the TV:**
  - the pad device names (`evdev/0/PrivyHub Virtual Gamepad P<n>`, recalled; the game log's `GC pads:` line names a
    mismatch);
  - the axis numbering and the full-travel trigger (`Axis 2-+` / `5-+`);
  - SAVE / LOAD with the game paused (H2-P1 measured both running);
  - the first boot's shader pre-compile through the stream;
  - `[Input] BackgroundInput`'s section (recalled).
- **Live for GameCube:** the hold's return, the stall resume and the give-up save through Dolphin's state hotkeys
  (slots 9 / 8). **Off:** the rewind and the relaunch (four native ports never relaunch).
- The keeper copies Dolphin's logs only after its next restart; `diag_read` reads the live logs meanwhile.

## 2026-11-09 H2-P1: the GameCube probe — OPEN (to B69)

(`docs/memory/evidence/H2_P1_GAMECUBE_PROBE_2026-11-09.md`)

- Dolphin **2609b**: the upstream Linux x64 AppImage, offered on the official download page; `ldd` clean; the user dir
  on the hub; nothing written to the drive.
- T1 / T2 ran twice each at full speed in Vulkan on RADV at 1x:
  - `CPU thread` max 47 %, GPU median ≤ 19 %, Tctl max 61.5 °C;
  - P0a-P0c met on the started PID (`AppRun`);
  - P0e by the F10 hotkey (SIGSTOP never needed); P0f save ≤ 0.21 s, load picture by 0.2 s;
  - P1, P3, P4, P5 met.
- **Not met as measured:** P2's minimum on T2 run 1 (50 vs 55): single repeated frames in two seconds, while Dolphin's
  own render times show no frame over 21 ms across the capture. T2 was measured at its first screen (the game's
  memory-card notice), not a title menu or attract loop.
- **To B69:** the `dolphin` launch kind (`-b -u <user dir> -e <title>`; `-C` is the per-key config form; SIGTERM exit
  0.3-0.5 s, then the AppImage helper's few seconds), the pause hotkey with the CPU-thread check, the state hotkeys,
  `GCPadNew.ini` for the four virtual pads. Not needed on this evidence: the PID and audio workarounds, the keep-awake.
- **P0d / P7** (the pads, the streamed hitch rate): after B69, at the TV.

## 2026-11-09 Queue X (B65-B68): the start that never got ready, the hold-resume split, the client items (APK 5f72af4b… pinned), the library .m3u tool — OPEN (A's HOME-9 C29-C33)

(`docs/memory/evidence/B65_N64_CONTINUE_LOAD_2026-11-09.md`, `…/B66_HITCH_HOLD_SPLIT_2026-11-09.md`,
`…/B67_CLIENT_STRINGS_2026-11-09.md`, `…/B68_LIBRARY_M3U_2026-11-09.md`)

- **B65:**
  - **The cause is a link drop at the start**, which any system can meet, plus the onn's gate latching. B67's re-arm
    waits at most 60 s while frames flow; a link that stays bad past that still fails as before.
  - The queue's "Continue load into a running core" did not happen (the core was paused). The N64 guard is defence
    only.
- **B66:**
  - the bars move to `hitch_s_bar_per_10min`; `hitch_s` keeps today's meaning;
  - a hold resume is recognised by its `via`, so a new resume path needs adding to the list.
- **B67:**
  - **the APK is pinned, not installed** (`queue_x_built/`, `5f72af4b…`); `9aa00ba2…` stays CONFIRMED until HOME-9;
  - the card's glyphs depend on the onn's font (letters otherwise).
- **B68:**
  - **not applied**;
  - an `.m3u` makes a set a new entry: the one in-game memory card needs `--migrate-states`;
  - **a disc swap from the onn is not possible yet** (a host `disc-swap` action + a "Change disc" entry in the Back
    menu: the next APK).
- **Two of session A's files appeared in the tree during this run** (`_cowork_prompt.txt` modified;
  `handoffs/H2-P1_GAMECUBE_PROBE_RUN_TASK.md` new). They were not touched.
- **For the user — leftovers, not deleted:**
  - `/tmp/b_q16x_*` (~229 MB: the copies, the two APK build trees and the scratch);
  - `~/.cache/b_q16x_tmp/` (~51 MB: the host suites' and Gradle's temp).

## 2026-11-08 Queue W (B61-B64): the HOME-7 fixes — the N64 hold freeze, the N64 layout, the PS1 multitap rule, stale pad rows — OPEN (A's HOME-8 C24-C28)

(`docs/memory/evidence/B61_N64_HOLD_FREEZE_2026-11-08.md`, `…/B62_N64_MAPPING_2026-11-08.md`,
`…/B63_PS1_MULTITAP_CAPABILITY_2026-11-08.md`, `…/B64_STALE_PAD_ROWS_2026-11-08.md`; no APK)

- **B61 — the core's part of the freeze is not identified.**
  - The trigger is: a state save sent into a running Mupen64Plus-Next on that title. A synthetic fixture does not
    hang, and T6's own reproduction is A's (HOME-8 stage 1).
  - The fix avoids it: no N64 path saves into a running core.
  - **The cost:** an N64 hold or stall no longer rewinds to the onset (0.4-1.3 s unseen).
  - A port that stays silent anyway gets one `command_port_silent` row and a 10-s retry, not a storm. A hung core
    still needs the user's Stop.
- **B62:**
  - the remap's analog indices (○ = right X+ = C-right, △ = right Y− = C-up) are recalled; C24 reads them back;
  - whether the onn's font draws ⨉ □ △ ○ on the details line is read at C24;
  - **for the next APK (listed):** the layout shown once at the first N64 launch.
- **B63 (default-on):**
  - three players on a PS1 title not flagged multitap-capable are no longer possible (player 2 would be dead);
  - the onn shows today's note "No multitap on this system — 2 players" (the words "This game supports 2 players" and
    capping the onn's stored count are listed for the next APK);
  - the onn's stored count for T1 stays 3, capped by the host at every launch.
- **B64:** the client still sends the previous game's joined count first; the host tags it `stale: true`. The order
  fix is a client change.
- **For the user — leftovers, not deleted:**
  - `/tmp/b_q15w_{base,work,after_b61..b64,scratch}` (~81 MB);
  - `~/.cache/b_q15w_tmp/` (~76 MB: the fixture runs' temp folders, the extracted RetroArch binary removed, and the other host
    suites' temp).

## 2026-11-08 Queue V (B59-B60): N64 through RetroArch built behind `PRIVYHUB_N64=1`; the GameCube probe designed — OPEN (the core's fetch, the user's go; A's HOME-7+N64 C21-C23; H2-P1)

(`docs/memory/evidence/B59_N64_LAUNCH_2026-11-08.md`, `docs/memory/architecture/H2_P1_GAMECUBE_PROBE_DESIGN_2026-11-08.md`;
no APK)

- **B59 is not live until the core exists.**
  - No N64 core is on the hub, and the RetroArch AppImage bundles none: `tools/n64_core_check.py` reads "fetch
    needed".
  - The fetch (`mupen64plus_next_libretro.so` from the libretro buildbot, the sha256 recorded) is A's, with the
    user's go.
  - With the flag but no core, the onn lists N64 and every launch refuses, so the bench drop-in goes on only after
    the core.
- **Recalled, not yet read on the hub:**
  - Mupen64Plus-Next's core-option key names (`--keys` checks them on the fetched file; a wrong one is inert);
  - its default pad mapping (A on south, B on west, the C-buttons on the right stick, Z on the left trigger);
  - the R2 face-button C mode;
  - the size of an N64 save state.
- **N64 always has four ports** (no "Setting up 4 players…"). A title that shows the plugged controllers shows four.
- **The stream's fixed 60-fps capture hides an N64 title's own frame rate:** UX-R3's R rule never fires on a 20-30 fps
  title. `tools/n64_frames.py` measures the title's drawn frames against its internal rate instead.
- **B60 (design only):** Dolphin is not on the hub, Flatpak is absent, and Debian 13's `dolphin-emu` 2503 lacks 10 of
  its 44 dependencies. The rootless way is an upstream AppImage if one exists, else the Debian packages extracted into
  `runtime/`. The user's own `sudo apt install dolphin-emu` is the alternative. Nothing fetched.
- **IMPORT-2 (NES / Genesis from the drive) is DEFERRED by the user** (2026-11-08); its handoff stays written in
  `handoffs/SESSION_B_DONE_2026-11-08U.md`, not run.
- **For the user — leftovers, not deleted:** `/tmp/b_q14v_{base,b59,scratch}` (~25 MB); `~/.cache/b_q14v_tmp/` (the
  other host suites' temp; this queue's suite cleans up).

## 2026-11-08 Queue U (B57-B58): the PS2 multitap relaunch through PINE; import slice 1b — OPEN (A's HOME-7 C20 / C19; IMPORT-2 later)

(`docs/memory/evidence/B57_PS2_RELAUNCH_STATE_2026-11-08.md`, `…/B58_IMPORT_SLICE_1B_2026-11-08.md`; no APK)

- **B57 (inside `PRIVYHUB_PS2=1`):** a third pad in a PS2 game now brings the game back where it was through PINE's
  slot 7 (queue T's "PS2's relaunch restarts the title" is answered in code).
  - **Not yet on the hub:** the real time against B54's 15 s (expected ~9.5-13 s; the boot to the ELF dominates; the
    worst bounds can pass 15 s, recorded as `within_budget: false`).
  - A failed save, ELF hold or picture restarts the title without the state (`state: restarted` and the reason); a
    static / faulted picture costs a second launch.
  - The onn waits 30 s for the relaunch's answer (B54's client timeout): a second launch after a bad picture can come
    near it; past it the client counts a failure while the game still comes back (a client change if C20 shows it).
  - The `.gitignore` line for `PrivyHub-Import/` is in (queue T's follow-up).
- **B58 (behind `PRIVYHUB_IMPORT=1`):** the plain source folder, SNES / NES / Genesis, the journal. Fixture trees only;
  nothing imported.
  - **Without the companion's flag** the list does not read the journal: an interrupted multi-disc PS1 set could show
    its placed discs until the next `apply` cleans them (with the flag — the bench drop-in today — it is hidden).
  - A headered and a headerless SNES dump of one title are not matched by hash (the title rule catches the same name).
  - Zipped games are not imported (unzip first); the plain form takes no BIOS (the stick's `bios/ps1/` only).
  - Re-applying a plan whose titles are already whole is now `already_placed` (exit 0), not B56's `target_exists`
    (exit 4).
- **For the user — leftovers, not deleted:** `/tmp/b_q13u_{base,b57,b58,all,scratch}` (~62 MB); this queue's test temp
  under `~/.cache/b_q13u_tmp/` (~47 MB, from the other host suites, which do not clean up); queue T's leftovers as
  listed below.

## 2026-11-08 Queue T (B54-B56): hold-to-join and the multitap at once; PS2 recovery through PINE; the PS1 USB import — OPEN (A's HOME-7, IMPORT-1)

(`docs/memory/evidence/B54_HOLD_TO_JOIN_2026-11-08.md`, `…/B55_PS2_RECOVERY_STATES_2026-11-08.md`,
`…/B56_IMPORT_SLICE_1A_2026-11-08.md`; APK `9aa00ba2…` pinned, NOT installed)

- **B54 (client, on by default; `player_prompt` `0` = none):**
  - a 500-ms hold joins, and B46's chooser is gone;
  - a third pad on two ports relaunches the title with the multitap at once — the paused frame, "Setting up 4
    players…", the budget 15 s, ~6-10 s expected;
  - PS1 resumes where it was (a relaunch save, then the running-core load). **PS2's relaunch restarts the title**
    (B55's PINE slot is not yet wired into it);
  - a cheat or mod session is not relaunched.
- **B55 (inside `PRIVYHUB_PS2=1`):** the slot-9 save, its load at the hold's return and the stall resume (the picture
  checked after the resume), and the give-up save (slot 8) go through PINE. The rewind stays off.
  - **Not yet on the hub:** the return's time against B16's ≤ 1.0 s.
  - A failed picture leaves the game running with a `rewind_failed` row.
- **B56 (behind `PRIVYHUB_IMPORT=1`):** the PS1 import tool with the user's four defaults. Tested on fixture trees
  only; nothing imported.
  - A hand-copied `PrivyHub-Import/` folder in the repo is not git-ignored (a one-line follow-up).
  - The title rule skips a second format of a title already listed ("duplicate: title present"); to replace one, the
    user removes the old file first.
- **For the user — leftovers, not deleted:**
  - 308 `b46_*` dirs in `/tmp`, from B46's `tests/players_session` runs (small; that suite now cleans up after itself);
  - this queue's test temp under `~/.cache/b_q12t_tmp/` (~60 MB, from the other host suites, which do not clean up).

## 2026-11-08 Queue S (B52-B53): the PS2 load fixed in code, PCSX2's log kept per launch — OPEN (A's HOME-6)

(`docs/memory/evidence/B52_PS2_LOAD_2026-11-08.md`, `docs/memory/evidence/B53_PCSX2_LOG_PER_LAUNCH_2026-11-08.md`)

- **B52:**
  - MTVU off (`vuThread = false`; PCSX2 warned its states may not be stable);
  - a load is held until the game's ELF is up (HOME-5's loads went into a VM whose game had never booted);
  - "confirmed" means the game runs from the state: the window's picture moving, PINE running, no `TLB Miss`; else
    "The game did not resume from the save", paused.
- **B53:** PCSX2's log per launch (`-logfile …/<UTC>-pcsx2.log`, 30 days), copied by the keeper, and counted per PS2
  session by `diag_read` (drive read errors, bindings, cards, TLB misses, saves / loads).
- **Open:**
  - **Not yet on the hub:** a LOAD continuing from a save made with MTVU off (HOME-6), and MTVU off's CPU cost (an EE
    thread peak toward ~85-100 % of a core is expected in a heavy title).
  - **HOME-5's save is unusable** (made with MTVU on); the user makes a new one.
  - PCSX2 logs no slow-read line, so a drive count is errors and retries only.
- **Open, for the user — `/tmp` full:** the hub's `/tmp` tmpfs (7.5 GB, RAM) filled during queue S with **B's own test
  leftovers**.
  - About 6.9 GiB in 3,905 directories, left by `tests/ps2_session` (B49-B52) never removing its fixture trees
    (`evidence/b52_2026-11-08/tmp_test_leftovers.txt`).
  - B removed its old `/tmp/b_q*` work copies with the user's go. The auto-mode classifier refused the removal of the
    3,905 leftover dirs, so they remain.
  - **The fix is in:** B53's `_tmp_cleanup` makes every run remove its own temp dirs.
  - **The user (or a reboot, which empties the tmpfs) frees the rest.** `/tmp` read 40 MB free at the queue's end.

## 2026-11-09 HOME-8: queue W's fixes checked — HOME-7's N64 / multitap items closed — OPEN (queue X)

(`docs/memory/evidence/HOME_8_N64_FIXES_2026-11-08.md`)

- **CLOSED (HOME-7's items 1-4):**
  1. the N64 Home hold freeze — B61: no save into a running N64 core (T6 reproduced the hang unattended: a running save,
     ack null, the command port silent, the main thread spinning); the hold now pauses and resumes plainly (C25);
  2. the N64 title's dead buttons — B62's `face_c` remap: △ / ○ jump (C24);
  3. PS1 player 2 under the multitap — B63: the incapable title capped at 2 ports, its `.opt` migrated, player 2 works
     (C26); a capable title keeps 4 (C27);
  4. stale pre-session pad rows — B64: the seq-1 row carries `stale: true` (every start read).
- **Open (to B, queue X):** C28's hitch bar not met by the number (6.6 vs ≤ 2.0 in a 3-min session: the Home-return
  second and one link-loss second); the first T6 start whose stream never got ready (frames flowed, no ready, after a
  Continue load at the launch); the client items (the N64 layout shown once, "This game supports 2 players", the stored
  count capped on the onn, the pad-slot order); the multi-disc `.m3u` on the user's word.

## 2026-11-08 HOME-7+N64: hold-to-join confirmed; PS2 recovery and relaunch met; G-A15 adopted; N64 issues open — OPEN (to B61)

(`docs/memory/evidence/HOME_7_HOLD_TO_JOIN_N64_2026-11-08.md`)

- **Met:** C15 / C16 / C17 (hold-to-join, a 1-player title, the multitap at once in ~6 s) → `9aa00ba2…` CONFIRMED; C18
  (the PS2 Home hold through PINE: load 401 ms, picture ok) → B55; C20 (the PS2 multitap relaunch: state loaded, ~13 s)
  → B57; C21 / C22 (the first N64 title, four ports, SAVE / LOAD).
- **G-A15 ADOPTED** on the user's word ("Yes keep on but we should try to resolve the issues too"): `n64.conf`,
  seventeen lines, `--check` ok.
- **CLOSED here:** the import bench flag (IMPORT-1's note): `b56-import.conf` removed at stage 1 (nothing was placed);
  the list reads "PlayStation (80)" again.
- **Open, to B61:**
  1. **The N64 Home hold freezes the game** (C23): RetroArch's network commands time out at the stall save (GET_STATUS;
     `state_save_failed` ack null; 46 `stall_resume_failed`); reproduce without a window capture (A's capture overlapped).
  2. **An N64 title's buttons** (C23): jump and others dead for every player on one title (another title fine).
  3. **PS1 player 2 under the multitap** (C17): a two-player title reads player 2 from port 2 when the port-1 multitap
     is in; after the multitap at once its stored count keeps it on the multitap at every launch, so player 2 stays dead
     on that title.
  4. Stale pre-session `pad_slots` rows carrying the previous game's joins; the PS2 game's own pause after a relaunch.
  5. The multi-disc `.m3u` (C19: one entry per disc) on the user's word.

## 2026-11-08 IMPORT-1: PS1 from the drive — all duplicate, nothing placed — OPEN (HOME-7 C19; the bench flag)

(`docs/memory/evidence/IMPORT_1_2026-11-08.md`)

- **Run:** `tools/import_usb.py` from the movies drive through `/tmp/privyhub_import_root/PrivyHub-Import/games/ps1`
  (a symlink; the tool unchanged): I1 72 candidates (6 multi-disc), 1 file `unknown_type`; I2 **72 DUPLICATE**, 0
  accepted; I3 placed 0 (exit 0 both); I4 the log name-free; I6 idempotent. The drive's listing hash before = after.
- **No PS1 BIOS on the drive** (the only BIOS files are the PS2 folder's): PlayStation keeps OpenBIOS.
- **The bench drop-in `b56-import.conf` (`PRIVYHUB_IMPORT=1`) stays on at the user's decision** until HOME-7's C19
  (the onn check of the list's marks): seventeen lines, `--check` not ok on the environ only; the list reads
  "PlayStation (OpenBIOS) (80)" while it is in. Off: delete it, `daemon-reload`, restart.
- **Open:** C19 at HOME-7; slice 1b (a plain source folder instead of the symlink root; the other systems).

## 2026-11-08 HOME-6: PS2 LOAD met; G-A14 ADOPTED (the sixteenth line) — OPEN (the user's questions)

(`docs/memory/evidence/HOME_6_PS2_LOAD_2026-11-08.md`)

- **Met:** C12'' (SAVE 0.5 s, Stop, relaunch, LOAD `picture ok 0.9s`, `ELF Loading:` before the load, 0 `TLB Miss`;
  "game loaded without issue") and C14 (the in-game load, `picture ok 0.9s`; "Yes, back at the save").
- **CLOSED here:** HOME-5's C12'c (the black screen after a load — B52: MTVU off, the load after the boot, the picture
  check) and the bench-flag note (HOME-4+): `b49-ps2.conf` replaced by `ps2.conf`, **G-A14 adopted**, sixteen lines,
  `--check` ok on sixteen.
- **The CPU with MTVU off** (T1, a minute of play): the EE thread mean 42.3 %, max 49 % of a core (H3-P2 with MTVU on:
  28-31 % / 62 %); a heavy title's peak still to be read.
- **Open:** the hold / stall through PINE states (the user's question; a save takes ~0.5 s); the drive read-ahead; a
  heavy title's long play; on a 1-player launch the chooser's pick then claim takes 2.5-4.5 s ("it's a bit awkward"
  — the user's question (2)).

## 2026-11-08 HOME-5: PS2 SAVE met, LOAD not met; G-A14 not adopted; the bench flag stays — OPEN (to B: the PS2 load)

(`docs/memory/evidence/HOME_5_PS2_SAVE_2026-11-08.md`)

- **Met:** C12'a SAVE with PrivyHub's button (200, `pine 0x09 ok; file complete 0.5s`, the `.01.p2s` on the hub, "I was
  able to save like a ps1 game"); C12'b Slot 1 listed after Stop and relaunch ("slot 1 had save state labeled");
  C12'd the file on the hub only, the drive unchanged, `savestates: "pine"`.
- **C12'c LOAD not met:** two loads after the relaunch, both 200 / `pine 0x0a ok; confirmed` / PCSX2 `Loaded state from
  slot 1.`, then on resume PCSX2's guest faults (`TLB Miss` at EE hardware registers): "Load is just a black screen".
  PCSX2 warns at the load that MTVU (`vuThread = true` in the hub's ini) makes states unstable. The hub's `confirmed`
  reads PCSX2's log line, not the game running from the state. To B.
- **The bench flag** `b49-ps2.conf` stays at the user's decision (the HOME-4+ note below still stands, with SAVE now
  working and LOAD failing); `--check` not ok on the environ only; G-A14 waits on C12'c.
- **Open:** the user's question on PS2 hold / stall through PINE states (save 0.5 s; the load first).

## 2026-11-08 HOME-4+: `cfe0211c…` CONFIRMED; C11 met, C12 not met; G-A14 not adopted — OPEN (to B: PS2 saving like PS1)

(`docs/memory/evidence/HOME_4_PLUS_2026-11-08.md`)

- **Met, every property empty:** C7 (the chooser at a start and an unpause), C9 (the held-Start release; on slot 1,
  disclosed), C8 (multitap from the launch; off check met), C10 (a) the drop and (b) the restart (off check met). APK
  `cfe0211c…` CONFIRMED, the pin moved.
- **C11 met** (attempt 2): both pads drove players 1 and 2 in T1; no tearing noticed; every B50 hub line met (formatted
  cards, no `Invalid binding`, vsync on, the ini keys).
- **C12 not met (not run, the user's choice):** every "save" was PrivyHub's save-state button, which answers 503 "Save
  states are not available for a PS2 session" by B49's design; no in-game card save was made. **The user's requirement:**
  saving a PS2 game should work like PS1 and the others (the SAVE button) — PS2 save states through PINE move up from
  "later". G-A14 not adopted; PS2 stays bench-only; fifteen lines.
- **C10's off check, disclosed:** with `vod_retry` `0`, today's error path writes the status line behind the
  full-screen player (and only after the player's own retries, +32 s): the user sees the movie paused, no text. B's
  "'Playback error' at once" to correct.
- **Open:** the in-game memory-card save on B50's card (still unshown); the drive read-ahead; the two chooser questions
  (1-player titles; relaunch on a multitap pick).
- **Bench flag on by the user's decision (2026-11-08, 08:32Z):** `PRIVYHUB_PS2=1` in the drop-in `b49-ps2.conf` (as
  HOME-4+ stage 1 wrote it) stands until G-A14 adopts it: sixteen `PRIVYHUB_` lines, the "PlayStation 2" entry listed;
  `--check` reads not ok on the environ (16 ≠ the adopted 15) while it stands, the APK CONFIRMED. **PrivyHub's SAVE /
  LOAD answer an error on PS2 until B51.** Off: delete `b49-ps2.conf`, `daemon-reload`, restart.

## 2026-11-08 B51: PS2 SAVE / LOAD through PINE, answering as PS1 (inside `PRIVYHUB_PS2=1`) — OPEN (A's HOME-5: C12')

(`docs/memory/evidence/B51_PS2_SAVESTATES_PINE_2026-11-08.md`)

- **Built:**
  - PrivyHub's SAVE / LOAD buttons for a PS2 session send PCSX2 2.8.2's PINE `MsgSaveState` (0x09) / `MsgLoadState`
    (0x0A), read from its binary;
  - a save is confirmed by the state file completing in `data/games/ps2/sstates/` (PINE's OK only means queued);
  - a load is confirmed by PCSX2's own log line;
  - the PS1 slot index is written, so "Saved Slot N - date - size", the Game State list and "Saved States" look as
    they do for PS1;
  - B49's "not available" refusal is gone for the buttons.
- **Open:**
  - **Not yet seen on the hub:** a SAVE, Stop, relaunch and LOAD on the TV (C12'). The save's real write time (the
    10-s bound is named from an expected ~1 s; B cannot run PCSX2).
  - **For the user:** a failure answers in PS1's error shape, which over this API is **HTTP 503 `{"ok": false,
    "error": …}` for PS1 too**. So "never 503" and "the PS1 shape" cannot both hold, and B kept the PS1 shape (never
    the refusal).
  - **Still off for PS2, disclosed:** the hold's rewind / state load, the slot-9 save, the stall resume's load (not
    measurable here), the rewind (none in PCSX2), and the link give-up save.
- **Errata from HOME-4+ (descriptions only):**
  - C10's off check: with `vod_retry` `0` the full-screen player shows only the paused picture, and "Playback error -
    marked recently failed" is behind it, ~32 s later;
  - C9's release rule is per pad, slot 0 or 1.

## 2026-11-08 B50: H3-P2's PS2 fixes built (inside `PRIVYHUB_PS2=1`) — OPEN (A's HOME-4+: C11 two pads, C12 a save)

(`docs/memory/evidence/B50_PS2_FIXES_2026-11-08.md`)

- **Fixed in code:**
  - A's audio wait reviewed and kept (the sink-input is the earliest proof of PCSX2's audio stream; PINE answers
    later), plus a ≤ 1-s wait for PINE's first answer;
  - memory cards formatted by the companion when absent or all `0xFF` ("Save failed");
  - vsync on with mailbox allowed (the tears: an immediate present to an unredirected fullscreen window);
  - the SDL3 face-button names (`Invalid binding`);
  - the keeper's PS2 label;
  - the P2 capture's window (`tools/ps2_p2_window.py`).
- **Open:**
  - **Not yet seen on the hub:** PCSX2 reading the companion's card as `[8 MB, Formatted]` and a save surviving a
    relaunch (C12), and both pads driving players 1 and 2 (C11).
  - **The tear fix's cost:** none under MAILBOX; up to ~17 ms latency if the driver gives FIFO (A reads PCSX2's
    frame-time p95 and the user's feel).
  - **Not built:** the drive read-ahead (H3-P2's one 643-ms read second) and PS2 save states through PINE (the user's
    question).

## 2026-11-08 B49: the PS2 launch kind (PCSX2) built behind `PRIVYHUB_PS2=1` — OPEN (A's H3-P2, the streamed run)

(`docs/memory/evidence/B49_PS2_LAUNCH_KIND_2026-11-08.md`; nothing adopted; no client change)

- **Built:**
  - PS2 titles listed on the onn from the drive's games folder (read-only);
  - PCSX2 launched, paused, resumed and exited like any title (the hotkey confirmed by PINE, else SIGSTOP /
    SIGCONT);
  - the four virtual pads mapped for SDL in the DualShock 2 layout; the multitap at launch;
  - memory cards, save states and a BIOS copy (its NVRAM) on the hub;
  - the RetroArch save-state behaviours off for a PS2 session (`ps2_mode` rows);
  - the P2 metric corrected (`tools/ps2_p2_frames.py`).
- **Open:**
  - **H3-P1's P6 / P7:** the streamed play test on the onn with the user's pads is A's H3-P2.
  - **Recalled and unverified on the hub** (read back at H3-P2): PINE's status protocol (else every pause is a SIGSTOP,
    still correct), PCSX2's SDL binding names and multitap pad numbering, and SDL's open order of the four pads.
  - **No PS2 save states:** the hold has no rewind, a stall resumes without one, and a link give-up leaves no recovery
    save.

## 2026-11-07 Queue O (B46-B48): the player chooser at every start and unpause, the movie retry on by default, the PS2 probe designed — OPEN (HOME-4, then H3-P1)

(`docs/memory/handoffs/SESSION_B_DONE_2026-11-07O.md`; APK `cfe0211c…a65f` built and pinned, NOT installed;
`8ba4d996…` stays CONFIRMED)

- **B46, built** (`docs/memory/evidence/B46_PLAYER_CHOOSER_2026-11-07.md`).
  - `debug.privyhub.player_prompt` absent = the chooser `Players:  1  /  2  /  multitap (3-4)` at every start and
    every unpause (Resume), then `Player N — press any button` up to the pick; `0` / `off` = none.
  - Claims need a fresh press: HOME-3 C6's held-Start re-claim is fixed in code, not yet on the onn.
- **Open, B46: the ports are set only at launch.** `players_chosen` on the launch sets the PS1 port-1 multitap / the
  `--device` ports / SNES's port-2 multitap. RetroArch cannot change them mid-session, so a pick that needs other ports
  applies at the title's next launch, and the prompt says so.
  - SNES's multitap device id (257) is recalled from the cores' sources and not yet seen working on this hub.
  - A relaunch at the start is not built (the user's call).
- **B47, built** (`docs/memory/evidence/B47_VOD_RETRY_DEFAULT_ON_2026-11-07.md`).
  - `debug.privyhub.vod_retry` absent = on.
  - "reconnecting…" is cleared at every READY. The cause of HOME-3 (a)'s leftover mark was **not found**; the fix makes
    the clear unconditional.
  - A range request open at a companion restart now gets a `closed: shutdown` row (inside the adopted fifteenth line).
- **B48, designed** (`docs/memory/architecture/H3_P1_PS2_PROBE_DESIGN_2026-11-07.md`): standalone PCSX2.
  - The capture is emulator-agnostic (x11grab by PID). The audio is a per-app sink by PID.
  - The input needs no bridge (the same four uinput pads; an SDL mapping only).
  - Pause / exit and the launch need code (B49).
  - BIOS and games go on the movies drive at the user's folders; the G0 import boundary is deferred by the user.
  - Nothing fetched.

## 2026-11-08 H3-P2: PS2 through the stream — OPEN (to B49b)

(`docs/memory/evidence/H3_P2_PS2_STREAMED_2026-11-08.md`)

- **The first launch failed:** the paused handoff froze PCSX2 (SIGSTOP) before its audio stream existed; no audio, no
  release, the onn's "Game stream isn't ready". A's change (uncommitted): the launch waits ≤ 45 s for the PID's
  sink-input. After it (and with PINE answering), both titles launched (6-9 s to play), paused / resumed in < 0.2 s and
  played: hitch 0.0 (T1) and 6.2 (T2) per 10 min.
- **Open:** P7f (T1 54 against 55 in the capture's first second; T2 not measured: the Back fell in the capture);
  T2's one 643-ms drive read; player 2 barely exercised; "Save failed" (the hub memory cards unformatted); "occasional
  frame tears"; PCSX2's invalid A / B / X / Y bindings; the keeper labels PS2 sessions PS1; the change's tests wait 45 s.
- The user's questions: `PRIVYHUB_PS2=1` as the sixteenth line; PS2 save states later.

## 2026-11-08 H3-P1: the PS2 probe — OPEN (to B49)

(`docs/memory/evidence/H3_P1_PS2_PROBE_2026-11-07.md`)

- T1 / T2 run at full speed in PCSX2 v2.8.2, Vulkan on RADV at 1x: P0a-P0c, P1, P3, P4 met; GPU median 17 / 23 %,
  Tctl max 56 / 62.5 °C, no core near 90 %.
- **Not met as measured:** P2's minimum (T1 2: black fade / loading seconds; T2 53: repeated single frames from a
  59.94-Hz picture captured at 60); P5 on T1 (one 552-ms read second on the USB drive). The unique-frame metric needs
  static seconds and the 59.94-Hz beat accounted for before P7.
- **P6 not run:** the design asked for pads on the hub; the user's pads are always on the onn over Bluetooth. Folded
  into B49's streamed run (P7).
- **To B49:** the PCSX2 launch kind (exit by SIGTERM to the started PID, named `AppRun`), the SDL map of the four
  virtual pads, pause / resume / exit from the onn, the BIOS NVRAM write at exit (refused by the read-only mount).
  Not needed on this evidence: the PID and audio workarounds, the keep-awake.
- The drive's SMART counters are unreadable without root (USB); 0 writes throughout.

## 2026-11-07 G-A13 (host): the movie range log, the fifteenth line — OPEN (the client default to B)

(`docs/memory/evidence/G_A13_VOD_LOG_ADOPTION_2026-11-07.md`)

- `PRIVYHUB_VOD_LOG=1` adopted through `vod-log.conf` on the user's "Reconnect by default yes"; `--check` ok on
  fifteen; one local range request wrote one row (206, `complete`).
- **Open (to B, queue O):** the client's movie retry on by default (`debug.privyhub.vod_retry`), and HOME-3's two VOD
  cosmetics ("reconnecting…" left on screen after a resume; a range row lost at a companion restart). A bench drop
  test's drop-in now carries only `PRIVYHUB_VOD_DROP_TEST=1`.

## 2026-11-07 HOME-3: C1'' / C4'' met; C6 not met (valid); C5'' (b) met, (a) two rows short; `8ba4d996…` CONFIRMED — OPEN (G-A13 the user's; C6 to B)

(`docs/memory/evidence/HOME_3_DEFAULTS_PROMPT_VOD_2026-11-06.md`)

- **C1'' / C4'' MET with every property empty** (B42's defaults): a 2.6-s Home held; two pads in slots 0 / 1 both
  starts, only the moved pad counted; `0` / `off` give the old restart and no slot rows.
- **C6 NOT MET (valid), to B:**
  - the user's requirement (verbatim): "It should pop up every time a game is active or unpaused. It's like the
    connection diagnostics, it's to assure consistency and reliability each play session". As built, no prompt shows
    at a start while pads hold slots from earlier in the app's process;
  - a release (Select+Start 2 s) with Start held last re-takes the slot at once (no key-repeat filter on the claim;
    Start first, Select last works);
  - then the user's question: a 1-player title, prompt or none.
- **C5'' to B:** "reconnecting…" stayed on screen after the `drop 45` resume (the movie played); the resumed range
  row was lost at a companion restart (rows are written on close). (b), the restart, MET.
- `8ba4d996…` CONFIRMED; the pin moved; every property empty on the onn.

## 2026-11-06 Queue N (B41-B45): the player prompt, the hold and stable slots on by default, the movie retry made real, the G9 draft, the H0 design — OPEN (HOME-3)

(`docs/memory/handoffs/SESSION_B_DONE_2026-11-06N.md`; the records `docs/memory/evidence/B41_…`, `B42_…`, `B43_…_2026-11-06.md`)

- **B42 (G-A11 / G-A12, the user's yes):** in queue N's APK the hold and stable slots are **on with no property**;
  `0` / `off` turns each off. Every session then sends `pad_slots`, so the heartbeat row's `updates_by_player` is the
  changed-only count and the old per-packet count is `packets_by_player`: a comparison across this APK must read
  `packets_by_player`. `NativeStreamActivity`'s comments for the two lazies still say "(null = today)", which now
  means `0` / `off`.
- **B41, the player prompt** (`debug.privyhub.player_prompt=1`, opt-in): it implies stable slots and claims by first
  press. An unclaimed pad's sticks and non-claim keys are dropped until it presses a face button or Start; the claim
  press and Select+Start both reach the game. The player count comes from `player_mode` / `max_players` / the PS1
  multitap: unknown = 2, and with no SNES multitap path a 4-player SNES title reads 2.
- **B43, the movie retry:** under `vod_retry=1`, a 401 / 403 now refetches the media token (a companion restart no
  longer strands the movie), and "connection to hub lost" shows only after 150 s with no answer. Media3's own reconnect
  hides any outage its 15-30 s buffer covers, so B35 / B43 act only beyond ~35 s; the bench uses `drop 45`. Rows
  posted while the hub is down are lost (posted once).
- **B44, the G9 draft:** 9 met / 3 deferred / 2 open. Open: the local check with the hub's own overlay down (the G4
  runbook's step 18, never scored) and the clean checkpoint. The household-LAN boundary is met by design and never
  probed; relayed-path WAN play is unmeasured.
- **B45, H0 (found while designing):** PS1 `.iso` is listed by the scanner (`games.py` `SYSTEMS`) but refused at launch
  (`emulators.json` has no `.iso`). The PS1 BIOS directory is empty (RetroArch logs the missing firmware at every
  start; the core runs its built-in OpenBIOS, inferred); a real BIOS is the user's decision (save-state compatibility).

## 2026-11-06 HOME-2: C1' / C4' met; C5' not met (valid); `0132b944…` CONFIRMED — OPEN (G-A11 / G-A12 the user's; G-A13 to B)

(`docs/memory/evidence/HOME_2_HOLD_PADS_VOD_2026-11-03.md`)

- **C1' MET:** a 3.5-s Home press kept the session (`held`); the report reads `held` 1, `losses` 1, `restarted` 0 over
  the whole session. G-A11 is the user's question.
- **C4' MET:** two pads in slots 0 / 1 both starts, the onn's virtual remote in none; `updates_by_player` and `/status`
  `changes_by_player` count only the pad that moved. G-A12 is the user's question.
- **C5' NOT MET (valid):** B40's reset hit the streaming movie twice (`dropped: 1`, `how: rst`); the player's own loader
  reopened at `bytes=<P>-` (206) and played on; no player error, no `vod_client.jsonl`, no "reconnecting…". Then the
  close's companion restart, mid-movie, ended its media token: B35 showed "reconnecting…", retried ~2.5 min against
  401s with the hub up, and gave up with "connection to hub lost". **To B:** a drop that outlasts the player's own
  retries; B35 to re-fetch the session / token on retry; a 401 is not a lost hub.
- `0132b944…` CONFIRMED; the pin moved; every property empty on the onn.

## 2026-11-02 Queue M (B38-B40): HOME-1's C1 / C4 / C5 answered in code; APK `0132b944…` built, not installed — OPEN (HOME-2)

(`docs/memory/handoffs/SESSION_B_DONE_2026-11-02M.md`; the records `docs/memory/evidence/B38_…`, `B39_…`, `B40_…_2026-11-02.md`)

- **C4, the onn's "virtual-remote":** KEYBOARD | DPAD | GAMEPAD, controller number 1, **not `isVirtual()`** (that is
  true only for the built-in virtual keyboard) and it answers the gamepad buttons as present, so B34's button test
  passed it. B38 (inside `debug.privyhub.pad_slots=stable`) also needs a face button **and** stick or hat axes. The
  onn's own devices are key-only, so they are excluded by class. **A pad in keyboard-emulation mode (no axes) gets no
  slot either.**
- **`updates_by_player` counted packets, not pads:** the sender sends players 0-3 every ~8-ms tick (CTRL-L1).
  - For a stable-slot client (B38), the heartbeat row's `updates_by_player` is the changed-only count, the old count
    moves to `packets_by_player`, and `/status` gains `changes_by_player`.
  - `/status`'s own `updates_by_player` stays per-packet: the `tools/` probes read it that way.
- **C1, the hold's report counter (B39):** under `surface_hold`, every report after a held loss was the first loss's
  cached snapshot (counters 0, `duration_ms` cut at the loss). Fixed in `0132b944…`; reports from `554ccf61…` with a
  held loss are truncated.
- **The pad's guide key cannot be kept from the onn's system:** its input policy turns it into Home before any app sees
  it. B32's "consume" half is dropped (B39); the hold covers a guide press like a Home press within 12 s.
- **C5 needs the drop from the hub:** B40 builds it behind `PRIVYHUB_VOD_DROP_TEST=1` (bench only, per run, **never to be
  adopted**). A line appended to `runtime/vod_drop_test.trigger` resets the playing movie's connection once (a real
  RST). Its row goes into `logs/vod_drop_test.jsonl`, which is not in B36's keeper list; with `PRIVYHUB_VOD_LOG=1` the
  row is also in `vod_range.jsonl`.

## 2026-11-02 G-A10: the step-up gap closed (`PRIVYHUB_STEP_IN_PLACE=1`, the fourteenth line); B's open items from HOME-1 — OPEN (to B)

(`docs/memory/evidence/G_A10_STEP_IN_PLACE_ADOPTION_2026-11-02.md`)

- **CLOSED: every ladder step restarted the encoder with a new SSRC** (TRIP-R2 E1's ~430-ms gaps, B32).
  - Adopted 2026-11-02: each step is spliced onto the same stream; HOME-1 C2 measured 0.9 / 6.1 ms.
  - The fallback (no splice in 2 s → today's restart, `in_place: false`) has not been seen.
  - G-A10's LAN window had no step to read.
- **Open for B (HOME-1):**
  - **(1) The virtual-remote slot:** the onn's "virtual-remote" declares GAMEPAD and takes player slot 0 under
    `pad_slots=stable`; `updates_by_player` rises on all four.
  - **(2) The hold counter:** the report's `surface_hold.held` reads 0 after a held loss. The onn takes a pad's guide
    key as Home before any app sees it.
  - **(3) The VOD drop test:** it needs the drop with the player in front (the hub-side shim or the router), not the
    onn's Wi-Fi Settings, which release the player first.
- **Seen in G-A10's window, not the line's:** the onn at −67…−69 dBm on 5180 MHz this evening (−51…−56 on the trip).
  Two real stalls with loss (B33 rewound, `why: loss` / `uplink_loss`); hitch 27.7 s / 10 min.

## 2026-11-02 HOME-1: queue L's cells: C2 / C3 met; C1 / C4 not met, C5 invalid; `554ccf61…` not confirmed — OPEN (to B)

(`docs/memory/evidence/HOME_1_TRIP_CLOSE_AND_QUEUE_L_CELLS_2026-11-02.md`)

- **C1, B32's screen-loss hold:** works for the remote's Home (held, 4.4 s, the same session).
  - The client report's `surface_hold.held` reads 0 after a held loss.
  - **The onn's system turns a pad's guide / PS button into Home before any app sees it** ("dropped because the
    policy consumed it"), so B32's key consumption cannot act there.
- **C4, B34's stable slots:** the map is stable across the press order, but the onn's "virtual-remote" input device
  (it declares GAMEPAD) takes slot 0. Two pads then become players 2 and 3, and port 3 is not read on a PS1 without
  multitap. `updates_by_player` still rises on all four players.
- **C5, B35's movie retry: invalid.** Turning the onn's Wi-Fi off from its Settings leaves the app, which releases the
  player before the drop. The cell needs the drop with the player in front (the hub-side shim or the router).
- **`554ccf61…` NOT CONFIRMED** (C5 invalid); `fcd924c2…` is back on the onn. G-A10 (step in place, C2 met) is the
  user's question.

## 2026-10-31 TRIP-R2, Friday off-site play: four episodes — OPEN (to B, queue L)

(`docs/memory/evidence/TRIP_R2_FRIDAY_GAMEPLAY_2026-10-31.md` §5)

- **E1, the self-restarts:** 6 in the evening (3 in golf). Each time the onn took the stream activity out of the
  foreground for 1-9 s (`restart_cause.trigger` surface), not because of a stall or the ladder. Every ladder step also
  restarts the encoder (a new SSRC; 3 of 32 gave a ~430 ms gap and a stall pause). → B32.
- **E2, golf inputs:** no minutes-long delay is in the rows. Presses went into the restarts (≤ 5.3 s), into 3 stall
  rewinds (~0.45 s dropped each), and a 125 / 410 ms control echo. → B33.
- **E3, two-player football:** the link and host were flat. The cause is the pad setup and the client's slot order
  (first input wins, reset at every start). Inferred: no row is per player. → B34.
- **E4, the movie:** the feature's connection ended from the client side at about 1 h 50 min (~07:54Z), and the
  player stopped without retrying. The hub was healthy. → B35.

## 2026-10-31 Queue L (B32-B37): what was built for TRIP-R2's four episodes, and what stays open — OPEN (HOME-1)

(`docs/memory/handoffs/SESSION_B_DONE_2026-10-31L.md`; the records `docs/memory/evidence/B32_…` … `B37_…_2026-10-31.md`)

- **B32, the surface hold:** built behind `debug.privyhub.surface_hold=1` (in APK `554ccf61…`, not installed): a screen
  loss ≤ 12 s keeps the session; each foreground loss is a `surface_lost` row in the recovery log. The cause of
  Friday's six is not knowable from the code; the rows will name it. `KEYCODE_HOME` / `APP_SWITCH` never reach the
  activity (the system takes them): a pad whose Home maps to `KEYCODE_HOME` still leaves (row `user_leave`, no key).
  After a re-attach the heartbeat's `rendered_frames` drops back once (the report keeps `rendered_before_reattach`).
- **B32, every ladder step restarts the encoder with a new SSRC** (32 of 32 on Friday; a ~430-ms gap in 3).
  `h264_vaapi` has no runtime rate control; a same-stream splice is built behind `PRIVYHUB_STEP_IN_PLACE=1` (not
  adopted). Two encoders run at once for ~0.2-0.4 s per step; the onn's handling of an in-stream IDR with no SSRC change
  is untested. **An explicit `PRIVYHUB_REMOTE_RUNG_CAP` beside `PRIVYHUB_REMOTE=1` was inactive;** fixed in the tree
  (live at the next companion restart; no such line is set today).
- **B33, no rewind without loss:** inside the adopted `PRIVYHUB_LINK_RECOVERY=1`, so **live at the next companion
  restart** (off: `PRIVYHUB_REWIND_NEEDS_LOSS=0`). Loss inside the stall's own ~0.5 s shows only in the next heartbeat,
  which the rule cannot wait for; a session's first heartbeats have no predecessor and load as today. The host's
  controller-sequence loss counter is in `/status` only, never in a log.
- **B34, player slots:** first-input order, reset at every start, any stick-axis device eligible, until
  `debug.privyhub.pad_slots=stable` (built, in the APK, not installed). Stable slots last for the app process's life.
- **B35, the movie player:** no retry today; `debug.privyhub.vod_retry=1` (client, 150 s) and `PRIVYHUB_VOD_LOG=1`
  (the per-request range log) built, neither live.
- **B36, the diagnostics keeper:** `privyhub-diag` built, not installed; it imports `tools/trip_log_keeper.py` (keep it).
  A restart's client cause reaches `sessions.jsonl` only in the next session's row (`restart_cause`), or in the same
  session from B32's `surface_lost`.
- **B37, "the control echo" is not a control echo:** `control_round_trip_ms` (the `wan` block's `rtt_ms`) is the 2-s
  health POST's HTTP round trip (a new TCP connection + the hub's synchronous handler), ~4-5× a press's real delay
  off-site. The off-site p95 tail (+~280 ms over p50) is unexplained. Input → photon is measured nowhere.

## 2026-10-24 G4-S4, off-site free play: Home auto-resumes (no pause screen, the rung back at the floor); the onn left the tailnet for ~8 min once; underruns 8-20 / min — OPEN (to B / a watch item)

(`docs/memory/evidence/G4_S4_OFFSITE_FREE_PLAY_2026-10-24.md` §6, §8, §10)

- **The stack on a WAN path held: 0 false holds and 0 uplink silences ≥ 250 ms** in 100.1 min of play.
  - That is direct only, one evening. The bound is < ~0.3 false holds / 10 min (95 %).
  - The relayed path in play is unmeasured; WAN-R1 reads the earlier sessions.
- **Home (the user: "it didn't pause … I'm use to at home where the pause screen shows up"):**
  - the hold fires ~1.06 s after the Home (save at +0.40 s), the game unattended until then;
  - the return is a new client session: the hold releases and the game resumes with no pause screen and no rewind;
  - the ladder restarts at the floor (7000 → 4000, ~14.5 min back to 7000 under the four lines).
  - Likely G-A4's design, not the WAN; to be confirmed on the LAN. **To B:** should Home pause and wait (the old
    pause screen), and should a Home return keep the rung?
  - **Queue K, B28 (2026-10-28; BUILT behind `PRIVYHUB_REMOTE=1`, NOT ADOPTED, no live run): one line for the
    four WAN lines, each acting only on a remote-class session.**
    - **Settled:** as written the four are not LAN-neutral. `PRIVYHUB_START_RUNG=floor` starts a LAN session at
      **5000** (the LAN list's floor), and the other three add rows and fields on the LAN.
    - Under the umbrella a LAN session is today's byte for byte. On an overlay address (direct / relayed / unknown) the
      four are G4-S4's, with one `remote_config` row per session.
    - The replay: G4-S4 13 / 13 the same; the home LAN 16 / 16 today's 7000.
    - **The floor start per new session (a Home return too) stays:** ~12-15 min below 7000 away from home.
    - G-A9 (the thirteenth line) PREPARED, not applied: `docs/memory/patches/G-A9_REMOTE_ADOPTION_PREPARED.md`.
    - Record: `docs/memory/evidence/B28_REMOTE_UMBRELLA_2026-10-28.md`.
    - **CL-B16 (2026-10-29; at home, the onn on 5 GHz, APK `9719ea82…`): back to B on R3 — OPEN.**
      - On the LAN the umbrella is today's: 7000, no remote rows (U1-U3 met).
      - Over the overlay (direct): `remote-direct`, the four in force, the 4000 floor, the 7000 cap once with 0 clamps,
        `wan` in `/status`.
      - **The climb was 2 steps in 13.6 min (4000 → 5500), not ≥ 3:** a client stall with a 333-ms uplink silence put
        the ladder in `HOLD_DOWN` and restarted its count.
      - **The session's `wan_sessions` row was never written:** the companion restarted before a next session in the
        same process.
      - G-A9 is back to B as read. Record: `docs/memory/evidence/CL_B16_REMOTE_UMBRELLA_AND_QUIET_GUARD_2026-10-29.md`.
      - **G-A9 ADOPTED anyway (2026-10-29, the user's "Yes", TRIP-PREP):** the thirteenth line. Its LAN window was
        valid: today's 7000, no remote row.
      - **Still open for B:** `logs/wan_sessions.jsonl` loses the last remote session's row at a companion restart
        (written only when a next session starts in the same process). During the trip, read the keeper's copies and
        `wan` in `/status`. Record: `docs/memory/evidence/TRIP_PREP_2026-10-29.md`.
  - **Queue H (2026-10-25):** B22 shortens the return itself (the start answered before the teardown, the
    release at the new stream's first fresh frame; NOT ADOPTED). Pausing at Home and keeping the rung were not in queue
    H: they stay the user's question.
  - **CL-B13 (2026-10-25):** on the LAN, with B22's `PRIVYHUB_RESTART_FAST=1`, the picture was back 1.7-2.0 s after
    the new activity at three of four returns (6.7-7.5 s without it). Return 1 took 3.12 s (the old audio's stop, 2.2
    s, inside the worker's lock). Back to B with that row and the old encoder's +0.35 / +0.39 s at two returns. Pausing
    at Home is still the user's question.
  - **G-A5 (2026-10-26):** `PRIVYHUB_RESTART_FAST=1` ADOPTED (the eleventh line). The slow return stays OPEN for B:
    3.12 s once (the old audio's 2.2-s stop inside the worker's lock), and the old encoder at +0.35 / +0.39 s at two
    returns.
  - **Queue I, B24 (2026-10-26; BUILT behind `PRIVYHUB_RESTART_FAST_UNLOCK=1`, NOT ADOPTED, no live run):**
    - **Settled:** return 1's old-audio stop ran 2,088 ms because the audio capture's 2-s SIGTERM wait expired (then
      SIGKILL); the other three ran 203-352 ms.
    - The new ready needs only the new encoder's check and `prepare`. The old encoder's flushed frames were forwarded
      because the relay was stopped after its exit.
    - **Built:** the ready answers at the check's end. The old audio's stop runs after it outside the lock (the capture
      killed at 300 ms; `restart_fast_audio_stop`). The relay stops before the old encoder's SIGTERM (SIGKILL after
      100 ms).
    - CL-B13's returns re-timed predict the picture back ~1.2-1.98 s (return 1 tight against the 2.0-s row).
    - No client change: `6bddafc0…` stays. Next: CL-B14 (`docs/memory/handoffs/SESSION_B_DONE_2026-10-26I.md`).
      Record: `docs/memory/evidence/B24_RESTART_FAST_UNLOCK_2026-10-26.md`.
  - **CL-B14 (2026-10-27; `PRIVYHUB_RESTART_FAST_UNLOCK=1`, the onn on 5 GHz, every client property empty):** every
    row met at four returns. The picture was back 1.15-1.86 s after the new activity (one clock), the lock released at
    the check (`unlocked_ms` − `checked_ms` 0), and the old encoder's picture frames ended at the entry. At two returns
    the old audio capture was SIGKILLed at the 300-ms bound. **G-A7 is the user's question.** For B: one 8-byte,
    single-packet frame logged by the relay at the old encoder's exit at every return, and `relay_stopped_ms` 500 once.
    Pausing at Home is still the user's question. Record:
    `docs/memory/evidence/CL_B14_RESTART_UNLOCK_AND_NOTICE_DEFAULT_2026-10-26.md`.
  - **G-A7 (2026-10-27): `PRIVYHUB_RESTART_FAST_UNLOCK=1` ADOPTED (the twelfth line). The slow return is CLOSED:** the
    picture back 1.15-1.86 s at four of four Home returns (CL-B14), the ready no longer waiting on the old audio's
    stop. The confirmation window (no Home press) met every row. Record:
    `docs/memory/evidence/G_A7_RESTART_FAST_UNLOCK_ADOPTION_2026-10-27.md`.
  - **Still OPEN (to B): the stray 8-byte packet.** At each CL-B14 return the relay logged one 1-packet, 8-byte,
    unmarked "frame" within 1 ms of the old encoder's exit, 100-140 ms after the relay's stop (not in CL-B13). It is
    not a picture frame; whether it reached the onn is not in the rows. Also for B: `relay_stopped_ms` read 500 once
    (50-214 at the others). Pausing at Home and keeping the rung stay the user's question.
  - **Queue J, B26 (2026-10-27; SETTLED + BUILT inside the adopted `PRIVYHUB_RESTART_FAST_UNLOCK=1`, no new flag,
    no live run): the stray 8-byte packet is not an exit packet.**
    - It is the old encoder's next frame's first packet. The receive thread read it while the relay's `stop()` held
      its lock for the post-fec shim's ≤ 50-ms join, then sent it once the lock was released.
    - The row's time is the new `start()` closing that open frame; `relay_stopped_ms` is mostly the frame-log
      thread's 0.5-s sleep.
    - **In CL-B14 it never reached the onn** (it was sent to the stopped shim's closed port). Without a shim it would
      reach the onn, where it counts only in `packets` / `bytes`.
    - **Fixed:** the relay's send target is cleared before its stop, and what was noted after the close is dropped.
      The mutation is caught 5 / 5 with the real relay on loopback. It takes effect at the next companion restart.
    - Record: `docs/memory/evidence/B26_RELAY_STOP_STRAY_PACKET_2026-10-27.md`.
- **The onn left the tailnet once:**
  - no-peer 19:38:33-19:45:50Z, ~1 min after it went idle and ~26 s after a companion restart;
  - a second restart was followed by a brief relayed reading only.
  - The cause is not in the hub's files. **Open.**
- **Underruns, in play:** 8.0 / min under the four lines, 20.2 on the ten-line afternoon sessions at 7000 (G4-S3 3.4).
  Audio packets lost 38 / 30 / 11 in three sessions. A watch item, with the Opus underrun item below.
- **Also:** the client sat "reconnecting" for 21 min after the closing restart (session 12's report is that tail).
  Known, as G4-S3 §5.

## 2026-10-21 LAN-R1: the ladder does not step down on loss on the LAN — OPEN; a rule BUILT behind `PRIVYHUB_LAN_LOSS_RULE=1`, NOT ADOPTED

**The standard (the user, 2026-10-21):** "This product needs to work at any house especially lan as long as the Internet
is over 50mb/s." Record: `docs/memory/evidence/LAN_R1_LOSS_STEPDOWN_2026-10-21.md`.
- **Why 7000 throughout Sunday (UX-R1):**
  - Every decrease bar of the adopted `live` ladder carries an fps term (capacity_mild: fps < 57 on ≥ 4 of 5 AND
    lost ≥ 50 on ≥ 3).
  - Sunday's loss came as < 50 per report from 04:56 to 05:05, then as single-report bursts (05:06 491, 05:10
    5,376, 05:20 279, 05:21 899), with fps ≥ 57 on most reports.
  - At 05:21 both terms reached their counts, never in the same 5-report window. The one acted step was
    `capacity_mild` at 05:11:01.
  - The replay through the real controller reproduces both evenings exactly.
- **G5-S2's rules** are not gated on the path, and add nothing: R3.1 once, at 05:11, on the ladder's own tick.
- **G8-S1 showed the same gap:** loss-1 and loss-5 (809 lost/min, fps 52.6) held 7000.
- **Built, not adopted:** one rung down when 2 consecutive 10-s windows each hold ≥ 4 FEC-unrecoverable groups
  (the telemetry carries them; the ladder did not read them), through every gate, floor 5000.
  - Replayed: Sunday 7000→6000 at 05:03:05Z (~3 min before the 05:06 burst), →5500 at 05:06:07, →5000 at 05:10:48.
  - 0 asks in every clean window on file (CL-B5 A/B/L, CL-B6, CL-B7 ×3, G4-S3). Last night, 2 asks, refused by the
    60-s session-age guard.
- **Caveats:**
  - Post-FEC loss does not separate Sunday's early minutes from the clean windows. The unrecoverable groups do only
    at an edge cell, chosen in sample.
  - The rule also steps down under random loss (G8-S1 loss-1: 5000 within 9-11 min), where a lower rate does not
    help.
  - It does not address last night's death (UX-R3: 04:54:55-04:54:59Z, a 4-s bidirectional drop). No 2 × 10-s run
    reached ≥ 4 there, so it made no ask.
- **Next (session A):** the shim's loss-1 / loss-5 / burst at 7000 with the flag on vs absent, then the user's room.

> 2026-11-03: this item's original long heading and the B-queue / CL-B chronology that had grown under it (B1-B4, ML-R1, BENCH-R1..R3, queues C-K, CL-B10..CL-B16, B27 / G-A8, TRIP-PREP, UX-R4, LINK-R1, CL-B14, the old APK pins) moved verbatim to `docs/memory/archive/docs/KNOWN_ISSUES_CLOSED_2026-11-02.md`. Still open from it: the loss guard / stall interaction (index above).

## 2026-10-20 UX-R1, the user's extended evening (2026-10-20 04:19-05:22Z) was bad and got worse — OPEN; the files agree; link vs onn not separable from them; UX-R2: the second evening mostly clean, the damage not repeated (one event so far, untested past play-minute 44); H5 closed (not new); UX-R3: one of last night's two "deaths" found (04:54:55-59Z, a 4-s drop in both directions); the second not distinguishable

**The user's standard, verbatim (2026-10-21): "This product needs to work at any house especially lan as long as the Internet is over 50mb/s."**
On last night, verbatim: "It felt better but there were two memorable instances where I literally died because of
lag. That is completely unacceptable especially over LAN." Where: "Zelda and no idea probably halfway through to last
third of the playthrough." Both evenings were played on a different TV and room from the usual test TV.

**UX-R3 (2026-10-21, read-only from the copies; `docs/memory/evidence/UX_R3_FIND_THE_DEATHS_2026-10-21.md`):**
- **Death 1, seen by the instruments: 04:54:55-04:54:59Z**, 12.3 of 26.4 min into Zelda, both directions at once.
  - The uplink was silent 2.65 s of 4 s (gaps of 967, 350, 342, 546 and 442 ms).
  - Output gaps 410 and 307 ms, the session's largest.
  - A heartbeat was held ~1.5 s, with 61 packets lost after FEC and a 406-ms audio arrival gap.
  - Frame sizes were normal. No recovery row. The ladder read clean.
- **Death 2 is not distinguishable.** The user's window 04:56-05:03Z holds only small hitches (control gaps
  277-297 ms, output gaps 215 / 223 ms).
- **Hitch seconds** (rendered < 50 fps, or a control gap ≥ 250 ms, or an output gap ≥ 200 ms, or post-FEC loss ≥ 30;
  pauses excluded):
  - Sunday 43.3 / 10 min (longest run 28 s); last night 12.9 (mid-play 7.8, longest run 5 s = death 1). This orders
    the two evenings as the user does.
  - September cannot be scored (its logs have rotated). Its reports do not show it cleaner.
  - A candidate metric, not adopted.
- **live cannot act on a 3-5-s drop.** Its rules need 4 of 5 two-second reports bad. In death 1 the window had 1 slow
  report and 0 lossy ones, and the heartbeat was held through the worst of it.
- **What the instruments CAN see:**
  - uplink silences ≥ 250 ms (start and length);
  - downlink loss, FEC, rendered frames and audio per ~2 s;
  - each session's 16 largest output gaps;
  - host transmit per second;
  - the ladder per report.
- **What they CANNOT see:**
  - controller-to-screen latency;
  - input delayed less than 250 ms;
  - the client's send timing;
  - output gaps below the top 16 outside the last 1,024 slow events (so 04:56-05:03:48 last night);
  - the Wi-Fi link's retries and rate (no Opal read);
  - the game's frame on the host;
  - a clock mark from the user at the moment of a death.

**UX-R2 (2026-10-21, the second evening, 2026-10-21 04:42-05:26Z, 43 min, SNES first;
`docs/memory/evidence/UX_R2_SECOND_EVENING_2026-10-21.md`, read-only).** The user: "Ran a few games last night." How it
felt: **no report yet.**
- **Mostly clean.**
  - After the first 5 minutes: post-FEC loss 37.5 / min (UX-R1: 173), underruns 3.9 / min (39.4), concealed 120 / min
    (328).
  - No silence pause, no encoder restart, no resync. Max output gap 534 ms. Only Soul Reaver's first ~2 minutes were
    rough.
- **The single-loss step repeated by the clock, not by play-minute.** FEC-recovered rose ~5 → 20-38 / min at 04:52Z;
  on UX-R1 it came at 04:54-04:56Z.
  - That is play-minute 10 against 35, and SNES was on screen both times.
  - On R2 it fell back to 10-15 / min under PS1.
  - The clock and SNES content cannot be split with two evenings.
- **UX-R1's damage did not repeat at its clock** (05:04-05:21Z read clean on R2). R2 ended at play-minute 44, so
  UX-R1's damaging play-minutes (45-64) are **untested**.
- **SNES played first was clean**, so H3 is weakened. H4 (Opus) is weakened: the same codec was clean.
- **H2 (onn uptime):** weakened *if* the onn was not power-cycled between 10-20 18:31Z and the evening. Its uptime at
  the first frame cannot be read from the device: 14 h 20 m if not cycled. It was cold-booted again ~15:01Z 10-21.
- **H5 CLOSED: not new.** The client ends its stream session at the **Pause menu** (load, save, or anything else) and
  starts a new one at Resume. The gap is the time in the menu.
  - The user's play on 2026-09-20 05:59-06:20Z (same titles, PCM) did the same: 8 reports, every one ending with the
    pause image `saved`, 6-18 s gaps.
- **Added to the instrumented evening:**
  - ≥ 65 min of play;
  - 00:40-01:30 EDT on the clock, starting on PS1 and switching to SNES after ~00:56;
  - the Opal's station counters every 5 min (read-only), required;
  - `boot_count` read at the start and the end.


**The user's report, verbatim (2026-10-20):**
> "I just played for an extended play session and it was horrible. It is much worse than it was weeks ago when I last did one"
> 1. "All the above. Every issue from audio to visual to gameplay. Multiple games all played terrible, especially later on with SNES"
> 2. "Every game got worse as time went on"
> 3. "besides the first 5 minutes, it was not good to terrible"
> 4. (when the earlier good session was) "Earlier" — before the October adoptions.

**The read** (`docs/memory/evidence/UX_R1_EXTENDED_SESSION_REGRESSION_2026-10-20.md`, read-only; nothing run):
- **The files agree with the user.** Five games, 20 client sessions, on the LAN.
  - First 5 minutes: underruns 3.9 / min, concealed 37 / min, post-FEC loss 26 / min. This is the week's clean windows.
  - After: 39.4 / 328 / 173. Bursts at 05:06, 05:10 and 05:20-21 hit video, audio and the onn's control uplink
    together. They ended in two `client_output_silence` pauses, one with an encoder restart (max output gap 4.9 s).
- **SNES is worst, and is also the last 31 minutes.** SimCity, the first SNES game, was clean. The step came at
  04:56Z, one minute into Super Mario RPG, and held into Zelda.
- **Ruled out by the files:**
  - the host (flat);
  - the guide grabs (none in the span);
  - the ladder (7000 throughout);
  - the frame-size tail (the cap held; loss vs frames ≥ 40, ρ −0.13).
- **Loss rose with the minute of the evening (ρ 0.52), and the audio followed the loss (ρ 0.83).**
- **Not separable from the files:** the link, or the onn's receive side. Neither end was read: the link watch is
  stopped, and the onn's `udp6` drops and the Opal were not read. The onn was cold-booted afterwards, so its end state
  is lost. It was ~11.5 h up at the start, not ~1 h.
- **Load State restarts the client session.** That was 16 times in 19 minutes of Emperor's New Groove, at 6-21 s each.
  It is a gameplay cost, but not the trend. Whether it is new since October is unread.

**The hypotheses, ranked by the files** (each test written in the record, none run):
1. **H1 — the receive path degraded over the evening (link or onn).** Test: one instrumented evening, the user
   playing ≥ 60 min, the onn power-cycled first. Every 5 min, read the onn's `udp6` drops plus
   `cl_b6_onn_read` / `cl_b7_onn_threads`, and the Opal's station counters read-only (or the link watch resumed).
2. **H2 — the onn's state with time / sessions.** Tested by the same evening.
3. **H3 — SNES.** Test: the order reversed for one evening; then its kill switches, one per evening.
4. **H4 — Opus (G-A2).** Test: its kill switch for one evening, as a bisect step after H1.
5. **H5 — Load State's restart cost.** CLOSED by UX-R2: not new (the Pause menu ends the stream session; same on 2026-09-20).

## 2026-10-18 CL-B4, the first Opus session: underruns 40 against 9; an off-site Opus start would be refused — OFF-SITE FIXED (CL-B5); UNDERRUNS: G-A2's 78 NOT REPEATED AFTER AN ONN RESTART (CL-B6: 22 / 13), A WATCH ITEM; SPIKES OPEN (the client's CPU measured)

**The user's decision 2026-10-19: Opus stays adopted — the data saving with nothing noticeable; a watch item; hands-on testing will be needed as things change.**

**CL-B7 (2026-10-19, three arms on a fresh onn, per thread; `docs/memory/evidence/CL_B7_OPUS_CLIENT_THREADS_AB_2026-10-19.md`):**
- **Where the cost is: LOCATED (the platform's Opus MediaCodec).**
  - Opus today minus PCM, 150 s in: the PrivyHub process +19.5 % of a core, **plus `media.swcodec` +11.1 %**, ≈ 0.31
    core on the onn.
  - Three quarters of it is framework-side: `MediaCodec_loop` +9.8 (a second looper thread), binder +2.2,
    `media.swcodec` +11.1.
  - Our own threads add +7.5. The `PrivyHub-Native` group (+6.8) cannot be split by name (15-char `comm`).
- **Lean (one call per frame fewer) moved nothing:** framework / binder −0.1 / 0.0, process −0.7. The per-call count
  is not the owner.
- **Spikes ≥ 20 ms:** PCM 70.1, today 121.0, lean 108.7 per min. Lean sits between them, which by the letter of the
  reading means the spikes follow the call count; this is one run each, with lean on the longest uptime and its CPU
  unchanged. **Spikes stay OPEN** with the owner named.
- **Underruns:** PCM 16 / 6, today 25 / 14 (decode queue 45 / 218 ms), lean 12 / 7. Still a watch item.
- **What would cut it** is the user's call: fewer frames through MediaCodec (20-ms frames, +10 ms) or a decoder
  outside it (libopus via JNI; no NDK on the host today).

**G4-S3 (2026-10-19, off-site at 4000):** underruns **34** in the window, across three client starts (Pause/Resume
and a relaunch). Net audio loss 0. Decoder spikes ~45 / min (≥ 50 ms ~4.7). Spikes are lower at 4000 than at 7000 on
the LAN; there is no PCM arm in the run. Underruns stay a watch item.

**G4-S4 (2026-10-24, off-site free play, 100 min; `docs/memory/evidence/G4_S4_OFFSITE_FREE_PLAY_2026-10-24.md` §8):**
- **Underruns in play:** 8.0 / min under the four lines, 20.2 on the ten-line sessions at 7000 from the start. The onn
  ran all afternoon.
- **Audio packets lost:** 38 / 30 / 11 in three of 13 sessions.
- **Spikes ≥ 20 ms:** 85 / min in the 41-min session at 7000 (the LAN at 7000: 105-163).
- Underruns stay a watch item.

**CL-B6 (2026-10-19, the A/B repeated after an onn power-cycle; `docs/memory/evidence/CL_B6_AB_REPEAT_AFTER_RESTART_2026-10-19.md`):**
- **Underruns: G-A2's 78 not repeated.** On a fresh onn (uptime ~7-17 min in the window), Opus read **22 / 13**
  (session / window) and PCM 11 / 8.
  - By the pre-registered reading, G-A2's 78 is consistent with the onn's state after a long evening, not the codec.
    Not proved: one restart, one run per arm.
  - Opus's session count is 2 over ≤ 20; the window count is under.
  - **Watch item:** the underruns of the next sessions, with the onn's uptime beside them.
- **Spikes: OPEN, now with a measured candidate.** ≥ 20 ms: Opus 104.7 / min against PCM 61.4 on the same evening
  (CL-B5: 144 against 100).
  - The onn's PrivyHub process used 107 % against 85 % of a core 150 s into each window (onn busy 51 % against 46 %).
    The Opus decode costs the client ~0.2 core.
  - The ≥ 50-ms spikes are small in both arms (2.9 / 2.2 per min). G-A2's 11.8 did not recur.
  - Not located.
- **CL-B7P (2026-10-19, software only; `docs/memory/evidence/CL_B7P_OPUS_CLIENT_COST_2026-10-19.md`): a hypothesis
  added, a candidate built, CL-B7 pending.**
  - **Hypothesis, from the code:** the ~0.2 core is the MediaCodec client-side per-buffer machinery. That is
    500 synchronous calls/s (5 per 10-ms frame), each a post-and-wait to the codec's looper, plus ~200 Codec2 binder
    transactions/s. The decode itself is expected in `media.swcodec`, outside the process.
  - The count alone gives ~0.03-0.05 core, so the size is unproved.
  - **The spikes would follow** because the client sets no thread priority: the video threads compete as equals with
    a ~6-8-thread audio wake-up chain every 10 ms.
  - **Candidate:** `debug.privyhub.opus_decode=lean` (absent = today) drops one of the five calls. The APK
    `93d29b4a…1624` is built, NOT installed.
  - **CL-B7 (session A):** install it; three arms (PCM, Opus today, Opus lean) with per-thread reads
    (`tools/cl_b7_onn_threads.py`).

**G-A2 (2026-10-19, Opus ADOPTED; `docs/memory/evidence/G_A2_OPUS_ADOPTION_2026-10-19.md` §4):**
- **Underruns REOPENED:** the confirmation run read **78** (50 in the window), over ≤ 20, against CL-B5's 11 / 13 on
  the same APK and codec.
  - One burst of 22 at ~11 s (start-up); ≥ 50-ms decoder spikes 138 (51 / 34); two > 1-s host ctrl gaps.
  - Net audio loss ~0, and the onn's thermal status 0.
  - Not located. The onn had run five sessions since 22:00Z, so a client-side long-uptime effect is a candidate,
    not shown.
  - **Next:** a paired A/B after an onn restart, or the next sessions' underruns watched.
- **Spikes: still OPEN** (163 / min here, under 200).

**CL-B5 (2026-10-18, `docs/memory/evidence/CL_B5_OPUS_DECODE_THREAD_AB_2026-10-18.md`):**
- **Underruns:** with the decode on its own thread, the paired A/B read A (PCM) 19, B (Opus) 11: under ≤ 20. The
  item is closed for underruns.
  - The codec call is still 3.2 ms average and 102 ms max. The decode queue once held 19 frames (185.5 ms behind),
    with 0 dropped.
- **Off-site: FIXED.** `audio_codec.py` `note_setup` records the overlay host for `sig_v` in (2, 3) (one line, with a
  test).
- **Spikes: still OPEN.** On the same evening: 144 / min in B against 100 in A, and max output gap 227 against 180 ms.
  Not located: the onn's CPU shared with the Codec2 thread is the remaining candidate; the onn's CPU was not read.


(`docs/memory/evidence/CL_B4_APK_OPUS_DECODE_2026-10-18.md` §4)

- **Underruns 40** (session report; 32 in the heartbeat window) against CL-B3 R1's 9, on the same rung, with 0 audio
  frames lost net.
  - The client's MediaCodec `audio/opus` runs synchronously on the audio receive thread: 3.3 ms per frame on average,
    84 ms at most, 4 drain timeouts. While it waits, the socket is not read and the queue is not fed.
  - The likely cause, not proven. **Next:** decode off the receive thread (or the async callback, the release order
    kept), then a paired PCM / Opus A/B on one day.
- **Decoder spikes ≥ 20 ms 178/min against 87** (CL-B3 R1), max output gap 501 against 410 ms. The cause is not
  located: the link (the runs are not paired) or the onn's CPU shared with the Codec2 thread. Under the < 200 bar.
- **Off-site, fails closed:** `companion/audio_codec.py` `note_setup` adds the declared overlay host only when
  `sig_v` == 2.
  - A `sig_v` 3 client (every client from CL-B4) has its media host recorded but not its overlay host, so an Opus
    start over the overlay is refused ("the client did not declare it").
  - **Fix before the off-site run at 4000 with Opus:** accept `sig_v` in (2, 3) there (one line, B's module).

## 2026-10-17 G8-S1: the rate-cap cells never reached PLAYING; delay-150 not read as latency-limited — OPEN

(`docs/memory/evidence/G8_S1_ADVERSE_NETWORK_ENVELOPE_2026-10-17.md` §4 (iii), §5)

- **The four cap cells (17-20: `cap-6000`, `cap-4500` @post-fec, off and on) did not reach PLAYING** in any of 12
  suite attempts (23 client sessions).
  - The stream entered the shim at ~8.25 Mbit/s (the 7000 rung with FEC and audio), above both caps.
  - The cap held its rate: 6,000.0 / 4,500.0 kbps out per second, `send_errors` 0, the queue at its 100-ms bound.
  - 27-29 % / 44-45 % was tail-dropped in every second.
  - The client received ~600 packets/s, rendered 9-27 frames and then nothing; each session ended after ~49 s.
  - No ladder decision was written: no PLAYING, so no window.
  - **Candidate readings, none chosen:** (a) the stream's own rate exceeds the cap and the bounded queue drops it;
    (b) the cap stage mis-paces within a second (not visible in 1-s lines); (c) a client start-up timeout.
  - G8-P1's cap proof used a steady synthetic ~6.9 Mbit/s source.
  - A follow-up (G8-S2) is the user's option.
- **G8-S3 / G8-S5 (the 5000 start under cap-6000): PLAYING reached; the drop above the bench, by the spread — MEASURED.**
  - G8-S3 (`docs/memory/evidence/G8_S3_CAP_CELLS_START_RUNG_2026-10-17.md` §3): 6.75 % tail-dropped against the bench's
    1.8-2.4 %, at the bench's mean wire rate (~6.04 Mbit/s); not explained by the mean, it comes with the per-second and
    frame-size spread. Its rules-on cell went silent 417 s in and recovery gave up.
  - **G8-S5 (2026-10-19, `docs/memory/evidence/G8_S5_CAP_CELL_ENCODER_RC_TIGHT_2026-10-19.md`):** paired, flag absent
    against `PRIVYHUB_ENCODER_RC=tight`, both valid with host gates met.
    - Before the control's pause (the first 235 s), the tail drop was 6.52 → 4.43 %, the loss 2,286 → 1,534/min and
      rendered 53.45 → 55.12 fps.
    - **The per-second drop p95 was 19.68 → 15.75 %: not halved** (the bench: 17.1 → 8.0). The largest frame was
      89,248 B in both.
    - **The control cell went silent 235 s in** (`client_output_silence`, 5 restarts, `gave_up_saved`; max gap 366.8 s).
      The `tight` cell held 600 s. That is one run each.
    - By the pre-registered reading the bench did not transfer, and the `tight` item closes as measured; nothing
      adopted.
  - **Still open:** the silences under the cap (G8-S3 cell 2 at 417 s, G8-S5 cell A at 235 s, both without `tight`), not
    located.
- **`delay-150` read lossy (off) and path-changed (on), with 0 latency-limited windows.** Reported. The `rtt_ms`
  measure's source is the client's control echo, which the shim's video-only delay does not cross.

## 2026-10-16 G4-S1, the first off-site session: three items — OPEN

(`docs/memory/evidence/G4_S1_OFFSITE_FIRST_SESSION_2026-10-16.md` §6)

- **The remote row cannot read the host gate (a harness gap, G4-P1).** `tools/e1_remote.py` writes no RetroArch
  FPS-counter override (the title carries no "FPS / Frames"), and it starts the sampler without `--e2`, so no
  `encoder.jsonl`. RetroArch ≥ 59.9, capture 60 ± 0.1 and dup+drop ≤ 0.2/min are therefore not evaluable for any
  remote run. To fix before G4-S2: the remote row writes the same counter override as the local suite, and keeps the
  encoder progress.
- **The hotspot toggle ended the session; the stream came back after a LAN setup** (run 2).
  - The recovery log has `session_ended` 23:12:47.6Z, then `session_started` 157.4 s later, with no `desync_pause` or
    `resumed`. The next `token_issued` was `routing_evidence: lan`, and the overlay path read no-peer to the end.
  - The pre-registered "recovery pause, then a resume" over the overlay was not shown.
  - Whether the onn joined the home Wi-Fi by itself, or the LAN check began then, is not in the files. The hub's
    tailnet-interface firewall is still unread (no `nft`).
- **Run 1 was very lossy and had one 24.5-s controller-silence pause:** 2,259 post-FEC loss/min, 2,344 audio
  underruns, rendered 57.16. The pause coincided with a direct → relayed → direct path change (22:55:52-22:56:23Z).
  Reported, not gated. Run 2's overlay part (before the toggle) read 13.9 loss/min.
- **Also seen:** after the onn changed networks, `tools/e3_state.py` cannot reach it over adb (`adb connect` needed),
  so `--check` reads not ok on `adb` and on the APK while every host field holds.

## 2026-10-16 G5-S1 WAN telemetry: no per-session line when a run ends in a restart; CPU cost over its bar — OPEN (CL-B3 W)

- **Seen:** CL-B3's live smoke, with `PRIVYHUB_WAN_TELEMETRY=1` as a per-run drop-in
  (`docs/memory/evidence/CL_B3_HARDENED_APK_LAN_2026-10-16.md` §4).
  - The `wan` object was live on `/status` and `/diagnostics/stream-telemetry`, with all eleven measures and a
    class per window.
  - **`logs/wan_sessions.jsonl` was never written.** `wan_telemetry.py` closes a session (and writes its line) only
    when the next stream session starts in the same process. The suite's teardown restart ends the process first,
    so a one-session run never logs. The fix belongs to G5-S2: write the line at stream stop and at shutdown.
- **The cost:** the companion was +0.633 point of a core (≤ 0.5 set) and +0.35 MB PSS (≤ 2), W minus R1.
  - These are two runs, not paired arms, at the same 7000 rung. RetroArch was also +1.35 in W.
  - The provider's own cost is not isolated. An idle A/B in G1-S2's way would settle it.
- Not adopted, so the flag stays off. Whether these block G5's adoption is the user's call.

## 2026-10-16 the host-CPU band gate fails on the encoder's share, not on the stack — a BAR item (CL-B2 R3), OPEN

- **Seen:** CL-B2's R3 (PS1-STREAM ×10 min, flag and setting off,
  2026-10-16 13:54Z) read host CPU **12.963 %**, against the band
  10.9 ± 2. It **FAILED by 0.06**, and every other gate held. The user
  decided the APK stays and CL-B2 closes, with the gate recorded FAILED
  (`docs/memory/evidence/CL_B2_IDENTITY_APK_AND_LAN_SMOKE_2026-10-16.md`
  §2a; `cl_b2_cpu_split.json`).
- **The split (% of one core):**
  - The companion and RetroArch were within a point of R1.
  - The **encoder was 46.65, against 35.75** in R1.
  - The ladder polled 7000-7000 in R3, against 5000-7000 in R1.
- **Not explained by the rung mix:** E4-S1's 10.9 reference and CL-B2's
  R2 held 7000 for every poll, with no ladder action, at 36.04 and 35.64 %
  encoder. The cause of R3's +10.9 points is not located.
- **The bar lesson (the user's, extended by the files):**
  - Host-CPU bands must compare runs at an equal rung mix, or report the
    encoder together with its rung.
  - At an equal rung the encoder can still move by ~11 points, so a
    near-edge failure is read through the per-process split before a
    cause is named.
  - Not applied to any tool. Changing the gate or the band is the user's
    call.

<!-- PRIVYHUB_C3_L0_AUDIT:KNOWN_ISSUES:BEGIN -->
## 2026-09-18 C3.L0 audit findings

Added by the `C3.L0` Linux actuator boundary audit. Neither item is fixed by
that work.

- **Linux host resource telemetry never starts.**
  `NativeStreamManager._host_telemetry.start()` is called only inside the
  Windows start path, gated on `_capture_process is not None`.
  `_start_linux_locked` never calls it, while `status()` still publishes a
  `host_telemetry` section, so the field reports an inactive profiler on every
  Linux session. The C2 telemetry contract is unaffected because its sender
  metrics come from the FEC relay `sendto()` boundary, which does run on Linux.
  Status: open, Phase E prerequisite. Does not block C3.

- **`_patches/` and `_probes/` are not covered by `.gitignore`.**
  Status: **RESOLVED 2026-09-18** by the STREAMLINE patch. `.gitignore` was
  deduplicated and now covers `_patches/`, `_probes/` and `Claude outputs/`
  explicitly, alongside the existing `privyhub_*` patterns. The directories
  themselves are left on disk; delete them when you want the space back.

- **Existing C3 probes cannot run on Linux.**
  `companion/diagnostics/c3_actuator_probe.py` and
  `companion/diagnostics/c3_fixed_bitrate_probe.py` require `_wgc_ready()`, an
  HWND capture target and `_build_ffmpeg_command`, and fail closed with
  `wgc_runtime_unavailable` before modifying anything. They are correct as
  written. Status: expected prototype limitation; resolved by the `C3.L1` Linux
  cycle implementation.
<!-- PRIVYHUB_C3_L0_AUDIT:KNOWN_ISSUES:END -->

## UDP transport: two separate entries

**Read this first.** What was one entry is now two, because the evidence
separated them on 2026-09-22.

### Entry 1 — the synthetic burst/gap/duplication pathology: PAUSED

**Symptom.** The Prototype 1 environment could transform nominally paced
UDP traffic into large arrival bursts/gaps and produce **same-stamp
duplicates**, reproduced by synthetic probes **without game load, in both
directions**.

**It is not a Windows-only artifact, and saying so would be wrong.**
`docs/memory/investigations/DEFERRED.md` ("Linux + home Opal + onn UDP
transport root cause", PAUSED after the D083 closeout) records that the
pathology **was replayed from a Linux sender and reproduced
bidirectionally while idle**, that a Linux-only sender implementation
cannot explain it, that `wlan0`/`wlan1`/`br-lan` capture points on the
Opal were **zero-record during confirmed traffic**, and that disabling
OpenWrt flow-offload did not repair it. Proprietary Siflower components
remain in the unresolved region. **D082 is the last valid router-boundary
measurement; D083/D083R1 are invalid as networking evidence.**

**What `D-BASE-B2` changed.** That replay ran on what was then called the
"representative Linux path" — but **the Windows PC was still in it**, a
fact not known when the wording was written. Since `B2` (2026-09-21) the
host is wired directly into the Opal. `B2` compared the two arms and could
**neither implicate nor exonerate** the PC: loss/min median fell only
**2.8x** where the pre-registration required an order of magnitude, the
loss stayed bursty (**4.46** packets per forward-gap event against 11.17),
and **the arms overlapped**, with three PC-path sessions quieter than
every Opal session. **Same-stamp duplication was never re-measured on the
wire** — `duplicate_highest_packets` is 0 in all 29 client reports of both
arms, which is the receiver's view, not the link's.

**So: the synthetic suite has never been replayed on the current
production topology**, and duplication in particular is untested there.
**Status: PAUSED, not resolved.** What would move it: replaying the
preserved synthetic suite on the post-`B2` `Linux + home Opal + onn` path,
or on a different representative router. Do not continue open-ended
router/vendor reverse engineering, and **do not tune product buffering,
bitrate, FEC or decoder thresholds to hide it.** Records:
`docs/memory/investigations/DEFERRED.md`,
`docs/memory/evidence/B2_HOST_ON_OPAL_2026-09-21.md`; full chronology
`investigations/2026-09-07-udp-transport.md`.

### Entry 2 — the in-session packet loss on the production path: RESOLVED

**This is a different fault from Entry 1** — measured under real game
load, on the post-`B2` topology, in the per-second loss counters rather
than in a synthetic probe. Entry 1's duplication signature does not appear
here at all: `late_or_reordered_packets` is **0 across 11 M packets**.

**Cause.** A per-frame micro-burst meeting the wireless hop. The CBR
encoder emits one frame in a hundred as an 80-plus-packet burst at line
rate; that burst overflows the access point's per-station queue; the client
records a forward gap. Established **by intervention, not inference**
(`D-BASE-P6`, 2026-09-21).

**Fix, adopted.** `max_frame_size_bytes = 90,000` is a declared field of
`native_game_720p60_reference` (`D-BASE-P6a`, 2026-09-22), in force with
nothing set in the environment. Loss falls **7-9x** with achieved bitrate,
fps, encoder CPU and GPU power unchanged.

**Residual, measured over three hours** (`D-BASE-S3`, 2026-09-22):
**5.4 losses/min**, 0 resyncs, 0 client socket drops, fps 59.96, hourly
totals trending down (380/340/253). **The residual tracks nothing** —
every Spearman under **0.08** across 1,080 ten-second and 180 per-minute
windows, and the bucketed loss table is flat where uncapped it rose
14-fold. **A tighter cap is not a lever; the loss column is closed at this
level.**

**Reopen conditions** (from `docs/memory/CURRENT.md`, "Do Not Reopen
Without New Evidence"): a sub-second airtime instrument; a driver whose
`tx failed` is independent of `tx retries`; or a moving `drops` column on
the client's socket. Absent one of those, do not re-derive this column.
**Do not revive** loss-as-`host_sent − client_received` (`D-BASE-P4`
measured it at 29x noise) — use the heartbeat's cumulative counters.

**One testing trap:** the driver's `max_frame_size` is a **target, not a
hard ceiling**. Frames land up to ~0.02 % over it. Check with a tolerance,
never `<= 90000` exactly.

### The chronology, 2026-09-21 onward

The subsections below are the investigation in order. **The last three are
the ones to read.**

### Current conclusion — updated 2026-09-21, the cause is identified

**Superseding the 2026-09-15 reading.** As originally written, this section
said the investigation did not establish which network component was at
fault, and listed endpoint Wi-Fi/driver/firmware behaviour, network-device
behaviour, offload/bridging/routing effects and RF scheduling as open
possibilities. **That list is now closed.**

**The cause is a per-frame micro-burst meeting the wireless hop**, and it
was established by intervention, not inference: capping the encoder's
largest frame removes the burst and **7-9x of the loss with it**
(`D-BASE-P6`).

| candidate | state |
| --- | --- |
| the Windows PC as sole cause | **excluded** as sole cause (`B2`); not exonerated |
| the host's send path | **excluded** — relay `send_errors` 0, host UDP `SndbufErrors` 0 (`P3`, `P5`) |
| the air / interference / contention | **excluded** — channel ~93 % idle, no Opal counter moves with the loss (`P4`, `O1`) |
| the Opal's forwarding | **excluded** — every interface `dropped`/`errors` constant 0 (`O1`) |
| the onn's receive path | **excluded** — its UDP socket dropped 0 of 4,349 (`P5`) |
| **a per-frame burst at the wireless hop** | **the cause** — correlated by `P5`, **demonstrated by `P6`** |

The loss is also **reproducible from stream position** rather than
environmental: the same attract loop loses in the same minutes across
sessions. The sections below are the chronology; **the last three are the
ones to read.**

### Which side of the Windows PC it lives on — measured 2026-09-21 (`D-BASE-B2`)

Until 2026-09-21 the host's Ethernet ran to the **Windows PC**, so every
session on disk was measured on host -> PC -> Opal -> onn — the same machine
whose burst/gap/duplication pathology this section records. `D-BASE-B2` moved
the host onto the production path (wired directly into the Opal, onn wireless,
one hop, gate-checked on the host) and re-measured.

**The pathology does not live wholly in the Windows PC.** With the PC out of
the path, across six attract-mode sessions:

- loss/min median **16.6** against the PC-path arm's **46.3** — a 2.8x fall,
  where the pre-registered reading required an **order of magnitude** to
  implicate the PC;
- loss is **still bursty**: **4.46 packets per forward-gap event** against
  11.17, where uniform independent loss would give ~1.0 and A2.2's own
  burstiness threshold is 1.5;
- forward-gap events **did not vanish** — 7 per session against 11.

**And the two arms overlap**: the PC-path arm spans 0.0-206.7 loss/min and
contains the whole Opal range of 7.0-24.1, with three PC-path sessions quieter
than every Opal session. Against a day-to-day swing of 12.6x in the Group A
medians, a 2.8x median shift is **not a verdict**. Every transport column did
move the same way at once (max forward gap 2.84x, max output gap 1.75x, spikes
1.82x) and the Opal arm is markedly tighter, so a real improvement is
plausible — but six sessions in one 17-minute window cannot separate it from a
quiet quarter of an hour.

**So: the burst shrank and stayed bursty. The Windows PC is neither
implicated nor exonerated, and this entry stays open.** Same-stamp
duplication was not re-measured on the wire; `duplicate_highest_packets` is 0
in all 29 client reports of both arms, which is the receiver's view, not the
link's.

Record: `docs/memory/evidence/B2_HOST_ON_OPAL_2026-09-21.md`.

### Is it the host's own send burst? Tested 2026-09-21 (`D-BASE-P3`)

The encoder emits a frame's packets back to back at line rate, so every
frame is a micro-burst into the wireless queue. A diagnostic sender pacer
in the FEC relay (`PRIVYHUB_FEC_PACING_US`, environment, **default off**)
spread each frame's packets instead, clamped so a frame is still out within
8 ms of its first packet arriving. Fifteen 120 s sessions, strictly
alternating with the companion restarted for each, 0 rejected.

**The account is neither confirmed nor dead.** Loss per minute fell in only
**3 of 5** pairs and the medians **1.72x**, short of the pre-registered 4
of 5 and 2x; packets per gap did fall in **4 of 5** and the median maximum
forward gap **halved, 16 → 8**; and **`spike_20_ms`/min rose in 5 of 5**,
+41 %, which the criterion forbids. At 400 µs the achieved spacing reaches
only 187.5 µs and loss fell in **0 of 2** pairs, so the effect does not
scale.

**Read that null with its bound.** Spacing is capped at
`8000 µs / packets-in-frame`, so a frame is clamped above **53 packets** at
150 µs; the mean frame is **15.85** and **11 %** exceed 53. **The large
frames this account blames are exactly the ones the budget refuses to
spread**, so pacing was tested hardest where it applies least. A stronger
test needs a larger frame budget, which costs latency and is a product
decision. Separately the unpaced arm swung **1.8-35.2 loss/min inside one
hour**, so five pairs cannot resolve a 1.7x effect against it.

**Nothing was adopted and the knob defaults to off.** Record:
`docs/memory/evidence/D_BASE_P3_SENDER_PACING_2026-09-21.md`.

### Is it the air? Tested 2026-09-21 (`D-BASE-P4`)

Radio telemetry read from the onn over adb beside seven sessions, no code
change. **The onn is on 5 GHz** — 5180 MHz, channel 36, 80 MHz, 802.11ac,
866 Mbps ceiling, supplicant `COMPLETED` and **never re-associated**.

**The radio does not move with the loss.** Loss/min swung **1.4 → 105, a
74x range**, while RSSI spanned **5 dB in total** across 639 three-second
samples with a median of **−66 in every session**, and **not one scan of any
kind** was logged inside any session window. At **n = 597** heartbeat ticks
in a 20-minute session the client's receive rate against RSSI gives
**rho = −0.022**, against Tx link speed **−0.001**; the 5 % of ticks more
than 10 % below median rate all sit at ordinary RSSI.

**What could not be tested, and it is the half that matters most here.**
This client exposes **no retry, failure, airtime or channel-occupancy
counter** — `tx_retry`, `tx_bad`, `bcnCnt`, `total_tx_retries`,
`total_tx_bad`, the `/proc/net/wireless` discard columns and missed-beacon
count are all identically 0, `noise` is −256, `channel_utilization_ratio` a
constant 15. **Signal strength, association, link rate and background
scanning are excluded as the cause. Interference and airtime contention are
not excluded — they are invisible from this device**, and settling them
needs the Opal side or a client that reports retries.

**The loss is episodic.** A 20-minute session lost **105/min at 14.89
packets per gap** against 3.0-7.0 in two-minute sessions with identical
radio readings — bigger bursts accumulating over longer observation. **Short
sessions sample this pathology badly**, which is the best available account
of the swing that has made every previous arm overlap.

**`D-BASE-R5` (2026-09-21) then made the series directly measurable** and
confirmed it at sixty times the resolution: inside one 20-minute session
the per-minute loss ran **0, 2, 4, 5, 7, 9, 72, 78, 87, 128, 146, 152, 159,
161, 203, 228, 230, 236, 303** — **0 to 303 per minute** with the RSSI
moving 2 dB and the link speed not moving at all. **Minute 6 lost 303
packets and minute 15 lost none, at the same RSSI and the same link
speed.** The per-minute series is now read straight from the heartbeat log
(`TOOLS.md`); the derived-from-counters approach `D-BASE-P4` abandoned is
not needed and should not be revived.

### And the Opal's own view? Read 2026-09-21 (`O1`) — still not the air

The access block is gone; the router was read **read-only** over `ssh opal`
beside two 20-minute sessions — 40 minutes, 269 sampling rounds, 1,196
heartbeats — and it gives the retry and airtime counters the onn cannot.

**Neither airtime nor the Opal's radio is implicated.** Client loss swung
**0-331/min** while every Opal reading stayed flat: channel utilization
**rho −0.434** per minute — *and on the wrong sign*, a busier channel going
with **less** loss — **−0.008** at 10 s, `tx retries` **+0.219**, and
`rx drop misc` plus **every** `dropped` and `errors` counter on `wlan1`,
`br-lan`, `eth0` and `eth0.1` **constant 0** for the whole 40 minutes. The
24 worst ten-second windows read **6.78 %** utilization against **6.94 %**
in the 141 windows that lost nothing at all. In absolute terms **the
channel is ~93 % idle while the game streams** (2.9-3.3 % idle, 6.9 % under
load), so sustained contention is not merely uncorrelated with the loss —
it is **not present**. Retries do run **10.2-11.3 %** of transmitted
packets at −70 dBm, and they do not track the loss.
**`iw dev sta0 link` and `iw dev sta1 link` both read `Not connected`**, so
the 5 GHz radio is not time-shared with a wifi uplink.

**And the loss is reproducible.** The per-minute loss series of two
sessions started three minutes apart agree at **Pearson 0.964** while their
totals differ:

```text
A  4  2 214  8 123 180 121  0  84  89 188 115 272 17 90 0 242 331 148  2
B 12 30 212  3  94 173 135  4 103  80 162 121 204  0 72 2 183 251 185 14
```

Each session relaunches the title, so the attract loop replays and **the
loss follows the replay**. **No wall-clock account — a neighbour, a
microwave, a scan, a thermal ramp — can produce a shape that repeats on
restart.**

### Which queue, then? Answered 2026-09-21 (`D-BASE-P5`)

Two queues were left standing: the AP's per-station wireless queue and the
onn's own receive path. `P5` put three instruments on one clock across two
more 20-minute sessions — **packets per frame** counted in the relay,
**the onn's `/proc/net/udp6` receive-queue `drops`** read over adb, and the
`D-BASE-R5` heartbeat loss counters.

**The onn's receive path is not the queue.** Its UDP socket discarded **0
datagrams in 40 minutes** — 0 of 4,349 lost packets, **0 of 240**
ten-second windows, on the video and the audio socket both. `rx_queue`
peaked at **480,512 bytes of a 2 MiB buffer**, a quarter used at its worst.
Below the socket, `wlan0` `rx_errors`, `rx_missed_errors`,
`rx_over_errors` and `rx_fifo_errors` are **all +0**, and device-wide UDP
`RcvbufErrors` moved **+1** in twenty minutes. **A larger client receive
buffer is not a fix** — ruled out rather than assumed.

**One counter on the onn looks like the answer and is not.** `wlan0
rx_dropped` advances **+36,988** over a session, **16.6x** the loss, but
does **not** track it — per minute Spearman **0.040**, Pearson **−0.123**,
ranging 203 to 8,154 against a loss range of 0 to 293, with every hardware
error counter beside it at zero. It is the ordinary Android
broadcast/multicast filter on a busy home network. **Never read it as
stream loss.**

**The loss tracks the frame-size tail.** Max packets per frame gives rho
**0.583** over 240 ten-second windows and **0.780** over 40 minutes;
`frames >= 80 packets` **0.569** and **0.779**; forward-gap events the
same. Meanwhile **frame rate and mean frame do not move at all** — 599-601
frames per 10 s, mean 12.96-14.20 packets — so nothing about the *volume*
of traffic changes. **Only the tail moves, and the loss moves with it.**

**The distribution**, ~72,600 frames a session at CBR 7000 kbps:

| | p50 | p90 | p99 | max | >= 40 pkt | >= 80 pkt |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| session A | 11 | 29 | **82** | **207** | 3.99 % | 1.01 % |
| session B | 11 | 29 | **78** | **208** | 4.03 % | 1.00 % |

**The shape is the problem, not the rate.** A nineteen-fold spread between
the median frame and the p99, emitted back to back at line rate into a
wireless queue.

**So the mechanism is a per-frame micro-burst meeting the wireless hop** —
the AP's per-station queue or the air during the burst. It is **not
observed directly and cannot be on this AP**, whose `tx failed` is a copy
of `tx retries` (`O1`), so retry exhaustion is unreadable. The case is that
**everything else on the path now reports zero** and the one thing that
moves with the loss is how big the burst is. Three earlier results fall
into place: **`P3`'s bounded null** (its 8 ms budget clamps above 53
packets a frame — exactly this tail), **the audio/video split** (0.024 %
against 0.214 % on one radio in one second), and **the content-lock** (the
frame-size tail repeats across sessions at Pearson **0.996**, more tightly
than the loss at 0.890).

Records: `docs/memory/evidence/D_BASE_P5_WHICH_QUEUE_2026-09-21.md`,
`O1_OPAL_AIR_VIEW_2026-09-21.md`,
`D_BASE_P4_AIR_TELEMETRY_2026-09-21.md`,
`D_BASE_R5_HEARTBEAT_LOSS_COUNTERS_2026-09-21.md`.

### Controlled 2026-09-21 (`D-BASE-P6`) — and that settles the cause

`P5` left a correlation: loss rises and falls with the count of large
frames. `P6` **intervened on that variable** across seven 20-minute arms
with baseline bookends, and the loss followed.

| arm | encoder | loss | ≥80-pkt frames | max frame | achieved kbps |
| --- | --- | ---: | ---: | ---: | ---: |
| A0 | default | 2,696 | 718 | 242,418 B | 6,928.9 |
| **A1** | **`-max_frame_size 90000`** | **311** | **0** | 89,996 B | 6,929.7 |
| A2 | `-max_frame_size 60000` | 299 | 0 | 60,092 B | 6,929.2 |
| B1 | `-bufsize 117k` (VBV) | 938 | 0 | 17,144 B | 6,931.3 |
| A0′ | default | 2,189 | 717 | 244,794 B | 6,930.0 |
| A1r2 | `-max_frame_size 90000` | 408 | 0 | 89,937 B | 6,929.7 |
| A0r2 | default | 2,896 | 734 | 247,170 B | 6,929.9 |

**8.7x and 7.1x on two independent pairs**, against a pre-registered bar of
2x. Forward gaps 306 → 105, maximum forward gap 61 → 13-27 packets, spikes
61.6 → 33-35 per minute, fps 59.58 → 59.88; audio loss falls too.

**The causal pattern, not just the totals.** Windows assigned to the bucket
of their largest frame:

| bucket | A0 loss/window | A0r2 | A1 | A1r2 | B1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| < 40 packets | 3.33 | 4.62 | 1.63 | 2.88 | **7.79** |
| 40-59 | 2.45 | 2.71 | 2.83 | 4.91 | — |
| 60-79 | 1.27 | 3.79 | 2.69 | 2.75 | — |
| **≥ 80** | **42.5** | **45.5** | *(none)* | *(none)* | *(none)* |

**In both baselines the ≥ 80 bucket carries 93-95 % of all loss at ~14x
the loss per window of anything below it.** Capping deletes that bucket
**while the small-frame buckets stay where they were** — which is the
bucket-specific evidence that distinguishes cause from coincidence.

**The knee was measured, not assumed.** Bucketing A0's windows by their
largest frame in bytes gives **1.2-4.2 loss/window up to 100 KB and 46.3
above it** — a step, not a slope. A1's cap was set just under it and A2's a
third lower.

**And it costs nothing this run can measure.** Achieved bitrate spans
**6,928.9-6,931.3 kbps across all seven arms** (0.03 %); encoder CPU
**26.6-26.9 %**; GPU power overlapping. A cap does not starve the stream,
it redistributes inside it.

**Two bounds on the finding.** The benefit **saturates** — A2 constrains a
third harder for no further gain (299 vs 311) — so the looser cap is the
better setting. And **conventional rate control is a different lever, not a
better one**: B1 flattened hardest of all (every frame 14-16 packets, its
per-0.5 s bitrate range 6,661-7,168 against the default's 64-15,792) yet
lost **3x more than the cap**, and it is **the only arm that raised loss in
windows that had none**. It trades the tail for a higher floor.

**Drift was flagged and survived.** The three baselines ran 2,696 / 2,189 /
2,896 — ±15 %, wider than expected — while their frame distributions stayed
near-identical (≥ 80: 718/717/734). The environment moved; the content did
not; each pair clears the bar against its own bookend.

Record: `docs/memory/evidence/D_BASE_P6_FRAME_TAIL_CONTROL_2026-09-21.md`.

### Resolved on the Linux host path, 2026-09-22 (`D-BASE-P6a`)

**The user made the judgement and adopted the fix.** Having played the
capped arm for about a minute — **no stutters, "could barely tell it was
over the LAN"** (their words, 2026-09-22; a user-stated perceptual result,
not instrument evidence) — they decided to adopt.

**`max_frame_size_bytes = 90,000` is now a declared parameter of the
`native_game_720p60_reference` profile**, in force with nothing set in the
environment. Validated the same day: **loss 249** against an uncapped
2,690-2,896, **zero ≥ 80-packet frames**, max frame **89,874 bytes**,
bitrate **6,929.6 kbps**, fps **59.90**, zero resyncs, zero socket drops,
encoder CPU 26.6 %.

**The mechanism, stated once for the record:**

> **frame-size tail → large-frame burst → wireless queue overflow →
> forward gaps at the client.**

The encoder is CBR, so the *average* rate never moved; what moved was the
*shape*. One frame in a hundred was 80+ packets emitted back to back at
line rate, that burst overflowed the AP's per-station queue, and the client
saw it as a forward gap. Capping the frame bounds the burst. The encoder
spends the same bits — the cap only changes when it may spend them.

**Scope of this resolution.** It is the **Linux host path** only. The
Windows-era burst/gap/duplication pathology recorded at the top of this
section is a **separate deferred note** — measured on a different encoder,
a different capture path and a different machine — and **nothing here
claims it fixed**. The Linux fix is an `h264_vaapi` profile parameter; the
NVENC path ignores the field and logs that it does.

**The uncapped path remains available** — `PRIVYHUB_ENC_MAX_FRAME_SIZE=0`
runs with the flag absent — so the pre-fix behaviour can be reproduced for
comparison at any time without editing source.

**Measured alternatives, not chosen:** a 60,000-byte cap (ties on loss,
constrains a third harder) and VBV `-bufsize` at the one-frame budget
(smoothest bitrate, best spike rate, but 3x the loss and it raises loss in
windows that had none). Both stay reachable through the overrides.

Records: `docs/memory/evidence/D_BASE_P6A_CAP_ADOPTED_2026-09-22.md`,
`D_BASE_P6_FRAME_TAIL_CONTROL_2026-09-21.md`;
`docs/memory/decisions/D-BASE-P6A_FRAME_CAP_ADOPTED.md`.

### The audio starvation counter, named 2026-09-22 (`D-BASE-P7`)

`audio.prolonged_starvation_events` was the last counter in the decoder
report whose meaning was unknown, and it was read as a fault because 32-76
a minute sounds like one. **It is an audio arrival-gap counter**: the code
latches it, so it increments **once per hole in the audio arrival stream
longer than ~15 ms**, never twice for the same hole. Episodes, not polls.

**It measures jitter, not loss** — rho **+0.684** against the per-tick
maximum audio inter-arrival gap over 596 ticks, **+0.020** against audio
loss, and a packet deficit averaging **+0.54 of ~400 expected**, i.e. no
packets missing, only late.

**The hole is periodic and it is not the sender's**: 93 % of ticks show a
largest gap of **50-69 ms**, while the host's audio pacer measures **5.0 ms
average, max 5.08**. The jitter appears between the host's socket and the
onn's, and the rate is therefore a property of the path — 75.9/min on the
old PC path, 32/min on the capped Opal path.

**Read it as a path-jitter rate, not a fault.** 32/min accompanied **4
actual underruns in 20 minutes**. The only client-side lever is a deeper
audio cushion — the queue target is **3 packets (15 ms)** against a p90
hole of **60 ms**, so absorbing it costs about **+45 ms of audio
latency** — and sender-side pacing is closed by measurement. Nothing was
changed and the counter was not renamed; the name is accurate.

**Narrowed by `D-BASE-P8` (2026-09-22):** the holes are ~100/min at
≥ 40 ms (half 50-60 ms), **not aligned with the client's heartbeat or
client-health posts** (5.7-6.6 % within 100 ms of a send, uniform 5 %),
and unchanged by removing the adb socket sampler (-1 %) or slowing the
heartbeat to 10 s (-11 %). The hole is the path's; the AP's per-station
scheduling is the remaining, unmeasured candidate. Records:
`docs/memory/evidence/D_BASE_P8_AUDIO_HOLE_ORIGIN_2026-09-22.md`,
`docs/memory/evidence/D_BASE_P7_STARVATION_COUNTER_2026-09-22.md`.

### Product decision

Do not encode this environment’s measured jitter/duplicate rate into product
buffering or transport architecture.

Preserve the diagnostics. After Phase D establishes the representative native
Linux baseline, replay the acceptance suite during Phase E Linux
resource/transport characterization unless the issue becomes a blocker sooner.

Full record: `investigations/2026-09-07-udp-transport.md`.

<!-- PRIVYHUB_CONTROLLER_LOST_PACKETS_UNDER_PLAY:KNOWN_ISSUES:BEGIN -->
## 2026-09-24 controller transport `lost_packets` under real play — observed, not investigated

- **The controller transport's `lost_packets` rose 76 → 3,177 in ~9 min of
  real play** (the `C3.L3a` smoke session, run `20260924_000330`, preflight
  to state write): **~345 / min**, against ~23 / min on the 2026-09-20
  `C3.L3a` session (287 → 498 over a similar span). `bad_packets` stayed 0,
  and the user reported nothing wrong with input. The counter is a
  sequence-gap count on the client's input datagrams
  (`companion/native_session_io.py`: each jump in the 32-bit sequence adds
  the missing count). **It has never been read under play in the `D-BASE`
  era**: every `D-BASE` session was an attract-mode hold with zero input,
  so there is no baseline for it on the adopted build. Cause not
  investigated; whether this is loss, or the client skipping sequence
  numbers by design, is not known. Status: **open, observed not
  investigated.** Record:
  `docs/memory/evidence/C3_L3A_P2R2_SMOKE_SESSION_2026-09-24.md`.
- **Zero-input baseline, 2026-09-24 overnight (`C3.L3a-S1`)**: with no
  input the client sends ~25,700 controller datagrams a minute, and the
  counter reads **213-438 lost / min** (0.8-1.8 %) across seven attract-mode
  sessions, `bad_packets` 0; the close-out's own C / W status files give
  ~630 / ~680 / min, also zero input. **The ~345 / min under play is inside
  the zero-input range; play does not raise it.** The 2026-09-20 ~23 / min
  is the outlier. Still open, still not investigated. Record:
  `docs/memory/evidence/C3_L3A_S1_TRANSITION_SOAK_2026-09-24.md` (item F).
- **The `C3.L3a` rerun sessions, 2026-09-24, under play**: session 1 (run
  `20260924_115810`) 15 → 3,868 over ~17.2 min, **~225 / min**, inside
  the zero-input band; session 2 (run `20260924_130016`) **1 → 60** over
  ~15.5 min (run start to state write), **~3.8 / min**: ~60× lower than
  session 1 and below every zero-input session, on the same build, host
  and day, about an hour apart. `bad_packets` 0 in both. Recorded as a
  fact; no cause proposed. Record:
  `docs/memory/evidence/C3_L3A_R2_SESSION2_2026-09-24.md`.
- **Session 3** (run `20260924_151953`, under play): **0 → 95** over
  ~16.9 min (run start to state write; the counter started at 0 after the
  companion's 18:00:52Z restart), **~5.6 / min**, `bad_packets` 0 — near
  session 2, below every zero-input session. Record:
  `docs/memory/evidence/C3_L3A_R3_SESSION3_2026-09-24.md`.

  | session | run | lost / min | `bad_packets` |
  | --- | --- | ---: | ---: |
  | rerun 1 | `20260924_115810` | ~225 | 0 |
  | rerun 2 | `20260924_130016` | ~3.8 | 0 |
  | rerun 3 | `20260924_151953` | ~5.6 | 0 |
- **LOCATED 2026-09-24 (`CTRL-L1`): PATH.** Three plain 20-min holds
  (cold, warm, warm) read +171 / +266 / +301 lost (9-15/min). Over the
  same holds every host-side counter read +0: the controller socket's
  `drops`, Udp RcvbufErrors / InErrors, softnet dropped, NIC rx_dropped /
  missed / fifo / errors. So did every Opal interface counter. The onn's
  UDP stack sent everything (SndbufErrors +0).
  - **Where the datagrams go missing**: between the onn's UDP stack and
    the host's NIC, the stretch `T3` located the reverse audio loss in.
  - **What the counter counts**: sequence gaps on one global sequence
    over the four player datagrams of each tick. A reordered pair counts
    2, and a client send error counts 1.
  - **Most of it is true non-arrival.** The per-player lower bound puts
    85-95 % of it there in the high-loss sessions, and ≥ 40-67 % in
    these holds.
  - **The capture was not run** (no tcpdump, no root).
  - **The swing between low (≤ 15/min) and high (200-650/min) regimes is
    not explained.** The client's send rate is the same in both
    (~25,960/min).
  - Status: **located, not fixed**; nothing to fix on the host. Record:
    `docs/memory/evidence/CTRL_L1_CONTROLLER_LOSS_LOCATION_2026-09-24.md`.
<!-- PRIVYHUB_CONTROLLER_LOST_PACKETS_UNDER_PLAY:KNOWN_ISSUES:END -->

## 2026-09-23 — open after the `D-BASE` close-out (baseline MET)

`D-BASE` is closed (`docs/memory/evidence/D_BASE_CLOSEOUT_2026-09-23.md`).
What stays open, recorded as open rows, not failures:

- **Max output gap** — 163 / 110 ms at close-out against the ≤ 100 ms
  target; ~100-330 ms across the capped build. The transport's: single
  loss bursts or a late IDR, not the decode path. **Open.**
- **Warm-state loss between the ends** — from ~7 min into a cold stream
  the path drops single packets between the host's NIC and the onn's IP
  stack (`T2`, `T3`); audio redundancy covers audio, FEC covers most
  video. Cause not located. **Open → `host_link`.**
- **The synthetic UDP pathology** — PAUSED (`M1`), never seen on the
  post-`B2` topology. **Paused.**
- **`host_link`** — the per-session link-type field; its first fact is
  `T3`'s. **Open, roadmap.**
- **Thermal thresholds** — proposed from `T2`/`T3` (onn cpu-thermal
  ≥ ~67.5 °C marks the warm state), none enforced; the user's call.

## 2026-09-22 open items after the baseline-stream-health chain

One line each; the record named is authoritative.

- **`D-BASE-R3b` — nftables loss injection, PARTLY RUN 2026-09-22.** The
  user drove `r3b_run.sh` by hand (the session classifier still refuses every
  `nft` write). **N3, N15 and N150 all PASS**, so `GIVE_UP_MS` and the
  `.state.recovery` save are now exercised under controlled loss, and N15
  reached the case no substitute fault could — an encoder restart that
  **succeeded while the fault was still dropping every packet**. **Narrowed
  by `R3d` (2026-09-22, hand runs): N15b PASS, E30 PASS (`END_MS`
  validated); N05 NOT RUN** — its directory is empty, the companion was not
  running. Records:
  `docs/memory/evidence/D_BASE_R3B_NFTABLES_LINK_DROP_2026-09-22.md`,
  `docs/memory/evidence/D_BASE_R3D_HAND_RUNS_2026-09-22.md`.
  **Closed 2026-09-23**: N05 PASS (0.556 s hole, no pause, max gap
  625 ms) — `R3` + `R3a` RUNTIME VALIDATED for real loss. **Status:
  closed.**

- **A recovery restart hides the outage from `lost_packets`.** `D-BASE-R3b`
  measured it: a 3 s outage with **no** restart counted **2 348** lost
  packets; 15 s and 150 s outages that **did** restart counted **22** and
  **40**, because the new ffmpeg brings a new SSRC and the client books the
  return as an `ssrc_change` (`jump_packets: 0`), not as loss. Every
  loss-per-minute figure in the `D-BASE` column therefore under-counts
  outages that triggered a restart; **`max_output_gap_ms` is the honest
  column for them.** **Status: open — the loss column needs this caveat
  applied.**

- **`R3b-D1` — a stream-stop leaves the game session live, and the launcher
  then cannot launch.** `native-stream-stop` pauses the game and keeps the
  session by design, so after the N150 run RetroArch stayed alive and paused.
  Launching the same title from the launcher resolved to `recovery-resume`,
  which loaded the state into the running process and reported **"Loaded"**
  while **no window opened**; no `POST /plugins/games/launch` was ever issued.
  Record: `docs/memory/evidence/R3B_POST_RUN_SESSION_REUSE_2026-09-22.md`.
  **Closed 2026-09-23 by `D-BASE-R3c2`** (`docs/memory/evidence/D_BASE_R3C2_RECOVERY_FLOW_2026-09-23.md`): a live session's tile is
  **Resume** (same pid, no load); the recovery prompt appears only with no
  live session, and resume-from-recovery launches fresh. **Status:
  closed.**

- **`R3b-D2` — after a recovery-state load the picture cycles through about
  four frames.** The stream itself was clean (`lost_packets 0`,
  `sequence_resyncs 0`, 59.85 fps); the **source** looped. Measured by IDR-size
  dispersion: spread **3 686 B** against **52 923-74 242 B** for live gameplay
  and **0 B** for a frozen window — so neither a freeze nor gameplay. Starts
  within one second of the core being unpaused. Cause not resolved: either the
  load-while-paused ordering or Beetle PSX HW's state restore under GL
  hardware rendering. Needs a run to separate. **Narrowed 2026-09-22
  (`D-BASE-R3c` Part 1, `evidence/D_BASE_R3C_RECOVERY_SEMANTICS_2026-09-22.md`):**
  the ordering, not the renderer. The N150 save (taken **mid-FMV**) loops
  whenever it is loaded into a **paused** core — a fresh core too, 3 s or
  20 s after boot (2 distinct frames per second over 30 s); loaded into a
  **running** core it plays; a **gameplay** state loaded paused plays at
  60 fps. **Closed 2026-09-23 by `D-BASE-R3c2`** (the user's option A —
  load into a fresh, running core): the N150 save now plays (607 distinct
  frames in 30 s; 61/61 distinct IDR sizes over 60 s through the client),
  and a gameplay save plays at 60 fps (1,630 distinct). `docs/memory/evidence/D_BASE_R3C2_RECOVERY_FLOW_2026-09-23.md`.
  **Status: closed.**

- **The `.state.recovery` file survives being consumed.**
  `load_recovery_state` stages it as slot 0 and does not remove it, so the
  recovery prompt reappears on the next launch of that title. The Tekken 3
  pair is being kept deliberately as the evidence for `R3b-D1`/`R3b-D2`.
  **Closed 2026-09-23 by `D-BASE-R3c2`**: a successful resume, a copy
  to a slot and a discard each delete the file, its `.png` and the index
  (checks 2-4). The N150 copy stays under
  `docs/memory/evidence/d_base_r3c_2026-09-22/recovery_copy/`. **Status:
  closed.**

- **`END_MS` (30 minutes) has never been exercised.** **Closed
  2026-09-22** by `R3d` E30: `PAUSED_SAVED` → `ENDED` in 1,801.4 s, clean
  RetroArch shutdown. **Status: closed.**

- **`audio.prolonged_starvation_events` is characterized, not a fault.**
  `D-BASE-P7` (2026-09-22) established it counts **one hole in the audio
  arrival stream longer than ~15 ms**, episodes not polls, and measures
  **jitter, not loss** (rho +0.684 against the arrival gap, +0.020 against
  audio loss; the packet deficit averages +0.54 of ~400, so nothing is
  missing, it is late). 32/min accompanied **4 actual underruns in 20
  minutes**. **Status: not a defect.** `P8` (2026-09-22) cleared the
  heartbeat and the adb socket sampler as causes; the hole is the path's
  (AP scheduling the remaining candidate, unmeasured). The only client lever is a deeper cushion at about
  **+45 ms of audio latency**, which has not been spent. Record:
  `D_BASE_P7_STARVATION_COUNTER_2026-09-22.md`.

- **Thermal thresholds: deferred.** `D-BASE-T1` measured both ends — the
  host's hottest sensor rises 54 -> 60 °C over ten minutes and plateaus
  (`S3` confirms over three hours). **No threshold, no throttle response
  and no action on a thermal reading exists**, and none is authorized.
  **Status: deferred**, reopen with a sustained-load complaint.

- **`host_link` is specified but not implemented.** The session record has
  no field saying which link the host was on. **Status: open** — see the
  entry above at "implement the `host_link` field".

- **The onn reports no radio or thermal detail, and that is the device,
  not a gap in the search.** `D-BASE-P4`: **no retry, failure, airtime or
  channel-occupancy counter at all**. `D-BASE-T1`: **thermal status only**,
  no zones and no headroom, reading 0 (NONE) throughout. Every such field
  is recorded as an **absence, never a zero**. **Status: closed on this
  hardware**; reopen with a different device.

- **The Opal's SSH host key is RSA-only (Dropbear).** Noted in
  `docs/memory/TOOLS.md`. It constrains which client key types work
  against the router and is a **note, not an action item** — the Opal is
  read-only from this project and nothing is installed on it.

- **The Linux host has no SSH server and no autologin** (`H2-PREP`,
  2026-09-22). `openssh-server` is not installed and every `autologin-*`
  line in LightDM's config is commented out, so a reboot stops at the
  greeter with no X session and therefore no capture. Nothing starts the
  companion at boot and `Linger=no`. **Status: blocking the headless
  cutover (`H2`)**; both are user-side root writes. Record:
  `H2_PREP_HOST_DISPLAY_INVENTORY_2026-09-22.md`.

- **Adding a heartbeat field takes two edits.**
  `companion/plugins/games.py`'s `native-stream-heartbeat` handler carries
  an **explicit key whitelist** and drops unlisted keys **silently**, with
  no warning and an otherwise healthy heartbeat. `D-BASE-P7`'s first
  session recorded no audio fields at all because of it and had to be
  re-run. **Status: a documented trap, not a defect to fix** — the
  whitelist is deliberate.

## Runtime coverage gaps: NES and Genesis

NES and Genesis are configured/supported, and earlier user testing indicated
normal behavior, but the final A9 evidence did not have local fixtures for those
families.

Current durable status is therefore:

- NES — **not runtime validated**;
- Genesis — **not runtime validated**.

Do not infer validation from configuration or from another emulator family.
Upgrade status only after a normal launch/input/lifecycle regression with a real
fixture.

## Security/privacy debt

The isolated prototype still has security surfaces that require a dedicated
hardening phase:

- Android cleartext networking;
- exported diagnostic/probe activities;
- companion network listening without mature authentication;
- normal service logging that may contain operational requester information.

These should be handled together with a threat model, authentication,
encryption, authorization and privacy review. Do not mix ad-hoc security changes
into unrelated C1 streaming work.

## Windows/Linux portability debt

The current native path intentionally uses Windows-specific components,
including WGC, NVENC/FFmpeg integration, process-loopback audio and ViGEm.

Phase D owns Linux functional parity. Phase E owns representative Linux
resource/transport characterization. The current Windows implementation remains
the validated behavior reference until those phases execute.

## Maintainability / test debt

Large central files remain:

- Android `MainActivity.kt`;
- companion `games/emulator_manager.py`;
- companion `plugins/games.py`.

Minimal conventional CI also remains. Existing deterministic probes and runtime
evidence are strong, but they are not a substitute for future automated
multi-platform coverage.

Refactor only with a dedicated objective and explicit regression boundary.

<!-- PRIVYHUB_CLIENT_BANNER_RECONCILE:KNOWN_ISSUES:BEGIN -->
## 2026-09-20 launcher banner does not reconcile when the companion is unreachable

`MainActivity.refreshGameSessionBanner()` clears the "NOW PLAYING" banner only
on a successful `/plugins/games/status` answer with `active: false`; on any
exception it logs and leaves the banner as it was. If the game is ended
host-side and the companion then goes away before the launcher resumes, the
onn keeps showing a paused game that no longer exists until the app is
relaunched or the companion comes back. Seen after the first autonomous
session on 2026-09-20. Status: **open, client UX, low priority** — the
operational rule (end the game via the client, stop the companion last) is
in `docs/memory/TOOLS.md`; a client fix would treat companion-unreachable as
"no active session" after a bounded retry, or poll status periodically while
the banner is visible.
<!-- PRIVYHUB_CLIENT_BANNER_RECONCILE:KNOWN_ISSUES:END -->

<!-- PRIVYHUB_LINK_DROP_RESILIENCE:KNOWN_ISSUES:BEGIN -->
## 2026-09-20 link-drop resilience — `D-BASE-R3` + `D-BASE-R3a`

**Status: built, installed, RUNTIME VALIDATED FOR THE SUBSTITUTE FAULT, and
as of 2026-09-22 exercised against real on-the-wire loss by `D-BASE-R3b` —
N3, N15 and N150 all PASS, but N05, N15b and E30 were not run, so the set the
handoff requires is incomplete and this is NOT yet RUNTIME VALIDATED for real
loss.** `D-BASE-R3b` record:
`docs/memory/evidence/D_BASE_R3B_NFTABLES_LINK_DROP_2026-09-22.md`; two
post-run defects in
`docs/memory/evidence/R3B_POST_RUN_SESSION_REUSE_2026-09-22.md`.
Records: `docs/memory/evidence/D_BASE_R3_LINK_DROP_RECOVERY_2026-09-20.md`
and `docs/memory/evidence/D_BASE_R3A_RESTART_FALLBACK_2026-09-20.md`.
Patches: `docs/memory/patches/D-BASE-R3_LINK_DROP_SELF_RECOVERY.md`,
`docs/memory/patches/D-BASE-R3A_RESTART_FALLBACK_AND_TRIGGER_FRESHNESS.md`.
Design and constants:
`docs/memory/investigations/LINK_DROP_RECOVERY_DESIGN.md`.

The behaviour the user specified is in place: the host pauses the game on
desync, keeps restarting the encoder with backoff, resumes only after the
client passes the stabilization gate again, and after `GIVE_UP_MS` saves the
game to its own file and stays paused with the launcher saying so. Observed
constants: pause 1.3-1.7 s after the fault; give-up at 120.243 s against
120,000; backoff 5 / 10 / 20 / 30 / 30 s; recovery save
`<stem>.state.recovery`, never a slot.

**Both `D-BASE-R3` defects are FIXED by `D-BASE-R3a`** (2026-09-20,
`docs/memory/evidence/D_BASE_R3A_RESTART_FALLBACK_2026-09-20.md`,
`docs/memory/patches/D-BASE-R3A_RESTART_FALLBACK_AND_TRIGGER_FRESHNESS.md`):

- ~~A failed encoder restart is terminal~~ **fixed.** When the session has
  no encoder the recovery now calls the same `NativeStreamManager.start()`
  `native-stream-start` uses instead of re-entering the `C3.L1` cycle, and
  logs `method: "full_start"`. Confirmed on two runs that the pre-fix build
  left stuck in `PAUSED_RECOVERING`.
- ~~The restart decision reads a heartbeat up to 2 s stale~~ **fixed.** It
  now needs the two newest heartbeats both at or above `DESYNC_MS` with the
  newer not lower, and the newer received at or after the restart became
  eligible; each line logs `age_pair_ms`. A 3 s outage records `restarts`
  **0** where the pre-fix build restarted every time.

**What is still open:**

- **The nftables runs are owed.** Every run so far used a substitute
  (SIGSTOP on the managed encoder) because this host has no
  non-interactive root (`sudo -n nft …` → "a password is required"). Loss,
  sequence jumps and FEC during an outage are therefore untested, and so is
  a `C3.L1` restart whose replacement encoder is alive but unheard. A
  passwordless `sudo nft` rule, or an equivalent, is the unblock.
- **The host-side controller-silence trigger is unexercised.** Every run was
  triggered by the client's own notice, because no host-side fault
  interrupts the client->host controller channel. Testing it needs the
  client stopped, not the link.
- **`END_MS` (30 minutes) was never exercised.**
- **Two of the plan's pass criteria are not reachable as written**, and
  `D-BASE-R3a` measured why: "resume within 2.5 s" is below the gate's
  baseline-plus-three-ticks 2.0 s floor plus encoder resume time, and
  "within one backoff interval" on a 15 s outage is dominated by
  `_kill_managed_process` waiting 5 s on a `SIGTERM` the *substitute*
  injector's stopped encoder cannot act on.

The original statement of the requirement, and the freeze that prompted it,
are preserved below.

---

> 2026-11-03: `## 2026-09-20 link-drop resilience — stated requirement, not yet owned` moved verbatim to `docs/memory/archive/docs/KNOWN_ISSUES_CLOSED_2026-11-02.md` (now owned by recovery v2 / `PRIVYHUB_LINK_RECOVERY`). The marker below closes this pair.

<!-- PRIVYHUB_LINK_DROP_RESILIENCE:KNOWN_ISSUES:END -->

<!-- PRIVYHUB_TERMINAL_STALL_UNRECORDED:KNOWN_ISSUES:BEGIN -->
## 2026-09-20 a terminal stall leaves no evidence in the session report

`max_output_gap_ms` is updated when the *next* frame leaves the decoder, so
a stall that never ends is never recorded, and an app killed during it posts
no report at all. The freeze above therefore has no row anywhere. Fix
direction: a "last output age" the companion polls (or the client posts
periodically), so a frozen session leaves a timestamped trace and the
companion can act on it; this is also the trigger the link-drop watchdog
above needs. Status: open, diagnostic instrumentation, low cost.
<!-- PRIVYHUB_TERMINAL_STALL_UNRECORDED:KNOWN_ISSUES:END -->

## 2026-10-09 the onn ↔ host link at its worst recorded (E3-A3) — OPEN, a LINK item

- **Seen:** E3-A3's six suite windows (00:38-03:01Z), the worst link of
  E3.
  - Plain PS1-STREAM: loss 201-2,938 per min, rendered down to 52.6 fps,
    resyncs up to 189.
  - CONC: 932-1,952 per min.
  - The gap log: 364 client→host silences > 250 ms, 27 over 1 s.
- **Still lossy that morning** (E3-A3B, 04:55-05:40Z): PS1 381, CONC
  1,130 per min.
- **For comparison:** E2's PS1-STREAM ran at 32.3 per min, E3-R2's at
  40-59.
- **Not a host change:** the code and the adopted state were E3-R2's.
  The cause between the ends (the air, the onn) is not located; see
  `host_link` / the warm-state loss (`T3`).
- **Effect:** the client's own output-stall pauses rise with it. Any
  performance comparison across these nights carries the link's drift;
  use same-night controls.
- **Still lossy on 10-10** (`QUEUE_2026-10-10B`, 07:12-14:04Z):
  - every stream run lost 39-863 per min;
  - E4-S4B's clean-link gate (loss < 10) failed all four of its
    controls, at 426, 66, 652 and 109 per min, 30 min apart;
  - host-side, every run was clean (RetroArch 59.999, host CPU in band).
  - Records: `docs/memory/evidence/E4_S4B_GRAB_DEFERRAL_CLEAN_LINK_2026-10-10.md`.
  - A link-gated bar has now waited on this item twice: E4-S4 and E4-S4B.
- **The planned watch never ran.** E4-S4C, a link watch planned to
  start 2026-10-10, never started: the 10-10 Code session stalled after
  its first job, and nobody saw it for five days.
- **Still lossy on 10-15.** E4-S5D's runs (21:01-21:36Z):
  - SNES 1,006 lost/min, PS1 3,349;
  - rendered 57.7 / 53.3;
  - host-side clean.
- **The watch, detached (E4-S4D), launched 2026-10-15 21:41:41Z:**
  - it runs in the `systemd --user` transient unit
    `privyhub-link-watch`, not inside a Code session;
  - one 5-min PS1 probe every 45 min until `2026-10-20T04:00:00Z`;
  - grab deferral runs on the first clean window.
- **Reading the watch:**
  - its status is `cat ~/privyhub_link_watch/status.txt`: one line,
    rewritten after every probe and run, with a 5-min heartbeat;
  - beside it are `history.csv` (one row per probe) and `watch.log`;
  - to stop it: `touch ~/privyhub_link_watch/STOP`.
  - Record: `docs/memory/evidence/E4_S4D_LINK_WATCH_LAUNCH_2026-10-15.md`.
- **PARKED 2026-10-16** (the user: remote first). The watch was stopped
  after six probes, 10-15 17:41-21:26 US Eastern
  (`docs/memory/evidence/E4_S4C_LINK_WATCH_2026-10-16.md`).
  - None was clean: 102-4,299 loss/min. Grab deferral stays INCONCLUSIVE
    (link).
  - The host side was clean throughout.
- **What the watch saw, with no cause claimed:**
  - Loss rose and fell with the AP's retry % (ρ +0.77) and the client's
    pauses.
  - Air utilisation (8-14 %), the channel (36 / 80 MHz) and the client's
    own RSSI did not move.
  - The two ends disagree. The client hears the AP at −68/−69 dBm; the AP
    hears the client at −78 to −80 dBm. The AP's tx rate to the client
    read 6.5 Mb/s in every probe, against the client's reported 117-195
    Mb/s link.
  - Ping loss was 0.14 % idle and 1.66 % while a stream ran.
- **The one hand option** the user has: a wired (USB Ethernet) adapter on
  the client. That takes the onn's radio out of the path.
  - Nothing else is queued for the LAN loss row.

