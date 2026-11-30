# ONE BUILD §4 — the onn's confirmation, pre-registered (hashed before the install)

C = `7e244f82359c2c4874361e77f10c3421a4191cc7545a54d65474643e358ac603` (`PrivyHub/app/build/one_build_60cfd801/app-debug.apk`), H = `60cfd801`, versionCode 357. §4 of `handoffs/ONE_BUILD_TASK.md` (committed in 60cfd801) as written:

## 4. The onn's confirmation (pre-registered: hash §4 as written, before the install)
Valid only with C read back on the onn and every `debug.privyhub.*` property empty at the start and the close.
- **O1** `adb install -r` C; read back C.
- **O2** the user plays a normal game at home, 10 minutes or more, with their pads; the pause menu once; SAVE; LOAD; end
  (hand step 5). The user's line: everything as before (picture, sound, pads, SAVE, LOAD).
- **O3** that session's report: `app_version` H, `device_class` "tv", `screen` "tv", `debug_properties` {}; no
  `handheld` block. Read with `tools/session_review.py ingest --table <a copy of the table>` (the live table untouched).
- **O4** that session's late frames a minute at or under 13.79 (the onn's home play p90, B237), and no pause the user
  did not cause.
- All four met → **C CONFIRMED**: the pin moves in the three places, tests green (`e1_suite --self-test`,
  `test_c3_l4_nft_night`, `test_e1_remote`), CURRENT.md's APK line says C. Else §0's way back for the onn.

