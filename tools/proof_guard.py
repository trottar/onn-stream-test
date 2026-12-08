#!/usr/bin/env python3
"""B397 (queue DG) — a proof stops itself. A tool for a proof's runner; no hub behaviour.

On 12-06 a proof's runner was cut off mid-run: its emulator played a movie for two hours unattended, three scripted
devices kept beating and the hub kept the proof's drop-in until a person restarted it. This guard, started by the
runner BEFORE its restart and run as the user (no sudo), ends the proof by itself when the runner goes silent for
10 minutes or the proof's limit passes.

    G=tools/proof_guard.py; D=~/<proof>_scratch/guard
    python3 $G start --dir $D --limit-min 120 --dropin <the proof drop-in> --pairings <paired_devices.json> \\
        --pairings-copy <the proof's copy>          # reads the last run's log first; refuses an unfinished teardown
    setsid nohup python3 $G watch --dir $D >> $D/guard.out 2>&1 < /dev/null &
    python3 $G register --dir $D --kind emulator --pid N --serial S --adb-port P
    python3 $G register --dir $D --kind pid --name sink1 --pid N      # every scripted device, sink, listener, watcher
    python3 $G register --dir $D --kind device --name "Proof switch"  # the proof's own device names (a game they own
                                                                      # is the proof's; any other owner is real)
    python3 $G register --dir $D --kind addr --own-addr A   # B413: the proof's own addresses (the emulator's, the
                                                            # scripted devices'); their movie reads are not a real device
                                                            # watching (also `start --own-addr A`, repeatable)
    python3 $G beat --dir $D                 # between steps; at least once a minute; exits 4 once the guard has fired
    python3 $G wait --dir $D --seconds 300   # a long wait that beats every 30 s; exits 4 once the guard has fired
    python3 $G end --dir $D                  # the proof's own end has run: the guard stops, changing nothing

When it fires (heartbeat older than 10 min, or the limit passed), in this order, each step once:
  1. the proof's game (owner one of the registered names) ended the ordinary way (the games plugin's stop);
  2. the emulator's movie stopped with its own stop key;
  3. the emulator ended (`adb emu kill`, then its registered process); 4. its adb server;
  5. every registered process (each checked by its start time, so a reused pid is never hit);
  6. the test pairings written back byte for byte from the copy, read back equal;
  7. the drop-in moved to ~/privyhub_dropins_off/; 8. daemon-reload;
  9. ONE restart of the companion, only when no real device plays a game or watches a movie (else it looks again
     every minute, and never cuts a real game or movie); none when the lines already equal the ones before the proof;
 10. the companion's PRIVYHUB_* lines read back against the count before the proof.
Every step is a row (UTC time, plain words) in <dir>/guard_actions.jsonl; a guard killed and started again reads it
first and never repeats a done step (a restart begun is never begun twice).

What it cannot stop: a hub that hangs or loses power (the guard is a process on it); a guard killed and not started
again; anything not registered; a real device's own game or movie (by design). It needs nothing from the outside, so a
hub cut off from the internet does not stop it. Addresses, serials, titles and ids are never written to its rows.

B413 (queue DH): the proof's own addresses are held only in the guard's state file (mode 0600, its own folder), never
in a row, a log or its printed output (a count only); a movie read from one of them is the proof's, not a real device
watching. A runner that beats or waits after the guard has fired gets exit 4 and stops by itself.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

SILENT_S = 600          # the runner silent for 10 minutes
FIRED_EXIT = 4          # B413: `beat` / `wait` once the guard has fired: the runner stops
LOOK_S = 60             # a real device playing or watching: look again every minute
TICK_S = 30             # the watch loop's own tick
MOVIE_QUIET_S = 180     # a real device's movie read in the last 3 minutes: it is watching
UNIT = "privyhub-companion"
HUB = "http://127.0.0.1:8765"
STEPS = ("stop_game", "stop_movie", "emulator", "adb_server", "processes", "pairings", "dropin", "daemon_reload",
         "restart", "lines")
PICTURE = (".png", ".jpg", ".jpeg", ".webp")


def _norm_addr(a: str) -> str:
    """B413: one spelling per address (an IPv4 seen through an IPv6 socket, brackets, case)."""
    a = a.strip().strip("[]").lower()
    return a[7:] if a.startswith("::ffff:") else a


def _ts(t: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(t)) + ".%03dZ" % (int(t * 1000) % 1000)


class Effects:
    """Every outside effect goes through here, so the tests can use fakes."""

    def __init__(self, movie_log: Path | None = None) -> None:
        self.movie_log = movie_log
        self._movie_pos: int | None = None
        self.own_addrs: set[str] = set()     # B413: the proof's own addresses, set by the guard from its state

    def now(self) -> float:
        return time.time()

    def sleep(self, s: float) -> None:
        time.sleep(s)

    def run(self, argv: list[str], timeout: float = 30.0) -> int:
        try:
            return subprocess.run(argv, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                  timeout=timeout).returncode
        except (OSError, subprocess.TimeoutExpired):
            return -1

    def games_status(self) -> dict | None:
        try:
            with urllib.request.urlopen(HUB + "/plugins/games/status", timeout=5) as r:
                return json.load(r)
        except Exception:
            return None

    def games_stop(self) -> bool:
        try:
            req = urllib.request.Request(HUB + "/plugins/games/stop", data=b"", method="POST")
            with urllib.request.urlopen(req, timeout=30) as r:
                return 200 <= r.status < 300
        except Exception:
            return False

    def proc_start(self, pid: int) -> str | None:
        """The process's start time (field 22 of /proc/<pid>/stat), or None when it is gone."""
        try:
            raw = Path(f"/proc/{pid}/stat").read_text()
        except OSError:
            return None
        return raw[raw.rindex(")") + 2:].split()[19]

    def kill(self, pid: int, sig: int) -> None:
        try:
            os.kill(pid, sig)
        except OSError:
            pass

    def companion_lines(self) -> list[str] | None:
        try:
            out = subprocess.run(["systemctl", "--user", "show", "-p", "MainPID", "--value", UNIT],
                                 capture_output=True, text=True, timeout=10).stdout.strip()
            env = Path(f"/proc/{int(out)}/environ").read_bytes().split(b"\0")
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return None
        return sorted({e.split(b"=", 1)[0].decode() for e in env if e.startswith(b"PRIVYHUB_")})

    def real_movie_reads(self) -> int:
        """New movie reads (not pictures) in the movie server's log from anything but this machine and the proof's own
        addresses (B413) since the last look. Counts only; no address is kept."""
        if self.movie_log is None or not self.movie_log.exists():
            return 0
        n = 0
        with open(self.movie_log, "rb") as f:
            if self._movie_pos is None or self._movie_pos > self.movie_log.stat().st_size:
                f.seek(0, 2)
                self._movie_pos = f.tell()
                return 0
            f.seek(self._movie_pos)
            for raw in f:
                line = raw.decode("utf-8", "replace")
                m = re.match(r'(\S+) - - \[[^\]]*\] "(GET|HEAD) (\S+)', line)
                if not m:
                    continue
                addr, path = m.group(1), m.group(3).lower()
                if "/box_art/" in path or "/thumb" in path or path.split("?")[0].endswith(PICTURE):
                    continue
                if addr.startswith("127.") or addr == "::1":
                    continue
                if _norm_addr(addr) in self.own_addrs:     # B413: the proof's own device, not a real one
                    continue
                n += 1
            self._movie_pos = f.tell()
        return n


class Guard:
    def __init__(self, d: Path, fx: Effects, home: Path | None = None) -> None:
        self.d = Path(d)
        self.fx = fx
        self.home = Path(home) if home else Path.home()
        self.state_p = self.d / "guard_state.json"
        self.log_p = self.d / "guard_actions.jsonl"
        self.beat_p = self.d / "heartbeat"
        self.end_p = self.d / "ended"
        self.stop_now_p = self.d / "stop_now"      # B406: the runner's own "stop now" (the outside lost > 5 min)
        self._last_real_movie: float | None = None

    # ---- the files ----
    def state(self) -> dict:
        return json.loads(self.state_p.read_text())

    def _save(self, st: dict) -> None:
        tmp = self.state_p.with_suffix(".tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)   # B413: it may hold the proof's addresses
        with os.fdopen(fd, "w") as f:
            f.write(json.dumps(st, indent=1, sort_keys=True))
        os.chmod(tmp, 0o600)
        os.replace(tmp, self.state_p)

    def row(self, step: str, status: str, said: str, **extra) -> None:
        r = {"t": _ts(self.fx.now()), "step": step, "status": status, "said": said}
        r.update(extra)
        with open(self.log_p, "a") as f:
            f.write(json.dumps(r, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def rows(self) -> list[dict]:
        if not self.log_p.exists():
            return []
        out = []
        for line in self.log_p.read_text().splitlines():
            try:
                out.append(json.loads(line))
            except ValueError:
                pass   # a row cut short by a power-off
        return out

    def fired(self) -> bool:
        """B413: the guard has fired (its rows say so); a runner still beating is late and must stop."""
        return any(r.get("step") == "fired" for r in self.rows())

    def done_steps(self) -> set[str]:
        return {r["step"] for r in self.rows() if r.get("status") == "done"}

    # ---- the runner's side ----
    def start(self, limit_min: float, dropin: str | None, pairings: str | None, pairings_copy: str | None,
              own_addrs: list[str] | None = None) -> int:
        self.d.mkdir(parents=True, exist_ok=True)
        prev = self.rows()
        if prev:
            fired = any(r["step"] == "fired" for r in prev)
            finished = any(r["step"] in ("teardown_done", "ended_normally") for r in prev)
            print(f"the last run's guard: {len(prev)} rows; fired={fired}; finished={finished}")
            for r in prev:
                print(f"  {r['t']} {r['step']} {r['status']}: {r['said']}")
            if fired and not finished:
                print("REFUSED: the last run's teardown did not finish; read its rows and finish it first "
                      "(watch --dir on the old folder resumes it)")
                return 2
            stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime(self.fx.now()))
            os.replace(self.log_p, self.d / f"guard_actions.{stamp}.jsonl")
            for p in (self.end_p, self.state_p, self.stop_now_p):
                if p.exists():
                    p.unlink()
        lines = self.fx.companion_lines()
        now = self.fx.now()
        st = {"limit_at": now + limit_min * 60, "started_at": now, "lines_before": lines,
              "dropin": dropin, "pairings": pairings, "pairings_copy": pairings_copy,
              "emulator": None, "pids": [], "devices": [], "restart_begun": False, "guard_pid": None,
              "own_addrs": sorted({_norm_addr(a) for a in (own_addrs or []) if a.strip()})}
        self._save(st)
        self.beat()
        self.row("start", "done", f"guard set: limit {limit_min:g} min; the companion's lines before: "
                 f"{len(lines) if lines is not None else 'unread'}; the proof's own addresses: {len(st['own_addrs'])}")
        return 0

    def register(self, kind: str, name: str | None, pid: int | None, serial: str | None,
                 adb_port: int | None, own_addr: str | None = None) -> int:
        st = self.state()
        if kind == "emulator":
            st["emulator"] = {"pid": pid, "start": self.fx.proc_start(pid) if pid else None,
                              "serial": serial, "adb_port": adb_port}
            said = "the emulator registered"
        elif kind == "pid":
            st["pids"].append({"name": name, "pid": pid, "start": self.fx.proc_start(pid)})
            said = f"process registered: {name}"
        elif kind == "device":
            st["devices"].append(name)
            said = "a proof device name registered"
        elif kind == "addr":                         # B413: held in the state only; the row says a count
            if not own_addr or not own_addr.strip():
                raise SystemExit("register --kind addr needs --own-addr")
            st["own_addrs"] = sorted(set(st.get("own_addrs") or []) | {_norm_addr(own_addr)})
            said = f"a proof address registered ({len(st['own_addrs'])} in all)"
        else:
            raise SystemExit(f"unknown kind {kind}")
        self._save(st)
        self.row("register", "done", said)
        return 0

    def beat(self) -> None:
        self.beat_p.write_text(_ts(self.fx.now()) + "\n")
        os.utime(self.beat_p, (self.fx.now(), self.fx.now()))

    def wait(self, seconds: float) -> bool:
        """Beats every 30 s; False (and at once) when the guard has fired (B413): the runner stops."""
        end = self.fx.now() + seconds
        while True:
            if self.fired():
                return False
            self.beat()
            left = end - self.fx.now()
            if left <= 0:
                return True
            self.fx.sleep(min(30.0, left))

    def end(self) -> None:
        self.end_p.write_text(_ts(self.fx.now()) + "\n")

    # ---- the guard's side ----
    def why_fire(self) -> str | None:
        st = self.state()
        now = self.fx.now()
        try:
            age = now - self.beat_p.stat().st_mtime
        except OSError:
            age = float("inf")
        if age > SILENT_S:
            return f"the runner silent for {int(age // 60)} min"
        if now > st["limit_at"]:
            return "the proof's limit passed"
        if self.stop_now_p.exists():
            return "the runner asked to stop now"
        return None

    def stop_now(self, why: str) -> None:
        """B406: the runner asks the guard to end the proof at its next tick (e.g. the outside lost for more than 5
        minutes), by the guard's own steps, as a silent runner would."""
        self.stop_now_p.write_text(_ts(self.fx.now()) + " " + why[:80] + "\n")

    def real_device_busy(self) -> str | None:
        """'playing' / 'watching' / None. A game whose owner is not one of the proof's names is a real device's; an
        unreadable status counts as busy (never restart blind)."""
        st = self.state()
        self.fx.own_addrs = set(st.get("own_addrs") or [])     # B413: the proof's own reads are not a real device's
        n = self.fx.real_movie_reads()
        if n:
            self._last_real_movie = self.fx.now()
        g = self.fx.games_status()
        if g is None:
            return "unread"
        owner = (g.get("cast") or {}).get("owner_name")
        if (g.get("active") or g.get("paused")) and owner not in st["devices"]:
            return "playing"
        if self._last_real_movie is not None and self.fx.now() - self._last_real_movie < MOVIE_QUIET_S:
            return "watching"
        return None

    def watch(self, max_ticks: int | None = None) -> str:
        st = self.state()
        st["guard_pid"] = os.getpid()
        self._save(st)
        self.real_device_busy()   # sets the movie log's place
        resumed = any(r["step"] == "fired" for r in self.rows())
        if resumed:
            self.row("resume", "done", "the guard started again; it picks up from its rows")
            return self.teardown("resumed")
        ticks = 0
        while True:
            if self.end_p.exists():
                self.row("ended_normally", "done", "the proof ended itself; the guard changed nothing")
                return "ended"
            why = self.why_fire()
            if why:
                return self.teardown(why)
            ticks += 1
            if max_ticks is not None and ticks >= max_ticks:
                return "watching"
            self.fx.sleep(TICK_S)

    def teardown(self, why: str) -> str:
        if not any(r["step"] == "fired" for r in self.rows()):
            self.row("fired", "done", f"ending the proof: {why}")
        done = self.done_steps()
        for step in STEPS:
            if step in done:
                continue
            getattr(self, "_step_" + step)()
        self.row("teardown_done", "done", "the proof is ended")
        return "torn_down"

    def _step_stop_game(self) -> None:
        st = self.state()
        g = self.fx.games_status()
        owner = (g.get("cast") or {}).get("owner_name") if g else None
        if g and (g.get("active") or g.get("paused")) and owner in st["devices"]:
            ok = self.fx.games_stop()
            self.row("stop_game", "done", "the proof's game ended the ordinary way (stop)" if ok
                     else "the proof's game: the stop call failed; the restart will end it")
        elif g and (g.get("active") or g.get("paused")):
            self.row("stop_game", "done", "a game is up that is not the proof's: left alone")
        else:
            self.row("stop_game", "done", "no game up" if g else "the games status could not be read; nothing ended")

    def _adb(self, *args: str) -> int:
        e = self.state()["emulator"]
        argv = ["adb"]
        if e.get("adb_port"):
            argv += ["-P", str(e["adb_port"])]
        if e.get("serial"):
            argv += ["-s", e["serial"]]
        return self.fx.run(argv + list(args))

    def _step_stop_movie(self) -> None:
        if not self.state()["emulator"]:
            self.row("stop_movie", "done", "no emulator registered")
            return
        rc = self._adb("shell", "input", "keyevent", "KEYCODE_MEDIA_STOP")
        self.row("stop_movie", "done", "the emulator's movie sent its stop key" if rc == 0
                 else "the emulator did not take the stop key; it ends with the emulator")

    def _gone(self, pid: int, start: str | None) -> bool:
        s = self.fx.proc_start(pid)
        return s is None or (start is not None and s != start)

    def _end_proc(self, pid: int, start: str | None) -> str:
        if self._gone(pid, start):
            return "already gone"
        self.fx.kill(pid, signal.SIGTERM)
        for _ in range(10):
            if self._gone(pid, start):
                return "ended"
            self.fx.sleep(1)
        self.fx.kill(pid, signal.SIGKILL)
        self.fx.sleep(1)
        return "ended (forced)" if self._gone(pid, start) else "STILL RUNNING"

    def _step_emulator(self) -> None:
        e = self.state()["emulator"]
        if not e:
            self.row("emulator", "done", "no emulator registered")
            return
        self._adb("emu", "kill")
        how = "asked to power off"
        if e.get("pid"):
            for _ in range(30):
                if self._gone(e["pid"], e.get("start")):
                    break
                self.fx.sleep(1)
            how += "; " + self._end_proc(e["pid"], e.get("start"))
        self.row("emulator", "done", "the emulator " + how)

    def _step_adb_server(self) -> None:
        e = self.state()["emulator"]
        if not e or not e.get("adb_port"):
            self.row("adb_server", "done", "no adb server of the proof's registered")
            return
        rc = self.fx.run(["adb", "-P", str(e["adb_port"]), "kill-server"])
        self.row("adb_server", "done", "the emulator's own adb server ended" if rc == 0
                 else "the emulator's adb server was not running")

    def _step_processes(self) -> None:
        said = [f"{p['name']} {self._end_proc(p['pid'], p['start'])}" for p in self.state()["pids"]]
        self.row("processes", "done", "; ".join(said) if said else "none registered")

    def _step_pairings(self) -> None:
        st = self.state()
        if not st.get("pairings") or not st.get("pairings_copy"):
            self.row("pairings", "done", "no pairing copy registered")
            return
        live, copy = Path(st["pairings"]), Path(st["pairings_copy"])
        want = copy.read_bytes()
        if live.exists() and live.read_bytes() == want:
            self.row("pairings", "done", "the pairings already equal the proof's copy")
            return
        with open(live, "r+b" if live.exists() else "wb") as f:   # written in place, not renamed over
            f.seek(0)
            f.write(want)
            f.truncate()
            f.flush()
            os.fsync(f.fileno())
        same = live.read_bytes() == want
        self.row("pairings", "done" if same else "failed",
                 "the test pairings removed: the file written back from the copy, read back equal" if same
                 else "the pairings file did NOT read back equal to the copy")

    def _step_dropin(self) -> None:
        st = self.state()
        src = Path(st["dropin"]) if st.get("dropin") else None
        if not src or not src.exists():
            self.row("dropin", "done", "the proof drop-in is not in place")
            return
        off = self.home / "privyhub_dropins_off"
        off.mkdir(parents=True, exist_ok=True)
        dst = off / (src.name + "." + time.strftime("%Y-%m-%dT%H%M%SZ", time.gmtime(self.fx.now())))
        shutil.move(str(src), str(dst))
        self.row("dropin", "done", f"the proof drop-in moved to ~/privyhub_dropins_off/{dst.name}")

    def _step_daemon_reload(self) -> None:
        rc = self.fx.run(["systemctl", "--user", "daemon-reload"])
        self.row("daemon_reload", "done", "daemon-reload" + ("" if rc == 0 else f" (exit {rc})"))

    def _step_restart(self) -> None:
        st = self.state()
        if st.get("restart_begun"):
            self.row("restart", "done", "a restart was already begun by this guard before it stopped; not repeated")
            return
        before = st.get("lines_before")
        if before is not None and self.fx.companion_lines() == before:
            self.row("restart", "done", "the companion already runs the lines it had before the proof; no restart")
            return
        busy = self.real_device_busy()
        while busy:
            self.row("restart_wait", "waiting", f"a real device is {busy}: no restart; looking again in a minute")
            self.fx.sleep(LOOK_S)
            busy = self.real_device_busy()
        st = self.state()
        st["restart_begun"] = True
        self._save(st)
        rc = self.fx.run(["systemctl", "--user", "restart", UNIT], timeout=120)
        self.row("restart", "done", "one restart of the companion, nobody real playing or watching"
                 + ("" if rc == 0 else f" (exit {rc})"))

    def _step_lines(self) -> None:
        before = self.state().get("lines_before")
        now = None
        for _ in range(60):
            now = self.fx.companion_lines()
            if now is not None:
                break
            self.fx.sleep(1)
        if now is None:
            self.row("lines", "failed", "the companion's lines could not be read back")
            return
        same = before is not None and now == before
        self.row("lines", "done", f"the companion's lines read back: {len(now)}"
                 + (f" (before the proof: {len(before)}); the same names: {'yes' if same else 'NO'}"
                    if before is not None else ""), count=len(now), same=same)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["start", "register", "beat", "wait", "end", "watch", "rows", "stop-now"])
    ap.add_argument("--dir", required=True)
    ap.add_argument("--limit-min", type=float, default=120)
    ap.add_argument("--dropin")
    ap.add_argument("--pairings")
    ap.add_argument("--pairings-copy")
    ap.add_argument("--kind", choices=["emulator", "pid", "device", "addr"])
    ap.add_argument("--name")
    ap.add_argument("--pid", type=int)
    ap.add_argument("--serial")
    ap.add_argument("--adb-port", type=int)
    ap.add_argument("--own-addr", action="append", default=[])   # B413: start (repeatable) or register --kind addr
    ap.add_argument("--seconds", type=float, default=0)
    ap.add_argument("--movie-log", default=str(Path(__file__).resolve().parents[1] / "logs" / "server.log"))
    a = ap.parse_args(argv)
    g = Guard(Path(a.dir).expanduser(), Effects(Path(a.movie_log)))
    if a.cmd == "start":
        return g.start(a.limit_min, a.dropin, a.pairings, a.pairings_copy, a.own_addr)
    if a.cmd == "register":
        if a.kind == "addr" and len(a.own_addr) != 1:
            print("register --kind addr takes one --own-addr", file=sys.stderr)
            return 2
        return g.register(a.kind, a.name, a.pid, a.serial, a.adb_port, a.own_addr[0] if a.own_addr else None)
    if a.cmd == "beat":
        if g.fired():                              # B413: a late runner stops by itself
            print("the guard has fired: the proof is ended by the guard; stop", file=sys.stderr)
            return FIRED_EXIT
        g.beat()
        pid = g.state().get("guard_pid")
        if pid and g.fx.proc_start(pid) is None:
            print("the guard is not running: start it again (watch)", file=sys.stderr)
            return 3
        return 0
    if a.cmd == "wait":
        if not g.wait(a.seconds):
            print("the guard has fired: the proof is ended by the guard; stop", file=sys.stderr)
            return FIRED_EXIT
        return 0
    if a.cmd == "end":
        g.end()
        return 0
    if a.cmd == "stop-now":                       # B406: the outside lost: end the proof now, by the guard's steps
        g.stop_now("the outside lost")
        return 0
    if a.cmd == "rows":
        for r in g.rows():
            print(json.dumps(r, sort_keys=True))
        return 0
    print(g.watch())
    return 0


if __name__ == "__main__":
    sys.exit(main())
