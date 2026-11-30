# ONN FRAME PACE — pre-registration (2026-11-30, session A, written 20:59Z before any install)

- Build E: `PrivyHub/app/build/one_build_ab5d6aea/app-debug.apk`, versionName ab5d6aea, versionCode 367,
  sha256 `990770b10af6d6a9bdf7261a20d3a92ec35a69b17966ebe006716284281e6172`. Built from the committed tree at HEAD
  `ab5d6aea` (`git status --porcelain` empty before and after the build).
- The way back: D `e74c1ade70d03545d780fac1f2b032a231a14baadc5cc5aee247eb4054758f0b`
  (`PrivyHub/app/build/one_build_2cf187c6/app-debug.apk`), `adb install -r -d`, never an uninstall.

## The three parts and their drawn order
- The parts: `debug.privyhub.frame_pace` off (`""`, today's release path), `1` (one refresh held), `2` (two held).
- Drawn with `python3 -c "import random; print(random.sample(['off','1','2'], 3))"`: **['2', 'off', '1']**.
- Part 1 = `2`; part 2 = off; part 3 = `1`. Not told to the user until §4 is read.
- Each part: the onn at home, one pad, the same PrivyHub save (hand step 2), about 5 minutes. A part under 4 minutes is
  recorded as short and said in the verdict; not replayed.
- Recorded per part: the user's line (verbatim, minus swear words); `python3 tools/frame_pace_read.py` on its report
  (shown pace; the panel counts with the trust line; `frame_pace` dropped a minute and added delay; press to shown;
  `rx_to_shown`); late frames a minute from the session review (a table copy); the report's `debug_properties`.

## The rule (as the task's §4, before the data)
- **Long gaps** = `panel.shown_twice_per_min`, usable only if the trust line begins "panel" in all three parts.
  Otherwise: **not settled by counts**; the user's lines recorded; said so.
- **Pacing helps** if the two paced parts, and only they, each have fewer than half the unpaced part's long gaps
  **and** the user's line says smooth for each paced part where the unpaced part's says frame drops.
- **Not shown** if the user's three lines do not differ. Anything else: **not settled**; say what each part showed.
- **The cost beside it, in ms:** each paced part's `rx_to_shown` p50 and press to shown p50 / p95 minus the unpaced
  part's; `frame_pace.added_delay_p50_ms`; `release_to_panel` p50 by part.
- A user line unclear about smooth or frame drops: recorded verbatim, asked once which it is closer to.

## The choice (hand step 6, after §4 is read and the three named)
- "As before" → D back on, `frame_pace` cleared, the pin unchanged.
- "The smoother one" → E stays, `frame_pace` 1; "the smoothest one" → E stays, `frame_pace` 2; the pin moves to E in its
  three places; `e1_suite --self-test`, `test_c3_l4_nft_night`, `test_e1_remote`. A reboot of the onn clears the property.
