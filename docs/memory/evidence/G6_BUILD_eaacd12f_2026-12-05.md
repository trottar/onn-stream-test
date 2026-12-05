---
memory_schema: 1
as_of: 2026-12-05
status: EVIDENCE — session G6, 2026-12-05 ~09:03-09:05Z (G6-BUILD_ARM64_GENERIC_TASK.md). Built eaacd12f / 423 (the "Switch app proof 14/18" commit) as ONE arm64-v8a APK for the tablet and the phone, library 8e45a2be… = AAR_PIN. Build only: no adb, no install, no device touched, no settings changed, no stream, no restart, no hub change, no drop-in touched, the onn's pin unchanged. Nothing adopted; nothing committed by G6
---

# G6-BUILD — the current main (Switch app proof 14/18) built for the tablet and the phone (2026-12-05)

**SUBJECT:** "Switch app proof 14/18". **PREVIOUS:** e531370c / 418, sha256 9afc631f… (the build now on both devices).

## Preflight

- **The SUBJECT commit:** `eaacd12f` ("Switch app proof 14/18; queue CZ: a switch in flight and a faster switch"), the
  only match.
- **HEAD:** `eaacd12f` (main), which is the SUBJECT commit itself (so it is a descendant of PREVIOUS's e531370c too).
- **The tree:** `git status --porcelain` empty, so the build ran in the main tree (no worktree needed).
- **The library:** `~/privyhub_toolchains/out/privyoverlay.aar` sha256
  `8e45a2be4ff51ee0939652bfb4cae51cb82dd9c9bfa48571771d6e586fb5b1a2` = `PrivyHub/overlay/AAR_PIN` (unchanged);
  `build_aar.sh` not run.
- **Running:** no game; no gradle client (one Gradle daemon and its Kotlin daemon, idle about two hours with no client:
  no CPU time used over 6 s). Three other Claude Code sessions were open and idle (no child processes, no CPU time used
  over 6 s, last transcript entry 08:52Z or earlier).
- **The time:** 09:03Z, outside 03:45–05:30Z.

## How it was built

- `bash ./gradlew --offline --no-daemon :app:assembleDebug -Pprivyhub.overlayAar=$HOME/privyhub_toolchains/out/privyoverlay.aar
  -Pprivyhub.abi=arm64-v8a`, in the committed tree, with TMPDIR on the main disk (a scratch folder, empty afterwards and
  removed): BUILD SUCCESSFUL in 15 s, 38 tasks (12 executed, 26 up-to-date).
- The existing folders under `PrivyHub/app/build/` (`b342`, `cast_sitting_da340162`, `g6_arm64_ac6df7cd`,
  `g6_build_815f433a`, `g6_build_e531370c`, `g6_build_ff6245c3`, `g6_phone1_1a7e7e9f`, `g6_phone2_4253d8da`,
  `one_build_4b78381e`, `one_build_6b7a1d66`, `one_build_8a13a134`, `one_build_ac6df7cd`, `switch_app_proof_8524b1dc`,
  `switch_app_proof_9f687792`, `switch_proof_ca5ac48a`) were left as they were: all their APKs had the same sha256
  before and after. Only Gradle's own `outputs/apk/debug/app-debug.apk` changed, as on every build (it held the same
  bytes as `g6_build_815f433a/`'s copy, bef24446…; it now holds this build).

## The build

| | |
|---|---|
| Path | `PrivyHub/app/build/g6_build_eaacd12f/PrivyHub-eaacd12f-arm64.apk` (git-ignored) |
| sha256 | `751b8e015da63e06940b982c13ef8ea1a087e085897445f91f0df96888ddf4c2` |
| Size | **18,546,271 bytes** |
| versionName / versionCode | `eaacd12f` / `423` (`aapt2 dump badging`; no "+dirty") |
| native-code | `'arm64-v8a'` |
| `lib/` | `lib/arm64-v8a/libgojni.so` 21,981,544 bytes, the only entry |

After the build, `git status --porcelain` was empty again (before this file was written).

Switch here and the Play on / Move to buttons appear only once the hub's switch line is on, which is another session's
run. They were not checked.

## The ABI is inferred, not read

arm64-v8a on both the tablet and the phone: by inference from their decoders and Android versions
(`G6_ARM64_BUILD_2026-12-04.md`, "The ABI"), and confirmed by the earlier G6 arm64-v8a builds (G6-ARM64, PHONE1, PHONE2,
ff6245c3, 815f433a, e531370c) installing and running there. Not read with adb.

## Install and the way back

- Install over the existing app on the tablet and the phone; never uninstall; no settings changed. The install is the
  user's, by file.
- The way back: PREVIOUS `9afc631f…` (e531370c / 418) cannot be reinstalled over a newer one (423) from a file, because
  Android refuses a lower versionCode. The way back is a newer build.

CURRENT.md is not edited.
