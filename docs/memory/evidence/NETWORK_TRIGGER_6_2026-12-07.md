1. **Missed router pings, this run beside runs 1 / 2 / 3 / 4 / 5:** stage 0 nothing **0** (0 / 0 / 0 / 0 / 0); **stage 1 the emulator and the app 39 — the first time ever** (0 / 0 / 0 / 0 / 0), from 18:43:02Z, while the emulator booted, then one every 2-18 s on the menu; stage 2 the game **49 before the loss** (34 / 53 / 62 / 98 / 40). Besides: 1 at the probe's very first ping (18:26:49Z) in the wait, 1 after the emulator's end (18:54:35Z). **The different cable did not stop the misses; they came earlier than ever.**
2. **A LOSS, 28 s into the game:** the router silent 18:47:17-32Z and 18:47:35-44Z (13:47:17-32, 13:47:35-44 local), lookups failing (8.0 s) from **18:47:27Z**; the probe called it at **18:47:48Z (13:47:48)** ("lookups failing 20 s") and ended the emulator (18:47:48.2-49.2Z); the router and relay answered at **18:47:49.2Z**, lookups at **18:47:51.2Z (13:47:51)** — again the same second as the emulator's end. **Then, with the router and lookups answering, the hub's overlay read offline and its relay down from 18:48:50Z to 18:51:50Z (13:48:50-13:51:50, 19 reads, 3 min) — by this run's rule a second loss (relay down 60 s), which the probe does not call once one is called; it came while the hub's paused game went out over the card.** The hub then held the game paused (its saves in item 8); left as it was, still so at 18:58:38Z.
3. **The card: 1000 Mb/s full duplex, flow control RX on / TX on (start and end). NO link drop this run:** carrier changes 26 on every one of 1,908 one-second reads (18:26:49-18:58:37Z); they were 24 at the end of run 5, so the cable change made one down/up; tx_dropped 95 → 111 also between the runs, steady all this run. rx_missed **0**. rx_errors **128 at 18:26:26Z, 145 at 18:59Z (+17): 8 with the card idle** (5 in the wait, 18:29:59-18:38:49Z, the hub's held game not crossing the card; 3 in 18:50:40-18:57:50Z), **0 in stages 0 and 1** (133 throughout, misses or not), 1 at the 18:47 burst, 7 while the hub's paused game went out over the card (18:47:54-18:50:30Z), 1 at the 18:58 burst.
4. **ExpressVPN bursts (owner seen each time, root's `expressvpn-service`):** **18:36:04-06Z (13:36:04-06)**, ~960, in the wait, no miss; **18:47:02-07Z (13:47:02-07)**, only ~664 closed sockets (its usual ~960 not reached), **in the middle of the misses** (18:47:02, :04, :06 missed) **and ~10 s before the router's 16-s silence**; **18:58:04-06Z (13:58:04-06)**, ~962, no miss. The 39 misses of stage 1 (18:43:02-18:46:30Z) came with no burst (19-24 public connections).
5. **Every miss, UTC (local, UTC−5):** 18:26:49 (13:26:49); 18:43:02-06, 18:43:10, :28, :45, :47, :49, :53, 18:44:09, :15, :17, :29, :31, :39, :45, :47, :53, :55, 18:45:03, :07, :09, :17, :23, :29, :37, :41, :47, :51, :53, :58, 18:46:04, :12, :18, :22, :28, :30 (13:43:02-13:46:30); 18:46:38, :40-41, :45, :47-48, :50, :52, :54, :56, :58-47:00, 18:47:02, :04, :06, :08, :10, :12, :14, **18:47:17-32 (16 s), 18:47:35-44 (10 s), 18:47:46-48** (13:46:38-13:47:48); 18:54:35 (13:54:35). Every one a 1-s timeout, none a quick "no route".
6. **The game:** the hub offered its automatic save from run 5 ("The stream was lost at 13:08 and … was saved automatically", Resume / Copy to slot 1-3 / Discard / Not now); **Discard** at 18:47:11Z (your allowance). The app showed no Start Fresh choice after it: it went straight to "Stabilizing game…" — the hub's launch call (18:47:13Z) carried no save to load; the game played from 18:47:20Z. **The Discard removed the recovery index, the `.recovery` state and its picture; nothing else.**
7. **Before the run, the wait:** the hub still held run 5's game (active, paused) at 18:26:26Z; **it ended it by itself at 18:38:55.9Z ("ended after link loss", no error)**, 32 min after the emulator vanished and 30 min after its own recovery save; it wrote no file at that end. The limit ran from 18:39:24Z. The guard: started first, ended normally ("the guard changed nothing"). The self-heal watcher wrote **one row: 18:49:31Z (13:49:31) "doubtful" — router yes, lookups yes, relay no** (dry run).
8. **Saves — beside the Discard, all written by the hub itself for the emulator's game:** slot 9 (`.state9`) and its picture at **18:47:48Z**; slot 0 (`.state`) and its picture, a new `.recovery` state and picture and the recovery index at **18:49:49Z** (2 min after). Slots 1-3 of every game and their pictures, the index, PS2 slot 8 and its `.backup`, your copies: **unchanged**.

---
memory_schema: 1
as_of: 2026-12-07
status: EVIDENCE — session A, under _cowork_prompt.txt (a short replay of NETWORK_TRIGGER_5 with the cable between the hub and the router replaced by the user; still the router's other LAN port; the router's own watcher started by the user). Not a proof. The read line came at 18:26:20Z (13:26:20 local), outside the one closed time (16:30-16:45Z). The hub held run 5's game; the guard's wait until the hub ended it (18:38:55.9Z); the 30-minute limit from 18:39:24Z (to 19:09:24Z). On HEAD ededc1b6; `git status --short` showed only `_cowork_prompt.txt`. No real device played or watched at the first read (the one other online peer idle) or during the run. Stages 0-2 ran; the loss came in stage 2. No sudo, no nft, the router untouched and not logged into, no adb to any real device, nothing installed on one, no build (the test build was there), no source file edited, nothing reverted, stashed, reset, checked out or committed.
---

Times are UTC (the hub's clock) with the hub's local time (Eastern, UTC−5) beside them. Addresses are named by kind only. In this run "peer2" is the overlay's label for the emulator's own node; the other android peer was idle and relayed throughout.

## Read before anything (18:26:26Z, 13:26:26 local)

- `/usr/sbin/ethtool -a eno1`: Autonegotiate on, RX on, TX on, RX negotiated on, TX negotiated on.
- Link: 1000 Mb/s, full duplex, auto-negotiation on, link detected.
- Carrier changes **26** (up 13, down 13) — 24 at the end of run 5.
- `ethtool -S`: rx_errors **128**, rx_missed **0** (123 / 0 at the end of run 5).
- The hub's game: active, paused (run 5's, its owner the emulator).
- At the end (18:59Z): RX on, TX on; 1000 Mb/s full; carrier changes 26; rx_errors 145; rx_missed 0.

## How the run was watched

- **The guard** (`tools/proof_guard.py`): `start --limit-min 46` at 18:26:3xZ (the 15-min wait plus the 30-min run; the companion's lines before: 27), `watch` under `setsid` (its real pid checked). Registered with their real pids: the probe, the side sampler, the 15-s connection counter, the 1-s connection watcher, the emulator. Beaten at each stage; its own `wait` used for the hub's game, the stages and the after-watch. Ended by my `end`: "the proof ended itself; the guard changed nothing" at 18:59:03Z. It never fired. The companion's lines after: 27.
- **The probe**: run 5's, with one addition: **the card's carrier-change count and carrier state on every 1-s line** (read from the card's own counter each second). Probe, side sampler (5 s), 15-s counter and 1-s connection watcher all ran from 18:26:49Z (before the wait, so before stage 0) to 18:58:38Z. No logcat capture.

## The run log

| time Z (local) | what |
|---|---|
| 18:26:26 (13:26:26) | the reads above; the hub holds run 5's game, active and paused |
| 18:26:3x (13:26:3x) | the guard started; no real device in use |
| 18:26:49 (13:26:49) | the probe, samplers and watchers started and registered; the wait |
| **18:38:55.9 (13:38:55)** | **the hub ended the held game by itself ("ended after link loss", no error)**; seen ended at 18:39:24Z; no save file written |
| 18:39:40 (13:39:40) | stage 0 NOTHING (3 min) |
| 18:42:44 (13:42:44) | stage 1: the emulator booted (11 s), registered 18:43:05; the app opened 18:43:05; only "Connected" on screen — one REFRESH 18:43:28 brought the menu |
| 18:43:36-18:46:39 (13:43:36-13:46:39) | 3 min on the menu |
| 18:46:39 (13:46:39) | stage 2: GAMES > SNES > the same game > Launch on Companion |
| 18:47:11 (13:47:11) | the hub's recovery offer for that game; **Discard** |
| 18:47:13-20 (13:47:13-20) | the app straight to "Stabilizing game…"; the hub's launch (no save to load), the stream ready 18:47:20 |
| **18:47:48.2 (13:47:48)** | **LOSS called** (lookups failing from 18:47:27.1); the probe ended the emulator (`emu kill` rc 0, gone in 1.0 s) |
| 18:47:49.2 / 18:47:51.2 (13:47:49 / 13:47:51) | router and relay back / lookups back |
| 18:47:48-18:49:49 (13:47:48-13:49:49) | the hub: slot-9 save on the silence (18:47:48.6), paused (18:47:49.3), "gave up, saved" (18:49:49.6) |
| 18:47:49-18:58:38 (13:47:49-13:58:38) | the after-watch: no emulator, the hub's game left paused |
| 18:58:38-18:59:03 (13:58:38-13:59:03) | the end: `emu.sh stop`, its adb server ended, the watchers stopped, hashes, the guard ended |

## The stages

| stage | from - to Z (local) | router misses (runs 1 / 2 / 3 / 4 / 5) | longest | lookups over 1 s / failed | relay down | link changes; rx_errors; rx_missed | public TCP | the emulator's path |
|---|---|---|---|---|---|---|---|---|
| wait (the hub holds run 5's game) | 18:26:49-18:39:40 (13:26:49-13:39:40) | 1 (the probe's first ping) | 1 s | 0 / 0 | 0 | 0; 128 → 133; 0 | 12-23; **960 at 18:36:04-18:37:0x (a burst)** | — |
| 0 nothing | 18:39:40-18:42:44 (13:39:40-13:42:44) | 0 (0 / 0 / 0 / 0 / 0) | — | 0 / 0 | 0 | 0; 133; 0 | 13-19 | — |
| 1 the emulator and the app | 18:42:44-18:46:39 (13:42:44-13:46:39) | **39** (0 / 0 / 0 / 0 / 0) | 5 s (18:43:02-06Z) | 1 / 0 (1.8 s at 18:43:05Z) | 0 | 0; 133; 0 | 15-24 | direct → the hub's own (LAN) |
| 2 the game | 18:46:39-18:47:49 (13:46:39-13:47:49) | **49** (34 / 53 / 62 / 98 / 40) | **16 s (18:47:17-32Z)**, then 10 s (18:47:35-44Z) | 3 / 3 (8.0 s: 18:47:27, :35, :43Z) | 0 | 0; 133 → 134; 0 | 18-101 before the burst; **~664-772 from 18:47:05Z (the burst, then the trouble)** | direct → the hub's own (LAN), to the end |
| after the emulator | 18:47:49-18:58:38 (13:47:49-13:58:38) | 1 (18:54:35Z) | 1 s | 0 / 0 | **18:48:50-18:51:50Z, 19 reads in a row (the hub's overlay read offline)** | 0; 134 → 145; 0 | 13-58 outside the bursts; **962 at 18:58:04Z (a burst)** | gone |

## The card's traffic (the side sampler, 5 s before each line; a line per minute, per 10 s in stage 1, per 5 s around the loss)

"public TCP" is the 1-s watcher's last count.

| time Z (local) | stage | card out / in packets (kB out / in) | card rx_errors | overlay out / in packets | public TCP |
|---|---|---|---|---|---|
| 18:26:54 (13:26:54) | wait | +98 / +94 (16 / 19) | 128 | +3963 / +4 | 23 |
| 18:27:04 (13:27:04) | wait | +56 / +55 (8 / 7) | 128 | +3960 / +2 | 23 |
| 18:28:04 (13:28:04) | wait | +56 / +54 (5 / 5) | 128 | +3961 / +2 | 17 |
| 18:29:04 (13:29:04) | wait | +76 / +73 (7 / 8) | 128 | +3959 / +4 | 16 |
| 18:30:04 (13:30:04) | wait | +48 / +46 (4 / 4) | 129 | +3962 / +2 | 19 |
| 18:31:04 (13:31:04) | wait | +44 / +46 (4 / 4) | 129 | +3960 / +2 | 15 |
| 18:32:04 (13:32:04) | wait | +48 / +50 (4 / 4) | 130 | +3952 / +2 | 13 |
| 18:33:04 (13:33:04) | wait | +70 / +67 (25 / 10) | 130 | +3959 / +2 | 12 |
| 18:34:04 (13:34:04) | wait | +63 / +59 (6 / 5) | 131 | +3961 / +2 | 15 |
| 18:35:04 (13:35:04) | wait | +52 / +55 (5 / 5) | 131 | +3961 / +2 | 18 |
| 18:36:04 (13:36:04) | wait | +1671 / +875 (348 / 102) | 132 | +3966 / +9 | 403 |
| 18:36:14 (13:36:14) | wait | +84 / +72 (19 / 11) | 132 | +3968 / +3 | 960 |
| 18:37:04 (13:37:04) | wait | +74 / +64 (9 / 6) | 132 | +3956 / +2 | 960 |
| 18:38:04 (13:38:04) | wait | +55 / +54 (7 / 6) | 132 | +3964 / +2 | 14 |
| 18:39:04 (13:39:04) | wait | +54 / +51 (12 / 7) | 133 | +2 / +2 | 13 |
| 18:40:04 (13:40:04) | 0 | +74 / +66 (38 / 6) | 133 | +2 / +2 | 12 |
| 18:41:04 (13:41:04) | 0 | +58 / +55 (11 / 6) | 133 | +2 / +2 | 19 |
| 18:42:04 (13:42:04) | 0 | +50 / +55 (10 / 6) | 133 | +2 / +2 | 13 |
| 18:42:34 (13:42:34) | 0 | +82 / +74 (31 / 11) | 133 | +2 / +3 | 14 |
| 18:42:44 (13:42:44) | 1 | +215 / +184 (40 / 21) | 133 | +4 / +4 | 14 |
| 18:42:54 (13:42:54) | 1 | +52 / +56 (6 / 5) | 133 | +2 / +2 | 14 |
| 18:43:04 (13:43:04) | 1 | +92 / +64 (20 / 11) | 133 | +14 / +8 | 14 |
| 18:43:14 (13:43:14) | 1 | +328 / +251 (57 / 57) | 133 | +549 / +1179 | 24 |
| 18:43:24 (13:43:24) | 1 | +101 / +90 (24 / 13) | 133 | +436 / +1172 | 24 |
| 18:43:34 (13:43:34) | 1 | +50 / +48 (6 / 5) | 133 | +394 / +1081 | 24 |
| 18:43:44 (13:43:44) | 1 | +146 / +118 (27 / 11) | 133 | +477 / +1054 | 24 |
| 18:43:54 (13:43:54) | 1 | +53 / +51 (7 / 5) | 133 | +405 / +1087 | 24 |
| 18:44:04 (13:44:04) | 1 | +87 / +86 (18 / 12) | 133 | +498 / +1142 | 24 |
| 18:44:14 (13:44:14) | 1 | +56 / +53 (12 / 6) | 133 | +410 / +1123 | 23 |
| 18:44:24 (13:44:24) | 1 | +51 / +48 (4 / 4) | 133 | +482 / +1104 | 23 |
| 18:44:34 (13:44:34) | 1 | +64 / +59 (7 / 6) | 133 | +408 / +1233 | 23 |
| 18:44:44 (13:44:44) | 1 | +336 / +300 (59 / 60) | 133 | +418 / +1132 | 23 |
| 18:44:54 (13:44:54) | 1 | +51 / +55 (6 / 6) | 133 | +396 / +1170 | 23 |
| 18:45:04 (13:45:04) | 1 | +41 / +37 (3 / 3) | 133 | +458 / +1162 | 23 |
| 18:45:14 (13:45:14) | 1 | +107 / +107 (17 / 15) | 133 | +477 / +1199 | 19 |
| 18:45:24 (13:45:24) | 1 | +43 / +44 (3 / 4) | 133 | +484 / +1123 | 19 |
| 18:45:34 (13:45:34) | 1 | +36 / +44 (5 / 4) | 133 | +394 / +1081 | 19 |
| 18:45:44 (13:45:44) | 1 | +159 / +136 (23 / 17) | 133 | +505 / +1142 | 19 |
| 18:45:54 (13:45:54) | 1 | +102 / +87 (18 / 18) | 133 | +565 / +1233 | 19 |
| 18:46:04 (13:46:04) | 1 | +44 / +41 (3 / 4) | 133 | +502 / +1248 | 19 |
| 18:46:14 (13:46:14) | 1 | +56 / +55 (12 / 6) | 133 | +380 / +1093 | 20 |
| 18:46:24 (13:46:24) | 1 | +40 / +41 (3 / 4) | 133 | +476 / +1133 | 20 |
| 18:46:34 (13:46:34) | 1 | +79 / +64 (23 / 9) | 133 | +544 / +1184 | 20 |
| 18:46:44 (13:46:44) | 2 | +132 / +117 (33 / 16) | 133 | +472 / +948 | 20 |
| 18:46:54 (13:46:54) | 2 | +72 / +58 (9 / 7) | 133 | +606 / +1252 | 20 |
| 18:46:59 (13:46:59) | 2 | +44 / +41 (6 / 4) | 133 | +272 / +696 | 20 |
| 18:47:04 (13:47:04) | 2 | +404 / +286 (62 / 64) | 133 | +390 / +1091 | 101 |
| 18:47:09 (13:47:09) | 2 | +2740 / +1462 (190 / 105) | 134 | +452 / +882 | 680 |
| 18:47:14 (13:47:14) | 2 | +74 / +42 (27 / 6) | 134 | +525 / +1335 | 680 |
| 18:47:19 (13:47:19) | 2 | +367 / +75 (81 / 11) | 134 | +2189 / +994 | 680 |
| 18:47:24 (13:47:24) | 2 | +336 / +4 (31 / 0) | 134 | +3862 / +1698 | 708 |
| 18:47:29 (13:47:29) | 2 | +195 / +3 (22 / 0) | 134 | +4101 / +1619 | 683 |
| 18:47:34 (13:47:34) | 2 | +186 / +8 (19 / 0) | 134 | +3833 / +1606 | 716 |
| 18:47:39 (13:47:39) | 2 | +125 / +5 (13 / 0) | 134 | +4139 / +1682 | 687 |
| 18:47:44 (13:47:44) | 2 | +510 / +8 (54 / 0) | 134 | +3935 / +1651 | 743 |
| 18:47:49 (13:47:49) | 2 | +1451 / +718 (224 / 326) | 134 | +4036 / +1159 | 727 |
| 18:47:54 (13:47:54) | 2 | +1575 / +969 (1309 / 248) | 134 | +4150 / +12 | 727 |
| 18:47:59 (13:47:59) | 2 | +3526 / +1522 (3955 / 101) | 134 | +4147 / +2 | 727 |
| 18:48:04 (13:48:04) | 2 | +3602 / +1524 (4057 / 101) | 134 | +4146 / +2 | 727 |
| 18:48:09 (13:48:09) | 2 | +3655 / +1540 (4006 / 108) | 135 | +4142 / +4 | 56 |
| 18:48:14 (13:48:14) | 2 | +3882 / +1661 (4029 / 122) | 137 | +4144 / +4 | 56 |
| 18:48:19 (13:48:19) | 2 | +3735 / +1554 (4034 / 113) | 137 | +4146 / +2 | 56 |
| 18:48:24 (13:48:24) | 2 | +3889 / +1690 (4070 / 131) | 137 | +4144 / +4 | 56 |
| 18:49:04 (13:49:04) | after | +3702 / +1509 (3957 / 100) | 138 | +4142 / +2 | 16 |
| 18:50:04 (13:50:04) | after | +3603 / +1525 (4010 / 104) | 140 | +4142 / +2 | 17 |
| 18:51:04 (13:51:04) | after | +47 / +44 (4 / 4) | 141 | +4142 / +2 | 13 |
| 18:52:04 (13:52:04) | after | +48 / +47 (4 / 4) | 141 | +4140 / +2 | 13 |
| 18:53:04 (13:53:04) | after | +52 / +51 (5 / 5) | 141 | +4142 / +2 | 14 |
| 18:54:04 (13:54:04) | after | +61 / +59 (7 / 6) | 141 | +4142 / +2 | 14 |
| 18:55:04 (13:55:04) | after | +58 / +54 (7 / 6) | 142 | +4142 / +2 | 18 |
| 18:56:04 (13:56:04) | after | +77 / +77 (9 / 9) | 142 | +4144 / +4 | 13 |
| 18:57:04 (13:57:04) | after | +55 / +54 (7 / 6) | 142 | +4142 / +2 | 13 |
| 18:58:04 (13:58:04) | after | +1474 / +760 (113 / 66) | 145 | +4148 / +6 | 497 |
| 18:58:09 (13:58:09) | after | +2479 / +1325 (167 / 91) | 145 | +4142 / +2 | 962 |
| 18:58:14 (13:58:14) | after | +72 / +76 (7 / 9) | 145 | +4144 / +4 | 962 |

- **In the wait** the hub's held game sent ~3,960 packets per 5 s into the overlay with ~2 coming back, and **none of it crossed the card** (44-98 packets per 5 s each way); it stopped at the hub's end (18:39). rx_errors still rose 5 in those 13 minutes.
- **Stage 1's misses came with the card nearly idle** (36-336 packets per 5 s) and the emulator's app talking to the hub inside the overlay (~450 out / 1,150 in per 5 s). No burst, no link change, no rx_errors.
- **At the silence** the card received almost nothing (+3 to +8 packets per 5 s from 18:47:24 to 18:47:44Z) while it kept sending (125-510) — the shape of every loss.
- **After the emulator's end** the hub's paused game went out over the card (~3,600-3,900 packets, ~4 MB per 5 s) from 18:47:54Z to about 18:50:30Z, then stopped crossing the card; rx_errors 134 → 141 in those minutes. **The hub's overlay read offline, relay down, from 18:48:50 to 18:51:50Z** (every 10-s read; up again at 18:52:00Z); the router and lookups answered throughout; the self-heal watcher's one row (18:49:31Z) is that.

## At the loss (the probe's rows)

- 18:47:48.205Z (13:47:48) LOSS called: "lookups failing 20 s", began 18:47:27.144Z (13:47:27), stage 2; the router had been silent since 18:47:35Z (and 18:47:17-32Z before).
- The peers then: peer2 (the emulator's node) active, **direct, to the hub's own LAN address**; the other android peer idle, relayed. The overlay running, online, the relay up, no health words.
- Running then (top of the CPU list): the emulator's qemu (82 %), the hub's game `ffmpeg` (25 %, and 1.0 %), the emulator's `netsimd` (12 %), the game's `AppRun` (8 %), python3 (the companion 2.3 %; the probe), this session's `2.1.337` (1.2 %).
- The public connections in the silence (1-s watcher): the burst's ~664 closed sockets, plus the overlay tool `tailscale` (27-59 connecting), `tailscaled` reconnecting (6-35), the emulator's `netsimd` (27).
- 18:47:48.2-18:47:49.2Z: the emulator ended the guard's way (`emu kill` rc 0, gone in 1.0 s); router and relay back at 18:47:49.2Z (22.1 s after the lookups began failing), lookups at 18:47:51.2Z.

## The ExpressVPN burst at 18:47 (the 1-s watcher)

| time Z (local) | total | outbound time-wait | root:expressvpn-service connecting / closing | the rest |
|---|---|---|---|---|
| 18:47:03 (13:47:03) | 70 | — | 43 / 7 | `2.1.337` 7 |
| 18:47:04 (13:47:04) | 101 | 34 | 47 / — | the same |
| 18:47:05 (13:47:05) | 486 | 391 | 38 / 40 | the same |
| 18:47:06 (13:47:06) | 561 | 505 | 34 / 6 | the same |
| 18:47:07 (13:47:07) | 680 | 664 | 0 / 0 | the same |
| 18:47:20-47 (13:47:20-47) | 683-772 | 664 | — | `tailscale` 27-59 connecting, `tailscaled` 6-35 connecting, `netsimd` 27 |
| 18:48:07 (13:48:07) | 114 | 102 | — | — |

The 18:36 and 18:58 bursts reached ~960 within 3 s (as in runs 4 and 5); the 18:47 one stopped at ~664, with the router already missing every other second.

## The probe's table, per stage

The card column is the card's packets sent / received in the 10 s before the line and the card's own `rx_errors` / `rx_missed` (running totals); "LINK CHANGE" would mark a carrier change (none this run). A line per minute; a line per 10 s in any minute where something moved.

### Stage wait (the hub holds last run's game) (18:26:49Z-18:39:40Z, 13:26:49-13:39:40 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 18:26:4x (13:26:4x) | 1 / 1003 | 0 of 1 / 343 | up | (none active) | +0/+0; card rx_err 128 miss 0 | 1.70, 12427 |
| 18:26:5x (13:26:5x) | 0 / 4 | 0 of 2 / 343 | up | (none active) | +197/+193; card rx_err 128 miss 0 | 1.59, 12438 |
| 18:27 (13:27) | 0 / 4 | 0 of 12 / 24 | up | (none active) | +144/+141; card rx_err 128 miss 0 | 1.77, 12477 |
| 18:28 (13:28) | 0 / 5 | 0 of 13 / 23 | up | (none active) | +113/+107; card rx_err 128 miss 0 | 2.67, 12484 |
| 18:29 (13:29) | 0 / 5 | 0 of 24 / 23 | up | (none active) | +128/+124; card rx_err 129 miss 0 | 2.23, 12479 |
| 18:30 (13:30) | 0 / 5 | 0 of 24 / 23 | up | (none active) | +112/+113; card rx_err 129 miss 0 | 2.09, 12477 |
| 18:31 (13:31) | 0 / 4 | 0 of 24 / 25 | up | (none active) | +144/+143; card rx_err 130 miss 0 | 1.70, 12486 |
| 18:32 (13:32) | 0 / 5 | 0 of 24 / 24 | up | (none active) | +126/+123; card rx_err 130 miss 0 | 1.74, 12496 |
| 18:33 (13:33) | 0 / 5 | 0 of 24 / 23 | up | (none active) | +161/+159; card rx_err 131 miss 0 | 1.50, 12487 |
| 18:34 (13:34) | 0 / 4 | 0 of 24 / 24 | up | (none active) | +108/+112; card rx_err 131 miss 0 | 2.19, 12485 |
| 18:35 (13:35) | 0 / 5 | 0 of 24 / 24 | up | (none active) | +204/+189; card rx_err 132 miss 0 | 1.60, 12485 |
| 18:36 (13:36) | 0 / 5 | 0 of 24 / 24 | up | (none active) | +129/+118; card rx_err 132 miss 0 | 2.07, 12497 |
| 18:37 (13:37) | 0 / 4 | 0 of 24 / 24 | up | (none active) | +126/+114; card rx_err 132 miss 0 | 1.72, 12499 |
| 18:38 (13:38) | 0 / 4 | 0 of 24 / 24 | up | (none active) | +149/+144; card rx_err 133 miss 0 | 2.29, 12642 |
| 18:39 (13:39) | 0 / 4 | 0 of 16 / 24 | up | (none active) | +381/+362; card rx_err 133 miss 0 | 1.17, 12631 |

### Stage 0 (18:39:40Z-18:42:44Z, 13:39:40-13:42:44 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 18:39 (13:39) | 0 / 7 | 0 of 8 / 24 | up | (none active) | +170/+152; card rx_err 133 miss 0 | 0.84, 12613 |
| 18:40 (13:40) | 0 / 8 | 0 of 24 / 24 | up | (none active) | +130/+129; card rx_err 133 miss 0 | 0.36, 12629 |
| 18:41 (13:41) | 0 / 8 | 0 of 24 / 24 | up | (none active) | +131/+146; card rx_err 133 miss 0 | 0.13, 12630 |
| 18:42 (13:42) | 0 / 8 | 0 of 17 / 24 | up | (none active) | +134/+127; card rx_err 133 miss 0 | 0.15, 12636 |

### Stage 1 (18:42:44Z-18:46:39Z, 13:42:44-13:46:39 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 18:42 (13:42) | 0 / 5 | 0 of 7 / 23 | up | (none active) | +112/+115; card rx_err 133 miss 0 | 0.41, 10695 |
| 18:43:0x (13:43:0x) | 5 / 1007 | 0 of 4 / 1809 | up | (none active) | +302/+185; card rx_err 133 miss 0 | 0.58, 9701 |
| 18:43:1x (13:43:1x) | 1 / 1002 | 0 of 4 / 30 | up | peer2:direct→the hub's own (LAN) | +379/+292; card rx_err 133 miss 0 | 0.56, 9682 |
| 18:43:2x (13:43:2x) | 1 / 1003 | 0 of 5 / 22 | up | peer2:direct→the hub's own (LAN) | +226/+205; card rx_err 133 miss 0 | 0.62, 9651 |
| 18:43:3x (13:43:3x) | 0 / 4 | 0 of 4 / 24 | up | peer2:direct→the hub's own (LAN) | +132/+119; card rx_err 133 miss 0 | 0.61, 9648 |
| 18:43:4x (13:43:4x) | 3 / 1003 | 0 of 4 / 24 | up | peer2:direct→the hub's own (LAN) | +207/+178; card rx_err 133 miss 0 | 0.59, 9660 |
| 18:43:5x (13:43:5x) | 1 / 1003 | 0 of 5 / 24 | up | peer2:direct→the hub's own (LAN) | +97/+96; card rx_err 133 miss 0 | 0.50, 9655 |
| 18:44:0x (13:44:0x) | 1 / 1003 | 0 of 4 / 24 | up | peer2:direct→the hub's own (LAN) | +214/+206; card rx_err 133 miss 0 | 0.42, 9650 |
| 18:44:1x (13:44:1x) | 2 / 1004 | 0 of 4 / 24 | up | peer2:direct→the hub's own (LAN) | +94/+91; card rx_err 133 miss 0 | 0.36, 9644 |
| 18:44:2x (13:44:2x) | 1 / 1003 | 0 of 4 / 24 | up | peer2:direct→the hub's own (LAN) | +154/+150; card rx_err 133 miss 0 | 0.53, 9647 |
| 18:44:3x (13:44:3x) | 2 / 1003 | 0 of 3 / 22 | up | peer2:direct→the hub's own (LAN) | +203/+182; card rx_err 133 miss 0 | 0.45, 9648 |
| 18:44:4x (13:44:4x) | 2 / 1003 | 0 of 2 / 22 | up | peer2:direct→the hub's own (LAN) | +265/+249; card rx_err 133 miss 0 | 0.38, 9643 |
| 18:44:5x (13:44:5x) | 2 / 1003 | 0 of 3 / 23 | up | peer2:direct→the hub's own (LAN) | +108/+109; card rx_err 133 miss 0 | 0.32, 9657 |
| 18:45:0x (13:45:0x) | 3 / 1003 | 0 of 3 / 23 | up | peer2:direct→the hub's own (LAN) | +89/+87; card rx_err 133 miss 0 | 0.27, 9659 |
| 18:45:1x (13:45:1x) | 1 / 1003 | 0 of 2 / 23 | up | peer2:direct→the hub's own (LAN) | +161/+156; card rx_err 133 miss 0 | 0.23, 9653 |
| 18:45:2x (13:45:2x) | 2 / 1003 | 0 of 3 / 23 | up | peer2:direct→the hub's own (LAN) | +96/+100; card rx_err 133 miss 0 | 0.19, 9670 |
| 18:45:3x (13:45:3x) | 1 / 1003 | 0 of 2 / 24 | up | peer2:direct→the hub's own (LAN) | +84/+86; card rx_err 133 miss 0 | 0.16, 9666 |
| 18:45:4x (13:45:4x) | 2 / 1003 | 0 of 2 / 27 | up | peer2:direct→the hub's own (LAN) | +329/+287; card rx_err 133 miss 0 | 0.14, 9672 |
| 18:45:5x (13:45:5x) | 3 / 1003 | 0 of 2 / 24 | up | - | - | - |
| 18:46:0x (13:46:0x) | 1 / 1003 | 0 of 4 / 261 | up | peer2:direct→the hub's own (LAN) | +88/+84; card rx_err 133 miss 0 | 0.12, 9672 |
| 18:46:1x (13:46:1x) | 2 / 1003 | 0 of 2 / 23 | up | peer2:direct→the hub's own (LAN) | +97/+88; card rx_err 133 miss 0 | 0.10, 9661 |
| 18:46:2x (13:46:2x) | 2 / 1003 | 0 of 2 / 23 | up | peer2:direct→the hub's own (LAN) | +116/+121; card rx_err 133 miss 0 | 0.08, 9655 |
| 18:46:3x (13:46:3x) | 2 / 1003 | 0 of 3 / 251 | up | peer2:direct→the hub's own (LAN) | +116/+103; card rx_err 133 miss 0 | 0.07, 9679 |

### Stage 2 (18:46:39Z-18:47:49Z, 13:46:39-13:47:49 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 18:46:3x (13:46:3x) | 0 / 4 | 0 of 0 / 0 | up | - | - | - |
| 18:46:4x (13:46:4x) | 5 / 1003 | 0 of 2 / 22 | up | peer2:direct→the hub's own (LAN) | +175/+169; card rx_err 133 miss 0 | 0.06, 9651 |
| 18:46:5x (13:46:5x) | 6 / 1003 | 0 of 4 / 23 | up | peer2:direct→the hub's own (LAN) | +218/+196; card rx_err 133 miss 0 | 0.13, 9647 |
| 18:47:0x (13:47:0x) | 5 / 1003 | 0 of 3 / 22 | up | peer2:direct→the hub's own (LAN) | +110/+91; card rx_err 133 miss 0 | 0.18, 9662 |
| 18:47:1x (13:47:1x) | 6 / 1004 | 0 of 4 / 273 | up | peer2:direct→the hub's own (LAN) | +3149/+1749; card rx_err 134 miss 0 | 0.15, 9639 |
| 18:47:2x (13:47:2x) | 10 / 1003 | 2 of 2 / 8006 | up | peer2:direct→the hub's own (LAN) | +468/+102; card rx_err 134 miss 0 | 1.17, 9447 |
| 18:47:3x (13:47:3x) | 8 / 1003 | 2 of 2 / 8008 | up | peer2:direct→the hub's own (LAN) | +506/+8; card rx_err 134 miss 0 | 2.17, 9458 |
| 18:47:4x (13:47:4x) | 8 / 1003 | 2 of 2 / 8007 | up | peer2:direct→the hub's own (LAN) | +324/+12; card rx_err 134 miss 0 | 2.78, 9462 |

### Stage after (18:47:49Z-18:58:39Z, 13:47:49-13:58:39 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 18:47 (13:47) | 0 / 4 | 0 of 2 / 33 | up | peer2:direct→the hub's own (LAN) | +1987/+771; card rx_err 134 miss 0 | 3.84, 12443 |
| 18:48:0x (13:48:0x) | 0 / 5 | 0 of 2 / 23 | up | peer2:relayed | +5389/+2596; card rx_err 134 miss 0 | 3.40, 12476 |
| 18:48:1x (13:48:1x) | 0 / 5 | 0 of 2 / 21 | up | peer2:relayed | +7319/+3086; card rx_err 135 miss 0 | 3.03, 12478 |
| 18:48:2x (13:48:2x) | 0 / 4 | 0 of 2 / 21 | up | peer2:relayed | +7587/+3210; card rx_err 137 miss 0 | 2.79, 12459 |
| 18:48:3x (13:48:3x) | 0 / 3 | 0 of 2 / 23 | up | peer2:relayed | +7670/+3301; card rx_err 137 miss 0 | 2.68, 12468 |
| 18:48:4x (13:48:4x) | 0 / 4 | 0 of 2 / 22 | up | peer2:relayed | +7556/+3198; card rx_err 138 miss 0 | 2.42, 12459 |
| 18:48:5x (13:48:5x) | 0 / 4 | 0 of 2 / 21 | DOWN 1/1 | peer2:relayed | +7253/+3076; card rx_err 138 miss 0 | 2.20, 12456 |
| 18:49:0x (13:49:0x) | 0 / 4 | 0 of 2 / 23 | DOWN 1/1 | peer2:relayed | +7636/+3098; card rx_err 138 miss 0 | 2.16, 12463 |
| 18:49:1x (13:49:1x) | 0 / 5 | 0 of 2 / 22 | DOWN 1/1 | peer2:relayed | +7426/+3041; card rx_err 138 miss 0 | 1.98, 12465 |
| 18:49:2x (13:49:2x) | 0 / 4 | 0 of 2 / 22 | DOWN 1/1 | peer2:relayed | +7660/+3106; card rx_err 138 miss 0 | 1.99, 12460 |
| 18:49:3x (13:49:3x) | 0 / 4 | 0 of 2 / 21 | DOWN 1/1 | peer2:relayed | +7547/+3131; card rx_err 139 miss 0 | 1.84, 12465 |
| 18:49:4x (13:49:4x) | 0 / 4 | 0 of 2 / 21 | DOWN 1/1 | peer2:relayed | +7704/+3165; card rx_err 140 miss 0 | 1.94, 12466 |
| 18:49:5x (13:49:5x) | 0 / 4 | 0 of 2 / 22 | DOWN 1/1 | peer2:relayed | +8137/+3461; card rx_err 140 miss 0 | 1.79, 12476 |
| 18:50:0x (13:50:0x) | 0 / 4 | 0 of 2 / 24 | DOWN 1/1 | peer2:relayed | +7590/+3071; card rx_err 140 miss 0 | 1.75, 12471 |
| 18:50:1x (13:50:1x) | 0 / 4 | 0 of 2 / 23 | DOWN 1/1 | peer2:relayed | +7412/+3122; card rx_err 140 miss 0 | 1.63, 12464 |
| 18:50:2x (13:50:2x) | 0 / 4 | 0 of 2 / 22 | DOWN 1/1 | peer2:relayed | +662/+337; card rx_err 140 miss 0 | 1.53, 12459 |
| 18:50:3x (13:50:3x) | 0 / 4 | 0 of 2 / 22 | DOWN 1/1 | peer2:relayed | +94/+97; card rx_err 140 miss 0 | 1.60, 12465 |
| 18:50:4x (13:50:4x) | 0 / 4 | 0 of 2 / 22 | DOWN 1/1 | peer2:relayed | +123/+125; card rx_err 141 miss 0 | 1.51, 12462 |
| 18:50:5x (13:50:5x) | 0 / 4 | 0 of 2 / 22 | DOWN 1/1 | peer2:relayed | +161/+144; card rx_err 141 miss 0 | 1.67, 12463 |
| 18:51:0x (13:51:0x) | 0 / 4 | 0 of 2 / 25 | DOWN 1/1 | peer2:relayed | +111/+103; card rx_err 141 miss 0 | 1.64, 12468 |
| 18:51:1x (13:51:1x) | 0 / 4 | 0 of 2 / 24 | DOWN 1/1 | peer2:relayed | +97/+94; card rx_err 141 miss 0 | 2.58, 12464 |
| 18:51:2x (13:51:2x) | 0 / 4 | 0 of 2 / 22 | DOWN 1/1 | peer2:relayed | +137/+117; card rx_err 141 miss 0 | 2.42, 12461 |
| 18:51:3x (13:51:3x) | 0 / 4 | 0 of 2 / 24 | DOWN 1/1 | peer2:relayed | +104/+101; card rx_err 141 miss 0 | 2.27, 12461 |
| 18:51:4x (13:51:4x) | 0 / 4 | 0 of 2 / 22 | DOWN 1/1 | peer2:relayed | +128/+120; card rx_err 141 miss 0 | 2.08, 12461 |
| 18:51:5x (13:51:5x) | 0 / 5 | 0 of 2 / 22 | DOWN 1/1 | peer2:relayed | +184/+161; card rx_err 141 miss 0 | 1.91, 12455 |
| 18:52 (13:52) | 0 / 5 | 0 of 12 / 32 | up | (none active) | +200/+205; card rx_err 141 miss 0 | 1.54, 12471 |
| 18:53 (13:53) | 0 / 5 | 0 of 12 / 26 | up | (none active) | +222/+192; card rx_err 141 miss 0 | 1.42, 12453 |
| 18:54:0x (13:54:0x) | 0 / 4 | 0 of 2 / 25 | up | (none active) | +157/+154; card rx_err 141 miss 0 | 1.43, 12457 |
| 18:54:1x (13:54:1x) | 0 / 4 | 0 of 2 / 22 | up | (none active) | +119/+115; card rx_err 141 miss 0 | 1.44, 12455 |
| 18:54:2x (13:54:2x) | 0 / 5 | 0 of 2 / 22 | up | (none active) | +176/+154; card rx_err 141 miss 0 | 1.37, 12455 |
| 18:54:3x (13:54:3x) | 1 / 1004 | 0 of 3 / 22 | up | (none active) | +174/+166; card rx_err 141 miss 0 | 1.31, 12456 |
| 18:54:4x (13:54:4x) | 0 / 4 | 0 of 2 / 22 | up | (none active) | +112/+114; card rx_err 142 miss 0 | 1.49, 12457 |
| 18:54:5x (13:54:5x) | 0 / 4 | 0 of 2 / 20 | up | (none active) | +448/+414; card rx_err 142 miss 0 | 1.42, 12469 |
| 18:55 (13:55) | 0 / 5 | 0 of 12 / 24 | up | (none active) | +171/+152; card rx_err 142 miss 0 | 1.36, 12468 |
| 18:56 (13:56) | 0 / 5 | 0 of 12 / 24 | up | (none active) | +182/+159; card rx_err 142 miss 0 | 1.38, 12475 |
| 18:57 (13:57) | 0 / 4 | 0 of 12 / 24 | up | (none active) | +423/+376; card rx_err 144 miss 0 | 2.04, 12460 |
| 18:58 (13:58) | 0 / 4 | 0 of 8 / 23 | up | (none active) | +103/+104; card rx_err 145 miss 0 | 1.68, 12464 |

## The self-heal watcher

One row during the run (11 rows after, 10 before):

- 18:49:31Z (13:49:31): `doubtful` — router answers yes, lookups answer yes, relay up **no**; "One sign of the outside fails and the other answers. Not counted as lost."; mode dry_run.

## Saves and what was left

- **Hashes at 18:26:5xZ (before the wait), 18:39:40Z (after the hub's end: the same), before and after the Discard, and at 18:58:51Z; 274 lines (272 just after the Discard).**
- **The Discard (18:47:11Z, the app's own call to the hub):** removed the recovery index, the `.recovery` state and its picture — run 5's automatic save of the same game. Slot 0 (`.state`), slots 1-3, everything else untouched by it.
- **Written by the hub itself for the emulator's game:** the slot-9 state (`.state9`) and its picture at **18:47:48Z** (the second of the silence it saw); slot 0 (`.state`) and its picture, a new `.recovery` state and its picture, and the recovery index at **18:49:49Z**. The RetroArch per-game config file rewritten at 18:47:12Z (the launch; not a save).
- **Unchanged:** slots 1-3 of every game and their pictures, the index, the switch-save index, the PS2 slot-8 file and its `.backup`, your copies.
- **The game:** ended by the loss (the probe ended the emulator 28 s into it): no END, no Don't Save, no SAVE. The hub held it active and paused, still so at 18:58:38Z. Left as it was.
- **The emulator:** ended by the probe; `emu.sh stop` after; its adb server ended; never rooted; the installed test build used; no test pairing, no drop-in, no companion restart.
- **Nothing of mine left running:** no qemu, probe, sampler, counter, watcher, emulator adb server or guard watch.
- **The tree:** HEAD `ededc1b6`; this record added; nothing else changed by me.
- **Left outside the tree, not deleted:** `ntrig6_scratch` in the home folder (the probe's, samplers' and watchers' lines, the run log, the guard's folder, the tables, the copied scripts). The probe's and the counters' lines hold no address, port or name.
