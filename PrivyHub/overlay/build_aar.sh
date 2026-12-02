#!/usr/bin/env bash
# B287: builds the overlay library (.aar) OUTSIDE the tree, into ~/privyhub_toolchains/out/, and prints its sha256.
# Needs the B286 tools (TOOLCHAIN.md). No network beyond the Go module proxy (checksum database on).
# The ABIs: armeabi-v7a (the onn's only ABI), arm64-v8a (the tablet's, likely), and x86_64 (B291's emulator, for
# the test build only). The app's build keeps one per APK (B294: -Pprivyhub.abi=…); the .aar carries all three.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
. "$HOME/privyhub_toolchains/env.sh"
out="$HOME/privyhub_toolchains/out"
mkdir -p "$out"
cd "$here"
gomobile init
gomobile bind -v=false -target=android/arm64,android/arm,android/amd64 -androidapi=24 -javapkg=hub.privy \
  -tags=ts_omit_logtail -trimpath -ldflags="-s -w -buildid=" \
  -o "$out/privyoverlay.aar" ./privyoverlay
cd "$out"
sha256sum privyoverlay.aar privyoverlay-sources.jar
unzip -l privyoverlay.aar | awk '/jni\//{print $1, $4}'
