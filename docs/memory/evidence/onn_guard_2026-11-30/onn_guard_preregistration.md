# ONN GUARD — pre-registration (hashed before any install)

D = `e74c1ade70d03545d780fac1f2b032a231a14baadc5cc5aee247eb4054758f0b` (`PrivyHub/app/build/one_build_2cf187c6/app-debug.apk`), H = `2cf187c6`, versionCode 360. The pinned build P = `ca53df0d…`.

**The drawn order** (`python3 -c "import random; print(random.sample('ABP', 3))"`, 07:30:20Z): **['A', 'B', 'P']** — part 1 of 3 = A, part 2 = B, part 3 = P. Not told to the user until the record is written.

§3 and §4 of `handoffs/ONN_GUARD_AND_ONE_BUILD_TASK.md` (committed in 2cf187c6) as written:

## 3. Three parts of 5 minutes (the onn, home, one pad, the same PS2 save the user picks), in the drawn order
- **A:** D as built (`adb install -r` D, read back D). Properties: `debug.privyhub.shown_pace=1`,
  `debug.privyhub.press_timing=1`; `debug.privyhub.loss_guard` **not set**. The report must say `loss_guard_mode` "off",
  `loss_guard_why` "default: tv".
- **B:** D with `debug.privyhub.loss_guard=1` (and the two above). The report must say "guard", "property".
- **P:** the pinned `ca53df0d…` (`install -r -d`, read back); every property empty (it has no shown_pace / press timing).
- Each part, recorded: the user's one line; the guard's counts (`loss_guard_episodes`, `_frames_held`, `_max_hold_ms`);
  `shown_pace` (refreshes missed a minute, the share over 50 ms); `small_frames` a minute; B240's counts
  (`b240_2026-11-30/b240_compare.py` on a copy of the table).
- **The rule (before the data):** **the guard is the cause** if part B, and only part B, has the user's "frame drops",
  guard holds, and refreshes missed a minute over twice part A's. **Not the guard** if A and B read alike to the eye
  and in the counts → stop after the three parts, `ca53df0d…` back on, say so. Anything between → not settled; the
  pinned build back on; say what each part showed.

## 4. Only if the guard is the cause and the user's line for part A is "smooth": the onn's confirmation on D
- D back on (`install -r`, read back), guard property cleared, shown_pace and press timing still on.
- ONE_BUILD_TASK's **O1-O4**: O1 D read back; O2 part A's five minutes count toward the ten, plus five more of normal
  play with the pause menu once, SAVE and LOAD, the user's line "same as before"; O3 the report's `app_version` H,
  `device_class` "tv", `screen` "tv"; O4 late frames a minute at or under 13.79, no pause the user did not cause.
  Valid only with D read back and every property but the two measuring ones empty.
- **All met → D CONFIRMED on the onn:** the pin moves in its three places, tests green (`e1_suite --self-test`,
  `test_c3_l4_nft_night`, `test_e1_remote`); the tablet takes D by file at the user's next convenience (said, not done
  here). **Not met → `ca53df0d…` back on.**

