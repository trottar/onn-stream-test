---
memory_schema: 1
as_of: 2026-12-02
status: EVIDENCE — queue CK, session B (B286-B290). The overlay built into the app: the tools installed, the library built, the app's and the hub's first step behind a property and a flag. Nothing adopted; nothing committed; no APK built; nothing installed on the onn or the tablet
---

# B286-B290 — the overlay built into the app: the tools, the library, the first step

1. **Installed** (the user's go), all in `~/privyhub_toolchains/` (6.1 GB, one folder, no root): Go 1.27.4, NDK r29 through `sdkmanager` (no licence asked, none accepted), gomobile/gobind, the overlay's source pinned at `tailscale.com` v1.106.3 (the hub runs 1.104.5). Every archive's checksum matched its publisher's — `PrivyHub/overlay/TOOLCHAIN.md`.
2. **Built:** `PrivyHub/overlay/` (our Go module: start, sign-in link and QR, status with no address, five loopback forwarders, stop); the `.aar` `f284d215…` (16.8 MB; arm64-v8a and armeabi-v7a, ~8.2 / 8.5 MB packed) outside the tree, **rebuilt to the same hash**, pinned in `overlay/AAR_PIN`; the notices of 30 modules and Go gathered.
3. **The app (B288)**, only with `debug.privyhub.overlay_in_app=1`: the path at each start (`path` / `path_why`, `overlay_conn`), the sign-in QR on the TV, the node's state in `files/overlay/` out of backups, a licences screen; the library joins the APK only with `-Pprivyhub.overlayAar` and its hash.
4. **The hub (B289)**, only with `PRIVYHUB_OVERLAY_HOME_START=1` and the umbrella: an overlay peer at home (direct, a private far end on the hub's upstream network, one ping ≤ 25 ms) is class `overlay-home` — the lan class's start and ladder; the table reads `overlay-home`; the home trial never draws it and says so.
5. **B290:** `handoffs/ONN_OVERLAY_IN_APP_TASK.md` for session A, not run.
6. **Tests:** the Go module 10 tests (three runs and `-race`); B288 13 JVM tests, B289 17, B286 5 (three runs each; B289's 4 mutations caught); the whole JVM suite and 17 old Python suites once — all OK.
7. **Not done:** the onn's ABI list (the one read did not reach the onn; not retried) and the tablet's; the in-app node never run against the real coordination server (no device, no sign-in); no APK built (session A's).
8. **Two things the next step must know:** the session review's raw copy drops every key with "path" in its name, so `path` / `path_why` are read from the raw client report; B289 adds one `tailscale ping` per overlay start (a read, but a new command beside the provider's two).
9. Nothing on the live hub changed: no line, no drop-in, no restart; the running companion has not loaded any of it. The catch-up's next run (16:37Z) runs the new `session_review.py` and `update_check.py` from the working tree (the table's `overlay-home` only with B289's row; the weekly table gains four build-tool rows).
10. No address, endpoint, node name, sign-in link, key, serial, SSID, title or pad id in any record or log written here.

## B286 — the tools

| tool | version | source | checked |
|---|---|---|---|
| Go | go1.27.4 = `tailscale.com` v1.106.3's `go 1.27.4` | `dl.google.com/go`, listed on go.dev/dl | sha256 `7226736c…24840` = go.dev's |
| NDK | r29 `29.0.14206865` (stable) | `sdkmanager --sdk_root=~/privyhub_toolchains/android-sdk` | the repository's sha1 `87e2bb7e…c30b`, checked by `sdkmanager` before unzip; licence `android-sdk-license` already accepted |
| gomobile / gobind | x/mobile `v0.0.0-20261202152028-1141fba19917` | `go install`, proxy + sum.golang.org | h1 `iHPKNhyh…2xw=` |
| the overlay's source | `tailscale.com` v1.106.3 (tag, `7e9999a5…`) | the module proxy, sum.golang.org | h1 `Ydzx8TPZ…M8=` |

- The NDK went into its own SDK root (the hub's `licenses` folder linked, not copied), so removal is one folder.
- r29 rather than r30: chosen as the binding tool's long-tested line; the weekly table shows r30 published (waits).
- **The weekly update check** (`tools/update_check.py`, `build_tools`): four rows, kind `overlay-build` — installed
  against go.dev/dl, the SDK repository's stable NDK, the module proxy's latest x/mobile and `tailscale.com`; the pin
  flagged **security** when vuln.go.dev lists a fix for `tailscale.com` newer than it (none today). Read live once:
  Go 1.27.4 = newest; NDK 29 vs 30 published; x/mobile = newest; the pin = newest.

## B287 — the library

- `privyoverlay.Node`: `Start(stateDir, controlURL, nodeName, hubName)`, `SignInLink()`, `SignInQR(px)`,
  `Status()` (JSON: started, state, up, needs_sign_in, sign_in_refused, hub_found, hub_online, conn
  direct/relayed/none, forwarders, packet counts), `WaitUp(ms)`, `ForwardIn(port)`, `ForwardTCPOut(hubPort,
  localPort)`, `ForwardUDPOut(hubPort, localPort)`, `Stop()`.
- **No address in any log:** the node's `Logf` and `UserLogf` discard everything (they would print endpoints and the
  sign-in link); log upload is compiled out (`ts_omit_logtail`) and `TS_NO_LOGS_NO_SUPPORT` set; every error's text is
  withheld when it holds an address or a link.
- **The forwarders** (design §2), the app's ports kept so only the host changes: video 48100 and audio 48101 in
  (overlay → loopback; answers back to the last sender), control 8765 and media 8000 out over TCP, the pad 48102 out
  over UDP with the hub's answers back (anything not from the hub dropped).
- **Tests on the hub, no device** (a made-up node and hub on loopback): start / stop twice; bad arguments; a start
  error's address and link withheld; sign-in needed then refused (status without the link); the hub not found;
  200 video datagrams in order plus the app's answer; two TCP calls and the port closed after stop; 50 pad datagrams,
  a stranger's dropped and the hub's answer delivered; the QR a PNG; the redaction. Three runs and `-race`: OK.

## B288 — the app's side

- **The path at each start** (the stream's start, and the menus at each resume): an overlay address or `*.ts.net` →
  `overlay_system`; not a local name → `direct`; the control port answers in 300 ms → `direct`, or `overlay_system`
  (`lan_answered_through_vpn`) when a VPN is up (the system app's routes, added after B290's writing showed the gap);
  else `overlay_in_app` and every call to loopback. A failed in-app start falls back to today's host and says why
  (`overlay_<why>`). Another path chosen stops the in-app node.
- The hub's node name: `debug.privyhub.overlay_hub`, else the stored host when it is a name. The report's
  `debug_properties` says only "set" for it and for `overlay_control_url`.
- **Absent:** the property is read once per screen; the library class is never touched (reflection, so no native load);
  no forwarder; no report key; the menus' host is the stored one. A source test holds these guards.
- **Beside F's behaviour, always:** `ACCESS_NETWORK_STATE` (a normal permission, no prompt); the backup rules now
  name `files/overlay/` as excluded (only excludes: everything else as before); the licences button shows only when
  the library is in the APK. An older hub ignores the three new report keys.

## B289 — overlay-home

- The fields: `tailscale status --json` → the Peer whose `TailscaleIPs` holds the client's address: `Online`,
  `CurAddr` (non-empty = direct); `CurAddr`'s address private and inside a prefix of the default route's interface
  (`ip -j route show default`, `ip -j addr show dev`); `tailscale ping --c 1 --timeout 1s` → `via <the same address>
  in <ms>`, ≤ 25 ms. A relayed peer reads `relayed`, a roaming one `not_upstream` / `endpoint_moved`, a slow one
  `slow`, a failed read `unread`: today.
- **The bound:** the record holds no overlay ping; its round trips are the app's HTTP control calls (32-53 ms p50 on
  the house's Wi-Fi 12-02, 65-100 ms away), so 25 ms sits under every remote control p50 and well over one house
  network's ping. The far end on the upstream network is the main test.
- The umbrella: `overlay-home` takes the lan class's lines (none of the four; B258's lan start if set) — the stream
  starts at 7000 as a lan one does today; the `remote_config` row carries `overlay_home` (no address). Other overlay
  rows carry the reading's why. The read is made before the start (cached 30 s per client).

## The redact check, git, leftovers

- `tools/e3_redact_check.sh` over every new file and every added line: see `SESSION_B_DONE_2026-12-02CK.md`.
- Left outside the tree, not deleted by hand: `~/privyhub_toolchains/tmp/` (build logs; temp roots left by the old
  B28 and G8-S2 test helpers, and 15 from B286's first runs before its own cleanup was added).
