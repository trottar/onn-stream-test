---
memory_schema: 1
as_of: 2026-12-03
status: EVIDENCE — session B, queue CN (B301-B304), software only, read line 02:53:27Z, done before 03:45Z. The 60-second check's bar made the onn's own (B301); tonight's in-app stream read against the onn's own (B302); "Use PrivyHub's own connection" as a stored setting, shown in the emulator across a restart (B303); the task rewritten (B304). Nothing adopted; nothing committed; no adb to the onn or the tablet; no device APK built
---

# B301-B304: the check's bar, tonight's stream, the stored setting (2026-12-03)

1. **The bar (B301):** pass = the stream runs (`path: overlay_in_app`, no code, the start from the app node, no picture gap over **2 s**) **and frames shown ≥ the lowest tenth of the onn's own F streams at that length: 79.7 % at 60 s, 80.6 % at 84 s, 82.0 % at 120 s, 79.7 % at the end.**
2. **Tonight (12-03 02:40Z): PASS under it** — 86.3 % at 60 s, 88.1 % at 84 s, 87.6 % at the end; max gap 288 ms. The 90 % bar would have failed **6 of the 7** F streams a minute or longer at 60 s.
3. **The onn's own (F, 248b88a4/372, every report ≥ 60 s):** at 60 s 79.7-89.5 % on the hub's Wi-Fi (6), 90.8 % through the Tailscale app (1, 12-02 21:08Z). Paths from the hub's audit rows (`lan` / `overlay`).
4. **Where the frames go:** the pacer's catch-up drops, **124-664 a minute on every onn stream of a minute or more** (tonight 342), against the 3.6 a minute a 59.94 Hz panel takes by itself (0.1 % of frames). They were in `frame_pace`, not summed with `decoder`.
5. **Tonight's missing ~480 = the pacer's 481** (`frame_pace.dropped_to_catch_up`). Added: `frame_ledger` in the report (every place a frame ends, `unaccounted` last); test `B301FrameLedgerTest` (5) three runs.
6. **B302:** minute 1 tonight 86.0 % against 90.8 % (12-02 21:08Z), minute 2 93.0 % against 98.1 %; arrivals over 50 ms 2.65 / 1.00 % against 1.49 / 0.22 %; loss 0 in both; press to shown p50/p95 82.5/95.7 against 83.8/96.4 ms; the hub's video rate 4.03 against 4.05 Mbps.
7. **The decoder's overflows** (83 in 84 s = 59 a minute; 12-02 21:08Z 22, the hub's Wi-Fi 1-15): the clumpier arrivals with the network clean fit the in-app node's own work on the TV's processor — **likely, not proven** from one 84-s stream (the hub's Wi-Fi streams clump as much: 2.6-2.7 % on 12-01).
8. **B303:** "Use PrivyHub's own connection" beside the Hub host, stored with it, off by default; the property, when set, still decides; `overlay_decided_by` says which. **Shown in the emulator:** ticked in the app's Settings, two restarts, no property — a 69-s stream through the in-app node, direct, `overlay_decided_by: setting`. Tests 5, three runs.
9. **B304:** `handoffs/ONN_OVERLAY_IN_APP_TASK.md` rewritten (fourth try); the third-try text below the line.
10. Nothing adopted; nothing committed; no adb to the onn or the tablet, no device APK; one emulator stream (no save); the Opal untouched; the hub's config unchanged (22 lines).

## B301 — the onn's own frames shown over received

Source: every report from the onn (`device_class` tv) on F (248b88a4 / 372, from 12-01) and since; the values at 60, 84 and
120 s from the 2-s heartbeats (`rendered_frames` / `queued_frames`, the beat nearest the second, within 3 s; the archived
heartbeat logs included); the end from the report (`decoder.rendered_frames` / `decoder.queued_frames`). The path from the
hub's own audit rows (`routing_evidence` of the last token or media session before the report's end: `lan` = the hub's
Wi-Fi, `overlay` = the Tailscale app on the house's Wi-Fi), the address never read out. Script outside the tree:
`~/privyhub_toolchains/tmp/cn_b301_read.py`.

| report (UTC) | path | length | 60 s | 84 s | 120 s | end | pacer drops / min | overflow | stale | max gap ms |
|---|---|---|---|---|---|---|---|---|---|---|
| 12-01 00:40 | hub's Wi-Fi | 23 s | — | — | — | 76.2 | 716 | 9 | 17 | 203 |
| 12-01 00:50 | hub's Wi-Fi | 450 s | 88.5 | 89.8 | 90.9 | 92.2 | 278 | 7 | 19 | 180 |
| 12-01 00:59 | hub's Wi-Fi | 418 s | 89.5 | 89.9 | 90.1 | 92.1 | 276 | 9 | 33 | 115 |
| 12-01 01:23 | hub's Wi-Fi | 8 s | — | — | — | 77.7 | 512 | 15 | 19 | 95 |
| 12-01 01:23 | hub's Wi-Fi | 10 s | — | — | — | 85.0 | 402 | 4 | 16 | 93 |
| 12-02 01:54 | hub's Wi-Fi | 486 s | 83.6 | 85.2 | 86.4 | 89.6 | 365 | 31 | 32 | 249 |
| 12-02 02:04 | hub's Wi-Fi | 373 s | 87.6 | 88.4 | 89.3 | 90.2 | 341 | 20 | 52 | 235 |
| 12-02 03:13 | hub's Wi-Fi | 313 s | 85.0 | 85.6 | 85.9 | 79.7 | 664 | 79 | 72 | 1,565 |
| 12-02 03:30 | hub's Wi-Fi | 354 s | 79.7 | 80.6 | 82.0 | 84.1 | 560 | 24 | 34 | 206 |
| 12-02 21:11 | Tailscale app | 159 s | 90.8 | 93.0 | 94.5 | 95.1 | 124 | 58 | 82 | 174 |
| **12-03 02:41** | **in-app node** (4b78381e / 387) | 84 s | **86.3** | **88.1** | — | **87.6** | 342 | 83 | 59 | 288 |

- **The spread (F, ≥ 60 s, 7 streams):** 60 s 79.7-90.8 %; 84 s 80.6-93.0 %; 120 s 82.0-94.5 %; end 79.7-95.1 %. The three
  under 60 s (8-23 s) read 76-85 % at their end: the start's own drops, so a check is read at 60 s or later.
- **What the pacer takes by itself:** a 60 fps stream into the 59.94 Hz panel fills the pacer by one frame every ~16.7 s:
  `rate_drops_expected_per_min` 3.6 = 0.1 % of frames. Every onn stream dropped 34-185 times that (124-716 a minute): the
  catch-up after frames come out of the decoder in clumps (`max_waiting` 5-7 against a target of 1 + 1).
- **The bar:** the lowest tenth by nearest rank — with fewer than ten streams at a length, the lowest of them: **79.7 % at
  60 s, 80.6 % at 84 s, 82.0 % at 120 s, 79.7 % at the end** (a stream of 60 s or more). The gap bound: **no picture gap
  over 2 s** (`decoder.max_output_gap_ms` and `shown_pace.max_gap_ms` under 2,000; `pauses_over_2s` 0) — over the onn's
  worst on F (1,565 ms, the lossy 12-02 03:13Z stream). Pass = the path `overlay_in_app`, no code, the start from the app
  node, the gap bound, and frames shown at or over the bar at the length read.
- **Tonight under it: PASS** (86.3 ≥ 79.7 at 60 s; 88.1 ≥ 80.6 at 84 s; 87.6 ≥ 79.7 at the end; max gap 288 / 300 ms).
  Under the old 90 % it failed, as 6 of the 7 F streams would have at 60 s.

### Between received and shown (tonight: 5,033 received, 4,407 shown)

| place | counter | tonight |
|---|---|---|
| the app's queue, full: the oldest taken out | `decoder.queue_overflow_drops` | 83 |
| the queue full twice: the new one refused | (none; in `dropped_frames` only) → **`frame_ledger.queue_rejected`** | 0 (dropped 83 = overflow) |
| bigger than the codec's input buffer | (none; in `dropped_frames` only) → **`frame_ledger.input_too_big`** | 0 |
| in the queue or held by the feed loop at the end | (none) → **`frame_ledger.waiting_before_codec`** | not read |
| inside the codec at the end | `decoder.codec_in_flight` → `frame_ledger.in_codec` | 1 |
| out of the codec too late to show | `decoder.stale_output_drops` | 59 |
| **dropped by the pacer to catch up** | `frame_pace.dropped_to_catch_up` (not with `decoder`) → **`frame_ledger.pacer_dropped`** | **481** |
| waiting in the pacer at the end | (none) → **`frame_ledger.pacer_waiting`** | 1 (4,891 in − 4,409 − 481) |
| released by the pacer, the release threw | (none) → **`frame_ledger.release_failed`** | 2 (released 4,409, rendered 4,407) |
| shown | `decoder.rendered_frames` | 4,407 |

Summed: 4,407 + 83 + 1 + 59 + 481 + 1 + 2 = 5,034 against 5,033 (the old counters were not read at one instant). The new
`frame_ledger` block (app `streaming/FrameLedger.kt`; the decoder's `ledger()`) reads them together and ends with
`unaccounted`; a stream with every counter holding reads 0 (the test's paced stream with clumps: exactly 0).

## B302 — tonight against 12-02 21:08Z (the Tailscale app on the house's Wi-Fi, F)

| minute | frames shown / received | arrivals (last packet) over 50 ms | shown over 50 ms | lost (heartbeats) |
|---|---|---|---|---|
| 1 (tonight / 12-02) | **86.0 / 90.8 %** | 2.65 / 1.49 % | 2.81 / 1.61 % | 0 / 0 |
| 2 (tonight to 83 s / 12-02) | **93.0 / 98.1 %** | 1.00 / 0.22 % | 1.71 / 0.39 % | 0 / 0 |
| 3 (12-02 only) | — / 97.7 % | — / 0.23 % | — / 0.47 % | — / 0 |

- Whole streams (tonight / 12-02): queue overflows 83 / 58 (59 / 22 a minute); stale drops 59 / 82 (42 / 31 a minute);
  pacer drops 481 / 328 (342 / 124 a minute); max output gap 288 / 174 ms; max feed delay 211 / 142 ms; max codec time
  267 / 229 ms; loss 37 (at the end, after the last heartbeat; 10 recovered by FEC, 0 unrecoverable) / 0; press to
  shown p50 / p95 82.5 / 95.7 against 83.8 / 96.4 ms (10 and 33 presses); the press's uplink and downlink stages p50 8.8
  against 5.7 ms each; the hub's video rate 4.03 against 4.05 Mbps (`node_read.py`: 698 / 683 KB/s with FEC and audio).
- **Beyond one short stream each:** both start lower and climb (minute 1 is the worst minute in every onn stream above);
  tonight's minute 2 sits where 12-02's minute 1 did. The difference is in the arrivals' clumps (about twice as many over
  50 ms) and what follows from them (overflows, pacer drops), not in loss, the hub's rate or the press's time.
- **What a 7-minute part would need to show to call the in-app node as good:** frames shown per minute from minute 2 on at
  or over the Tailscale app's own (≥ 97 % on 12-02's) — or, read against the hub's Wi-Fi streams, at or over their
  lowest tenth (82 % at 120 s); arrivals over 50 ms within 1.5× the other part's; no more overflows a minute than the
  other part; press to shown p95 within 10 ms.
- **The overflows with the network clean:** the app's input queue holds 4 frames (`INPUT_QUEUE_CAPACITY`); a clump of
  arrivals over 4 while the codec is not taking input overflows it. Tonight every video packet went: the onn's Wi-Fi →
  the node's WireGuard decrypt and its own network stack in the app's process (Go, generic code on 32-bit ARM: no assembly
  for its cipher there) → a loopback UDP write → the app's receive socket, about 600 packets a second, on the same four
  cores as the decoder's feed. That fits "the in-app node's own work": the arrivals clump more with no loss and the same
  hub rate. Not proven: the hub's own Wi-Fi streams on F clump as much (2.6-2.7 % over 50 ms, 12-01), and one 84-s
  stream is one sample. **What would lower it without a device:** in the library — fewer pauses (the Go runtime's GC set
  less often: `debug.SetGCPercent` higher or a memory limit; `GOMAXPROCS` 2 so it never takes all four cores), the
  forwarder's two goroutines for video handing packets on without the extra copy; in the app — the decoder's feed and the
  receiver threads at display priority (`THREAD_PRIORITY_URGENT_DISPLAY` / `_AUDIO`; today the default), and an input
  queue of 8 so a clump is absorbed (its drops move to the pacer, which drops whole decoded frames, not references). Each
  is a change for its own sitting; none made here.

## B303 — "Use PrivyHub's own connection"

- `OverlayInApp.decide(property, setting)`: the property set (anything but empty) decides exactly as before (`2`
  measure, `1`, `0` or anything else off); not set: the setting on = value `1`; off = F's behaviour (the library never
  loaded: `overlayInApp` false, no gate, no report key). Stored as `overlay_own_connection` in `privyhub_settings` (the Hub
  host's own store), so a restart keeps it. The settings dialog: a check box right after the Hub host, saved on Save.
  The menu reads it at each use (the dialog can change it); the stream screen once at its start.
- The report: `overlay_decided_by` = `property` or `setting`, beside `path` / `path_why`.
- Tests: `B303OwnConnectionSettingTest` (5) three runs; `B288OverlayInAppTest`'s one line on the old `lazy` read moved to
  the new one.
- **Shown in the emulator (03:03-03:15Z, under queue CM's rules for it):** test APK x86_64 `85c9799a…` (the working tree,
  `3a1871fd+dirty` / 388, library `8c173f0e…`), `install -r` over CM's (the node's sign-in kept). Every
  `debug.privyhub.*` read empty before and after each restart.
  1. Off, no property: the app as F — no overlay line in its log, the menu "Companion unreachable" (CM's made-up
     companion name).
  2. **Ticked in the app's own Settings and saved** (the stored file: `overlay_own_connection` true). The dialog's Save
     sits below the emulator's 720-px screen: the box and Save were tapped with the display's density lowered for that
     step only (reset after). The Hub host set to the hub's own name first, as on the onn (from a variable; not written).
  3. **Restart 1:** the setting still stored; the gate ran on it alone: `start path=direct why=lan_answered` — in the
     emulator the hub's name answers locally, so value `1`'s rule takes the direct path, as it should.
  4. The Hub host changed in the settings file to the hub's name + `.local` (local, never answers in the emulator; its
     first label still names the hub) — the stand-in for the onn with the Tailscale app off. **Restart 2:** no property;
     the app opened, `start path=overlay_in_app why=lan_silent`, `state=ready`; the menu "Connected" through the node's
     loopback after one Refresh (its first load ran before the node was up: below).
  5. **The stream (03:13:29Z), GAMES → SNES → a title, from the app's menu:** `stream start path=overlay_in_app
     why=lan_silent conn=direct` 4.1 s after the launch; 69 s; frames 4,127, shown 4,102; lost 0, unrecoverable 0;
     press to shown p50 48 ms; 6 presses reached the hub; "Don't Save", the game ended. **The raw report:**
     `debug_properties` empty, `path` overlay_in_app, `path_why` lan_silent, **`overlay_decided_by` setting**,
     `overlay_conn_start` / `overlay_conn` direct, no `overlay_fail`; **`frame_ledger`** received 4,128 = overflow 5 +
     in codec 2 + stale 18 + rendered 4,102 + **unaccounted 1** (the emulator's class has no pacer; one frame between two
     counters' reads or held by the codec).
  6. The emulator off 03:15:18Z, its adb server stopped. Left in the emulator's app: the setting on, the Hub host
     `<hub>.local`, CM's companion name; its node still signed in.

## Tests
- New, three runs each: JVM `B301FrameLedgerTest` 5, `B303OwnConnectionSettingTest` 5 — 0 failures.
- The old suites once: the whole JVM suite (it holds every test that reads the changed files): **487 tests, 0 failures**
  (477 + the 10 new; `B288OverlayInAppTest`'s one line moved).
- **Found:** with the setting on, the menu's first load ran before the node was up ("Companion unreachable" until
  Refresh). The property's path starts the node the same way; whether the onn showed it tonight is not in its record.

## Redact check
Searched this record, the task, the KNOWN_ISSUES insertions, the status line, the done file and the git-status log for the
hub's and the onn's addresses (IPv4, the overlay's 100.64/10, IPv6), MACs, the SSIDs, the overlay names, the pad ids in
the heartbeats, the game ids and titles, paths under `games/`, keys and sign-in links. Result in the done file.
