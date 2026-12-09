# SESSION B — done, 2026-12-09 DQ (QUEUE_2026-12-09DQ: B439-B447, the look)

**Read line:** 01:23:02Z (12-09). **Closed about 01:38Z**, well inside the 150 minutes. All marks were met:
- reading done by about 01:27Z, under the 20 minutes;
- B439-B442, B443-B444 and B445-B446 were all built before the minute-60 mark;
- B447's tests were run with the items and finished last.

The closed time, 16:30-16:45Z, was not near.

**Record:** `evidence/B439_THE_LOOK_2026-12-09.md`. It holds:
- the ten lines;
- per item: what is built, behind what, what is not shown;
- every screen and box: restyled, or left as it was and why;
- the main (cyan) action chosen;
- the files by name;
- what the device builds must contain;
- how the look is turned off;
- what to look at first on each device;
- the tests and the redact check.

## The ten lines (short)

1. **B439** (the build's): the icon, the TV banner (320 x 180, named by the manifest) and Inter's licence.
2. Everything else sits behind `debug.privyhub.look`, on unless `0`. With `0` it draws as before.
3. **B440:** dark always, the rules' palette, no lilac; outline buttons; one cyan main action (the row menu's Switch here, the launch box's Start Fresh).
4. **B441:** Inter on every text of the menu, the boxes, Diagnostics and the licences.
5. **B442:** the wordmark where the plain "PrivyHub" was; deeper screens keep their name (the small mark before it on the handhelds).
6. **B443:** the TV's highlight is a cyan outline, a lighter surface and a 1.04 growth, everything inside the 48 / 27 dp margins.
7. **B444:** the row says GAME or MOVIE. The row's menu is a TV box or a handheld sheet, with the same buttons in the same order. The other boxes are restyled by the theme. The card is rounded.
8. **B445 / B446:** rounded cards; the between-screen's small mark.
9. **Tests:** JVM 20 new, three forced runs 20/20; the whole suite 898/0.
10. **Not shown:** nothing was seen on a device.

## The checks

**At the start (01:23:02Z):**
- HEAD `c3e5324f` ("The look's files…");
- `git status --short` was empty.

**The companion, at the start and at 01:37Z:**
- 37 `PRIVYHUB_` lines;
- the same process since 00:12:14Z, 0 restarts, one companion;
- no drop-in newer than queue DP's file.

The session-review timer, the self-heal timer and `link-watch.service` were running as expected and were left alone.

**Not done:**
- no hub file changed;
- no config, flag or drop-in of the live hub changed;
- no unit restarted, installed or enabled;
- no adb, no device APK, nothing installed on a device, the emulator not started;
- nothing downloaded;
- no sudo, no nft; the Opal untouched;
- no pairing made or removed; no second companion;
- nothing reverted, stashed, reset, checked out or committed;
- the other chat's app work since `ac6df7cd` left as it is.

**Left outside the tree:** `~/b439_runs/tmp` (the Gradle runs' temporary folder, 8 KB).

## What is not done, item by item

- **B439:** the licences button shows only in a build carrying the overlay library; without it the licence ships as the asset alone.
- **B440:** none in code; the colours on the devices are not seen.
- **B441:**
  - the stream screen's prompts and notices and the handheld game screen keep the system face (the playing screen's rule);
  - the walk's cost on the TV box is not measured.
- **B442:** none.
- **B443:** the focus as drawn, after every arrow press, is not shown (the platform's; the look adds no focus moves).
- **B444:** the menu's title stays one line (the thing's own name is not on the row without a new call).
- **B445:**
  - no kind line under a tile's name;
  - no spacing in place of lines between groups;
  - the TV stays at 3 tiles a row (today's grid).
- **B446:** no progress line (no progress is known there).
- **B447:** section 6.5 is shown only on a device.
