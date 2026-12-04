---
memory_schema: 1
as_of: 2026-12-04
status: EVIDENCE — session B, queue CV (B340-B341; read line 23:21Z). B340 built (app, JVM tests only; shown only when the hub's status carries cast, as before), B341 written (not run). No APK built; nothing installed; nothing adopted; nothing committed
---

1. **Why the app wasn't listed:** the menu's listener started only from a games-status read. The menu makes that read only at a resume (350 ms after, then two retries 350 ms apart, then "Companion unreachable") and after a game action; nothing reads it on a timer. An app started with the hub unreachable tried three times in about a second and never again. REFRESH and the app's connection coming up read nothing, so it stayed unlisted until a force-stop.
2. **B340:** one small class, `Cast.MenuListener` (`streaming/Cast.kt`), now makes every start and stop decision. `MainActivity` tells it each event: resume, pause, live TV or a video starting or ending, each status read and what it found, the read giving up, each poll's result, REFRESH, and the app's own connection coming up (the in-app path chosen).
3. **Starts:** any status read that carries `cast` with the menu in front starts the listener at once (its first poll posted now, well inside two seconds). REFRESH and the connection coming up each ask for one status read. A return from Home or a stream (resume), or from live TV or a video (the player released), starts it at once when the hub's last word was `cast`. A hub restarted with the flag newly on is found at the next status read.
4. **Stops:** the menu leaving the front stops it: the app paused, or live TV or a video playing in it (before, it went on polling with `menu=0`). Three missed polls in a row also stop it (the hub restarted, the link down, or the flag now off), and the menu then reads the status once, today's way. It never runs twice: it starts only from stopped and stops only from running, and the tick is removed before every post.
5. **Unreachable or no `cast`:** no listener, and nothing new on a timer. The menu finds the hub again as today (a resume, a game action), plus REFRESH and the connection coming up, one status read each. A video ending reads nothing.
6. **Tests:** `B340MenuListenerTest`, 13 tests over a hand-driven clock that plays the activity's part. They cover the normal start, the unreachable start then REFRESH, the unreachable start then the connection coming up, a restart with the flag newly on, a restart under a running listener, a restart that is back before three misses, a restart with the flag off, returns from Home, a stream, live TV and a video, never twice, stopping when the menu leaves, and no `cast` or unpaired. Three runs OK. With REFRESH and connection-up put back to doing nothing, 3 fail.
7. **The whole JVM suite once:** 585 tests, 0 failures (572 before plus these 13). `MainActivity.kt` compiled with it; no APK assembled.
8. **B341:** `handoffs/CAST_PROOF_TASK.md` part two, 22 lines inserted, none removed. It names the three builds (TV box armeabi-v7a, phone and tablet arm64-v8a, emulator x86_64), all from the commit holding B340 (none built yet; the user's other chat installs the arm64 one). It adds the emulator check (started unreachable, listed within 5 s with no force-stop, once) and the TV box read as listed before the user is asked; not listed means the user is not sent.
9. **Found:** the hub writes no row for a poll or a target list, so "listed" is read from the test pairing's own `cast-targets`, the same list the phone's Play on TV shows.
10. **Rules:** no config, flag or drop-in changed, no unit restarted, no adb, nothing installed, no APK, no emulator, no sudo or nft, the Opal untouched, no second companion. 21 companion lines before and after; nobody playing. Open: B340 on a device (B341's emulator check, then the TV box).

## Changed
- `PrivyHub/app/src/main/java/streaming/Cast.kt`: `MenuListener`, `Act`, `POLL_FAILS`.
- `PrivyHub/app/src/main/java/MainActivity.kt`: `castApply`; `castMenu` in place of `castMenuResumed` / `castKick`; the events wired (onResume, onPause, `playMedia`, `releasePlayer`, the status read and its giving up, the poll, REFRESH, `refreshOverlayPath`'s answer).
- `PrivyHub/app/src/test/java/streaming/B340MenuListenerTest.kt` (new, 13).
- `docs/memory/handoffs/CAST_PROOF_TASK.md` (insertions).
