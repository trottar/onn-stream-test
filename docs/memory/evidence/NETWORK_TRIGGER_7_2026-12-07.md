1. **Missed router pings, this run beside runs 1 / 2 / 3 / 4 / 5 / 6:** stage 0 nothing **0** (0 / 0 / 0 / 0 / 0 / 0); stage 1 the emulator and the app **11** (0 / 0 / 0 / 0 / 0 / 39), from 19:23:39Z while the emulator booted; stage 2 the game **62 before the emulator's end** (34 / 53 / 62 / 98 / 40 / 49): 3 while I found the game, then **one unbroken minute, 19:28:00-19:29:00Z (14:28:00-14:29:00 local), from about 2 s after the hub's launch, before the stream's first frame** — the game itself ran 57 s, all of it inside the silence. Besides: 3 in the wait (19:14:14, 19:15:14, 19:15:44Z), 2 after the emulator's end (19:29:15, 19:37:11Z).
2. **IN THE SECONDS OF A MISS, where the hub sends:** the bound ping failed with the plain one in every miss of stage 1 and every second of the silence; they differed only 3 times, single seconds outside it (19:29:15 and 19:37:11Z the bound one answered, 19:42:43Z the reverse). Every second of the run, misses or not, the router's address would leave by the card (eno1) through table 254 (main); a public address by the card through 254, or through **table 256 (ExpressVPN's)** when sent from the hub's own address — that table also leads out by the card to the same router. The overlay's table 52 held 8 routes and **never covered the router or the hub's LAN**; `ip rule` always 12 lines; up: lo, eno1, tailscale0 only, one of them in the LAN — **the hub has no wifi or second interface.** Nothing about routes, rules, interfaces or addresses changed in any second.
3. **What the hub believed about the router:** **REACHABLE, the same MAC**, in every miss of stage 1 and through the first 49 s of the silence while the card got 0-3 packets a second and kept sending 7-201; then DELAY (19:28:49-53Z), PROBE (19:28:54-56Z), **INCOMPLETE, no MAC (19:28:57-59Z): the router answered none of the hub's ARP**; REACHABLE again, **the same MAC**, at 19:29:00Z. The MAC never changed. Kernel counters: IPReversePathFilter, IpOutNoRoutes, IpInAddrErrors, IpInDiscards, IcmpOutErrors **0 in every second**; only at the silence's end ARP's unresolved discards (+7, +18, +48, +3) and failed resolutions (+2), and IcmpInErrors +57 the second it came back; IpOutDiscards +3 once in stage 1 (19:23:53-54Z, no miss). **The hub sent to the right place, by the card, to the router it knew — and nothing came back.**
4. **The 26-28-s rhythm: not on the hub's side.** Stage 1: 8 misses in 11 s at the boot, then single misses 10-47 s apart; stage 2: 3 misses 6 s apart (19:27:31, :37, :43Z), then 60 s of nothing answered at all.
5. **The loss, and the new rule:** the router silent from 19:28:00.5Z, lookups failing (8.0 s) from 19:28:00Z, the relay up; called 19:28:21Z ("router silent 20 s"); the emulator left running. **The hub came back by itself at 60 s, but only just:** by 19:29:00.7Z the card was receiving again, the router answered ARP and a lookup answered; the first answered ping was 19:29:01.7Z. The probe's rule ("back" = 3 answered pings in a row) had not seen it by the 60-s mark, so **it ended the emulator anyway (19:29:01.3-02.3Z), about 0.6 s after the return began**; the stage did not go on. Then, as in run 6, the hub's overlay read offline (relay down) 19:29:34-19:32:45Z. The hub held the game paused; left as it was.
6. **The card:** 1000 Mb/s full duplex, flow control RX on / TX on (start and end). **No link drop: carrier changes 32 on every one-second read**, but 26 at the end of run 6, so the link went down and up 3 times between the runs. rx_missed **0**. rx_errors **152 → 174**: +8 before stage 0, **0 in stages 0 and 1**, **+1 in the 10 s before the silence (19:27:45-55Z)**, +1 at the return, +9 while the hub's paused game went out over the card (19:29-19:31Z), +3 after.
7. **ExpressVPN bursts (root's `expressvpn-service`, owner seen):** **19:20:04-06Z (14:20:04-06)**, **19:31:04-06Z (14:31:04-06)**, **19:42:04-06Z (14:42:04-06)**, ~960-970 each, still every 11 minutes. **None in the silence**, which came 8 min after one and 3 min before the next.

---
memory_schema: 1
as_of: 2026-12-07
status: EVIDENCE — session A, under _cowork_prompt.txt (one more short replay of NETWORK_TRIGGER_6, nothing changed by the user's hand since; it asks one question: in the seconds of a miss, where does the hub send and what does it believe about the router). Not a proof. The read line came at 19:11Z (14:11 local), outside the one closed time (16:30-16:45Z). The hub held run 6's game; the guard's wait until the hub ended it (19:19:50.5Z); the 30-minute limit from 19:19:54Z (to 19:49:54Z); the run ended 19:43:30Z. On HEAD e6fc1c96; `git status --short` showed nothing. No real device played or watched at the first read (the one other online peer idle) or during the run (item "Real devices"). Stages 0-2 ran; the loss came at stage 2's launch. No sudo, no nft, the router untouched and not logged into, no adb to any real device, nothing installed on one, no build (the test build was there), no source file edited, nothing reverted, stashed, reset, checked out or committed.
---

Times are UTC (the hub's clock) with the hub's local time (Eastern, UTC−5) beside them. Addresses are named by kind, a MAC only as "the same as at the start" or not, routing tables by number (254 main; 256 is ExpressVPN's; 52 the overlay's). In this run "peer3" is the overlay's label for the emulator's own node, "peer1" the idle android peer.

## Read before anything (19:11:41Z, 14:11:41 local)

- `/usr/sbin/ethtool -a eno1`: Autonegotiate on, RX on, TX on, RX negotiated on, TX negotiated on.
- Link: 1000 Mb/s, full duplex, auto-negotiation on, link detected.
- Carrier changes **32** (up 16, down 16) — 26 at the end of run 6.
- `ethtool -S`: rx_errors **152**, rx_missed **0** (145 / 0 at the end of run 6). tx_dropped 141 (111 in run 6).
- The hub's game: active, paused (run 6's, its owner the emulator).
- At the end (19:44Z): RX on, TX on; 1000 Mb/s full, link detected; carrier changes 32; rx_errors 174; rx_missed 0.

## The baseline, read once at the probe's start (19:14:14Z)

- (a) both pings answered. (b) the router's neighbour entry REACHABLE (its MAC taken as "the start"). (c) the router's address: out by eno1, table 254, also when sent from the hub's own address; a public address: eno1, table 254; from the hub's own address eno1, **table 256** (ExpressVPN's rule "from the hub's own LAN address", its table a default route to the same router by the card; the ExpressVPN tunnel disconnected). (d) table 52: 8 routes (the overlay's peers and its own service address), covering neither the router nor the LAN; `ip rule`: 12 lines (local; main with suppress_prefixlength 1; three ExpressVPN fwmark rules and its "from the hub's own address" rule; the overlay's four; main; default). (e) links present: lo, eno1, tailscale0 — **no wifi, no second interface**; all three up; 1 holds a LAN address. (f) the kernel's totals then: IPReversePathFilter 0, IpInAddrErrors 2, IpInDiscards 0, IpOutDiscards 346, IpOutNoRoutes 693, IcmpInErrors 180, IcmpOutErrors 0; ARP cache lookups 7,107, hits 7,085, unresolved discards 504, failed resolutions 52, table size 6.
- (h) **Does the overlay accept routes from peers? No** (and no exit node). **Does any peer offer one? No, 0 peers, 0 routes.** Read at 19:14:14Z (start), 19:23:25Z (stage 1), 19:27:24Z (stage 2's start) and 19:30:17Z (asked for "in the game", but taken after the emulator's end: I asked late) — the same every time.

## How the run was watched

- **The guard** (`tools/proof_guard.py`): `start --limit-min 51` at 19:12:30Z (the 20-min wait plus the 30-min run; the companion's lines before: 27), `watch` under `setsid`, the emulator's device name registered; the probe, side sampler, 15-s counter and 1-s connection watcher registered with their real pids (the first try registered the wrappers' pids — refused as not running — and was redone at once), the emulator with its real pid. Beaten at each stage; its own `wait` used for the hub's game, the stages and the after-watch. Ended by my `end`: "the proof ended itself; the guard changed nothing" at 19:43:30Z. It never fired. The companion's lines after: 27.
- **The probe**: run 6's, with every second also: (a) a second ping bound to the card (`ping -I eno1`), started together with the plain one; (b) `ip neigh` for the router on the card; (c) `ip route get fibmatch` for the router's address and one public address, each also "from" the hub's own address, the interface and the table; (d) table 52's routes and whether any covers the router or the LAN, and the `ip rule` count; (e) the interfaces up and how many hold a LAN address; (f) the kernel counters as per-second differences (/proc/net/netstat, /proc/net/snmp, /proc/net/stat/arp_cache); (g) packets per second out/in on eno1, tailscale0 and lo; (h) the overlay's route settings at the start, at stages 1 and 2, and once more on request. **Changed at a loss:** no end at once; it read on, and ended the emulator at 60 s from the loss's start (or 40 s after the call, the later) unless "back" (3 answered plain pings in a row, the last lookup not failed, the relay not down). The bound ping's ms is read after the plain one ends, so when the plain one times out the bound one's ms is not its own (its yes/no is). Probe, samplers and watchers ran from 19:14:14Z (in the wait, before stage 0) to 19:43:26Z. No logcat capture.

## The run log

| time Z (local) | what |
|---|---|
| 19:11:41 (14:11:41) | the reads above; the hub holds run 6's game, active and paused; no real device in use |
| 19:12:30 (14:12:30) | the guard started |
| 19:14:14 (14:14:14) | the probe, samplers and watchers started, registered; the wait |
| **19:19:50.5 (14:19:50)** | **the hub ended the held game by itself ("ended after link loss", no error)**, 32 min after the emulator vanished and 30 min after its own recovery save; seen ended 19:19:54.5Z; it wrote no file at that end |
| 19:20:14 (14:20:14) | stage 0 NOTHING (3 min) |
| 19:23:25 (14:23:25) | stage 1: the emulator booted (registered 19:23:45), the app opened 19:23:46; only "Connected" on screen — one REFRESH 19:24:05 brought the menu (19:24:21) |
| 19:27:23 (14:27:23) | stage 2: GAMES > SNES > the same game > Launch on Companion |
| 19:27:57 (14:27:57) | the hub's recovery offer for that game (run 6's automatic save, "lost at 13:49"); **Discard** |
| 19:27:58-19:28:04 (14:27:58-14:28:04) | the app straight to "Stabilizing game…"; the hub's launch (its per-game config rewritten 19:27:58, its link notice 19:28:02.6, cast 19:28:02.9), **the router silent from 19:28:00.5**, the stream ready 19:28:04.2 |
| **19:28:21.2 (14:28:21)** | **LOSS called** ("router silent 20 s"); the emulator left running |
| 19:29:00.0-00.7 (14:29:00) | the card receiving again, the router's entry REACHABLE, a lookup answered |
| 19:29:01.3-02.3 (14:29:01-02) | the probe's 60-s end: `emu kill` rc 0, gone in 1.0 s; the first answered ping 19:29:01.7 |
| 19:29:01.7-19:31:02.4 (14:29:01-14:31:02) | the hub: slot-9 save (19:29:01.7), paused (19:29:02.3), "gave up, saved" (19:31:02.4) |
| 19:29:02-19:43:00 (14:29:02-14:43:00) | the after-watch: no emulator, the hub's game left paused. (My run log's line at 19:30:17Z calls the game "streaming… 10 min of play"; it was written after the loss, unseen by me until 19:33Z, and is wrong.) |
| 19:43:00-19:43:30 (14:43:00-14:43:30) | the end: `emu.sh stop`, its adb server ended, the watchers stopped, hashes, the guard ended |

## At the loss (the probe's rows)

- 19:28:21.2Z LOSS called: "router silent 20 s", began 19:28:00.5Z, stage 2. Lookups had failed (8.0 s each) from 19:28:00Z; the relay read up throughout.
- The peers then: peer3 (the emulator's node) active, **direct, to the hub's own LAN address**; peer1 idle, relayed. The overlay running, online, no health words.
- Running then (top of the CPU list): the emulator's qemu (74 %), the hub's game `ffmpeg` (25 %, and 1.1 %), the emulator's `netsimd` (12 %), the game's `AppRun` (8 %), python3 (2.7 %), this session's `2.1.337` (1.5 %, 0.9 %), Xorg, `tailscaled` and `tailscale` (under 1 % each).
- **Read on with the emulator running for 40 s**: nothing came back for 39 of them (the card took in 0-3 packets a second; the entry went DELAY → PROBE → INCOMPLETE). At 19:29:00Z the card took in 15 packets, the entry read REACHABLE with the same MAC, and a lookup started at ~19:28:56Z answered (4.0 s); the ping sent at 19:29:00.66Z still went unanswered. At 19:29:01.29Z the probe found "back" not met and ended the emulator; the ping sent at 19:29:01.70Z answered in 18 ms; router, lookups and relay all "back" by the probe's check at 19:29:02.3Z.
- **So: it came back by itself at 60 s, about 0.6 s before the emulator's end began, but not in time for the probe's rule; the emulator was ended and the stage did not go on.** The first answered ping falls inside the emulator's 1-s power-off, as in runs 2-6.
- In the silence the 1-s watcher saw no ExpressVPN burst; the public connections rose to 210 at 19:28:57Z — the emulator's `netsimd` (108 connecting), `tailscaled` (59) and the overlay tool `tailscale` (29) trying to connect.
- The overlay's own health line once it read offline (19:29:44Z): no network map from its coordination server "in 2m9s", i.e. since about 19:27:35Z — 25 s before the silence.

## Every miss second, columns a to g

Every second where the plain or the bound ping failed (79). "From the hub's own" is the same lookup sent from the hub's own address. (g) is packets per second out/in.

| time Z (local) | stage | a. plain / bound ping | b. router's neighbour entry: state / MAC | c. would leave by (policy table) | d. table 52; ip rule lines | e. interfaces up; how many hold a LAN address | f. kernel counters this second | g. packets/s out/in: card · overlay · loopback |
|---|---|---|---|---|---|---|---|---|
| 19:14:14 (14:14:14) | wait | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 214/0 · 1444/0 · 1069/1069 |
| 19:15:14 (14:15:14) | wait | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 27/16 · 817/0 · 583/583 |
| 19:15:44 (14:15:44) | wait | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 99/65 · 817/0 · 660/660 |
| 19:23:39 (14:23:39) | 1 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 27/24 · 2/2 · 60/60 |
| 19:23:43 (14:23:43) | 1 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 13/3 · 2/0 · 59/59 |
| 19:23:44 (14:23:44) | 1 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 103/0 · 3/0 · 37/37 |
| 19:23:45 (14:23:45) | 1 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 17/0 · 1/0 · 392/392 |
| 19:23:47 (14:23:47) | 1 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 12/0 · 1/0 · 132/132 |
| 19:23:48 (14:23:48) | 1 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 62/15 · 2/0 · 91/91 |
| 19:23:49 (14:23:49) | 1 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 62/0 · 4/0 · 103/103 |
| 19:23:50 (14:23:50) | 1 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 70/37 · 11/4 · 253/253 |
| 19:24:00 (14:24:00) | 1 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 10/3 · 138/373 · 3582/3582 |
| 19:24:13 (14:24:13) | 1 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +1, hits +1, unresolved discards +0, table 6 | 13/9 · 5/5 · 118/118 |
| 19:25:00 (14:25:00) | 1 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 6/2 · 205/408 · 3772/3772 |
| 19:27:31 (14:27:31) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 22/0 · 900/1791 · 16893/16893 |
| 19:27:37 (14:27:37) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +1, hits +1, unresolved discards +0, table 6 | 29/28 · 7/7 · 90/90 |
| 19:27:43 (14:27:43) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 8/6 · 5/5 · 89/89 |
| 19:28:00 (14:28:00) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 97/2 · 569/931 · 8471/8471 |
| 19:28:01 (14:28:01) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 104/0 · 668/289 · 3776/3776 |
| 19:28:02 (14:28:02) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 31/0 · 806/318 · 4280/4280 |
| 19:28:03 (14:28:03) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 171/0 · 823/319 · 4390/4390 |
| 19:28:04 (14:28:04) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 160/0 · 775/309 · 4250/4250 |
| 19:28:05 (14:28:05) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 179/0 · 746/326 · 4111/4111 |
| 19:28:06 (14:28:06) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 43/1 · 1025/317 · 5022/5022 |
| 19:28:07 (14:28:07) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 67/1 · 630/311 · 3677/3677 |
| 19:28:08 (14:28:08) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 44/2 · 731/341 · 4065/4065 |
| 19:28:09 (14:28:09) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 40/0 · 884/324 · 4520/4520 |
| 19:28:10 (14:28:10) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 16/3 · 668/318 · 3765/3765 |
| 19:28:11 (14:28:11) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 11/0 · 957/315 · 4818/4818 |
| 19:28:12 (14:28:12) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 7/0 · 692/317 · 3982/3982 |
| 19:28:13 (14:28:13) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 13/1 · 864/312 · 4503/4503 |
| 19:28:14 (14:28:14) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 93/0 · 715/332 · 3989/3989 |
| 19:28:16 (14:28:16) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 24/2 · 745/329 · 4143/4143 |
| 19:28:17 (14:28:17) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 123/0 · 912/319 · 4881/4881 |
| 19:28:18 (14:28:18) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 41/1 · 680/321 · 3960/3960 |
| 19:28:19 (14:28:19) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 153/0 · 794/319 · 4405/4405 |
| 19:28:20 (14:28:20) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 95/0 · 788/331 · 4252/4252 |
| 19:28:21 (14:28:21) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 201/0 · 763/341 · 4160/4160 |
| 19:28:22 (14:28:22) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 95/0 · 836/326 · 4431/4431 |
| 19:28:23 (14:28:23) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 175/0 · 951/338 · 4784/4784 |
| 19:28:24 (14:28:24) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 92/0 · 710/325 · 4006/4006 |
| 19:28:25 (14:28:25) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 148/0 · 844/329 · 4424/4424 |
| 19:28:26 (14:28:26) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 131/0 · 806/338 · 4318/4318 |
| 19:28:27 (14:28:27) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 98/0 · 775/320 · 4192/4192 |
| 19:28:28 (14:28:28) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 76/0 · 806/324 · 4303/4303 |
| 19:28:29 (14:28:29) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 135/0 · 802/335 · 4266/4266 |
| 19:28:30 (14:28:30) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 93/0 · 796/332 · 4236/4236 |
| 19:28:31 (14:28:31) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 70/0 · 809/346 · 4293/4293 |
| 19:28:32 (14:28:32) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 53/0 · 798/321 · 4265/4265 |
| 19:28:33 (14:28:33) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 129/0 · 804/346 · 4289/4289 |
| 19:28:34 (14:28:34) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 43/0 · 810/328 · 4332/4332 |
| 19:28:35 (14:28:35) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 122/0 · 876/331 · 4471/4471 |
| 19:28:36 (14:28:36) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 85/0 · 795/327 · 4222/4222 |
| 19:28:37 (14:28:37) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 167/0 · 805/330 · 4253/4253 |
| 19:28:38 (14:28:38) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 74/0 · 801/341 · 4299/4299 |
| 19:28:39 (14:28:39) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 100/0 · 942/336 · 4755/4755 |
| 19:28:40 (14:28:40) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 127/0 · 629/356 · 3971/3971 |
| 19:28:41 (14:28:41) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 47/0 · 1040/325 · 5056/5056 |
| 19:28:43 (14:28:43) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 25/0 · 643/330 · 3749/3749 |
| 19:28:44 (14:28:44) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 47/0 · 853/311 · 4566/4566 |
| 19:28:45 (14:28:45) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 166/0 · 810/330 · 4508/4508 |
| 19:28:46 (14:28:46) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 82/0 · 959/327 · 4764/4764 |
| 19:28:47 (14:28:47) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 198/0 · 539/323 · 3306/3306 |
| 19:28:48 (14:28:48) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 118/0 · 913/328 · 4613/4613 |
| 19:28:49 (14:28:49) | 2 | no / no | DELAY / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 201/0 · 762/328 · 4169/4169 |
| 19:28:50 (14:28:50) | 2 | no / no | DELAY / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 116/0 · 684/309 · 3857/3857 |
| 19:28:51 (14:28:51) | 2 | no / no | DELAY / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 141/0 · 787/358 · 4333/4333 |
| 19:28:52 (14:28:52) | 2 | no / no | DELAY / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 105/0 · 773/323 · 4228/4228 |
| 19:28:53 (14:28:53) | 2 | no / no | DELAY / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 169/0 · 959/335 · 4799/4799 |
| 19:28:54 (14:28:54) | 2 | no / no | PROBE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 196/0 · 686/322 · 3788/3788 |
| 19:28:55 (14:28:55) | 2 | no / no | PROBE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 85/0 · 822/341 · 4350/4350 |
| 19:28:56 (14:28:56) | 2 | no / no | PROBE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 111/0 · 862/314 · 4406/4406 |
| 19:28:57 (14:28:57) | 2 | no / no | INCOMPLETE / no MAC | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +7, table 6 | 9/0 · 802/339 · 4294/4294 |
| 19:28:58 (14:28:58) | 2 | no / no | INCOMPLETE / no MAC | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +18, table 6 | 1/0 · 689/311 · 3885/3885 |
| 19:28:59 (14:28:59) | 2 | no / no | INCOMPLETE / no MAC | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +48, table 6 | 1/0 · 936/335 · 4645/4645 |
| 19:29:00 (14:29:00) | 2 | no / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | IcmpInErrors +57; arp lookups +1, hits +1, unresolved discards +3, table 6 | 90/15 · 805/324 · 4388/4388 |
| 19:29:15 (14:29:15) | after | no / yes 1035 ms | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 14/15 · 780/0 · 493/493 |
| 19:37:11 (14:37:11) | after | no / yes 1033 ms | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 5/4 · 797/0 · 499/499 |
| 19:42:43 (14:42:43) | after | yes 20 ms / no | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 5/4 · 791/0 · 496/496 |

## Ten quiet seconds from stage 0, for comparison

| time Z (local) | stage | a. plain / bound ping | b. router's neighbour entry: state / MAC | c. would leave by (policy table) | d. table 52; ip rule lines | e. interfaces up; how many hold a LAN address | f. kernel counters this second | g. packets/s out/in: card · overlay · loopback |
|---|---|---|---|---|---|---|---|---|
| 19:21:14 (14:21:14) | 0 | yes 18 ms / yes 18 ms | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 41/39 · 2/2 · 0/0 |
| 19:21:26 (14:21:26) | 0 | yes 19 ms / yes 19 ms | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 8/8 · 0/0 · 0/0 |
| 19:21:38 (14:21:38) | 0 | yes 18 ms / yes 18 ms | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +1, hits +1, unresolved discards +0, table 6 | 51/45 · 2/2 · 0/0 |
| 19:21:50 (14:21:50) | 0 | yes 19 ms / yes 19 ms | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 16/13 · 0/0 · 0/0 |
| 19:22:02 (14:22:02) | 0 | yes 19 ms / yes 19 ms | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 14/11 · 0/0 · 0/0 |
| 19:22:14 (14:22:14) | 0 | yes 19 ms / yes 19 ms | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 37/32 · 2/2 · 0/0 |
| 19:22:26 (14:22:26) | 0 | yes 19 ms / yes 19 ms | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 10/10 · 0/0 · 0/0 |
| 19:22:38 (14:22:38) | 0 | yes 18 ms / yes 18 ms | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 9/9 · 0/0 · 0/0 |
| 19:22:50 (14:22:50) | 0 | yes 18 ms / yes 18 ms | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +1, hits +1, unresolved discards +0, table 6 | 9/9 · 0/0 · 0/0 |
| 19:23:02 (14:23:02) | 0 | yes 19 ms / yes 19 ms | REACHABLE / same | router: eno1 (table 254), from the hub's own: eno1 (table 254); public: eno1 (table 254), from the hub's own: eno1 (table 256) | 8 routes; covers router no, LAN no; 12 rules | lo, eno1, tailscale0; 1 in the LAN | none; arp lookups +0, hits +0, unresolved discards +0, table 6 | 8/8 · 0/0 · 0/0 |

## The ExpressVPN bursts (the 1-s watcher)

| time Z (local) | total public TCP | outbound time-wait | root:expressvpn-service connecting / closing |
|---|---|---|---|
| 19:20:04 (14:20:04) | 359 | 253 | 44 / 45 |
| 19:20:05 (14:20:05) | 756 | 693 | — / 26 |
| 19:20:06 (14:20:06) | 968 | 949 | — |
| 19:31:04 (14:31:04) | 427 | 315 | 49 / 44 |
| 19:31:05 (14:31:05) | 829 | 776 | — / 21 |
| 19:31:06 (14:31:06) | 969 | 949 | — |
| 19:42:04 (14:42:04) | 446 | 345 | 45 / 44 |
| 19:42:05 (14:42:05) | 855 | 805 | — / 22 |
| 19:42:06 (14:42:06) | 960 | 948 | — |

Each one's closed sockets were gone about a minute later. No miss within 30 s of a burst; the one bound-only miss (19:42:43Z) came 37 s after the third.

## The card and the overlay around the silence

- **Stage 1's misses came with the card nearly idle** (128-605 packets out per 10 s) and the emulator's node direct to the hub's own LAN address; no burst, no link change, no rx_errors. The boot's 8 misses (19:23:39-50Z) had the card receiving 0-3 packets a second in 5 of those seconds.
- **The silence (19:28:00-19:29:00Z):** the card sent 7-201 packets a second and received 0-3; the overlay sent 540-1,040 and received 290-360 a second (the game stream to the emulator's node, inside the hub); loopback 3,300-5,000. The card's rx_errors stood at 161 throughout (the one before it came at 19:27:45-55Z).
- **After the emulator's end** the hub's paused game went out over the card (~500-770 packets out, 230-380 in a second, 19:29:25-19:30:55Z), then stopped crossing it; rx_errors 162 → 171 in those 90 s. **The hub's overlay read offline, relay down, 19:29:34-19:32:45Z** (every read; up again 19:32:54Z), with the router and lookups answering — run 6's after-shape again. The self-heal watcher's second row (19:30:36Z) is that.

## The probe's table, per stage

Plain and bound fails per line; the card column is the card's packets sent / received in the 10 s before the line, the card's own rx_errors / rx_missed and its carrier changes (running totals). A line per minute; a line per 10 s in any minute where something moved. Stage 2's lines after the emulator's end (19:29:02Z) are under "after the loss".

### Stage wait (the hub holds last run's game) (19:14:14Z-19:20:13Z, 14:14:14-14:20:13 local)

| time Z (local) | plain fails / bound fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | neighbour states | card tx/rx pkts in the 10 s; rx_errors / rx_missed; carrier changes | load, avail MB |
|---|---|---|---|---|---|---|---|
| 19:14:1x (14:14:1x) | 1 / 1 / 1034 | 0 of 3 / 251 | up | (none active) | REACHABLE 6 | 156 / 0; 32 | 1.36, 12306 |
| 19:14:2x (14:14:2x) | 0 / 0 / 18 | 0 of 4 / 20 | up | (none active) | REACHABLE 10 | +405/+386; 156 / 0; 32 | 1.38, 12293 |
| 19:14:3x (14:14:3x) | 0 / 0 / 18 | 0 of 4 / 20 | up | (none active) | REACHABLE 10 | +423/+383; 156 / 0; 32 | 1.49, 12298 |
| 19:14:4x (14:14:4x) | 0 / 0 / 19 | 0 of 4 / 21 | up | (none active) | REACHABLE 10 | +576/+536; 156 / 0; 32 | 1.41, 12291 |
| 19:14:5x (14:14:5x) | 0 / 0 / 18 | 0 of 4 / 21 | up | (none active) | REACHABLE 10 | +253/+236; 156 / 0; 32 | 1.51, 12295 |
| 19:15:0x (14:15:0x) | 0 / 0 / 19 | 0 of 4 / 19 | up | (none active) | REACHABLE 10 | +336/+303; 156 / 0; 32 | 1.66, 12300 |
| 19:15:1x (14:15:1x) | 1 / 1 / 1034 | 0 of 4 / 261 | up | (none active) | REACHABLE 10 | +262/+261; 156 / 0; 32 | 2.11, 12310 |
| 19:15:2x (14:15:2x) | 0 / 0 / 19 | 0 of 4 / 20 | up | (none active) | REACHABLE 10 | +227/+223; 156 / 0; 32 | 2.62, 12303 |
| 19:15:3x (14:15:3x) | 0 / 0 / 19 | 0 of 4 / 20 | up | (none active) | REACHABLE 10 | +285/+280; 156 / 0; 32 | 2.75, 12304 |
| 19:15:4x (14:15:4x) | 1 / 1 / 1035 | 0 of 4 / 254 | up | (none active) | REACHABLE 10 | +328/+305; 156 / 0; 32 | 2.94, 12302 |
| 19:15:5x (14:15:5x) | 0 / 0 / 20 | 0 of 3 / 19 | up | (none active) | REACHABLE 10 | +230/+219; 156 / 0; 32 | 2.64, 12289 |
| 19:16 (14:16) | 0 / 0 / 20 | 0 of 24 / 253 | up | (none active) | REACHABLE 60 | +239/+223; 157 / 0; 32 | 2.12, 12303 |
| 19:17 (14:17) | 0 / 0 / 20 | 0 of 24 / 23 | up | peer2:direct→the hub's own public one | REACHABLE 60 | +9143/+4631; 159 / 0; 32 | 1.75, 12321 |
| 19:18 (14:18) | 0 / 0 / 19 | 0 of 24 / 23 | up | (none active) | REACHABLE 60 | +158/+137; 160 / 0; 32 | 2.01, 12297 |
| 19:19 (14:19) | 0 / 0 / 20 | 0 of 24 / 23 | up | (none active) | REACHABLE 60 | +374/+280; 160 / 0; 32 | 1.71, 12443 |
| 19:20 (14:20) | 0 / 0 / 19 | 0 of 5 / 22 | up | (none active) | REACHABLE 14 | +1826/+1063; 160 / 0; 32 | 1.44, 12439 |

### Stage 0 nothing (19:20:14Z-19:23:24Z, 14:20:14-14:23:24 local)

| time Z (local) | plain fails / bound fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | neighbour states | card tx/rx pkts in the 10 s; rx_errors / rx_missed; carrier changes | load, avail MB |
|---|---|---|---|---|---|---|---|
| 19:20 (14:20) | 0 / 0 / 20 | 0 of 19 / 24 | up | (none active) | REACHABLE 46 | +161/+158; 160 / 0; 32 | 0.67, 12425 |
| 19:21 (14:21) | 0 / 0 / 20 | 0 of 24 / 21 | up | (none active) | REACHABLE 60 | +199/+191; 160 / 0; 32 | 0.25, 12429 |
| 19:22 (14:22) | 0 / 0 / 20 | 0 of 16 / 24 | up | (none active) | REACHABLE 60 | +135/+134; 160 / 0; 32 | 0.19, 12444 |
| 19:23 (14:23) | 0 / 0 / 20 | 0 of 5 / 21 | up | (none active) | REACHABLE 25 | +292/+293; 160 / 0; 32 | 0.11, 12441 |

### Stage 1 the emulator and the app (19:23:25Z-19:27:23Z, 14:23:25-14:27:23 local)

| time Z (local) | plain fails / bound fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | neighbour states | card tx/rx pkts in the 10 s; rx_errors / rx_missed; carrier changes | load, avail MB |
|---|---|---|---|---|---|---|---|
| 19:23:2x (14:23:2x) | 0 / 0 / 19 | 0 of 1 / 19 | - | - | REACHABLE 5 | - | - |
| 19:23:3x (14:23:3x) | 1 / 1 / 1035 | 0 of 2 / 20 | up | (none active) | REACHABLE 10 | +286/+241; 160 / 0; 32 | 0.09, 11676 |
| 19:23:4x (14:23:4x) | 6 / 6 / 1042 | 0 of 0 / 0 | up | (none active) | REACHABLE 9 | +304/+129; 160 / 0; 32 | 1.39, 9842 |
| 19:23:5x (14:23:5x) | 1 / 1 / 1036 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +605/+334; 160 / 0; 32 | 1.26, 9533 |
| 19:24:0x (14:24:0x) | 1 / 1 / 1035 | 0 of 2 / 46 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +248/+206; 160 / 0; 32 | 1.06, 9493 |
| 19:24:1x (14:24:1x) | 1 / 1 / 1035 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +239/+187; 160 / 0; 32 | 0.98, 9489 |
| 19:24:2x (14:24:2x) | 0 / 0 / 18 | 0 of 2 / 24 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +283/+241; 160 / 0; 32 | 0.83, 9478 |
| 19:24:3x (14:24:3x) | 0 / 0 / 18 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +158/+136; 160 / 0; 32 | 0.78, 9483 |
| 19:24:4x (14:24:4x) | 0 / 0 / 19 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +468/+409; 160 / 0; 32 | 0.66, 9473 |
| 19:24:5x (14:24:5x) | 0 / 0 / 18 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +257/+221; 160 / 0; 32 | 0.55, 9481 |
| 19:25:0x (14:25:0x) | 1 / 1 / 1037 | 0 of 2 / 20 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +128/+109; 160 / 0; 32 | 0.55, 9489 |
| 19:25:1x (14:25:1x) | 0 / 0 / 19 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +214/+197; 160 / 0; 32 | 0.55, 9483 |
| 19:25:2x (14:25:2x) | 0 / 0 / 19 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +137/+128; 160 / 0; 32 | 0.46, 9481 |
| 19:25:3x (14:25:3x) | 0 / 0 / 18 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +171/+150; 160 / 0; 32 | 0.39, 9486 |
| 19:25:4x (14:25:4x) | 0 / 0 / 18 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +212/+175; 160 / 0; 32 | 0.33, 9475 |
| 19:25:5x (14:25:5x) | 0 / 0 / 18 | 0 of 2 / 22 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +141/+118; 160 / 0; 32 | 0.28, 9491 |
| 19:26 (14:26) | 0 / 0 / 19 | 0 of 12 / 24 | up | peer3:direct→the hub's own (LAN) | REACHABLE 60 | +132/+121; 160 / 0; 32 | 0.13, 9481 |
| 19:27 (14:27) | 0 / 0 / 18 | 0 of 5 / 22 | up | peer3:direct→the hub's own (LAN) | REACHABLE 24 | +155/+136; 160 / 0; 32 | 0.17, 9491 |

### Stage 2 the game (19:27:24Z-19:29:01Z, 14:27:24-14:29:01 local)

| time Z (local) | plain fails / bound fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | neighbour states | card tx/rx pkts in the 10 s; rx_errors / rx_missed; carrier changes | load, avail MB |
|---|---|---|---|---|---|---|---|
| 19:27:2x (14:27:2x) | 0 / 0 / 18 | 0 of 1 / 20 | up | peer3:direct→the hub's own (LAN) | REACHABLE 6 | +227/+225; 160 / 0; 32 | 0.14, 9475 |
| 19:27:3x (14:27:3x) | 2 / 2 / 1041 | 0 of 4 / 692 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +510/+433; 160 / 0; 32 | 0.12, 9479 |
| 19:27:4x (14:27:4x) | 1 / 1 / 1035 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +248/+164; 160 / 0; 32 | 0.26, 9487 |
| 19:27:5x (14:27:5x) | 0 / 0 / 19 | 0 of 2 / 256 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +207/+195; 161 / 0; 32 | 0.22, 9481 |
| 19:28:0x (14:28:0x) | 10 / 10 / 1043 | 2 of 2 / 8009 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +867/+53; 161 / 0; 32 | 1.06, 9291 |
| 19:28:1x (14:28:1x) | 9 / 9 / 1039 | 2 of 2 / 8008 | up | peer3:direct→the hub's own (LAN) | REACHABLE 9 | +451/+9; 161 / 0; 32 | 2.24, 9295 |
| 19:28:2x (14:28:2x) | 10 / 10 / 1042 | 2 of 2 / 8008 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +1277/+1; 161 / 0; 32 | 2.12, 9287 |
| 19:28:3x (14:28:3x) | 10 / 10 / 1039 | 3 of 3 / 8007 | up | peer3:direct→the hub's own (LAN) | REACHABLE 10 | +1010/+0; 161 / 0; 32 | 2.70, 9283 |
| 19:28:4x (14:28:4x) | 9 / 9 / 1040 | 3 of 3 / 8008 | up | peer3:direct→the hub's own (LAN) | REACHABLE 8, DELAY 1 | +1020/+0; 161 / 0; 32 | 2.44, 9281 |
| 19:28:5x (14:28:5x) | 10 / 10 / 1040 | 3 of 3 / 8008 | up | peer3:direct→the hub's own (LAN) | DELAY 4, PROBE 3, INCOMPLETE 3 | +1180/+0; 161 / 0; 32 | 3.72, 9294 |
| 19:29:0x (14:29:0x) | 1 / 1 / 1043 | 0 of 2 / 4024 | - | - | REACHABLE 2 | - | - |

### Stage after the loss (19:29:02Z-19:43:13Z, 14:29:02-14:43:13 local)

| time Z (local) | plain fails / bound fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | neighbour states | card tx/rx pkts in the 10 s; rx_errors / rx_missed; carrier changes | load, avail MB |
|---|---|---|---|---|---|---|---|
| 19:29:0x (14:29:0x) | 0 / 0 / 19 | 0 of 4 / 25 | up | peer3:direct→the hub's own (LAN) | REACHABLE 8 | +964/+720; 162 / 0; 32 | 4.79, 12328 |
| 19:29:1x (14:29:1x) | 1 / 0 / 1035 | 0 of 4 / 21 | up | peer3:relayed | REACHABLE 10 | +285/+389; 162 / 0; 32 | 4.42, 12336 |
| 19:29:2x (14:29:2x) | 0 / 0 / 21 | 0 of 4 / 18 | up | peer3:relayed | REACHABLE 10 | +2034/+953; 163 / 0; 32 | 3.90, 12335 |
| 19:29:3x (14:29:3x) | 0 / 0 / 19 | 0 of 4 / 20 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +6615/+2919; 163 / 0; 32 | 3.53, 12336 |
| 19:29:4x (14:29:4x) | 0 / 0 / 19 | 0 of 4 / 21 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +6924/+3170; 163 / 0; 32 | 3.22, 12339 |
| 19:29:5x (14:29:5x) | 0 / 0 / 20 | 0 of 4 / 21 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +6748/+2951; 165 / 0; 32 | 2.88, 12339 |
| 19:30:0x (14:30:0x) | 0 / 0 / 18 | 0 of 4 / 19 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +6787/+3036; 166 / 0; 32 | 2.59, 12332 |
| 19:30:1x (14:30:1x) | 0 / 0 / 20 | 0 of 4 / 20 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +6695/+3016; 167 / 0; 32 | 3.05, 12314 |
| 19:30:2x (14:30:2x) | 0 / 0 / 18 | 0 of 4 / 22 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +6670/+2906; 167 / 0; 32 | 2.73, 12293 |
| 19:30:3x (14:30:3x) | 0 / 0 / 19 | 0 of 4 / 22 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +6637/+2857; 167 / 0; 32 | 2.55, 12313 |
| 19:30:4x (14:30:4x) | 0 / 0 / 19 | 0 of 4 / 21 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +6674/+2857; 170 / 0; 32 | 2.30, 12325 |
| 19:30:5x (14:30:5x) | 0 / 0 / 20 | 0 of 4 / 22 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +5205/+2230; 171 / 0; 32 | 2.10, 12326 |
| 19:31:0x (14:31:0x) | 0 / 0 / 19 | 0 of 4 / 21 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +3984/+2096; 171 / 0; 32 | 1.93, 12329 |
| 19:31:1x (14:31:1x) | 0 / 0 / 19 | 0 of 4 / 22 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +122/+116; 171 / 0; 32 | 1.94, 12330 |
| 19:31:2x (14:31:2x) | 0 / 0 / 18 | 0 of 4 / 20 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +135/+126; 171 / 0; 32 | 1.80, 12324 |
| 19:31:3x (14:31:3x) | 0 / 0 / 19 | 0 of 4 / 20 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +122/+114; 171 / 0; 32 | 1.75, 12319 |
| 19:31:4x (14:31:4x) | 0 / 0 / 19 | 0 of 4 / 20 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +204/+171; 171 / 0; 32 | 1.64, 12313 |
| 19:31:5x (14:31:5x) | 0 / 0 / 19 | 0 of 4 / 21 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +115/+108; 171 / 0; 32 | 1.54, 12325 |
| 19:32:0x (14:32:0x) | 0 / 0 / 19 | 0 of 4 / 19 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +113/+103; 171 / 0; 32 | 1.60, 12326 |
| 19:32:1x (14:32:1x) | 0 / 0 / 18 | 0 of 4 / 20 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +119/+110; 171 / 0; 32 | 1.51, 12323 |
| 19:32:2x (14:32:2x) | 0 / 0 / 18 | 0 of 4 / 22 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +147/+150; 171 / 0; 32 | 1.43, 12322 |
| 19:32:3x (14:32:3x) | 0 / 0 / 18 | 0 of 4 / 21 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +134/+127; 171 / 0; 32 | 1.45, 12326 |
| 19:32:4x (14:32:4x) | 0 / 0 / 18 | 0 of 4 / 21 | DOWN 2/2 | peer3:relayed | REACHABLE 10 | +199/+174; 171 / 0; 32 | 1.46, 12317 |
| 19:32:5x (14:32:5x) | 0 / 0 / 21 | 0 of 4 / 19 | up | (none active) | REACHABLE 10 | +141/+137; 171 / 0; 32 | 1.47, 12333 |
| 19:33 (14:33) | 0 / 0 / 20 | 0 of 24 / 21 | up | (none active) | REACHABLE 60 | +190/+176; 171 / 0; 32 | 1.27, 12319 |
| 19:34 (14:34) | 0 / 0 / 20 | 0 of 24 / 22 | up | (none active) | REACHABLE 60 | +160/+153; 171 / 0; 32 | 1.48, 12317 |
| 19:35 (14:35) | 0 / 0 / 20 | 0 of 24 / 21 | up | (none active) | REACHABLE 60 | +158/+138; 171 / 0; 32 | 1.39, 12310 |
| 19:36 (14:36) | 0 / 0 / 20 | 0 of 24 / 21 | up | (none active) | REACHABLE 60 | +119/+111; 172 / 0; 32 | 1.93, 12305 |
| 19:37:0x (14:37:0x) | 0 / 0 / 20 | 0 of 4 / 18 | up | (none active) | REACHABLE 10 | +129/+125; 173 / 0; 32 | 1.79, 12310 |
| 19:37:1x (14:37:1x) | 1 / 0 / 1033 | 0 of 3 / 19 | up | (none active) | REACHABLE 10 | +123/+110; 173 / 0; 32 | 1.67, 12322 |
| 19:37:2x (14:37:2x) | 0 / 0 / 19 | 0 of 2 / 21 | up | (none active) | REACHABLE 10 | +105/+100; 173 / 0; 32 | 1.56, 12321 |
| 19:37:3x (14:37:3x) | 0 / 0 / 18 | 0 of 2 / 19 | up | (none active) | REACHABLE 10 | +120/+110; 173 / 0; 32 | 1.55, 12320 |
| 19:37:4x (14:37:4x) | 0 / 0 / 18 | 0 of 2 / 19 | up | (none active) | REACHABLE 10 | +177/+155; 173 / 0; 32 | 1.54, 12311 |
| 19:37:5x (14:37:5x) | 0 / 0 / 20 | 0 of 2 / 19 | up | (none active) | REACHABLE 10 | +105/+101; 173 / 0; 32 | 1.46, 12316 |
| 19:38 (14:38) | 0 / 0 / 20 | 0 of 12 / 22 | up | (none active) | REACHABLE 60 | +117/+107; 173 / 0; 32 | 1.70, 12306 |
| 19:39 (14:39) | 0 / 0 / 20 | 0 of 12 / 25 | up | (none active) | REACHABLE 60 | +131/+127; 173 / 0; 32 | 1.60, 12317 |
| 19:40 (14:40) | 0 / 0 / 20 | 0 of 12 / 23 | up | (none active) | REACHABLE 60 | +105/+98; 173 / 0; 32 | 1.39, 12319 |
| 19:41 (14:41) | 0 / 0 / 19 | 0 of 12 / 22 | up | (none active) | REACHABLE 60 | +170/+159; 173 / 0; 32 | 2.50, 12316 |
| 19:42:0x (14:42:0x) | 0 / 0 / 20 | 0 of 2 / 19 | up | (none active) | REACHABLE 10 | +4007/+2107; 173 / 0; 32 | 3.31, 12317 |
| 19:42:1x (14:42:1x) | 0 / 0 / 19 | 0 of 2 / 20 | up | (none active) | REACHABLE 10 | +115/+105; 173 / 0; 32 | 2.95, 12316 |
| 19:42:2x (14:42:2x) | 0 / 0 / 20 | 0 of 2 / 20 | up | (none active) | REACHABLE 10 | +142/+137; 173 / 0; 32 | 2.65, 12322 |
| 19:42:3x (14:42:3x) | 0 / 0 / 21 | 0 of 2 / 19 | up | (none active) | REACHABLE 10 | +118/+111; 173 / 0; 32 | 2.55, 12327 |
| 19:42:4x (14:42:4x) | 0 / 1 / 1035 | 0 of 2 / 21 | up | (none active) | REACHABLE 10 | +182/+156; 173 / 0; 32 | 2.47, 12318 |
| 19:42:5x (14:42:5x) | 0 / 0 / 18 | 0 of 2 / 21 | up | (none active) | REACHABLE 10 | +280/+178; 173 / 0; 32 | 2.24, 12320 |
| 19:43 (14:43) | 0 / 0 / 20 | 0 of 3 / 22 | up | (none active) | REACHABLE 14 | +274/+245; 173 / 0; 32 | 2.05, 12311 |

## The self-heal watcher

Two rows during the run (11 before, 13 after):

- 19:28:26Z (14:28:26): `doubtful` — router answers **no**, lookups answer **no**, relay up yes; "One sign of the outside fails and the other answers. Not counted as lost."; mode dry_run.
- 19:30:36Z (14:30:36): `doubtful` — router yes, lookups yes, relay up **no**; the same words; mode dry_run.

## Real devices

At the first read the one other online android peer was idle and relayed; the movie server's log had no read from anything but the hub from 14:10 to 14:49 local; the games status's owner was the emulator at every read. **Seen, and not counted as a device in use:** at 19:17:54-19:18:05Z (in the wait, before the emulator was booted) a third android peer ("peer2") read online and active for one 10-s read, direct to the hub's own **public** address, receiving what the hub's held game sent (about 3.9 MB in those 10 s; the card +9,143 / +4,631 packets in that minute), then relayed and gone by the next minute. No game was started or owned by it and no movie was read. Most likely it was the hub's held game reaching its owner's address (run 6's emulator node) for a moment; I cannot say which device it was.

## Saves and what was left

- **Hashes at 19:14Z (the wait's start), 19:20Z (after the hub's end: the same), just before and after the Discard, and at 19:43:27Z; 274 lines (272 just after the Discard).**
- **The Discard (19:27:57Z, the app's own call to the hub):** removed the recovery index, the `.recovery` state and its picture — run 6's automatic save of the same game. Nothing else.
- **Written by the hub itself for the emulator's game:** the RetroArch per-game config rewritten at 19:27:58Z (the launch; not a save); the slot-9 state (`.state9`) and its picture at **19:29:01Z** (the second of the emulator's end); slot 0 (`.state`) and its picture, a new `.recovery` state and its picture, and the recovery index at **19:31:02Z** ("gave up, saved").
- **Unchanged:** slots 1-3 of every game and their pictures, the index, the switch-save index, the PS2 slot-8 file and its `.backup`, your copies.
- **The game:** ended by the loss (the probe ended the emulator 57 s into it): no END, no Don't Save, no SAVE. **The hub held it active and paused, still so at 19:43:14Z.** Left as it was.
- **The emulator:** ended by the probe; `emu.sh stop` after; its adb server ended; never rooted; the installed test build used; no test pairing, no drop-in, no companion restart.
- **Nothing of mine left running:** no qemu, probe, sampler, counter, watcher, emulator adb server or guard watch.
- **The tree:** HEAD `e6fc1c96`; this record added; nothing else changed by me.
- **Left outside the tree, not deleted:** `ntrig7_scratch` in the home folder (the probe's, samplers' and watchers' lines, the run log, the guard's folder, the tables, the scripts). The probe's and the counters' lines hold no address, MAC, port or name.
