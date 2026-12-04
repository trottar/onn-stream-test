---
memory_schema: 1
as_of: 2026-12-04
status: EVIDENCE — session A, with the user at the TV, 2026-12-04 15:50-16:30Z (_cowork_prompt.txt, the next-build sitting). The build ac6df7cd / 400 MISSED B301's bar at 60 s (77.54 % < 79.7 %): NOT KEPT, 6b7a1d66 back; the hub's return-keyframe drop-in out again. Home and back not run; step four's three questions not asked (the prompt's "and stop"). Nothing adopted; nothing committed
---

# The next build on the TV box (2026-12-04)

1. **The build:** `ac6df7cd` / 400, sha256 `20200d939e4939076179547d56e07d95dce8106eb98de448f2939d3941e5ec2d`, **18,906,713 bytes**,
   armeabi-v7a only, library `8e45a2be…` = `AAR_PIN`; installed over 6b7a1d66 through the Tailscale app; **not kept** — 6b7a1d66 back (`install -r -d`).
2. **The menu's line:** "PrivyHub" (the user's word, as expected).
3. **Its game (the user's choice: a PS2 game from Continue, slot 1):** the app's own connection, decided by the setting, direct → direct,
   no code, no picture gap over 2 s (max output age 92 ms); **frames shown 77.54 % at 59.9 s — under the bar 79.7 %**; 80.4 % at the end (189.9 s).
   The TV box's two earlier PS2 games on the app's own node read 86.3 % and 85.39 % at 60 s: not the game's kind.
4. **Network changes told (the report):** `overlay_net_changes` **0** (kinds `available:1`); path pings 109, fails 0, held.
5. **Home and back:** not run (the missed bar stops the sitting). The hub's `return_keyframe` rows: none (no return made).
6. **The start:** the hub's slot-1 load refused twice before the game was up ("PCSX2 did not answer PINE"; then HTTP 503 "The game is
   still starting; play a moment, then load again" on the menu's LOAD); the third start loaded it. The user: "Twice that happened /
   Started after ending then resetting". Of the play: "Played a little, it was a bit choppy at times but overall smooth".
7. **The three questions:** not asked (the build gone back; the prompt's rule for a missed bar is "and stop").
8. **The hub:** `return-keyframe.conf` in (one restart 15:51:02Z, 21 → 22, `ignored` false) and out again (one restart 16:27:15Z,
   22 → 21, no `RETURN_KEYFRAME`); no journal error either time; no count edited (each ends where it began).
9. **`e3_state --check` at the close (16:29:35Z):** `ok` **false** — `apk` MISMATCH, read from the app's own newest report
   (ac6df7cd's, `20200d93…`, 16:26:34Z); the TV box was read back over adb at 16:28:40Z as one path, `cb1500bc…` = the pin; 6b7a1d66 sends no hash, so the check
   reads UNREAD again only after its next report. Preflight `ok` true, 21 lines, `onn_own_connection` true, `adb` false, no game.
10. The TV box: 6b7a1d66 / 389, the house's Wi-Fi, the Tailscale app off, the setting on (the user: "Local 127 ip", that build's sign
    of its own connection). The Opal not touched. Nothing committed by me.

## For Cowork (not acted on)
- **The bar missed on the build with B329 + B330.** What differs from the earlier builds' PS2 games: the pacer dropped 2,115 frames to
  catch up in 190 s (~668 / min; B301's F streams 124-716 / min), lost 76 packets with 10 unrecoverable groups, and B329's 2-s path
  pings ran (109). Not read: which of these took the frames. The app's log held no play-watch or decoder-reset lines (counts only, not kept).
- **Continue on a PS2 game:** the slot load comes before PCSX2 answers PINE, and the menu's LOAD then shows a raw HTTP 503 body to the
  user (the user's photo). The first start's stream ran 11.4 s with no video packet at all.
- The TV box's own decoder on a return is still unshown on the TV box.

## 0. The ways back (written before any change, 15:50Z)
- **The TV box's build:** 6b7a1d66 / 389, `~/onn_living_work/prev_6b7a1d66_app-debug.apk`, sha256
  `cb1500bcfa8e51314ac75f0fa33b8ec09240c8dc0d5c1a8286b22f14b4b55bd8`, 18,871,541 bytes (read before any change). Back = the Tailscale
  app on (the user's hand), `adb install -r -d` it over the new build; read back one path, `cb1500bc…`, 6b7a1d66 / 389, every
  `debug.privyhub.*` empty, the stored setting on; the Tailscale app off (the user's hand). Never an uninstall.
- **The hub's drop-in of this sitting** (`return-keyframe.conf`): moved to `~/privyhub_dropins_off/return-keyframe.conf.2026-12-04`,
  `daemon-reload`, one restart with nobody playing; the lines read back at 21, no journal error.
- **Before:** 21 `PRIVYHUB_*` lines, 21 drop-ins, the companion up since 06:13:09Z; only privyhub-companion, privyhub-diag and
  privyhub-session-review.timer active; nobody playing; `git status --short` empty; 15:50Z, outside 03:45-05:30Z.

## 1. Step one, the hub's half (15:51Z)
- `return-keyframe.conf` = `[Service]` + `Environment=PRIVYHUB_RETURN_KEYFRAME=1`; daemon-reload; one restart 15:51:02Z, nobody playing.
  Lines 21 → 22; `return_keyframe_config` 15:51:02.788Z `ignored` false, retry 3,000 ms, 4 tries; journal since: no error.

## 2. Step two, the build and the install (15:52-15:57Z)
- `AAR_PIN` `8e45a2be…` = `~/privyhub_toolchains/out/privyoverlay.aar` (read first). HEAD ac6df7cd, `git status --porcelain` empty
  before and after; `assembleDebug --offline --no-daemon`, abi armeabi-v7a: BUILD SUCCESSFUL.
  `PrivyHub/app/build/one_build_ac6df7cd/app-debug.apk` (git-ignored): the hash, version and size above; the dex carries "net change".
- The user: "Connected". The one other Android peer online (the TV box's own); adb on its overlay address (in a variable, not kept).
  Read before: one path, `cb1500bc…`, 6b7a1d66 / 389; every `debug.privyhub.*` (6) empty; `overlay_own_connection` true.
- 15:56:00Z `adb install -r` over 6b7a1d66: "Success" (9 s). Read back: one path, `20200d93…`, ac6df7cd / 400; every
  `debug.privyhub.*` empty; the setting true; `files/overlay/` kept. App log cleared; adb disconnected.
- The Tailscale app off; the user: "PrivyHub". 15:57:26Z the TV box's own peer offline, the app node online.

## 3. Step three, one game (16:21-16:27Z; the user came back to it at 16:21Z)
- Start 1 (launch 16:21:33Z): slot-1 load refused ("PCSX2 did not answer PINE"); the stream 11.4 s, 0 video packets (report: path
  overlay_in_app, decided by setting, direct, `overlay_net_changes` 0); the user left; the menu's LOAD refused 16:22:16Z (HTTP 503).
- Start 2 (16:22:45Z): RESUME, a picture 16:22:52Z, 20 s (77.1 % at 19.8 s); the user ended the game (stop 16:23:11Z).
- Start 3 (launch 16:23:22Z): slot 1 loaded (PINE, confirmed) 16:23:26Z; `session_started` 16:23:51Z.
- **At 60 s** (heartbeat 59,904 ms, 16:24:26.9Z): frames shown **77.54 %** (2,772 / 3,575); 61.9 s 77.83 %. Max output age 92 ms in
  32 beats. Lost 33, FEC recovered 15, unrecoverable groups 4 by then.
- **The report** (16:26:38Z): ac6df7cd / 400, `debug_properties` empty; overlay_in_app, `path_why` lan_silent, `overlay_decided_by`
  setting, direct → direct, no `overlay_fail`; 189.9 s; `overlay_net_changes` 0; path pings 109, fails 0, held true; `resume_watch`
  null; `stall_signal_stalls_sent` 1; 9,126 / 11,354 = 80.4 %; lost 76, recovered 58, unrecoverable 10; the pacer's catch-up drops 2,115.
- The user ended it with Don't Save (`session_end_bye` 16:26:37Z, `state_save_skipped` client_bye). To the user before: the build
  missed its line and goes back; the Home-button checks skipped.

## 4. The ways back (16:27-16:29Z)
- The hub: the drop-in moved out, daemon-reload, one restart 16:27:15Z with nobody playing; 22 → 21, no `RETURN_KEYFRAME`,
  21 drop-ins, no journal error.
- The TV box: the user "Connected"; read before one path, `20200d93…`, ac6df7cd / 400. 16:28:27Z `adb install -r -d`
  `prev_6b7a1d66_app-debug.apk` (`cb1500bc…`, read just before): "Success" (13 s). Read back: one path, `cb1500bc…`, 6b7a1d66 / 389;
  every `debug.privyhub.*` empty; the setting true; `files/overlay/` kept. adb disconnected. The Tailscale app off; the user:
  "Local 127 ip"; the TV box's own peer offline, the app node online.

## Saves and rules
- No SAVE pressed; no slot 1-3 written (slot 1 only loaded). Both of the user's game ends were Don't Save / stop.
- No address, endpoint, node name, pad id, title or game path kept. The Opal untouched. The pin unchanged (`cb1500bc…`).
- Scratch left: `~/onn_next_build_work/` (notes, build log, heartbeat read), `~/onn_next_build_scripts/` (three readers),
  `PrivyHub/app/build/one_build_ac6df7cd/` (git-ignored).
