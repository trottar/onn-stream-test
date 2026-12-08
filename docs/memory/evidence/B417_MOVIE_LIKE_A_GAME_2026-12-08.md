1. B417 (`movie_move` + MOVIE_MOVE): the two `no_game` presses (06:32:24.7, 06:32:36.9) came from a device whose own movie was playing. On such a device, STOP opened the game's End Game dialog, whose button is the game's Switch here. It did this because the device still held the game as running: a device playing a movie stops reading the game's state, and the game had ended 18 and 30 s before. Now STOP stops a playing movie in one press. Each thing playing elsewhere has its own row, "Playing on <name> · SWITCH HERE", which acts on the thing it names. A wrong press gets told what is playing and where. A give-back uses the game's words.
2. The queue's "no `movie_move` row" is true up to 06:33:59. After it, two Move to presses worked: tablet → TV, first picture 5.8 s; TV → tablet, 2.4 s.
3. B418: the hub's status now carries `cast.playing`, one entry per thing playing (kind, class, name). While a movie plays, the device's poll keeps running, so it still sees the others. Pulling the movie leaves the game alone, and pulling the game leaves the movie alone; both are tested.
4. B419 (`movie_move`): the rows sit under the top row, full width, and wrap, so a name is never cut. Each row is one focus stop. On the TV the label over the small picture is not drawn.
5. B420 (new `debug.privyhub.pad_keeps_surface`): the 12-08 loss was not a pad re-creating the screen. The screen stayed the same instance while something took its window for 9.1 s. Afterwards the decoder did settle: one rebuild, and a key frame 180 ms after the picture came back. The 2,005 lost packets and 172 stalls are the hold's own bookkeeping. The pad path that did take the screen (a re-creation) is closed. **What took the window is not found.**
6. B421 (the existing properties): the health beat, the game's report and the movie's report now say the connection one way, through one function. The TV box would read "tailscale_app, fallback, lan_answered_through_vpn". **Its own connection is still never started while the Tailscale app is up and the hub answers. That is the opposite of the 12-06 rule. Changing it is your decision; it was not changed. `conn_fallback`'s default on the TV class was not changed either.**
7. B422 (read only): the first switch's extra 3.3-3.6 s was inside the TV box's app on its first stream. The TV's movies are slow every time: it reads about 8 MB at 13-16 Mbit/s over the Tailscale app's path. Nothing was removable without a new line.
8. Tests: new hub 21 and JVM 16 + 7 + 7, three forced runs each, green; the whole JVM suite 787, 0 failures; the 58 old hub suites that load `movie_move.py` or `games.py`, all OK; hub mutations 9 of 9 caught.
9. Nothing was shown on a device. No device was touched and no APK was built.
10. Nothing adopted, installed or committed. The live hub is untouched: 36 lines, the same process, 0 restarts. The emulator was not started.

---
memory_schema: 1
as_of: 2026-12-08
status: EVIDENCE — queue DI (B417-B422), session B, read line 06:39:10Z (12-08). Built and tested on the hub's tests and in JVM tests only. Nothing adopted, installed or committed; no device APK built; the emulator not started; no adb; no sudo; the live hub unchanged (36 lines with move-on.conf, the same process, no restart, no unit touched).
---

# B417-B422 — from the first sitting: a movie moves like a game

On the committed tree, HEAD `56a84f28` ("Moving on for a sitting: …"); `git status --short` empty at the start.
Read line 06:39:10Z; limit 120 minutes, to 08:39:10Z, clear of 16:30-16:45Z.
- **The companion's lines:** 36, read from its running process. The nine of `move-on.conf` are among them. That
  drop-in was not touched.
- **Units:**
  - the companion, diag, the session-review timer and the user's link watch;
  - the self-heal timer (system, dry run) as expected.
  - Nothing was restarted.
- **Nobody playing:** no active source and no runner at the start or the end.
- **The other chat's commits since `ac6df7cd`:** read; none undone.
- **The work was split:**
  - this session did B417-B419, the checks, the suites, the mutations and the paperwork;
  - one helper did B420, and one did B421-B422, each on its own files. Their sections below are checked against
    their diffs.
## B417 — a movie moves exactly like a game (app and hub; under `debug.privyhub.movie_move` and `PRIVYHUB_MOVIE_MOVE`)

**What the rows showed.**
- The queue's "no `movie_move` row at all in the sitting" holds to 06:33:59Z, but not after it. Two moves were done in
  the sitting's last minute, both with the movie's own Move to button beside STOP:
  - tablet → TV: started 06:33:59.2, picked up in 287 ms, first picture 5,758 ms;
  - TV → tablet: started 06:34:08.9, picked up in 450 ms, first picture 2,412 ms.
- The two `no_game` presses came from a device **while its own movie was playing**. Each device was still making its
  10-second `movie-targets` calls, and those run only while a movie plays there.
  - The tablet's press at 06:32:24.7 was followed by its own `POST /stop` at 06:32:28.9, 4.2 s later.
  - The TV's press at 06:32:36.9 came during its movie, which played on until 06:33:14.
  - Neither press came from a menu's movie line. A movie line's press goes to `movie-switch`, and there was none
    in the sitting.

**What the code showed: the cause.** STOP on a playing movie opened the game's End Game dialog. Its button is the
game's Switch here.
- `stopButton`'s handler, `MainActivity.kt` ~683, opens `showGameEndDialog()` whenever `gameSessionActive` is true.
  Only otherwise does it stop the movie, B403's one press. On another device's game, that dialog offers only
  "Switch here", which calls `cast-switch`.
- `gameSessionActive` was stale. A device stops its menu listener while a video plays
  (`castMenu.onPlaying(true)`, B340). From then on, no owner read clears the game's banner.
  - The game ended at 06:32:06. The tablet had started its movie at 06:32:02, and the TV at 06:29:38, both while
    the game was still running.
  - So both still held "a game is running on the phone", 18 s and 30 s after it ended.
- The hub answered `no_game`. The app's refusal handling then read the status again. That cleared the stale game,
  which is why the tablet's next STOP, 4 s later, stopped its movie.
- The same stale state made a tap on the playing movie's title (`nowPlayingTitle`) the game's Switch here.

So the line was "a line left over from the game", reached through STOP. It was neither one line for both things nor
a movie's line with the game's action.

**Built (one change: a press reaches the thing it names, in the game's words and place).**
- App, all under `debug.privyhub.movie_move` (B394's property; `0` = the app before queue DI):
  - **STOP with a movie playing here stops the movie, one press,** whatever the game's state. This is
    `PlayingLines.stopStopsMovie`.
  - **The playing movie's title is never the game's Switch here** (`titleTapIsGames`).
  - **Each thing playing on another device has its own row**, "Playing on <name> · SWITCH HERE", in the same words
    for a game and a movie (`PlayingLines.words`).
    - Each press acts on what its row names: a game's row calls the game's own tap (`castTapBar`, i.e.
      `cast-switch`); a movie's row calls `movie-switch` with `holder=<the hub's id for that device>`.
    - Before, a movie's line was the one-line status text, and Switch here pulled the newest movie whichever line
      was pressed.
  - **A line never outlives its game by more than one read.** The listener keeps polling while a movie plays here
    (B418). The rows are drawn again when the game's banner is drawn or cleared (`clearGameSessionBanner` /
    `showGameSessionBanner`) and at each poll.
- Hub, all under `PRIVYHUB_MOVIE_MOVE` (absent: not imported, nothing below runs):
  - each line in `movies` carries the holder's `id`;
  - `movie-switch` takes `holder` and pulls that movie. A holder whose movie ended is refused `gone`: "That movie
    isn't playing on <name> any more." With no holder (an older build), the newest is pulled, as before.
  - **A game's Switch here with no game running while a movie plays** keeps the code `no_game`, so the app handles
    it as before, but the text now says what is playing and where. For example: "There's no game running. A movie is
    playing on <name>. To bring the movie here, press its line, Playing on <name>." With the movie only here: "…
    The movie is playing here; STOP stops it." With no movie anywhere, the game's words stand.
  - **The give-back in the game's words with "movie" for "game"**: "<name> didn't start it. The movie is paused
    here." RESUME is still the notice's button, at the place; a Play on: "<name> didn't start it."

**The game's controls and the movie's twin** (code; place on screen; reached by):
| Control | Game | Movie |
|---|---|---|
| Switch here | its row under the top row (new, `playingLinesRedraw`), and as before the label over the paused picture (`Cast.barDrawn`, the now-playing bar; on the TV the row only, see B419); tap / arrows + OK | its row under the top row (new; was the one-line status text); tap / arrows + OK |
| Move to | END → the dialog's third button "Move to TV / <name> / …" (`Cast.moveToLabel`) | the "Move to <name>" button beside STOP in the top row (`movieMoveButtonView`, B403); tap / arrows right of STOP |
| Play on | the game's page (its tile's dialog): "Play on TV / <name>" (`Cast.playOnLabel`) | long-press a movie's tile → "Play on <name>" list (`movieMovePlayOn`) |
| STOP / END | END: the End dialog (Move to in it) | STOP: one press, always (now also with a game elsewhere) |
- **Kept: the movie's Move to button beside STOP.** The game's own way (Move to inside END's dialog) would make STOP
  ask a question. The queue says STOP stays one press, and B403 (the user's earlier word) took exactly that question
  out.
- **Kept: the long-press Play on.** A movie has no page of its own (a tile's press starts it at once, see
  MOVE_ON line 5b), so the game's way, a Play on on the item's page, does not exist for a movie.
- **Not the same yet:** the words of a one-TV Move to. The game says "Move to TV"; the movie says "Move to <the TV's
  name>", because the movie's target list carries no class. Noted, not changed.

**In flight, the game's way.**
- The first device of a Switch here is told at its next menu poll (about 1 s), since the listener now runs while a
  movie plays. Its next beat (≤ 2 s) tells it too, as before. It closes by itself with "Moved to <name>".
- The second device begins one second before the place (B409, unchanged).
- STOP is one press.

**Not shown.**
- Any device's screen, focus or press. Only the rules are tested.
- Whether the user, in the sitting, pressed STOP and then the dialog's Switch here, or the title. The access rows fit
  STOP, then the dialog's button, then (on the tablet) a second STOP. The app's own log was not read: no adb.
- A Switch here pressed for a movie while another movie plays here replaces this device's movie. The old one's beat
  ends, but this is not tested on a device.

## B418 — a game and a movie at once (app and hub; under `debug.privyhub.movie_move` and `PRIVYHUB_MOVIE_MOVE`)

**What showed.**
- The conflicts the user saw were B417's cause. STOP on a movie was taken by the game's End dialog, and the game's
  state went stale on a device playing a movie.
- Besides that:
  - a device playing a movie saw no other thing's line, because its listener stops;
  - Switch here on a movie pulled the newest movie whichever was meant;
  - the hub's status named the game's owner only (`cast.owner_name`), never a movie.
- The hub's own moves never touched each other: a movie never takes the game's owner (read only), and the switch
  never reads `plays`. That is now tested both ways.

**Built.**
- Hub: `cast.playing` in the games status is a list. It has one entry for the game (the broker's owner) and one for
  each movie. Each entry carries `kind`, `id`, `class`, `name`, `here` (the caller's own) and, for a movie, `playing`.
  Each has its own key, so none overwrites another.
- App:
  - while a movie plays here, the listener keeps running (`PlayingLines.listenerTreatsAsPlaying`). Its poll still
    says `menu=0`, so the hub never sends it a game's pickup;
  - the rows show the game's line and every other movie's line, also on a device playing a movie;
  - each row's SWITCH HERE acts on its own thing.

**Tests (hub, `tests/b417_di`, 21):**
- the status with a game and a movie, and with a game and two movies;
- the game owner still sees the movie's line;
- pulling the movie leaves the game's owner, and the emulator untouched (no stop, pause, save or launch);
- pulling the game sends the movie's holder nothing and keeps its line;
- a movie is never sent to the game's holder;
- each press's request by its holder;
- the newest without a holder;
- the line gone at the next poll after an ended beat, and after the fresh time when silent;
- the wrong press's words, three ways;
- the give-back words;
- the "moved" notice at the next poll;
- with the line absent, no key and the game's words.

App (`B417B419PlayingLinesTest`, 16): the rows, the presses, STOP, the title, the listener, the leftover line, and
the property off.

**Not shown.**
- Three things playing at once on the three real devices.
- A movie's line on the device that holds the game's paused bar.

## B419 — the TV's top is not crammed (app; under `debug.privyhub.movie_move`, the property that draws the lines)

**What showed.**
- On the TV, the game's "Playing on <name>" / SWITCH HERE is a 15-sp label over the paused picture, inside the
  now-playing bar's 184×104-dp picture box, right under the top row. The user saw it as crammed, as "switch to
  phone at top".
- A movie's line was the one-line status text, ellipsized at the end. With two movies, only the first line ever
  showed, because the two lines were joined by a line break in a single-line text.

**Built.**
- A rows host (a vertical LinearLayout), made in code the first time a line is drawn, right under the top row.
- Each row:
  - full width;
  - 16 sp, wrapping, never single-line, so a name is never cut;
  - the menu's own button look (`mode_button_background`);
  - one focus stop, reachable with the arrows; a tap on touch.
- Two lines, two rows; hidden in full screen.
- On the TV class, the label over the small picture is not drawn when the game's row is there
  (`gameLabelOverPicture`). On a handheld that label stays as before.

**The handheld.** It gets the rows too, because B417 asks for the game's and the movie's lines in one place. The test
at a phone's upright width shows the old bar's cut: two movies in a one-line text, only the first shown. The paused
bar's layout (B73 / G6-PHONE2) is untouched.

**Test.**
- `the_tv_at_1080p_and_720p_a_long_name_is_never_cut`: the TV class's 960 dp at both sizes, plus 640 dp. A 45-character
  name fits in at most two lines, and the row wraps, so nothing is ellipsized.
- Two lines, two rows, one focus stop each.
- The label on the TV versus the handheld.

**Not shown.** How the rows look on the TV and on each device: their height, the focus ring and the order of focus
with the top row. Only the TV can show these.

## B420 — a switched game does not lose its picture to a pad (app; new `debug.privyhub.pad_keeps_surface`, on unless `0`)

### 1. What the rows and the code showed

The hub's rows (logs/games/native_stream_recovery.log, 06:29 Z):
- 06:29:16.4: the game resumes on the handheld (a phone, the portrait handheld screen) after the switch from the TV.
- 06:29:20.0: the hub sees 425 ms of silence and pauses the game. It resumes at 25.6 while the screen is still gone (via stall_quiet).
- 06:29:28.8: a client_stall of 9,094 ms. The game is paused, then resumed at 29.0 (client ready).
- 06:29:31.4: the phone's `surface_lost` row:
  - reason `input_device`, outcome `held`, away 9,095 ms
  - paused_before_ms -1 (no onPause), focus_lost_before_ms 774, top_lost_before_ms 848
  - keys [] (no key pressed in the 2 s before), devices ["changed:remote:756"]: a keyboard/d-pad-class device changed 756 ms before the loss
  - first_frame_ms 158

So: the phone's stream screen lost its top place and its focus. About 20 ms later a keyboard-class input device changed. 0.76 s later Android took its surface for 9.1 s. It was never paused. It is the same activity instance: the hold ended `held`, not `ended_in_hold`, and there is one report.

The session's report (decoder_sessions/native_decoder_20261208_062955_592.json):
- lost_packets 2,005: 2,000 of them are ONE sequence resync at 14.0 s into the session (the moment the surface came back).
- stalls 172: `stall_signal_stalls_sent` 172 is the held age, which B32 sends through the hold on purpose.
- surface_hold: losses 1, held 1, decoders_built 2 (one rebuild).
- After the return, the picture came back at a key frame: resync_to_idr 180 ms, waiting_for_idr false.
- Clean afterwards: max output gap 49 ms, no slow events, loss guard 0.

The decoder did settle once the surface was back. The bad numbers are the 9-s absence itself.

The code:
- AndroidManifest.xml (stream activities, lines 62-74 now): before this change, neither NativeStreamActivity nor HandheldStreamActivity declared `configChanges`. A pad arriving, leaving or re-pairing changes `keyboard` / `keyboardHidden` / `navigation`. Android then destroys and re-creates the stream activity: the surface and decoder go, and the restart guard hands the session to the next instance (NativeStreamActivity.kt:1774 `handOver(isChangingConfigurations, …)`), which is a fresh start in mid-play.
- This is the one path in the app where a pad takes the surface. The one_rebuild rule (B385, buildHeldDecoder at NativeStreamActivity.kt:5464) does not cover it: a re-creation is a new instance and a new start.
- The B32 hold (SurfaceHold.kt:186 gives the `input_device` reason; beginSurfaceHold :5326, endSurfaceHold :5356) already does what the item asks for any other loss. The decoder is closed with its surface. One decoder is built on the surface that comes back, from the key frame kept while away (B307) or at the hub's next parameter sets (key frame). This is confirmed by the row (decoders_built 2, IDR 180 ms after the resync).
- Plainly: the 12-08 row itself was NOT a re-creation (no pause, same instance). Android took the window while the activity stayed resumed. The trigger seen by the app was a keyboard-class device change together with losing the top. What took the window cannot be read from the rows (see 5).

### 2. What was built, behind what

New property `debug.privyhub.pad_keeps_surface`, ON unless its value is "0".
- The manifest declares `android:configChanges="keyboard|keyboardHidden|navigation"` on the two stream activities, so a pad's change no longer re-creates the game screen. Android calls `onConfigurationChanged` instead.
- NativeStreamActivity (and so HandheldStreamActivity) compares the change with the last configuration and asks the rule in streaming/PadKeepsSurface.kt:
  - a pad's change, property on → keep everything (no rebuild; one log line);
  - property "0" → `recreate()`, the same relaunch Android did itself before;
  - any other delivered change → nothing (as before).
- A manifest attribute cannot be behind a runtime property. This `recreate()` is how "0" stays the app as before.
- Surface loss for any other reason: unchanged (B32 / B307 / B385 already give one rebuild at a key frame).

### 3. Files added or changed
- added PrivyHub/app/src/main/java/streaming/PadKeepsSurface.kt (the rule)
- changed PrivyHub/app/src/main/java/streaming/NativeStreamActivity.kt (one line in onCreate at :413; onConfigurationChanged at :5597)
- changed PrivyHub/app/src/main/AndroidManifest.xml (configChanges on NativeStreamActivity and HandheldStreamActivity, plus a comment)
- changed PrivyHub/app/src/main/java/streaming/BuildIdentity.kt (the property in DEBUG_PROPERTIES, :59)
- added PrivyHub/app/src/test/java/streaming/B420PadKeepsSurfaceTest.kt

### 4. Tests
- B420PadKeepsSurfaceTest: 7 tests. Three forced runs (`:app:testDebugUnitTest --rerun --tests …`): 7/7, 7/7, 7/7, 0 failures.
  - parse: absent / empty / junk = on, "0" = off
  - the bits equal Android's
  - a pad arriving / leaving / re-pairing → keep, no rebuild, no loss
  - "0" → re-create
  - other changes → nothing
  - a real loss → one rebuild and the real age back at the first frame, with the 12-08 row's fields
  - the manifest and the wiring are present
- B238BuildIdentityTest (the property list): 7/7, once.
- SurfaceHoldTest (the hold the rule leans on): 8/8, once.
- The whole suite was not run.

### 5. What only a device can show
- That a pad turning on, off or re-pairing on the TV box and on the phone during play now leaves the picture. Proof: no `surface_lost` row, no new session or report, one "pad keeps surface: … kept" log line. With the property 0, the old re-creation.
- Which configuration bits a given pad really changes on each device (the log line prints them).
- What took the phone's window on 12-08 (top and focus lost, no pause, keyboard-class device change). It may be a system window or gesture rather than the pad. If it is a system window, this change does not prevent it. The B32 hold still covers it (one rebuild at a key frame), as on 12-08.

### 6. What the device build must contain
- PadKeepsSurface.kt
- the manifest's `configChanges="keyboard|keyboardHidden|navigation"` on both stream activities
- NativeStreamActivity's onConfigurationChanged plus the padConfig line in onCreate
- the property in BuildIdentity.DEBUG_PROPERTIES

The property stays unset (on) for the sitting. `setprop debug.privyhub.pad_keeps_surface 0` gives the old behaviour.

## B421 — the TV box's connection, said truly and the same way in all three reports

### (1) What the rows and the code showed
- Rows from the sitting (06:24Z–06:34Z), TV box:
  - Health beats (logs/device_health.jsonl): every beat said `in_use: in_app`, `decided_by: setting`, `fallback: on false, carrying false`. The one change, `not_running`, was at 06:07:03 (the app's start; app_up 607 s at the 06:17 beat). After the sitting there was one more change, `direct`, at 06:38:17: the app's own connection came up then. The rows don't say why.
  - Game reports (decoder_sessions_index.jsonl, 06:26:31, 06:27:05, 06:29:13): `path overlay_system`, `path_why lan_answered_through_vpn`, `overlay_decided_by setting`, `overlay_conn` none. Each report's own `device_health.connection.in_use` said `in_app`, so the same report contradicted itself.
  - Movies (movie_sessions.jsonl, 06:29:38 and 06:33:59): `conn_at_start in_app_not_running`.
  - The handheld class in the same sitting: `overlay_in_app` / `lan_silent` / `direct`. Its own connection did run.
- Why the TV box's own connection was not running. The cause is the path rule, not conn_fallback:
  - `OverlayInApp.choose` (PrivyHub/app/src/main/java/streaming/OverlayInApp.kt:132-142) is run by `OverlayGate.ensure` (same file, ~line 600). It runs at each menu resume (MainActivity.kt:1069) and at each game start (NativeStreamActivity.kt:1085).
  - If the stored host is a local address and the hub's control port answers the 300-ms probe while a system VPN is up, it returns `overlay_system` / `lan_answered_through_vpn`. The gate then calls `OverlayRuntime.setDirect()`, which stops the node.
  - So the own connection is started only when the local probe is silent (`lan_silent`) or with property value 2 (measure).
  - With the setting on, the TV box therefore never starts its own connection while the Tailscale app is up and the hub answers. The calls go the Tailscale app's way (or straight over the home network: the code assumes "through the VPN" whenever a VPN is up; it does not check).
- Does a running system VPN block the in-app connection? No. Mode 2 runs the node with the Tailscale app up (B292), and the node's route skips the VPN (B299, `pickDefaultRoute`). Only the rule above refuses it.
- conn_fallback plays no part. It only moves away from an own connection that is running and in trouble. On the TV class unset = off (`ConnFallback.onFor`, ConnFallback.kt:37).
- Why the three reports disagreed:
  - Health: `DeviceHealth.connInUse` said `in_app` whenever the mode was on. It never looked at whether the node ran.
  - Movie: `connWord()` said `in_app_not_running`, but not what carried the movie.
  - Game: it said the gate's path, which was true, in other words.
- Not built (a behaviour change, for the caller or Cowork to decide): the user's rule says that with the setting on, the own connection is used when it comes up within its time, and the Tailscale app carries only as the fallback. Today's rule does the opposite when the hub answers through a VPN. The change would be in `OverlayInApp.choose`: with mode 1, `vpnUp && lanAnswers` tries `overlay_in_app` first (bounded by the gate's 8 s), and falls back to `overlay_system` with its why.
- conn_fallback default (not changed). Once the TV box does use its own connection, conn_fallback unset on the TV class means it has no Tailscale-app fallback, which goes against the 12-06 rule. B399 kept it off on the TV until a full buffer's pause is shown not to read as trouble. In my view it should be turned on for the TV class once that is shown on a device. Not changed.
- For the trip: on a network the TV box has never seen, the home local address will not answer, so the gate chooses `overlay_in_app` and the own connection starts. One exception: if the Tailscale app on the TV routes the home subnet, the probe answers through it, the gate chooses `overlay_system` again, and the own connection never starts. Only a device can show which happens.

### (2) What I built, and behind what
- One shared function, `ConnWord.of(Facts)`, in the new file streaming/ConnWord.kt. It gives:
  - the word: `in_app` / `tailscale_app` / `home_network` / `none`
  - who decided: `property` / `setting` / `fallback`
  - why: a word of 24 characters or fewer, so the hub's scrub keeps it
  - the own connection's state: `direct` / `relayed` / `no_peer` / `not_running`
- Its rules:
  - Own connection off: `home_network`, or `tailscale_app` if the stored host is an overlay host; decided by `setting`, why `own_off`.
  - B395's fallback carrying: `tailscale_app` / `fallback` / `own_<trouble>`.
  - Own node up: `in_app` / `property` or `setting` / `own_<state>`.
  - Own connection asked for but not running: the gate's last choice decides. `overlay_system` (or an overlay host, or a VPN up) gives `tailscale_app` / `fallback` / the gate's why. A failed own start (`direct`) gives `home_network` / `fallback` / `own_<code>`. Nothing up gives `none` / `setting` / `own_not_started`.
- The TV box in the sitting would now read `tailscale_app` / `fallback` / `lan_answered_through_vpn` in all three reports.
- Used by all three, each under the property that already holds its report:
  - Health beat (debug.privyhub.device_health): `connection.in_use`, `decided_by`, plus new `why` and `own`. This is also the block inside each game and movie report.
  - Game report (debug.privyhub.overlay_in_app / the setting, inside the `overlayChoice` block): new `conn_in_use`, `conn_decided_by`, `conn_why`, taken at the stream's start.
  - Movie report (debug.privyhub.movie_report): `conn_at_start` is now `in_app_<state>` or the word, plus new `conn_decided_by` and `conn_why`. Errors' `conn` uses the same function. With the own connection off, `not_in_app` becomes `home_network` / `tailscale_app`.
- Two small supports:
  - `OverlayGate.lastChoice`, set at each of the gate's three ends.
  - `ConnFallback.Chooser.carryingWhy`.
- No new property. No hub change. The hub's session index (rows_more.py INDEX_KEYS) does not carry the new game keys; the saved report file does. Adding them to the index would be a hub change.

### (3) Files
- Added: PrivyHub/app/src/main/java/streaming/ConnWord.kt
- Added: PrivyHub/app/src/test/java/streaming/B421ConnWordTest.kt
- Changed: PrivyHub/app/src/main/java/streaming/DeviceHealth.kt (removed `Conn` and `connInUse`; nothing else used them)
- Changed: DeviceHealthAndroid.kt, MovieReport.kt, MovieReportAndroid.kt, OverlayInApp.kt, ConnFallback.kt
- Changed: NativeStreamActivity.kt (three small B421 hunks; the B420 helper's hunks in the same file are untouched)

### (4) Tests
- B421ConnWordTest has 7 tests. It covers:
  - setting own with own running
  - setting own, own not running, system VPN up = `fallback` with why (the sitting's case)
  - the fallback carrying, a failed own start
  - setting system / own off
  - nothing up
  - every word a hub token (24 characters or fewer)
  - carryingWhy kept and cleared
  - all three reports wired to the one function
- Runs (all forced with `--rerun`):
  - Run 1, in the real tree, was an earlier 6-test version: 6/6 passed.
  - Runs 2, 3 and 4 were of the final 7-test version: 7/7 each time.
- Runs 2-4 used a copy of PrivyHub/ (~/b417_scratch/tmp/ph_b421) with MainActivity.kt at HEAD. Reason: the other session's MainActivity.kt edit in progress did not compile (`playingLinesAfterBar` unresolved, MainActivity.kt:16025), so the real tree could not build at that moment. My files in the copy are byte-identical to the tree.
- Existing classes covering the changed files, once (run 2), all passed:
  - B243 6, B244 5, B247B249 5, B251B252 13, B261B262 6, B288 28, B301 5, B303 5, B306B309B310 4, B307 11
  - B312 3, B319 8, B321 4, B323 10, B326 4, B329 6, B330 9, B342 12, B383 11, B391B395 20
  - B398B402 4, B399B403B404 14, B409B410B414 7, B420 7, DecoderReportUpload 4, HoldReport 6, LinkNoticeDefaultOn 4
- No hub change, so no hub tests and no mutation check.

### (5) What only a device can show
- The three reports agree on the TV box in a real sitting.
- Whether the home probe answered through the Tailscale app or straight over the home network (the code assumes the VPN).
- On a network the TV box has never seen: whether the probe is silent (own connection starts) or answers through the Tailscale app's subnet route (it never starts).

### (6) What the device build must contain
- ConnWord.kt and the six changed app files above.
- Nothing in it needs a property set. The words show whenever device_health, movie_report or the in-app setting are on, as today.

## B422 — the slow firsts on the TV box (read-only; nothing changed)

### (1) Where each first went
Hub clock from the journal's access rows and native_stream_recovery.log.

- **First switch, handheld to TV box: 5.67 s** (switch_started 06:24:55.818 to cast_done 06:25:01.488):

  | Stage | First switch | Later TV-box switches |
  |---|---|---|
  | Hub pause | 37 ms | — |
  | Hub one call | 8 ms | — |
  | TV's cast-switch answered | 48 ms | 147 / 149 ms |
  | TV's stream start call after the answer | +0.61 s | +0.54 / +1.32 s |
  | Hub keeps the switch (switch_kept) | 786 ms | about the same (539–787) |
  | **TV, start call to native-stream-ready** | **5.02 s** | **1.43 s (06:26:43) / 1.78 s (06:28:42)** |

  - The whole extra (about 3.3–3.6 s) is inside the TV box's app, between its start call and its ready. It was the first game stream in that app process (app up since about 06:07, no earlier stream).
  - Its report (native_decoder_20261208_062631_024.json) against the later TV ones:
    - first clean IDR 1,384 ms against 565 / 551
    - first video output 1,737 ms against 691 / 655
    - audio startup wait 579 ms against 121 / 161
    - heartbeat 1 at +1.29 s with 0 frames (later +0.58 s); 78 frames by +3.48 s
  - So the picture came about 1 s later, and the stability gate's clean ticks came about 2.5 s after the first frame (later switches: about 0.7 s).
  - The hub's part was the same as later switches.
  - The 06:28:42 switch (3.28 s): its extra is the TV's 1.32 s from the switch answer to its start call (others 0.54–0.61 s), on the TV side.
- **The TV's movie at 06:29:38: first picture 7,343 ms** (tablet: 2,762 / 2,806 ms for its first two, then 1.6–1.8 s):
  - Hub start: 397 ms (other starts 15–26 ms). It was the first movie since the hub's start at 06:11:16Z, so the start launches the media server and makes the first checks on the media file and its drive. Device and hub clocks aren't aligned, so whether these 397 ms fall inside the 7,343 is not known (at most 0.4 s).
  - First media opens at +0.8 / +1.2 s. The next opens, the two reopens, at about +6.0 / +6.25 s.
  - Between them the player read 8,284,732 bytes. That is the same count before the first reopen in every movie of this file on both devices; most likely the file's index, needed before any picture.
  - On the TV box that read took about 5.2 s (about 12.7 Mbit/s). The TV's second movie took 4.1–4.3 s (about 16 Mbit/s, first picture 5,029 ms). The tablet took 1.15–2.4 s (about 30–57 Mbit/s).
  - The TV's path was the Tailscale app's way (B421); the tablet used its own connection, direct.
  - So the TV's movie start is slow every time, not only the first. The cause is reading about 8 MB at 13–16 Mbit/s. The first-only part is about 2.3 s: about 1.1 s more read time, up to 0.4 s at the hub, and about 0.5 s more from the last reopen to the picture (1.09 s against 0.56 s).
- Health beats on the TV box at those times:
  - app's share of a core: 1.8% at 06:24:58, 137.6% at 06:25:58, 58% during the movie
  - main thread worst: 141 ms (06:24:58), 885 ms (06:29:58), one beat over 700 ms
  - memory: about 600–675 MB available, app about 157–190 MB

### (2) What I built
Nothing. No first-time cost was plainly a bug.
- The game's first cost is the first stream in the TV app's process (decoder and audio warm-up, then the stability gate's clean ticks).
- The movie's cost is the TV's read throughput.
- The hub's 397 ms first movie start would need the media server started at hub start. That is a new hub behaviour with no existing line, so it is left as a finding.

### (3) Files
None.

### (4) Tests
None needed.

### (5) What only a device can show
- The TV's logcat `switch mark ready_sent ms_since_open ... ms_since_first_frame` (B369) and the gate's resets, to split the 5.02 s between decoder warm-up and the gate.
- Whether the TV's 13–16 Mbit/s is its Wi-Fi or the Tailscale app's tunnel. A movie start with its own connection running would show it, and B421's behaviour change would let it run.
- The 1.32 s before the 06:28:42 start call.

### (6) Device build
Nothing for B422.

## Scratch
- Left in ~/b417_scratch/tmp: ph_b421/ (a 41 MB copy used for the test runs), b421_run1-4.log, j_b422_classed.txt (journal rows with devices as class words, no addresses).
- I deleted my two raw journal extracts because they held addresses.

## The files this queue added or changed, by name

Hub (behind `PRIVYHUB_MOVIE_MOVE`; absent = not imported, the hub before queue DI):
- changed `companion/movie_move.py`: the line's `id`, `holder`, `gone`, `playing_field`, `no_game_words`, and the
  give-back's words
- changed `companion/plugins/games.py`: `cast.playing` in the status and details answers, and the wrong press's
  words; both only inside the `_movie_moves` branch

Hub tests:
- added `tests/b417_di/test_b417_b418.py`
- changed `tests/b388_df/test_b391_b394.py`, two expected values:
  - a movie line now carries `"id"`;
  - the give-back's new words.
  Disclosed: an old suite's expected values moved with the change.

App (`PrivyHub/app/src/main/`):
- added:
  - `java/streaming/PlayingLines.kt` (B417-B419)
  - `java/streaming/PadKeepsSurface.kt` (B420)
  - `java/streaming/ConnWord.kt` (B421)
- changed:
  - `java/MainActivity.kt` (B417-B419: STOP, the title tap, the listener while a movie plays, the rows, Switch
    here's holder)
  - `java/streaming/MovieMove.kt` (the line's `holder`)
  - `java/streaming/BuildIdentity.kt` (`pad_keeps_surface` added; `movie_move`'s comment)
  - `java/streaming/NativeStreamActivity.kt` (B420 `onConfigurationChanged` and `padConfig`; B421 the game report's
    `conn_*`)
  - `AndroidManifest.xml` (B420 `configChanges` on the two stream activities)
  - `java/streaming/DeviceHealth.kt`, `DeviceHealthAndroid.kt`, `MovieReport.kt`, `MovieReportAndroid.kt`,
    `OverlayInApp.kt`, `ConnFallback.kt` (B421)

App tests (`PrivyHub/app/src/test/java/streaming/`):
- `B417B419PlayingLinesTest.kt`
- `B420PadKeepsSurfaceTest.kt`
- `B421ConnWordTest.kt`

Records:
- `docs/memory/handoffs/QUEUE_2026-12-08DI.md` (the queue, saved unchanged from the prompt)
- this record
- `docs/KNOWN_ISSUES.md` (one insertion)
- `logs/b417_git_status.txt`
- `docs/memory/handoffs/SESSION_B_STATUS.txt` (one line appended)
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-08DI.md`

## What the device builds must contain

One build of this tree for each device: the phone and the tablet arm64-v8a, the TV box armeabi-v7a.
- `PlayingLines.kt` and the `MainActivity.kt` changes;
- `MovieMove.kt`'s holder;
- `PadKeepsSurface.kt`, the manifest's `configChanges` and `NativeStreamActivity`'s `onConfigurationChanged`;
- `ConnWord.kt` and the six B421 files;
- `BuildIdentity`'s list with `debug.privyhub.pad_keeps_surface`.

No property is to be set: every one stays empty, which means on. The hub needs no new line. The B417/B418 hub changes
are in `movie_move.py` and `games.py` under the line already on (`PRIVYHUB_MOVIE_MOVE` in `move-on.conf`). They take
effect at the companion's next restart; the running process still has the old code. That restart is not done here.
A device on the new build with the hub not yet restarted:
- the rows still work;
- Switch here sends `holder`, which the old hub ignores, so it pulls the newest movie as before;
- the old hub sends no `id`, so `holder` is empty;
- `cast.playing` is absent; the app does not read it.
## The second sitting's script, in plain words

Before you start: all three on the new build, PrivyHub open on each, nothing playing. "The row" below means the new
grey row just under the top buttons (BACK … STOP), reading "Playing on <device> · SWITCH HERE". On the TV, press UP
from the menu to reach it; on the phone and the tablet, tap it.

**A game, first:**
1. **The phone:** Games → pick a normal game → Launch. Play a few seconds, then pause it and press END, as you do
   to end a game. The box says "End Game" with three buttons. Press **Move to TV** (the third button, on the left).
   The phone closes by itself, saying it moved; the game comes up on the TV.
2. **The tablet:** on its menu, the row reads "Playing on <the TV's name> · SWITCH HERE". Tap it. The TV closes by
   itself and the game comes up on the tablet.
3. **The TV:** on its menu, press UP to the row "Playing on <the tablet's name> · SWITCH HERE" and press OK. The game
   comes back to the TV. Check there is no crowded label over the small picture: the row alone says it.
4. **The phone:** Games → the same game's tile: the box shows **Switch here** where it shows Resume. Press it. The game
   comes to the phone.
5. Leave the game playing on the phone for the movie part (step 9 needs a game somewhere).

**Then a movie:**
6. **The tablet:** VOD → Movies → a movie's tile: it starts. Let it play in the small window (not full screen; if it
   went full screen, press BACK once to see the top buttons).
7. **The tablet:** press **Move to <the TV's name>**, the button just right of STOP at the top. The tablet stops by
   itself, saying it moved; the movie comes up on the TV about a second before where it was.
8. **The tablet:** on its menu now there are two rows: "Playing on <the phone's name> · SWITCH HERE" (the game) and
   "Playing on <the TV's name> · SWITCH HERE" (the movie). Tap **the movie's row** (the TV's name). The movie comes
   to the tablet; the TV stops by itself within about a second. The phone's game must not stop or pause.
9. **The TV:** press UP to the row with the tablet's name (the movie) and OK: the movie comes back to the TV. Then
   press STOP once (the movie stops at once, no "End Game" box), then UP to the row with the phone's name (the game)
   and OK: the game comes to the TV.
10. **STOP is one press, again:** on the tablet start a movie while the game plays on the TV. Press STOP once on the
    tablet: the movie stops at once, with no "End Game" box.
11. **Play on:** on the tablet, press and hold a movie's tile. A list "Play on <name>" opens; choose the TV. The movie
    starts on the TV from its start; the tablet keeps showing its menu.
12. **Two movies:** with a movie on the TV, start another movie on the tablet. On the phone's menu, two movie rows
    and, if the game still runs, the game's row: three rows, every name in full. Tap the tablet's movie row: only
    that movie comes to the phone; the TV's movie goes on playing.
13. End everything with STOP (movies) and END → Don't Save (the game), or SAVE first as always.

What to tell me afterwards, in your words: any row that showed a name cut off, any press that did something other than
what its row said, any "There's no game running" message (and what it said), and how long each move took to show
its picture.

## Tests

**Hub, new:** `tests/b417_di` has 21 tests, three runs, OK each.

**Hub, old:** the 58 folders that load `companion/movie_move.py` or `companion/plugins/games.py`, directly or through
another suite's rig, each run once, all OK (rc 0). The list is kept outside the tree in
`~/b417_scratch/suites_old.txt`; the results are in `suites_summary.txt` there. No other folder was run.

**JVM, new:** three forced runs (`--rerun`) in the tree, all green:
- `B417B419PlayingLinesTest`: 16/16 each run;
- `B420PadKeepsSurfaceTest`: 7/7 each run;
- `B421ConnWordTest`: 7/7 each run.
Before those, the helpers ran their own classes:
- B420: three times, 7/7 each;
- B421: once in the tree and three times on a copy, at a moment when `MainActivity.kt` mid-edit did not compile.

**JVM, whole suite, once:** 787 tests, 0 failures, 0 errors.

**Mutations, the hub items** (`~/b417_scratch/mutate.py`):
- Method: each change broken and the new suite run; the file restored by writing its bytes back, its bytecode
  removed and its mtime moved on; sha256 equal after.
- 9 of 9 caught:
  - the holder ignored;
  - no `id` on a line;
  - a gone line not refused;
  - `playing` without the game;
  - no movie words;
  - the bare `no_game` words;
  - no `playing` key (both answers);
  - the old give-back words;
  - a device's own movie on its own lines.
- The first pass caught 7 of 9. Two tests were added after it: the details answer, and a device never seeing its own
  line.

**Mutations, the app items:** none (the queue asks for them on the hub items).

## Redact check
The check ran over every added line of `git diff`, every new file (this record's sections and the queue included),
and the helpers' sections. Before it wrote anything, it looked for:
- an IPv4 address (other than 0.0.0.0 / 127.0.0.1);
- a MAC;
- an overlay host name;
- the words SSID and password;
- a token in a URL;
- the sitting's pad id and the movie's hash;
- every device name the hub's recovery log has ever recorded (9 names).
Found: none. Devices are named here by class only; the tests use made-up names ("Phone", "Tablet", "Living room").
The B421 helper deleted its two raw journal extracts, its own files that held addresses. Its classed copy keeps
devices as class words.

## Left outside the repo (not deleted)

`~/b417_scratch/` holds:
- the suite lists and outputs, the mutation script and its output;
- the helpers' sections;
- `MainActivity.kt.before`;
- `tmp/`, which holds the B421 helper's test copy `ph_b421/` (41 MB) and its run logs.
None of it was cleaned by hand.
