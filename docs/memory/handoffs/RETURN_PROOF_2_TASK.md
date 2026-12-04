---
memory_schema: 1
as_of: 2026-12-04
status: TASK HANDOFF — session A. Written by session B (queue CR, B328) after B323's ten cases passed in the emulator; NOT RUN. The return proof again, as on 12-03 (evidence/RETURN_KEYFRAME_PROOF_2026-12-03.md), with B323's build; then, only at the user's "ready", the fifteen-minute sitting of queue CQ's B322
---

# RETURN PROOF 2 — twenty returns with the hub's half on and B323's build; then the sitting

**The record's first line must say:** "TWENTY RETURNS, THE HUB'S HALF ON, B323'S BUILD: N by themselves, N by one
RESUME, N by a second RESUME, none black, none frozen — or what was seen instead."

## Before anything
- Queue CR committed; `git status --short` empty. Outside 03:45-05:30Z. Nobody playing (`active`, `paused` false).
- Only `privyhub-companion`, `privyhub-diag` and the session-review timer active. **Read the `PRIVYHUB_*` lines and
  write the count down** (twenty-one on 12-04: do not assume it).
- `PrivyHub/app/src/test/.../B323CleanStartTest`, `B319ResumeGiveWayTest`, `B307ResumeWatchTest` → OK.

## 0. The way back, written first
Remove `~/.config/systemd/user/privyhub-companion.service.d/return-keyframe.conf`; `systemctl --user daemon-reload`;
one restart with nobody playing; read back the count before and no `PRIVYHUB_RETURN_KEYFRAME`.

## 1. The hub's half on for the proof (one restart)
`return-keyframe.conf` = `[Service]` + `Environment=PRIVYHUB_RETURN_KEYFRAME=1`; daemon-reload; one restart, nobody
playing; count + 1; `return_keyframe_config` `ignored` false; no journal error. Not a line: it comes off at §3.

## 2. Twenty returns in the emulator (as 12-03's)
- The test build from the committed tree, x86_64 only, the library's hash checked against `AAR_PIN` first; installed
  only in the hub's emulator (`overlay/emu.sh`, its own adb server and serial); no `debug.privyhub.*` property.
- **The driver:** session B's `~/privyhub_toolchains/tmp/cr2_twice.py` (read it first; it is CQ's `cq_home_live.py`
  with RESUME tapped as soon as the message shows and a second RESUME if the code comes again), and CQ's
  `cq_home_live.py` for the other kinds: steady 4, during a stall 4, across the handover 4, just after a return 4,
  twice in ten seconds 4 (`cr2_twice.py twice 2`). Each run ends END → Don't Save.
- **Know before you count:** since the overlay-home start went off (12-03 23:25Z) the emulator's streams are class
  `remote-direct` and start at 4000. On 12-04 three of six first starts in the emulator stuck before any return (4
  frames, then nothing; "Game stream isn't ready"), session A's own 12-03 build included: the emulator's hardware
  decoder, not a return. Such a run is ended (`cr2_end.py`), counted apart as "start stuck", and run again; it is not
  one of the twenty.
- **Pass** = none black, none frozen: each return a picture by itself, by one RESUME, or by a second RESUME (the app's
  log says `clean start after the code` and, on the second, `the software decoder`).

## 3. The close of the proof
The hub's half off by §0 (one restart, the count back). The record
`evidence/RETURN_PROOF_2_<date>.md`: the first line above; the twenty in a table (kind, start, how each came back,
the codes and RESUMEs); the hub's `return_keyframe` rows; the starts that stuck, apart. Nothing adopted.

## 4. Only at the user's "ready": the sitting (fifteen minutes of their time)
As queue CQ's B322 wrote it: the build with B318-B323 on the TV box (the Tailscale app on for the install and off
after: the user's two plain steps); `PRIVYHUB_RETURN_KEYFRAME=1` on for the sitting by one drop-in and one restart,
kept as a line only at the user's word at the close; one normal game — the 60-second bar, then Home and back
**three times**, the user saying each time: came back by itself / asked to resume and RESUME worked / black or
frozen; any black or frozen = the way back to the build the TV box has. Every wait with its length; nothing about adb.
