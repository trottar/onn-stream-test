---
memory_schema: 1
as_of: 2026-12-03
status: EVIDENCE — session A, with the user, the onn, 2026-12-03 02:32-02:43Z. handoffs/ONN_OVERLAY_IN_APP_TASK.md (queue CM's third-try text, B300) run in its order. §4's 60-second check NOT PASSED on the written bar (frames shown 87.6 % of received, bar 90 %); everything else in §4 held (path overlay_in_app, no code, direct, the start from the app node). No part run; no pre-registration; no drop-in; no restart. The way back done: F back, the property cleared, 22 lines. Nothing adopted; nothing committed
---

# ONN OVERLAY IN APP, the third try (2026-12-03): the stream ran, the 90 % bar missed

1. **§4's verdict: NOT PASSED** — frames shown **4,407 of 5,033 received = 87.6 %**, under the task's 90 %. The rest
   held: `path: overlay_in_app`, `path_why: measure`, **direct** at start and end (`overlay_conn_start` / `overlay_conn`),
   no `overlay_fail`, no code on the TV, the launch and the stream's start **from the onn's app node** (compared in memory).
2. **The first stream through the in-app node on the onn:** started 02:40:25Z, ended with "Don't Save" by 02:42Z
   (report 84.4 s). `node_read.py` at ~0:35 and ~1:06: "online, direct", 698 and 683 KB/s from the hub. No SELinux denial.
3. **The new build:** `4b78381e` / 387, sha256 `19045f7a951089c6…`, **18,867,713 bytes**, `lib/armeabi-v7a/` only,
   library `8c173f0e…` = its pin. Installed over F (5 s); **not kept** (the stop's way back).
4. **Not run:** the parts, the pre-registration and draw, the sitting's drop-ins and restart. **The rule's verdict: none.**
5. Loss: 37 packets lost, 10 recovered by FEC, 0 unrecoverable groups, 0 late or reordered; the host's late frames 0.
6. The decoder (`c2.realtek.video.avc.decoder`): 83 queue-overflow drops, 59 stale-output drops, max output gap 288 ms,
   99 spikes over 50 ms. Not a stall: pictures came all the way.
7. **For Cowork (not acted on):** the onn's own streams on F over the last days read under 90 % too (of 93 onn reports
   ≥ 2,000 frames since 11-01: median 99.6 %, **12 under 90 %**, among them 12-02 02:04-03:30Z at 79.7-90.2 %). The bar,
   taken from the emulator (99.5 %), may be above what the onn shows on any path. Not compared like for like.
8. **The way back:** F (`b35e7179…`) with `install -r -d` over the new build, 02:42:47Z: "Success", one path, 248b88a4 / 372;
   `overlay_in_app` read back empty, every `debug.privyhub.*` empty. The hub untouched: **22 drop-ins, 22 lines**,
   `e3_state --check` ok, APK CONFIRMED.
9. **Where the onn was left:** F, the house's Wi-Fi, the Tailscale app on, the Hub host the hub's name; the in-app node's
   device (12-03 00:51Z) stays on the overlay, its copy in the app's files. The close's question not asked (§4's stop).
10. Nothing adopted; nothing committed; the Opal not touched; no KNOWN_ISSUES line (§4's stop names none).

## 1. Before anything (02:32-02:33Z, 2026-12-03)
- 02:32:18Z: outside 02:45-05:30Z; the ~50-minute sitting can end before 03:45Z. Hub clock date 2026-12-03 (no file of that name yet).
- `git status --short` empty at HEAD `4b78381e` (queue CM committed); `PrivyHub/overlay/AAR_PIN` holds `8c173f0e…`.
- `evidence/B297_OVERLAY_STREAM_PROOF_2026-12-03.md` sha256 `e53326ee…` = the task's.
- Active: `privyhub-companion`, `privyhub-diag`, the `privyhub-session-review.timer` only. No game running (`active` false, `paused` false).
- **The companion's lines: 22** (22 drop-ins, 22 `PRIVYHUB_*` live; `PRIVYHUB_HOME_TRIAL` among them; neither
  `PRIVYHUB_OVERLAY_HOME_START` nor `PRIVYHUB_ONN_SAMPLER`). `e3_state --check`: `ok` true, `apk` CONFIRMED.

## 2. Where the onn was (read, not changed; 02:33Z)
- §2: the onn's own peer entry (the one adb reaches over the overlay; not an app node) Online true — held in memory only.
  adb over the overlay: `get-state` device, the only adb device.
- F: one path, sha256 `b35e7179…`, 248b88a4 / 372; every `debug.privyhub.*` empty; ABI list `armeabi-v7a,armeabi`;
  uptime 3.98 days. The Tailscale app running. The Hub host (`hub_host`) the hub's one-label name (matched on the
  hub, not written); `files/overlay/` present (12-02's sign-in kept). Two app nodes on the overlay, both offline:
  12-03 00:51Z (the onn's) and 01:05Z (the emulator's).

## 0. The way back (written 02:34Z, before any change)
- **F's APK:** `~/onn_overlay_work3/F_app-debug_248b88a4.apk` (a copy of 12-02b's copy), sha256
  `b35e7179c9664dc3bb8ce82300f015d53c7aab5a7800f4f5ef02acab54d2a5ff` (read 02:33:43Z, = the pin). Back =
  `adb install -r -d` F **over** the new build, over the overlay path; read back one path, `b35e7179…`, 248b88a4 / 372.
  **Never an uninstall.** `-d` refused = stop and tell the user.
- `setprop debug.privyhub.overlay_in_app ""` (`overlay_hub` not planned), read back empty.
- **The hub:** if the sitting's drop-ins went in, `overlay-home.conf` and `onn-sampler.conf` moved to
  `~/privyhub_dropins_off/` (as `….overlay_in_app_c`); `daemon-reload`; **one** restart with no game running; 22 drop-ins,
  22 lines read back. If they never went in: nothing to do on the hub.
- **The in-app node's device** stays on the overlay; the user may remove it from the Tailscale admin page; its copy in
  the app (`files/overlay/`) stays. The Opal is not touched.

## 3. The library and the build (02:33-02:34Z)
- `sha256sum ~/privyhub_toolchains/out/privyoverlay.aar` = `8c173f0e15aac338…` = `overlay/AAR_PIN` (read first, 02:33:43Z).
- H = `4b78381e`; `git status --porcelain` empty before and after; `sh ./gradlew :app:assembleDebug --offline
  --no-daemon -Pprivyhub.overlayAar=…/privyoverlay.aar -Pprivyhub.abi=armeabi-v7a`: BUILD SUCCESSFUL in 13 s (incremental;
  log `~/onn_overlay_work3/build.log`). versionName **4b78381e** (no "+dirty"), versionCode **387**.
- **The new build** = `PrivyHub/app/build/one_build_4b78381e/app-debug.apk`, sha256
  **`19045f7a951089c6921e3adc29b65e3e2e4b2875a9f21036ce17fc1ac0046000`**, **18,867,713 bytes** (the task's "about
  18.9 MB"). `unzip -l`: only `lib/armeabi-v7a/` (`libgojni.so` 21,094,736 bytes). Written 02:34Z, before the install.

## 4. The install and the property (02:34-02:35Z)
- §2 read before: the onn's peer Online true. To the user: "I am putting a new PrivyHub on the TV. It takes about two
  minutes; nothing to do."
- 02:34:38Z, no game running: `adb install -r` the new build **over F**, over the overlay path: "Success" (5 s). Read back:
  one path, `19045f7a…`, 4b78381e / 387.
- `setprop debug.privyhub.overlay_in_app 2`, read back `2`; `overlay_hub` not set. `files/overlay/` kept (12-02's sign-in).
  App log cleared 02:34:47Z.

## 5. §4, the 60-second check (02:35-02:42Z)
- §2 read before (Online true). To the user: "Please open PrivyHub on the TV and start a normal game — no need to load a
  save. Play for one minute; I will tell you when to stop." **No sign-in code shown; no phone step.**
- The app's log (`PrivyHubOverlay`, redacted copy `~/onn_overlay_work3/app_overlay_log_redacted.txt`, 11 lines):
  02:39:57Z `start path=overlay_in_app why=measure`, `route given=true gateway=true`, 02:40:00Z `state=ready conn=relayed`;
  02:40:25Z `state=ready conn=direct`, **`stream start path=overlay_in_app why=measure conn=direct`**; no `code=` line,
  no `fail` line. 02:41:47Z the menu's own start again (`conn=direct`). No `avc: denied` in the log.
- The hub: `launch` 02:40:22Z and `native-stream-start` 02:40:28Z both **from the onn's app node** (the 00:51Z one;
  compared in memory with its overlay addresses).
- `python3 -I PrivyHub/overlay/node_read.py` at 02:40:56-02:41:01Z ("online, direct, 698 KB/s", exit 0) and, with
  `--gap 20`, 02:41:14-02:41:34Z, ending ~1:09 into the stream ("online, direct, 683 KB/s", exit 0). The emulator's
  app node offline.
- 02:41:3xZ to the user: "Thank you — please go back to the PrivyHub menu and choose Don't Save." 02:42:04Z `active` false.
- **The raw client report** (`logs/games/decoder_sessions/native_decoder_20261203_024152_387.json`): app 4b78381e,
  `debug.privyhub.overlay_in_app` 2; `path` overlay_in_app, `path_why` measure, `overlay_conn_start` direct,
  `overlay_conn` direct, no `overlay_fail`; duration 84,434 ms; video frames 5,033, decoder queued 5,033,
  **rendered 4,407 (87.6 %)**, shown_pace frames_shown 4,408; decoder dropped 83 (queue overflow 83), stale output
  drops 59, max queue depth 4, max codec in flight 10, max feed delay 211 ms, max output gap 288 ms, spikes >50 ms 99,
  >250 ms 4; lost packets 37, FEC recovered 10, unrecoverable groups 0, gap holds 11, hold timeouts 1, late or reordered 0;
  host `fec_pacing.late_frames` 0. Where the other ~480 unshown frames went is not in the report's counters.
- **Not passed** (the written bar, frames shown ≥ 90 % of received). To the user, one sentence: the test did not
  reach the bar; we stop tonight and the TV goes back as it was, about five minutes, nothing to do.

## 6. The way back (02:42-02:43Z)
- §2 read before (Online true); no game running. F's copy read again (`b35e7179…`). 02:42:47Z `adb install -r -d` F over
  the new build: "Success"; one path, `b35e7179…`, 248b88a4 / 372. Never an uninstall.
- `setprop debug.privyhub.overlay_in_app ""`: read back empty; every `debug.privyhub.*` empty.
- The hub: no drop-in went in, no restart (companion up since 12-03 00:56:59Z); 22 drop-ins, 22 `PRIVYHUB_*` lines read back;
  `e3_state --check` ok true, APK CONFIRMED. `git status --short`: only this record.

## Outside git
- `~/onn_overlay_work3/` (F's copy, the build log, the record's draft, the redacted app log, an empty `tmp/`);
  `PrivyHub/app/build/one_build_4b78381e/` (git-ignored). Nothing deleted.
