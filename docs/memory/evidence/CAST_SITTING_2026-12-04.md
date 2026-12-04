---
memory_schema: 1
as_of: 2026-12-04
status: EVIDENCE — session A, CAST_PROOF_TASK.md part two (_cowork_prompt.txt; read line 23:44:34Z, ended 23:52:01Z). STOPPED AT STEP ONE: the emulator check (B340) NOT MET, so today's sitting at the TV is off and the user was asked nothing. The flag out again (21 lines), the test pairing removed, the emulator off; the TV box, the phone and the tablet untouched. Nothing adopted; nothing committed by session A
---

# CAST SITTING — Play on TV and Move at the TV (2026-12-04)

CAST SITTING: part two not run at the TV — the emulator check not met (not listed after one REFRESH; the app's own connection, failed at its start, never came back without a new app process); the flag out, the build not changed.

1. **The emulator check (B340), not met.** The x86_64 build `da340162` / 413 on the emulator, "Let other devices start games here" stored on. Its network off, the app started 23:48:17Z: "Companion unreachable" at 23:48:21Z. Network back 23:48:30Z. A dialog "Private network not started — PrivyHub could not start its own connection to the hub. Code: timeout" covered the menu (the first REFRESH tap found no button, nothing pressed); OK 23:49:03Z; **one REFRESH at 23:49:13.0Z; not listed at any read, once a second for 20 s**; the status line stayed "Companion unreachable". No force-stop during the check.
2. **Why (read, not fixed):** the emulator's app is on its own connection (`overlay_own_connection` true; path `overlay_in_app`, why `lan_silent`). Its start at 23:48:18Z failed (`start failed code=timeout`, the network off). REFRESH reads the hub's status but does not start the connection again; only a resume does (`refreshOverlayPath()` in `onResume`). So the hub never answered the app, and B340's REFRESH and connection-up starts never ran.
3. **Read after the check (not part of it):** a return from Home (23:50:48Z) started the connection again and it **failed again** (`code=timeout`, the network up: Wi-Fi connected, the internet answering); not listed in 15 s, still "Companion unreachable". A **new app process** (force-stop, launch 23:51:19Z): "Connected: PrivyHub" and **listed as "PrivyHub emulator test" (handheld) at +3.3 s**. So the app's own connection, once failed in a process, does not come back in that process.
4. **A second staging was not made:** the task's other way (the app started while the companion is stopped) needs the companion stopped once more; that call was refused, so it was not run.
5. **The TV box:** not touched. Still 6b7a1d66 / 389 (`cb1500bc…`) by the last read-back (12-04 16:28Z); the new armeabi-v7a build was made but **not installed**.
6. **The builds** (from the committed tree at `da340162`, `git status --porcelain` empty during both builds; library `8e45a2be…` = `AAR_PIN`; git-ignored, `PrivyHub/app/build/cast_sitting_da340162/`): x86_64 `ae779189…`, `da340162` / 413, 19,267,272 bytes (on the emulator, read back `ae779189…`); armeabi-v7a `768e26bb…`, `da340162` / 413, 18,942,381 bytes (not installed anywhere).
7. **Tries 1-3 at the TV:** not run. **The two questions:** not asked.
8. **The flag:** `cast-proof.conf` (`PRIVYHUB_CAST=1`) in, daemon-reload, one restart 23:47:04Z with nobody playing: 22 lines, `status` carried `cast`, no journal error, the new process owned the port. **Out:** moved to `~/privyhub_dropins_off/cast-proof.conf.2026-12-04-sitting`, daemon-reload, one restart 23:51:32Z with nobody playing: **21 lines**, no `PRIVYHUB_CAST`, 21 drop-ins, no `cast` in `status`, no journal error, the new process owned the port.
9. **The test pairing "Proof script":** made 23:47:20Z (loopback window, one-time code, nonce and v3 signed setup); removed 23:51:45Z, `paired_devices.json` written back from the copy before, `cmp` equal (mode 600); its setup refused after (`unknown-device`). **Saves:** no game started; 205 slot lines the same before and after; no recovery index.
10. **The close:** the emulator off 23:51:49Z, its adb server (its own port) stopped. Companion lines 21 before, 21 after (the 21 adopted lines). `e3_state --check` 23:52:01Z: `ok` false, `apk` MISMATCH (the app's newest report is still ac6df7cd's, as before the sitting), preflight `ok` true, no game, `onn_own_connection` true. No adb to a real device; nothing installed on one; no sudo, no nft; the Opal untouched; no source file edited. Scratch (the script, its dead key, the emulator's screenshots) in the toolchain folder's scratch, outside the tree, not deleted.

## For Cowork (not acted on)
- B340 is not proven on a device. The way the check was staged ("its own network off", as the task allows) cannot reach B340 on an app that uses its own connection: its connection's failed start is never retried in the same process (a return from Home tried once more and failed again with the network up). On the TV box (its own connection on) this would read as: a TV box whose app started while the house's network was down stays "Companion unreachable" until PrivyHub is closed and opened again.
- To prove B340 itself, the other staging (the app started while the companion is stopped, its connection up) needs a second stop of the companion in the sitting; say whether that is allowed.

## Before (23:44-23:46Z)
- 23:44:34Z, outside 02:50-05:30Z. `git status --short` empty; HEAD `da340162` (G6-BUILD record only), which holds B340
  (`ff6245c3`; `B340MenuListenerTest.kt` tracked).
- Only `privyhub-companion`, `privyhub-diag` and `privyhub-session-review.timer` active. **21** companion `PRIVYHUB_*` lines,
  21 drop-ins, no `PRIVYHUB_CAST`. Nobody playing (`active` false, `paused` false). No recovery index.
- `e3_state --check` before: `ok` false, `apk` MISMATCH (read from the app's newest report, ac6df7cd's from 12-04's
  next-build sitting; 6b7a1d66 sends no hash), preflight `ok` true.
- Slots: 205 lines hashed (every slot 1-3 file the index names, the states folder, the index) into scratch.
- `paired_devices.json` copied to scratch before any pairing (`c6e0c10d…`).

## 0. The ways back (written before any change, 23:46Z)
- **The TV box's build:** 6b7a1d66 / 389, `~/onn_living_work/prev_6b7a1d66_app-debug.apk`, sha256
  `cb1500bcfa8e51314ac75f0fa33b8ec09240c8dc0d5c1a8286b22f14b4b55bd8`, 18,871,541 bytes (read 23:45Z; the same file as
  `PrivyHub/app/build/one_build_6b7a1d66/app-debug.apk`). Back = the Tailscale app on (the user's hand), `adb install -r -d`
  it over the new build; read back one path, `cb1500bc…`, 6b7a1d66 / 389, every `debug.privyhub.*` empty, the stored
  setting on; the Tailscale app off (the user's hand). Never an uninstall.
- **The proof's drop-in** (`cast-proof.conf`): removed, `daemon-reload`, one restart with nobody playing; 21 lines read back,
  no `cast` in `status`, no journal error.
- **The test pairing "Proof script":** `paired_devices.json` written back from the scratch copy taken before, `cmp` equal.
