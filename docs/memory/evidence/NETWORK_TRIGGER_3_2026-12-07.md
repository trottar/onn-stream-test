1. **Missed router pings, this run (the card's flow control off) beside the last (on):** stage 0 nothing **0** (0); stage 1 the emulator and the app **0** (0); stage 2 the game **62 in 12 min of play** (53) — the first four at 4 min 55 s in; stage 3 **52 after the game ended** (21), one every other second on the menu from 10:07:12Z until the cut at 10:09:27Z, then none from the cut to the movie's start; **then the loss** (last run: a 22-s loss the second the movie started).
2. **Longest run of misses: 20 s (10:10:02-21Z), then two answers, then 15 s more** — about 37 s with 2 answers (last run: 22 s). **Slowest lookup: 8.0 s, failed, three times in the loss**; outside it 2.6 s (10:00:52Z, the game).
3. **The loss:** the movie opened at 10:10:01.0Z; the router stopped answering at **10:10:02Z**; lookups failed from 10:10:17Z; the probe called it at 10:10:38Z ("lookups failing 20 s"; the router's own 20 s was missed by a second, then broken by two answers) and ended the emulator (10:10:38-41Z); the router answered at 10:10:39Z and lookups were normal by 10:10:49Z — **again in the same seconds as the emulator's end, so whether it came back by itself cannot be told.** The self-heal watcher wrote no row (its once-a-minute checks fell outside the loss).
4. **The card's own counters:** **rx_missed stayed 0 the whole run** — no frames dropped at the card, in the game or at the movie's start; **rx_errors went 82 → 86 during the game** (10:03-10:06Z) and did not move at the movie's start. **New: the card's link went down and up twice during the game** (between 09:59:44 and 09:59:54Z, and between 10:00:44 and 10:00:54Z — the 4-s and 5-s miss runs there; carrier changes 4 → 8, sent-drops 6 → 15); flow control still read off after both and at the end.
5. **What the card received per 5 s in the movie's first seconds:** 94, 57, 23, 7, 33, 24, 2, 0 (10:10:01-36Z) beside last run's 15, 21, 17, 4; it kept sending 166-368 per 5 s.
6. **With the card's flow control off, did the emulator's game still make the hub lose the router? Yes — not less:** more misses during and after the game, a longer loss at the same movie's start, and twice the card's link itself dropped during the game.
7. **What that proves and does not (one run each way):** the card's flow control is not the cause on its own (nor, last run, the router's hardware acceleration); and with it off the card did not drop frames for want of room (rx_missed 0), so "the hub too busy to empty the card" does not show. It does not say whether the router or the card is at fault, nor whether the two link drops came from flow control being off or would have come anyway.

---
memory_schema: 1
as_of: 2026-12-07
status: EVIDENCE — session A, under _cowork_prompt.txt (the network trigger replay with the hub card's flow control off, changed by the user by hand; the router's hardware acceleration still off). Not a proof. The read line came at 09:45:57Z, outside the one closed time (16:30-16:45Z); limit 45 minutes (to 10:30:57Z). `/usr/sbin/ethtool -a eno1` read before anything: Autonegotiate on, RX off, TX off, RX negotiated off, TX negotiated off; the same at the end (10:12Z, after the two link changes). On HEAD 3558564e; `git status --short` showed `_cowork_prompt.txt` and my uncommitted NETWORK_TRIGGER_2 record. No real device played or watched at the first read or during the run. Stages 0-3 ran; the loss came in stage 3; stage 4 not run (a loss). No sudo, no nft, the router untouched and not logged into, no adb to any real device, nothing installed on one, no build (the test build was there), no source file edited, nothing reverted, stashed, reset, checked out or committed.
---

Times are UTC (the hub's clock). Addresses are named by kind only. "peer3" is the overlay's label for the emulator's own node; the two other online peers (class android) were idle and relayed throughout.

## How the run was watched

- **The guard** (`tools/proof_guard.py`): `start --limit-min 44` at 09:46:2xZ (the companion's lines before: 27), `watch` under `setsid`. Registered: the probe, the side sampler, the logcat capture, the emulator, the emulator's device name. Beaten at every step and through its own `wait`. Ended by my `end`; its watch wrote "the proof ended itself; the guard changed nothing" at 10:11:53Z. It never fired. The companion's lines after: 27.
- **The probe**: last run's, with one addition — every 10 s `/usr/sbin/ethtool -S eno1`'s `rx_missed` and `rx_errors` by name — from 09:46:24Z (before stage 0) to 10:11:49Z. Its dead-man ended the emulator by itself at the loss.
- **The side sampler**: last run's, every 5 s, with the same two counters added.
- Before the run the card read `rx_errors` 82, `rx_missed` 0, carrier changes 4, sent-drops 6 (the 82 errors and the link changes are from before the read line).

## The stages

| stage | from - to (Z) | what ran | router misses (last run) | longest run | lookups over 1 s / failed | relay down | the card: rx_errors / rx_missed / link | the emulator's path |
|---|---|---|---|---|---|---|---|---|
| 0 nothing | 09:46:33-09:50:37 | the probe | 0 (0) | — | 0 / 0 | 0 | 82 / 0 / steady | — |
| 1 the emulator and the app | 09:50:37-09:54:23 | booted (11 s), the app opened on its menu (no REFRESH needed), the menu 3 min | 0 (0) | — | 0 / 0 | 0 | 82 / 0 / steady | direct → the hub's own (LAN) |
| 2 the game | 09:54:23-10:07:06 | the same SNES game (same id), Start Fresh 09:54:55.9Z, played 12 min, END → Don't Save 10:07:05.5Z; no SAVE | **62** (53) | 5 s (10:00:46) | 3 / 0 (max 2.6 s) | 0 | 82 → 86 / 0 / **down-up twice** (09:59:44-54, 10:00:44-54) | direct → the hub's own (LAN) |
| 3 the menu | 10:07:06-10:09:27 | the app's menu | **52**, every other second from 10:07:24Z (21 in all of stage 3 last run) | 1 s | 0 / 0 | 0 | 86 / 0 / steady | direct |
| 3 the cut | 10:09:27-10:09:38 | wifi and data off 10 s, on | 0 | — | 0 / 0 | 0 | 86 / 0 / steady | relayed for one read, then direct |
| 3 to the movie | 10:09:38-10:10:01 | VOD > Movies; last run's movie found by its name and tapped: it opened at once (no Resume / Start Over question this time; the app's `Opening media` 10:10:01.0Z) | 0 | — | 0 / 0 | 0 | 86 / 0 / steady | direct |
| 3 the loss | 10:10:01-10:10:39 | the movie's first seconds | **35 (the LOSS)** (22) | **20 s, then 2 answers, then 15 s** | 4 / 3 (8.0 s ×3) | 0 | 86 / 0 / steady | direct → the hub's own (LAN), to the end |
| after | 10:10:39-10:11:40 | the emulator ended by the probe | 0 | — | 2 / 0 (5.0 s, 1.0 s) | 0 | 86 / 0 / steady | relayed after its end |

- The movie was not played 4 minutes nor stopped the ordinary way: the loss came 1 s after it opened and the probe ended the emulator (the prompt's rule).
- The app's start lines as before: `start path=overlay_in_app why=lan_silent`, `state=ready conn=relayed`; the hub's overlay read the emulator's node direct to the hub's own LAN address.
- **Every missed ping (hh:mm:ss):** 09:59:50-53 (link down-up) 10:00:46-50 (link down-up) 10:01:55 10:01:57 10:02:06 10:02:16-19 10:02:25 10:02:28 10:02:35 10:02:44-45 10:02:57 10:03:06 10:03:14 10:03:17-18 10:03:24 10:03:28 10:03:30 10:03:32 10:03:38-39 10:03:41-42 10:03:44 10:03:46-47 10:03:54-55 10:04:17 10:04:19 10:04:22 10:04:55 10:05:04 10:05:09 10:05:20-21 10:05:26 10:05:31 10:05:34 10:05:57 10:06:02-04 10:06:06 10:06:34 10:06:43 10:06:51-52 10:06:56 10:07:02 10:07:05 (the game ended 10:07:05.5) | 10:07:12 10:07:18 10:07:24, then every even second 10:07:26-10:08:40, 10:08:44 10:08:46 10:08:52 10:08:56 10:09:00 10:09:02 10:09:06 10:09:10 10:09:16 10:09:20 10:09:22 10:09:24 (the cut began 10:09:27) | **10:10:02-10:10:21, 10:10:24-10:10:38 (the loss)** | none after.
- **The hub's TCP connections to public addresses** (side sampler) stood near 960-980 at times in all three runs, the baseline stage included (this run: from 09:48Z in stage 0 until 10:00:11Z, then ~22); not tied to the game.

## At the loss (the probe's rows)

- 10:10:38.113Z LOSS called: "lookups failing 20 s", began 10:10:17.051Z, stage 3 (the router had been silent from 10:10:02Z, answered at 10:10:22-23Z, silent again from 10:10:24Z).
- The peers then: peer3 (the emulator's node) active, **direct, to the hub's own LAN address**; the two others idle, relayed. The overlay running, online, the relay up, no health words.
- Running then (top of the CPU list): the emulator's qemu (192 %), its `netsimd` (16 %), python3 (the probe and sampler), tailscaled (0.7 %), the desktop's own.
- 10:10:38.1-10:10:41.1Z: the emulator ended the guard's way (`emu kill` rc 0, the process gone in 3.0 s).
- The returns: **the router at 10:10:39Z** (during the end), lookups 5.0 s at 10:10:39Z, 1.0 s at 10:10:45Z, 22 ms at 10:10:49Z; the relay never read down. The probe's own "back" rows say 3.0 s after the end for all three: that is when it first looked; the per-second lines are the true times.
- **The card during the loss:** link up, `rx_missed` 0, `rx_errors` unchanged (86); it kept sending (130-368 per 5 s) and received almost nothing (0-33) — the same shape as the two runs before.

## Around the two link drops and the loss, from the side sampler (every 5 s)

| time (Z) | card out / in packets | card rx_errors / rx_missed (running) | overlay out / in packets | loopback packets / UDP datagrams in | UDP buffer overflows | TCP connections to public addresses |
|---|---|---|---|---|---|---|
| 09:59:41 | +281 / +260 | 82 / 0 | +4497 / +1756 | +23338 / +12303 | +0 | 965 |
| 09:59:46 | +192 / +161 | 82 / 0 | +4723 / +1758 | +24199 / +12673 | +0 | 965 |
| 09:59:51 | +38 / +36 | 82 / 0 | +4693 / +1712 | +23982 / +12512 | +0 | 965 |
| 09:59:56 | +155 / +146 | 82 / 0 | +4555 / +1732 | +23555 / +12330 | +0 | 967 |
| 10:00:01 | +74 / +72 | 82 / 0 | +4653 / +1653 | +23944 / +12399 | +0 | 963 |
| 10:00:06 | +113 / +92 | 82 / 0 | +4758 / +1651 | +24177 / +12598 | +0 | 687 |
| 10:00:11 | +50 / +43 | 82 / 0 | +4455 / +1712 | +23200 / +12066 | +0 | 22 |
| 10:00:16 | +133 / +111 | 82 / 0 | +4606 / +1743 | +23767 / +12383 | +0 | 23 |
| 10:00:21 | +41 / +41 | 82 / 0 | +4827 / +1725 | +24394 / +12700 | +0 | 22 |
| 10:00:26 | +114 / +94 | 82 / 0 | +4610 / +1676 | +23580 / +12291 | +0 | 22 |
| 10:00:31 | +46 / +44 | 82 / 0 | +4658 / +1756 | +23904 / +12435 | +0 | 22 |
| 10:00:36 | +106 / +92 | 82 / 0 | +4591 / +1691 | +23580 / +12297 | +0 | 22 |
| 10:00:41 | +200 / +111 | 82 / 0 | +4806 / +1726 | +24462 / +12734 | +0 | 23 |
| 10:00:46 | +331 / +292 | 82 / 0 | +4605 / +1692 | +23693 / +12373 | +0 | 20 |
| 10:00:51 | +6 / +3 | 82 / 0 | +4681 / +1698 | +23801 / +12408 | +0 | 20 |
| 10:00:56 | +216 / +188 | 82 / 0 | +4577 / +1679 | +23537 / +12236 | +0 | 22 |
| 10:01:01 | +61 / +65 | 82 / 0 | +4635 / +1646 | +23593 / +12265 | +0 | 22 |
| 10:09:46 | +423 / +314 | 86 / 0 | +299 / +544 | +3441 / +2427 | +80 | 36 |
| 10:09:51 | +125 / +99 | 86 / 0 | +333 / +477 | +2567 / +1702 | +114 | 37 |
| 10:09:56 | +106 / +94 | 86 / 0 | +137 / +315 | +1799 / +2132 | +6 | 39 |
| 10:10:01 | +166 / +94 | 86 / 0 | +758 / +1243 | +5920 / +7584 | +9 | 41 |
| 10:10:06 | +282 / +57 | 86 / 0 | +1747 / +3361 | +14494 / +22344 | +81 | 98 |
| 10:10:11 | +344 / +23 | 86 / 0 | +6 / +4 | +332 / +13 | +0 | 49 |
| 10:10:16 | +194 / +7 | 86 / 0 | +9 / +3 | +788 / +12 | +0 | 111 |
| 10:10:21 | +368 / +33 | 86 / 0 | +17 / +4 | +315 / +11 | +0 | 115 |
| 10:10:26 | +242 / +24 | 86 / 0 | +7 / +2 | +265 / +8 | +0 | 127 |
| 10:10:31 | +130 / +2 | 86 / 0 | +12 / +1 | +254 / +9 | +0 | 118 |
| 10:10:36 | +276 / +0 | 86 / 0 | +9 / +0 | +258 / +8 | +0 | 129 |
| 10:10:41 | +707 / +509 | 86 / 0 | +18 / +22 | +179 / +58 | +0 | 69 |
| 10:10:46 | +147 / +113 | 86 / 0 | +8 / +8 | +64 / +47 | +0 | 57 |
| 10:10:51 | +103 / +127 | 86 / 0 | +4 / +4 | +22 / +12 | +0 | 54 |
| 10:10:56 | +24 / +34 | 86 / 0 | +2 / +2 | +20 / +6 | +0 | 50 |

- **The link drops (09:59:46-51Z and 10:00:46-51Z):** the card's packets fall to 38/36 and 6/3 in those 5 s while the game's stream through the overlay (≈4,600 out / 1,700 in per 5 s, all inside the hub) goes on unchanged; no rx_missed, no rx_errors there.
- **The movie's first seconds (10:10:01-06Z):** the burst again — the overlay 3,361 packets in, the loopback 14,494, UDP 22,344 in 5 s, 81 UDP buffer overflows; the card's received count falls 94 → 57 → 23 → 7 and stays near nothing until the emulator's end; at 10:10:41Z it receives 509 (the backlog answered).

## The probe's table, per stage

The NIC column is the card's packets sent / received in the 10 s before the line, its errors / drops (all kinds summed, from the kernel's counters), then the card's own `rx_errors` / `rx_missed` (running totals) and any link down-up in those 10 s. A line per minute; a line per 10 s in any minute where something moved.

### Stage 0

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop; the card's rx_errors / rx_missed | load, free MB |
|---|---|---|---|---|---|---|
| 09:46 | 0 / 5 | 0 of 4 / 22 | up | (none active) | +129/+109, 0/6; card rx_err 82 miss 0 | 0.11, 12363 |
| 09:47 | 0 / 5 | 0 of 19 / 23 | up | (none active) | +94/+95, 0/6; card rx_err 82 miss 0 | 0.08, 12360 |
| 09:48 | 0 / 5 | 0 of 24 / 24 | up | (none active) | +77/+81, 0/6; card rx_err 82 miss 0 | 0.11, 12370 |
| 09:49 | 0 / 5 | 0 of 24 / 23 | up | (none active) | +114/+109, 0/6; card rx_err 82 miss 0 | 0.04, 12374 |
| 09:50 | 0 / 5 | 0 of 17 / 23 | up | (none active) | +81/+92, 0/6; card rx_err 82 miss 0 | 0.12, 12365 |

### Stage 1

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop; the card's rx_errors / rx_missed | load, free MB |
|---|---|---|---|---|---|---|
| 09:50 | 0 / 5 | 0 of 7 / 22 | up | (none active) | +155/+150, 0/6; card rx_err 82 miss 0 | 0.33, 11060 |
| 09:51 | 0 / 5 | 0 of 24 / 22 | up | peer3:direct→the hub's own (LAN) | +132/+119, 0/6; card rx_err 82 miss 0 | 0.90, 9374 |
| 09:52 | 0 / 5 | 0 of 24 / 22 | up | peer3:direct→the hub's own (LAN) | +85/+81, 0/6; card rx_err 82 miss 0 | 0.54, 9375 |
| 09:53 | 0 / 5 | 0 of 24 / 23 | up | peer3:direct→the hub's own (LAN) | +76/+71, 0/6; card rx_err 82 miss 0 | 0.29, 9373 |
| 09:54 | 0 / 5 | 0 of 13 / 23 | up | peer3:direct→the hub's own (LAN) | +92/+96, 0/6; card rx_err 82 miss 0 | 0.24, 9388 |

### Stage 2 (the game from 09:54:55.9Z; END 10:07:05.5Z)

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop; the card's rx_errors / rx_missed | load, free MB |
|---|---|---|---|---|---|---|
| 09:54 | 0 / 7 | 0 of 11 / 23 | up | peer3:direct→the hub's own (LAN) | +98/+94, 0/6; card rx_err 82 miss 0 | 0.27, 9372 |
| 09:55 | 0 / 6 | 0 of 24 / 22 | up | peer3:direct→the hub's own (LAN) | +151/+137, 0/6; card rx_err 82 miss 0 | 3.19, 9151 |
| 09:56 | 0 / 4 | 0 of 24 / 23 | up | peer3:direct→the hub's own (LAN) | +218/+188, 0/6; card rx_err 82 miss 0 | 3.82, 9147 |
| 09:57 | 0 / 5 | 0 of 24 / 22 | up | peer3:direct→the hub's own (LAN) | +333/+325, 0/6; card rx_err 82 miss 0 | 3.87, 9147 |
| 09:58 | 0 / 5 | 0 of 24 / 23 | up | peer3:direct→the hub's own (LAN) | +160/+134, 0/6; card rx_err 82 miss 0 | 5.32, 9160 |
| 09:59:0 | 0 / 4 | 0 of 4 / 22 | up | peer3:direct→the hub's own (LAN) | +1341/+759, 0/6; card rx_err 82 miss 0 | 4.89, 9163 |
| 09:59:1 | 0 / 4 | 0 of 4 / 21 | up | peer3:direct→the hub's own (LAN) | +2918/+1562, 0/6; card rx_err 82 miss 0 | 4.77, 9159 |
| 09:59:2 | 0 / 5 | 0 of 4 / 21 | up | peer3:direct→the hub's own (LAN) | +151/+129, 0/6; card rx_err 82 miss 0 | 4.94, 9158 |
| 09:59:3 | 0 / 5 | 0 of 4 / 23 | up | peer3:direct→the hub's own (LAN) | +162/+144, 0/6; card rx_err 82 miss 0 | 5.88, 9161 |
| 09:59:4 | 0 / 5 | 0 of 4 / 21 | up | peer3:direct→the hub's own (LAN) | +484/+429, 0/6; card rx_err 82 miss 0 | 6.61, 9147 |
| 09:59:5 | 4 / 1004 | 0 of 4 / 1098 | up | peer3:direct→the hub's own (LAN) | +215/+92, 0/10; card rx_err 82 miss 0; LINK DOWN/UP x1 | 6.71, 9144 |
| 10:00:0 | 0 / 5 | 0 of 4 / 22 | up | peer3:direct→the hub's own (LAN) | +155/+245, 0/10; card rx_err 82 miss 0 | 6.72, 9159 |
| 10:00:1 | 0 / 4 | 0 of 4 / 22 | up | peer3:direct→the hub's own (LAN) | +163/+137, 0/10; card rx_err 82 miss 0 | 6.38, 9158 |
| 10:00:2 | 0 / 5 | 0 of 4 / 22 | up | peer3:direct→the hub's own (LAN) | +181/+158, 0/10; card rx_err 82 miss 0 | 6.50, 9150 |
| 10:00:3 | 0 / 5 | 0 of 4 / 21 | up | peer3:direct→the hub's own (LAN) | +149/+131, 0/10; card rx_err 82 miss 0 | 7.97, 9155 |
| 10:00:4 | 4 / 1004 | 0 of 3 / 21 | up | peer3:direct→the hub's own (LAN) | +486/+354, 0/10; card rx_err 82 miss 0 | 8.63, 9155 |
| 10:00:5 | 1 / 1002 | 0 of 4 / 2563 | up | peer3:direct→the hub's own (LAN) | +222/+202, 0/15; card rx_err 82 miss 0; LINK DOWN/UP x1 | 8.42, 9157 |
| 10:01:0 | 0 / 5 | 0 of 4 / 21 | up | peer3:direct→the hub's own (LAN) | +219/+197, 0/15; card rx_err 82 miss 0 | 7.89, 9147 |
| 10:01:1 | 0 / 5 | 0 of 4 / 22 | up | peer3:direct→the hub's own (LAN) | +179/+153, 0/15; card rx_err 82 miss 0 | 7.79, 9132 |
| 10:01:2 | 0 / 5 | 0 of 4 / 20 | up | peer3:direct→the hub's own (LAN) | +185/+163, 0/15; card rx_err 82 miss 0 | 7.93, 9145 |
| 10:01:3 | 0 / 6 | 0 of 4 / 21 | up | peer3:direct→the hub's own (LAN) | +205/+185, 0/15; card rx_err 82 miss 0 | 7.66, 9152 |
| 10:01:4 | 0 / 5 | 0 of 4 / 22 | up | peer3:direct→the hub's own (LAN) | +227/+190, 0/15; card rx_err 82 miss 0 | 7.97, 9143 |
| 10:01:5 | 2 / 1004 | 0 of 4 / 22 | up | peer3:direct→the hub's own (LAN) | +176/+156, 0/15; card rx_err 82 miss 0 | 7.38, 9148 |
| 10:02:0 | 1 / 1003 | 0 of 4 / 22 | up | peer3:direct→the hub's own (LAN) | +185/+119, 0/15; card rx_err 82 miss 0 | 9.07, 9147 |
| 10:02:1 | 4 / 1004 | 0 of 4 / 685 | up | peer3:direct→the hub's own (LAN) | +198/+134, 0/15; card rx_err 82 miss 0 | 8.63, 9145 |
| 10:02:2 | 2 / 1004 | 0 of 2 / 685 | up | peer3:direct→the hub's own (LAN) | +162/+106, 0/15; card rx_err 82 miss 0 | 8.57, 9149 |
| 10:02:3 | 1 / 1002 | 0 of 3 / 519 | up | peer3:direct→the hub's own (LAN) | +167/+122, 0/15; card rx_err 82 miss 0 | 7.55, 9149 |
| 10:02:4 | 2 / 1003 | 0 of 3 / 100 | up | peer3:direct→the hub's own (LAN) | +287/+168, 0/15; card rx_err 82 miss 0 | 6.85, 9136 |
| 10:02:5 | 1 / 1003 | 0 of 2 / 24 | up | peer3:direct→the hub's own (LAN) | +187/+103, 0/15; card rx_err 82 miss 0 | 6.84, 9142 |
| 10:03:0 | 1 / 1002 | 0 of 1 / 23 | up | peer3:direct→the hub's own (LAN) | +274/+160, 0/15; card rx_err 82 miss 0 | 6.17, 9140 |
| 10:03:1 | 3 / 1003 | 0 of 4 / 272 | up | peer3:direct→the hub's own (LAN) | +220/+143, 0/15; card rx_err 83 miss 0 | 6.72, 9134 |
| 10:03:2 | 2 / 1003 | 0 of 3 / 21 | up | peer3:direct→the hub's own (LAN) | +140/+110, 0/15; card rx_err 83 miss 0 | 6.07, 9137 |
| 10:03:3 | 4 / 1005 | 0 of 1 / 21 | up | peer3:direct→the hub's own (LAN) | +219/+110, 0/15; card rx_err 83 miss 0 | 5.43, 9141 |
| 10:03:4 | 5 / 1003 | 0 of 2 / 1578 | up | peer3:direct→the hub's own (LAN) | +267/+158, 0/15; card rx_err 83 miss 0 | 5.05, 9134 |
| 10:03:5 | 2 / 1003 | 0 of 3 / 703 | up | peer3:direct→the hub's own (LAN) | +595/+430, 0/15; card rx_err 83 miss 0 | 4.65, 9150 |
| 10:04:0 | 0 / 4 | 0 of 2 / 675 | up | peer3:direct→the hub's own (LAN) | +136/+56, 0/15; card rx_err 83 miss 0 | 4.32, 9147 |
| 10:04:1 | 2 / 1003 | 0 of 3 / 717 | up | peer3:direct→the hub's own (LAN) | +203/+155, 0/15; card rx_err 84 miss 0 | 4.03, 9144 |
| 10:04:2 | 1 / 1003 | 0 of 3 / 717 | up | peer3:direct→the hub's own (LAN) | +163/+134, 0/15; card rx_err 85 miss 0 | 3.71, 9143 |
| 10:04:3 | 0 / 5 | 0 of 1 / 20 | up | peer3:direct→the hub's own (LAN) | +174/+147, 0/15; card rx_err 85 miss 0 | 4.00, 9153 |
| 10:04:4 | 0 / 6 | 0 of 2 / 712 | up | peer3:direct→the hub's own (LAN) | +638/+412, 0/15; card rx_err 85 miss 0 | 3.61, 9130 |
| 10:04:5 | 1 / 1003 | 0 of 3 / 683 | up | peer3:direct→the hub's own (LAN) | +161/+124, 0/15; card rx_err 85 miss 0 | 3.69, 9142 |
| 10:05:0 | 2 / 1003 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +207/+124, 0/15; card rx_err 85 miss 0 | 3.43, 9141 |
| 10:05:1 | 0 / 6 | 0 of 3 / 270 | up | peer3:direct→the hub's own (LAN) | +639/+417, 0/15; card rx_err 85 miss 0 | 3.70, 9136 |
| 10:05:2 | 3 / 1003 | 0 of 1 / 21 | up | peer3:direct→the hub's own (LAN) | +285/+171, 0/15; card rx_err 85 miss 0 | 3.44, 9142 |
| 10:05:3 | 2 / 1003 | 0 of 4 / 704 | up | peer3:direct→the hub's own (LAN) | +236/+130, 0/15; card rx_err 85 miss 0 | 3.46, 9142 |
| 10:05:4 | 0 / 5 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +207/+167, 0/15; card rx_err 85 miss 0 | 4.27, 9124 |
| 10:05:5 | 1 / 1003 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +154/+131, 0/15; card rx_err 86 miss 0 | 3.92, 9139 |
| 10:06:0 | 4 / 1004 | 0 of 4 / 261 | up | peer3:direct→the hub's own (LAN) | +227/+132, 0/15; card rx_err 86 miss 0 | 3.85, 9135 |
| 10:06:1 | 0 / 4 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +182/+122, 0/15; card rx_err 86 miss 0 | 3.63, 9136 |
| 10:06:2 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +156/+133, 0/15; card rx_err 86 miss 0 | 4.09, 9134 |
| 10:06:3 | 1 / 1003 | 0 of 3 / 265 | up | peer3:direct→the hub's own (LAN) | +253/+164, 0/15; card rx_err 86 miss 0 | 5.03, 9133 |
| 10:06:4 | 1 / 1003 | 0 of 3 / 21 | up | peer3:direct→the hub's own (LAN) | +272/+196, 0/15; card rx_err 86 miss 0 | 6.07, 9135 |
| 10:06:5 | 3 / 1003 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +173/+153, 0/15; card rx_err 86 miss 0 | 6.51, 9140 |
| 10:07:0 | 2 / 1003 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +112/+74, 0/15; card rx_err 86 miss 0 | 6.15, 9155 |
| 10:07:1 | 1 / 1002 | 0 of 1 / 20 | up | peer3:direct→the hub's own (LAN) | +286/+185, 0/15; card rx_err 86 miss 0 | 5.20, 9259 |

### Stage 3 (the menu from 10:07:06Z; the cut 10:09:27-38Z; the movie 10:10:01Z; the loss; after)

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop; the card's rx_errors / rx_missed | load, free MB |
|---|---|---|---|---|---|---|
| 10:07:1 | 1 / 1003 | 0 of 2 / 23 | up | - | - | - |
| 10:07:2 | 3 / 1003 | 0 of 3 / 21 | up | peer3:direct→the hub's own (LAN) | +0/+0, 0/15; card rx_err 86 miss 0 | 4.47, 9244 |
| 10:07:3 | 4 / 1004 | 0 of 3 / 20 | up | peer3:direct→the hub's own (LAN) | +136/+121, 0/15; card rx_err 86 miss 0 | 3.79, 9257 |
| 10:07:4 | 5 / 1004 | 0 of 3 / 20 | up | peer3:direct→the hub's own (LAN) | +166/+138, 0/15; card rx_err 86 miss 0 | 3.20, 9260 |
| 10:07:5 | 5 / 1003 | 0 of 3 / 20 | up | peer3:direct→the hub's own (LAN) | +106/+97, 0/15; card rx_err 86 miss 0 | 2.71, 9260 |
| 10:08:0 | 5 / 1003 | 0 of 3 / 22 | up | peer3:direct→the hub's own (LAN) | +99/+84, 0/15; card rx_err 86 miss 0 | 2.37, 9271 |
| 10:08:1 | 5 / 1003 | 0 of 3 / 19 | up | peer3:direct→the hub's own (LAN) | +135/+127, 0/15; card rx_err 86 miss 0 | 2.01, 9266 |
| 10:08:2 | 5 / 1003 | 0 of 3 / 23 | up | peer3:direct→the hub's own (LAN) | +115/+103, 0/15; card rx_err 86 miss 0 | 1.70, 9261 |
| 10:08:3 | 5 / 1003 | 0 of 3 / 22 | up | peer3:direct→the hub's own (LAN) | +98/+90, 0/15; card rx_err 86 miss 0 | 1.44, 9258 |
| 10:08:4 | 3 / 1003 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | +180/+154, 0/15; card rx_err 86 miss 0 | 1.36, 9245 |
| 10:08:5 | 2 / 1003 | 0 of 2 / 20 | up | peer3:direct→the hub's own (LAN) | +92/+87, 0/15; card rx_err 86 miss 0 | 1.15, 9258 |
| 10:09:0 | 3 / 1003 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | +80/+74, 0/15; card rx_err 86 miss 0 | 0.98, 9264 |
| 10:09:1 | 2 / 1003 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +96/+79, 0/15; card rx_err 86 miss 0 | 0.97, 9266 |
| 10:09:2 | 3 / 1004 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +137/+126, 0/15; card rx_err 86 miss 0 | 0.98, 9276 |
| 10:09:3 | 0 / 5 | 0 of 2 / 22 | up | peer3:relayed | +106/+106, 0/15; card rx_err 86 miss 0 | 0.91, 9269 |
| 10:09:4 | 0 / 4 | 0 of 1 / 20 | up | peer3:direct→the hub's own (LAN) | +988/+835, 0/15; card rx_err 86 miss 0 | 0.85, 9192 |
| 10:09:5 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +330/+272, 0/15; card rx_err 86 miss 0 | 0.88, 9188 |
| 10:10:0 | 8 / 1003 | 0 of 3 / 1798 | up | peer3:direct→the hub's own (LAN) | +427/+149, 0/15; card rx_err 86 miss 0 | 0.82, 9212 |
| 10:10:1 | 10 / 1003 | 2 of 2 / 8008 | up | peer3:direct→the hub's own (LAN) | +525/+35, 0/15; card rx_err 86 miss 0 | 0.77, 9231 |
| 10:10:2 | 8 / 1003 | 2 of 2 / 8009 | up | peer3:direct→the hub's own (LAN) | +637/+57, 0/15; card rx_err 86 miss 0 | 0.73, 9231 |
| 10:10:3 | 9 / 1004 | 2 of 4 / 8007 | up | peer3:direct→the hub's own (LAN) | +416/+2, 0/15; card rx_err 86 miss 0 | 0.69, 9233 |
| 10:10:4 | 0 / 5 | 0 of 3 / 1022 | up | (none active) | +851/+618, 0/15; card rx_err 86 miss 0 | 0.58, 12307 |
| 10:10:5 | 0 / 5 | 0 of 2 / 23 | up | (none active) | +128/+161, 0/15; card rx_err 86 miss 0 | 0.49, 12326 |
| 10:11 | 0 / 5 | 0 of 7 / 23 | up | (none active) | +335/+340, 0/15; card rx_err 86 miss 0 | 0.31, 12314 |

## The self-heal watcher's rows during the run (09:46-10:12Z)

None. The file had 7 rows before the run and 7 after. Its timer ran every minute (at :46 past); its checks at 10:09:46Z and 10:10:46Z fell before and after the loss (10:10:02-10:10:39Z).

## Saves and what was left

- **Hashes before (09:46:1xZ) and after (10:11:50Z), 272 lines each, `cmp` equal:** slots 1-3 of every game and their pictures, the index, every file of the states folders, the PS2 slot-8 file and its `.backup`, your two copies in `~/kept_for_user_2026-12-06/`. The recovery index and the switch-save index: absent before and after.
- **The game** ended by its owner (the emulator) with END → Don't Save; no SAVE pressed. **The movie** was ended by the probe's end of the emulator at the loss; its leftover source on the hub (an id, no runner) I stopped with the app's own STOP call (`POST /stop`, 200); the hub then read no game, no source.
- **The emulator:** ended by the probe; `emu.sh stop` after; its adb server ended; never rooted; the installed test build used; no test pairing, no drop-in, no companion restart.
- **Nothing left running:** no qemu, probe, side sampler, logcat, emulator adb server or guard watch.
- **The tree:** HEAD `3558564e`; this record added; nothing else changed by me (the NETWORK_TRIGGER_2 record from the run before is still uncommitted).
- **Left outside the tree, not deleted:** `~/ntrig3_scratch` (the probe's and the sampler's lines, the run log, the guard's folder, the logcat, the tables, the copied scripts). The logcat names the movie; the probe's lines hold no address or name.

## What I could not read

No capture (root), no kernel lines for the two link drops (`dmesg` refused, the journal not readable by this user) — **the kernel's lines for 09:59:40-10:01:00Z would say why the link dropped**; nothing from the router's side.
