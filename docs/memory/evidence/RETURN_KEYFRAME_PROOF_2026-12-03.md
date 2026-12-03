---
memory_schema: 1
as_of: 2026-12-03
status: EVIDENCE — session A, queue CQ's proof (read line 22:46:39Z). Part one NOT PASSED (one frozen after RESUME); the hub's half switched off again; part two not run. Nothing adopted; nothing committed
---

1. **Twenty returns with the hub's half on (`PRIVYHUB_RETURN_KEYFRAME=1`): steady 4 by themselves; during a stall 3 + 1 by one RESUME; across the hub's handover 2 + 2 by one RESUME; just after a return 4 by themselves; twice inside ten seconds 2 by themselves + 1 pressed again before it could be judged + 1 code → RESUME → frozen.** Total 15 by themselves, 3 by one RESUME, 1 not judged, **1 frozen**; never black.
2. **NOT PASSED:** the twentieth return (twice in ten seconds, cycle 2, press 2, 23:02:36Z) ended with "Could not bring the game back" (RESUME and OK shown); RESUME opened a stream whose picture never came: the same case as B318's record line 4 (without the flag), unchanged by the hub's half.
3. **What the rows show for it:** the hub's half answered every wake — `return_keyframe` heartbeat 1 (27 ms wake→restart), request 1 (317 ms), retry 2 (3,529 ms), retry 3 (1,680 ms), then v2's `encoder_restart` (attempt 7); no restart error. The app received the video at the full rate (about 1,600 packets per 2 s) and queued frames (48 → 765) but showed **1 frame** in 20 s; after RESUME, 1,469 frames queued, **0 shown** in 25 s, and no `session_started` row (the RESUMEs that worked each had one about 4 s after the stream opened). So the picture reached the app and its decoder never showed it: the stuck part is past the hub's half.
4. **The hub's half's rows across all twenty:** `return_keyframe` 33 rows (22:48-23:04Z) — wake `heartbeat` 26, `request` 2 (stall cycle 2, twice cycle 2), `retry` 5 (attempts 2-4); method `restart` every time; restart error none; wake→restart 1-10,112 ms over all, a first try (28 rows) at most 317 ms. In 19 of 20 the picture came back after it (by itself or by RESUME).
5. **The settings:** before 22 lines (22:46:39Z); the drop-in `return-keyframe.conf` (`[Service]` + `Environment=PRIVYHUB_RETURN_KEYFRAME=1`), daemon-reload, one restart 22:47:12Z with nobody playing → 23, `return_keyframe_config` read (`ignored` false, retry 3,000 ms, 4 tries), no journal error. Way back: the drop-in removed, daemon-reload, one restart 23:04:06Z with nobody playing → **22**, no `RETURN_KEYFRAME`, no journal error.
6. **The test build:** from the committed tree (cb204b51), x86_64 only, the library's hash checked against `AAR_PIN` first (match); `dbbc77c8e38285072fd6328b37dd7ab3aa7a4af34ae5a979acd96d2be41877f7`, version 394, name `cb204b51+dirty` (the dirt = this untracked record only), 19,211,368 bytes; installed only in the hub's emulator.
7. **The emulator:** started 22:48Z after reading nobody playing; headless; its own adb server (port 5039) and serial in every command; no `debug.privyhub.*` property set; five driver runs 22:48:30-23:03:31Z (session B's `cq_home_live.py`, read first, unchanged; its helper `cm_ui.py` goes through `emu.sh` only); each ended END → Don't Save (`game_ended` true); off 23:04:00Z, its adb server stopped (the default adb server, not the emulator's, was already running and was left alone).
8. **Saves:** no SAVE pressed, no slot 1-3 touched. The live hub's own stall save (slot 9) was rewritten 30 times on the emulator's game, and RetroArch rewrote that game's own battery file once (23:02:03Z), as on every live-path run (CM-CQ).
9. **No adb to the TV box or the tablet; nothing installed on either; no sudo, no nft; the Opal untouched.** The scratch folders `cq_hub/` and `cq_tmp/` **left in place** (the user did not answer the question). Part two not run (part one did not pass).
10. Nothing adopted; nothing committed by me.

## The way back (written before any change)
- Part one: remove `~/.config/systemd/user/privyhub-companion.service.d/return-keyframe.conf`; `systemctl --user daemon-reload`;
  with nobody playing, one `systemctl --user restart privyhub-companion`; the `PRIVYHUB_*` lines read back: 22.
- Before: 22 lines (read 22:46:39Z), the companion up since 16:43:27Z, no `return-keyframe.conf`. Taken 23:04:06Z: 22.

## The runs (driver results in `~/privyhub_toolchains/tmp/cr_<kind>.json`; times Z; "back" = the driver's read, 30 frames more)
| kind | start | returns |
|---|---|---|
| steady (Home 5.2 s) | 22:48:30 | back 3.1, 3.1, 5.1, 3.1 s |
| stall (3.2 s, inside the stall pause) | 22:51:17 | back 5.2 s; code → RESUME → back 3.1 s; back 3.1, 3.1 s |
| handover (7.7 s) | 22:54:26 | code → RESUME → back 3.1 s; back 3.1, 3.1 s; code → RESUME → back 3.1 s |
| just after a return (3.2 s) | 22:58:11 | back 3.0, 3.1, 3.1, 3.1 s |
| twice in ten seconds (2.2 s each) | 23:00:55 | back; back 3.1 s; not judged (pressed again); **code → RESUME → frozen** |

The three codes cleared by RESUME (stall c2, handover c1 and c4) each followed a handover's own `encoder_restart` with no picture; after RESUME each had `session_started` about 4 s after the stream opened, then the picture (in two, through a `client_stall` pause answered by `return_keyframe` heartbeat 1 or the stall's end).

## Earlier tonight (the user's own game, before the read line; read only, nothing changed)
- 22:34:54-22:35:33Z: the TV box's link to the hub went silent about 37 s (its 19 held heartbeats arrived at once at 22:35:33Z; about 30,000 video packets lost; signal −58 to −68 dBm throughout). The hub's controller-silence save (slot 9) and pause, then the resume at the controller's return (22:35:33.1Z), were as built.
- **A stuck pause found:** 140 ms after that resume the app's own desync report (`client_output_silence`, age 1,000 ms, from the silence just ended) paused the game again. A client-reported pause leaves only by the app's ready gate; the app's picture came back by itself 1.5 s later, so no gate came, and the game stayed paused under the reconnecting message until the stream closed (22:35:44.8Z). The user came back in at 22:36:05Z. Not in KNOWN_ISSUES as far as read — for Cowork.
- 22:36:05-22:37:21Z the user reported the picture frozen; the hub's rows show the game running, its picture changing and the TV box drawing 60 frames a second with no loss — the freeze is not visible from the hub. The user then saved from the menu (slot 1, 22:37:26Z) and went back in at 22:37:49Z; the game was back.
