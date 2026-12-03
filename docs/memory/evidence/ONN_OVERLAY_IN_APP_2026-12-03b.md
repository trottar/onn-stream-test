---
memory_schema: 1
as_of: 2026-12-03
status: EVIDENCE — session A, with the user, the onn, 2026-12-03 05:38-06:35Z. handoffs/ONN_OVERLAY_IN_APP_TASK.md (queue CN's fourth-try text, B304) run in its order. §4 PASSED on the onn's own bar (direct); both parts run (I then S); the rule NOT SHOWN (condition 3: S's late frames have no halves to read). At the close the user chose "1": the new build 6b7a1d66 / 389 STAYS with PrivyHub's own connection, kept by the app's stored setting (shown: overlay_decided_by setting), the property cleared, the Tailscale app on the onn switched off by the user; the pin moved (three places, three suites green). The sitting's drop-ins out, 22 lines. Nothing committed
---

# ONN OVERLAY IN APP, the fourth try (2026-12-03b): passed, both parts, the in-app node kept by the user's choice

1. **§4's verdict: PASS on the onn's own bar** — frames shown **84.2 % at 60 s** (bar 79.7 %) and **83.25 % at the end**
   (74.6 s; bar 79.7 %); max gaps 232 / 417 ms (bound 2 s); `path: overlay_in_app`, `measure`, `overlay_decided_by:
   property`; **direct** at start and end; no code; the launch and start from the app node. `frame_ledger.unaccounted` **1**.
2. **Pre-registered** `d348252b1261a670…` (05:44Z, before any part); **drawn order I, then S**.
3. **Part I (in-app node, 538 s): "smooth"** (verbatim "Smooth, only a handful of one off hiccups"; asked once: "Smooth").
   Shown 95.0 %; arrivals over 50 ms 0.69 %; loss after FEC 0.0 / min; unrecoverable 0.0 / min; late frames 11.82 / min;
   press to shown p50 / p95 86.5 / 112.1 ms; CPU (whole TV box) median 275.7 % of a core; direct a minute in.
4. **Part S (Tailscale app, 591 s): "frame drops"** (verbatim "Frame drops, it was not constant but definitely noticeable
   and occasional input lag increases it felt like"). Shown 95.6 %; arrivals over 50 ms 0.49 %; loss after FEC 0.30 / min;
   unrecoverable 0.10 / min; late frames 5.08 / min; press to shown 73.6 / 103.9 ms; CPU median 268.1 % of a core.
5. **The rule: NOT SHOWN.** (1) line: I smooth, S frame drops — holds; (2) CPU 275.7 ≤ 268.1 + 10 — holds; (3)
   unrecoverable 0.0 ≤ 0.10 holds, **late frames I 11.82 against S 5.08 (worse by 6.74 / min): S's two halves not
   readable** (the report gives totals only; the heartbeats carry no late-frame count) — not shown.
6. Both parts: start rung 4000 (the floor); the hub read neither as at home (`overlay_home.at_home` false, why `not_upstream`).
7. **No code** on the TV at any point; no SELinux denial in the app's log.
8. **The close: the user's "1"** — the new build stays; `overlay_in_app` cleared; the user ticked **"Use PrivyHub's own
   connection"** (presses counted on the onn's screen first) and **switched the Tailscale app off**; one short stream
   (50 s): `overlay_decided_by: setting`, `path: overlay_in_app`, `lan_silent`, direct, shown 91.1 %, no property.
9. **The pin moved** to `cb1500bc…` (`tools/e1_suite.py`, `tools/c3_l4_nft_night.py`, its test); `e1_suite --self-test`,
   `test_c3_l4_nft_night` (33), `test_e1_remote` (21) green. The sitting's drop-ins out, one restart, **22 lines**.
10. **Where the onn is:** 6b7a1d66 / 389, the house's Wi-Fi, the Tailscale app **off**, the stored setting on, every
    `debug.privyhub.*` empty. **The hub can no longer reach the onn's adb** (it went through the Tailscale app):
    `e3_state --check` now reads `adb` false, `apk` MISMATCH (unread), `ok` false. Nothing committed; the Opal not touched.

## For Cowork (not acted on)
- **`e3_state` and every adb read of the onn** (the sampler, installs, the APK check) went through the Tailscale app; with
  it off they cannot reach the onn. The check will read `ok` false until that is settled.
- **The high start for the onn on the house's Wi-Fi** is a line for Cowork to have adopted, not done here (the user keeps
  playing over the house's Wi-Fi; tonight both parts started at the floor rung, 4000).
- **The settings window overflows the onn's screen:** the user: "Interface is off screen now" — Cancel / Save sit below
  the TV's edge (they still work by the counted presses). On the onn, opening Settings also brought up the keyboard on
  the first field (one Back closes it).
- **The rule's condition 3** cannot be read for late frames without a per-minute late-frame count (not in the heartbeat).
- **The short stream under the setting** showed 67 queue overflows in 50 s (80 / min), against part I's 3.3 / min and
  §4's 103 / min: the start's minute is the clumpiest in every stream so far.
- **The user saved to slot 1 at the end of both parts** (SAVE, 05:55:00Z and ~06:07Z), though asked to choose Don't Save;
  part S loaded the save written at the end of part I. Their own save; nothing else written.
- Part S's session row has no start rung or path (the review's keeper did not match it); read from the shadow log and
  the hub's `remote_config` row instead.

## 1. Before anything (05:38Z, 2026-12-03)
- 05:38:06Z: after the nightly window (outside 02:45-05:30Z; the user's "Try again" at 12:38 am Eastern; at 03:38Z this
  prompt was answered with the window's sentence only). The ~50-minute sitting ends well before the next 02:45Z.
- `git status --short` empty at HEAD `6b7a1d66` (queue CN committed); `PrivyHub/overlay/AAR_PIN` holds `8c173f0e…`.
- Active: `privyhub-companion` (up since 12-03 00:56:59Z), `privyhub-diag`, the `privyhub-session-review.timer` (and the
  media mount, not a unit of ours). No game running (`active` false, `paused` false); `e3_state --check` ok, APK CONFIRMED.
- **The companion's lines: 22** (22 drop-ins, 22 `PRIVYHUB_*` live; `PRIVYHUB_HOME_TRIAL` among them; neither
  `PRIVYHUB_OVERLAY_HOME_START` nor `PRIVYHUB_ONN_SAMPLER`).

## 2. Where the onn was (read, not changed; 05:38Z)
- §2: the onn's own peer entry (the one adb reaches over the overlay; not an app node) Online true, in memory only; adb
  over the overlay `device`, the only adb device.
- F: one path, `b35e7179…`, 248b88a4 / 372; every `debug.privyhub.*` empty; uptime 4.1 days; the Tailscale app running;
  the Hub host (`hub_host`) the hub's one-label name (matched on the hub, not written); no `overlay_own_connection`
  stored; `files/overlay/` present (12-03 00:51Z's sign-in).

## 0. The way back (written 05:39Z, before any change)
- **F's APK:** `~/onn_overlay_work4/F_app-debug_248b88a4.apk` (a copy of the third try's copy), sha256
  `b35e7179c9664dc3bb8ce82300f015d53c7aab5a7800f4f5ef02acab54d2a5ff` (= the pin). Back = `adb install -r -d` F **over**
  the new build, over the overlay path; read back one path, `b35e7179…`, 248b88a4 / 372. **Never an uninstall.** `-d`
  refused = stop and tell the user. F ignores a stored `overlay_own_connection` (none is stored now).
- `setprop debug.privyhub.overlay_in_app ""` (`overlay_hub` not planned), read back empty.
- **The hub:** if the sitting's drop-ins went in, `overlay-home.conf` and `onn-sampler.conf` moved to `~/privyhub_dropins_off/`
  (as `….overlay_in_app_d`); `daemon-reload`; **one** restart with no game running; 22 drop-ins, 22 lines read back.
  If they never went in: nothing on the hub.
- The in-app node's device stays on the overlay (the user may remove it from the Tailscale admin page); its copy in the
  app's files stays. The Opal is not touched.

## 3. The library and the build (05:38-05:39Z)
- `sha256sum ~/privyhub_toolchains/out/privyoverlay.aar` = `8c173f0e15aac338…` = `overlay/AAR_PIN` (read first, 05:38:49Z).
- H = `6b7a1d66` (queue CN: the frame ledger, the stored setting); `git status --porcelain` empty before and after;
  `sh ./gradlew :app:assembleDebug --offline --no-daemon -Pprivyhub.overlayAar=…/privyoverlay.aar -Pprivyhub.abi=armeabi-v7a`:
  BUILD SUCCESSFUL in 16 s (log `~/onn_overlay_work4/build.log`). versionName **6b7a1d66** (no "+dirty"), versionCode **389**;
  the dex carries `frame_ledger`, `overlay_decided_by`, `overlay_own_connection`.
- **The new build** = `PrivyHub/app/build/one_build_6b7a1d66/app-debug.apk`, sha256
  **`cb1500bcfa8e51314ac75f0fa33b8ec09240c8dc0d5c1a8286b22f14b4b55bd8`**, **18,871,541 bytes**; `unzip -l`: only
  `lib/armeabi-v7a/` (`libgojni.so` 21,094,736 bytes). Written 05:39Z, before the install.

## 4. The install and the property (05:40Z)
- §2 read before (Online true); no game running. To the user: "I am putting a new PrivyHub on the TV. It takes about two
  minutes; nothing to do." 05:40:03Z `adb install -r` the new build **over F**: "Success" (6 s); one path, `cb1500bc…`,
  6b7a1d66 / 389. `setprop debug.privyhub.overlay_in_app 2`, read back `2`; `overlay_hub` not set; no
  `overlay_own_connection` stored (the setting off); `files/overlay/` kept. App log cleared 05:40:11Z.

## 5. §4, the 60-second check (05:40-05:43Z)
- §2 read before. No sign-in code; no phone step. The app's log: 05:41:29Z `start path=overlay_in_app why=measure`,
  `route given=true gateway=true`, `state=ready conn=relayed`; **05:41:53.6Z `state=ready conn=direct`, `stream start
  path=overlay_in_app why=measure conn=direct`**; no `code=` or `fail` line; no `avc: denied`.
- The hub: `launch` 05:41:50Z and `native-stream-start` 05:41:56Z **from the onn's app node** (signed in 00:51Z; compared
  in memory). `node_read.py --gap 28` 05:42:31-05:42:59Z (ending ~65 s in): "online, direct, 684 KB/s", exit 0.
- "Don't Save"; 05:43:28Z `active` false. **The raw report** (`native_decoder_20261203_054311_027.json`): 6b7a1d66,
  property `2`; `path` overlay_in_app, `path_why` measure, `overlay_decided_by` property, `overlay_conn_start` /
  `overlay_conn` direct, no `overlay_fail`; 74,634 ms; queued 4,441, rendered 3,697 = **83.25 %**; the heartbeat at
  60.5 s: 3,041 / 3,611 = **84.21 %**; `decoder.max_output_gap_ms` 232, `shown_pace.max_gap_ms` 417, `pauses_over_2s` 0;
  `frame_ledger`: received 4,453, overflow 129, waiting 3, in codec 2, stale 121, pacer dropped 496, rendered 3,701,
  **unaccounted 1**; lost 2 (after the last heartbeat), FEC recovered 9, unrecoverable groups 1, late / reordered 0.
  **PASS** (a report between 60 and 84 s: the 60-s bar, 79.7 %). Went straight on to the parts without asking.

## 6. Pre-registered, the hub's line (05:44Z)
- Draw `secrets.randbelow(2)` 05:44:02Z → **I, then S** (`~/onn_overlay_work4/drawn_order.txt`).
- `~/onn_overlay_work4/prereg/onn_overlay_in_app_d_preregistration.md`, sha256
  **`d348252b1261a670a50548ad796b3c8ad9063d585c7df1c78045d4132b8b25b3`** (`.sha256` beside it): the order, the reads, B295's
  rule unchanged, "late frames" = the review's `stale_per_min`, a measure not read = not shown. Not told to the user.
- To the user: "The hub restarts — about a minute; the TV may say the hub is away." No game running: `overlay-home.conf`
  and `onn-sampler.conf` written; `daemon-reload`; **one** restart 05:44:46Z; active; 24 drop-ins, 24 lines, both flags
  live; no error in the journal; `e3_state --check` `ok` false as expected (24 lines; APK the new build).

## 7. Part I — the in-app node (05:45-05:55Z)
- §2 read before; property `2` (read back). To the user: start a normal game, load save 1 with SAVE / LOAD, play until
  12:55 am (Eastern).
- The app: 05:45:53.9Z `start path=overlay_in_app why=measure`, `state=ready conn=direct`, `stream start … conn=direct`.
  The hub: `launch` and `native-stream-start` (05:45:52 / 05:45:56Z) from the onn's app node; `load-state` slot 1.
  `node_read.py --gap 40` 05:46:15-05:46:55Z (a minute in): "online, direct, 691 KB/s", exit 0.
- End: `save-state` slot 1 at 05:55:00Z (the user's SAVE), `stop` 05:55:01Z. The user's line: "Smooth, only a handful of
  one off hiccups" (mixed: asked once) → **"Smooth"**.
- **The raw report** (`native_decoder_20261203_055454_163.json`): property `2`; overlay_in_app, measure, property,
  direct → direct, no `overlay_fail`; 538.0 s; rendered 30,650 / queued 32,257 = **95.02 %**; per minute 91.5, 95.0, 94.1,
  93.8, 96.3, 96.2, 96.7, 95.8 %; max gaps 124 / 150 ms, `pauses_over_2s` 0; overflows 30 (**3.3 / min**); stale 106;
  `frame_ledger` received 32,260 = overflow 30 + waiting 3 + stale 106 + pacer dropped 1,470 + rendered 30,651,
  **unaccounted 0**; lost 0, FEC recovered 30, unrecoverable 0, late / reordered 0; host late frames 0.
- **The table** (`session_review.py ingest --settle-min 0` into `~/onn_overlay_work4/sessions_copy.jsonl`): played yes,
  1 pad; path `remote-direct` (the hub's `remote_config`: `overlay_home.at_home` false, why `not_upstream`, direct true);
  arrivals (last packet) over 50 ms **0.69 %**; loss before / after FEC 3.36 / **0.0** a minute; unrecoverable **0.0** a
  minute; late frames **11.82** a minute (106); press to shown p50 / p95 **86.5 / 112.1 ms** (119 presses), downlink
  7.5 ms; start rung **4000** (the floor), no climb (the shadow log proposed 5000 from 05:49Z, not acted); shown over
  50 ms 0.95 %; thermal 0; no low-memory kill.
- **The sampler** (32 rows, 0 errors): PrivyHub p50 170.9 %, everything else p50 105.3 % (p90 110.4; "the system" 80.9);
  the whole box a minute: 284.0, 284.4, 267.1, 266.6, 281.1, 280.9, 274.4, 275.7, 275.6 → **median 275.7 %** of a core.

## 8. Part S — the Tailscale app (05:55-06:08Z)
- No game running; §2 read; `setprop … 1` read back `1` (05:55:41Z). To the user: "I am setting up the second part —
  about three minutes. Please stay on the PrivyHub menu." The user asked whether the Tailscale app should have been
  connected: told yes, in both parts. To the user: start a normal game, load save 1, play until 1:07 am.
- The app: 05:57:37.6Z `start path=overlay_system why=lan_answered_through_vpn`, `node stopped (another path chosen)`,
  `stream start path=overlay_system …`. The hub: `launch` 05:57:23Z from the app node (the menu, before the stream
  screen stopped it), `native-stream-start` 05:57:41Z **from the onn's Tailscale app**; `load-state` slot 1.
- End: `save-state` slot 1 (the user's SAVE), `stop`; 06:08:18Z `active` false. The user's line: "Frame drops, it was not
  constant but definitely noticeable and occasional input lag increases it felt like" → **"frame drops"** (clear; not asked).
- **The raw report** (`native_decoder_20261203_060730_405.json`): property `1`; `path` overlay_system, `path_why`
  lan_answered_through_vpn, `overlay_decided_by` property, no `overlay_conn` (not the node's path), no `overlay_fail`;
  590.8 s; rendered 33,876 / queued 35,421 = **95.64 %**; per minute 92.9, 97.9, 96.9, 96.7, 95.4, 96.0, 95.8, 96.6, 94.0 %;
  max gaps 97 / 150 ms, `pauses_over_2s` 0; overflows 13 (**1.3 / min**); stale 50; `frame_ledger` received 35,422 =
  overflow 13 + stale 50 + pacer dropped 1,480 + rendered 33,879, **unaccounted 0**; lost 3, FEC recovered 73,
  unrecoverable 1, late / reordered 0; host late frames 0.
- **The table** (`~/onn_overlay_work4/sessions_copy2.jsonl`): played yes, 1 pad; the row's path and start rung empty
  (the review's keeper unmatched); the hub's `remote_config` row: `remote-direct`, `overlay_home.at_home` false, why
  `not_upstream`; the shadow log: start rung **4000** (the floor), **climbed to 5000 at 06:00:57Z** (acted) and to 5500 at
  06:07:01Z (the minutes table); arrivals over 50 ms **0.49 %**; loss before / after FEC 7.72 / **0.30** a minute;
  unrecoverable **0.102** a minute; late frames **5.08** a minute (50); press to shown **73.6 / 103.9 ms** (170 presses),
  downlink 5.8 ms; shown over 50 ms 0.76 %; thermal 0; no low-memory kill.
- **The sampler** (36 rows, 0 errors): PrivyHub p50 118.1 %, everything else p50 148.5 % (p90 156.1; "the system" 75.2,
  "another app" 48.4 — the Tailscale app carrying the stream); the whole box a minute: 255.8, 264.7, 263.5, 269.3, 266.9,
  271.5, 278.7, 275.6, 257.4, 273.9 → **median 268.1 %** of a core.

## 9. The rule (as pre-registered)
1. I's line ("smooth") no worse than S's ("frame drops"): **holds**.
2. I's whole-box CPU median 275.7 ≤ S's 268.1 + 10 = 278.1: **holds** (by 2.4).
3. Unrecoverable a minute: I 0.0 ≤ S 0.102: holds. Late frames a minute: I 11.82 against S 5.08 — I worse by 6.74;
   **S's two halves cannot be read** (the report gives `stale_output_drops` as one total; the heartbeat has no
   late-frame count; the minutes table has none): **not shown.**
**Verdict: NOT SHOWN** — by the rule the in-app node stays behind its property; nothing adopted by the rule. (The close
below is the user's own choice, as the sitting's prompt sets it.)

## 10. The close (06:08-06:35Z)
- The question in one step (1 the new build with PrivyHub's own connection; 2 the new build with the Tailscale app; 3 back
  as before tonight). **The user: "1".**
- 06:23:13Z, §2 read, no game running: `setprop debug.privyhub.overlay_in_app ""`, every `debug.privyhub.*` read back empty.
- To the user: "The hub restarts — about a minute; …". No game running: both drop-ins moved to `~/privyhub_dropins_off/`
  (`….overlay_in_app_d`); `daemon-reload`; **one** restart 06:23:17Z; active; **22 drop-ins, 22 lines**, neither flag live.
- **The presses counted on the onn's own screen** (06:24-06:27Z, told to the user first; read by `dumpsys` / `uiautomator`,
  no picture): PrivyHub opened from the hub (`monkey` launcher intent); D-pad keys sent by the hub moved the focus to SETTINGS
  and opened the window; the keyboard came up on its first field (one Back closed it; nothing typed); from the first
  field **Down 3 → the box**, **Down 3 → Cancel, Right 1 → Save**; closed with Cancel (nothing saved; the Hub host read back
  unchanged). Focus left on SETTINGS.
- The hand step, said with the counts. The user: "Interface is off screen now. Saved" (a photo of the ticked box; not
  kept). Read on the onn: `overlay_own_connection` **true**, the Hub host unchanged, the property empty. The app's log:
  `start path=overlay_system why=lan_answered_through_vpn` — with the Tailscale app up, the setting (value 1's rule) takes
  the Tailscale app's path.
- So the one more hand step (§6's "the Tailscale app on or off", the user's choice needing it): "switch it off". The user:
  "Off". 06:32Z: the onn's own peer offline; the app node online, direct.
- **The short stream (06:33:19Z):** the user: "Connected to 127.0.0.1 (i.e., local) now instead of privyhub" (told: the
  expected sign of PrivyHub's own connection); then "Done, played nicely". `launch` and `native-stream-start` from the app
  node; `load-state` slot 1 (the user's); `stop` (no save). **The raw report** (`native_decoder_20261203_063408_873.json`):
  `debug_properties` **empty**, `path` overlay_in_app, `path_why` **lan_silent**, **`overlay_decided_by` setting**, direct →
  direct, no `overlay_fail`; 50.1 s; 2,725 / 2,991 = 91.11 %; max gaps 196 / 100 ms; overflows 67; stale 43; ledger
  unaccounted 0; lost 0, recovered 3, unrecoverable 0. **The setting decided, as §6 asks.**
- **The pin moved** (the user's "1"): `cb1500bcfa8e51314ac75f0fa33b8ec09240c8dc0d5c1a8286b22f14b4b55bd8` in
  `tools/e1_suite.py` (`EXPECT_APK`), `tools/c3_l4_nft_night.py` (`ADOPTED_APK_SHA256`) and `tools/test_c3_l4_nft_night.py`,
  each with its note. `e1_suite --self-test` OK; `test_c3_l4_nft_night` 33 OK; `test_e1_remote` 21 OK.
- 06:34:54Z: 22 drop-ins, 22 `PRIVYHUB_*`; `privyhub-companion`, `privyhub-diag` active; `e3_state --check`: `adb` false,
  `apk` MISMATCH (the onn not reachable: the Tailscale app off), `ok` false.
- **The onn left:** 6b7a1d66 / 389 (`cb1500bc…`), every `debug.privyhub.*` empty (a restart of the TV box would clear a
  property; none is set — the choice is in the stored setting, which a restart keeps), the setting on, the house's Wi-Fi,
  the Tailscale app off, the Hub host the hub's name; the in-app node signed in (12-03 00:51Z).
- No KNOWN_ISSUES line (no failure of §6's check). The Opal not touched.

## Outside git
- `~/onn_overlay_work4/` (F's copy, the build log, the draw, the pre-registration and its hash, two table copies, the
  helper scripts `onn_up.py`, `start_from.py`, `part_raw.py`, `part_cpu.py`, `part_row.py`, `focus.py`, `uidump.py`, the
  record's draft, `tmp/` with two raw app logs and a UI dump); `PrivyHub/app/build/one_build_6b7a1d66/` (git-ignored, the
  build now pinned); `~/privyhub_dropins_off/*.overlay_in_app_d`. Nothing deleted.
