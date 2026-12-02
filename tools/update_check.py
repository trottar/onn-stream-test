#!/usr/bin/env python3
"""B283 / B284 -- what needs updating, checked by the hub itself. It only reads; it never installs.

  python3 tools/update_check.py full     (every item: installed, newest published, security or not, how learnt,
                                          what the update could break and what to run after; the table written to
                                          logs/update_check/full_<UTC date>.md and printed)
  python3 tools/update_check.py daily    (the catch-up's part: the Opal's radio faults since the last read, the one
                                          line when something waits, the full table when the last is 7 days old)
  python3 tools/update_check.py faults   (B284 alone: the Opal's radio fault lines since the last read)

THE READS (no sudo, nothing written anywhere but logs/update_check/ and one proposal row):
  the Opal       over the hub's existing key (`ssh opal`), read-only commands: its firmware version and date, its
                 base system, its log's radio fault lines. The maker's published list: firmware-api.gl-inet.com.
  the hub        `apt-get -s dist-upgrade` (a simulation; no lock, no root) from the package lists as they are: the
                 lists' own dates say how old they are (only root refreshes them); /run/reboot-required; the kernel
                 running against the newest in /boot; fwupd's waiting updates if it is installed; whether automatic
                 updates are on (unattended-upgrades installed and APT::Periodic set).
  the stream     the emulators (the files the companion's emulators.json names), ffmpeg, the VA-API driver, the
                 overlay client, Python and the companion's own packages (Debian's: Debian's security list is
                 their advisory list), the JDK, the Android build's pins. Newest published: apt's candidate for a
                 Debian package; the project's own release feed for the rest.
  the clients    the app's version on each device as the hub last saw it (heartbeat, else the session table)
                 against the newest build kept; each device's Android security patch date from
                 logs/update_check/devices.json (a read written by hand; this tool runs no adb).

Records hold no address, MAC, SSID, endpoint, serial, pad id, title, game id or game path: every Opal line is
masked on the hub before it is parsed or kept.

B284: each daily read appends the radio firmware's fault lines not seen before to logs/update_check/opal_faults.jsonl
(git-ignored by `logs/`), each placed on the hub's clock by the Opal's boot time and its kernel stamp, and notes the
read in opal_reads.jsonl (what span of the Opal's log it covered). session_review's ingest counts them into each
new row's `opal_faults` (None where no read covered the session).
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "privyhub-update-check"
OPAL_SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "opal"]
OPAL_MODEL_DEFAULT = "sft1200"           # the Opal (GL-SFT1200); its board name says so where it can be read
OPAL_API = "https://firmware-api.gl-inet.com/cloud-api/model/info?model=%s&type=release"
LISTS_STALE_DAYS = 7
WEEK_S = 7 * 86400
FAULT_RE = re.compile(r"ASSERT|DMA_DEAD|firmware (crash|reset)|fw (crash|reset)", re.I)

# What an update could break, and what to run after it (written beside every row of the full table).
AFTER_STREAM = ("check the stream after: one short stream on the onn, then the encoder suites "
                "(tests/encoder_rc, tests/keyframe_request, tests/b276_source_rate)")
BREAKS = {
    "kernel": "carries the GPU driver the encoder runs on and the network; a restart; " + AFTER_STREAM,
    "graphics": "Mesa / libva carry the encoder (the profile's bars); " + AFTER_STREAM,
    "ffmpeg": "the encoder itself; " + AFTER_STREAM,
    "opal": "keep settings on; the hub's key and the onn's fixed address live there. After: `ssh opal true` from "
            "the hub, the onn back on its address (the catch-up's air line), `update_check.py full`",
    "emulator": "a newer emulator can change timing, saves or controller maps; after: one game per system that "
                "uses it, SAVE / LOAD once",
    "overlay": "the remote path (Tailscale); after: one remote stream",
    "python": "the companion and the tools; after: restart the companion (your hand), the companion's suites",
    "jdk": "the Android build only; after: one build, nothing on the devices changes",
    "android-dep": "the app's build only; after: a build and the app's checks; a new APK is your hand",
    "client": "the app on the device; a new build is installed by your hand",
    "android-os": "the device maker's update; after: one stream, adb trust may need the box again",
    "packages": "most are not on the stream's path; a restart if the kernel or libc is in them",
    "firmware": "device firmware (fwupd); a restart; " + AFTER_STREAM,
    "overlay-build": "the app's overlay library only (B286/B287): rebuild the .aar outside the tree, re-pin its "
                     "hash, then a build for session A; nothing on the hub's stream",
}


# --------------------------------------------------------------------------------------------- small helpers
def iso(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def ts(s):
    if not s:
        return None
    s = str(s).replace("Z", "+00:00")
    try:
        import datetime as _dt
        d = _dt.datetime.fromisoformat(s)
        if d.tzinfo is None:
            d = d.replace(tzinfo=_dt.timezone.utc)
        return d.timestamp()
    except ValueError:
        return None


MAC_RE = re.compile(r"\b([0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}\b")
IP_RE = re.compile(r"\b(\d{1,3}\.){3}\d{1,3}\b")
IP6_RE = re.compile(r"\b([0-9a-fA-F]{1,4}:){3,7}[0-9a-fA-F]{1,4}\b")


def mask(text):
    """Every MAC and address out, before anything is parsed or kept."""
    if text is None:
        return None
    text = MAC_RE.sub("<mac>", text)
    text = IP6_RE.sub("<ip6>", text)
    return IP_RE.sub("<ip>", text)


def run(cmd, timeout=60):
    """A read: the command's stdout, or None if it is not there or failed to start."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           env=dict(os.environ, LC_ALL="C", LANG="C"))
        return p.stdout + (p.stderr if p.returncode and not p.stdout else "")
    except (OSError, subprocess.SubprocessError):
        return None


def fetch(url, timeout=15):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", "replace")
    except Exception:
        return None


def vkey(v):
    """A version as a tuple to compare (digits as numbers, other runs as text)."""
    parts = re.findall(r"\d+|[a-zA-Z]+", str(v or ""))
    return tuple((0, int(p)) if p.isdigit() else (-1, p) for p in parts)


def newer(a, b):
    """True when b is a newer version than a (both known)."""
    return bool(a) and bool(b) and vkey(b) > vkey(a)


def jsonl(path):
    try:
        with open(path) as fh:
            for line in fh:
                line = line.strip()
                if line.startswith("{"):
                    try:
                        yield json.loads(line)
                    except ValueError:
                        pass
    except OSError:
        return


class Ctx:
    """Where things are and how they are read. Tests give made-up runners and folders; nothing on the network."""

    def __init__(self, repo=REPO, runner=run, fetcher=fetch, now=None, opal=True, net=True, root="/", toolchains=None):
        self.repo = repo
        # B286: the overlay's build tools (outside the repo); a test's made-up root has none unless it gives one
        self.toolchains = toolchains or (os.path.join(os.path.expanduser("~"), "privyhub_toolchains") if root == "/"
                                         else os.path.join(root, "privyhub_toolchains"))
        self.run = runner
        self.fetch = fetcher if net else (lambda url, timeout=15: None)
        self.now = now or time.time()
        self.opal = opal
        self.net = net
        self.root = root
        self.dir = os.path.join(repo, "logs", "update_check")
        self.table = os.path.join(repo, "logs", "session_review", "sessions.jsonl")
        self.proposals = os.path.join(repo, "logs", "session_review", "proposals.jsonl")

    def p(self, path):
        return os.path.join(self.root, path.lstrip("/"))

    def opal_run(self, script, timeout=40):
        if not self.opal:
            return None
        return mask(self.run(OPAL_SSH + [script], timeout))


# ------------------------------------------------------------------------------------------------- readers
def parse_apt_sim(text):
    """`apt-get -s dist-upgrade` -> [{"pkg", "from", "to", "origin", "security"}] (Inst lines only)."""
    out = []
    for line in (text or "").splitlines():
        m = re.match(r"^Inst (\S+) (?:\[([^\]]+)\] )?\((\S+) (.+?) \[[^\]]+\]\)", line)
        if not m:
            continue
        origin = m.group(4)
        out.append({"pkg": m.group(1), "from": m.group(2), "to": m.group(3), "origin": origin,
                    "security": bool(re.search(r"securi", origin, re.I))})
    return out


def lists_dates(lists_dir):
    """The package lists' own dates (each InRelease's Date:), per suite: {suite: epoch}."""
    out = {}
    for f in glob.glob(os.path.join(lists_dir, "*InRelease")):
        suite = os.path.basename(f).replace("_InRelease", "")
        try:
            with open(f, errors="replace") as fh:
                for line in fh:
                    if line.startswith("Date:"):
                        import email.utils
                        d = email.utils.parsedate_to_datetime(line[5:].strip())
                        out[suite] = d.timestamp()
                        break
        except (OSError, TypeError, ValueError):
            continue
    return out


def kernels(boot_dir, running):
    vs = sorted((os.path.basename(f)[len("vmlinuz-"):] for f in glob.glob(os.path.join(boot_dir, "vmlinuz-*"))), key=vkey)
    return {"running": running, "newest_installed": vs[-1] if vs else None,
            "restart_for_kernel": bool(vs) and running != vs[-1] and newer(running, vs[-1])}


def parse_apt_config(text):
    vals = {}
    for line in (text or "").splitlines():
        m = re.match(r'^(APT::Periodic::[\w-]+) "([^"]*)";', line)
        if m:
            vals[m.group(1)] = m.group(2)
    return vals


def auto_updates(ctx):
    have = ctx.run(["dpkg-query", "-W", "-f=${Status}", "unattended-upgrades"]) or ""
    installed = "install ok installed" in have
    per = parse_apt_config(ctx.run(["apt-config", "dump"]))
    lists = per.get("APT::Periodic::Update-Package-Lists", "0") not in ("", "0")
    unatt = per.get("APT::Periodic::Unattended-Upgrade", "0") not in ("", "0")
    on = installed and lists and unatt
    how = ("on: unattended-upgrades installed, the lists refreshed and security installed daily by apt's timers" if on
           else "off: unattended-upgrades %s; APT::Periodic::Update-Package-Lists %s; APT::Periodic::Unattended-Upgrade %s"
           % ("installed" if installed else "not installed", "set" if lists else "not set", "set" if unatt else "not set"))
    return {"on": on, "how": how, "lists_refreshed_by_timer": lists}


def fwupd(ctx):
    if not ctx.run(["sh", "-c", "command -v fwupdmgr"]):
        return {"installed": False, "waiting": None, "how": "fwupd is not installed"}
    txt = ctx.run(["fwupdmgr", "get-updates", "--json", "--no-unreported-check", "--no-metadata-check"], 60) or ""
    try:
        d = json.loads(txt[txt.index("{"):])
        n = sum(len(dev.get("Releases") or []) for dev in d.get("Devices") or [])
    except ValueError:
        n = None
    return {"installed": True, "waiting": n, "how": "fwupdmgr get-updates (no metadata refresh)"}


def hub_linux(ctx):
    sim = parse_apt_sim(ctx.run(["apt-get", "-s", "-o", "Debug::NoLocking=1", "dist-upgrade"], 120))
    dates = lists_dates(ctx.p("/var/lib/apt/lists"))
    sec_dates = [v for k, v in dates.items() if "security" in k]
    newest_sec = max(sec_dates) if sec_dates else None
    oldest_main = min(dates.values()) if dates else None
    rr = ctx.p("/run/reboot-required")
    pkgs = []
    try:
        with open(rr + ".pkgs") as fh:
            pkgs = sorted({x.strip() for x in fh if x.strip()})
    except OSError:
        pass
    k = kernels(ctx.p("/boot"), (ctx.run(["uname", "-r"]) or "").strip() or None)
    kernel_waiting = [x for x in sim if x["pkg"].startswith("linux-image-")]
    return {"waiting": len(sim), "security": sum(1 for x in sim if x["security"]),
            "security_pkgs": sorted(x["pkg"] for x in sim if x["security"]), "packages": sim,
            "lists_security_date": newest_sec, "lists_days_old": None if newest_sec is None else int((ctx.now - newest_sec) // 86400),
            "lists_oldest": oldest_main,
            "restart_waiting": os.path.exists(rr) or k["restart_for_kernel"], "restart_why": pkgs or (["the kernel"] if k["restart_for_kernel"] else []),
            "kernel": k, "kernel_waiting": kernel_waiting[0]["to"] if kernel_waiting else None,
            "fwupd": fwupd(ctx), "auto": auto_updates(ctx)}


# ------------------------------------------------------------------------------------------------- the Opal
OPAL_READ = ("for f in /etc/glversion /etc/version.date /tmp/sysinfo/board_name /tmp/sysinfo/model; do "
             "[ -f $f ] && echo \"$f=$(cat $f)\"; done; grep -E 'DISTRIB_(RELEASE|TARGET)' /etc/openwrt_release; "
             "echo kernel=$(uname -r); echo now=$(date +%s); echo uptime=$(cut -d' ' -f1 /proc/uptime)")


def parse_opal(text):
    v = {}
    for line in (text or "").splitlines():
        if "=" in line:
            k, _, val = line.partition("=")
            v[k.strip()] = val.strip().strip("'")
    if not v.get("/etc/glversion"):
        return None
    board = (v.get("/tmp/sysinfo/board_name") or "").lower()
    model = OPAL_MODEL_DEFAULT
    m = re.search(r"(sft\d+|[a-z]{2,3}\d{3,4}[a-z]?)", board.replace("gl-", "").replace(",", " "))
    if m:
        model = m.group(1)
    try:
        boot = float(v["now"]) - float(v["uptime"])
    except (KeyError, ValueError):
        boot = None
    return {"version": v.get("/etc/glversion"), "date": v.get("/etc/version.date"), "model": model,
            "base": "%s, target %s, kernel %s" % (v.get("DISTRIB_RELEASE") or "?", v.get("DISTRIB_TARGET") or "?", v.get("kernel") or "?"),
            "kernel": v.get("kernel"), "opal_now": float(v["now"]) if v.get("now") else None, "boot": boot}


def parse_maker_list(text):
    """firmware-api's model info -> the newest release: version, release time, whether its notes name a security fix."""
    try:
        d = json.loads(text)
    except (TypeError, ValueError):
        return None
    rel = [x for x in d.get("info") or [] if str(x.get("stage", "")).upper() in ("RELEASE", "STABLE")]
    if not rel:
        return None
    best = max(rel, key=lambda x: vkey(x.get("version")))
    note = re.sub(r"<[^>]+>", " ", best.get("release_note") or "")
    sec = bool(re.search(r"vulnerab|security|CVE-", note, re.I))
    return {"version": best.get("version"), "released": best.get("release_time"), "security": sec,
            "note": " ".join(note.split())[:300]}


def kernel_age(k):
    """The Opal's base said plainly: the kernel series and when its upstream support ended (known series only)."""
    eol = {"4.14": "January 2024", "4.19": "December 2024", "5.4": "December 2025", "5.10": "December 2026"}
    m = re.match(r"(\d+\.\d+)", k or "")
    if not m:
        return None
    s = m.group(1)
    return ("Linux %s, whose upstream support ended %s; the maker patches it itself" % (s, eol[s])) if s in eol else ("Linux %s" % s)


def opal(ctx):
    me = parse_opal(ctx.opal_run(OPAL_READ))
    if not me:
        return {"read": False, "why": "the Opal did not answer over the hub's key" if ctx.opal else "not read (--no-opal)"}
    pub = parse_maker_list(ctx.fetch(OPAL_API % me["model"]))
    me.update({"read": True, "published": pub, "base_age": kernel_age(me["kernel"]),
               "waiting": bool(pub and newer(me["version"], pub["version"]))})
    return me


# ----------------------------------------------------------------------------------- B284: the radio's faults
LOGREAD_RE = re.compile(r"^\w{3} \w{3} +\d+ \d\d:\d\d:\d\d \d{4} kern\.\w+ kernel: \[ *(\d+\.\d+)\] (.*)$")
FAULT_READ = "echo now=$(date +%s); echo uptime=$(cut -d' ' -f1 /proc/uptime); logread"


def parse_faults(text, hub_now):
    """The Opal's log -> (faults, read): each fault placed on the hub's clock by the Opal's boot (its now less its
    uptime, corrected by the two clocks' difference) plus its kernel stamp; the read says what span the log held."""
    now = up = None
    first = None
    out = []
    for line in (text or "").splitlines():
        if line.startswith("now="):
            now = float(line[4:] or 0)
            continue
        if line.startswith("uptime="):
            up = float(line[7:] or 0)
            continue
        m = LOGREAD_RE.match(line)
        if not m:
            continue
        stamp = float(m.group(1))
        if first is None:
            first = stamp
        if FAULT_RE.search(m.group(2)):
            out.append((stamp, mask(m.group(2))[:160]))
    if now is None or up is None:
        return None, None
    skew = hub_now - now                       # the hub's clock less the Opal's, at the read
    boot = now - up + skew
    faults = [{"at_utc": iso(boot + s), "boot_utc": iso(boot), "opal_boot_s": round(now - up, 1), "kernel_s": s, "line": msg}
              for s, msg in out]
    read = {"at_utc": iso(hub_now), "boot_utc": iso(boot), "log_from_utc": iso(boot + first) if first is not None else iso(hub_now),
            "clock_skew_s": round(skew, 1), "faults_in_log": len(out)}
    return faults, read


# B280 read these from the Opal's log on 12-02 02:4xZ, before the firmware update's restart cleared it (its record,
# docs/memory/evidence/B280_OPAL_RADIO_2026-12-02.md, placed them on the hub's clock); kept once, marked as such.
B280_FAULTS = ("2026-11-30T18:47:47Z", "2026-11-30T21:21:09Z", "2026-11-30T21:21:27Z", "2026-11-30T21:24:39Z",
               "2026-11-30T21:24:40Z", "2026-11-30T21:36:39Z", "2026-11-30T21:38:03Z")
B280_LINE = "lmac[1] ASSERT (NXMAC_AC_1_TX_DMA_DEAD_BIT), as the B280 record gives it"


def record_faults():
    return [{"at_utc": t, "boot_utc": "record:B280", "kernel_s": ts(t), "line": B280_LINE,
             "source": "the B280 record (the Opal's log before its 2026-12-02 restart)"} for t in B280_FAULTS]


def same_fault(a, b):
    """One line seen by two reads: the same kernel stamp in the same boot (the Opal's own boot time, which moves
    by a second or so between reads); a record's faults by their time."""
    if a.get("opal_boot_s") is None or b.get("opal_boot_s") is None:
        return a.get("at_utc") == b.get("at_utc") and a.get("line") == b.get("line")
    return (abs(float(a["opal_boot_s"]) - float(b["opal_boot_s"])) <= 120
            and abs(float(a["kernel_s"]) - float(b["kernel_s"])) < 0.001)


def sessions(ctx):
    return [r for r in jsonl(ctx.table) if r.get("start_utc") and r.get("end_utc")]


def session_of(rows, t):
    for r in rows:
        a, b = ts(r["start_utc"]), ts(r["end_utc"])
        if a is not None and b is not None and a <= t <= b:
            return r
    return None


def read_faults(ctx, write=True, extra=()):
    """B284: read the log, append the faults not kept before. Returns (new faults, the read) or (None, None)."""
    hub_now = ctx.now
    faults, read = parse_faults(ctx.opal_run(FAULT_READ, 60), hub_now)
    if read is None:
        return None, None
    faults = list(faults) + list(extra)
    path = os.path.join(ctx.dir, "opal_faults.jsonl")
    have = list(jsonl(path))
    rows = sessions(ctx)
    new = []
    for f in faults:
        if any(same_fault(f, h) for h in have):
            continue
        have.append(f)
        s = session_of(rows, ts(f["at_utc"]))
        f = dict(f, schema="privyhub_opal_fault_v1", session=s["id"] if s else None,
                 session_played=s.get("played") if s else None, source=f.get("source", "logread"))
        new.append(f)
    if write:
        os.makedirs(ctx.dir, exist_ok=True)
        with open(path, "a") as fh:
            for f in new:
                fh.write(json.dumps(f, sort_keys=True) + "\n")
        with open(os.path.join(ctx.dir, "opal_reads.jsonl"), "a") as fh:
            fh.write(json.dumps(dict(read, schema="privyhub_opal_read_v1", new=len(new)), sort_keys=True) + "\n")
    return new, read


def faults_in(repo, start, end):
    """session_review's ingest: the Opal's radio faults kept for [start, end] (epoch), or None when no read covered
    that span (the Opal's log is cleared by its restarts and holds about a week)."""
    d = os.path.join(repo, "logs", "update_check")
    reads = list(jsonl(os.path.join(d, "opal_reads.jsonl")))
    covered = any((ts(r.get("log_from_utc")) or 9e18) <= start and (ts(r.get("at_utc")) or 0) >= end for r in reads)
    n = sum(1 for f in jsonl(os.path.join(d, "opal_faults.jsonl")) if start <= (ts(f.get("at_utc")) or -1) <= end)
    if n:
        return n
    return 0 if covered else None


def faults_line(new):
    """The catch-up's words: per session, "the Opal's radio faulted N times in <session>"; outside play apart."""
    if not new:
        return None
    by = {}
    for f in new:
        by[f.get("session") or ""] = by.get(f.get("session") or "", 0) + 1
    parts = []
    for s in sorted(by, key=lambda x: (x == "", x)):
        n = by[s]
        parts.append("the Opal's radio faulted %d time%s %s" % (n, "" if n == 1 else "s", ("in " + s) if s else "outside any session"))
    return "; ".join(parts)


# ------------------------------------------------------------------------------------------- the stream's stack
def first_match(text, rx):
    m = re.search(rx, text or "", re.M)
    return m.group(1) if m else None


def dpkg_versions(ctx, pkgs):
    txt = ctx.run(["dpkg-query", "-W", "-f=${Package} ${Version}\\n"] + list(pkgs)) or ""
    out = {}
    for line in txt.splitlines():
        p = line.split()
        if len(p) == 2:
            out[p[0].split(":")[0]] = p[1]
    return out


def github_latest(ctx, repo):
    try:
        return json.loads(ctx.fetch("https://api.github.com/repos/%s/releases/latest" % repo) or "").get("tag_name")
    except (TypeError, ValueError, AttributeError):
        return None


def maven_latest(ctx, group, artifact):
    base = "https://dl.google.com/android/maven2/" if group.startswith(("androidx", "com.android", "com.google.android")) \
        else "https://repo1.maven.org/maven2/"
    txt = ctx.fetch(base + group.replace(".", "/") + "/" + artifact + "/maven-metadata.xml")
    vs = re.findall(r"<version>([^<]+)</version>", txt or "")
    stable = [v for v in vs if not re.search(r"alpha|beta|rc|dev|snapshot", v, re.I)]
    return max(stable, key=vkey) if stable else None


def android_pins(repo):
    """The Android build's pins as its files write them: [(name, group, artifact, version)]."""
    out = []
    toml = os.path.join(repo, "PrivyHub", "gradle", "libs.versions.toml")
    try:
        text = open(toml).read()
    except OSError:
        return out
    vers = dict(re.findall(r'^(\w[\w-]*)\s*=\s*"([^"]+)"', text.split("[libraries]")[0], re.M))
    for name, group, art, ref in re.findall(r'^([\w-]+)\s*=\s*\{\s*group\s*=\s*"([^"]+)",\s*name\s*=\s*"([^"]+)",\s*version\.ref\s*=\s*"([^"]+)"', text, re.M):
        out.append((name, group, art, vers.get(ref)))
    if "agp" in vers:
        out.append(("android gradle plugin", "com.android.tools.build", "gradle", vers["agp"]))
    try:
        w = open(os.path.join(repo, "PrivyHub", "gradle", "wrapper", "gradle-wrapper.properties")).read()
        g = first_match(w, r"gradle-([\d.]+)-(?:bin|all)\.zip")
        if g:
            out.append(("gradle", None, "gradle", g))
    except OSError:
        pass
    return out


def stack(ctx):
    """Every part the stream is built on: (name, kind, installed, newest, security, how, breaks)."""
    rows = []
    apt = {x["pkg"]: x for x in parse_apt_sim(ctx.run(["apt-get", "-s", "-o", "Debug::NoLocking=1", "dist-upgrade"], 120))}
    debs = {"ffmpeg": "ffmpeg", "mesa-va-drivers": "graphics", "libva2": "graphics", "tailscale": "overlay",
            "python3": "python", "python3-pil": "python", "python3-numpy": "python", "python3-evdev": "python",
            "python3-opencv": "python", "openjdk-21-jdk-headless": "jdk", "openjdk-21-jre-headless": "jdk"}
    have = dpkg_versions(ctx, debs)
    for pkg, kind in debs.items():
        if pkg not in have:
            continue
        w = apt.get(pkg) or apt.get(pkg + ":amd64")
        rows.append({"name": pkg, "kind": kind, "installed": have[pkg], "newest": w["to"] if w else have[pkg],
                     "security": bool(w and w["security"]), "how": "dpkg; apt's candidate from the lists as they are"})
    # the emulators the companion's config names (versions from its config and the files' names)
    try:
        em = json.load(open(os.path.join(ctx.repo, "companion", "games", "config", "emulators.json"), encoding="utf-8-sig"))
        ra = em.get("platforms", {}).get("linux", {}).get("retroarch", {})
        if ra.get("version"):
            rows.append({"name": "RetroArch", "kind": "emulator", "installed": ra["version"] + " (" + os.path.basename(os.path.dirname(os.path.dirname(ra.get("executable", "")))) + ")",
                         "newest": (github_latest(ctx, "libretro/RetroArch") or "").lstrip("v") or None, "security": False,
                         "how": "emulators.json; GitHub's latest release"})
    except (OSError, ValueError):
        pass
    for f in glob.glob(os.path.join(ctx.repo, "runtime", "emulators", "pcsx2", "*.AppImage")):
        v = first_match(os.path.basename(f), r"v?(\d+\.\d+\.\d+)")
        rows.append({"name": "PCSX2", "kind": "emulator", "installed": v, "newest": (github_latest(ctx, "PCSX2/pcsx2") or "").lstrip("v") or None,
                     "security": False, "how": "the AppImage's name; GitHub's latest release"})
    for f in glob.glob(os.path.join(ctx.repo, "runtime", "emulators", "dolphin", "*.AppImage")):
        v = first_match(os.path.basename(f), r"dolphin-([0-9a-z]+)-")
        try:
            pub = json.loads(ctx.fetch("https://dolphin-emu.org/update/latest/beta/") or "").get("shortrev")
        except (TypeError, ValueError, AttributeError):
            pub = None
        rows.append({"name": "Dolphin", "kind": "emulator", "installed": v, "newest": pub, "security": False,
                     "how": "the AppImage's name; dolphin-emu.org's update feed"})
    jv = first_match(ctx.run(["java", "-version"]), r'version "([^"]+)"')
    if jv and not any(r["kind"] == "jdk" for r in rows):
        rows.append({"name": "java", "kind": "jdk", "installed": jv, "newest": None, "security": False, "how": "java -version"})
    for name, group, art, ver in android_pins(ctx.repo):
        if name == "gradle":
            try:
                pub = json.loads(ctx.fetch("https://services.gradle.org/versions/current") or "").get("version")
            except (TypeError, ValueError, AttributeError):
                pub = None
        else:
            pub = maven_latest(ctx, group, art)
        rows.append({"name": name, "kind": "android-dep", "installed": ver, "newest": pub, "security": False,
                     "how": "the build files' pin; %s" % ("Gradle's current" if name == "gradle" else "the Maven repository's newest stable")})
    rows += build_tools(ctx)
    for r in rows:
        r["waiting"] = bool(r.get("newest") and newer(r["installed"], r["newest"]))
        r["breaks"] = BREAKS.get(r["kind"], "")
    return rows


def _json(ctx, url):
    try:
        return json.loads(ctx.fetch(url) or "")
    except (TypeError, ValueError):
        return None


def go_vuln_fixed(ctx, module, installed):
    """The Go vulnerability database's entries for a module whose fix is newer than `installed`: [ids]."""
    idx = _json(ctx, "https://vuln.go.dev/index/modules.json") or []
    for m in idx if isinstance(idx, list) else []:
        if isinstance(m, dict) and m.get("path") == module:
            return [v.get("id") for v in m.get("vulns") or [] if v.get("fixed") and newer(installed, v["fixed"])]
    return []


def _sdk_revision(body):
    """'37.3.10' from an SDK package's <revision> (major / minor / micro); None when absent."""
    m = re.search(r"<revision>(.*?)</revision>", body or "", re.S)
    if not m:
        return None
    parts = [first_match(m.group(1), r"<%s>(\d+)</%s>" % (k, k)) for k in ("major", "minor", "micro")]
    return ".".join(p for p in parts if p is not None) or None


def local_sdk_revision(package_xml):
    """B291: an installed SDK package's revision from its package.xml (the archive's source.properties can lag)."""
    try:
        return _sdk_revision(open(package_xml).read())
    except OSError:
        return None


def newest_sdk_revision(xml, path):
    """B291: the newest stable (channel-0) revision of one package in an SDK repository list."""
    revs = [_sdk_revision(body) for body in
            re.findall(r'<remotePackage path="%s">(.*?)</remotePackage>' % re.escape(path), xml or "", re.S)
            if 'channelRef ref="channel-0"' in body]
    revs = [r for r in revs if r]
    return max(revs, key=vkey) if revs else None


def build_tools(ctx):
    """B286: the overlay's build tools in ~/privyhub_toolchains (none there: no rows) and the pinned overlay source."""
    t = ctx.toolchains
    if not t or not os.path.isdir(t):
        return []
    rows = []
    gov = first_match(ctx.run([os.path.join(t, "go", "bin", "go"), "version"]), r"go version go([\d.]+)")
    if gov:
        pub = _json(ctx, "https://go.dev/dl/?mode=json")
        newest = (pub[0].get("version") or "").replace("go", "") if isinstance(pub, list) and pub else None
        rows.append({"name": "Go toolchain (overlay build)", "kind": "overlay-build", "installed": gov, "newest": newest or None,
                     "security": False, "how": "go version; go.dev/dl's newest stable"})
    ndks = sorted(glob.glob(os.path.join(t, "android-sdk", "ndk", "*", "source.properties")))
    if ndks:
        try:
            ndk = first_match(open(ndks[-1]).read(), r"Pkg\.Revision\s*=\s*([\d.]+)")
        except OSError:
            ndk = None
        xml = ctx.fetch("https://dl.google.com/android/repository/repository2-3.xml") or ""
        stable = [v for v, body in re.findall(r'<remotePackage path="ndk;([\d.]+)">(.*?)</remotePackage>', xml, re.S)
                  if 'channelRef ref="channel-0"' in body]
        rows.append({"name": "Android NDK (overlay build)", "kind": "overlay-build", "installed": ndk,
                     "newest": max(stable, key=vkey) if stable else None, "security": False,
                     "how": "the NDK's source.properties; the SDK repository's newest stable"})
    # B291: the emulator and its one system image (the in-app overlay's proof on Android), from the SDK's own records
    emu = local_sdk_revision(os.path.join(t, "android-sdk", "emulator", "package.xml"))
    if emu:
        xml = ctx.fetch("https://dl.google.com/android/repository/repository2-3.xml") or ""
        rows.append({"name": "Android emulator (overlay proof)", "kind": "overlay-build", "installed": emu,
                     "newest": newest_sdk_revision(xml, "emulator"), "security": False,
                     "how": "the emulator's package.xml; the SDK repository's newest stable"})
    img_path = "system-images;android-34;default;x86_64"
    img = local_sdk_revision(os.path.join(t, "android-sdk", *img_path.split(";"), "package.xml"))
    if img:
        xml = ctx.fetch("https://dl.google.com/android/repository/sys-img/android/sys-img2-3.xml") or ""
        rows.append({"name": "Android 14 system image (overlay proof)", "kind": "overlay-build", "installed": img,
                     "newest": newest_sdk_revision(xml, img_path), "security": False,
                     "how": "the image's package.xml; the SDK's system-image list (a test rig: no security flag)"})
    gm = os.path.join(t, "gopath", "bin", "gomobile")
    if os.path.isfile(gm):
        mv = first_match(ctx.run([os.path.join(t, "go", "bin", "go"), "version", "-m", gm]),
                         r"mod\s+golang\.org/x/mobile\s+(\S+)")
        latest = (_json(ctx, "https://proxy.golang.org/golang.org/x/mobile/@latest") or {}).get("Version")
        rows.append({"name": "gomobile / gobind (overlay build)", "kind": "overlay-build", "installed": mv,
                     "newest": latest, "security": False, "how": "go version -m; the Go module proxy's latest"})
    try:
        gomod = open(os.path.join(ctx.repo, "PrivyHub", "overlay", "go.mod")).read()
    except OSError:
        gomod = ""
    pin = first_match(gomod, r"tailscale\.com\s+v([\d.]+)\b")
    if pin:
        latest = ((_json(ctx, "https://proxy.golang.org/tailscale.com/@latest") or {}).get("Version") or "").lstrip("v")
        vulns = go_vuln_fixed(ctx, "tailscale.com", pin)
        rows.append({"name": "the overlay's source (pinned, overlay build)", "kind": "overlay-build", "installed": pin,
                     "newest": latest or None, "security": bool(vulns),
                     "how": "PrivyHub/overlay/go.mod; the Go module proxy; vuln.go.dev (a fix newer than the pin = security%s)"
                            % (": " + ", ".join(vulns) if vulns else "")})
    return rows


# ------------------------------------------------------------------------------------------------ the clients
def clients(ctx):
    last = {}
    for r in jsonl(os.path.join(ctx.repo, "logs", "games", "native_stream_heartbeat.log")):
        if r.get("app_version") and r.get("device_class"):
            last[r["device_class"]] = (r.get("received_at_utc"), r["app_version"], "heartbeat")
    for r in jsonl(ctx.table):
        d = r.get("device_class")
        if r.get("app_version") and d and (d not in last or (r.get("start_utc") or "") > (last[d][0] or "")):
            last[d] = (r.get("start_utc"), r["app_version"], "session table")
    builds = sorted(glob.glob(os.path.join(ctx.repo, "PrivyHub", "app", "build", "one_build_*")), key=os.path.getmtime)
    newest = os.path.basename(builds[-1])[len("one_build_"):] if builds else None
    try:
        dev = json.load(open(os.path.join(ctx.dir, "devices.json")))
    except (OSError, ValueError):
        dev = {}
    out = []
    for d, name in (("tv", "the onn"), ("handheld", "the tablet")):
        seen = last.get(d)
        info = dev.get(d) or {}
        out.append({"device": name, "app": seen[1] if seen else None, "app_seen": seen[0] if seen else None,
                    "app_from": seen[2] if seen else None, "newest_build": newest,
                    "app_waiting": bool(seen and newest and seen[1].split("+")[0] != newest),
                    "android": info.get("android"), "security_patch": info.get("security_patch"),
                    "patch_read": info.get("read_utc"), "patch_how": info.get("how") or "not read"})
    return out


# ---------------------------------------------------------------------------------------- how it is told
def waiting_line(o, h, cl=()):
    """The catch-up's one line, or None when nothing waits."""
    parts = []
    if o and o.get("waiting"):
        parts.append("the Opal's firmware (%s -> %s%s)" % (o["version"], o["published"]["version"],
                                                          ", a security fix" if o["published"].get("security") else ""))
    if h:
        if h.get("security"):
            parts.append("%d security package%s" % (h["security"], "" if h["security"] == 1 else "s"))
        other = (h.get("waiting") or 0) - (h.get("security") or 0)
        if other > 0:
            parts.append("%d other package%s" % (other, "" if other == 1 else "s"))
        if h.get("lists_days_old") is not None and h["lists_days_old"] > LISTS_STALE_DAYS:
            parts.append("the package lists are %d days old (only root refreshes them: `sudo apt update`)" % h["lists_days_old"])
        if h.get("restart_waiting"):
            parts.append("a restart waiting")
        fw = (h.get("fwupd") or {}).get("waiting")
        if fw:
            parts.append("%d firmware update%s" % (fw, "" if fw == 1 else "s"))
    for c in cl:
        if c.get("app_waiting"):
            parts.append("%s's app (%s; newest build %s)" % (c["device"], c["app"], c["newest_build"]))
    return ("updates: " + "; ".join(parts)) if parts else None


def proposal_rows(ctx, o, h, write=True):
    """A proposal row for each security item, once per item and version. Never applied."""
    items = []
    if o and o.get("waiting") and o["published"].get("security"):
        items.append(("opal-firmware", o["published"]["version"],
                      "update the Opal's firmware to %s from its admin panel, keep settings on" % o["published"]["version"]))
    if h and h.get("security"):
        key = "%d@%s" % (h["security"], iso(h["lists_security_date"])[:10] if h.get("lists_security_date") else "?")
        items.append(("hub-security", key, "install the hub's %d security packages outside play (`sudo apt update && "
                      "sudo apt upgrade`), then a restart if one waits, then check the stream" % h["security"]))
    have = {(p.get("item"), p.get("version")) for p in jsonl(ctx.proposals) if p.get("kind") == "update"}
    new = [i for i in items if (i[0], i[1]) not in have]
    if write and new:
        os.makedirs(os.path.dirname(ctx.proposals), exist_ok=True)
        with open(ctx.proposals, "a") as fh:
            for item, ver, prop in new:
                fh.write(json.dumps({"schema": "privyhub_session_review_proposal_v1", "kind": "update", "at_utc": iso(ctx.now),
                                     "item": item, "version": ver, "proposal": prop, "security": True,
                                     "status": "proposed, not adopted", "changed": "nothing; installing is the user's"}) + "\n")
    return new


def full_table(o, h, st, cl, now):
    L = ["# Update check, %s (B283; read only; nothing installed)" % iso(now), ""]
    L.append("| item | installed | newest published | security | how learnt | what it could break / run after |")
    L.append("|---|---|---|---|---|---|")
    if o.get("read"):
        pub = o.get("published") or {}
        L.append("| the Opal's firmware | %s (%s) | %s | %s | over the hub's key; firmware-api.gl-inet.com | %s |"
                 % (o["version"], o.get("date"), ("%s (%s)" % (pub.get("version"), pub.get("released"))) if pub else "not read",
                    "yes" if pub.get("security") else "no", BREAKS["opal"]))
        L.append("| the Opal's base | %s | — | — | %s | — |" % (o["base"], o.get("base_age") or ""))
    else:
        L.append("| the Opal | not read: %s | | | | |" % o.get("why"))
    if h:
        L.append("| the hub's packages | %d waiting | %d security | lists from %s (%s days old) | apt-get -s dist-upgrade | %s |"
                 % (h["waiting"], h["security"], iso(h["lists_security_date"])[:10] if h.get("lists_security_date") else "?",
                    h.get("lists_days_old"), BREAKS["packages"]))
        k = h["kernel"]
        L.append("| the kernel | %s running | %s installed; %s in the lists | %s | uname -r; /boot; apt | %s |"
                 % (k["running"], k["newest_installed"], h.get("kernel_waiting") or "none newer",
                    "yes" if h.get("kernel_waiting") else "—", BREAKS["kernel"]))
        L.append("| a restart | %s | | | /run/reboot-required; the kernel | |" % ("waiting: " + ", ".join(h["restart_why"]) if h["restart_waiting"] else "none waiting"))
        fw = h["fwupd"]
        L.append("| firmware (fwupd) | %s | | | %s | %s |" % ("%s waiting" % fw["waiting"] if fw["installed"] else "not installed", fw["how"], BREAKS["firmware"]))
        L.append("| automatic security updates | %s | | | dpkg; apt-config | |" % h["auto"]["how"])
    for r in st:
        L.append("| %s | %s | %s%s | %s | %s | %s |" % (r["name"], r["installed"], r.get("newest") or "not read",
                                                     " (waits)" if r["waiting"] else "", "yes" if r["security"] else "—", r["how"], r["breaks"]))
    for c in cl:
        L.append("| %s: the app | %s (%s, %s) | newest build kept %s | — | %s | %s |"
                 % (c["device"], c["app"], c["app_from"], c["app_seen"], c["newest_build"], "the hub's rows; the builds kept", BREAKS["client"]))
        L.append("| %s: Android | %s, security patch %s | — | — | %s (%s) | %s |"
                 % (c["device"], c.get("android") or "not known", c.get("security_patch") or "not known", c["patch_how"],
                    c.get("patch_read") or "-", BREAKS["android-os"]))
    if h and h.get("security_pkgs"):
        L += ["", "Security packages waiting (%d): %s" % (len(h["security_pkgs"]), ", ".join(h["security_pkgs"]))]
    return "\n".join(L) + "\n"


def full(ctx, out=print, write=True):
    o, h = opal(ctx), hub_linux(ctx)
    st, cl = stack(ctx), clients(ctx)
    text = full_table(o, h, st, cl, ctx.now)
    if write:
        os.makedirs(ctx.dir, exist_ok=True)
        with open(os.path.join(ctx.dir, "full_%s.md" % iso(ctx.now)[:10]), "w") as fh:
            fh.write(text)
        proposal_rows(ctx, o, h)
    out(text.rstrip("\n"))
    return {"opal": o, "hub": h, "stack": st, "clients": cl, "line": waiting_line(o, h, cl)}


def last_full(ctx):
    fs = sorted(glob.glob(os.path.join(ctx.dir, "full_*.md")))
    return ts(os.path.basename(fs[-1])[5:15] + "T00:00:00Z") if fs else None


def daily(ctx, write=True):
    """The catch-up's part. Returns its lines (none when nothing waits and the radio did not fault)."""
    lines = []
    new, read = read_faults(ctx, write=write)
    fl = faults_line(new)
    if fl:
        lines.append(fl)
    lf = last_full(ctx)
    if lf is None or ctx.now - lf >= WEEK_S - 3600:
        res = full(ctx, out=lambda s: None, write=write)
        line = res["line"]
    else:
        o, h = opal(ctx), hub_linux(ctx)
        cl = clients(ctx)
        if write:
            proposal_rows(ctx, o, h)
        line = waiting_line(o, h, cl)
    if line:
        lines.insert(0, line)
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["full", "daily", "faults"])
    ap.add_argument("--repo", default=REPO)
    ap.add_argument("--no-opal", action="store_true")
    ap.add_argument("--no-net", action="store_true")
    ap.add_argument("--dry", action="store_true", help="write nothing (no table, no faults, no proposal row)")
    ap.add_argument("--backfill-record", action="store_true",
                    help="faults: also keep the seven 11-30 faults the B280 record read before the Opal's log was cleared")
    a = ap.parse_args(argv)
    ctx = Ctx(repo=a.repo, opal=not a.no_opal, net=not a.no_net)
    if a.cmd == "full":
        full(ctx, write=not a.dry)
    elif a.cmd == "daily":
        for line in daily(ctx, write=not a.dry):
            print("catchup: " + line)
    elif a.cmd == "faults":
        new, read = read_faults(ctx, write=not a.dry, extra=record_faults() if a.backfill_record else ())
        if read is not None and a.backfill_record and not a.dry:
            p = os.path.join(ctx.dir, "opal_reads.jsonl")
            if not any(r.get("source") == "record:B280" for r in jsonl(p)):
                with open(p, "a") as fh:      # B280's read covered the log from 11-26 (its first day) to 12-02 02:4xZ
                    fh.write(json.dumps({"schema": "privyhub_opal_read_v1", "source": "record:B280",
                                         "at_utc": "2026-12-02T02:41:33Z", "log_from_utc": "2026-11-27T00:00:00Z",
                                         "faults_in_log": 7, "new": 7}, sort_keys=True) + "\n")
        if read is None:
            print("faults: the Opal did not answer")
        else:
            print("faults: the Opal's log holds %s on (its boot %s); %d fault lines in it, %d new"
                  % (read["log_from_utc"], read["boot_utc"], read["faults_in_log"], len(new)))
            if new:
                print(faults_line(new))
    return 0


if __name__ == "__main__":
    sys.exit(main())
