# The overlay library's build tools (B286) and the library (B287)

Installed 2026-12-02 by session B on the user's go ("proceed with b installs"). **All in one folder,
`~/privyhub_toolchains/`, outside the repo, no root.** No binary is in git. Nothing outside that folder changed
(the hub's Android SDK at `~/Android/Sdk` was only read: its `sdkmanager`, its `platforms`, its accepted licences).

## What, from where, and its checksum

| tool | version | from (the publisher's own source) | checksum, checked before unpacking |
|---|---|---|---|
| Go toolchain | go1.27.4 (the version `tailscale.com` v1.106.3's `go.mod` asks for: `go 1.27.4`) | `dl.google.com/go/go1.27.4.linux-amd64.tar.gz`, listed on `go.dev/dl` | sha256 `7226736c2339719cda28fbf3a54d71aa63bcefe376e98cef00034268dab24840` = go.dev/dl's published sum (OK) |
| Android NDK | r29, `ndk;29.0.14206865` (stable channel) | the SDK's own `sdkmanager` (cmdline-tools in `~/Android/Sdk`), `--sdk_root=~/privyhub_toolchains/android-sdk`, from `dl.google.com/android/repository` | the repository publishes sha1 only: `87e2bb7e9be5d6a1c6cdf5ec40dd4e0c6d07c30b` (`android-ndk-r29-linux.zip`, 783,549,481 bytes); `sdkmanager` checks it before it unzips |
| gomobile / gobind | `golang.org/x/mobile` v0.0.0-20261202152028-1141fba19917 | `go install` through the Go module proxy, the checksum database on (`GOSUMDB=sum.golang.org`) | module h1 `iHPKNhyhIkhaJq2LJrBUuPNCvtQaOUsz4KS8jHn+2xw=`; binaries built here: gomobile sha256 `c2b52682…7b237`, gobind sha256 `c8ddc581…71686` |
| Android emulator (B291) | **37.3.10**, `emulator` (stable channel; the preview channel's 37.4.2 not taken) | the SDK's own `sdkmanager`, `--sdk_root=~/privyhub_toolchains/android-sdk`, from `dl.google.com/android/repository` | sha1 `5f7314368fc6c05c937f6991bb4106214dc389e7` (`emulator-linux_x64-16970787.zip`, 350,068,887 bytes); `sdkmanager` checks it before it unzips |
| Android 14 system image (B291) | `system-images;android-34;default;x86_64` **revision 4** (the image's own `source.properties` says 2; its `package.xml` and the list say 4) | the same, from `dl.google.com/android/repository/sys-img/android` | sha1 `5f6a249f9bc3b1b4c459b13ce2eb646c9680bed1` (`x86_64-34_r04.zip`, 720,747,116 bytes) |
| the overlay's source | `tailscale.com` **v1.106.3** (tag `v1.106.3`, commit `7e9999a5…`, published 2026-12-01) | the Go module proxy, the checksum database on | module h1 `Ydzx8TPZvA/par1YoVDXDYYvmjb+zHCwDgYcX4Dt0M8=`; go.mod h1 `eVHgu17wdbpt5GNukZWlvV1YKlBt3rn0lguCyab6+t8=` |

- **The NDK's licence:** its package names `android-sdk-license`, already accepted on this hub (`~/Android/Sdk/licenses`,
  linked from the new SDK root, not copied). `sdkmanager` ran with no input and asked nothing. No licence was accepted.
- **The pinned overlay source beside the hub's own overlay:** the hub's node runs the system overlay 1.104.5. The
  library is pinned two releases newer, at the newest stable (1.106.3). The two nodes speak to the same coordination
  server and to each other across versions (the overlay supports mixed client versions). The weekly update check
  flags the pin when the Go vulnerability database lists a fix newer than it.
- **Every other module** the library links (30 in all) came from the same proxy with the checksum database on; their
  sums are in `PrivyHub/overlay/go.sum` (text, in the tree).

- **The emulator and its image (B291):** both name `android-sdk-license`, already accepted here; `sdkmanager` asked
  nothing; no licence accepted. The image is the **plain one** ("default": no store services): Android 14
  `userdebug`, **SELinux Enforcing** (read: `getenforce`), with the platform's own app policy, the one that refused the
  onn's app a netlink route socket (not provoked here: the old library was never built for x86_64);
  `userdebug` also allows `setprop` and `run-as` for the proof. The store images add Google's services, which the
  proof does not need (and the Play ones are locked `user` builds); the plain one enforces as a device does and has
  nothing extra. x86_64 because this hub is x86_64: an ARM image would run translated or not at all.
- **Hardware acceleration: yes.** `/dev/kvm` is usable by this user (an ACL; no group change, no root):
  `emulator -accel-check` says "KVM (version 12) is installed and usable". A cold boot: 10-23 s after adb sees it.
- **The AVD** `privy34` (in `avd/`, made by hand from the image's defaults, no `avdmanager`): x86_64, 2 cores,
  2 GB, 4 GB data, 1280x720, software GPU (`swiftshader_indirect`), always a cold boot (no snapshot).
- **`overlay/emu.sh start | stop | adb … | game-running`:** starts only while no game is running (the companion's
  `/status`), headless (`-no-window -no-audio`), on port 5580; adb on its **own server port** (5039, from
  `env.sh`) with mDNS off, every command `-s emulator-5580` (never a device's serial); `stop` powers it off cleanly
  (`reboot -p`; the kill only after 90 s: an abrupt kill lost a fresh install once).
- `env.sh` gained `ANDROID_SDK_ROOT`, `ANDROID_AVD_HOME`, `ANDROID_EMULATOR_HOME` (all inside this folder) and the
  adb server port. `android-sdk/platform-tools` and `android-sdk/platforms` are links to `~/Android/Sdk`'s (read
  only), so the emulator finds a valid SDK root.

## The library (B287)

`PrivyHub/overlay/` is our own Go module (`privyoverlay`): start, the sign-in link (and its QR code), status (no
address), the loopback forwarders, stop. Built by `overlay/build_aar.sh` with the tag `ts_omit_logtail` (the node's
log upload compiled out) and `-trimpath -ldflags "-s -w -buildid="`, into `~/privyhub_toolchains/out/`:

| file | sha256 | size |
|---|---|---|
| `privyoverlay.aar` (**B329, CS**: the network's changes told to the node, the path held while streaming; three ABIs; built twice, the same hash; the pin in `AAR_PIN`) | `8e45a2be4ff51ee0939652bfb4cae51cb82dd9c9bfa48571771d6e586fb5b1a2` | 25,641,953 bytes (arm64-v8a 21,981,544, armeabi-v7a 21,108,784, x86_64 23,610,056 unpacked) |
| `privyoverlay-sources.jar` (CS) | `001b022ab23f9f5c7f6ec9e1d6b3c2398294fa9110be855b390d30097ad75905` | 8,078 bytes |
| `privyoverlay.aar` (**B297, CM**: adds the node's own overlay address; three ABIs) | `8c173f0e15aac3389a5f5f107e915283c50ad5c319125444837f49b121b9c3f2` | 25,626,482 bytes |
| `privyoverlay-sources.jar` (CM) | `d542e35bc8acee023d6d237414c4c11ab1518a85e27f7951666e538f9668bcc6` | 8,004 bytes |
| `privyoverlay.aar` (B292, three ABIs; superseded by CM's) | `77af13ef72386b85322f66241d71ef9dedac73c242fb4a1f2599722caed0e1a2` | 25,584,403 bytes |
| `privyoverlay-sources.jar` (B292) | `4854c6b133ada18ba2b1ee337708edd0445603ac47e2db28eb9da004addb3802` | 7,847 bytes |

CM's library (built twice: the same hash; the pin in `overlay/AAR_PIN`): **armeabi-v7a** 21,094,736 bytes,
**arm64-v8a** 21,964,872, **x86_64** 23,593,768 (each about 1.6 KB more than B292's).

B292's library (built twice: the same hash) carries **armeabi-v7a** (the onn's only ABI) 21,093,216 bytes,
**arm64-v8a** 21,963,240 and **x86_64** (the emulator's, for its test build only) 23,592,104. The app's build keeps
one per APK (below). B287's first library (`f284d215…`, two ABIs, no Android platform code) is superseded.

B287's first library, by ABI (the `.so` inside the `.aar`, unpacked / packed): **arm64-v8a** 21,942,408 / 8,215,742 bytes;
**armeabi-v7a** 21,074,152 / 8,540,764 bytes. Both ABIs are built: the onn's ABI list was not read (the one allowed
read found the onn away from its last address; not retried), and the tablet's is not in the record. Java package
`hub.privy.privyoverlay` (`Privyoverlay.newNode()`, `Node`). The pin the app's build checks: `overlay/AAR_PIN`.

- **The app's build takes it only when told:** `-Pprivyhub.overlayAar=<path>`; the build stops unless its sha256
  equals `AAR_PIN`. Without it the APK is today's (no library).
- **One ABI per APK (B294):** a build given the library must name one: `-Pprivyhub.abi=armeabi-v7a` (the onn),
  `arm64-v8a`, or `x86_64` (the emulator's test build only); the library is then stored compressed in the APK
  (`useLegacyPackaging`). `./gradlew :app:privyhubBuildChoice …` prints the choice without building.
  Sizes: x86_64 **19,184,920 bytes** (built, a clean build); armeabi-v7a **≈ 18,860,000** and arm64-v8a
  **≈ 18,444,000** (not built: no device APK here; the APK without its library plus each library deflated at the
  level the build used, which reproduced x86_64's packed size to the byte). F: 9,848,920; the sitting's build: 52,928,464.
- **Its notices:** `overlay/gather_notices.py` wrote `app/src/main/assets/open_source_notices.txt` (30 modules and
  the Go runtime, each one's LICENSE / NOTICE / PATENTS as published).

## Use

```
. ~/privyhub_toolchains/env.sh                 # GOROOT, GOPATH, GOTOOLCHAIN=local, ANDROID_NDK_HOME, TMPDIR
cd PrivyHub/overlay && go test -tags ts_omit_logtail ./privyoverlay/
PrivyHub/overlay/build_aar.sh                  # prints the sha256; copy it into AAR_PIN when it changes
```

## Disk used (2026-12-02, after B291)

12 GB in all now: the emulator 853 MB, the system image 1.7 GB, the AVD 544 MB (its data grows with use), the
Go build cache 4.9 GB (grew with the three-ABI builds; `go clean -cache` empties it), the rest as below.

### At B286

6.1 GB in all: the NDK 2.4 GB (`android-sdk/`), the Go build cache 2.6 GB (`gocache/`, safe to empty with
`go clean -cache`), modules and binaries 0.75 GB (`gopath/`), Go 283 MB (`go/`), the Go archive 68 MB (`dl/`),
the built library 17 MB (`out/`), scratch (`tmp/`: build logs; test leftovers of B28's and G8-S2's old test
helpers, which do not clean their own temp roots).

## How to remove it

`bash PrivyHub/overlay/emu.sh stop` first if the emulator runs, then `rm -rf ~/privyhub_toolchains` — one folder
(the emulator, its image and the AVD included); nothing else was installed, nothing on the PATH was changed, no
shell profile was edited. The app's build then needs no change (without `-Pprivyhub.overlayAar` it never looks).
