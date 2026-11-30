---
memory_schema: 1
as_of: 2026-11-30
status: EVIDENCE — session A, 18:31-18:33Z, on the hub only; nothing asked of the user, no game played. D `e74c1ade…` ADOPTED ON THE ONN ON THE USER'S WORD (their running of this prompt), not a pre-registered pass. The pin moved to D in its three places; three suites OK. Nothing else adopted; nothing committed.
---

# The one build D on the onn, adopted on the user's word (2026-11-30)

1. **Before:** the onn ran `ca53df0dac787607af749492393b5f343e3df775cd4581d44342a1a81ecd590d` (HOME-12V, CONFIRMED; versionName 1.0, versionCode 1).
2. **Now:** the onn runs **D `e74c1ade70d03545d780fac1f2b032a231a14baadc5cc5aee247eb4054758f0b`** (versionName 2cf187c6, versionCode 360), from `PrivyHub/app/build/one_build_2cf187c6/app-debug.apk` (hash read again, not rebuilt).
3. **How:** `adb install -r` D, "Success", 18:31Z; read back on the device: one path, `sha256sum` of it `e74c1ade…`, `dumpsys package` versionName 2cf187c6, versionCode 360.
4. **Why on the user's word:** ONN_CONFIRM_D met O1, O3 and O4; O2 failed only on length (7 min 35 s of the 10; the user: "about the same"). In ONN_GUARD, blind, D read "Smooth" twice and the pinned build "Frame drops". The user ran this prompt, which is their word to put the onn on D. **Not a pre-registered pass.**
5. **Properties set:** `debug.privyhub.shown_pace=1` and `debug.privyhub.press_timing=1` (they measure only); the other 20 `debug.privyhub.*` read back empty. **A reboot of the onn clears both** (setprop values do not survive a restart): set them again after one, or the measures go quiet.
6. **The pin, in its three places:** `tools/e1_suite.py` `EXPECT_APK`, `tools/c3_l4_nft_night.py` `ADOPTED_APK_SHA256`, and `tools/test_c3_l4_nft_night.py` (the test's expected hash) now say D. A comment line above each of the two constants names this record.
7. **Tests, once:** `e1_suite.py --self-test` E1_SUITE_SELF_TEST_OK; `test_c3_l4_nft_night` 33 OK; `test_e1_remote` 21 OK.
8. **The display, as Android reports it (`dumpsys display`):** active mode 1920 x 1080 at **59.9402 Hz** (the default mode too). Supported: 720x480 at 60.0 and 59.94006; 1280x720 at 60.0 and 59.9402; 1920x1080 at 60.0 and 59.9402.
9. **The tablet:** unchanged on C `7e244f82…` (60cfd801 / 357). It can take D by file from `PrivyHub/app/build/one_build_2cf187c6/` (through the tablet chat) whenever convenient; the user was not asked.
10. **The way back, one line:** `adb install -r -d PrivyHub/app/build/one_build_previous/onn_ca53df0d_app-debug.apk` (hash `ca53df0d…`, read again 18:31Z), never an uninstall; then the pin's three places back to `ca53df0d…`.

## Checked first (18:31Z)
- Outside 03:45-05:30Z; `git status --short` empty; ONN_CONFIRM_D's record committed (3c924757); no game, no stream;
  only privyhub-companion, privyhub-diag and the session-review timer active; 21 companion lines.

## Files changed
`tools/e1_suite.py`, `tools/c3_l4_nft_night.py`, `tools/test_c3_l4_nft_night.py` (the pin and two comment lines);
`docs/memory/CURRENT.md` (the APK lines and the installed-where table, the tablet's note); `docs/KNOWN_ISSUES.md` (one
insertion); this record. On the onn: D installed, two properties set. No hub config, flag or unit changed.
