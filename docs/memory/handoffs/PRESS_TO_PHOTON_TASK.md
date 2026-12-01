---
memory_schema: 1
as_of: 2026-12-01
status: TASK HANDOFF — session A with the user, the onn at home. Written by session B (queue CG, B273); NOT RUN. A measure, not a gate: from the press to the light on the TV, on a phone's slow-motion video. Read first evidence/B270_NEAR_NATIVE_REVIEW_2026-12-01.md
---

# PRESS TO PHOTON — a phone's slow-motion video of the pad and the screen

**Why:** our press to shown starts when the app reads the pad and stops at the app's surface. It leaves out three things:
- the pad's radio;
- the TV's own processing;
- the game's and the emulator's own delay.

This measures the whole press to light, and the part the stream adds. **A measure, not a gate:** nothing is adopted from it.

**Before anything:** the tree committed, no game running, only `privyhub-companion` and `privyhub-diag` (and the review timer) active. Read the companion's lines; do not assume a count. The home trial may draw an arm for the streamed parts: record its row, do not tell the user. No hub flag, config or unit is changed. The pads stay on the onn throughout.

**What the user needs:** a phone that films slow motion, on a stand or leaning steady. **Ask its frame rate** (for example 240 or 120 a second) and write it down; the file's own rate is read later. One normal game, the same save, a menu in the game where one press moves the cursor at once. Room lights on.

**The shot:** the pad's d-pad (or one button) and the TV's cursor both in the picture, near each other, the pad held still. **20 presses** a part, one every 2-3 s, not in a rhythm, each a clear tap.

**The parts (one video file each, the order as listed):**
1. **Streamed, the TV as it is set today.** Ask the user, in plain words, whether the TV's "game mode" is on, and write the answer down.
2. **Streamed, the TV's game mode changed:** on if it was off. If it was already on, turn it off for this part only and put it back after.
3. **Direct, only if the user can and wants to.** The hub's own picture goes straight to a free input on the TV by a cable the user plugs in. The stream keeps running from the onn, so the pad stays on the onn and its presses reach the hub as today. The TV's input is switched to the hub for the 20 presses, then back.
   - The TV's game mode is as in part 1.
   - Session A asks Cowork first if the hub's display output or the cable is not plain: no hub display setting is changed in this task.
   - If the user cannot, part 3 is "not run" and the rest stands.

**Counting (session A, from the files; the user does not have to):**
- The user puts the files on the hub by whatever way they already move files; session A asks how and does not invent a step. They go into `~/photon_work/`, outside git. Nothing is deleted except by the user.
- Read the file's real frame timing (`ffprobe` the stream's `r_frame_rate` and the frame timestamps: slow motion is often stored at another playback rate). Extract the frames around each press (`ffmpeg`).
- Per press, count from **the first frame the button is fully down** to **the first frame the cursor on screen has changed**. Use the timestamps, not the nominal rate. A press whose start or answer is not visible is marked "unclear" and left out.
- Per part: the presses counted, the median and the middle half (25 %-75 %), in ms. The resolution is one video frame (4.2 ms at 240 a second).
- Beside each streamed part: the app's own press to shown for the same session (press timing is on by default in F), from the session's report.

**What each difference means:**
- **Part 1 against part 2:** the TV's own processing that game mode removes.
- **Part 1 against part 3** (the same TV setting): the share the stream's picture path adds. That is capture, encode, the air, decode, pacing and the onn's output. The pad's way up is in both.
- **Camera against the app, in parts 1 and 2:** what the app's clock cannot see: the pad's radio, the onn's input dispatch, the TV, the panel's light.
- Part 3 is not a console: it still carries the pad's radio to the onn and the uplink (about 5 ms). It is the honest "the same game, not streamed" on this setup.

**The record:** `evidence/PRESS_TO_PHOTON_<date>.md`, ten lines first. Write:
- the phone's stated and measured frame rates;
- the TV's game-mode answer;
- per part: presses counted / unclear, median and middle half, the app's press to shown;
- the three differences;
- the user's own line on each part if they give one.

Then the way back: the TV's settings and input as before, the cable out if the user wants.

The record holds no title, no picture from the videos, no address or device name. One `KNOWN_ISSUES` insertion. Nothing committed.
