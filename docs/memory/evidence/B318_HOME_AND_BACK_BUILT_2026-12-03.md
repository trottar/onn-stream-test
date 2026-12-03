---
memory_schema: 1
as_of: 2026-12-03
status: EVIDENCE — session B, queue CQ (read line 20:19:19Z). B318 (the hub's half, PRIVYHUB_RETURN_KEYFRAME=1) and B319 (the app's half) built with tests; B320's twenty returns run on the live path WITHOUT the flag (the test companion could not be reached by the emulator's app: below); B321's four small things built; B322 not written (the twenty did not all pass). Nothing adopted; nothing committed
---

1. **Twenty returns, the live path, no hub flag (the app's half alone): 17 back by themselves, 1 by one RESUME, 1 pressed again before it could be judged, 1 ended with the code and then RESUME showed a frozen picture** — never black; one frozen. With the hub's half on: **not shown** (no test companion the app could reach).
2. **B318, the hub's half** (`companion/return_keyframe.py`, two hooks in the recovery, one wire in the plugin; absent = today, nothing imported): inside a held pause, a returning client (a heartbeat with picture age −1 and nothing shown, its keyframe request, or its packets back after ≥ 1 s away) gets one encoder restart at the recovery's next tick (≤ 250 ms), again every 3 s at most while it still shows nothing, 4 a pause; nothing for a client showing pictures or outside a pause; the game stays paused until its ready. A `return_keyframe` row each (wake, attempt, method, wake→restart ms). Tests 18, three runs.
3. **B319, the app's half:** a decoder built after a return gives way only after 1.5 s with nothing shown, 3 times a return at most (12-03's 60 resets were one per in-band parameter set); `decoder_resets` counts real resets. At the bound: "Could not bring the game back. Code: resume_no_picture" on the stream screen, then on the menu **until dismissed, with RESUME and OK** (RESUME opens the stream again). Found on the way: with no picture there is no paused frame, so the menu had **no RESUME** at all — the message's own RESUME fixes that. The report's `resume_watch.code` = 1. JVM 8 + B307's 11, three runs.
4. **The kinds** (Home 2-7.7 s away; the app's own pick-up 0.55-0.8 s, the driver's read 3.1-5.2 s): steady 3 + 1 by RESUME (picture 3.1 s after it); during a stall 4; across the hub's handover (`stall_handover_v2` in each) 4; 0.6 s after a return (where B318's restart would run; on the live hub none runs) 4; twice in ten seconds 2 + 1 not judged + **1 code → RESUME → frozen** (the report: 1,483 frames in, 0 shown — the case B318 is for).
5. **The test companion** (scratch root, own HOME and logs, the live lines + the flag; started and stopped by me, gone at the end): reached by the hub itself on port 18765 and 48101, **never by the emulator's in-app node** (8765 on the same setup connected in about 45 s): the overlay lets the app's node reach only the hub's own ports. Inside a private user + network namespace (its own 8765) the emulator never delivered the redirected video to the app (qemu's socket dropped every packet). Stopped at the 40-minute bound.
6. **B321:** the menu's line is one word — "Connected: PrivyHub" (shown), "Tailscale" or "Wi-Fi" (tests only); the frame ledger sums the stream's decoders (shown: 3 decoders, `unaccounted` 1); `e3_state`'s report is the newest of the build the onn's newest heartbeat names; the overlay-home row's words name B305's three cases. Tests: JVM 4, hub 5, three runs.
7. **Tests:** new — hub 18 + 5, JVM 12 (+ B307's 11, the B306 / B309 / B310 test's 4, B301's 5, updated), three runs, 0 failures; the whole JVM suite once **519, 0 failures**; 63 old hub suites covering a changed file + `test_e1_remote` + `e1_suite --self-test` + `diag_check` / `trip_check` once: all pass but `b71_disc_swap` (the same failure at HEAD, CO) and `step_in_place` (failed once, passed on the rerun).
8. **Not done:** B320 with the flag on; RESUME after the code shown working in every case (once frozen without the flag); B322 (not written). The direct "Wi-Fi" line not shown in the emulator.
9. **Rules kept:** no config, flag or drop-in of the live hub changed; no live unit restarted; no adb to the onn or the tablet; no device APK (three x86_64 test builds, the emulator only); no sudo, no nft; the Opal untouched; nobody playing before each run; every game ended "Don't Save" or by the test hub's own stop; the emulator off 21:54Z, its settings and properties as before.
10. Nothing adopted; nothing committed.

## B320 — how it was run
- **The driver** (`~/privyhub_toolchains/tmp/cq_home_live.py`, CO's with a menu walk and the new message): nobody playing read first; the
  SNES list's first title from the app's menu (title never written); Home by key, back by the launcher; after each measured return
  the heartbeats' frames (30 more = picked up), else the stream screen gone (= the code; then the message's RESUME and the same read).
  Ended with END and Don't Save. Runs 21:05-21:20Z on test build `18e890da…` (x86_64).
- **Before RESUME was in the message** (test build `ea5189b7…`, 20:57-21:04Z): 2 back by themselves, then 2 codes — the message
  shown and dismissed with OK, but the menu showed NOW PLAYING with SAVE / LOAD / END and no RESUME (no paused picture to carry it).
- **The hub's rows** in those runs (the live recovery log): `stall_handover_v2` in every handover cycle; v2's own `encoder_restart`
  only in the frozen case (21:18:53Z, 21:19:06Z), before the app's goodbye.

## The test companion (B320's first 40 minutes)
- A copy of the tree's `companion/`, the SNES folder, RetroArch and its settings (no saves, states or slot files), the pairing
  folder, under `~/privyhub_toolchains/tmp/cq_hub/` with its own HOME; started by `cq_hub_run.py` with its own control port; the
  scratch config pointed at RetroArch unpacked from its AppImage (the namespace cannot mount it). Its env: the live companion's
  twenty-two lines + `PRIVYHUB_RETURN_KEYFRAME=1` (`return_keyframe_config` read, not ignored); in the namespace the identity and
  audio-codec lines left out (the direct path has neither). Launches worked; streams started; no app request ever arrived on 18765
  or 48101. The emulator got a test property `debug.privyhub.test_control_port` (absent = 8765, today) for the node's control
  forwarder; cleared at the end.
- Gone: its processes (companion, media server, three unpacked RetroArch runs), the namespace; ports 18765 / 48101 free.
