---
memory_schema: 1
as_of: 2026-12-02
status: EVIDENCE — session B, queue CL (B291-B296), 22:34-23:15Z, no user, no device. The in-app node PROVEN in the hub's Android 14 emulator (SELinux enforcing) up to the sign-in; its first run on 32-bit ARM is the next sitting. Nothing adopted; nothing committed; nothing installed on the onn or the tablet
---

# B291-B296 — the overlay library made right for Android, proven in an emulator (2026-12-02)

1. **The proof PASSED (B293):** in the hub's emulator (Android 14, SELinux Enforcing) the test build opened, the in-app
   node started, reached **sign-in needed** and showed **the code's screen**; **no SELinux denial**; its state file
   written; the same after a reopen and after an emulator restart (the same node key all three times).
2. **Builds:** library **`77af13ef…`** (three ABIs; built twice, the same hash; `overlay/AAR_PIN`); test APK
   (x86_64 only, emulator only) **`031089a1…`**, 19,186,448 bytes, from the CL working tree.
3. **Why 12-02 failed, fixed (B292):** as the overlay's own Android client does — the interfaces from Java's
   `NetworkInterface` (no netlink), the default route from Android's `LinkProperties`, the node's folders and `TMPDIR`
   under the app's files; names already go through bionic's resolver. Its BSD notice added.
4. **Never silent:** a failed start shows "Private network not started … Code: `<code>`" on the TV, logs
   `PrivyHubOverlay: start failed code=<code>`, and puts `overlay_fail` in the next report. Shown in the emulator
   with the sign-in server unreached: `control_unreachable` (that case first showed an empty sign-in: fixed).
5. **Measuring value `2`:** the in-app node even while the Tailscale app is up (shown: `why=measure`). Cost: I carries
   the Tailscale app's idle CPU.
6. **32-bit ARM (the onn's only ABI):** the build, `go vet` for android/arm, the 64-bit-atomic alignment check and
   upstream's own armeabi-v7a builds — all clean; **its first real run is the sitting.**
7. **B291:** emulator 37.3.10 and the plain Android 14 x86_64 image (rev 4) by `sdkmanager`; no licence asked; KVM
   usable; boots in 10-23 s. In TOOLCHAIN.md and the weekly check (both newest).
8. **B294:** `-Pprivyhub.abi=…`, one ABI per APK, packed: the onn's ≈ **18.9 MB** (was 52.9); no library = F's build.
9. **B296:** the Hub host saves exactly what the field holds, so it was empty at Save; the field now keeps typed text
   (no suggestions, no full-screen keyboard, the Done key) and clearing a set Hub host takes a second Save.
10. **B295:** the sitting's task rewritten (the Tailscale app on in both parts; the property switched from the hub).

## Checked first (22:34Z)
- Read line 22:34:55Z; limit 01:34:55Z; outside 03:45-05:30Z.
- Active: `privyhub-companion`, `privyhub-diag`, the `privyhub-session-review.timer`; nothing else `privyhub-*`.
- **The companion's lines: twenty-two** `PRIVYHUB_*` (with the home trial).
- `git status --short` clean but for the prompt files; HEAD `36a9b297`. No game running.

## B291 — the emulator
- `sdkmanager` (the hub's own cmdline-tools), `--sdk_root=~/privyhub_toolchains/android-sdk`, from
  `dl.google.com/android/repository`; rc 0; **no licence asked** (both name `android-sdk-license`, already accepted).
  The emulator **37.3.10** (stable; the preview channel's 37.4.2 not taken), sha1 checked by `sdkmanager`; the image
  **`system-images;android-34;default;x86_64` revision 4** (its archive's `source.properties` says 2; its
  `package.xml` and the list say 4 — the weekly check reads `package.xml`).
- **Which image and why:** the plain AOSP one ("default", no store services): `userdebug`, **SELinux Enforcing**
  (`getenforce`), the platform's own app policy; `setprop` and `run-as` work for the proof. The store images add
  Google's services the proof does not need. x86_64 because the hub is.
- **Hardware acceleration: yes** — `/dev/kvm` usable by this user (an ACL); `emulator -accel-check`: KVM 12 usable.
- The AVD `privy34` in `~/privyhub_toolchains/avd/`; `overlay/emu.sh` (start refuses while a game runs; headless;
  adb on its own server port 5039, mDNS off, every command `-s emulator-5580`; a clean power-off). Disk: emulator
  853 MB, image 1.7 GB, AVD 544 MB. Removal: `emu.sh stop`, then `rm -rf ~/privyhub_toolchains`.
- The weekly update check gained two `overlay-build` rows; read live once: 37.3.10 / 37.3.10, 4 / 4.

## B292 — what the overlay's Android client does, and ours
From tailscale-android at tag `1.106.3-tcd47bbd27-gec244c7a1` (commit `546ee14c…`, on our pin v1.106.3):
1. **Interfaces without netlink** — upstream: `netmon.RegisterInterfaceGetter` fed with Java's `NetworkInterface`
   list as JSON (`libtailscale/net.go`, `ifaceparse`). Ours: `SetInterfaces` (`privyoverlay/platform.go`, the parser
   adapted with its notice) and `OverlayInApp.interfacesJson()` in the app, given before every start; an empty list
   is the code `no_interfaces`; on Android a start without them is refused.
2. **The default route** — upstream tells the monitor from `LinkProperties`
   (`UpdateLastKnownDefaultRouteInterface` / `UpdateLastKnownDefaultGateway`). Ours: `SetDefaultRoute`
   (`platform_android.go`) and `OverlayInApp.defaultRoute()`.
3. **Names with no resolver file** — Go on Android prefers the cgo resolver (bionic, through the system's resolver
   daemon); gomobile builds with cgo. Nothing to add (in the emulator the sign-in server's name resolved).
4. **The folders** — upstream sets `HOME`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME` under its data folder and
   `paths.AppSharedDir`. Ours: `Prepare` does those and **`TMPDIR`** (Go's default on Android, /data/local/tmp, is not
   an app's), mode 0700, under `files/overlay/` (kept out of backups since B288).
5. **Not needed:** the VPN service, socket protection and TUN (ours is a userspace node inside the app), log upload
   (compiled out), Taildrop, system policy.
- **The library's start codes:** `[netlink_denied|state_dir|port_in_use|interfaces|start_other|no_interfaces]` in
  its error; the app keeps the code. Found in B293: a sign-in wanted with no link (the server unreached) was reported
  as "sign-in needed" and the TV showed a sign-in box **with no code** — the 12-02 "No pairing" shape again. Now the
  library says `control_unreachable` (one longer wait first) and the app `no_sign_in_code` if a code cannot be drawn.
- **On the TV:** "Private network not started" / "PrivyHub could not start its own connection to the hub. Code:
  `<code>`" (no address, no link). **The log:** tag `PrivyHubOverlay` — `start path=… why=…`,
  `state=sign_in_needed code_shown=…`, `state=ready conn=…`, `start failed code=…`. **The report:** `overlay_fail`
  once, then cleared.
- **The measuring value:** `debug.privyhub.overlay_in_app=2` — for a local stored host the in-app node, no probe,
  even with the Tailscale app up or the hub answering (`path_why: measure`). `1` is as before. What it costs: the
  Tailscale app stays up in part I, so I's "others' CPU" carries its idle work; I is read a little worse.
- **32-bit ARM:** built for android/arm (GOARM 7, API 24) with the NDK; `go vet` for android/arm clean; the 64-bit
  atomic alignment check (x/tools `atomicalign`, android/arm) clean on our package; upstream's Android client builds
  armeabi-v7a in its own release (`gomobile bind -target android`, all ABIs), and the overlay's CI cross-builds
  linux/arm and runs its tests on 386 (32-bit). **Not run on 32-bit ARM anywhere: its first real run is the sitting.**
- **Tests:** Go 15 (5 new: interfaces parsed and fed to the monitor, the folders, the start codes, no sign-in code)
  three runs and `-race`, `go vet`: OK. JVM `B288OverlayInAppTest` 21 (8 new) three runs: OK.
- **Notices:** tailscale-android's LICENSE and PATENTS added to the app's licences (`gather_notices.py`, 31 entries).

## B293 — the proof (final build `031089a1…`, 23:09-23:12Z; no game running before each start)
- The test build: `-Pprivyhub.overlayAar=… -Pprivyhub.abi=x86_64` (only `lib/x86_64/`); uninstalled and installed
  fresh; the companion host a made-up one-label name the emulator cannot resolve; `overlay_in_app 1`; the control
  server the default.
- **Read from the screen's structure** (`uiautomator dump` read in memory, no picture, no link kept) and the app's log:

| open | path / why | node | the screen | SELinux denials | state file |
|---|---|---|---|---|---|
| 1 fresh install (`files/overlay` absent before) | `overlay_in_app` / `lan_silent` | `state=sign_in_needed code_shown=true` | "Sign this TV in to your private network" + the code's image (566×537) | 0 (all), 0 (app) | written (0600) |
| 2 force-stop, reopen | same | same | same | 0 / 0 | the same file |
| 3 clean emulator restart, property set again (it does not persist) | same | same | same | 0 / 0 | the same file |
| 4 the control server a closed loopback port | `overlay_in_app` / `lan_silent` | `start failed code=control_unreachable` (W) | "Private network not started … Code: control_unreachable" | 0 / 0 | — |
| 5 `overlay_in_app 2` | `overlay_in_app` / `measure` | `sign_in_needed code_shown=true` | the sign-in | 0 / 0 | — |

- Earlier runs on the two previous builds gave the same rows 1-3 (and row 4 showed the empty sign-in that led to the
  fix). **One restart failed, ours:** `emu.sh stop` used an abrupt kill, which lost a fresh install; it now powers
  off cleanly (`reboot -p`), and its "still running" check matched its own shell (anchored now).
- **Not done, by design:** the sign-in itself and anything after it. Each open asked the overlay's coordination
  server for a sign-in (nothing approved; no device added). The emulator holds the test app and its node key in its
  AVD (`~/privyhub_toolchains/avd/`).
- **The emulator ran 22:40-23:04Z and 23:09-23:11Z, headless, only while no game ran; off at 23:11:46Z; its adb
  server stopped.** Properties cleared before it went off.

## B294 — one ABI per APK
- `-Pprivyhub.abi=armeabi-v7a|arm64-v8a|x86_64`, required when the library is given (refused without it, and
  refused without the library); the library is stored compressed (`useLegacyPackaging`). No library, no property:
  no filter, no packaging change (F's build). `:app:privyhubBuildChoice` prints the choice.
- **Sizes:** x86_64 **19,186,448** (built); armeabi-v7a **≈ 18,860,000**, arm64-v8a **≈ 18,444,000** (not built: no
  device APK; the APK without its library plus each library deflated at level 1, the level that reproduced x86_64's
  packed size to the byte). F 9,848,920; the 12-02 sitting's 52,928,464.
- Test `tests/b294_abi_choice` (5: absent = F; each ABI alone and packed; the library without an ABI, a bad ABI, an
  ABI without the library, a wrong library — all stop): three runs OK.

## B296 — the Hub host that saved empty
- From the source: one writer (`PrivyHubIdentity.setHubHost`, called only by the settings' Save), which stores
  exactly the field's text; no other path writes it. So the field was empty when Save was pressed. Likely on the
  onn's keyboard: the old name cleared, the new one typed as a suggestion's composing text into the full-screen
  editor and dropped when the keyboard was closed with the remote's Back, the field then showing only its grey hint
  (which reads like a value). Not reproduced: the emulator's keyboard is not the onn's.
- **Ours, fixed:** the field takes no suggestions, keeps the keyboard out of full screen and offers Done
  (`identity/HubHostField.kt`); clearing a set Hub host shows "Empty: PrivyHub will use the companion host. Press
  Save again to clear the Hub host." and needs a second Save. Test `B296HubHostFieldTest` (4), three runs OK.

## Tests, once (the old suites covering changed files)
- The whole JVM suite: 67 classes, **470 tests, 0 failures**. `b283_update_check`, `b286_build_tools`: OK.

## Rules kept
- No config, flag or unit of the live hub changed; no unit restarted; no title or stream; **no adb to the onn or the
  tablet** (the emulator's serial only, on its own adb server); nothing installed on either; no device APK built; no
  sudo, no nft; the Opal untouched. Network: `dl.google.com` (the SDK's lists and the two archives; the weekly
  check's live read once) and the Go module proxy; the emulator reached the overlay's sign-in server.
- No address, serial of a device, link, key or picture of a code kept; the redact check below.
