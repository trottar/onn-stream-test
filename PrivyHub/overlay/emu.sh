#!/usr/bin/env bash
# B291 / B293: the hub's Android emulator, headless, for proving the overlay library on Android.
#   emu.sh start | stop | adb <args...> | game-running
# Starts only while no game is running (the companion's active source). adb runs on its own server port
# (ANDROID_ADB_SERVER_PORT from env.sh) with mDNS off, and every command names the emulator's own serial.
set -euo pipefail
. "$HOME/privyhub_toolchains/env.sh"
SERIAL=emulator-5580
ADB="$HOME/Android/Sdk/platform-tools/adb"
game_running() {
  # B298: a game is the games plugin's `active` (the e3 check's game_active); the source runner as before. Unread = yes.
  g=$(curl -sS -m 5 http://localhost:8765/plugins/games/status 2>/dev/null | python3 -I -c \
    'import sys,json; s=json.load(sys.stdin); print("yes" if s.get("active") or s.get("paused") else "no")' 2>/dev/null || echo yes)
  r=$(curl -sS -m 5 http://localhost:8765/status 2>/dev/null | python3 -I -c \
    'import sys,json; s=json.load(sys.stdin).get("active_source") or {}; print("yes" if s.get("runner_running") or s.get("id") else "no")' 2>/dev/null || echo yes)
  [ "$g" = no ] && [ "$r" = no ] && echo no || echo yes
}
case "${1:-}" in
  game-running) game_running ;;
  start)
    [ "$(game_running)" = "no" ] || { echo "refused: a game is running"; exit 2; }
    ANDROID_HOME="$ANDROID_SDK_ROOT" "$ANDROID_SDK_ROOT/emulator/emulator" -avd privy34 -port 5580 -no-window -no-audio -no-boot-anim \
      -no-snapshot -accel on -gpu swiftshader_indirect -netfast > "$TMPDIR/emulator.log" 2>&1 &
    echo "started pid $!"
    timeout 300 "$ADB" -s "$SERIAL" wait-for-device || { echo "the emulator did not appear (see $TMPDIR/emulator.log)"; exit 4; }
    t0=$(date +%s)
    until [ "$("$ADB" -s "$SERIAL" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" = "1" ]; do
      sleep 2; [ $(( $(date +%s) - t0 )) -lt 600 ] || { echo "no boot in 10 minutes"; exit 3; }
    done
    echo "booted in $(( $(date +%s) - t0 )) s after adb saw it" ;;
  stop)
    # a clean power-off first (an abrupt kill loses what the guest has not yet written: B293's first restart lost a
    # fresh install); the kill only if it has not gone in 90 s. The match is anchored so it never finds a shell
    # whose command line merely names the emulator.
    running() { pgrep -f '^[^ ]*qemu-system[^ ]* -avd privy34 ' >/dev/null; }
    "$ADB" -s "$SERIAL" shell sync 2>/dev/null || true
    "$ADB" -s "$SERIAL" shell reboot -p 2>/dev/null || true
    for i in $(seq 1 90); do running || break; sleep 1; done
    if running; then "$ADB" -s "$SERIAL" emu kill 2>/dev/null || true; for i in $(seq 1 30); do running || break; sleep 1; done; fi
    running && echo "still running" || echo "stopped" ;;
  adb) shift; exec "$ADB" -s "$SERIAL" "$@" ;;
  *) echo "usage: emu.sh start|stop|adb ...|game-running"; exit 1 ;;
esac
