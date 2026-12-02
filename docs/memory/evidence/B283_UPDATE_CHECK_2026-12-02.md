---
memory_schema: 1
as_of: 2026-12-02
status: EVIDENCE — session B, queue CJ (B283-B285), software only, read line 07:50:44Z. Read only: nothing installed, updated or removed; no sudo, no nft; no unit restarted; the Opal read over its existing key with read-only commands, output masked on the hub; one adb read of the onn's version lines, no game running. B283 built (`tools/update_check.py`, the catch-up's lines), run once live (writes only git-ignored logs/update_check/ and two proposal rows). B285 over a copy of the session table. Nothing adopted; nothing committed
---

# B283-B285 — what needs updating, the Opal's radio faults kept, tonight read (2026-12-02)

1. **Waits today, the hub's Linux:** **222 security packages** (of 225 waiting), among them the kernel (6.12.111 in the lists; 6.12.107 running), OpenSSL and curl. Counted from package lists **47 days old** (10-15): nothing refreshes them and **automatic updates are off**, so the true count is likely higher. No restart waits yet.
2. **Waits today, the Android build:** its pins are behind (Android Gradle plugin 9.3.2 → 9.5.3, Gradle 9.5.0 → 9.9.3, seven AndroidX / Material libraries). None is marked a security fix. Every other part of the stream reads newest: the emulators, ffmpeg, Mesa / VA-API, Tailscale, Python, the JDK.
3. **Does not wait:** the Opal is on **4.8.5**, the maker's newest release (11-25, a security fix). Both devices' apps are on the newest build kept (248b88a4). The onn reports **Android 14, security patch 2026-06-01** (six months old). The tablet's patch date is not known.
4. **The tool:** `tools/update_check.py full | daily | faults`, read only, never installs. The catch-up runs its daily part: one line only when something waits, the full table weekly in `logs/update_check/`, and a proposal row per security item (one written today, for the hub's packages; none for the Opal, which is current).
5. **My choice for your hand:** security fixes install by themselves outside play, with no restart by themselves and with Mesa, VA-API and ffmpeg held back; everything else weekly by hand, with the stream checked after. The exact commands are below. None was run.
6. **B284:** the Opal's update restart at **03:15:41Z** cleared its log, and it has no fault since. The seven 11-30 faults are kept from B280's record: 3 in `20261130T212112Z-ps2`, 2 in `20261130T213606Z-ps2`, 2 outside any session. One of them, 21:21:09Z, is 3 s before that session's start; B280 had counted it in.
7. **B285, the 03:08Z stream (fec arm):** −71 dBm. It was fine for 3 minutes, then lost **about 2,000 packets a minute** for three minutes, with 15 client stalls (37 pauses in all) and 54 % slow rows. Beside it, **11-30 21:34Z** (no arm, 82 s): −70 dBm, 1,313 lost a minute after FEC, 93 % slow rows. **The same collapse at the same signal**, both at 80 MHz. The Opal's faults in the 03:08Z stream: not known (its log was cleared).
8. **The Opal now:** 4.8.5 (built 11-24). 5 GHz **channel 36** and **40 MHz**, both as set and in effect (centre 5190 MHz), 23 dBm. **The hub's key survived. The onn's fixed address survived:** the onn held it again at 03:24Z.
9. **The air:** the firmware (restart 03:15:41Z) and 40 MHz (radio restart 03:20:33Z) **landed together**, both after the 03:08Z stream. The first session after both is **`20261202T032456Z-ps2`**. Over a copy, before has 5 sessions (now complete) and after has 1 (−72 dBm, 5 % slow rows, 26 lost a minute after FEC): **NOT YET**.
10. **Two findings for the air rule:**
    - **Fixed:** the catch-up's split went by day, and would have counted 12-02's three earlier sessions as "after". It now starts at the first session that differs.
    - **Open:** the slow-row cut (58 Mbps) is an 80-MHz cut and leans the rule against 40 MHz. Written in `KNOWN_ISSUES`; the rule was not changed.

## B283 — the update check (`logs/update_check/full_2026-12-02.md` holds the whole table)

| item | installed | newest published | security | how learnt |
|---|---|---|---|---|
| the Opal's firmware | 4.8.5 (built 2026-11-24) | 4.8.5 (released 2026-11-25) | yes: "Fixed vulnerability … hardened rtty security" | over the key; the maker's firmware-api list for `sft1200` |
| the Opal's base | LEDE label, siflower target, kernel 4.14.90 | — | — | Linux 4.14, whose upstream support ended January 2024; the maker patches it |
| the hub's packages | 225 waiting | 222 security | lists from 2026-10-15 | `apt-get -s dist-upgrade` (a simulation, no root) |
| the kernel | 6.12.107 running = newest installed | 6.12.111 in the lists | yes | `uname -r`; /boot; apt |
| a restart | none waiting | | | /run/reboot-required; the kernel |
| fwupd | not installed | | | |
| automatic updates | off: unattended-upgrades not installed; APT::Periodic not set | | | dpkg; apt-config |
| ffmpeg / Mesa VA driver / libva | 7.1.5-0+deb13u1 / 25.0.7-2+deb13u1 / 2.22.0-3 | the same in the lists | — | dpkg; apt's candidate |
| Tailscale (the overlay client) | 1.104.5 | 1.104.5 | — | its apt repository |
| Python; the companion's packages | 3.13.5; Pillow 11.1.0-5+deb13u4, NumPy 2.2.4, evdev 1.9.1 | the same in the lists | — | Debian's packages, so Debian's security list is their advisory list (an upstream list would mislabel Debian's patched builds) |
| the JDK | OpenJDK 21.0.12 (Debian's deb13u1) | the same in the lists | — | dpkg |
| RetroArch / PCSX2 / Dolphin | 1.22.2 (nightly 2026-09-07) / 2.8.2 / 2609b | 1.22.2 / 2.8.2 / 2609b | — | the config and file names; each project's release feed |
| the Android build | AGP 9.3.2, Gradle 9.5.0, core-ktx 1.10.1, appcompat 1.6.1, material 1.10.0, activity-ktx 1.8.0, constraintlayout 2.1.4, androidx-junit 1.1.5, espresso 3.5.1, junit 4.13.2 | 9.5.3, 9.9.3, 1.19.1, 1.8.0, 1.14.0, 1.13.0, 2.2.2, 1.3.0, 3.7.0, 4.13.2 | not marked | the build files' pins; Google Maven, Maven Central, Gradle's current |
| the apps | the onn 248b88a4 (heartbeat 03:30Z); the tablet 248b88a4 (table, 12-01) | newest build kept 248b88a4 | — | the hub's rows; the builds kept |
| Android | the onn: 14 (SDK 34), patch 2026-06-01; the tablet: not known | — | — | one adb read of the onn's getprop lines, kept in `logs/update_check/devices.json` |

- **The security packages by kind:**
  - LibreOffice 112 and Firefox 67 (mostly its language packs);
  - the kernel 3, Exim 3, libheif 4;
  - OpenSSL, curl, ghostscript, pcre2, librsvg, ntfs-3g, xz.
  - On the stream's path: the kernel only (it carries the GPU driver). Mesa, VA-API and ffmpeg have nothing waiting in these lists.
- **What an update could break, written beside each row in the table:**
  - **The kernel, the graphics stack and ffmpeg** carry the encoder. After any of them: one short stream on the onn, then `tests/encoder_rc`, `tests/keyframe_request` and `tests/b276_source_rate`.
  - **The Opal:** keep settings on. The hub's key and the onn's fixed address live there. After: `ssh opal true`, and check the onn is back on its address.
  - **An emulator:** one game per system it runs, SAVE / LOAD once.
- **Your hand, two choices, not done:**
  - **A. Security fixes by themselves.** apt's own timer runs at about 06:00-07:00 Eastern, outside play and the nightly window. No restart by itself. The encoder's packages are held back for B.

    ```
    sudo apt update && sudo apt install unattended-upgrades
    printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' | sudo tee /etc/apt/apt.conf.d/20auto-upgrades
    printf 'Unattended-Upgrade::Automatic-Reboot "false";\nUnattended-Upgrade::Package-Blacklist { "mesa-"; "libva"; "ffmpeg"; "libav"; "libsw"; "libpostproc"; };\n' | sudo tee /etc/apt/apt.conf.d/52privyhub-unattended
    sudo unattended-upgrade --dry-run --debug 2>&1 | tail -20
    ```
    - Way back: `sudo rm /etc/apt/apt.conf.d/20auto-upgrades /etc/apt/apt.conf.d/52privyhub-unattended`.
    - Note: the Claude desktop's apt file already adds its own origin, so it would update by itself too.
  - **B. Everything else, weekly by hand,** outside play: `sudo apt update && sudo apt full-upgrade`.
    - Restart if `/run/reboot-required` exists. Then the stream check above.
    - Then `python3 tools/update_check.py full`.
  - **What I would choose: A and B together.**
    - The by-hand path alone has not happened since 10-15. The lists are 47 days old and 222 fixes wait.
    - Almost none of them is on the stream's path.
    - A never restarts, so a game is never cut.
    - The encoder's packages wait for B, which has the stream check after it.
    - The Opal stays by hand: the daily line names a new firmware.

## B284 — the Opal's radio faults (`logs/update_check/opal_faults.jsonl`, git-ignored)

- **How it reads:** the daily read is `logread` over the key. Each fault line is placed on the hub's clock: the Opal's boot (its clock less its uptime, corrected by the two clocks' difference) plus the line's kernel stamp.
  - A line counts as the same fault when its kernel stamp matches within the same boot, the boot taken within 2 minutes.
  - Each read is noted in `opal_reads.jsonl` with the span the log covered. Ingest fills each new row's `opal_faults` from these: a count, 0, or None where no read covered the session.
- **The first read:** the log starts 03:16:23Z (boot 03:15:41Z), the clocks 0.8 s apart, no fault lines.
- **The backfill:** the log holds nothing older. `faults --backfill-record` kept B280's seven faults, marked as from the record, and B280's read span (11-27 to 12-02 02:41Z).
- **Over the copy:**
  - 12-02 01:46Z and 01:58Z: 0 each.
  - 03:08Z: None. The gap runs from 02:41Z to 03:16Z.
  - 03:24Z: 0.

## B285 — tonight

| | 11-30 21:34:43Z | 12-02 03:08:19Z | 12-02 03:24:56Z (after the change) |
|---|---|---|---|
| length; trial arm | 82 s; none | 313 s; fec | 354 s; fec |
| channel, width seen | 36, 80 MHz | 36, 80 MHz | 36, **40 MHz** |
| signal p50 / min | −70 / −71 dBm | −71 / −72 dBm | −72 / −73 dBm |
| slow rows (≤ 58 Mbps) | 37 of 40 (93 %) | 77 of 142 (54 %) | 9 of 176 (5 %) |
| lost before / after FEC a minute | 1,391 / 1,313 | 1,381 / 1,241 | 54 / 26 |
| unrecoverable groups; late frames a minute | 107; 16.9 | 68; 13.8 | 2.9; 5.8 |
| pauses | 0 (the ladder stepped down once) | 37: 15 client stalls, 16 + 6 desync pauses | 0 |
| arrivals over 50 ms | not carried | 5.4 % | 6.0 % |
| the Opal's radio faults | 0 (one 35 s after it ended, in the next session) | not known (log cleared) | 0 |

- **03:08Z, minute by minute:**
  - 03:08-03:10: 8-140 lost a minute.
  - 03:11, 03:12, 03:13: 2,017, 2,034 and 2,101 lost.
  - The onn showed 35-43 fps, and the longest wait for a picture was 425 ms.
- **The Opal now (read 07:52Z):**
  - Firmware 4.8.5, `release1`, built 2026-11-24 16:51.
  - 5 GHz set `channel 36`, `VHT40`; in effect 36 (5180 MHz), 40 MHz, centre 5190, 23 dBm. The 2.4 GHz radio is unchanged: 1, 40 MHz.
  - The hub's key: the read itself went over it. 4 keys are listed, the file unchanged since September.
  - The fixed addresses: both entries are there.
    - The onn's lease matches its entry now.
    - The companion saw no other client address during the 03:08Z and 03:24Z streams.
- **`session_review.py air` over the copy:**
  - Before: 5 sessions, 34.0 min; arrivals over 50 ms 3.46 %; slow rows 10.3 %; channel 36, 80 MHz.
  - After: 1 session, 5.9 min; 5.98 %; 5.1 %; 40 MHz.
  - `--since 2026-12-02T03:20:33Z` and the catch-up's own split both read NOT YET. No proposal row.
  - **The air reading cannot tell the firmware from the width:** both came between two sessions.
- **The slow-row cut:** 58 Mbps is one-stream MCS 0-1 at 80 MHz, but MCS 0-3 at 40 MHz. The same air reads more "slow" at 40 MHz, so the written rule leans toward WORSE after this change. It is left as written, because it was written before the change. Weigh a WORSE on that measure alone with this in mind.

## Tests and checks

- **`tests/b283_update_check`, 18 tests:**
  - what they cover:
    - the readers on made-up outputs;
    - the Opal's faults placed, masked, kept once and counted per session;
    - the catch-up's line absent when nothing waits;
    - the weekly table and the proposal row once;
    - never an install command;
    - the in-day air split.
  - Nothing on the network: unexpected commands fail the test.
  - Three runs OK. 4 mutations caught (the security origin, the boot window, the line's absence, the in-day split).
- **The 12 old suites covering `session_review.py`, once after the last change:** b226, b232, b234, b237, b238, b243, b246, b247, b262, b266, b278, b281: all OK.
- **The live table was not written:** hash `6b42a114…` before and after.
- **The redact check:** OK on every new file and every added line. The weekly table in `logs/update_check/` hits once: the JDK's version as apt prints it (four dotted numbers), not an address.
