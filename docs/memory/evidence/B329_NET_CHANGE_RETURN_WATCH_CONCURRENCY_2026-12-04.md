---
memory_schema: 1
as_of: 2026-12-04
status: EVIDENCE — session B, queue CS (B329-B331; read line 06:46Z). B329 built (library and app) and shown in the emulator; B330 built and its forty returns counted; B331 read and its bench written, not run. Nothing adopted; nothing committed; nothing installed on the onn or the tablet
---

1. **B329, the hub's rows:** in both of the tablet's silences the path was direct before, read **relayed** at the next minute's sample inside the silence (22:35:18Z, 03:37:18Z), and was direct again a minute later. The pads and video came back after 36.3 s and 21.0 s. The 56 s at 03:31-03:32Z was the heartbeats alone (HTTP, held): the video and pads ran on, direct, with nothing lost.
2. **B329, why:** on Android the node's own network monitor polls only **every 10 minutes**. Upstream (`net/netmon/polling.go`) expects the app to tell it, and the overlay's own Android client does, on every lost / available / link / capabilities change (`NetworkChangeCallback.kt` → `onAndroidNetworkChanged` → `netMon.InjectEvent()`). Ours gave the node its interfaces once, before the start, and never told it again.
3. **B329, built:** the app registers Android's network callback, as upstream does (INTERNET + NOT_VPN), while the in-app node runs. Every change is told at once: the interfaces, the default route, and the node's monitor woken. While a stream is up, the node pings the hub every 2 s at the overlay's own layer. Each change gets a log line (`net change kind=… n=…`, no address) and counts in the report. Library `8e45a2be…` (built twice, the same hash; the pin moved). Tests: Go 6 new (the package's 22 with them), JVM 6 (with B288's 28), three runs each.
4. **B329, shown (emulator, mid-stream, through the in-app node, direct), the seconds from the network back to the path again** (before = the committed build, after = this one; five each):
   - all networks taken away for 5 s (airplane mode): 1.2-2.3 s before, 1.8-3.3 s after;
   - the address moved (Wi-Fi ⇄ mobile): 0.5-1.9 s before, 0.3-1.8 s after;
   - the Wi-Fi radio off for 5 s, the only network: 4.0-6.8 s before, 4.3-5.8 s after (its own reconnect included).
5. **B329, what that means:** the emulator never had the tablet's problem. Its networks leave through this hub's own NAT, so the hub found it again within seconds with or without the fix. All 57 changes were told within a tenth of a second (the report's `overlay_net_changes` 57). Whether that shortens the tablet's 21-36 s is **unshown without the tablet**. The bar is the Tailscale app: 34 streams, no stall.
6. **B330, built:** the return's watch stays up until the picture has run 5 s with no 1 s gap, on a return and on a RESUME. A picture that stops inside that goes the same way as none: a keyframe asked, the decoder reset (up to 3 times), then the code with RESUME and OK. In ordinary play, frames arriving with none shown for 2 s are handed to the same watch; before this, the app did nothing about it. `debug.privyhub.decoder=software` (absent = today). JVM 9, three runs.
7. **B330, the returns (the live hub, no hub flag; four of each kind):**
   - **Software decoder (`debug.privyhub.decoder=software`): 20 of 20 by themselves**, every start clean, no code.
   - **Hardware decoder:** 14 by themselves, and 2 not yet moving 2 s after a first press, whose second press then came back by itself. 1 by one RESUME, 1 by a second RESUME, and 1 picture that stopped inside its run: the watch gave the code 15 s after the stop and one RESUME brought the picture in 2.6 s (the driver read the code as the next return's, so #3 and #4 are one incident). Two starts stuck before any return were ended and counted apart.
   - **None frozen with nothing to press, none black.**
8. **B330, what is left: the emulator's own hardware decoder.** On the software decoder every return came back by itself. On the hardware one the stops and codes came back, and the same decoder stuck after B329's network changes on the old build: frames kept arriving and none were shown, until the hub gave up. The onn's own decoder is the sitting's to show.
9. **B331:** the list and the door are below. The bench is `handoffs/CONCURRENCY_BENCH_TASK.md`, written, not run. The hub holds one game today: launching another title ends the first, and no device is ever told "full".
10. **Kept to the rules:** the hub's stalls left two recovery saves of their own (06:59:35Z, 07:23:28Z) when the emulator's decoder stuck. Both were removed with the app's own Discard. No SAVE pressed, no slot 1-3 written. No adb to a real device.

## B329 — the hub's rows (handheld rows; the overlay samples once a minute at :18; no endpoint kept)
- **12-03, 37 s:** direct at 22:31:18-22:34:18Z (far end behind the house's public address, ping 9-13 ms). The last on-time heartbeat came at 22:34:53.7Z, the pads stopped at 22:34:55.7 and the hub paused at 22:34:56.8. **22:35:18: relayed.** The pads were back at 22:35:32.0 (a 36.3 s gap), followed by 17 held heartbeats inside 0.2 s. The hub resumed (recovering 36,478 ms), paused again on output silence, and the user quit at 22:35:44.9. 22:36:18 direct; the next two streams were direct with 0 lost.
- **12-04, 23 s:** direct from the start (03:35:19Z). The last on-time heartbeat came at 03:37:04.9, the pads stopped at 03:37:06.8 and the hub paused at 03:37:07.8. **03:37:18: relayed.** The pads were back at 03:37:27.8 (21.0 s), the hub resumed at 03:37:30.3 (21,894 ms), and it was direct at 03:38:18. The WAN row says "direct, 0 changes": it reads the path only when a heartbeat arrives.
- **12-04, 56 s heartbeats:** relayed 03:31:00-01, direct from 03:31:07. Heartbeats 10-49 were held 03:31:22-03:32:18 and up to ~100 s late. In each, the video ran (picture age under 75 ms, loss flat at 7), with no pad gap and no pause. Only the heartbeat posts stalled.
- **Not kept:** per-peer path history, endpoints, the hub's overlay daemon journal, and any log of the app's node (now `net change` lines and the report's counts).

## B329 — upstream (tailscale-android 1.106.3-tcd47bbd27-gec244c7a1, tailscale.com v1.106.3) and ours
- **Upstream:** `registerNetworkCallback(INTERNET, NOT_VPN)`. On each callback it picks the default network again and publishes (interface, gateway, DNS) when that changed. Go sets the gateway and route interface and calls `netMon.InjectEvent()`, so the monitor re-reads the interfaces at once. On a major change the engine rebinds its sockets and re-STUNs, so every peer's path is found again (magicsock).
- **The mapping between packets:** the engine's own disco heartbeat, every 3 s while a peer's session is active (45 s idle), on both. Upstream adds no wake lock or Wi-Fi lock; its VPN service keeps the process up.
- **When the far end moves:** WireGuard roams on the first authenticated packet from the new address; disco pings and the relay find the direct path again.
- **Ours before:** the interfaces and route once, at the start. On Android the monitor's poll is 10 min (`polling.go`: "We'll have Android notify the link monitor").
- **Ours now:** the callback above, every change told; `HoldPath` (a disco ping to the hub every 2 s while streaming, `overlay_path_pings` / `_fails` in the report). A change that alters nothing told (the signal's strength alone) is counted, not told.
- The emulator could take away all networks (airplane mode), move the address (Wi-Fi off / on with mobile data on), and turn the Wi-Fi radio off and on (mobile data off). It cannot put the radio to sleep, roam between access points or change the gateway alone.

## B330 — the details
- **The bounds:** the run is 5 s with no gap of 1 s (`RESUME_RUN_MS`, `RESUME_GAP_MS`). After a stop: a keyframe at 1.5 s, the decoder may give way after 1.5 s with no new frame (up to 3 a return), and the code at 15 s.
- **In play** (`PlayWatch`): 2 s of no frame shown while 10 or more were queued. Before B330 nothing in the app answered this: the hub paused on `client_stall` and restarted its encoder, and a stuck decoder stayed stuck. The B329 run on the software decoder used it 4 times after network changes (`stuck_in_play` 4, 12 decoder resets), and each came back by itself.
- **The report:** `resume_watch` gains `held`, `stopped_in_run` and `stuck_in_play`; `decoder_forced: "software"` when the property is set.
- **Builds (x86_64, the emulator only, from the working tree on the new pin):** `faf78ee7…` (B329 alone) and `e152c2a1…` (B329 + B330, 19,632,164 bytes). The "before" was proof 3's `aa3e4dd1…`.
- **Runs:**
  - the hardware twenty 07:42-08:04Z; the software twenty 08:04-08:19Z;
  - each run ended with END → Don't Save;
  - the property was set only for the software twenty, cleared after; the emulator is off and its adb server stopped.

## B331 — one hub, several devices (read only, from the source)
| holds one today (smallest first) | to hold two |
|---|---|
| RetroArch's command port (already new per launch) | one per session object |
| the audio capture (a sink per process) | one audio streamer and port per session |
| save slots, per game file | two different games fine; the same game on two devices clashes: a game belongs to one session |
| the recovery index (one for the hub) | one per session or device |
| the ports (48100/48101/48102/48110, fixed in hub and app) | a second set handed out at setup |
| the encoder (one ffmpeg; a new start stops the old) | one stream manager per session; two hardware encode sessions unmeasured |
| the captured screen (one window on the one 1920x1080 display) | a bigger framebuffer or a second display |
| the relay (one far end; its pacing thread in the companion) | one per session; both share the companion's interpreter |
| the pads (four virtual pads, one client) | four more per session, named apart, RetroArch pointed at its own |
| the ladder and the link-drop recovery (one state each; the guide's deferral reads it) | one per stream, a shared uplink budget, "any stream live" |
| the game's state: one process, `active_game`, `_paused`, one emulator and stream manager per plugin | a session map keyed by device (the biggest job) |
| "who is playing": launching another title ends the running game; the same title moves to the new device | ownership per device; no silent takeover |
| `active` / `game` in the status call, the app's menu and stream screen | a list; `active` = this device's game |
| the heartbeat log, the sampler, the review's live check; 21 tools and 12 test files read `active` | a session key on each row; `active` kept as "any game" |
- **Already serves several at once:** the control API, the media range server with its media gate and per-device tokens, the guide's cached index, the covers. Live TV plays on the device.
- **The game wins (today → the rule):**
  - **The guide's grabs:** the deferral and idle priority are built but not adopted (`PRIVYHUB_EPG_DEFER_WHILE_STREAMING`, `PRIVYHUB_EPG_GRAB_PRIORITY=idle`). The rule: adopt both, with "any stream live".
  - **The 16:37Z review and the weekly update check:** nice 19, idle I/O, skipped under a fresh heartbeat. The rule: check again between items and stop.
  - **A second device's menus and art, and a video read from the same disk:** the range server and rescans run at the companion's priority. The rule: low CPU and disk priority, and rescans put off while a stream is live.
- **The door:** `CAPABILITY_MODEL.md` §6 and `capability_probe.py` `concurrency()` say only "second activity yes / no" (MemAvailable ≥ 2 GiB), and nothing enforces it.
  - The door for games would be the launch action, before it ends the live game; for videos, the media gate's check. Menus and live TV are never refused.
  - The device would see: "The hub is already running two games. End one to start this."
