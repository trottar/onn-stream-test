# SESSION B — done, 2026-12-02 CL (QUEUE_2026-12-02CL: B291-B296; read line 22:34:55Z, limit 01:34:55Z)

**Finished:** 23:15Z, inside the limit, outside 03:45-05:30Z. All six items done, in order (B296's fix written last).
**The proof PASSED** (B293, in the emulator): record `evidence/B291_OVERLAY_ON_ANDROID_2026-12-02.md`.

**Checked first:** only `privyhub-companion`, `privyhub-diag` and the session-review timer; **twenty-two**
`PRIVYHUB_*` lines; `git status --short` clean but for the prompt files, HEAD `36a9b297`; no game running.

**Rules kept:**
- No config, flag or unit of the live hub changed; no unit restarted; no title or stream; no sudo, no nft; the Opal
  untouched. **No adb to the onn or the tablet**: the emulator's serial only (`emulator-5580`), on its own adb
  server (port 5039, mDNS off), named in every command. Nothing installed on the onn or the tablet; no device APK
  built (the test APK is x86_64 only, installed only in the emulator).
- **The emulator** ran only while no game was running (read before each start), headless; **off at 23:11:46Z**, its
  adb server stopped; the test properties cleared before it went off.
- **Installed (the user's go, "Proceed"):** the emulator and one Android 14 system image, by `sdkmanager`, into
  `~/privyhub_toolchains/`, no root, no licence asked. Nothing else installed.
- **Network:** `dl.google.com` (the SDK lists, the two archives, the weekly check's live read once), the Go module
  proxy (the x/tools alignment checker's module, B292); the emulator reached the overlay's sign-in server (each open
  asked for a sign-in; nothing approved, no device added).
- **Redact check:** OK on every new record, task, script and test and on the added lines of KNOWN_ISSUES and the
  status files; the Go and Kotlin sources hold only loopback and made-up test addresses (as in CK). No address,
  device serial, link, key or picture of a code kept (the screen read from its structure in memory).
- **Goes live without a commit:** the weekly check's next run reads two more rows (`tools/update_check.py`, one
  more fetch of the system-image list). Nothing else the hub runs changed.
- **Nothing deleted by hand.** Left under `~/privyhub_toolchains/tmp/`: build and test logs, the test APK, the
  copies of the earlier libraries, the screen reader and check scripts, the prefs file used in the emulator. The
  AVD keeps the test app and its unapproved node key. `app/build/` was cleaned by Gradle twice for honest sizes.

## Items
- **B291:** emulator 37.3.10, image `android-34;default;x86_64` rev 4 (plain, userdebug, SELinux Enforcing); KVM
  usable; boots 10-23 s; `overlay/emu.sh`; TOOLCHAIN.md; two weekly rows (test `b291_emulator_check`, 5, three runs).
- **B292:** the five things upstream does, listed and done (`privyoverlay/platform*.go`, the app's interface list and
  default route); its notice; never silent (TV line, `PrivyHubOverlay` log, `overlay_fail`); value `2`; 32-bit ARM
  checked without a device. Go 15 tests three runs and `-race`; JVM 21 three runs. Library `77af13ef…`.
- **B293:** passed on three builds; the final one `031089a1…`; found and fixed the empty sign-in box
  (`control_unreachable` / `no_sign_in_code`) and `emu.sh`'s abrupt stop.
- **B294:** `-Pprivyhub.abi=…`; the onn's APK ≈ 18.9 MB; test `b294_abi_choice` (5, three runs).
- **B295:** `handoffs/ONN_OVERLAY_IN_APP_TASK.md` rewritten; the B290 text below the line.
- **B296:** `identity/HubHostField.kt`; test `B296HubHostFieldTest` (4, three runs).
- **Old suites once:** the whole JVM suite (470, 0 failures); `b283_update_check`, `b286_build_tools`.

## Not done
- No run on 32-bit ARM: the emulator cannot run the onn's ABI; the sitting is its first run.
- The sign-in itself (the user's) and anything after it: the forwarders and a stream over the in-app node on Android.
- B296 not reproduced on the onn's own keyboard.
- The tablet's ABI not read.
