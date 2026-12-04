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
- **B337 (queue CU): slot 0 is the hub's scratch, not a user's.** A user loads and sees only slots 1-3 (the
  manager's `SAVE_STATE_SLOTS = (1, 2, 3)`; Continue reads the slot index; the start dialog's Load Save lists slots
  1-3). Slot 0 (`<stem>.state` and its picture) is RetroArch's own working file: every SAVE, every LOAD and every
  recovery save (a stall's and a move's alike) goes through it. So the comparison is: every slot 1-3 file, its
  picture and the slot index the same hash before and after; slot 0 and its picture **named as scratch** (changed at
  each move, expected); the recovery file gone at the end. (A PS2 game's move uses PCSX2's reserved slot 8, a
  GameCube's Dolphin's reserved slot: neither a user's.)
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
   *Queue CU, the words as the app has them:* case 8 from the emulator (a handheld) is END → **"Move to TV"** (a
   handheld with one TV names it that way; "Move to <name>" is a TV's form). Case 12: the start dialog has no button
   named Continue: **"Load Save" → "Slot 1"**.
5. **After, whatever the result:** the games ended Don't Save; the slots and the recovery index as before; the drop-in
   out, daemon-reload, one restart with nobody playing, **21 lines** read back; the test pairing removed; the emulator
   off and its adb server stopped; `git status --short` as before.

## Again: cases 7, 8 and 9 (queue CU, after B336; about fifteen minutes)
Part one's 12-04 run met 11 of 12; case 7 was not met: the emulator's own launch of the moved game was refused by the
emulator manager ("A PrivyHub game session is already running" on its screen), and case 8 was met only because the
script started a stream without a launch. B336 (hub only, no app change): the launch of the moved game from the
device the move goes to **joins the kept, paused game** (no second start, no restart, no slot load; the launch's reply
carries `cast_joined`, the log a `cast` row `move_joined`), and the manager's line never reaches a screen.
- **Needs:** B336 committed and HEAD named; the rules above; nobody playing. The emulator keeps the test build it
  has (B336 changed no app code; read its version, do not rebuild). The test pairing "Proof script" made again as in
  step 3, removed at the end.
- **The flag:** the same drop-in (`cast-proof.conf`, `PRIVYHUB_CAST=1`), daemon-reload, one restart with nobody
  playing, 22 lines read back, `status` carries `cast`.
- **Slots first:** the slot comparison per B337 above (slots 1-3, their pictures and the index hashed; slot 0 named
  as scratch).
- **Each once, in order:**
  | # | case | met when |
  |---|---|---|
  | 7 | the script launches a game (its null stream, ready), then Move to the emulator | `move_started`, `cast_picked`; the emulator's launch answered with `cast_joined` (a `move_joined` row), **no** "Game launch failed" on its screen; its picture up, the game resumed; `cast_done`; owner the emulator; the script's notice "Moved to PrivyHub emulator test"; no recovery index after |
  | 8 | back: the emulator's END → "Move to TV"; the script polls as a TV and **launches the app's way first** (`/plugins/games/launch?id=…` as the app sends it), then its null stream and ready | the script's launch answered with `cast_joined` (not "The hub is already running this game"); one emulator throughout (its process the same before and after, read with `pgrep`; the id not written down); `cast_done`; owner the script; the emulator's screen "Moved to Proof script" |
  | 9 | a move from the emulator to the script that never starts | at 45 s the emulator is told "Proof script didn't start it. The game is paused here." with RESUME; RESUME brings its picture; `move_resumed_here`; the recovery save discarded |
  If the emulator's own decoder shows no picture ("Could not bring the game back. Code: resume_no_picture", as in
  12-04's case 9 and queue CM), write that as the emulator's, restart its app once, and judge the hub's part by the
  rows: `move_joined` and no "already running" on its screen.
- **After, whatever the result:** the games ended Don't Save; the slot comparison again (slots 1-3 and the index the
  same; slot 0 and its picture named as scratch); no recovery index; the drop-in out, daemon-reload, one restart with
  nobody playing, **21 lines** read back; the test pairing removed (`paired_devices.json` byte for byte the copy
  before); the emulator off and its adb server stopped; `git status --short` as before.

## Part two — only at the user's "ready" (about fifteen minutes)
- **Needs:** part one met. The flag on again (the same drop-in, one restart, nobody playing). The TV box gets the
  B332-B334 build (armeabi-v7a) over today's, today's kept for the way back. The phone and the tablet get the arm64
  build **through the user's tablet chat** (the file's name, its hub path and its hash's start, nothing else).
- **The three builds (queue CV), each from the commit that holds B340** (after `45ef0baf`; none is built yet, and
  B336 changed no app code, so B340 is the only app change since `ba84ee16`). The record names each by class, commit
  and the start of its hash, read from the file itself:
  1. **the TV box:** armeabi-v7a, built and installed by session A at part two's start (today's kept for the way back);
  2. **the phone and the tablet:** one arm64-v8a build. **The user's other chat installs it** (the file's name, its hub
     path and its hash's start sent to the tablet chat, nothing else);
  3. **the emulator:** x86_64 test build, by session A, for the check just below.
  A build from an older commit (`ba84ee16`'s `dbba2362…` on the emulator, CT's arm64) has no B340: an app started
  while the hub could not be reached is never listed. Do not use one.
- **Before the TV, on the emulator, once (queue CV, B340):** the flag on; the emulator's app (the x86_64 build above;
  "Let other devices start games here" on) started while the hub is unreachable — its own network off, or started
  before the hub's restart answers — so its status line reads "Companion unreachable". Then the hub reachable, and
  one REFRESH on the emulator (or its connection coming back). **Met when** the test pairing's `cast-targets?class=`
  (the class the emulator is) lists it **within five seconds** of the hub answering, with **no force-stop** and no
  relaunch. Read it once a second; write the seconds. Not met: stop. Part two waits, and the user is not asked.
- **At the TV, before the user is asked for anything (queue CV):** with PrivyHub open on the TV box's menu, the TV box
  is read as **listed** the way the phone's Play on TV will list it. The hub writes no row for a poll or a target
  list (`companion/cast.py` `poll` / `targets`), so the read is the test pairing's own `cast-targets?class=tv`, the
  same list the phone's game page shows. Write the TV box's name from it, with no address or id. If it is not listed
  within ten seconds, the user is **not sent** to try. Write what was read, take the flag out, and stop.
  (For these two reads the test pairing "Proof script" is made again as in part one's step 3, and removed at part
  two's end, `paired_devices.json` byte for byte the copy before.)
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
