---
memory_schema: 1
as_of: 2026-12-02
status: EVIDENCE — session A, with the user, the onn, 2026-12-02 23:50Z - 12-03 00:57Z. handoffs/ONN_OVERLAY_IN_APP_TASK.md (queue CL's text) run in its order. The new build 0ddbd49c / 385 (16499a9f…, 18.9 MB) installed over F through the overlay; the SIGN-IN WORKED (relayed); STOPPED at part 1: the stream never started (no start request reached the hub). Parts not run; no verdict. The way back done: F back, 22 lines. Nothing adopted; nothing committed
---

# ONN OVERLAY IN APP, the second try (2026-12-02b): signed in, then no stream

1. **The new build:** `0ddbd49c` / 385, sha256 `16499a9f8bd2e1d1…`, **18,861,969 bytes**, the onn's ABI only
   (`lib/armeabi-v7a/` alone), library `77af13ef…` = its pin (checked first). Installed over F; **not kept**.
2. **Pre-registered** `28993941a18d6bb9…` before the install; **drawn order I, then S**.
3. **Reaching the onn:** through the overlay at the start; lost at about 23:52Z because the onn's Tailscale app went
   down (the onn did not restart: uptime 3.9 days); §2's hand step to the PrivyHub Wi-Fi and back, the Tailscale app
   switched on again by the user; the overlay path answered again at 00:43Z.
4. **The sign-in worked** — the library's first run on 32-bit ARM: the code on the TV, approved from the phone,
   `state=ready conn=relayed` at 00:51:26Z; no crash; three SELinux denials at the start, none fatal.
5. **The in-app node carried the menu:** games list, details, the game's launch and save 1's load reached the hub
   from the app node's address.
6. **Part 1 (I): no stream.** The stream screen opened twice; no stream start reached the hub; no reason code; the
   user: "It won't stabilize". **Stopped** (a step not as written).
7. **Not read:** every part reading (line, arrivals, loss, late frames, press to shown, start rung, overlay-home,
   CPU). **The rule's verdict: none (not run).**
8. **The way back:** F (`b35e7179…`) over the new build with `-r -d`, the property cleared; both drop-ins out, one
   restart 00:56:58Z, **22 lines**, `e3_state --check` ok, APK CONFIRMED.
9. **Where the onn was left:** F, the house's Wi-Fi, the Tailscale app on, the Hub host the hub's name. The in-app
   node's device stays on the overlay until the user removes it.
10. Nothing adopted; nothing committed; the Opal not touched. One `KNOWN_ISSUES` insertion.

## Before anything (23:50-23:51Z, 2026-12-02)
- 23:50:31Z: outside 02:45-05:30Z; the 50-minute sitting can end before 03:45Z. The hub's clock still 2026-12-02:
  this record is `…_2026-12-02b.md`; the first sitting's record left as it is.
- `git status --short` empty at HEAD `0ddbd49c` (queue CL); `PrivyHub/overlay/AAR_PIN` holds `77af13ef…`.
- Active: `privyhub-companion` (up since 22:19:27Z, the first sitting's way back), `privyhub-diag`, the
  `privyhub-session-review.timer` only. No game running (`active` false, `paused` false; no emulator process).
- **The companion's lines: 22** (22 drop-ins, 22 `PRIVYHUB_*` live; `PRIVYHUB_HOME_TRIAL` among them; neither
  `PRIVYHUB_OVERLAY_HOME_START` nor `PRIVYHUB_ONN_SAMPLER`).

## 1. Where the onn was (read, not changed; 23:51Z)
- **Reached through the overlay** (§2): the onn's overlay address from `tailscale status --json`, held in a shell
  variable only; `adb connect` on its adb port: connected; `get-state` device; the onn the only adb device.
- F: one path, sha256 `b35e7179…`, 248b88a4 / 372; every `debug.privyhub.*` empty; ABI list `armeabi-v7a,armeabi`.
- The Hub host the hub's one-label name (matched on the hub, not written). `files/overlay/` empty (the first
  sitting's). The house's Wi-Fi with the Tailscale app up (a VPN network over the Wi-Fi in `dumpsys connectivity`).
- No hand step needed to reach it.

## 0. The way back (written 23:51Z, before any change)
- **F's APK:** `~/onn_overlay_work2/F_app-debug_248b88a4.apk` (a copy of the first sitting's copy), sha256
  `b35e7179c9664dc3bb8ce82300f015d53c7aab5a7800f4f5ef02acab54d2a5ff` (read 23:51Z, = the pin). Back =
  `adb install -r -d` F **over** the new build, over the overlay path; read back one path, `b35e7179…`, 248b88a4 /
  372. **Never an uninstall.** `-d` refused = stop and tell the user.
- `setprop debug.privyhub.overlay_in_app ""` (and `overlay_hub ""` if set: not planned), read back empty.
- **The hub:** `overlay-home.conf` and `onn-sampler.conf` moved to `~/privyhub_dropins_off/` (as
  `….overlay_in_app_b`); `daemon-reload`; **one** restart with no game running; 22 drop-ins, 22 lines read back.
- **The in-app node's device:** the user may remove it from the Tailscale admin page on their phone; its copy in
  the app (`files/overlay/`) stays unless they ask. The Opal is not touched.

## 2. The library and the build (23:51Z)
- `sha256sum ~/privyhub_toolchains/out/privyoverlay.aar` = `77af13ef72386b85…` = `overlay/AAR_PIN` (read first, 23:51:09Z).
- H = `0ddbd49c`; `git status --porcelain` empty before and after; `sh ./gradlew :app:assembleDebug --offline
  --no-daemon -Pprivyhub.overlayAar=…/privyoverlay.aar -Pprivyhub.abi=armeabi-v7a`: BUILD SUCCESSFUL (log
  `~/onn_overlay_work2/build.log`). versionName **0ddbd49c** (no "+dirty"), versionCode **385**.
- **The new build** = `PrivyHub/app/build/one_build_0ddbd49c/app-debug.apk`, sha256
  **`16499a9f8bd2e1d1d42f33502b96dcd381ec7d60a1297932340823abece58831`**, **18,861,969 bytes** (the task's "about
  18.9 MB"). `unzip -l`: only `lib/armeabi-v7a/` (`libgojni.so` 21,093,216 bytes, deflated to 8,960,946).

## 3. Pre-registered (23:51Z, before any install)
- A draw (`secrets.randbelow(2)`, 23:51:28Z) into `~/onn_overlay_work2/drawn_order.txt`: **I, then S**.
- `onn_overlay_in_app_2026-12-02b/onn_overlay_in_app_b_preregistration.md`, sha256 **`28993941a18d6bb9…`** (full hash
  in `.sha256` beside it). Not told to the user.

## 4. The install, the property, the hub (23:51-23:52Z)
- 23:51:50Z, no game running: `adb install -r` the new build **over F**, over the overlay path: "Success" (8 s). Read
  back: one path, `16499a9f…`, 0ddbd49c / 385.
- 23:52:11Z: `setprop debug.privyhub.overlay_in_app 2` (part I first; and the in-app node must start for the
  sign-in while the Tailscale app is up), read back `2`; `overlay_hub` not set (empty).
- No game running: `overlay-home.conf` and `onn-sampler.conf` written; `daemon-reload`; **one** restart **23:52:12Z**.
  Active; 24 drop-ins, 24 lines, both flags live; no error in the journal. `e3_state --check`: `ok` false as
  expected for the sitting (24 lines; `apk` MISMATCH: the new build), `adb` true.

## 5. The overlay path lost (23:52-23:56Z)
- 23:52:46Z: `adb logcat -c` over the overlay hung (stopped after 2 min); from then `adb shell` timed out and the
  onn's adb port **refused** the connection (23:55:39Z and 23:56:23Z, three port checks closed), while the onn's
  overlay address still answered a ping (relayed). No request from the app reached the hub after the restart.
  Cause not read (the adb port closing is what a TV box restart does to the hub's pinned port; not shown).
- §2's one hand step taken: the TV box to the PrivyHub Wi-Fi.
- The user: "Done" (00:41Z; 45 minutes after the ask). 00:41:32Z on the hub's Wi-Fi: adb connected; **uptime 3.9
  days (the onn did not restart)**; the new build still on (one path, `16499a9f…`, 0ddbd49c / 385); the property
  still `2`. **The onn's Tailscale app was not running** (no process, no VPN network: Wi-Fi only), so the overlay
  path had gone because the onn's own overlay client went down at about 23:52Z; the peer seen online after it was
  another device. Why it went down: not read (the onn's log reached back only to 00:20Z).
- The install was already done over the overlay, so nothing to install here. Next (§2): back to the house's Wi-Fi,
  the Tailscale app on, the overlay path tried once more.
- The user: "Done" (00:43Z): the house's Wi-Fi, the Tailscale app on. 00:43-00:45Z: the overlay path answered again
  (adb connected over it; the onn the one device after the hub's adb server was restarted to drop a stale entry); the
  Tailscale app running, a VPN network over the Wi-Fi; the property still `2`.

## 6. The sign-in (00:44-00:53Z)
- Hand step (00:44Z), the task's words plus: the Tailscale page on the phone shows a new device named for the TV
  app; approving it is all there is to do. **The user: "I signed in with QR, didn't see TV response".**
- The app's log (`PrivyHubOverlay`): 00:50:58Z `start path=overlay_in_app why=measure`; 00:51:06Z
  `state=sign_in_needed code_shown=true`; **00:51:26Z `state=ready conn=relayed`**. No `start failed` line, no crash.
  On the hub: a new peer of the app's node name, created 00:51:27Z, online, relayed (no direct address).
- **Three SELinux denials at the node's start, none fatal** (00:51:26Z, `overlay-gate`): `{ read }` of
  `/proc/net/route`, `{ bind }` of a netlink route socket, `{ read }` of `somaxconn`. The node came up regardless:
  B292 removed the fatal path, some library reads still try netlink and `/proc` and fall back.
- The app's first calls (00:50:59-00:51:05Z: `session/nonce`, `session/setup`, `sources`) reached the hub from the
  Tailscale app's address (before the node was ready). 00:53Z: a request to the app's loopback control forwarder
  on the onn reached the hub **from the app node's address** (401, no identity header: expected) — the in-app path
  carries. The menu activity was the one in front.

## 7. Part 1 (I) — no stream started (00:53-00:56Z)
- The property already `2` (I). No game running. The user told (00:53Z): the first part, a normal PS2 game, one pad,
  save 1 with SAVE / LOAD, play until 8:03 pm Eastern (01:03Z). The user asked "Shouldn't I turn off tailscale on onn
  first?" — answered: no, it stays on in both parts; the hub switches the path.
- Through the in-app node (the hub saw these from the app node's address): `systems`, `games`, `details`,
  **`launch`** 00:54:08Z, **`load-state` slot 1** 00:54:13Z (accepted, confirmed).
- **The stream never started:** the stream screen opened at 00:54:12Z and again at 00:54:36Z; **no
  `native-stream-start` (no native-stream request of any kind) reached the hub**; the app logged no
  `PrivyHubOverlay` start line from the stream screen (the two `start path=… why=measure` / `state=ready` lines at
  00:54:31Z and 00:54:53Z came as the user backed out, from the menu's own resume); no `start failed` code; no crash.
  Box art over the media forwarder: `ConnectException` to loopback port 8000 (18 times) and two "unexpected end of
  stream".
- **The user: "It won't stabilize".** The game was ended from the TV at 00:55:02Z (`stop`).
- **Stop (a step not as written: the in-app part could not start a stream).** Parts I and S **not run**; no line,
  no arrivals, loss, late frames, press to shown, start rung, overlay-home or CPU (the sampler wrote no row: no
  session); **no verdict**. The app's log (redacted: addresses, links, game ids) kept outside the tree:
  `~/onn_overlay_work2/app_log_redacted.txt` (596 lines).
- For the next queue (likely, not shown): the stream screen under value `2` stalls before its own gate or start
  call; the menu's calls and the game's launch went through the node, so the node and the control forwarder work.
  B293's emulator proof stopped at the sign-in screen and never started a stream.

## 8. The way back (00:56-00:57Z)
- 00:56:46Z, no game running: `adb install -r -d` F (`b35e7179…`, read again just before) over the overlay path:
  "Success". Read back: one path, `b35e7179…`, 248b88a4 / 372. Never an uninstall.
- `setprop debug.privyhub.overlay_in_app ""`: read back empty; every `debug.privyhub.*` empty.
- 00:56:58Z, no game running: both drop-ins moved to `~/privyhub_dropins_off/` (`….overlay_in_app_b`);
  `daemon-reload`; **one** restart. Active; **22 drop-ins, 22 lines**, neither flag live; no error in the journal;
  `e3_state --check` `ok` true, `apk` CONFIRMED.
- The onn: F, the house's Wi-Fi, the Tailscale app on (as it was before tonight; the Hub host the hub's name,
  unchanged tonight). **The in-app node's device stays on the overlay** (signed in at 00:51Z): the user may remove it
  from the Tailscale admin page on their phone; `files/overlay/` (its key) stays in the app's data (F never reads it).
- The close's question (where the TV box stays) not asked: the stop's way back sets it. The Opal not touched.

## Outside git
- `~/onn_overlay_work2/` (F's copy, the build log, the draw file, the record's draft, the app's redacted log, an
  empty `tmp/`); `PrivyHub/app/build/one_build_0ddbd49c/` (git-ignored); `~/privyhub_dropins_off/*.overlay_in_app_b`.
  Nothing deleted.
