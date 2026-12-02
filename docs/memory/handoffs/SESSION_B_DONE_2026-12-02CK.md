# SESSION B — done, 2026-12-02 CK (QUEUE_2026-12-02CK: B286-B290; read line 21:24:26Z, limit 00:24:26Z)

**Finished:** 21:53Z, inside the limit, outside 03:45-05:30Z. All five items done, in order.

**Checked first:**
- Only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer.
- The companion's lines: **twenty-two** `PRIVYHUB_*` lines, with the home trial.
- `git status --short` clean but for the prompt files (git-ignored); HEAD `79f42d12`.
- No game running (`runner_running` false) before the one adb read.

**Rules kept:**
- No config, flag, drop-in or unit of the live hub changed; no unit restarted (the companion has run since 20:47Z,
  before the read line). No title or stream. No sudo, no nft. The Opal untouched. No APK built; nothing installed on
  the onn or the tablet.
- **adb:** one read of the onn's ABI list at its cached address, no game running: **the onn was not there** ("not
  found"; it is likely on the house's Wi-Fi). Not retried, no discovery. The adb server this started was stopped.
- **Installed (the user's go), only the design's §6 list:** in `~/privyhub_toolchains/`, no root, each archive's
  checksum matched its publisher's before unpacking; `sdkmanager` asked for no licence (the NDK's is the
  `android-sdk-license` already accepted here). Nothing else installed; no shell profile or PATH changed.
- **Network reads:** go.dev, dl.google.com (Go, the SDK repository), the Go module proxy and sum.golang.org,
  vuln.go.dev (the update check's live read once). Nothing sent but those requests.
- **The redact check** (`tools/e3_redact_check.sh` and the redactor on each file): OK on every new record, script,
  test and Python file and on every added line of the changed files (after three fixes: range constants built from
  integers, "loopback" for the loopback address, a documentation address built from an integer). The Kotlin and Go
  sources (which that check does not scan) hold only loopback, the overlay's prefix, and test-only documentation and
  private addresses, as the app's code already does. No real address, endpoint, node name, link or key anywhere.
- **Goes live without a commit:** the catch-up's unit runs the working tree; its next run (16:37Z) runs the new
  `session_review.py` (the `overlay-home` path only when B289's row exists: never, without the flag) and
  `update_check.py` (four `overlay-build` rows in the weekly table; one more fetch each of go.dev, the SDK
  repository, the module proxy, vuln.go.dev). The running companion has loaded none of B289.
- **Nothing deleted by hand.** Left outside the tree under `~/privyhub_toolchains/tmp/`: build logs, the redact
  check's added-lines file, the gomobile Java check, the module probe, and temp roots left by the old B28 and G8-S2
  test helpers (they do not clean their own) and 15 by B286's first three runs (before its cleanup was added).

## B286 — the tools
- Go **1.27.4** (what `tailscale.com` v1.106.3's `go.mod` asks for), NDK **r29** `29.0.14206865` through `sdkmanager`
  into its own SDK root, **gomobile / gobind** (x/mobile `v0.0.0-20261202152028-1141fba19917`), the overlay's source
  pinned at **v1.106.3** (newest stable; the hub runs 1.104.5).
- 6.1 GB, one folder (2.6 GB is the Go build cache, safe to empty). `PrivyHub/overlay/TOOLCHAIN.md`: versions,
  sources, sums, disk, removal (`rm -rf ~/privyhub_toolchains`).
- The weekly update check: Go, the NDK, the binding tool, the pinned source; the pin flagged security from
  vuln.go.dev. Read live: all newest but the NDK (r30 published).

## B287 — the library
- `PrivyHub/overlay/` (`privyoverlay`): start, the sign-in link and its QR, status (no address), five loopback
  forwarders (video and audio in; control, media and pad out), stop. The node's own log lines discarded, its log
  upload compiled out.
- `.aar` `f284d215…` (16.8 MB): **arm64-v8a** 21.9 MB / 8.2 MB packed, **armeabi-v7a** 21.1 / 8.5 MB. Both ABIs
  because neither device's list was read. Rebuilt once: **the same hash**. Pinned in `overlay/AAR_PIN`.
- Notices: 30 modules and Go, into the app's `assets/open_source_notices.txt`.
- Tests: 10 (start / stop twice; sign-in needed then refused; the forwarders on loopback with a made-up peer; the
  hub's answers only; errors withhold addresses and links). Three runs and `-race`: OK.

## B288 — the app
- `debug.privyhub.overlay_in_app=1`: the path at each start in the report (`path`, `path_why`, and `overlay_conn` on
  the in-app path); the in-app node when the stored host is local and silent; the sign-in QR on the TV, nothing
  typed; the node's state in `files/overlay/`, excluded from backups; the licences screen from the settings.
- Absent: no library load (reached only by reflection), no forwarder, no report key, the menus' host as today.
- 13 JVM tests, three runs; the whole JVM suite once after the last change: OK.

## B289 — overlay-home
- `PRIVYHUB_OVERLAY_HOME_START=1`, with the umbrella. The fields: the peer's `Online` and `CurAddr` in
  `tailscale status --json`, `CurAddr` private and on the default route's interface prefix, and `tailscale ping`'s
  one pong via that address in ≤ 25 ms. A relayed, roaming, slow or unread peer: as today.
- At home: the lan class's lines, a 7000 start as a lan session today; `remote_config` says `overlay-home`; the table
  reads `overlay-home`; the home trial never draws it and its why says so.
- 17 tests, three runs; 4 mutations caught. The 17 old suites covering the changed files once: OK (B226's import
  check first caught a docstring naming the review's folder; reworded).

## B290
- `handoffs/ONN_OVERLAY_IN_APP_TASK.md`: the way back first; the build from the committed tree and the pinned `.aar`;
  installed over F; two hand steps; S and I, 7 minutes each in a drawn order; B289's drop-in for both; the sampler;
  the rule before the data; where the onn stays at the user's word.

## Not done
- The onn's ABI list (not reached) and the tablet's (no read allowed): both ABIs built.
- The in-app node has not met the real coordination server (needs a device and the user's sign-in).
- No APK built (session A's).

## What I would change
- Read the onn's and the tablet's ABI lists in the sitting and keep one ABI (about 8.5 MB less APK).
- Rename the report keys or add one exception to the session review's `scrub`, which drops anything with "path" in
  its name; the sitting reads the raw client report for now.
- B290 has two parts where the design's §5 had three (a direct part too); its rule's spread clause uses the two
  parts' halves instead.
- The design's pairing by a hub-minted key at home (no phone) is not built: this first step is the QR only.
