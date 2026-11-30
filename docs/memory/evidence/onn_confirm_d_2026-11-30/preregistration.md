# ONN CONFIRM D — pre-registration (hashed before the install)

D = `e74c1ade70d03545d780fac1f2b032a231a14baadc5cc5aee247eb4054758f0b` (`PrivyHub/app/build/one_build_2cf187c6/app-debug.apk`,
the ONN_GUARD sitting's build; hash read again, not rebuilt), versionName `2cf187c6`, versionCode 360. The way back: the
pinned `ca53df0dac787607af749492393b5f343e3df775cd4581d44342a1a81ecd590d`
(`PrivyHub/app/build/one_build_previous/onn_ca53df0d_app-debug.apk`, hash read again), `adb install -r -d`, never an
uninstall. The pin moves only on a pass.

- **O1** D installed (`adb install -r`) and read back.
- **O2** the user plays a normal game at home for 10 minutes or more with their pads, the pause menu once, SAVE, LOAD,
  then ends; their line is "same as before" or "better" (met) — "worse" or frame drops is not met.
- **O3** that session's report: `app_version` 2cf187c6, `device_class` tv, `screen` tv, `loss_guard_mode` off with
  `loss_guard_why` "default: tv", and `debug_properties` only the two measuring ones.
- **O4** late frames a minute at or under 13.79, and no pause the user did not cause.
- **Valid** only with D read back and every `debug.privyhub.*` property empty but `shown_pace` and `press_timing`,
  set to 1 for this session.
- All four met and valid → **D CONFIRMED on the onn**: the pin moves in its three places (`tools/e1_suite.py`
  `EXPECT_APK`, `tools/c3_l4_nft_night.py` `ADOPTED_APK_SHA256` and its test); `e1_suite --self-test`,
  `test_c3_l4_nft_night`, `test_e1_remote`; CURRENT.md's installed-where table; `shown_pace` and `press_timing` left
  set on the onn. Not met or not valid → the pinned build back on, read back, the properties cleared.
- Recorded whatever the verdict: press_to_shown p50 / p95 and the per-stage medians; shown_pace (refreshes missed a
  minute, the share over 50 ms, the longest gap); late frames; loss; the guard's mode.
