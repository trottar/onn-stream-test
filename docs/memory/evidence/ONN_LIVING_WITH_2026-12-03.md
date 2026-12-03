---
memory_schema: 1
as_of: 2026-12-03
status: EVIDENCE — session A, with the user, 2026-12-03 15:53-16:52Z. Three steps. (1) The next build 8a13a134 / 391 installed; (2) its game passed the bar but Home and back gave a black screen, then the stream ended: NOT KEPT, 6b7a1d66 back; (3) both hub lines at the user's word: OVERLAY_HOME_ON on (the onn read at home, same_public; start 7000; the user: "The same"), HOME_TRIAL_OFF off; one restart, 22 lines → 22. Nothing committed
---

# Living with PrivyHub's own connection (2026-12-03)

1. **The next build:** `8a13a134` / 391, sha256 `35269ab3034a8580…`, **18,884,005 bytes**, library `8c173f0e…` = the pin;
   installed over 6b7a1d66 through the Tailscale app (the user switched it on); **not kept** — 6b7a1d66 back (`install -r -d`).
2. **The menu's line:** "PrivyHub, through PrivyHub's own connection" — the user: "(not sure if all that is necessary, I think
   just privyhub or tailscale is enough)": a wording wish for Cowork.
3. **Its game:** from the app's own connection, decided by the setting, direct, no code; frames shown **85.39 % at 60.5 s**
   (bar 79.7 %); no picture gap over 2 s before Home (output age ≤ 49 ms); `node_read`: online, direct.
4. **Home and back: "Stuck at black screen", "Then failed", "No code".** The hub: a client stall at the Home press, its stall
   handover 7 s later, the app's goodbye 15 s after that (`resume_watch` returns 1, picked up 0, ended 1, decoder resets 60).
   **Not passed** — B307's open case (a Home press during the hub's stall handover) on the onn.
5. **The settings window:** "Visible with scroll".
6. **Step one's way back done:** 6b7a1d66 (`cb1500bc…`) over 8a13a134, read back, every `debug.privyhub.*` empty, the setting on;
   the Tailscale app off again. The pin unchanged.
7. **Step three, the user's "Yes to both":** `overlay-home.conf` in, `home-trial.conf` out, **one restart 16:43:27Z**; lines
   **22 → 22** (`PRIVYHUB_OVERLAY_HOME_START=1` in, `PRIVYHUB_HOME_TRIAL=fec` out); no count edited (each ends where it began);
   `e1_suite.ADOPTED` and `CURRENT.md` rows changed; every named suite OK.
8. **The hub now reads the onn as at home:** class `overlay-home`, `how` same_public, rtt 5 ms; **start rung 7000** (not the
   floor), no climb needed; frames shown 83.57 % at 60.6 s; **the user: "The same"**. 1,978 packets lost in the first 13 s.
9. **`e3_state --check` at the close:** `ok` true, `apk` UNREAD (6b7a1d66 sends no hash), `adb` false, `onn_own_connection` true.
10. The onn: 6b7a1d66 / 389, the house's Wi-Fi, the Tailscale app off, the setting on. Records: `OVERLAY_HOME_ON_2026-12-03.md`,
    `HOME_TRIAL_OFF_2026-12-03.md`; two KNOWN_ISSUES lines. Nothing committed; the Opal not touched.

## For Cowork (not acted on)
- **Home and back on the onn** gave no picture (the B307 open case, the hub's stall handover at the Home press); the build's
  watch ended the stream after 15 s, and the user saw "failed" with **no code** (B307's message carries the code: not shown
  or not read by the user; the onn's log had rolled past it). The hub's keyframe after the handover is the change B307 names.
- **The hub kept no late / overflow / APK hash fields** from step two's heartbeats: the companion ran the pre-CO tree until
  16:43Z. From 16:43Z it runs CO's tree; the 6b7a1d66 build sends none of them.
- **`frame_ledger` across a decoder reset** reads `unaccounted` −778 (the pacer's count across decoders against the last
  decoder's): the ledger does not survive B307's decoder resets.
- **The start at 7000 lost 1,978 packets in its first 13 s** (3 unrecoverable groups), then none: a burst at the start at the
  full rate through the in-app connection; the user saw no difference.
- **The overlay-home row's `why` words** describe only B289's case; the session table has no path or rung for an
  overlay-home session.
- The menu line's wording (the user's wish above). The settings window: "Visible with scroll" (not asked further).
## 1. Before anything (15:53-15:54Z, 2026-12-03)
- 15:53:47Z (10:53 am Eastern): outside 03:05-05:30Z; the ~30-minute sitting ends long before 03:45Z.
- `git status --short` empty at HEAD `8a13a134` (queue CO committed); `git ls-files` names
  `handoffs/OVERLAY_HOME_ON_TASK.md` and `handoffs/HOME_TRIAL_OFF_TASK.md`; `overlay/AAR_PIN` `8c173f0e…`.
- Active: `privyhub-companion` (up since 12-03 06:23:17Z, the fourth sitting's close), `privyhub-diag`, the
  `privyhub-session-review.timer` (and the media mount). Nobody playing (`active` false, `paused` false).
- **The companion's lines: 22** (22 drop-ins, 22 `PRIVYHUB_*`; `PRIVYHUB_HOME_TRIAL` among them; no
  `PRIVYHUB_OVERLAY_HOME_START`).
- `e3_state --check` (B306 in the tree): `ok` true, `apk` UNREAD, `adb` false, `onn_own_connection` true.
- The onn not reached (the Tailscale app off, as left 06:3xZ); both app nodes offline on the overlay at 15:54Z
  (PrivyHub not open). No other way to reach it tried.

## 0. Step one's way back (written 15:54Z, before any change)
- **The build it has now:** 6b7a1d66 / 389, `~/onn_living_work/prev_6b7a1d66_app-debug.apk` (a copy of
  `PrivyHub/app/build/one_build_6b7a1d66/app-debug.apk`), sha256 `cb1500bcfa8e51314ac75f0fa33b8ec09240c8dc0d5c1a8286b22f14b4b55bd8`
  (read 15:54Z, = the pin), 18,871,541 bytes. Back = the Tailscale app on (one hand step), `adb install -r -d` it **over**
  the new build through the Tailscale app; read back one path, `cb1500bc…`, 6b7a1d66 / 389, every `debug.privyhub.*` empty,
  the stored setting on; then the Tailscale app off (one hand step). **Never an uninstall.** `-d` refused = stop, tell the user.
- Nothing on the hub in step one or two.

## 2. Step one: the library, the build (15:54-15:55Z)
- `sha256sum ~/privyhub_toolchains/out/privyoverlay.aar` = `8c173f0e…` = `overlay/AAR_PIN` (read first, 15:54:35Z).
- H = `8a13a134` (queues CN and CO); `git status --porcelain` empty before and after; `sh ./gradlew :app:assembleDebug
  --offline --no-daemon -Pprivyhub.overlayAar=… -Pprivyhub.abi=armeabi-v7a`: BUILD SUCCESSFUL (`~/onn_living_work/build.log`).
- **The new build** `PrivyHub/app/build/one_build_8a13a134/app-debug.apk`: sha256
  **`35269ab3034a85803e62e2ff126d67f518c04d365d131bfbf1613e2b3cc7fa12`**, versionName **8a13a134** (no "+dirty"),
  versionCode **391**, **18,884,005 bytes**; only `lib/armeabi-v7a/`; the dex carries `resume_no_picture`, the menu's
  "through PrivyHub…" line and `apk_sha256`. Written 15:55Z, before the install.

## 3. Step one: reaching the onn, the install (15:55Z)
- The user's "Yes" came with "tailscale app is on" (already switched on by them). On the hub: the onn's own peer (not an
  app node) Online true; `adb connect` to its overlay address on its adb port (in a variable, not written): `device`, the only
  one. Read before: one path, `cb1500bc…`, 6b7a1d66 / 389; every `debug.privyhub.*` empty; `overlay_own_connection` true;
  the Hub host the hub's name; uptime 4.5 days. Nobody playing.
- To the user: "I'm putting the next PrivyHub on the TV. It takes about two minutes; nothing to do." 15:55:25Z `adb install -r`
  the new build **over** 6b7a1d66: "Success" (6 s). Read back: one path, `35269ab3…`, 8a13a134 / 391; every
  `debug.privyhub.*` empty (none of B312's five set); `overlay_own_connection` **true**; `files/overlay/` kept. App log
  cleared.

## 4. Step one: the menu's line (15:57Z)
- Hand step: "Please switch the Tailscale app off again, then open PrivyHub. Tell me what the line at the top says after
  the word Connected." The user: **"PrivyHub, through PrivyHub's own connection"**, and: "(not sure if all that is
  necessary, I think just privyhub or tailscale is enough)" — a wording wish, for Cowork; not acted on.
- 15:57:42Z: the onn's own peer offline (the Tailscale app off); the app node online, direct.

## 5. Step two: one game on the new build (16:00-16:04Z)
- "Please start a normal game and play until I say — about a minute and a half." `launch` 16:00:43Z, `native-stream-start`
  16:00:59Z **from the onn's app node** (compared in memory). The hub's `remote_config` row: `remote-direct`.
- `node_read.py --gap 45` 16:01:12-16:01:57Z: "online, direct, 693 KB/s", exit 0.
- **At 60 s** (heartbeat at 60.5 s): frames shown **85.39 %** (bar 79.7 %); lost 53 packets by then (FEC recovered 22 by the
  end), 0 unrecoverable; output age at most 49 ms in every beat before Home. Last beat before Home (145.3 s): 89.76 %.
  The heartbeat's `stale_output_drops`, `queue_overflow_drops` and `apk_sha256` not kept by the hub: the companion
  runs the pre-CO tree (no restart since 06:23Z), so B306/B310's fields are dropped by its whitelist.
- **Home and back** ~16:03:27Z: the user: **"Stuck at black screen"**, then **"Then failed"**, then **"No code"**.
  The hub's recovery log: `desync_pause` / `client_stall` 16:03:27.5, 16:03:28.6 and 16:03:30.0Z (two brief resumes),
  `stall_handover_v2` 16:03:34.9Z, `input_release long` and `session_end_bye` 16:03:49.3Z (the client's goodbye),
  `state_save_skipped client_bye`. The heartbeats after the return: rendered 0, queued 0-1, output age -1 (no picture).
  The game stayed paused on the hub (`active` true, `paused` true) until the user's Don't Save (`stop` ~16:04:30Z).
- **The report** (`native_decoder_20261203_160349_688.json`): 8a13a134 / 391, `debug_properties` empty; `path`
  overlay_in_app, `path_why` lan_silent, **`overlay_decided_by` setting**, direct → direct, **no `overlay_fail`**; 170.3 s;
  **`resume_watch`: returns 1, picked up 0, keyframes asked 1, ended 1, last pick -1, kept keyframe shown 1, decoder resets
  60**; the decoder's counters are the last decoder's only (queued 70, rendered 5); `frame_ledger.unaccounted` −778 (the
  pacer's 783 across decoders against one decoder's counts — the ledger does not survive decoder resets); `apk_sha256`
  absent in the report. **The app's code:** not read — the onn's log starts at 16:06Z (the return's lines rolled out);
  the user saw no code. B307's case: a Home press during the hub's stall handover (the "open" case in its record).
- **Settings** (after "Don't Save"): the user: **"Visible with scroll"** (recorded as said; not asked further).
- **Not passed:** the picture did not come back on return. To the user: "The game didn't come back after you pressed
  Home, so this build isn't ready. I'll put back the PrivyHub the TV box had this morning, which takes about five minutes."

## 6. Step one's way back (16:37-16:39Z)
- Hand step: the Tailscale app on; the user: "Tailscale on" (16:37Z). The onn's peer online; adb `device`; nobody playing.
- 16:37:50Z `adb install -r -d` `prev_6b7a1d66_app-debug.apk` (`cb1500bc…`, read again just before) over 8a13a134:
  "Success" (6 s). Read back: one path, `cb1500bc…`, 6b7a1d66 / 389; every `debug.privyhub.*` empty;
  `overlay_own_connection` true; `files/overlay/` kept. Never an uninstall.
- Hand step: the Tailscale app off, PrivyHub opened; the user: "Off".
- The pin unchanged (`cb1500bc…` = what the onn has). The new build kept outside use at
  `PrivyHub/app/build/one_build_8a13a134/` (git-ignored).

## 7. Step three: the user's word, the checks, the ways back (16:41-16:45Z)
- The question in one step; the user: **"Yes to both"** (16:42Z): (1) OVERLAY_HOME_ON, (2) HOME_TRIAL_OFF.
- Before anything (both tasks): queue CO committed, `git status --short` empty; 16:42Z outside 03:45-05:30Z; nobody
  playing; only the two units and the timer; `tests/b305_overlay_home_beyond` and `tests/b289_overlay_home` OK;
  `PRIVYHUB_REMOTE=1` live; `PRIVYHUB_OVERLAY_HOME_START` absent; `home-trial.conf` exactly `[Service]` +
  `Environment=PRIVYHUB_HOME_TRIAL=fec`.
- **The numbers before any change, and after (one line in, one line out):** the companion's lines **22 → 22**
  (drop-ins 22 → 22); `party_add_game.py` `flag_lines_found` **22 → 22**, `flag_lines_task` **24 → 24**; `range(22)` in the
  six made-up folders **22 → 22**; `test_b157.py` the two-flag folder **24 → 24**, the folder without **22 → 22**, the check
  **(24, 22) → (24, 22)**; `e1_suite.py`'s "twenty-two names" **→ twenty-two**; `CURRENT.md`'s heading "twenty-two lines"
  **→ twenty-two**. **Every count ends where it began: none edited.** What changes is the names: `e1_suite.ADOPTED`
  (`PRIVYHUB_OVERLAY_HOME_START=1` in, `PRIVYHUB_HOME_TRIAL=fec` out), its comment, and `CURRENT.md`'s rows (22 kept as
  history "off", 23 added) and heading words.
- **The way back of (1), OVERLAY_HOME_ON:** `overlay-home.conf` moved to `~/privyhub_dropins_off/overlay-home.conf.2026-12-03`,
  daemon-reload, one restart with nobody playing; `OVERLAY_HOME` out of `ADOPTED` (the edit reversed, the diff read back);
  `CURRENT.md`'s row 23 dropped. Lines back to 22 (21 if (2) stays off).
- **The way back of (2), HOME_TRIAL_OFF:** `HOME_TRIAL_ON_TASK.md` §1-§2: `home-trial.conf` put back from
  `~/privyhub_dropins_off/home-trial.conf.2026-12-03`, one restart, `HOME_TRIAL` back in `ADOPTED`, `CURRENT.md`'s row 22 back
  to "a test in progress". `data/home_trial_state.json` never touched.
- Both ways back together = one restart.

## 8. Step three: the restart, the names, the suites, the stream (16:43-16:51Z)
- To the user: "The hub restarts — about a minute; the TV may say the hub is away." Nobody playing: `overlay-home.conf`
  written, `home-trial.conf` moved to `~/privyhub_dropins_off/home-trial.conf.2026-12-03`; `daemon-reload`; **one restart
  16:43:27Z**; both units active; 22 drop-ins, 22 `PRIVYHUB_*` (`OVERLAY_HOME_START=1` in, `HOME_TRIAL` absent); no error in
  the journal.
- `tools/e1_suite.py` (`OVERLAY_HOME` in `ADOPTED`, `HOME_TRIAL` out, comments); `docs/memory/CURRENT.md` (heading words,
  row 22 "off", row 23). Suites: `e1_suite --self-test`, `test_e1_remote`, `diag_check`, `trip_check`, `b157_add_game` (1
  skipped), `b266_home_trial`, `b305`, `b289`: OK. `e3_state --check` right after: `ok` false only for `apk` MISMATCH (the
  last onn report from the removed test build); after the stream `ok` true.
- The stream (16:47:55-16:49:45Z): `launch` / `native-stream-start` from the onn's app node; `load-state` slot 1 (the
  user's); `stop` 16:49:55Z (no save). The rows: `OVERLAY_HOME_ON_2026-12-03.md` §5-§8 and its side-by-side table.
- The user: **"The same"**; the bar met at the higher rate: kept. "Please go back to the PrivyHub menu and choose Don't Save"
  not sent: the game had already ended with no save (`stop` 16:49:55Z, before their reply).
- Close 16:51Z: 22 lines, `e3_state --check` `ok` true; `session_review.py trial` unchanged ("not yet").

## Outside git
- `~/onn_living_work/` (the previous build's copy, the build log, the record's draft, `lines_after.txt`, a table copy,
  `tmp/`); `PrivyHub/app/build/one_build_8a13a134/` (git-ignored); `~/privyhub_dropins_off/home-trial.conf.2026-12-03`.
  Helper scripts reused from `~/onn_overlay_work4/`. Nothing deleted.
