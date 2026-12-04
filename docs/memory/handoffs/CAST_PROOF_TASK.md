---
memory_schema: 1
as_of: 2026-12-04
status: TASK — written by session B (B335, queue CT), not run. The proof of B332-B334 (who owns the game, Play on TV, Move a running game, PS2 Continue) for session A. Part one unattended on the hub and its emulator; part two only at the user's "ready", about fifteen minutes. Nothing adopted by it unless the user says so
---

# CAST PROOF — Play on TV and Move, on the hub, then once at the TV

**The record's first line:** "CAST PROOF: part one <n>/<n> cases as written (failed: …); part two <not run | the
picture up, Play on TV <user's word>, the move there <word> and back <word>>; the flag <kept | out>, the build <kept | back>."
Record: `docs/memory/evidence/CAST_PROOF_<date>.md`. A device is its class and the name its user gave it. No address,
MAC, SSID, endpoint, serial, pad id, title, game id, path, key or sign-in link in the record or a log kept.

## Rules (both parts)
- Never between 03:45Z and 05:30Z, nor across the 16:37Z catch-up. Start only when nobody is playing
  (`/plugins/games/status` `active` false) and read it before every game start; a real device starting a game ends
  the run at once ("stopped: someone played"), the flag still taken out.
- **No save written:** every game ended **Don't Save**; no SAVE pressed. The slots 1-3 of each game used: listing and
  hashes before and after, unchanged. No recovery save left at the end (`recovery_state_detail` `exists` false; one
  the run left goes by the app's own Discard, said in the record).
- The emulator under queue CM's rules (headless, its own adb server, its own serial only; a title the hub already
  has, launched as the app launches it; shut down at the end). No adb to a real device in part one.

## Part one — nobody at a TV (about 40 minutes)
1. **Before:** the companion's lines read (21), HEAD named, the B332-B334 tree's x86_64 test build on the emulator
   (its own pairing, as CS's; "Let other devices start games here" turned on in its Settings: a handheld's is off).
2. **The flag:** `privyhub-companion.service.d/cast-proof.conf` = `PRIVYHUB_CAST=1`, daemon-reload, **one restart with
   nobody playing**; 22 lines read back; `status` now carries `cast`.
3. **The second device:** a short script under a **test pairing** named "Proof script" (the host opens the 120-s
   window from loopback, the script pairs with the one-time code, then nonce + signed setup and `X-PrivyHub-Session` on
   every call, as `tests/session_identity/common.py` does it). Its key only in the run's scratch. For a stream of its
   own it declares a port it binds and discards (the bench's null far end). At the end its record is removed from
   `paired_devices.json` (the file's other records byte for byte the same, read back).
4. **The cases, each once, in order** (the hub's `cast` rows in the recovery log are the evidence; a screenshot of
   the emulator for each line it shows):
   | # | case | met when |
   |---|---|---|
   | 1 | the script casts a game to the emulator on its menu | picked up ≤ 2 s; "Starting … — sent from Proof script" shown; started after the 5 s; the script reads `started` |
   | 2 | the same, Cancel pressed on the emulator inside the 5 s | `cancelled` both sides; nothing launched |
   | 3 | the script polls as a TV each second, stops, and within 2 s the emulator's Play on TV to it (the hub's freshness is 3 s) | the emulator says "… didn't pick it up" at 15 s |
   | 4 | the emulator's setting off, the script casts to it | refused: "… is set not to take games from other devices" |
   | 5 | the emulator in its stream (not on its menu), the script casts to it | the ownership question to the script; its "leave" ends nothing |
   | 6 | the emulator at Home (PrivyHub not in front) | "Open PrivyHub on the TV first" |
   | 7 | the script launches a game, then Move to the emulator | the emulator picks it up, its picture up, the game resumed; the script's notice "Moved to …"; owner the emulator; the move's recovery save gone |
   | 8 | back: the emulator's END → Move to Proof script; the script starts its null stream and readies | owner the script; the emulator's screen "Moved to Proof script" |
   | 9 | a move to the script that never starts | at 45 s the emulator is told, with RESUME; RESUME brings its picture |
   | 10 | the ownership question, both answers: the script asks for another title while the emulator plays | "leave": the game plays on; `take_over=1`: the emulator's stream closes with "Proof script started another game…" |
   | 11 | an unpaired asker: a plain call from the hub's LAN with no token, and the hub itself | "Pair this device with the hub first" |
   | 12 | B334: a PS2 game's Continue on the emulator (only if a PS2 title already has slot 1; read only) | `ps2_start_wait` row; the load answers; the stream after it; no "HTTP" on screen |
5. **After, whatever the result:** the games ended Don't Save; the slots and the recovery index as before; the drop-in
   out, daemon-reload, one restart with nobody playing, **21 lines** read back; the test pairing removed; the emulator
   off and its adb server stopped; `git status --short` as before.

## Part two — only at the user's "ready" (about fifteen minutes)
- **Needs:** part one met. The flag on again (the same drop-in, one restart, nobody playing). The TV box gets the
  B332-B334 build (armeabi-v7a) over today's, today's kept for the way back. The phone and the tablet get the arm64
  build **through the user's tablet chat** (the file's name, its hub path and its hash's start, nothing else).
- **The TV box's gate is only that a game starts and shows a picture.** No percent bar (12-04's sitting was stopped by
  a bar set inside the TV box's own noise and never reached its test). Then, the user's word after each:
  1. On the phone: a game's page → **Play on TV** → the TV says "Starting … — sent from <phone>" and plays it, the
     controllers paired to the TV as today. END → Don't Save on the TV.
  2. On the tablet: start a game, play a moment, END → **Move to TV**; the TV picks it up and plays on.
  3. Back: on the TV, END → **Move to <tablet>** (the tablet's "Let other devices start games here" turned on first,
     PrivyHub open on its menu). Then END → Don't Save.
- At the TV in plain words ("a game", "the TV", "the tablet"); count the presses to each button before sending the user.
- **After:** the flag kept as a line only at the user's word, else the drop-in out and one restart; the TV box's
  build kept only at the user's word, else today's back on and read back.
