1. **Missed router pings, this run (router's hardware acceleration off) beside the last (on):** stage 0 nothing **0** (0); stage 1 the emulator and the app on its menu **0** (0); stage 2 the game **53 in 12 min of play** — one at 40 s in, then steadily from **6 min 48 s in** (09:04:17Z), thickest in the last 3 minutes (last run: 34 in 8 min, from 4 min 40 s in); stage 3 **21 more after the game ended** — on the menu, during the cut and while the movie was found (last run: none for 92 s after the game, then misses after the cut) — **then the loss** (last run: the 21-s loss 3 s after the movie's start).
2. **Longest run of misses: 22 s, the loss** (outside it, 4 s). **Slowest lookup: 8.0 s, failed, during the loss**; outside the loss 0.9 s (09:06:43Z, the game).
3. **The loss:** the router stopped answering at **09:13:32Z, the second the movie's Start Over was chosen**, and answered again at 09:13:54Z (22 s); lookups slowed to 4.0 s, then failed (8.0 s) at 09:13:46Z and 09:13:55Z, and were back at 09:13:56Z; the overlay never read the relay down. The probe called it at 09:13:53Z and ended the emulator (09:13:53.3-09:13:54.3Z), so **this time the return and the emulator's end fall in the same second: whether it came back by itself (as last time) or because the emulator ended cannot be told apart.** The self-heal watcher wrote one "doubtful" row (09:13:44Z).
4. **With the router's hardware acceleration off, did the emulator's game still make the hub lose the router? Yes — not less:** more misses during the game (53 against 34), misses that did not stop when the game ended, and the same ~21-s loss at the same movie's start.
5. **What that proves and does not (one run each way):** turning the router's hardware acceleration off did not stop it, so that setting is not the cause on its own. It does not say whether the fault is the router's or the hub's card, nor what a real device does; and two single runs cannot say whether the differences (later first misses, misses after the game) mean anything.

---
memory_schema: 1
as_of: 2026-12-07
status: EVIDENCE — session A, under _cowork_prompt.txt (the network trigger replay with the router's hardware acceleration off, changed by the user by hand). Not a proof. The read line came at 08:43:10Z, outside the one closed time (16:30-16:45Z); limit 45 minutes (to 09:28Z). On HEAD 3558564e; `git status --short` showed only `_cowork_prompt.txt`. No real device played or watched at the first read or during the run. Stages 0-3 ran; the loss came in stage 3; stage 4 not run (a loss, and under 14 minutes left). No sudo, no nft, the router untouched and not logged into, no adb to any real device, nothing installed on one, no build (the emulator's test build was there), no source file edited, nothing reverted, stashed, reset, checked out or committed.
---

Times are UTC (the hub's clock). Addresses are named by kind only. "peer3" is the overlay's label for the emulator's own node; the two other online peers (class android) were idle and relayed throughout.

## How the run was watched

- **The guard** (`tools/proof_guard.py`): `start --limit-min 44` at 08:44:02Z (the companion's lines before: 27), `watch` under `setsid`. Registered: the probe, the side sampler, the logcat capture, the emulator, the emulator's device name. Beaten at every step and through its own `wait`; its heartbeat went 7 minutes unbeaten once (08:44:45-08:52:17Z, below) and it did not fire. Ended by my `end`; its watch wrote "the proof ended itself; the guard changed nothing" at 09:18:32Z. The companion's lines after: 27.
- **The probe**: last run's `probe.py`, unchanged but for its folder, from 08:44:05Z (before stage 0) to 09:18:09Z. One router ping a second; a lookup every 5 s; every 10 s the overlay (each online peer's class, path and the KIND of address a direct path goes to), the card's counters and link state, the hub's load and free memory. Its dead-man ended the emulator by itself at the loss.
- **The side sampler** (last run's `side.py`), every 5 s from 08:44:06Z: the card's, the overlay's and the loopback's packets, UDP counters, TCP connections by the KIND of far address.

## The stages

| stage | from - to (Z) | what ran | router misses (last run) | longest run | lookups over 1 s / failed | relay down | the emulator's path |
|---|---|---|---|---|---|---|---|
| 0 nothing | 08:44:15-08:48:15 | the probe | 0 (0) | — | 0 / 0 | 0 | — |
| (0, held on) | 08:48:15-08:52:17 | the probe; nothing else (my step that ends stage 0 was stopped by the user mid-wait; the stage's label stayed until I went on) | 0 | — | 0 / 0 | 0 | — |
| 1 the emulator and the app | 08:52:17-08:55:52 | booted (11 s), the app opened, REFRESH once (it opened blank), its menu from 08:53:07Z | 0 (0) | — | 0 / 0 | 0 | direct → the hub's own (LAN) |
| 2 the game | 08:55:55-09:09:51 | the same SNES game (same id as last run), Start Fresh 08:57:29Z, played 12 min, END → Don't Save 09:09:38.9Z; no SAVE | **53 during play** (34): 08:58:09, then from 09:04:17 | 4 s (09:07:40) | 0 / 0 (max 0.9 s) | 0 | direct → the hub's own (LAN) |
| 3 the menu | 09:09:51-09:12:01 | the app's menu | 4 (incl. 09:09:39, the game's end second) (0) | 1 s | 0 / 0 | 0 | direct |
| 3 the cut | 09:12:01-09:12:11 | wifi and data off 10 s, on | 2 (09:12:00-01) | 2 s | 0 / 0 | 0 | direct |
| 3 to the movie | 09:12:11-09:13:32 | VOD > Movies; last run's movie found by its name; Start Over 09:13:32.1Z | 15, thickest 09:13:14-24 | 4 s (09:13:21) | 0 / 0 | 0 | direct |
| 3 the loss | 09:13:32-09:13:54 | the movie's first seconds | **22 (the LOSS)** (21-s loss) | **22 s** | 2 / 1 (4.0 s answered, 8.0 s failed) | 0 | direct → the hub's own (LAN), to the end |
| after | 09:13:54-09:18:09 | the emulator ended by the probe | 0 | — | 2 / 1 (8.0 s failed at 09:13:55, then 1.0 s) | 0 | relayed after its end |

- **Not as last run:** the movie list's first tile is now a folder, so last run's movie was found by its file name (read from last run's log; the same file, checked against the app's `Opening media` line). The game was found by its id in the hub's local library file (the list call the old helper used is now refused: no test session). The app's start lines were as last time: `start path=overlay_in_app why=lan_silent`, `state=ready conn=relayed`; the hub's overlay read the emulator's node direct to the hub's own LAN address from its first read.
- **Every missed ping (hh:mm:ss):** 08:58:09 | 09:04:17 09:05:01 09:05:47 09:06:39 09:06:43 09:06:49 09:06:52-53 09:06:58 09:07:02 09:07:05 09:07:07 09:07:18 09:07:24-25 09:07:35 09:07:38 09:07:40-44 09:07:58 09:08:03-06 09:08:09 09:08:11 09:08:15-16 09:08:19 09:08:22 09:08:25 09:08:27 09:08:31 09:08:34 09:08:36 09:08:38 09:08:40 09:08:42 09:08:47 09:08:51 09:08:57-58 09:09:00-01 09:09:09 09:09:15 09:09:18 09:09:35 09:09:37-39 (the game ended 09:09:38.9) | 09:09:58 09:10:00 09:11:00 09:12:00-01 (the cut began 09:12:01) 09:12:11 09:12:15 09:12:21 09:12:30 09:12:45 09:12:50-51 09:13:00 09:13:14 09:13:16-17 09:13:21-24 | **09:13:32-09:13:53 (the loss)** | none after.

## At the loss (the probe's rows)

- 09:13:53.310Z LOSS called: "router silent 20 s", began 09:13:32.245Z, stage 3.
- The peers then: peer3 (the emulator's node) **direct, to the hub's own LAN address**; the two others idle, relayed. The overlay running, online, a relay, no health words.
- Running then (top of the CPU list): the emulator's qemu (179 %), its `netsimd` (16 %), python3 (the probe and sampler), the desktop's own.
- 09:13:53.3-09:13:54.3Z: the emulator ended the guard's way (`emu kill` rc 0, the process gone in 1.0 s).
- The returns: **the router at 09:13:54.3Z** (its ping sent while the end was under way; 22.1 s after the loss began); **lookups at 09:13:56Z** (8.0 s failed at 09:13:55Z, then 1.0 s, then normal); the relay never read down. Last run the router had answered before the end began; this time it cannot be told which came first.
- **The card during the loss:** link up, no error, drop or carrier change; it kept sending (67-225 packets per 5 s) and received almost nothing (4-21) — the same shape as last run.

## Stage 3 from the side sampler (every 5 s)

| time (Z) | card out / in packets | overlay out / in packets | loopback packets / UDP datagrams in | UDP buffer overflows | TCP connections to public addresses |
|---|---|---|---|---|---|
| 09:13:05 | +173 / +161 | +291 / +412 | +2030 / +2230 | +48 | 51 |
| 09:13:10 | +107 / +110 | +250 / +340 | +2026 / +1562 | +58 | 51 |
| 09:13:15 | +80 / +76 | +242 / +440 | +2519 / +2259 | +135 | 50 |
| 09:13:20 | +476 / +355 | +12 / +11 | +635 / +32 | +0 | 37 |
| 09:13:25 | +116 / +99 | +500 / +795 | +4020 / +3213 | +112 | 21 |
| 09:13:30 | +176 / +174 | +253 / +330 | +1905 / +1580 | +27 | 21 |
| 09:13:35 | +184 / +15 | +2436 / +4458 | +19163 / +27536 | +229 | 49 |
| 09:13:40 | +225 / +21 | +6 / +4 | +277 / +20 | +0 | 21 |
| 09:13:45 | +161 / +17 | +7 / +1 | +307 / +16 | +0 | 25 |
| 09:13:50 | +67 / +4 | +10 / +1 | +298 / +10 | +0 | 24 |
| 09:13:55 | +228 / +151 | +12 / +14 | +215 / +20 | +0 | 24 |
| 09:14:00 | +88 / +74 | +2 / +3 | +24 / +10 | +0 | 25 |
| 09:14:05 | +52 / +45 | +3 / +2 | +22 / +3 | +0 | 25 |
| 09:14:10 | +70 / +61 | +2 / +2 | +22 / +2 | +0 | 25 |

- The movie's first seconds (09:13:30-35Z) are the burst again: the overlay 4,458 packets in, the loopback 19,163, UDP 27,536 in 5 s, 229 UDP buffer overflows; **the card quiet (184 out, 15 in)**. The router stops answering in that same second.
- At 09:13:55Z the card receives 151 in 5 s: the backlog answered.

## The probe's table, per stage

The NIC column is the card's packets sent / received in the 10 s before the line, and its errors / drops (all kinds summed). A line per minute; a line per 10 s in any minute where something moved. "Lookups failed / max ms" counts the lines that carry a fresh lookup.

### Stage 0 (its label ran on to 08:52:17Z; nothing else ran)

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop | load, free MB |
|---|---|---|---|---|---|---|
| 08:44 | 0 / 5 | 0 of 9 / 23 | up | (none active) | +246/+227, 0/0 | 0.06, 12414 |
| 08:45 | 0 / 5 | 0 of 21 / 24 | up | (none active) | +398/+356, 0/0 | 0.08, 12427 |
| 08:46 | 0 / 5 | 0 of 24 / 24 | up | (none active) | +247/+225, 0/0 | 0.03, 12431 |
| 08:47 | 0 / 6 | 0 of 24 / 24 | up | (none active) | +302/+279, 0/0 | 0.08, 12436 |
| 08:48 | 0 / 5 | 0 of 24 / 23 | up | (none active) | +244/+228, 0/0 | 0.07, 12435 |
| 08:49 | 0 / 5 | 0 of 24 / 25 | up | (none active) | +211/+189, 0/0 | 0.10, 12440 |
| 08:50 | 0 / 5 | 0 of 24 / 24 | up | (none active) | +164/+141, 0/0 | 0.08, 12431 |
| 08:51 | 0 / 5 | 0 of 24 / 25 | up | (none active) | +315/+295, 0/0 | 0.11, 12399 |
| 08:52 | 0 / 5 | 0 of 6 / 24 | up | (none active) | +193/+195, 0/0 | 0.08, 12404 |

### Stage 1

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop | load, free MB |
|---|---|---|---|---|---|---|
| 08:52 | 0 / 5 | 0 of 18 / 23 | up | peer3:direct→the hub's own (LAN) | +378/+318, 0/0 | 0.70, 9374 |
| 08:53 | 0 / 5 | 0 of 24 / 25 | up | peer3:direct→the hub's own (LAN) | +176/+158, 0/0 | 0.32, 9376 |
| 08:54 | 0 / 5 | 0 of 24 / 23 | up | peer3:direct→the hub's own (LAN) | +180/+157, 0/0 | 0.37, 9386 |
| 08:55 | 0 / 8 | 0 of 22 / 24 | up | peer3:direct→the hub's own (LAN) | +200/+204, 0/0 | 0.21, 9396 |

### Stage 2 (the game from 08:57:29Z; END 09:09:38.9Z)

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop | load, free MB |
|---|---|---|---|---|---|---|
| 08:55 | 0 / 5 | 0 of 2 / 20 | up | - | - | - |
| 08:56 | 0 / 5 | 0 of 24 / 23 | up | peer3:direct→the hub's own (LAN) | +319/+303, 0/0 | 0.61, 9354 |
| 08:57 | 0 / 5 | 0 of 15 / 25 | up | peer3:direct→the hub's own (LAN) | +503/+455, 0/0 | 2.10, 9166 |
| 08:58:0 | 1 / 1003 | 0 of 2 / 24 | up | peer3:direct→the hub's own (LAN) | +228/+188, 0/0 | 2.61, 9176 |
| 08:58:1 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +225/+188, 0/0 | 2.74, 9177 |
| 08:58:2 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +196/+164, 0/0 | 4.11, 9181 |
| 08:58:3 | 0 / 4 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | +178/+146, 0/0 | 4.67, 9180 |
| 08:58:4 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +244/+180, 0/0 | 5.00, 9155 |
| 08:58:5 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +225/+201, 0/0 | 4.61, 9177 |
| 08:59 | 0 / 5 | 0 of 12 / 25 | up | peer3:direct→the hub's own (LAN) | +233/+221, 0/0 | 5.09, 9158 |
| 09:00 | 0 / 5 | 0 of 12 / 24 | up | peer3:direct→the hub's own (LAN) | +257/+232, 0/0 | 5.95, 9179 |
| 09:01 | 0 / 5 | 0 of 12 / 24 | up | peer3:direct→the hub's own (LAN) | +210/+181, 0/0 | 7.31, 9197 |
| 09:02 | 0 / 5 | 0 of 12 / 23 | up | peer3:direct→the hub's own (LAN) | +220/+188, 0/0 | 5.76, 9183 |
| 09:03 | 0 / 5 | 0 of 12 / 60 | up | peer3:direct→the hub's own (LAN) | +225/+188, 0/0 | 6.66, 9168 |
| 09:04:0 | 0 / 6 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +328/+277, 0/0 | 6.90, 9170 |
| 09:04:1 | 1 / 1003 | 0 of 3 / 22 | up | peer3:direct→the hub's own (LAN) | +4109/+2157, 0/0 | 7.47, 9175 |
| 09:04:2 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +215/+174, 0/0 | 6.77, 9174 |
| 09:04:3 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +221/+190, 0/0 | 6.70, 9178 |
| 09:04:4 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +496/+423, 0/0 | 7.42, 9157 |
| 09:04:5 | 0 / 4 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | +226/+195, 0/0 | 6.59, 9180 |
| 09:05:0 | 1 / 1003 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +195/+152, 0/0 | 6.95, 9175 |
| 09:05:1 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +204/+171, 0/0 | 6.42, 9182 |
| 09:05:2 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +210/+184, 0/0 | 8.17, 9173 |
| 09:05:3 | 0 / 6 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | +191/+158, 0/0 | 7.76, 9179 |
| 09:05:4 | 1 / 1002 | 0 of 3 / 23 | up | peer3:direct→the hub's own (LAN) | +198/+147, 0/0 | 8.87, 9162 |
| 09:05:5 | 0 / 5 | 0 of 2 / 24 | up | peer3:direct→the hub's own (LAN) | +220/+178, 0/0 | 7.90, 9196 |
| 09:06:0 | 0 / 5 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +174/+144, 0/0 | 7.32, 9190 |
| 09:06:1 | 0 / 4 | 0 of 2 / 34 | up | peer3:direct→the hub's own (LAN) | +175/+137, 0/0 | 6.86, 9188 |
| 09:06:2 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +213/+175, 0/0 | 6.42, 9190 |
| 09:06:3 | 1 / 1003 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +185/+154, 0/0 | 5.90, 9186 |
| 09:06:4 | 2 / 1004 | 0 of 3 / 717 | up | peer3:direct→the hub's own (LAN) | +299/+122, 0/0 | 6.06, 9172 |
| 09:06:5 | 3 / 1003 | 0 of 3 / 23 | up | peer3:direct→the hub's own (LAN) | +484/+342, 0/0 | 5.51, 9197 |
| 09:07:0 | 3 / 1003 | 0 of 4 / 24 | up | peer3:direct→the hub's own (LAN) | +352/+167, 0/0 | 6.76, 9176 |
| 09:07:1 | 1 / 1003 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +819/+604, 0/0 | 7.20, 9195 |
| 09:07:2 | 2 / 1003 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +193/+159, 0/0 | 7.39, 9195 |
| 09:07:3 | 2 / 1003 | 0 of 3 / 255 | up | peer3:direct→the hub's own (LAN) | +489/+286, 0/0 | 6.71, 9173 |
| 09:07:4 | 4 / 1004 | 0 of 3 / 23 | up | peer3:direct→the hub's own (LAN) | +399/+238, 0/0 | 8.03, 9187 |
| 09:07:5 | 1 / 1002 | 0 of 3 / 698 | up | peer3:direct→the hub's own (LAN) | +183/+103, 0/0 | 7.46, 9176 |
| 09:08:0 | 5 / 1003 | 0 of 3 / 23 | up | peer3:direct→the hub's own (LAN) | +236/+169, 0/0 | 6.70, 9181 |
| 09:08:1 | 4 / 1004 | 0 of 2 / 301 | up | peer3:direct→the hub's own (LAN) | +242/+134, 0/0 | 7.01, 9185 |
| 09:08:2 | 3 / 1004 | 0 of 3 / 301 | up | peer3:direct→the hub's own (LAN) | +471/+191, 0/0 | 6.48, 9168 |
| 09:08:3 | 4 / 1003 | 0 of 1 / 53 | up | peer3:direct→the hub's own (LAN) | +254/+146, 0/0 | 5.71, 9180 |
| 09:08:4 | 3 / 1003 | 0 of 2 / 496 | up | peer3:direct→the hub's own (LAN) | +267/+163, 0/0 | 5.77, 9169 |
| 09:08:5 | 3 / 1003 | 0 of 5 / 866 | up | peer3:direct→the hub's own (LAN) | +225/+117, 0/0 | 5.34, 9181 |
| 09:09:0 | 3 / 1003 | 0 of 3 / 300 | up | peer3:direct→the hub's own (LAN) | +197/+132, 0/0 | 5.82, 9169 |
| 09:09:1 | 2 / 1004 | 0 of 3 / 55 | up | peer3:direct→the hub's own (LAN) | +187/+142, 0/0 | 5.47, 9163 |
| 09:09:2 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +185/+137, 0/0 | 5.84, 9174 |
| 09:09:3 | 4 / 1003 | 0 of 3 / 21 | up | peer3:direct→the hub's own (LAN) | +136/+116, 0/0 | 5.56, 9228 |
| 09:09:4 | 0 / 4 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +673/+554, 0/0 | 4.86, 9313 |
| 09:09:5 | 0 / 4 | 0 of 0 / 0 | up | - | - | - |

### Stage 3 (the menu 09:09:51Z; the cut 09:12:01-11Z; the movie 09:13:32Z; the loss; after)

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop | load, free MB |
|---|---|---|---|---|---|---|
| 09:09:5 | 1 / 1003 | 0 of 3 / 22 | up | peer3:direct→the hub's own (LAN) | +0/+0, 0/0 | 4.11, 9300 |
| 09:10:0 | 1 / 1003 | 0 of 2 / 50 | up | peer3:direct→the hub's own (LAN) | +162/+146, 0/0 | 3.64, 9296 |
| 09:10:1 | 0 / 5 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +149/+147, 0/0 | 3.08, 9318 |
| 09:10:2 | 0 / 4 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +133/+118, 0/0 | 2.60, 9316 |
| 09:10:3 | 0 / 5 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | +133/+108, 0/0 | 2.20, 9315 |
| 09:10:4 | 0 / 4 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +148/+121, 0/0 | 1.94, 9327 |
| 09:10:5 | 0 / 4 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +140/+120, 0/0 | 1.64, 9327 |
| 09:11:0 | 1 / 1003 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +105/+98, 0/0 | 1.39, 9324 |
| 09:11:1 | 0 / 4 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +93/+85, 0/0 | 1.25, 9317 |
| 09:11:2 | 0 / 4 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +94/+93, 0/0 | 1.06, 9324 |
| 09:11:3 | 0 / 4 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +89/+82, 0/0 | 0.90, 9324 |
| 09:11:4 | 0 / 5 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +189/+163, 0/0 | 0.76, 9262 |
| 09:11:5 | 0 / 4 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | +116/+105, 0/0 | 0.72, 9221 |
| 09:12:0 | 2 / 1003 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +207/+193, 0/0 | 0.61, 9268 |
| 09:12:1 | 2 / 1003 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +241/+191, 0/0 | 0.51, 9292 |
| 09:12:2 | 1 / 1003 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +582/+507, 0/0 | 0.51, 9300 |
| 09:12:3 | 1 / 1003 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +177/+163, 0/0 | 0.43, 9299 |
| 09:12:4 | 1 / 1003 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +347/+296, 0/0 | 0.44, 9313 |
| 09:12:5 | 2 / 1003 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +269/+154, 0/0 | 0.37, 9325 |
| 09:13:0 | 1 / 1004 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +300/+279, 0/0 | 0.32, 9321 |
| 09:13:1 | 3 / 1003 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | +250/+244, 0/0 | 0.42, 9302 |
| 09:13:2 | 4 / 1003 | 0 of 3 / 23 | up | peer3:direct→the hub's own (LAN) | +586/+445, 0/0 | 0.43, 9308 |
| 09:13:3 | 8 / 1003 | 0 of 2 / 3961 | up | peer3:direct→the hub's own (LAN) | +335/+197, 0/0 | 0.36, 9299 |
| 09:13:4 | 10 / 1004 | 2 of 2 / 8010 | up | peer3:direct→the hub's own (LAN) | +416/+40, 0/0 | 0.47, 9268 |
| 09:13:5 | 4 / 1003 | 1 of 2 / 8008 | up | peer3:direct→the hub's own (LAN) | +208/+84, 0/0 | 0.70, 12352 |
| 09:14 | 0 / 5 | 0 of 12 / 1023 | up | (none active) | +172/+155, 0/0 | 0.31, 12374 |
| 09:15 | 0 / 5 | 0 of 12 / 27 | up | (none active) | +113/+107, 0/0 | 0.11, 12384 |
| 09:16 | 0 / 5 | 0 of 12 / 25 | up | (none active) | +92/+85, 0/0 | 0.10, 12384 |
| 09:17 | 0 / 5 | 0 of 12 / 24 | up | (none active) | +344/+288, 0/0 | 0.15, 12358 |

## The self-heal watcher's rows during the run (08:44-09:18Z)

One row (the file had 6 rows before the run, 7 after):

    {"at_utc": "2026-12-07T09:13:44Z", "event": "doubtful", "lookup_answers": "no", "mode": "dry_run", "relay_up": "yes", "router_answers": "yes", "words": "One sign of the outside fails and the other answers. Not counted as lost."}

(It read the router as answering at 09:13:44Z while the probe's pings, one a second, all failed 09:13:32-53Z; its own check's timing is not in the row.)

## Saves and what was left

- **Hashes before (08:43:5xZ) and after (09:18:09Z), 272 lines each, `cmp` equal:** slots 1-3 of every game and their pictures, the index, every file of the states folders, the PS2 slot-8 file and its `.backup`, your two copies in `~/kept_for_user_2026-12-06/`. The recovery index and the switch-save index: absent before and after. (The before list also equals last run's after list.)
- **The game** ended by its owner (the emulator) with END → Don't Save; no SAVE pressed. **The movie** was not stopped the ordinary way: the probe ended the emulator at the loss (the prompt's rule). Its leftover source on the hub (an id, no runner) I stopped with the app's own STOP call (`POST /stop`, 200), as last run; the hub then read "no game", no source.
- **The emulator:** ended by the probe at the loss; `emu.sh stop` then said "stopped"; its adb server ended; never rooted; the installed test build used, not rebuilt; no test pairing, no drop-in, no companion restart.
- **Nothing left running:** no qemu, probe, side sampler, logcat, emulator adb server or guard watch.
- **The tree:** HEAD `3558564e`; this record added; nothing else changed by me.
- **Left outside the tree, not deleted:** `~/ntrig2_scratch` (the probe's and the sampler's lines, the run log, the guard's folder, the logcat, the tables, the copied scripts and two small finders). The logcat names the movie (the app's own `Opening media:` line); the probe's lines hold no address or name.

## What I could not read

The same as last run: no capture (root), no kernel lines (`dmesg` refused, journal not readable), no `ethtool` counters, nothing from the router's side.
