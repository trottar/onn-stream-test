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
| the overlay's source | `tailscale.com` **v1.106.3** (tag `v1.106.3`, commit `7e9999a5…`, published 2026-12-01) | the Go module proxy, the checksum database on | module h1 `Ydzx8TPZvA/par1YoVDXDYYvmjb+zHCwDgYcX4Dt0M8=`; go.mod h1 `eVHgu17wdbpt5GNukZWlvV1YKlBt3rn0lguCyab6+t8=` |

- **The NDK's licence:** its package names `android-sdk-license`, already accepted on this hub (`~/Android/Sdk/licenses`,
  linked from the new SDK root, not copied). `sdkmanager` ran with no input and asked nothing. No licence was accepted.
- **The pinned overlay source beside the hub's own overlay:** the hub's node runs the system overlay 1.104.5. The
  library is pinned two releases newer, at the newest stable (1.106.3). The two nodes speak to the same coordination
  server and to each other across versions (the overlay supports mixed client versions). The weekly update check
  flags the pin when the Go vulnerability database lists a fix newer than it.
- **Every other module** the library links (30 in all) came from the same proxy with the checksum database on; their
  sums are in `PrivyHub/overlay/go.sum` (text, in the tree).

## The library (B287)

`PrivyHub/overlay/` is our own Go module (`privyoverlay`): start, the sign-in link (and its QR code), status (no
address), the loopback forwarders, stop. Built by `overlay/build_aar.sh` with the tag `ts_omit_logtail` (the node's
log upload compiled out) and `-trimpath -ldflags "-s -w -buildid="`, into `~/privyhub_toolchains/out/`:

| file | sha256 | size |
|---|---|---|
| `privyoverlay.aar` | `f284d21554aec5ab81436568464016bf56083ba193b370ca6d8877fd73bd946f` | 16,767,556 bytes |
| `privyoverlay-sources.jar` | `a424941648eaa9392b57320edbd0764070771b96b845f2f13a37b5936af357c7` | 7,244 bytes |

By ABI (the `.so` inside the `.aar`, unpacked / packed): **arm64-v8a** 21,942,408 / 8,215,742 bytes;
**armeabi-v7a** 21,074,152 / 8,540,764 bytes. Both ABIs are built: the onn's ABI list was not read (the one allowed
read found the onn away from its last address; not retried), and the tablet's is not in the record. Java package
`hub.privy.privyoverlay` (`Privyoverlay.newNode()`, `Node`). The pin the app's build checks: `overlay/AAR_PIN`.

- **The app's build takes it only when told:** `-Pprivyhub.overlayAar=<path>`; the build stops unless its sha256
  equals `AAR_PIN`. Without it the APK is today's (no library).
- **Its notices:** `overlay/gather_notices.py` wrote `app/src/main/assets/open_source_notices.txt` (30 modules and
  the Go runtime, each one's LICENSE / NOTICE / PATENTS as published).

## Use

```
. ~/privyhub_toolchains/env.sh                 # GOROOT, GOPATH, GOTOOLCHAIN=local, ANDROID_NDK_HOME, TMPDIR
cd PrivyHub/overlay && go test -tags ts_omit_logtail ./privyoverlay/
PrivyHub/overlay/build_aar.sh                  # prints the sha256; copy it into AAR_PIN when it changes
```

## Disk used (2026-12-02)

6.1 GB in all: the NDK 2.4 GB (`android-sdk/`), the Go build cache 2.6 GB (`gocache/`, safe to empty with
`go clean -cache`), modules and binaries 0.75 GB (`gopath/`), Go 283 MB (`go/`), the Go archive 68 MB (`dl/`),
the built library 17 MB (`out/`), scratch (`tmp/`: build logs; test leftovers of B28's and G8-S2's old test
helpers, which do not clean their own temp roots).

## How to remove it

`rm -rf ~/privyhub_toolchains` — one folder; nothing else was installed, nothing on the PATH was changed, no
shell profile was edited. The app's build then needs no change (without `-Pprivyhub.overlayAar` it never looks).
