1. **Missed router pings, this run beside runs 1 / 2 / 3 / 4:** stage 0 nothing **0** (0 / 0 / 0 / 0); stage 1 the emulator and the app **0** (0 / 0 / 0 / 0); stage 2 the game **40 before the loss** (34 / 53 / 62 / 98) — and they came **sooner**: 1 min 51 s after the hub's first game stream of the run began (a resumed game, below), 39 s into the fresh game; then 1 after the emulator's end (18:08:37Z) and 1 in the after-watch (18:13:54Z). **The other LAN port did not stop the misses.**
2. **A LOSS:** the router silent from **18:06:30Z (13:06:30 local)**, called at **18:06:51Z (13:06:51)** ("router silent 20 s"), **1 min 5 s into the fresh game**; lookups 6.2 s at 18:06:32Z and failed (8.0 s) at 18:06:50Z; the relay never down. The probe ended the emulator 18:06:51.7-52.7Z and **the router, lookups and relay all answered at 18:06:52.7Z (13:06:52), 22 s after the silence began** — again in the same second as the emulator's end. The hub then held the game active and paused (still so at 18:15Z); it wrote its own saves (item 8). Left as it was.
3. **The card: 1000 Mb/s, full duplex, flow control RX on / TX on (read 17:51:58Z and again at the end). NEW: the link went down and up FOUR times — carrier changes 16 → 24 between 18:04:52Z and 18:05:42Z (13:04:52-13:05:42), the link read DOWN at 18:05:02Z; none before or after.** Each drop is one of the first four clusters of misses (18:04:55-58, 18:05:01-03, 18:05:25-28, 18:05:35-38Z), several of those pings failing in 10-440 ms (no route), not timing out. The silence that made the loss (18:06:25-51Z) came with the link up and no carrier change. rx_missed **0** throughout; rx_errors **109 → 123** (14 in 22 minutes, idle or not, one or two at a time; +1 at 18:03:02-07Z, the second of an ExpressVPN burst, none during the link drops; 114 → 118 while the hub's paused game went out over the card, 18:06:57-18:08:07Z). tx_dropped 62 → 95, all during the link drops.
4. **ExpressVPN bursts (owner seen each time: root's `expressvpn-service`):** **18:03:04-06Z (13:03:04-06)**, ~968, its closed sockets gone by 18:04:07Z; **18:14:04-06Z (13:14:04-06)**, ~971, gone by ~18:15:05Z — still on the 11-minute step of the morning's runs. None seen from 17:53:22Z to 18:03:04Z. **No miss fell inside a burst**: the first miss came 49 s after the first burst's sockets were gone; the one near the second burst (18:13:54Z) came 10 s before it.
5. **Every miss, UTC (local, UTC−5):** 18:04:55-58 (13:04:55-58), 18:05:01-03 (13:05:01-03), 18:05:25-28 (13:05:25-28), 18:05:35-38 (13:05:35-38), 18:06:25-27 (13:06:25-27), **18:06:30-51 (13:06:30-51, 22 s, the loss)**, 18:08:37 (13:08:37), 18:13:54 (13:13:54). The router link drops for your log: between 18:04:52 and 18:05:42Z (13:04:52-13:05:42).
6. **How stage 2 went (not as asked):** the same game would not start fresh — the hub first offered last run's automatic save, and "Not now" only went back to the list. I asked you; you chose **Resume from it**. The hub started it (active from ~18:03:04Z, streaming in spurts) but the app twice said "Could not bring the game back. Code: resume_no_picture"; its card read "Recovery save loaded", PAUSED, and would not rejoin. I ended it (END, Don't Save, 18:05:01Z — the link drops had begun at 18:04:52-55Z, before that tap) and started the game fresh (Start Fresh 18:05:46Z). So the game played 1 min 5 s, not 14 min.
7. **The guard:** started first (limit 29 min), the real pids registered, beaten at every stage, its wait used; ended normally at 18:15:47Z ("the proof ended itself; the guard changed nothing"). The self-heal watcher wrote **no row** during the run (10 rows before and after).
8. **Saves — all changes written by the hub itself, for the emulator's game:** a slot-9 state and picture at **18:06:52Z** (the second the emulator was ended); slot 0 (`.state`) and picture, the `.recovery` state and picture, and the recovery index at **18:08:52Z** (2 min after). Slots 1-3 of every game and their pictures, the index, PS2 slot 8 and its `.backup`, your copies: **unchanged**. The resume and the Don't Save wrote nothing.

---
memory_schema: 1
as_of: 2026-12-07
status: EVIDENCE — session A, under _cowork_prompt.txt (a short replay of NETWORK_TRIGGER_4 with the hub's cable moved by the user to the router's other LAN port; the router's own watcher started by the user). Not a proof. The read line came at 17:51:54Z (12:51:54 local), outside the one closed time (16:30-16:45Z); limit 30 minutes (to 18:21:54Z). On HEAD a9ef29ed; `git status --short` showed only `_cowork_prompt.txt`. No real device played or watched at the first read (no game on the hub, the one other online peer idle) or during the run. Stages 0-2 ran; the loss came in stage 2. No sudo, no nft, the router untouched and not logged into, no adb to any real device, nothing installed on one, no build (the test build was there), no source file edited, nothing reverted, stashed, reset, checked out or committed.
---

Times are UTC (the hub's clock) with the hub's local time (Eastern, UTC−5) beside them. Addresses are named by kind only. In this run "peer2" is the overlay's label for the emulator's own node; the other android peers were idle and relayed throughout.

## Read before anything (17:51:58Z, 12:51:58 local)

- `/usr/sbin/ethtool -a eno1`: Autonegotiate on, RX on, TX on, RX negotiated on, TX negotiated on.
- Link: 1000 Mb/s, full duplex, auto-negotiation on, link detected.
- Carrier changes 16 (up 8, down 8). At the end (18:16Z): 24; RX on, TX on; 1000 Mb/s full.

## How the run was watched

- **The guard** (`tools/proof_guard.py`): `start --limit-min 29` at 17:52:16Z (the companion's lines before: 27), `watch` under `setsid` (its real pid checked). Registered with their real pids: the probe, the side sampler, the 15-s connection counter, the 1-s connection watcher, the emulator. Beaten at each stage and through its own `wait`. Ended by my `end`; "the proof ended itself; the guard changed nothing" at 18:15:47Z. It never fired. The companion's lines after: 27.
- **The probe, the side sampler (5 s), the 15-s counter and the 1-s connection watcher**: last run's, unchanged, all from 17:53:22Z (before stage 0) to 18:15:20Z. No logcat capture this run.

## The run log

| time Z (local) | what |
|---|---|
| 17:53:24 (12:53:24) | the probe, side sampler, 15-s counter and 1-s watcher started and registered |
| 17:53:31 (12:53:31) | stage 0 NOTHING (3 min) |
| 17:56:34 (12:56:34) | stage 1: the emulator booted (10 s), registered 17:56:54; the app opened 17:56:57; the screen read only "Connected" — one REFRESH 17:57:27 brought the menu |
| 17:57:39-18:00:36 (12:57:39-13:00:36) | 3 min on the menu |
| 18:00:37 (13:00:37) | stage 2: the same SNES game (same id); Launch on Companion offered last run's automatic save ("The stream was lost at 05:44 … saved automatically": Resume / Copy to slot 1-3 / Discard / Not now); Not now (18:01:10) went back to the list; the game's Options has no fresh start |
| 18:02:01 (13:02:01) | asked the user; the answer: Resume from it |
| 18:03:04 (13:03:04) | Resume from recovery save; the hub's game active (paused while it settled) |
| 18:03:39 (13:03:39) | the app: "Could not bring the game back. Code: resume_no_picture"; RESUME pressed |
| 18:04:18 (13:04:18) | the same message again; OK; the menu read "Recovery save loaded", the game PAUSED; tapping its NOW PLAYING card (18:04:35) did not rejoin |
| **18:04:52-18:05:42 (13:04:52-13:05:42)** | **the card's link down and up four times** (first miss 18:04:55) |
| ~18:04:58-18:05:01 (13:04:58-13:05:01) | the resumed game: END, Don't Save (the hub: inactive) |
| 18:05:46 (13:05:46) | **Start Fresh**; the game playing (not paused) at 18:06:16 |
| **18:06:51.7 (13:06:51)** | **LOSS called** (router silent from 18:06:30.6); the probe ended the emulator (`emu kill` rc 0, gone in 1.0 s) |
| 18:06:52.7 (13:06:52) | router, lookups and relay all back |
| 18:10:34 (13:10:34) | stage "after": no emulator, the hub's game left active and paused, the watchers on |
| 18:15:20-18:15:47 (13:15:20-13:15:47) | the end: `emu.sh stop`, the emulator's adb server ended, the watchers stopped, hashes, the guard ended |

## The stages

| stage | from - to Z (local) | router misses (runs 1 / 2 / 3 / 4) | longest | lookups over 1 s / failed | relay down | the card: link changes, rx_errors, rx_missed | public TCP | the emulator's path |
|---|---|---|---|---|---|---|---|---|
| 0 nothing | 17:53:31-17:56:34 (12:53:31-12:56:34) | 0 (0 / 0 / 0 / 0) | — | 0 / 0 | 0 | 0; 109, steady; 0 | 25-30 | — |
| 1 the emulator and the app | 17:56:34-18:00:37 (12:56:34-13:00:37) | 0 (0 / 0 / 0 / 0) | — | 0 / 0 | 0 | 0; 109 → 111; 0 | 17-32 | direct → the hub's own (LAN) |
| 2 the game | 18:00:37-18:06:52 (13:00:37-13:06:52) | **40** (34 / 53 / 62 / 98) | **22 s (18:06:30-51Z)**; 4 s ×3, 3 s ×2 | 5 / 1 (8.0 s) | 0 | **8 (4 drops, 18:04:52-18:05:42Z)**; 111 → 114; 0 | 17-84 outside the burst and the silence; **968 at 18:03:04-18:04:05Z (a burst)**; 79-167 in the trouble | direct → the hub's own (LAN), to the end |
| after the emulator | 18:06:52-18:15:20 (13:06:52-13:15:20) | 2 (18:08:37Z; 18:13:54Z) | 1 s | 0 / 0 | 0 | 0; 114 → 123; 0 | 13-39; **971 at 18:14:04-18:15:05Z (a burst)** | gone |

- **Lookups over 1 s or failed:** 2.6 s 18:05:00Z, 2.6 s 18:05:05Z, 2.2 s 18:05:30Z, 3.1 s 18:05:40Z (all in the link drops); 6.2 s 18:06:32Z; **failed (8.0 s) 18:06:50Z**. None after.

## The card around the link drops and the loss (the probe's 10-s card reads; carrier changes as a running total)

| time Z (local) | carrier changes | link | rx_errors | rx_missed | tx_dropped |
|---|---|---|---|---|---|
| 17:53:22 (12:53:22) | 16 | up | 109 | 0 | 62 |
| 18:03:12 (13:03:12) | 16 | up | 113 | 0 | 62 |
| 18:04:52 (13:04:52) | 16 | up | 113 | 0 | 62 |
| **18:05:02 (13:05:02)** | **19** | **DOWN** | 113 | 0 | 76 |
| 18:05:12 (13:05:12) | 20 | up | 113 | 0 | 76 |
| 18:05:32 (13:05:32) | 22 | up | 113 | 0 | 84 |
| 18:05:42 (13:05:42) | 24 | up | 113 | 0 | 95 |
| 18:05:52 (13:05:52) | 24 | up | 114 | 0 | 95 |
| 18:07:12 (13:07:12) | 24 | up | 116 | 0 | 95 |
| 18:07:52 (13:07:52) | 24 | up | 118 | 0 | 95 |
| 18:14:12 (13:14:12) | 24 | up | 122 | 0 | 95 |
| 18:16 (13:16, after the end) | 24 | up | 123 | 0 | — |

The kernel's own log of the drops cannot be read without sudo (this user is not in the journal's groups).

## At the loss (the probe's rows)

- 18:06:51.688Z (13:06:51) LOSS called: "router silent 20 s", began 18:06:30.617Z (13:06:30), stage 2.
- The peers then: peer2 (the emulator's node) active, **direct, to the hub's own LAN address**; two other android peers idle, relayed. The overlay running, online, the relay up, no health words.
- Running then (top of the CPU list): the emulator's qemu (80 %), the hub's game `ffmpeg` (23 %, and 0.9 %), the emulator's `netsimd` (11 %), the game's `AppRun` (8 %), `tailscale` (2 %, the overlay tool), python3 (the companion, 1.8 %), this session's `2.1.337` (1.8 %), `tailscaled` (0.6 %).
- The public connections in the silence (1-s watcher): 79-167 — the emulator's `netsimd` trying to connect (27-54), the overlay tool `tailscale` (28-58 connecting), `tailscaled` reconnecting (27 at 18:06:34Z), closing sockets of a root session scope and the companion; no ExpressVPN.
- 18:06:51.7-18:06:52.7Z: the emulator ended the guard's way (`emu kill` rc 0, the process gone in 1.0 s); router, lookups and relay back at 18:06:52.7Z (22.1 s after the silence began, 1.0 s after the end).

## The side sampler (every 5 s) from the first burst through the loss, and at the second burst

The card's and the overlay's packets in the 5 s before the line; "public TCP" is the 1-s watcher's last count.

| time Z (local) | stage | card out / in packets (kB out / in) | card rx_errors | overlay out / in packets | public TCP |
|---|---|---|---|---|---|
| 18:02:52 (13:02:52) | 2 | +217 / +206 (69 / 36) | 112 | +335 / +682 | 18 |
| 18:02:57 (13:02:57) | 2 | +155 / +145 (23 / 31) | 112 | +424 / +1103 | 18 |
| 18:03:02 (13:03:02) | 2 | +57 / +54 (7 / 4) | 112 | +377 / +859 | 18 |
| 18:03:07 (13:03:07) | 2 | +3967 / +2083 (306 / 160) | 113 | +148 / +377 | 968 |
| 18:03:12 (13:03:12) | 2 | +218 / +173 (24 / 15) | 113 | +1955 / +1640 | 968 |
| 18:03:17 (13:03:17) | 2 | +117 / +101 (45 / 14) | 113 | +4017 / +1804 | 968 |
| 18:03:22 (13:03:22) | 2 | +138 / +127 (41 / 22) | 113 | +4016 / +1808 | 968 |
| 18:03:27 (13:03:27) | 2 | +174 / +195 (24 / 68) | 113 | +4046 / +1818 | 968 |
| 18:03:42 (13:03:42) | 2 | +195 / +169 (26 / 18) | 113 | +379 / +311 | 968 |
| 18:03:47 (13:03:47) | 2 | +199 / +155 (22 / 13) | 113 | +4017 / +1836 | 968 |
| 18:04:02 (13:04:02) | 2 | +89 / +89 (18 / 11) | 113 | +1627 / +189 | 968 |
| 18:04:07 (13:04:07) | 2 | +66 / +56 (8 / 4) | 113 | +61 / +70 | 19 |
| 18:04:42 (13:04:42) | 2 | +337 / +313 (84 / 64) | 113 | +49 / +51 | 19 |
| 18:04:47 (13:04:47) | 2 | +124 / +100 (13 / 8) | 113 | +61 / +71 | 19 |
| 18:04:52 (13:04:52) | 2 | +138 / +124 (59 / 20) | 113 | +49 / +55 | 19 |
| 18:04:57 (13:04:57) | 2 | +70 / +72 (27 / 12) | 113 | +65 / +72 | 19 |
| 18:05:02 (13:05:02) | 2 | +49 / +48 (10 / 6) | 113 | +61 / +74 | 19 |
| 18:05:07 (13:05:07) | 2 | +99 / +82 (48 / 12) | 113 | +60 / +67 | 23 |
| 18:05:12 (13:05:12) | 2 | +86 / +80 (18 / 9) | 113 | +49 / +57 | 23 |
| 18:05:17 (13:05:17) | 2 | +75 / +75 (11 / 8) | 113 | +61 / +65 | 23 |
| 18:05:22 (13:05:22) | 2 | +93 / +84 (29 / 8) | 113 | +51 / +56 | 23 |
| 18:05:27 (13:05:27) | 2 | +65 / +61 (44 / 9) | 113 | +66 / +76 | 23 |
| 18:05:32 (13:05:32) | 2 | +66 / +58 (12 / 6) | 113 | +56 / +61 | 23 |
| 18:05:37 (13:05:37) | 2 | +34 / +33 (4 / 3) | 113 | +73 / +75 | 23 |
| 18:05:42 (13:05:42) | 2 | +595 / +457 (98 / 174) | 113 | +49 / +60 | 57 |
| 18:05:47 (13:05:47) | 2 | +149 / +94 (16 / 8) | 113 | +44 / +50 | 57 |
| 18:05:52 (13:05:52) | 2 | +199 / +157 (22 / 13) | 114 | +3460 / +1567 | 57 |
| 18:05:57 (13:05:57) | 2 | +67 / +61 (13 / 6) | 114 | +4114 / +1770 | 57 |
| 18:06:22 (13:06:22) | 2 | +207 / +179 (75 / 29) | 114 | +4052 / +1679 | 57 |
| 18:06:27 (13:06:27) | 2 | +120 / +99 (55 / 17) | 114 | +4065 / +1755 | 57 |
| 18:06:32 (13:06:32) | 2 | +219 / +48 (57 / 8) | 114 | +4020 / +1690 | 57 |
| 18:06:37 (13:06:37) | 2 | +795 / +63 (108 / 6) | 114 | +3988 / +1623 | 141 |
| 18:06:42 (13:06:42) | 2 | +297 / +30 (24 / 3) | 114 | +3930 / +1758 | 79 |
| 18:06:47 (13:06:47) | 2 | +584 / +10 (49 / 1) | 114 | +4111 / +1710 | 130 |
| 18:06:52 (13:06:52) | 2 | +820 / +342 (111 / 174) | 114 | +4033 / +1499 | 38 |
| 18:06:57 (13:06:57) | 2 | +709 / +368 (701 / 28) | 114 | +3837 / +2 | 38 |
| 18:07:02 (13:07:02) | 2 | +3239 / +1390 (3858 / 93) | 115 | +3973 / +2 | 38 |
| 18:07:07 (13:07:07) | 2 | +3196 / +1354 (3905 / 98) | 116 | +3965 / +4 | 38 |
| 18:08:02 (13:08:02) | 2 | +3016 / +1250 (3647 / 84) | 118 | +3959 / +2 | 22 |
| 18:08:07 (13:08:07) | 2 | +526 / +271 (597 / 19) | 118 | +3966 / +2 | 22 |
| 18:08:12 (13:08:12) | 2 | +93 / +83 (19 / 19) | 118 | +3966 / +2 | 22 |
| 18:08:17 (13:08:17) | 2 | +51 / +69 (7 / 6) | 118 | +3966 / +2 | 22 |
| 18:08:52 (13:08:52) | 2 | +70 / +68 (32 / 7) | 118 | +3960 / +2 | 14 |
| 18:08:57 (13:08:57) | 2 | +58 / +56 (9 / 6) | 118 | +3954 / +2 | 14 |
| 18:14:02 (13:14:02) | after | +66 / +57 (9 / 5) | 121 | +3958 / +2 | 16 |
| 18:14:07 (13:14:07) | after | +3987 / +2086 (283 / 162) | 122 | +3977 / +10 | 971 |
| 18:14:12 (13:14:12) | after | +57 / +57 (10 / 6) | 122 | +3959 / +2 | 971 |
| 18:14:17 (13:14:17) | after | +53 / +52 (7 / 5) | 122 | +3965 / +2 | 971 |

- **The burst at 18:03:04-06Z** crossed the card as ~3,970 packets out and ~2,080 in within 5 s — the same shape as the morning's bursts. No miss and no link change came with it.
- **The link drops came with the card nearly idle** (34-149 packets per 5 s each way) and the overlay nearly idle too (44-73 per 5 s: the resumed game was not streaming between 18:04:07 and 18:05:47Z). The resumed game had streamed only in spurts (18:03:12-28Z, 18:03:47-18:04:02Z, ~4,000 out / 1,800 in on the overlay per 5 s).
- **The fresh game's stream** (~4,000 out / 1,700 in on the overlay per 5 s, inside the hub while the emulator's node was direct) did not change at the misses; **the card received far less than it sent from 18:06:32Z** (219 / 48, 795 / 63, 297 / 30, 584 / 10) — the shape of the earlier losses.
- **After the emulator's end** the overlay kept sending ~3,960 packets per 5 s (the hub's paused game, still at 18:15Z); from 18:06:57 to 18:08:07Z it went out over the card (~3.8 MB per 5 s), then stopped crossing the card. rx_errors 114 → 118 in those 70 s.

## The probe's table, per stage

The card column is the card's packets sent / received in the 10 s before the line and the card's own `rx_errors` / `rx_missed` (running totals); "LINK CHANGE" marks a carrier change in those 10 s. A line per minute; a line per 10 s in any minute where something moved.

### Stage 0 (17:53:31Z-17:56:34Z, 12:53:31-12:56:34 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 17:53 (12:53) | 0 / 4 | 0 of 6 / 23 | up | (none active) | +335/+296; card rx_err 109 miss 0 | 1.92, 12671 |
| 17:54 (12:54) | 0 / 8 | 0 of 14 / 24 | up | (none active) | +276/+260; card rx_err 109 miss 0 | 0.84, 12686 |
| 17:55 (12:55) | 0 / 8 | 0 of 24 / 24 | up | (none active) | +246/+222; card rx_err 109 miss 0 | 0.31, 12688 |
| 17:56 (12:56) | 0 / 5 | 0 of 14 / 25 | up | (none active) | +219/+218; card rx_err 109 miss 0 | 0.21, 12676 |

### Stage 1 (17:56:34Z-18:00:37Z, 12:56:34-13:00:37 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 17:56 (12:56) | 0 / 8 | 0 of 10 / 24 | up | (none active) | +647/+8326; card rx_err 111 miss 0 | 0.75, 10638 |
| 17:57 (12:57) | 0 / 7 | 0 of 24 / 24 | up | peer2:direct→the hub's own (LAN) | +445/+403; card rx_err 111 miss 0 | 0.83, 9680 |
| 17:58 (12:58) | 0 / 7 | 0 of 24 / 23 | up | peer2:direct→the hub's own (LAN) | +182/+165; card rx_err 111 miss 0 | 0.46, 9687 |
| 17:59 (12:59) | 0 / 6 | 0 of 24 / 25 | up | peer2:direct→the hub's own (LAN) | +197/+174; card rx_err 111 miss 0 | 0.45, 9699 |
| 18:00 (13:00) | 0 / 7 | 0 of 14 / 25 | up | peer2:direct→the hub's own (LAN) | +121/+116; card rx_err 111 miss 0 | 0.30, 9696 |

### Stage 2 (18:00:37Z-18:10:34Z, 13:00:37-13:10:34 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 18:00 (13:00) | 0 / 7 | 0 of 10 / 22 | up | peer2:direct→the hub's own (LAN) | +228/+200; card rx_err 111 miss 0 | 0.37, 9692 |
| 18:01 (13:01) | 0 / 7 | 0 of 24 / 22 | up | peer2:direct→the hub's own (LAN) | +199/+178; card rx_err 111 miss 0 | 0.27, 9671 |
| 18:02 (13:02) | 0 / 6 | 0 of 24 / 24 | up | peer2:direct→the hub's own (LAN) | +338/+311; card rx_err 112 miss 0 | 0.29, 9653 |
| 18:03 (13:03) | 0 / 5 | 0 of 24 / 27 | up | peer2:direct→the hub's own (LAN) | +300/+237; card rx_err 113 miss 0 | 1.95, 9439 |
| 18:04:0x (13:04:0x) | 0 / 5 | 0 of 4 / 23 | up | peer2:direct→the hub's own (LAN) | +249/+233; card rx_err 113 miss 0 | 2.02, 9507 |
| 18:04:1x (13:04:1x) | 0 / 4 | 0 of 4 / 23 | up | peer2:direct→the hub's own (LAN) | +164/+148; card rx_err 113 miss 0 | 1.87, 9512 |
| 18:04:2x (13:04:2x) | 0 / 4 | 0 of 4 / 23 | up | peer2:direct→the hub's own (LAN) | +210/+196; card rx_err 113 miss 0 | 1.88, 9508 |
| 18:04:3x (13:04:3x) | 0 / 7 | 0 of 4 / 22 | up | peer2:direct→the hub's own (LAN) | +246/+233; card rx_err 113 miss 0 | 1.74, 9505 |
| 18:04:4x (13:04:4x) | 0 / 4 | 0 of 4 / 23 | up | peer2:direct→the hub's own (LAN) | +407/+386; card rx_err 113 miss 0 | 1.63, 9510 |
| 18:04:5x (13:04:5x) | 4 / 1003 | 0 of 2 / 22 | up | peer2:direct→the hub's own (LAN) | +265/+229; card rx_err 113 miss 0 | 1.53, 9506 |
| 18:05:0x (13:05:0x) | 3 / 1002 | 0 of 4 / 2641 | up | peer2:direct→the hub's own (LAN) | +108/+103; card rx_err 113 miss 0 LINK down LINK CHANGE | 1.45, 9586 |
| 18:05:1x (13:05:1x) | 0 / 4 | 0 of 4 / 24 | up | peer2:direct→the hub's own (LAN) | +207/+189; card rx_err 113 miss 0 LINK CHANGE | 1.23, 9569 |
| 18:05:2x (13:05:2x) | 4 / 1003 | 0 of 2 / 21 | up | peer2:direct→the hub's own (LAN) | +156/+147; card rx_err 113 miss 0 | 1.04, 9594 |
| 18:05:3x (13:05:3x) | 4 / 1003 | 0 of 3 / 2225 | up | peer2:direct→the hub's own (LAN) | +131/+117; card rx_err 113 miss 0 LINK CHANGE | 0.88, 9598 |
| 18:05:4x (13:05:4x) | 0 / 6 | 0 of 6 / 3078 | up | peer2:direct→the hub's own (LAN) | +630/+493; card rx_err 113 miss 0 LINK CHANGE | 0.74, 9583 |
| 18:05:5x (13:05:5x) | 0 / 5 | 0 of 4 / 22 | up | peer2:direct→the hub's own (LAN) | +344/+247; card rx_err 114 miss 0 | 0.86, 9474 |
| 18:06:0x (13:06:0x) | 0 / 4 | 0 of 4 / 23 | up | peer2:direct→the hub's own (LAN) | +288/+266; card rx_err 114 miss 0 | 3.42, 9481 |
| 18:06:1x (13:06:1x) | 0 / 4 | 0 of 4 / 21 | up | peer2:direct→the hub's own (LAN) | +241/+214; card rx_err 114 miss 0 | 3.87, 9492 |
| 18:06:2x (13:06:2x) | 3 / 1003 | 0 of 2 / 22 | up | peer2:direct→the hub's own (LAN) | +287/+251; card rx_err 114 miss 0 | 3.65, 9479 |
| 18:06:3x (13:06:3x) | 10 / 1005 | 0 of 6 / 6172 | up | peer2:direct→the hub's own (LAN) | +472/+151; card rx_err 114 miss 0 | 4.28, 9454 |
| 18:06:4x (13:06:4x) | 10 / 1004 | 0 of 0 / 0 | up | peer2:direct→the hub's own (LAN) | +1049/+73; card rx_err 114 miss 0 | 4.96, 9455 |
| 18:06:5x (13:06:5x) | 2 / 1003 | 1 of 5 / 8008 | up | peer2:direct→the hub's own (LAN) | +1331/+380; card rx_err 114 miss 0 | 4.97, 12472 |
| 18:07 (13:07) | 0 / 5 | 0 of 24 / 26 | up | peer2:relayed | +6680/+2766; card rx_err 118 miss 0 | 2.42, 12482 |
| 18:08:0x (13:08:0x) | 0 / 4 | 0 of 4 / 24 | up | peer2:relayed | +6395/+2613; card rx_err 118 miss 0 | 2.20, 12488 |
| 18:08:1x (13:08:1x) | 0 / 4 | 0 of 4 / 22 | up | (none active) | +437/+279; card rx_err 118 miss 0 | 2.10, 12484 |
| 18:08:2x (13:08:2x) | 0 / 4 | 0 of 4 / 24 | up | (none active) | +98/+113; card rx_err 118 miss 0 | 2.00, 12490 |
| 18:08:3x (13:08:3x) | 1 / 1003 | 0 of 4 / 22 | up | (none active) | +123/+125; card rx_err 118 miss 0 | 1.92, 12511 |
| 18:08:4x (13:08:4x) | 0 / 5 | 0 of 4 / 22 | up | (none active) | +181/+163; card rx_err 118 miss 0 | 2.01, 12516 |
| 18:08:5x (13:08:5x) | 0 / 4 | 0 of 4 / 23 | up | (none active) | +189/+178; card rx_err 118 miss 0 | 2.01, 12510 |
| 18:09 (13:09) | 0 / 6 | 0 of 24 / 24 | up | (none active) | +344/+290; card rx_err 118 miss 0 | 1.74, 12503 |
| 18:10 (13:10) | 0 / 5 | 0 of 14 / 24 | up | (none active) | +312/+278; card rx_err 120 miss 0 | 1.69, 12499 |

### Stage after (18:10:34Z-18:15:20Z, 13:10:34-13:15:20 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 18:10 (13:10) | 0 / 4 | 0 of 10 / 23 | up | (none active) | +361/+323; card rx_err 121 miss 0 | 1.49, 12486 |
| 18:11 (13:11) | 0 / 4 | 0 of 24 / 25 | up | (none active) | +240/+279; card rx_err 121 miss 0 | 1.29, 12496 |
| 18:12 (13:12) | 0 / 5 | 0 of 24 / 23 | up | (none active) | +265/+247; card rx_err 121 miss 0 | 1.58, 12499 |
| 18:13:0x (13:13:0x) | 0 / 4 | 0 of 4 / 22 | up | (none active) | +115/+116; card rx_err 121 miss 0 | 1.72, 12505 |
| 18:13:1x (13:13:1x) | 0 / 4 | 0 of 4 / 22 | up | (none active) | +150/+134; card rx_err 121 miss 0 | 1.84, 12502 |
| 18:13:2x (13:13:2x) | 0 / 4 | 0 of 4 / 23 | up | (none active) | +116/+106; card rx_err 121 miss 0 | 1.79, 12508 |
| 18:13:3x (13:13:3x) | 0 / 3 | 0 of 4 / 23 | up | (none active) | +114/+103; card rx_err 121 miss 0 | 1.91, 12513 |
| 18:13:4x (13:13:4x) | 0 / 5 | 0 of 4 / 21 | up | (none active) | +120/+115; card rx_err 121 miss 0 | 2.56, 12508 |
| 18:13:5x (13:13:5x) | 1 / 1003 | 0 of 4 / 22 | up | (none active) | +175/+150; card rx_err 121 miss 0 | 2.47, 12506 |
| 18:14 (13:14) | 0 / 5 | 0 of 24 / 22 | up | (none active) | +225/+198; card rx_err 122 miss 0 | 1.81, 12510 |
| 18:15 (13:15) | 0 / 4 | 0 of 8 / 24 | up | (none active) | +143/+133; card rx_err 122 miss 0 | 1.65, 12515 |

## The self-heal watcher

No row written during the run: the file had 10 rows at 17:53:2xZ and 10 after the end.

## Saves and what was left

- **Hashes before (17:53:2xZ) and after (18:15:33Z), 274 lines each:** **the same** for slots 1-3 of every game and their pictures, the index, the switch-save index, the PS2 slot-8 file and its `.backup`, your copies. **Changed, all written by the hub itself for the game the emulator was playing:** the slot-9 state (`.state9`) and its picture at **18:06:52Z** (the second the emulator was ended); slot 0 (`.state`) and its picture, the `.recovery` state and its picture, and the recovery index at **18:08:52Z** — two minutes after its player vanished, as last run. The RetroArch per-game config file was rewritten at 18:05:46Z (the fresh start; not a save). The resume (18:03:04Z) and the END, Don't Save (18:05:01Z) wrote no save file.
- **The game** was not ended the ordinary way: the probe ended the emulator 1 min 5 s into it (the prompt's rule), so no END, no Don't Save, no SAVE. The hub held the game active and paused, and kept streaming it into the overlay; still so at 18:15:20Z. Left as it was (no STOP call this run).
- **The emulator:** ended by the probe; `emu.sh stop` after; its adb server ended; never rooted; the installed test build used; no test pairing, no drop-in, no companion restart.
- **Nothing of mine left running:** no qemu, probe, sampler, counter, watcher, emulator adb server or guard watch.
- **The tree:** HEAD `a9ef29ed`; this record added; nothing else changed by me.
- **Left outside the tree, not deleted:** `ntrig5_scratch` in the home folder (the probe's, samplers' and watchers' lines, the run log, the guard's folder, the tables, the copied scripts). The probe's and the counters' lines hold no address, port or name.
