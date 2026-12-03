---
memory_schema: 1
as_of: 2026-12-03
status: TASK HANDOFF — a later sitting at the TV, on the user's word. Written by session B (queue CO, B312); NOT RUN. Where the in-app connection's extra press delay and late frames come from, and four candidates behind their own debug properties (absent = the 12-03 build), each tried against none on the onn
---

# THE IN-APP CONNECTION'S COST — one candidate at a time against none

**First, the 60-second check** (B301's bar, `ONN_OVERLAY_IN_APP_TASK.md`): the build with these properties, nothing set,
one normal game for a minute through PrivyHub's own connection, the Tailscale app off: `path: overlay_in_app`, no code,
no picture gap over 2 s, frames shown at 60 s ≥ 79.7 %. Fail: stop there; nothing below.

**The onn's adb, as B306 leaves it:** the hub does not reach it (12-03: it was reached through the Tailscale app, now
off). B306's one try at the far end the hub's overlay client reports for the app node was **not made** (refused by the
session's own permission layer). Setting a property needs adb. Before the sitting: session A tries that one reach (as
B306 writes it); if it does not answer, the properties are set with the Tailscale app on for the setup only, then the
user switches it off before each stream (plain words: "the Tailscale app off, please"; never adb at the TV).
`debug.*` properties last until the TV restarts: read each back before a stream.

## What 12-03 shows (Part I, the in-app node, 538 s; Part S, the Tailscale app, 591 s)
| | I | S | |
|---|---|---|---|
| press to shown p50 / p95 | 86.5 / 112.1 ms | 73.6 / 103.9 ms | +12.9 ms |
| stage p50: uplink, downlink | 7.5, 7.5 | 5.8, 5.8 | +1.7 each way |
| stage p50: hub apply to forward | 31.0 | 27.0 | +4.1 (the hub's side; different press samples: 9,740 against 3,001 tags with a known capture) |
| stage p50: send wait, dispatch, receive to shown | 17.3, 12.3, 28.1 | 18.2, 13.2, 28.4 | the app's own stages the same |
| control round trip | 341 ms | 61 ms | I's clock offset ± 170 ms: the up / down split is soft |
| late frames (stale) / overflows a minute | 11.8 / 3.3 | 5.1 / 1.3 | |
| arrivals over 50 ms | 0.69 % | 0.49 % | |
| the app's receive socket queue (sampler median / max) | **9,856 / 47,360 B** | **0 / 60,672 B** | about one frame waiting at a typical sample in I |
| PrivyHub's CPU p50 | 170.9 % | 118.1 % | +52.8 = the node's work moved in (the Tailscale app 45.8 % in S) |

**Reading:** the app's own stages are equal; the 13 ms sits between the hub's forward and the app's receive (+1.7 ms
each way at the p50, more at the tail) and in a packet waiting in the app's receive socket — the node delivers in
bursts, and the receive thread competes with the node's own goroutines on the same four cores (275 % of 400 % busy).
The late frames follow from the same bursts: a frame read late is decoded behind its successor and dropped as stale.
**Likely, not proven:** one stream a part; the stages are p50s (they do not sum); the hub's 4.1 ms is not the TV's.

## The candidates (each its own property; nothing set = the 12-03 build; the report's `inapp_cost` lists what was used)
| property | value to try | aims at |
|---|---|---|
| `debug.privyhub.recv_priority` | `urgent_display` | the socket queue: the receive thread ahead of the node |
| `debug.privyhub.feed_priority` | `urgent_display` | the decoder's feed after a clump |
| `debug.privyhub.input_queue` | `8` | the overflows (tonight 4) |
| `debug.privyhub.inapp_gogc` / `inapp_gomaxprocs` | `200` / `2` | the node's pauses and its share of the cores — **set as the Go runtime's environment before the node loads; whether the runtime reads it in the app's process is unproven** (no effect visible in the emulator) — if PrivyHub's CPU and the bursts do not move, the library needs `debug.SetGCPercent` / `runtime.GOMAXPROCS` itself (a library rebuild, a new pin) |

## The sitting (about 40 minutes of the user's play)
- Nobody playing between parts; the hub's config unchanged; one normal game, save 1 loaded each part, about 5 minutes
  a part, the Tailscale app off in each. Order drawn before: none, then the candidates in a drawn order, none again last.
- Per part, from the report and the heartbeats (B310's per-heartbeat late frames now give halves): press to shown p50 /
  p95, late frames and overflows a minute, the sampler's socket queue and PrivyHub's CPU, frames shown.
- **A candidate counts** when it moves its own aim (the table's last column) past both "none" parts' spread, and frames
  shown and unrecoverable are no worse. Nothing adopted at the sitting: a property that counts goes to Cowork.

## Shown in the emulator (B312, queue CO)
Each property set alone and all together, one short stream each: no code, frames shown as with none, the report's
`inapp_cost` naming what was used; every `debug.privyhub.*` empty before and after (`evidence/B305_INAPP_LIVING_WITH_2026-12-03.md`).
