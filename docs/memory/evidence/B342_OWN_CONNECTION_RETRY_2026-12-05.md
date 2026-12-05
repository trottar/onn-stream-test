---
memory_schema: 1
as_of: 2026-12-05
status: EVIDENCE — session B, queue CW (B342-B344), read line 00:59Z, closed about 01:30Z. In the tree only; nothing adopted, nothing committed, nothing installed on a device. The overlay library is unchanged (AAR_PIN 8e45a2be… stays; no new library needed by later builds)
---

1. B342 why, one line: the Kotlin side kept a failed start's node "started", so the next try skipped the start and waited on the node given the network-off interfaces, which nothing told of the change (B329's watch began only at "ready"); the Go side was not at fault.
2. B342 fixed in the app: a start that never came up is stopped (nothing left behind); the menu tries again by itself while in front: at each network change (B329's callback), resume, REFRESH, and a timer 5, 10, 20, 40, 60 s (capped).
3. The emulator, network off at the app's start then on, no force-stop in the check: "Connected: PrivyHub" 13.4, 13.4, 13.4 s after the network came back (each time it came back during a timer try's 8-s wait); came back during the idle wait instead: 5.1 s.
4. The dialog "Private network not started … Code: timeout" shown once per failing spell, gone by itself at "Connected" in every run.
5. Network dropped a minute under the open menu: the first build never came back by itself (the node was fine, REFRESH alone fixed it); now an unreachable menu on a running connection reads the status again at a network change and on the same timer: back in 6.6 s.
6. B343 what the 5 s waited for: the node's first contact with the hub. Nothing from the app reached the hub for 5.3 s after "ready" (sitting 2 and one launch here), then the stuck calls arrived together; this is not a wait in the app (a 2-s read was tried and taken out: launch 5.2 s).
7. B343 app: a start's failed first poll is tried again at once, and the first answered poll is one log line. Fresh launches against the live hub: first poll 0.18, 0.16, 5.42 s after the connection came up (2.2, 1.8, 7.1 s from launch). About three seconds: 2 of 3.
8. B343 hub (tree only, live at the companion's next restart, not mine): `cast` rows `target_on` (class, name, takes) and `target_off` (why: menu_left / takes_off / no_poll with its age), one per change, never per poll; no behaviour.
9. B344: CURRENT.md's build lines corrected from the records: TV box 768e26bb… (da340162 / 413), phone and tablet 50440982… (ff6245c3 / 412), the TV box's way back.
10. Tests: B342 JVM 12 x3, B343 JVM 4 x3, hub 8 x3; the whole JVM suite once (601, 86 classes) OK; hub B332 31 and B336 15 OK. No Go change, so no Go run.

## B342 — the app's own connection comes back by itself

**Why (found first).** Sitting 1's emulator run: `start failed code=timeout` with the network off; a return from Home failed
again with the network up; only a new process connected. In `OverlayRuntime.bringUp` the library's `start` succeeded, `waitUp`
timed out, and `started` stayed true. The next `bringUp` skipped the start (so the node was never given the interfaces and the
default route again) and waited 8 s on the node made with none. The node is told of a network change only by B329's watch,
which `OverlayGate.ensure` started only at "ready". So every try in that process timed out. The Go `Node` was not at fault:
`Stop` then `Start` in one process already worked (B288's test, and now the emulator).

**Changed (app only, `PrivyHub/app/src/main/java/`):**
- `streaming/OverlayInApp.kt`: `bringUp` stops a node whose start never came up (`dropFailedStart`, log `start dropped
  code=… n=…`); a node that was up (`active`) is kept through a missed wait (B329 rides that out). `OverlayGate.failedLine`
  shows the line once per failing spell; `connectionUp()` dismisses it and re-arms it at "ready". `OverlayNetWatch` also tells
  a listener each change except `caps`.
- `streaming/OverlayRetry.kt` (new): the retry's state. Waits 5, 10, 20, 40, 60, 60 … s; a network change gives a try 1 s
  later (a change during a try: the next try 1 s after it); nothing when the setting is off, the menu is not in front, or a
  try is running. `statusMisses`: the connection up but the menu's status read unreachable gives a status read on the same steps.
- `MainActivity.kt`: the watch and its listener from `onResume` while the setting is on; in `onPause` the timer is removed,
  the listener cleared and the watch stopped unless the node is up. REFRESH tries a failed connection again. The gate's
  result: a failure (`overlay_<code>`) schedules the next try; anything else clears it. An unreachable status read on a running
  connection schedules a read; an answered one clears it. Log lines: `retry next_in_ms=… failures=…`, `retry try why=…`,
  `retry up path=… after=…`, `retry status …`.

**Shown in the emulator** (headless, its own adb server and serial; x86_64 test copy only, library `8e45a2be…` = AAR_PIN;
installed over the earlier test copy, its data and pairing kept; nobody playing; no game started; the network off and on by
airplane mode; the process ended before each run, never during one):

| build | run | network back → "Connected: PrivyHub" | how |
|---|---|---|---|
| first (B342 a) | 1-3 | 13.4, 13.6, 13.5 s | a timer try was running: its 8-s wait, then a try 1 s after it, up in ~2.6 s |
| first | idle | 5.0 s | the `link` change: a try 1 s later, up in 1 s |
| first | drop 60 s | **not back in 120 s** | the node was told and fine (one REFRESH: "Connected" at once); nothing read the status again |
| final (B342 b) | 1-3 | **13.4, 13.4, 13.4 s** | as the first build's 1-3 |
| final | idle | **5.1 s** | as above |
| final | drop 60 s | **6.6 s** | `retry status why=net_link`, answered |

In every fresh run the dialog showed once (two failed tries, one line) and was gone at "Connected". The 13.4 s comes from my
staging (the network turned on 5 s after the first failure, exactly when the timer's try starts). A try cannot be cut short
because the library's wait has no cancel.

## B343 — listed quickly, and the hub can say when

**What the 5 s waited for.** In the hub's journal for sitting 2: the node "ready" 23:58:44.36Z, and **no request from the
app reached the hub until 49.797Z**. Then two nonces 33 ms apart (the stuck first one and the retry's) and the setup, status
and first poll in 90 ms. The app's first nonce POST has a 5-s read (`HttpControlTransport`), so it gave up at 49.38Z, just
before its own request arrived. Here launch 1 of the first B343 build did the same: nothing at the hub between "ready"
01:20:50.95Z and 56.27Z, then two nonces together. So the wait is in the node, on its first contact with the hub, and is
not ordered by the app. Five seconds matches a lost first handshake that is tried again after 5 s; that is inferred, not read.
Reordering cannot help either: the status read and the poll both need the session (`games`). A 2-s read on the first nonce
after a path change was built and tried (that launch: 5.2 s, no better), then **taken out**. Three fast failures would read
as "unreachable".

**Changed:** `streaming/Cast.kt` `MenuListener`: `pollsOk`; a start's first poll that fails returns `START` (the tick posted
at once); later misses as B340. `MainActivity.kt`: the poll's in-flight flag freed before the UI's turn (so the retry goes
at once), and one line `cast first poll ok ms_since_process_start=… ms_since_connection_up=…`. `companion/cast.py`:
`_target_rows()` at every sweep (`_expire`, which every poll, status read and target list runs). A row only.

**Shown in the emulator against the live hub** (the flag on; its own pairing; no game; opened fresh each time):

| build | first poll after the connection came up | from the launch |
|---|---|---|
| with the 2-s read (taken out) | 5.26, 0.09, 0.09 s | 6.9, 1.8, 1.8 s |
| final | **0.18, 0.16, 5.42 s** | **2.2, 1.8, 7.1 s** |

The hub's `target_on` / `target_off` rows are in the tree only. They are live at the companion's next restart, which is not
this session's.

## B344

`docs/memory/CURRENT.md`: the Active Objective's APK sentence corrected. "The client." gains a dated B344 bullet: the TV box,
the phone and the tablet, and the ways back, from `CAST_SITTING_2_2026-12-04.md` and `G6_BUILD_ff6245c3_2026-12-04.md`. The
2026-11-30 bullet and table are marked superseded and left in place.

## Rules and leftovers

No config, flag or drop-in changed; no unit restarted; no adb to a real device; nothing installed on one; no device APK
built (x86_64 emulator copies only, `PrivyHub/app/build/b342/`, git-ignored; the last is `9edde4d3…`, `80ce2ad9+dirty` /
415); no sudo, no nft; the Opal untouched; no pairing made or removed; no second companion. The emulator ran 01:03-01:24Z
and is off, with its adb server stopped; the app's process was stopped and the network left on. Scratch:
`~/privyhub_toolchains/tmp/b342/` (run scripts and run logs, outside the tree, not deleted) and
`~/privyhub_toolchains/tmp/b342_emu_start.txt`; `~/tmp_b342/` (gradle's TMPDIR and build logs). No address, title, game id
or path of a game in this record.
