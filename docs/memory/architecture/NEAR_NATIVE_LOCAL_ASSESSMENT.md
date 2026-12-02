---
memory_schema: 1
as_of: 2026-12-01
status: ASSESSMENT — written by session B (queue CG, B274) for the user to read and change. NOTHING IN IT IS ADOPTED. It answers handoffs/NEAR_NATIVE_HANDOFF_2026-11-30.md §14 in its order A-G; the evidence is evidence/B270_NEAR_NATIVE_REVIEW_2026-12-01.md
---

# Near-native at home — the refined assessment (not adopted)

**The standard, in the user's words:** "It shouldn't be noticeable that it's streaming when at home."

## A. The verified state (2026-12-01, 01:43Z)

- **The hub:** HP EliteDesk, Ryzen 5 PRO 4650G, wired to the Opal.
  - Running: `privyhub-companion`, `privyhub-diag` and the review timer.
  - **22 lines:** 21 adopted, plus row 22 `PRIVYHUB_HOME_TRIAL=fec`, a test in progress since 01:11:58Z. Each direct-path tv stream draws today's 8+1 or 8+2 (`HOME_TRIAL_ON_2026-12-01.md`).
  - Measuring on: shown pace (with B262's send rows since 00:41Z) and press timing.
- **The profile:** H.264 VA-API 1280x720 at 60, GOP 15, no B-frames, `async_depth` 2, cap 90 KB, XOR 8+1, packets of 1200 B, no sender pacing, no DSCP.
  - The direct path starts at 7000 and only steps down. Opus 10 ms, sent twice.
  - The capture is x11grab on a 60-a-second timer, with the scale done on the CPU.
- **The onn:** F `b35e7179…` (248b88a4 / 372), no property set. Pacing is one refresh by default on a tv; shown pace and press timing are on by default. Decoder `c2.realtek.video.avc.decoder`; panel 1920x1080 at 59.94.
- **The tablet:** C `7e244f82…` (`CURRENT.md`).
- **The link:** 5 GHz channel 36, −65 to −71 dBm, receive p50 117 Mbps, dips to 29-58.
- **The latest runtime evidence:** F's two 7-min parts (`ONN_BUILD_F_2026-12-01.md`): both smooth by the user. Per part:
  - **the clumps on the air:** the hub's send gaps over 25 ms 0; arrivals over 50 ms 2.6-2.7 %; shown the same;
  - lost after FEC 3.3 / 3.5 a minute;
  - press to shown p50 / p95 83 / 120 and 86 / 125 ms.

## B. The review (B270's table, short)

- **Supported:** the hub is on time (now per frame), presentation ≠ decoding, pacing confounded by loss, 59.94 small, the guard's trade-off, the history.
- **Superseded:**
  - the line count and the APK;
  - the 68-ms press (it was before pacing; today 83-96);
  - "the restart changed something": the link did; the burst ended before the back-out (B271);
  - the step order.
- **Already built:** A (B262: read, air), B (`send_on_event`), C (`ENC_ASYNC_DEPTH=1`), H (FramePace, the default on a tv), §12 (the table, the catch-up, the trial).
- **Needs a qualifier:**
  - the tablet "does better" mostly on another network;
  - the emulator's speed is partly on disk (Dolphin);
  - uplink = downlink by construction;
  - FEC cannot mend bursts;
  - the LNEG numbers.
- **Not done:** D (the matched test), the direct-play reference (B273 written).
- **The handoff omits:**
  - the slow link on channel 36 and the loss at a stream's start;
  - the 16.7-s beat at the capture;
  - that the packets are unmarked for the Wi-Fi's queues;
  - that the hub cannot force a keyframe.

## C. The upstream synthesis (B272, short)

- **Already like Moonlight and Sunshine:** the decoder keys that apply to the onn (no Realtek key exists upstream), a vsync-released pacer with a small queue, a pad sent on change (behind `send_on_event`), a timer-paced Linux capture (theirs beats too).
- **Theirs and not ours, each touching our record:**
  1. **DSCP 40 / 48 on video / audio, on by default.** This is the one practice aimed at the air, where our clumps are. A hub flag; cheap.
  2. **A keyframe on request with an endless GOP.** Sunshine does it in-process on VA-API; our encoder is an ffmpeg process and cannot. High cost.
  3. **Per-frame Reed-Solomon at 20 %, at least 2 parity.** It mends scattered gaps better than XOR 8+1, never a burst. Medium cost.
  4. **A display mode at the stream's rate** (60.00 over 59.94). An app property.
  5. **Both Wi-Fi locks held together.** Ours tested one: not shown.

## D. The hypotheses

| # | hypothesis | for | against | the one diagnostic | cost | risk |
|---|---|---|---|---|---|---|
| H1 | the clumps (2.7 % of frames 45-80 ms late) are the Wi-Fi's delivery: airtime and the AP's queue | F: the hub sends evenly, the arrivals clump, shown = arrivals; the evening rise (B257) | n 2, one evening, one channel; "air" in B262 also holds the onn's driver and socket | DSCP marking off / on, drawn, read by the arrivals over 50 ms (as F) | a hub flag + a sitting | low: unmarked today; at worst the AP ignores it |
| H1, run (2026-12-02, B282) | the diagnostic run once: **not shown, and the marked part the worse one** | — | arrivals over 50 ms 3.62 % marked against 3.48 %; loss after FEC 31.7 against 6.6 a minute; press to shown p95 238 against 125 ms (n 1, the marked part first, a weaker evening at −70 dBm) | likely, not shown: the video queue's 3.0-ms send-time limit carries ~11 KB a turn at 29 Mbps, under one average frame (~14.6 KB) | `PRIVYHUB_DSCP=1` stays built and absent; not retried unless the radio's settings change | the radio's settings are the user's hand (`evidence/B280_OPAL_RADIO_2026-12-02.md`) |
| H2 | the heavy-loss sessions are slow-link bursts (≤ 58 Mbps, −68 to −71 dBm) | B257 (170 against 18-27 a minute); B271 | none in the record | the Opal and the onn placed closer or on another channel, read over a week of ordinary play | the user's hand | the household's other devices |
| H3 | PS2 / GameCube show a short judder about every 17 s (59.94 grabbed at 60) | B271: the beat at 16.6-17.2 s in every clean evening stream, ~15 extra repeats a minute | small (0.4 % of frames); no user line names a 17-s rhythm (one says "every 20-30 s") | the capture and encoder at 60000/1001 for 59.94 sources, behind a flag; the fold's peak gone, the user's line | low-medium | the ladder's fps rule (59.94 passes); RetroArch untouched |
| H4 | the press's two waits shrink 5-15 ms with the built switches | B249's decomposition | `send_on_event` saves only the loop (~4 ms); `async_depth` unmeasured | `handoffs/ONN_PRESS_DELAY_TASK.md` | a sitting | low |
| H5 | a bad state that a back-out clears | — | B271: the link explains 21:36Z; the rung reset went the other way | the app's socket drops per heartbeat | an app field | none |
| H6 | the onn's Realtek decoder limits smoothness | — | long gaps end with an idle decoder (B259); shown = arrivals (F) | `FEATURE_LowLatency` read once over adb | one read | none |
| H7 | stronger FEC helps at home | gaps of 3.5-7 packets | bursts carry 76 % of loss | the home trial (running) | none more | none |

## E. The targets

**What the record can defend now** (today's clean parts; keep as lines not to lose):
- the hub's send gaps over 25 ms: 0 a session;
- lost after FEC on a clean link ≤ 5 a minute (today 1.0-4.1);
- unrecoverable groups ≤ 1 a minute (0.5-0.9);
- the user's line "smooth" on a ≥ 7-min part (both F parts).

**What waits:**

| the handoff's number | today | waits for |
|---|---|---|
| send wait ≤ 10 / 5 ms | 14-16 ms p50 (dispatch + loop) | the press-delay sitting |
| capture to forward ≤ 15 / 10 ms | 21-23 ms | the press-delay sitting; the GPU scale (a bench) |
| press to shown p50 ≤ 50 / 35 ms, p95 ≤ 80 / 60 ms | 83-96 / 111-131 (pacing adds ~15) | the sitting, then the camera. The stages sum to today's p50 (~85). The built switches and no pacing could reach ~60. **Below that needs the clumps gone.** |
| LAN RTT ≤ 10 / 5 ms | uplink / downlink 4-6 ms each (half the round trip by construction) | nothing: already met by the bound |
| unplanned gaps over 50 ms ≤ 1 / 10 min | shown over 50 ms 2.6-3.5 % of frames (~95-125 a minute) | a definition first: which gaps (the beat's repeats, the onn's 59.94 drop, the clumps) count as "unplanned"; then H1 |
| visible corruption 0 | unrecoverable groups 0.5-0.9 a minute, the guard off on tv | H1 / H7; the camera cannot see it, the user can |
| audible interruptions 0 | `audio_underruns` 30-101 per 10 min in the clean parts (concealed or not: not known) | a check of what an underrun sounds like; the user has never named audio |
| 30 min / 3 h, 4 pads | the longest recent onn part 7.5 min; the 11-26 four-pad lag reports (BV) | ordinary play read by the daily review; a four-pad evening |

**The camera's share:** press to photon, the TV's share and the stream's added share (B273). The target should be the **added** share against part 3 (the same game direct), not an absolute number.

## F. The order

1. **The logs already settle** (done, B270-B271): where the clumps are (air); the hub sends evenly; the back-out was the link; the beat at the capture; GameCube's speed is on disk.
2. **Running by itself:** the home trial (today against 8+2), read by the daily review. Leave it alone until it reads.
3. **The next sitting, built switches only:** the press-delay task. Note it: the trial will draw an arm for each stream; record it beside each part.
4. **To build, each behind a flag, absent = today:**
   - DSCP marking (H1);
   - the 59.94 capture for 59.94 sources (H3);
   - the app's socket-drop field (H5);
   - `session_review.py --emu-speed` (B271; a tool only);
   - the 60.00-Hz mode on a tv (C4).
5. **The user's hand:** the camera task (B273); the Opal's placement or channel (B256's list).
6. **Parked:**
   - a keyframe on request / RFI (needs an in-process encoder);
   - Reed-Solomon (after the trial);
   - the matched onn / tablet test (after the network is matched);
   - four pads, three hours, the remote regression.

**Done when:** an ordinary evening at home ends with the user's word that it was not noticeable; the camera's added share is known and small next to the TV's own; and the table's arrivals, loss and press lines hold, with the D-BASE close-out table still met.

## G. One first action

**Build a hub flag that marks the stream's packets for the Wi-Fi's video and voice queues** (video DSCP 40, audio 48, as Sunshine does by default). Absent = today byte for byte. Then one drawn two-part sitting on the onn:
- marking off / on;
- the home trial off for that sitting;
- read by the arrivals over 50 ms, as F read it.

It is the only upstream practice aimed at where the record now places the clumps. It is reversible with one restart, and it adds no delay. Before the sitting: read, without changing it, whether the Opal maps the marking to its video queue.
