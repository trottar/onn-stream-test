---
memory_schema: 1
as_of: 2026-11-30
status: EVIDENCE — queue CA (B244, B245), session B, software only. Read line 06:55:05Z, limit 07:40:05Z. Nothing adopted; nothing committed; nothing installed; no APK built; no unit restarted; no adb.
---

# B244 the loss guard's default by device class; B245 session A's sitting, written (2026-11-30)

1. **B244, done in shared code.** With `debug.privyhub.loss_guard` not set:
   - **the onn ("tv") gets no guard at all**, which is how its builds since 10-29 have run;
   - **the tablet ("handheld") keeps B27's guard**, as today; so does a device whose class is not known.
2. **The property, when set, decides on either device exactly as before:** `0` off, `count` count only, anything else on.
3. **"As the pinned build", for B29, means: no guard object, so none of B29 runs.** No hold, no hold clock (`tick`), no keyframe requests, and the stall monitor gets `holdingAgeMs` -1, as before B29. B29's own proof: with no guard, the monitor is the old one byte for byte. Nothing in B29 needed a change; it all sits behind `lossGuard?.`.
4. **The report says why** (`loss_guard_why`: "default: tv", "default: handheld", "default: class not known" or "property"). With no guard, `loss_guard_mode` is now "off"; before, there was no key.
5. **The handheld behaves byte for byte as today:** for every property value tried (not set, empty, 0, 1, count, junk), the mode equals today's `LossGuardFlag.parse`. Its report gains only `loss_guard_why`.
6. **What the guard's absence costs on the onn, recorded as a choice** (TRIP-PREP §3): "a frame decoded from a lost reference shows as a brief smear, not a freeze".
   - At the onn's usual loss at home (median 13.9 unrecovered FEC groups per 10 min, B240), that is about one smear every 40 s.
   - Each lasts until the next keyframe: at most 15 frames (250 ms). In C's session the guard held 11 frames per episode on average.
   - With no guard there are no keyframe requests; recovery waits for the regular keyframe.
   - The choice: a short smear instead of a freeze of up to 424 ms.
7. **Tests:**
   - `B244GuardDefaultTest` (5), OK in three runs: tv not set is off and equals the pinned build's (B10's) absent; handheld equals today's parse for every value; the property decides on every class; off the device the read is "not set"; every use of the guard is null-safe.
   - Every JVM suite once: 412 tests in 60 suites, OK.
   - No hub or tool file changed, so no Python suite covers a change.
8. **B245:** `handoffs/ONN_GUARD_AND_ONE_BUILD_TASK.md`, one page, not run. It covers:
   - the way back first (never an uninstall);
   - D built from the commit, its hash first, the order drawn and hashed before any install;
   - the hub's `PRIVYHUB_SHOWN_PACE=1` and `PRIVYHUB_PRESS_TIMING=1` for the sitting, with one restart.
9. **The sitting:** parts A (D, the guard off by its tv default), B (D with the guard on) and P (the pinned build), the rule written before the data.
   - If the guard is the cause and A was smooth: O1-O4 on D in the same sitting, part A's minutes counting. All met → D CONFIRMED and the pin moves.
   - Then the onn's first press-to-shown figures. After: the properties cleared, the switches off unless kept.
10. **What this changes for you:** nothing until D is built and installed. Then both devices can run one build, with the guard as a per-device setting.

## The choice, by class and property (`LossGuardFlag.choose`, `LossGuard.kt`)

| `debug.privyhub.loss_guard` | "tv" (the onn) | "handheld" (the tablet) | class not known |
|---|---|---|---|
| not set (absent, empty, blank) | **off** (no object), "default: tv" | on (guard), "default: handheld" — today | on, "default: class not known" — today |
| `0` | off, "property" | off, "property" | off, "property" |
| `1` (or any other value) | on, "property" | on, "property" | on, "property" |
| `count` | count only, "property" | count only, "property" | count only, "property" |

- **Where:**
  - `LossGuard.kt`: `LossGuardFlag.Choice`, `choose`, `chooseFromSystem`; `parse` and `fromSystem` unchanged.
  - `NativeStreamActivity.kt`: `lossGuardChoice` from the device class (B238's `identityDeviceClass`); `lossGuard` made only from it; the report's `loss_guard_why`, and `loss_guard_mode` "off" when there is no guard.
- **Both screens:** the class is the device's, not the screen's, so the tablet on the TV screen keeps the guard.
- **Hub tools:** no hub tool reads `loss_guard_mode`, so the new "off" changes no hub reading.

**B29 with no guard:** every B29 path runs only through the guard object:
- `controllerSender?.keyframeTick` is set only from `lossGuard?.let`;
- `receiver?.lossGuard = null`, so the receiver holds nothing and requests nothing;
- `holdingAgeMs = lossGuard?.holdingAgeMs() ?: -1L`, the old stall monitor.

So "off on the onn" is the pinned build's behaviour without removing any code.

## Files

- **Changed:** `PrivyHub/app/src/main/java/streaming/LossGuard.kt`, `NativeStreamActivity.kt`.
- **New:** `PrivyHub/app/src/test/java/streaming/B244GuardDefaultTest.kt`, `handoffs/ONN_GUARD_AND_ONE_BUILD_TASK.md`, this record.
- `KNOWN_ISSUES.md`: one insertion. Nothing outside git.
