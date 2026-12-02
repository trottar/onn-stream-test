---
memory_schema: 1
as_of: 2026-12-02
status: EVIDENCE — session A, with the user, the onn, 21:59-22:30Z. handoffs/ONN_OVERLAY_IN_APP_TASK.md run in its order. The new build 66794a09 / 382 (18bd7ee1…) installed over F; STOPPED at the sign-in: no code showed on the TV (the in-app node never started; likely Android's netlink denial). Parts S and I not run; no verdict. The way back done: F back, 22 lines. The Hub host changed by the user to the hub's name and kept. Nothing adopted; nothing committed
---

# ONN OVERLAY IN APP — the system's overlay app against the in-app node (2026-12-02): stopped at the sign-in

1. **The new build:** `66794a09` / 382, sha256 `18bd7ee15a8d2e67…`, **52,928,464 bytes** (43 MB over F, not ~17 MB:
   the two native libraries are stored uncompressed), built from the committed tree with the library `f284d215…`
   (= its pin, checked first). Installed over F; **not kept** (F back at the way back).
2. **The onn's ABI list: `armeabi-v7a,armeabi`** (32-bit only; Android 14).
3. **Pre-registered** `fb55af3a…` before any install; **drawn order S, then I**; the rule as the task words it.
4. **The Hub host** was an overlay name: the user changed it (the second ask; the first saved it empty) to the hub's
   one-label name, and **kept it at the close** ("Just <the hub's name> is much better"); it works through the system app.
5. **Stopped at the sign-in:** on the house's Wi-Fi, the system app off, PrivyHub opened: **"No pairing"** — no code,
   no request reached the hub, no new device on the overlay.
6. **Likely cause, not shown:** three SELinux denials of a `netlink_route_socket` bind on the app's `overlay-gate`
   thread (Android 11+ refuses apps netlink); `files/overlay/` made and left empty (the node never wrote its state).
   The library was only ever tested on the hub's Linux.
7. **Parts S and I not run:** no line, no arrivals, loss, late frames, press to shown, path, start rung, overlay-home
   or CPU read; **the rule's verdict: none (not run)**. Nothing adopted.
8. **The sampler** never reached the onn in a session (no session ran); no row.
9. **The way back:** F (`b35e7179…`, 248b88a4 / 372) over the new build with `-r -d`, `overlay_in_app` cleared; the
   sitting's two drop-ins out, one restart 22:19:27Z, **22 lines**, `e3_state --check` ok, APK CONFIRMED.
10. **Where the onn was left:** F, the house's Wi-Fi, the system's overlay app on, the Hub host the hub's name (the
    games list loads). The Opal not touched; nothing committed.

## Before anything (21:59-22:02Z, 2026-12-02)
- 21:59Z: outside 02:35-05:30Z; the hour's sitting can end before 03:45Z.
- `git status --short` empty at HEAD `66794a09` (queue CK); `git ls-files` names `docs/memory/handoffs/ONN_OVERLAY_IN_APP_TASK.md`.
- Active: `privyhub-companion` (up since 2026-12-02 20:47:16Z), `privyhub-diag`, the `privyhub-session-review.timer` only.
- No game running: `/plugins/games/status` `active` false, `paused` false; no emulator process.
- **The companion's lines: 22** (22 drop-ins, 22 `PRIVYHUB_*` lines live; `PRIVYHUB_HOME_TRIAL` among them; no
  `PRIVYHUB_OVERLAY_HOME_START`, no `PRIVYHUB_ONN_SAMPLER`).
- The onn reached from the hub at the start (it was on the hub's own Wi-Fi): no Wi-Fi hand step needed for the install.
  App: one path, sha256 `b35e7179…` (F), 248b88a4 / 372. Every `debug.privyhub.*` empty (`frame_pace`, `loss_guard`,
  `press_timing`, `shown_pace`, `wifi_lock` set empty; no `overlay_*`). Android 14.
- **The onn's ABI list: `armeabi-v7a,armeabi`** (32-bit only; the library's armeabi-v7a half is the one it loads).
- **The "Hub host" setting** (read, not changed): **an overlay name** (`*.ts.net`), `identity_v2` true; the companion
  host a local address. `OverlayInApp.choose` would take `overlay_system` (`host_is_overlay`) for every start, so the
  in-app part cannot run with it as it is: one hand step asks the user to change it to the hub's name (told in chat
  only). The hub's node name is a one-label name, so `debug.privyhub.overlay_hub` is not needed.

## 0. The way back (written 22:02Z, before any change)
- **F's APK:** `~/onn_overlay_work/F_app-debug_248b88a4.apk` (copied from `PrivyHub/app/build/one_build_248b88a4/`),
  sha256 `b35e7179c9664dc3bb8ce82300f015d53c7aab5a7800f4f5ef02acab54d2a5ff` (read 22:02Z, matches the pin).
  Back = `adb install -r -d` F **over** the new build (F's versionCode 372 may sit below the new build's), then read
  back (one path, `b35e7179…`, 248b88a4 / 372). **Never an uninstall.** If `-d` is refused: stop and tell the user.
  This needs the onn on the hub's Wi-Fi (a hand step if it is not).
- `setprop debug.privyhub.overlay_in_app ""` (and `overlay_hub ""` if it was set; not planned), each read back empty.
- **The hub:** the sitting's two drop-ins (`overlay-home.conf`, `onn-sampler.conf`) moved to
  `~/privyhub_dropins_off/` (as `overlay-home.conf.overlay_in_app` and `onn-sampler.conf.overlay_in_app`, beside the
  older copies); `systemctl --user daemon-reload`; **one** restart with no game running; read back 22 drop-ins and
  22 lines, neither flag live.
- **The Hub host:** if the user changed it, offered at the close to put back (their step in PrivyHub's settings).
- **The onn's Wi-Fi:** where the user names at the close. **The in-app node's sign-in:** the user may remove that
  device from the overlay's admin page from their phone; the app's own copy (`files/overlay/`) goes only if the user
  asks (F never reads it).
- The Opal is not touched.

## 1. The library and the build (22:02-22:03Z)
- `sha256sum ~/privyhub_toolchains/out/privyoverlay.aar` = `f284d21554aec5ab…` = `overlay/AAR_PIN` (read **first**, 22:02:33Z).
- H = `66794a09`; `git status --porcelain` empty before and after; `sh ./gradlew :app:assembleDebug --offline
  --no-daemon -Pprivyhub.overlayAar=…/privyoverlay.aar`: BUILD SUCCESSFUL (log `~/onn_overlay_work/build.log`).
- `output-metadata.json`: versionName **66794a09** (no "+dirty"), versionCode **382** (above F's 372).
- **The new build** = `PrivyHub/app/build/one_build_66794a09/app-debug.apk`, sha256
  **`18bd7ee15a8d2e67e582168f4681b04b3221700aeefe08c1acc09c97a5973aef`**, **52,928,464 bytes** (recorded 22:03Z,
  before the install). F is 9,848,920: **43.1 MB larger, not the task's "about 17 MB"** — the two `libgojni.so`
  (arm64-v8a 21,942,408; armeabi-v7a 21,074,152) are **stored uncompressed** in the APK (AGP's default for native
  libraries), where the `.aar`'s 16.8 MB is them packed. The onn has 2.8 GB free on `/data`. Not a stop: the build is as
  the task words it; the size is recorded.
- This record was kept outside the tree (`~/onn_overlay_work/`) until after the build, so the build read clean.

## 2. Pre-registered (22:03Z, before any install)
- A draw (`secrets.randbelow(2)`, 22:03:11Z) into `~/onn_overlay_work/drawn_order_2026-12-02.txt`: **S, then I**.
- `onn_overlay_in_app_2026-12-02/onn_overlay_in_app_preregistration.md`, sha256 **`fb55af3acbe8f118…`** (full hash in
  `.sha256` beside it): the parts, the order, what is read, the rule. Not told to the user.

## 3. The install and the property (22:03Z, the onn on the hub's Wi-Fi)
- 22:03:32Z, no game running: `adb install -r` the new build **over F**: "Success". Read back: one path, sha256
  `18bd7ee1…`, 66794a09 / 382; the app's data kept (its settings files still there).
- 22:03:56Z: `setprop debug.privyhub.overlay_in_app 1`, read back `1`. `overlay_hub` not set (the Hub host will be a
  name). Every other `debug.privyhub.*` still empty.
- The onn's system overlay app was **up** at this point (a VPN network over the Wi-Fi in `dumpsys connectivity`);
  on the hub's Wi-Fi the hub's one-label name resolved and answered from the onn.

## 4. The hub (22:04Z)
- No game running (`active` false, `paused` false, no emulator process). The sitting's two drop-ins written:
  `overlay-home.conf` (`[Service]` / `Environment=PRIVYHUB_OVERLAY_HOME_START=1`) and `onn-sampler.conf`
  (`[Service]` / `Environment=PRIVYHUB_ONN_SAMPLER=1`); `daemon-reload`; **one** restart **22:04:05Z**. Active; 24
  drop-ins, 24 `PRIVYHUB_*` lines live, both flags among them; no error in the journal.
- `e3_state --check` 22:04:12Z: `ok` false, as expected for the sitting: the environ lists the two sitting lines
  beside the 22, and `apk` "MISMATCH" (the new build is not the pin). `adb` true, `game_active` false.

## 5. The Hub host (22:05-22:12Z)
- Hand step (22:05Z): change the Hub host to the hub's one-label name (told in chat only), save, back to the menu.
  The user: "Done".
- 22:12:17Z read back: **`hub_host` empty** (the old overlay name gone; the new name not stored). Empty = the
  companion host, a local address. The hub advertises no subnet route over the overlay, so with an address the
  system app could not carry part S (its probe to the local address would go unanswered on the house's Wi-Fi and the
  in-app node would take both parts). Asked once more, with what was read.
- Second ask (22:13Z): the user: "Done". 22:13:55Z read back: `hub_host` = the hub's one-label name (8 characters,
  matched on the hub; not written here). **Changed by the user for the sitting; offered at the close to put back.**
  `files/overlay/` absent (no in-app node started yet: on the hub's Wi-Fi the name answered).

## 6. The house's Wi-Fi and the sign-in
- Hand step (22:14Z): the TV box to the house's Wi-Fi (Settings → Network). The user: "Done". 22:14:44Z: `adb shell`
  from the hub hangs (timeout): the onn is off the hub's network, as expected; from here the sampler is not expected
  to reach it.
- Hand step (22:15Z): the system's overlay app on the TV box off (first worded as "your system overlay app"; the user:
  "No idea what this means"; worded again by the app's name), open PrivyHub, scan the code, approve the new device.
- **The user (22:17Z): "No pairing".** Read on the hub 22:17:38Z: no new device of the app's name in the hub's overlay
  peers; **no request in the companion's server log from any address 22:14-22:19Z** (nothing from the app reached the
  hub on either path); the onn's system-app peer last seen as it went off. The code did not appear / no pairing.
- **Stop (the prompt: the code does not appear = stop and take the way back).** Parts S and I **not run**; no data;
  no verdict.

## 7. Why there was no code (read from the hub, 22:18Z, the onn back on the hub's Wi-Fi)
- Hand step (22:18Z): the TV box back to the hub's own Wi-Fi, the system app left off. The user: "Done". 22:18:34Z
  adb reached it again (the new build, `overlay_in_app` 1).
- `files/overlay/` **exists and is empty** (made 22:16Z): `OverlayRuntime.bringUp` ran (`stateDir.mkdirs()`), but the
  node never wrote its state file, so it never reached its key or the sign-in.
- The onn's log, the app's own process: **three SELinux denials on the `overlay-gate` thread**, 22:16:58Z, 22:17:39Z
  and 22:18:21Z — `avc: denied { bind } … tclass=netlink_route_socket permissive=0 bug=b/155595000
  app=com.safeiot.privyhub`. Android 11 and later refuse an app a netlink route socket; Go's own interface and route
  reads use one. The system's overlay app does not hit this (it reads the interfaces through Android's own API).
  Then "Failed to load source catalog" (22:17:04Z and after): the app fell back to the stored host, the hub's name,
  which the house's Wi-Fi does not resolve.
- **Likely, not shown:** the library's start fails on Android 14 at the network monitor's netlink read, so
  `bringUp` returns `Failed("start_error")` (or a wait error) and the gate falls back to `direct`
  (`overlay_start_error`) with no sign-in shown. The exact why was not read: it goes only into a stream's report,
  and no stream started; the app logs nothing of the node (B288 by design). The B287 tests ran the node on the hub
  (Linux, where netlink is allowed), never on Android. For the next queue: the library needs the interface getter the
  overlay's Android client registers (Android's own interface list instead of netlink), and a test on a device.
- The 12-02 B286 record's "about 17 MB larger" was the packed `.aar`; the APK holds the libraries uncompressed (§1).

## 8. The way back (22:19Z)
- 22:19:12Z, no game running: `adb install -r -d` F (`~/onn_overlay_work/F_app-debug_248b88a4.apk`, its sha256
  `b35e7179…` read again just before): "Success". Read back: one path, sha256 `b35e7179…` (F), 248b88a4 / 372.
  Never an uninstall; the app's data kept (the empty `files/overlay/` among it; F never reads it).
- `setprop debug.privyhub.overlay_in_app ""`: read back empty; every `debug.privyhub.*` empty. `overlay_hub` never set.
- 22:19:27Z, no game running: `overlay-home.conf` and `onn-sampler.conf` moved to `~/privyhub_dropins_off/` as
  `overlay-home.conf.overlay_in_app` and `onn-sampler.conf.overlay_in_app`; `daemon-reload`; **one** restart. Active;
  **22 drop-ins, 22 `PRIVYHUB_*` lines**, neither flag live; no error in the journal. `e3_state --check` 22:19Z:
  `ok` true, preflight `ok` true, `apk` CONFIRMED, 22 lines. The companion, diag and the timer only.
- The sampler wrote no row tonight (no session from the onn while it was on).
- **The in-app node's sign-in:** none happened — no device of the app's name on the overlay; nothing to remove.
- The Opal not touched. Moving it never asked.

## 9. The close (22:28Z)
- Asked in one step where the TV box stays and whether the Hub host goes back. **The user: "Home WiFi with tailscale
  on. Just <the hub's name> is much better".** The onn stays on F (the way back already taken), on the house's Wi-Fi with the
  system's overlay app on; **the Hub host stays the hub's one-label name** (the user's choice, not put back). The pin
  stays F; no suite run (it did not move).
- Check step (22:29Z): PrivyHub opened on the house's Wi-Fi with the system app on, the games list. The user: "Yep
  everything looks as expected". The hub's journal 22:23-22:29Z: 28 answered requests (200), all from overlay
  addresses: the one-label Hub host works through the system's overlay app.
- At the close: 22 lines, F on the onn, every `debug.privyhub.*` empty, the Opal not touched. Nothing adopted;
  nothing committed. Changed in the tree: this record, its pre-registration (and `.sha256`), one `KNOWN_ISSUES`
  insertion.

## Outside git
- `~/onn_overlay_work/` (F's copy, the build log, the draw file, the record's draft, an empty `tmp/`);
  `PrivyHub/app/build/one_build_66794a09/` (the new build, git-ignored); `~/privyhub_dropins_off/overlay-home.conf.overlay_in_app`
  and `onn-sampler.conf.overlay_in_app`. On the onn: the empty `files/overlay/` in the app's data. Nothing deleted.
