#!/usr/bin/env python3
"""B226 / B228 — one row per stream session, kept and added to; a standing review against the history.

  python3 tools/session_review.py ingest   [--table T] [--settle-min 10]
  python3 tools/session_review.py report   [--table T] [--device tv|handheld|all]   (B227's tables, play sessions only)
  python3 tools/session_review.py add-device [--table T]          (B237, once: the device columns on every older row;
                                                                   the old file set aside, never deleted)
  python3 tools/session_review.py minutes  <UTC start> [<UTC end>]  (minute by minute from the raw rows)
  python3 tools/session_review.py review   [--session ID] [--table T]
  python3 tools/session_review.py catchup  (daily: ingest then review each one added; see CATCHUP RULES)
  python3 tools/session_review.py after-session   (the hook: does nothing unless PRIVYHUB_SESSION_REVIEW=1)
  python3 tools/session_review.py air [--since YYYY-MM-DD] [--table T]   (B281: the onn's direct-path air by day and
                                                                   evening; with --since, AIR_RULE's split and a proposal row)
  (B283 / B284: the catch-up also runs tools/update_check.py's daily part -- its one line when something waits, the
   Opal's radio faults per session -- and ingest fills each new row's opal_faults from what that kept)

Read-only on every hub log. Writes only the table (default logs/session_review/sessions.jsonl, git-ignored by the
repo's `logs/` line), logs/session_review.jsonl (reviews) and logs/session_review/proposals.jsonl. Nothing it
writes is read by the companion; nothing adopts itself.

Records hold no address, MAC, SSID, endpoint, serial, pad id, title, game id or game path: a session is named by its
UTC start and system, pads are counted, never named.

THE PLAY RULE (every statistic uses played == "yes" only):
  played "yes"  = a stream the onn reported (a client end-of-session report), at least 60 s long, at least one pad
                  joined, and pad input seen (the heartbeat's updates_by_player rose, or, where no heartbeat rows
                  are kept, the report's controller.motion_events > 0).
  played "not known" = at least 60 s but the record holds no pad count (the client's reports and the heartbeat
                  carry pads from 2026-11-03 on): kept in the table, left out of the play statistics.
  played "no"   = anything else, with why: "launch only (no stream report: bench, solo-less test or launch check)",
                  "under 60 s", "no pad joined", "no pad input (unattended)".
  An absent field is None (empty), never guessed.

THE DEVICE RULE (B237; every row's device_class "tv" / "handheld" / None, screen "tv" / "handheld" / None, and
device_from saying which line of the rule gave them):
  1. the client report's own device_class and screen (app builds with B238's fields): "report";
  2. else the heartbeat rows' own device_class and screen (the same builds, a stream with no report): "heartbeat";
  3. else, for every older report: a `handheld` block -> the tablet ("handheld") on the handheld screen;
     else the decoder's name: OMX.Exynos... -> the tablet on the TV screen; c2.realtek... -> the onn ("tv") on the
     TV screen: "rule: handheld block" / "rule: decoder name";
  4. else (no report and no device field, or another decoder) None: "not known". Never guessed further.
  A device is named by its class only, never a serial or a model string.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import glob
import json
import os
import re
import statistics
import sys
import time

SCHEMA = "privyhub_session_review_row_v1"
REVIEW_SCHEMA = "privyhub_session_review_v1"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLAG = "PRIVYHUB_SESSION_REVIEW"

# Measures the review scores (higher = worse for all of them).
MEASURES = [
    ("stale_per_min", "late frames a minute"),
    ("starved_share", "starved share"),
    ("queue_max", "decoder queue max"),
    ("rtt_p95_ms", "round trip p95"),
    ("loss_post_fec_per_min", "loss after FEC a minute"),
    ("audio_underruns_per_10min", "audio underruns per 10 min"),
    ("pauses_per_10min", "pauses per 10 min"),
    # B243 (empty unless debug.privyhub.shown_pace=1 on the app / PRIVYHUB_SHOWN_PACE=1 on the hub): skipped when empty
    ("shown_missed_per_min", "refreshes missed a minute (frames shown)"),
    ("hub_small_frames_per_min", "unchanged-looking frames a minute (the hub)"),
]
CORE_SYSTEM = {"pcsx2": "ps2", "dolphin": "gc", "snes9x": "snes", "beetle-psx-hw": "ps1", "n64": "n64", "bsnes": "snes", "mupen64plus_next": "n64",
               "parallel_n64": "n64", "mednafen_psx_hw": "ps1", "mednafen_psx": "ps1", "swanstation": "ps1",
               "pcsx_rearmed": "ps1", "beetle_psx_hw": "ps1"}


# ----------------------------------------------------------------------------------------------- small helpers
def ts(s):
    if s is None:
        return None
    try:
        return _dt.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def iso(t):
    return _dt.datetime.fromtimestamp(t, _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def pct(vals, q):
    v = sorted(x for x in vals if x is not None)
    if not v:
        return None
    k = (len(v) - 1) * q
    lo = int(k)
    hi = min(lo + 1, len(v) - 1)
    return round(v[lo] + (v[hi] - v[lo]) * (k - lo), 3)


def med(vals):
    return pct(vals, 0.5)


def rnd(x, n=2):
    return None if x is None else round(x, n)


def jsonl(path):
    try:
        with open(path, "r", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line.startswith("{"):
                    continue
                try:
                    yield json.loads(line)
                except ValueError:
                    continue
    except OSError:
        return


class Paths:
    """Where the hub keeps things. Tests point every one of these at a made-up folder."""

    def __init__(self, repo=REPO, diag=None, extras=None, table=None):
        self.repo = repo
        self.games = os.path.join(repo, "logs", "games")
        self.archive = os.path.join(self.games, "stream_log_archive")
        self.decoder = os.path.join(self.games, "decoder_sessions")
        self.wan = os.path.join(repo, "logs", "wan_sessions.jsonl")
        self.diag = diag if diag is not None else os.path.expanduser("~/privyhub_diag")
        # Older copies of the 2-s rows the hub still holds outside logs/ (Code's earlier scratch copies of the
        # real logs). Only rows are read; they are de-duplicated against the others.
        self.extras = extras if extras is not None else [
            os.path.expanduser("~/privyhub_ml_r1/work/merged"), os.path.expanduser("~/privyhub_g4_s4/logs")]
        self.table = table or os.path.join(repo, "logs", "session_review", "sessions.jsonl")
        self.reviews = os.path.join(os.path.dirname(os.path.dirname(self.table)), "session_review.jsonl")
        self.proposals = os.path.join(os.path.dirname(self.table), "proposals.jsonl")

    def stream_files(self, name):
        """Every kept copy of one hub log: rotations, the live file, the keeper's chunks, older scratch copies."""
        out = sorted(glob.glob(os.path.join(self.archive, name + ".*")), reverse=True)
        out.append(os.path.join(self.games, name))
        out += sorted(glob.glob(os.path.join(self.diag, "*", "raw", "games__" + name, "*")))
        for e in self.extras:
            out.append(os.path.join(e, name))
        return [p for p in out if os.path.isfile(p)]


def load_stream(paths, name, tkey, extract, since=None):
    """Rows of one log, de-duplicated on (time, extract's key), sorted by time; rows before `since` skipped."""
    seen = {}
    for p in paths.stream_files(name):
        for r in jsonl(p):
            t = ts(r.get(tkey))
            if t is None or (since is not None and t < since):
                continue
            row = extract(r)
            if row is None:
                continue
            seen[(round(t, 3), row.get("_k"))] = (t, row)
    return sorted(seen.values(), key=lambda x: x[0])


def window(rows, a, b):
    """Rows with a <= t <= b (rows sorted)."""
    import bisect
    keys = [r[0] for r in rows]
    return rows[bisect.bisect_left(keys, a):bisect.bisect_right(keys, b)]


# ------------------------------------------------------------------------------------------------- extractors
def ex_heartbeat(r):
    upd = r.get("updates_by_player")
    return {"_k": r.get("sequence"), "seq": r.get("sequence"), "thermal": r.get("thermal_status"),
            "rssi": r.get("link_rssi_dbm"), "tx": r.get("link_tx_mbps"), "upd": sum(upd) if isinstance(upd, list) else None,
            "joined": r.get("players_joined"), "pads": len(r["pad_slots"]) if isinstance(r.get("pad_slots"), list) else None,
            "rendered": r.get("rendered_frames"), "elapsed": r.get("elapsed_ms"), "age": r.get("last_output_age_ms"),
            "au": r.get("audio_underruns"), "lost": r.get("lost_packets"), "fecrec": r.get("fec_recovered_packets"),
            # B310: the decoder's late frames and overflows, cumulative (an older app: None)
            "late": r.get("stale_output_drops"), "overflow": r.get("queue_overflow_drops"),
            # B238: the app's own device fields (absent from older builds and older hubs: None)
            "device_class": r.get("device_class"), "screen": r.get("screen"), "app_version": r.get("app_version"),
            "display_mode": r.get("display_mode"),   # B247
            # B266: the link's receive rate (PRIVYHUB_LINK_REPORT=1) and the home trial's arm (a drawn session only)
            "rx": r.get("link_rx_mbps"), "trial": r.get("trial"), "trial_arm": r.get("trial_arm"),
            "trial_draw": r.get("trial_draw")}


def ex_host(r):
    procs = r.get("procs") or {}
    emu = None
    for k in ("retroarch", "pcsx2", "dolphin"):
        if isinstance(procs.get(k), dict) and procs[k].get("cpu_pct") is not None:
            emu = procs[k]["cpu_pct"]
    enc = (procs.get("encoder") or {}).get("cpu_pct") if isinstance(procs.get("encoder"), dict) else None
    la = r.get("loadavg")
    return {"_k": None, "load1": la[0] if isinstance(la, list) and la else None, "temp": r.get("host_thermal_c"),
            "enc_cpu": enc, "emu_cpu": emu}


def ex_frames(r):
    return {"_k": None, "frames": r.get("frames"), "over": r.get("frames_over_cap"),
            "small": r.get("small_frames"),       # B243: PRIVYHUB_SHOWN_PACE=1 only (absent: None)
            # B262: frames leaving the hub (PRIVYHUB_SHOWN_PACE=1 only; absent: None)
            "send_hist": r.get("send_gap_hist"), "send_over25": r.get("send_gaps_over_25"),
            "cap_hist": r.get("cap_to_send_hist")}


def ex_recovery(r):
    ev = r.get("event")
    if ev not in ("desync_pause", "client_stall", "surface_lost", "input_release", "gave_up_saved",
                  "encoder_restart", "session_started", "session_ended", "resumed", "remote_config"):
        return None
    out = {"_k": ev, "event": ev}
    for k in ("trigger", "reason", "why", "outcome", "age_ms", "away_ms", "recovering_ms", "via", "class"):
        if k in r and isinstance(r[k], (str, int, float, type(None))):
            out[k] = r[k]
    return out


def ex_onn(r):
    """B246: a 15-s onn sample (PRIVYHUB_ONN_SAMPLER=1). Other apps by kind only: names never reach the table."""
    if r.get("schema") != "privyhub_onn_sample_v1":
        return None
    return {"_k": None, "error": bool(r.get("error")), "app_cpu": r.get("app_cpu_pct"), "other_cpu": r.get("other_cpu_pct"),
            "mem_kb": r.get("mem_available_kb"), "kills": r.get("lmk_kills"), "net": r.get("net_bytes_per_s"),
            "other_net": r.get("other_net_bytes_per_s"), "interval": r.get("interval_s"), "thermal": r.get("thermal_status"),
            "udp_drops": r.get("app_udp_drops"),
            "top": [(t.get("kind"), t.get("cpu_pct")) for t in (r.get("other_top") or []) if isinstance(t, dict)]}


def onn_fields(on):
    """B246: the onn's own load over the session; every field None without sampler rows."""
    rows = [r for _, r in on]
    ok = [r for r in rows if not r["error"]]
    other = [r["other_cpu"] for r in ok if r.get("other_cpu") is not None]
    kinds = {}
    for r in ok:
        for k, v in r["top"]:
            if k and isinstance(v, (int, float)):
                kinds[k] = kinds.get(k, 0.0) + v
    n = len([r for r in ok if r.get("other_cpu") is not None]) or 1
    on_net = [r for r in ok if r.get("other_net") is not None and r.get("interval")]
    return {
        "onn_sample_rows": len(rows) if rows else None,
        "onn_sample_errors": sum(1 for r in rows if r["error"]) if rows else None,
        "onn_app_cpu_p50": med([r["app_cpu"] for r in ok]),
        "onn_other_cpu_p50": med(other), "onn_other_cpu_p90": pct(other, 0.9),
        "onn_mem_available_min_mb": (min(r["mem_kb"] for r in ok if r.get("mem_kb") is not None) // 1024
                                     if any(r.get("mem_kb") is not None for r in ok) else None),
        "onn_lmk_kills": sum(r["kills"] for r in ok if r.get("kills") is not None) if any(r.get("kills") is not None for r in ok) else None,
        "onn_other_net_mb": rnd(sum(r["other_net"] * r["interval"] for r in on_net) / 1e6, 2) if on_net else None,
        "onn_other_net_max_kbps": rnd(max(r["other_net"] for r in on_net) * 8 / 1000, 1) if on_net else None,
        "onn_net_max_kbps": rnd(max(r["net"] for r in ok if r.get("net") is not None) * 8 / 1000, 1)
        if any(r.get("net") is not None for r in ok) else None,
        "onn_app_udp_drops": sum(r["udp_drops"] for r in ok if r.get("udp_drops") is not None)
        if any(r.get("udp_drops") is not None for r in ok) else None,     # B248: packets the app's socket could not take
        "onn_thermal_max_sampled": max((r["thermal"] for r in ok if r.get("thermal") is not None), default=None),
        "onn_top_other_kinds": [[k, rnd(v / n, 1)] for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])[:3]] if kinds else None,
    }


def ex_gap(r):
    return {"_k": None, "gap_ms": r.get("gap_ms")}


def ex_shadow(r):
    if r.get("mode") != "live":
        return None
    return {"_k": r.get("event"), "event": r.get("event"), "acted": r.get("acted"), "level": r.get("level_kbps"),
            "path": r.get("path_class")}


def ex_climb(r):
    """B325: a climb step or take-back (PRIVYHUB_LADDER_CLIMB=1); every other ladder row None."""
    if r.get("event") != "transition" or not isinstance(r.get("climb"), dict):
        return None
    c = r["climb"]
    why = (c.get("take_back") or {}).get("why") or ("clean %s of %s reports" % (c.get("clean_reports"), c.get("window_reports")))
    return {"_k": r.get("decision_sequence"), "from": r.get("from_kbps"), "to": r.get("to_kbps"),
            "kind": r.get("trigger"), "why": why}


def climb_steps(rows, start):
    """B325: the stream's climb steps, each with its second from the start, its rungs and why."""
    return [{"at_s": round(t - start), "from": r["from"], "to": r["to"], "kind": r["kind"], "why": r["why"]}
            for t, r in rows]


# --------------------------------------------------------------------------------------------------- the spine
def local_name_to_utc(fname):
    """Per-session game logs are named in the hub's local time (America/New_York)."""
    m = re.match(r"(\d{8})-(\d{6})-(.+)\.log$", fname)
    if not m:
        return None, None
    try:
        from zoneinfo import ZoneInfo
        d = _dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S").replace(tzinfo=ZoneInfo("America/New_York"))
    except Exception:
        return None, None
    rest = m.group(3)
    sysm = re.match(r"game_([a-z0-9]+)_", rest)
    system = sysm.group(1) if sysm else {"ps2": "ps2", "gamecube": "gc", "party": "party"}.get(rest, rest.split("_")[0])
    return d.timestamp(), system


def game_logs(paths):
    """(launch_t, last_t, system, players) for every per-session game log; nothing else is kept from it."""
    out = []
    for p in glob.glob(os.path.join(paths.games, "2*-*.log")):
        t0, system = local_name_to_utc(os.path.basename(p))
        if t0 is None:
            continue
        last, players = t0, None
        try:
            with open(p, errors="replace") as fh:
                for line in fh:
                    m = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z) ", line)
                    if m:
                        t = ts(m.group(1))
                        if t and t > last:
                            last = t
                    m = re.search(r"players=(\d)|ports=(\d)", line)
                    if m and players is None:
                        players = int(m.group(1) or m.group(2))
        except OSError:
            continue
        out.append((t0, last, system, players))
    out.sort()
    return out


def decoder_reports(paths):
    out = []
    for p in glob.glob(os.path.join(paths.decoder, "native_decoder_*.json")):
        try:
            with open(p) as fh:
                j = json.load(fh)
        except (OSError, ValueError):
            continue
        end = ts(j.get("received_at_utc"))
        rep = j.get("report") or {}
        dur = rep.get("duration_ms")
        if end is None or not isinstance(dur, (int, float)):
            continue
        out.append((end - dur / 1000.0, end, rep, j.get("host") or {}))
    out.sort(key=lambda x: x[0])
    return out


def session_id(start, system):
    return _dt.datetime.fromtimestamp(start, _dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + (system or "unknown")


def nearest(rows, t, tol, key):
    best = None
    for r in rows:
        d = abs(key(r) - t)
        if d <= tol and (best is None or d < best[0]):
            best = (d, r)
    return best[1] if best else None


def wan_match(wan_rows, start, end, next_start=None, used=()):
    """The wan row this stream closed: closed within [end-60 s, end+180 s] with its 2-s reports within
    max(30 s, 25 %) of the stream's length, or closed later (up to 30 min, never after the next stream's start + 60 s:
    the hub closes a row at the next start) with its reports within max(30 s, 10 %); the nearest such."""
    length = end - start
    late_limit = end + 1800 if next_start is None else min(end + 1800, next_start + 60)
    best = None
    for r in wan_rows:
        c = r["closed_unix_s"]
        if round(c, 3) in used:
            continue
        rl = (r.get("reports") or 0) * 2.0
        if end - 60 <= c <= end + 180:
            if abs(rl - length) > max(30.0, 0.25 * length):
                continue
        elif end + 180 < c <= late_limit:
            if abs(rl - length) > max(30.0, 0.10 * length):
                continue
        else:
            continue
        score = abs(c - end) + abs(rl - length)
        if best is None or score < best[0]:
            best = (score, r)
    return best[1] if best else None


# ---------------------------------------------------------------------------------------------------- one row
def rung_times(start, end, start_rung, history):
    """Seconds at each rung and the steps, from the keeper's start_rung and 'HH:MM:SS a->b ...' history."""
    if start_rung is None:
        return None, None
    steps, cur, t_prev, at = [], start_rung, start, {}
    day0 = _dt.datetime.fromtimestamp(start, _dt.timezone.utc).date()
    for h in history or []:
        m = re.match(r"(\d\d):(\d\d):(\d\d) (\d+)->(\d+)(.*)", str(h))
        if not m:
            continue
        t = _dt.datetime(day0.year, day0.month, day0.day, int(m.group(1)), int(m.group(2)), int(m.group(3)),
                         tzinfo=_dt.timezone.utc).timestamp()
        if t < start - 60:
            t += 86400
        at[cur] = at.get(cur, 0) + max(0.0, t - t_prev)
        steps.append({"t": iso(t), "from": int(m.group(4)), "to": int(m.group(5)), "how": m.group(6).strip() or None})
        cur, t_prev = int(m.group(5)), t
    at[cur] = at.get(cur, 0) + max(0.0, end - t_prev)
    return {str(k): round(v) for k, v in sorted(at.items())}, steps


PRESS_STAGES = ("send_wait", "dispatch", "loop_wait", "uplink", "hub_apply", "apply_to_capture", "capture_to_forward", "apply_to_forward",
                "downlink", "rx_to_shown", "offset")


def press_fields(pt):
    """press_to_shown p50 / p95 and the per-stage medians (ms) from the report's press_timing; None when absent."""
    pt = pt if isinstance(pt, dict) else {}
    med = pt.get("stage_p50_ms") if isinstance(pt.get("stage_p50_ms"), dict) else {}
    out = {"press_presses": pt.get("presses"), "press_to_shown_p50_ms": pt.get("press_to_shown_p50_ms"),
           "press_to_shown_p95_ms": pt.get("press_to_shown_p95_ms"),
           "press_control_round_trip_ms": pt.get("control_round_trip_ms")}
    for k in PRESS_STAGES:
        out["press_%s_p50_ms" % k] = med.get(k)
    return out


DEVICE_CLASSES = ("tv", "handheld")
SCREENS = ("tv", "handheld")
DECODER_RULE = (("OMX.Exynos", "handheld", "tv"), ("c2.realtek", "tv", "tv"))   # (decoder name prefix, class, screen)
DEVICE_NAME = {"tv": "the onn", "handheld": "the tablet", None: "device not known"}


def device_fields(rep, hb=()):
    """THE DEVICE RULE (the docstring): device_class, screen, device_from, app_version for one stream."""
    rep = rep or {}
    av = rep.get("app_version") if isinstance(rep.get("app_version"), str) else None
    if rep.get("device_class") in DEVICE_CLASSES:
        return {"device_class": rep["device_class"], "screen": rep.get("screen") if rep.get("screen") in SCREENS else None,
                "device_from": "report", "app_version": av}
    for _, r in hb:
        if r.get("device_class") in DEVICE_CLASSES:
            return {"device_class": r["device_class"], "screen": r.get("screen") if r.get("screen") in SCREENS else None,
                    "device_from": "heartbeat", "app_version": av or r.get("app_version")}
    if isinstance(rep.get("handheld"), dict):
        return {"device_class": "handheld", "screen": "handheld", "device_from": "rule: handheld block", "app_version": av}
    codec = str((rep.get("decoder") or {}).get("codec_name") or "")
    for prefix, dc, sc in DECODER_RULE:
        if codec.startswith(prefix):
            return {"device_class": dc, "screen": sc, "device_from": "rule: decoder name", "app_version": av}
    return {"device_class": None, "screen": None, "device_from": "not known", "app_version": av}


def _hist5(h):
    return h if isinstance(h, list) and len(h) == 5 and all(isinstance(x, int) for x in h) else None


def _over50(h):
    return rnd((h[3] + h[4]) / sum(h), 4) if h and sum(h) else None


def _sum_hists(hs):
    hs = [h for h in hs if _hist5(h)]
    return [sum(c) for c in zip(*hs)] if hs else None


# B262: where one session's clumps come from, from the share of gaps over 50 ms at each of three places: frames
# leaving the hub (sent), their last packets reaching the app (air), and frames shown (app). In order: all three
# under 1 % -> "not clumped"; the hub's share at least half the air's (and 0.5 % or more) -> "sent"; the air's at
# least half the shown's -> "air"; else "app". Any of the three missing -> None.
CLUMP_FLOOR = 0.01


def clumps_at(sent, air, shown):
    if sent is None or air is None or shown is None:
        return None
    if max(sent, air, shown) < CLUMP_FLOOR:
        return "not clumped"
    if sent >= 0.005 and sent >= 0.5 * air:
        return "sent"
    if air >= 0.5 * shown:
        return "air"
    return "app"


def shown_fields(rep, fr, mins):
    """B243: the client's frames shown (report `shown_pace`) and the hub's small frames (frame-size rows'
    `small_frames`); every field None when absent. B262: beside them, frames leaving the hub (the rows'
    `send_gap_hist`, `cap_to_send_hist`) and frames arriving (the report's `shown_pace.arrival`), and the verdict."""
    sp = rep.get("shown_pace") if isinstance(rep.get("shown_pace"), dict) else {}
    hist = sp.get("hist") if isinstance(sp.get("hist"), list) and len(sp.get("hist")) == 5 else None
    small = [r["small"] for _, r in fr if isinstance(r.get("small"), int)]
    send_hist = _sum_hists([r.get("send_hist") for _, r in fr])
    send_over = [r["send_over25"] for _, r in fr if isinstance(r.get("send_over25"), int)]
    cap_hist = _sum_hists([r.get("cap_hist") for _, r in fr])
    arr = sp.get("arrival") if isinstance(sp.get("arrival"), dict) else {}
    a1 = arr.get("first_packet") if isinstance(arr.get("first_packet"), dict) else {}
    a2 = arr.get("last_packet") if isinstance(arr.get("last_packet"), dict) else {}
    arr_first, arr_last = _hist5(a1.get("hist")), _hist5(a2.get("hist"))
    b262 = {
        "hub_send_gap_hist": send_hist,
        "hub_send_over_50_share": _over50(send_hist),
        "hub_send_gaps_over_25": sum(send_over) if send_over else None,
        "hub_cap_to_send_hist": cap_hist,
        "arr_first_hist": arr_first,
        "arr_last_hist": arr_last,
        "arr_last_over_50_share": _over50(arr_last),
        "arr_last_over_25": a2.get("over_25ms") if isinstance(a2.get("over_25ms"), int) else None,
        "shown_over_25": sp.get("over_25ms") if isinstance(sp.get("over_25ms"), int) else None,
        "clumps_at": clumps_at(_over50(send_hist), _over50(arr_last), _over50(hist)),
    }
    return {
        **b262,
        "shown_hist": hist,
        "shown_over_50_share": rnd((hist[3] + hist[4]) / sum(hist), 4) if hist and sum(hist) else None,
        "shown_missed_per_min": rnd(sp["refreshes_missed"] / mins, 2) if isinstance(sp.get("refreshes_missed"), (int, float)) and mins else None,
        "shown_max_gap_ms": sp.get("max_gap_ms"),
        "hub_small_frames_per_min": rnd(sum(small) / mins, 2) if small and mins else None,
        "hub_small_frames_max_per_s": max(small) if small else None,
    }


# ------------------------------------------------------------------------------------- B266: the home trial
SLOW_LINK_MBPS = 58            # a heartbeat row's receive rate at or under this is slow (B257)
SLOW_LINK_SHARE = 0.10         # a session with a tenth or more of its rows slow is a slow-link session
TRIAL_ARMS = ("today", "fec")


def trial_fields(rep, host, hb, mins):
    """B266: the arm (the heartbeat rows' own, else the report's hub side), and the measures the trial reads:
    unrecoverable groups a minute, the panel's never-shown a minute, and the link's slow rows. None when absent."""
    arms = [(r.get("trial"), r.get("trial_arm"), r.get("trial_draw")) for _, r in hb if r.get("trial_arm") in TRIAL_ARMS]
    ht = (host or {}).get("home_trial") if isinstance((host or {}).get("home_trial"), dict) else {}
    if arms:
        trial, arm, draw = arms[0]
    elif ht.get("arm") in TRIAL_ARMS:
        trial, arm, draw = ht.get("trial"), ht.get("arm"), ht.get("draw")
    else:
        trial = arm = draw = None
    vid = rep.get("video") or {}
    unrec = vid.get("fec_unrecoverable_groups")
    panel = ((rep.get("shown_pace") or {}).get("panel") or {}) if isinstance(rep.get("shown_pace"), dict) else {}
    ns = panel.get("never_shown")
    rx = [r["rx"] for _, r in hb if isinstance(r.get("rx"), (int, float))]
    slow = sum(1 for x in rx if x <= SLOW_LINK_MBPS)
    return {
        "trial": trial, "trial_arm": arm, "trial_draw": draw,
        "unrec_per_min": rnd(unrec / mins, 3) if isinstance(unrec, (int, float)) and mins else None,
        "panel_never_shown_per_min": rnd(ns / mins, 2) if isinstance(ns, (int, float)) and mins else None,
        "link_rx_rows": len(rx) if rx else None, "link_slow_rows": slow if rx else None,
        "slow_link": (slow >= SLOW_LINK_SHARE * len(rx)) if rx else None,
    }


TRIAL_MIN_LEN_S = 300
TRIAL_MIN_PLAY = 20
TRIAL_MIN_SLOW = 5
TRIAL_RULE = ("written 2026-11-30 before any trial session (B267): among play sessions of 5 minutes or more, with 20 "
              "or more an arm AND 5 or more slow-link sessions an arm (a tenth or more of the heartbeat rows at <= 58 "
              "Mbps receive): `fec` BETTER if its unrecoverable groups a minute in the slow-link sessions (pooled: the "
              "groups over the minutes) are under half today's, AND its late frames and its press to shown p50 "
              "(medians over all its sessions) are no more than today's median plus today's own spread (the "
              "interquartile range of today's sessions); WORSE if today's slow-link rate is under half fec's, OR "
              "fec's late frames or press to shown are over today's median plus that spread; else NEITHER. Until the "
              "counts are met: NOT YET, with only the counts. A proposal row when BETTER or WORSE; nothing changed")


def _arm_stats(rs):
    mins = sum((r.get("length_s") or 0) for r in rs) / 60.0
    unrec_rows = [r for r in rs if r.get("unrec_per_min") is not None]
    groups = sum(r["unrec_per_min"] * (r.get("length_s") or 0) / 60.0 for r in unrec_rows)
    umins = sum((r.get("length_s") or 0) for r in unrec_rows) / 60.0
    return {
        "sessions": len(rs), "minutes": rnd(mins, 1),
        "unrec_per_min_median": med([r.get("unrec_per_min") for r in rs]),
        "unrec_per_min_pooled": rnd(groups / umins, 3) if umins else None,
        "bad_share": rnd(sum(1 for r in rs if is_bad(r)) / len(rs), 3) if rs else None,
        "loss_post_fec_per_min_median": med([r.get("loss_post_fec_per_min") for r in rs]),
        "stale_per_min_median": med([r.get("stale_per_min") for r in rs]),
        "panel_never_shown_per_min_median": med([r.get("panel_never_shown_per_min") for r in rs]),
        "press_to_shown_p50_median": med([r.get("press_to_shown_p50_ms") for r in rs]),
    }


def _iqr(vals):
    lo, hi = pct(vals, 0.25), pct(vals, 0.75)
    return (hi - lo) if lo is not None and hi is not None else None


def trial_read(rows):
    """B267: the trial's numbers by arm and by link, and the rule's verdict (only from the table; changes nothing)."""
    sel = [r for r in rows if r.get("trial_arm") in TRIAL_ARMS and r.get("played") == "yes"
           and (r.get("length_s") or 0) >= TRIAL_MIN_LEN_S]
    by = {a: [r for r in sel if r["trial_arm"] == a] for a in TRIAL_ARMS}
    out = {"rule": TRIAL_RULE, "arms": {}}
    for a, rs in by.items():
        out["arms"][a] = {"all": _arm_stats(rs), "slow_link": _arm_stats([r for r in rs if r.get("slow_link") is True]),
                          "other_link": _arm_stats([r for r in rs if r.get("slow_link") is not True])}
    n = {a: len(by[a]) for a in TRIAL_ARMS}
    ns = {a: out["arms"][a]["slow_link"]["sessions"] for a in TRIAL_ARMS}
    out["counts"] = {a: {"play": n[a], "slow_link": ns[a]} for a in TRIAL_ARMS}
    missing = [f"{a}: {max(0, TRIAL_MIN_PLAY - n[a])} more play sessions" for a in TRIAL_ARMS if n[a] < TRIAL_MIN_PLAY]
    missing += [f"{a}: {max(0, TRIAL_MIN_SLOW - ns[a])} more slow-link sessions" for a in TRIAL_ARMS if ns[a] < TRIAL_MIN_SLOW]
    if missing:
        out["verdict"], out["why"] = "not yet", "; ".join(missing)
        return out
    t_slow = out["arms"]["today"]["slow_link"]["unrec_per_min_pooled"]
    f_slow = out["arms"]["fec"]["slow_link"]["unrec_per_min_pooled"]
    worse_by = []
    for key in ("stale_per_min", "press_to_shown_p50_ms"):
        tv = [r.get(key) for r in by["today"]]
        t_med, spread, f_med = med(tv), _iqr(tv), med([r.get(key) for r in by["fec"]])
        if None not in (t_med, spread, f_med) and f_med > t_med + spread:
            worse_by.append(key)
    if t_slow is None or f_slow is None:
        out["verdict"], out["why"] = "not yet", "unrecoverable groups not recorded in the slow-link sessions"
    elif f_slow < 0.5 * t_slow and not worse_by:
        out["verdict"], out["why"] = "better", f"slow-link unrecoverable a minute {f_slow} against {t_slow}"
    elif t_slow < 0.5 * f_slow or worse_by:
        out["verdict"] = "worse"
        out["why"] = f"slow-link unrecoverable a minute {f_slow} against {t_slow}" + (
            "; worse beyond today's spread: " + ", ".join(worse_by) if worse_by else "")
    else:
        out["verdict"], out["why"] = "neither", f"slow-link unrecoverable a minute {f_slow} against {t_slow}"
    return out


def trial_line(res):
    c = res["counts"]
    head = "trial fec: today %d play (%d slow-link), fec %d (%d)" % (
        c["today"]["play"], c["today"]["slow_link"], c["fec"]["play"], c["fec"]["slow_link"])
    if res["verdict"] == "not yet":
        return head + "; not yet"
    return head + "; %s (%s)" % (res["verdict"].upper(), res["why"])


def trial(paths, out=print, write=True, now=None):
    """B267: `session_review.py trial` -- the numbers by arm and the rule's line; a proposal row when the rule is
    met (BETTER or WORSE), once a verdict; nothing changed."""
    res = trial_read(read_table(paths.table))
    out(trial_line(res))
    out(json.dumps(res["arms"], sort_keys=True))
    if write and res["verdict"] in ("better", "worse"):
        prev = [p for p in read_table(paths.proposals) if p.get("kind") == "home_trial"]
        if not prev or prev[-1].get("verdict") != res["verdict"]:
            os.makedirs(os.path.dirname(paths.proposals), exist_ok=True)
            with open(paths.proposals, "a") as fh:
                fh.write(json.dumps({"schema": "privyhub_session_review_proposal_v1", "kind": "home_trial",
                                     "at_utc": iso(now or time.time()), "verdict": res["verdict"], "why": res["why"],
                                     "counts": res["counts"], "rule": TRIAL_RULE,
                                     "proposal": ("adopt the fec arm on the direct path for tv (PRIVYHUB_FEC_SCHEME_LAN=xor8_2)"
                                                  if res["verdict"] == "better" else "end the trial; keep today's scheme"),
                                     "changed": "nothing; adoption is the user's"}) + "\n")
    return res


DISPLAY_RE = re.compile(r"^(\d+)x(\d+)@([\d.]+)$")


def display_fields(rep, hb):
    """B247: the display's active mode -- the report's `display_mode`, else the heartbeat rows'; empty when neither."""
    dm = rep.get("display_mode") if isinstance(rep.get("display_mode"), dict) else None
    modes = [r["display_mode"] for _, r in hb if isinstance(r.get("display_mode"), str)]
    if dm:
        return {"display_width": dm.get("width"), "display_height": dm.get("height"), "display_refresh_hz": dm.get("refresh_hz"),
                "display_changed": dm.get("changed"), "display_modes_seen": dm.get("modes_seen"), "display_from": "report"}
    if modes:
        m = DISPLAY_RE.match(modes[-1])
        seen = list(dict.fromkeys(modes))
        return {"display_width": int(m.group(1)) if m else None, "display_height": int(m.group(2)) if m else None,
                "display_refresh_hz": float(m.group(3)) if m else None, "display_changed": len(seen) > 1,
                "display_modes_seen": seen[:16], "display_from": "heartbeat"}
    return {"display_width": None, "display_height": None, "display_refresh_hz": None, "display_changed": None,
            "display_modes_seen": None, "display_from": None}


def build_row(start, end, rep, host, keeper, wan, glog, hb, hs, fr, rec, gaps, on=()):
    length = end - start
    mins = length / 60.0 if length > 0 else None
    dec = rep.get("decoder") or {}
    vid = rep.get("video") or {}
    aud = rep.get("audio") or {}
    ctl = rep.get("controller") or {}
    therm = rep.get("thermal") or {}
    system = None
    if keeper and (keeper.get("system") or keeper.get("core")):
        system = keeper.get("system") or CORE_SYSTEM.get(keeper.get("core"), keeper.get("core"))
    elif glog:
        system = glog[2]
    if system == "gamecube":
        system = "gc"
    # pads joined: the heartbeat's max, else the report's
    hb_joined = [r["joined"] for _, r in hb if r.get("joined") is not None]
    hb_pads = [r["pads"] for _, r in hb if r.get("pads") is not None]
    pads = max(hb_joined) if hb_joined else (rep.get("players_joined") if rep.get("players_joined") is not None else
                                            (len(rep["pad_slots"]) if isinstance(rep.get("pad_slots"), list) and rep["pad_slots"] else
                                             (keeper.get("players") if keeper else None)))
    if pads is None and hb_pads:
        pads = max(hb_pads)
    upd = [r["upd"] for _, r in hb if r.get("upd") is not None]
    pad_updates = (max(upd) - min(upd)) if len(upd) >= 2 else None
    motion = ctl.get("motion_events")
    # the play rule
    if length < 60:
        played, why = "no", "under 60 s"
    elif pads is None:
        played, why = "not known", "pads and pad input not recorded (before 2026-11-03)"
    elif not pads:
        played, why = "no", "no pad joined"
    elif (pad_updates is not None and pad_updates > 0) or (pad_updates is None and isinstance(motion, (int, float)) and motion > 0):
        played, why = "yes", "pads joined and pad input seen"
    else:
        played, why = "no", "no pad input (unattended)"
    # wan measures
    wm = (wan or {}).get("measures") or {}

    def wv(name, *keys):
        v = (wm.get(name) or {}).get("value")
        for k in keys:
            v = v.get(k) if isinstance(v, dict) else None
        return v
    windows = (wan or {}).get("windows")
    starved = ((wan or {}).get("window_counts") or {}).get("starved")
    rtt50 = wv("rtt_ms", "p50")
    rtt95 = wv("rtt_ms", "p95")
    if rtt50 is None and keeper:
        rtt50, rtt95 = keeper.get("rtt_p50_ms"), keeper.get("rtt_p95_ms")
    lost = vid.get("lost_packets")
    rec_p = vid.get("fec_recovered_packets")
    pauses = {}
    for _, r in rec:
        ev = r["event"]
        if ev in ("session_started", "session_ended", "resumed", "remote_config"):
            continue
        k = ev if ev not in ("surface_lost", "desync_pause", "input_release") else \
            ev + ":" + str(r.get("reason") or r.get("trigger") or r.get("why") or "none")
        pauses[k] = pauses.get(k, 0) + 1
    n_pause = sum(v for k, v in pauses.items() if k.split(":")[0] in ("desync_pause", "client_stall", "surface_lost", "gave_up_saved"))
    holds = sum(v for k, v in pauses.items() if k.startswith("input_release"))
    gap_ms = [r["gap_ms"] for _, r in gaps if r.get("gap_ms") is not None]
    frames = [r["frames"] for _, r in fr if r.get("frames") is not None]
    rungs_at, steps = rung_times(start, end, (keeper or {}).get("start_rung"), (keeper or {}).get("rung_history"))
    path = wv("overlay_path") or ((keeper or {}).get("path_class"))
    path = {"direct": "remote-direct", "relayed": "remote-relayed"}.get(path, path)
    # B289: an overlay session the hub found at home (PRIVYHUB_OVERLAY_HOME_START=1) reads overlay-home (no row = today)
    if any(r.get("event") == "remote_config" and r.get("class") == "overlay-home" for _, r in rec):
        path = "overlay-home"
    prof = None
    if rep.get("encoder_gop_frames") is not None:
        prof = "gop%s fec%s alpha%s %s" % (rep.get("encoder_gop_frames"), rep.get("fec_group_size") if rep.get("fec_enabled") else "off",
                                           rep.get("host_alpha"), rep.get("capture_backend") or "?")
    therm_hb = [r["thermal"] for _, r in hb if r.get("thermal") is not None]
    rssi = [r["rssi"] for _, r in hb if r.get("rssi") is not None]
    tx = [r["tx"] for _, r in hb if r.get("tx") is not None]
    rendered_fps = None
    if vid.get("frames") is not None and length > 0:
        rendered_fps = vid["frames"] / length
    row = {
        "schema": SCHEMA, "id": session_id(start, system), "start_utc": iso(start), "end_utc": iso(end),
        "length_s": round(length), "system": system, "pads_joined": pads,
        # B237: the device (THE DEVICE RULE)
        **device_fields(rep, hb),
        "pad_updates": pad_updates, "pad_motion_events": motion,
        "played": played, "played_why": why,
        "path": path, "profile": prof, "start_rung": (keeper or {}).get("start_rung"),
        "encoder_cap_kbps": rep.get("encoder_bitrate_kbps"), "rung_s": rungs_at, "rung_steps": steps,
        "top_rung": max(int(k) for k in rungs_at) if rungs_at else None,
        "rung_steps_up": None if steps is None else sum(1 for s in steps if s["to"] > s["from"]),
        "rung_steps_down": None if steps is None else sum(1 for s in steps if s["to"] < s["from"]),
        "stale_drops": dec.get("stale_output_drops"),
        "stale_per_min": rnd(dec["stale_output_drops"] / mins, 2) if dec.get("stale_output_drops") is not None and mins else None,
        "wan_stale_per_min": (wan or {}).get("stale_per_min"),
        "windows": windows, "starved_windows": starved,
        "wan_closed_utc": (_dt.datetime.fromtimestamp(wan["closed_unix_s"], _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ") if wan else None),
        "starved_share": rnd(starved / windows, 3) if windows and starved is not None else None,
        "queue_max": dec.get("max_queue_depth"), "wan_queue_max": wv("queue_depth", "max"),
        "rtt_p50_ms": rtt50, "rtt_p95_ms": rtt95,
        "loss_pre_fec_per_min": wv("packet_loss_per_min", "pre_fec") if wan else
        (rnd((lost + (rec_p or 0)) / mins, 2) if lost is not None and mins else None),
        "loss_post_fec_per_min": wv("packet_loss_per_min", "post_fec") if wan else (rnd(lost / mins, 2) if lost is not None and mins else None),
        "audio_underruns": aud.get("underruns"),
        "audio_underruns_per_10min": rnd(aud["underruns"] / mins * 10, 2) if aud.get("underruns") is not None and mins else None,
        "pauses": pauses if rec else None, "pauses_n": n_pause if rec else None,
        "pauses_per_10min": rnd(n_pause / mins * 10, 2) if rec and mins else None, "input_holds": holds if rec else None,
        "ctrl_silences": len(gap_ms) if gaps or keeper else None, "ctrl_silence_max_ms": max(gap_ms) if gap_ms else None,
        "keeper_silences": (keeper or {}).get("silences"),
        "hub_load1_p50": med([r["load1"] for _, r in hs]), "hub_load1_max": max([r["load1"] for _, r in hs if r.get("load1") is not None], default=None),
        "hub_temp_max_c": max([r["temp"] for _, r in hs if r.get("temp") is not None], default=None) if hs else host.get("host_thermal_c"),
        "hub_encoder_cpu_p50": med([r["enc_cpu"] for _, r in hs]), "hub_emulator_cpu_p50": med([r["emu_cpu"] for _, r in hs]),
        "hub_sent_fps_p50": med(frames), "hub_sent_fps_p05": pct(frames, 0.05),
        "hub_send_call_avg_us": wv("sender_pacing", "send_call_avg_us"), "hub_send_call_max_us": wv("sender_pacing", "send_call_max_us"),
        "emulator_speed": None,   # not recorded at the hub (no frame-time or speed counter is logged)
        "hub_on_time": (None if not frames else (pct(frames, 0.05) is not None and pct(frames, 0.05) >= 58)),
        "onn_rendered_fps": rnd(rendered_fps, 2), "onn_dropped_frames": vid.get("dropped_frames"),
        "onn_max_output_gap_ms": dec.get("max_output_gap_ms"),
        "onn_thermal_max": max(therm_hb) if therm_hb else therm.get("status_max"),
        "link_rssi_p50": med(rssi), "link_rssi_min": min(rssi) if rssi else None, "link_tx_mbps_p50": med(tx),
        "keeper_rssi": (keeper or {}).get("rssi"),
        # B234: the client report's press timing (debug.privyhub.press_timing=1 with PRIVYHUB_PRESS_TIMING=1); empty when absent
        **press_fields(rep.get("press_timing")),
        # B243: what the eye sees, when measured (empty otherwise)
        **shown_fields(rep, fr, mins),
        # B247: the display's active mode (empty from older apps)
        **display_fields(rep, hb),
        # B266: the home trial's arm and the measures its rule reads (empty when absent)
        **trial_fields(rep, host, hb, mins),
        # B246: the onn's own load (PRIVYHUB_ONN_SAMPLER=1; empty otherwise)
        **onn_fields(on),
        "sources": {"client_report": True, "keeper_row": bool(keeper), "wan_row": bool(wan), "game_log": bool(glog),
                    "heartbeat_rows": len(hb), "host_samples": len(hs), "frame_rows": len(fr), "recovery_rows": len(rec),
                    "ctrl_gap_rows": len(gaps)},
    }
    return row


def launch_only_row(g):
    t0, last, system, players = g
    return {"schema": SCHEMA, "id": session_id(t0, "gc" if system == "gamecube" else system), "start_utc": iso(t0),
            "end_utc": iso(last), "length_s": round(last - t0), "system": system, "pads_joined": None,
            "device_class": None, "screen": None, "device_from": "not known (launch only)", "app_version": None,
            "played": "no", "played_why": "launch only (no stream report: bench, solo-less test or launch check)",
            "sources": {"client_report": False, "game_log": True}}


# ------------------------------------------------------------------------------------------------------ ingest
def read_table(path):
    return list(jsonl(path)) if os.path.exists(path) else []


def live_now(paths, now=None, quiet_s=120):
    """A session is live if the newest heartbeat row is younger than quiet_s, or the live log was written then."""
    now = now or time.time()
    p = os.path.join(paths.games, "native_stream_heartbeat.log")
    try:
        return now - os.path.getmtime(p) < quiet_s
    except OSError:
        return False


def hb_runs(hb, gap_s=20.0):
    """Unbroken runs of the client's 2-s heartbeat rows: a new run at a gap over gap_s or a sequence reset."""
    runs, cur, prev = [], [], None
    for t, r in hb:
        if cur and (t - cur[-1][0] > gap_s or (r.get("seq") is not None and prev is not None and r["seq"] < prev)):
            runs.append(cur)
            cur = []
        cur.append((t, r))
        prev = r.get("seq")
    if cur:
        runs.append(cur)
    out = []
    for run in runs:
        if len(run) < 2:
            continue
        el = run[0][1].get("elapsed")
        t0 = run[0][0] - (el / 1000.0 if isinstance(el, (int, float)) and 0 <= el < 30000 else 0.0)
        out.append((t0, run[-1][0]))
    return out


def ingest(paths, settle_min=10.0, now=None, out=print, emu=False):
    now = now or time.time()
    have = {r["id"] for r in read_table(paths.table)}
    reps = [x for x in decoder_reports(paths) if x[1] <= now - settle_min * 60]
    hb = load_stream(paths, "native_stream_heartbeat.log", "received_at_utc", ex_heartbeat)
    # streams the client never closed with a report (the app left, the onn slept): heartbeat runs no report covers
    spans = [(x[0], x[1]) for x in reps]
    for t0, t1 in hb_runs(hb):
        if t1 > now - settle_min * 60:
            continue
        cover = sum(max(0.0, min(t1, b) - max(t0, a)) for a, b in spans)
        if cover < 0.5 * max(1.0, t1 - t0):
            reps.append((t0, t1, {"duration_ms": (t1 - t0) * 1000.0}, {}))
    reps.sort(key=lambda x: x[0])
    glogs = game_logs(paths)
    # which game log each stream belongs to: the latest launch at or before the stream's start (+20 s), still
    # running at the start
    used = set()
    cand = []
    for start, end, rep, host in reps:
        g = None
        for i in range(len(glogs) - 1, -1, -1):
            gl = glogs[i]
            if gl[2] == "party":
                continue
            if gl[0] <= start + 20 and gl[1] >= start - 5:
                g = gl
                used.add(i)
                break
            if gl[0] < start - 86400:
                break
        cand.append((start, end, rep, host, g))
    keeper_rows = [r for r in jsonl(os.path.join(paths.diag, "sessions.jsonl")) if ts(r.get("end_utc"))]
    wan_rows = [r for r in jsonl(paths.wan) if r.get("closed_unix_s")]
    new = []
    for start, end, rep, host, g in cand:
        k = nearest(keeper_rows, end, 15, lambda r: ts(r["end_utc"]))
        system = (k.get("system") or CORE_SYSTEM.get(k.get("core"), k.get("core"))) if k else (g[2] if g else None)
        sid = session_id(start, "gc" if system == "gamecube" else system)
        if sid not in have:
            new.append((start, end, rep, host, g, k))
    launch_only = []
    for i, g in enumerate(glogs):
        if i in used or g[2] == "party" or g[1] > now - settle_min * 60:
            continue
        r = launch_only_row(g)
        if r["id"] not in have:
            launch_only.append(r)
    added = []
    if new:
        since = min(x[0] for x in new) - 120
        hs = load_stream(paths, "host_resource_samples.jsonl", "at_utc", ex_host, since)
        fr = load_stream(paths, "native_frame_sizes.jsonl", "at_utc", ex_frames, since)
        rec = load_stream(paths, "native_stream_recovery.log", "at_utc", ex_recovery, since)
        gaps = load_stream(paths, "native_stream_ctrl_gaps.log", "start_utc", ex_gap, since)
        onn = load_stream(paths, "onn_samples.jsonl", "at_utc", ex_onn, since)      # B246
        climb = load_stream(paths, "adaptive_bitrate_shadow.jsonl", "at_utc", ex_climb, since)   # B325
        gc_files = gc_vblank_files(paths.repo) if emu else []                      # B278
        starts = sorted(x[0] for x in cand)
        used_wan = {ts(r.get("wan_closed_utc")) for r in read_table(paths.table) if r.get("wan_closed_utc")}
        used_wan = {round(x, 3) for x in used_wan if x}
        import bisect
        for start, end, rep, host, g, k in new:
            i = bisect.bisect_right(starts, start)
            w = wan_match(wan_rows, start, end, starts[i] if i < len(starts) else None, used_wan)
            if w:
                used_wan.add(round(w["closed_unix_s"], 3))
            row = build_row(start, end, rep, host, k, w, g, window(hb, start, end + 1), window(hs, start, end),
                            window(fr, start, end), window(rec, start - 1, end + 2), window(gaps, start, end),
                            window(onn, start, end))
            if emu:   # B278 (absent: emulator_speed None, as before)
                row["emulator_speed"] = emu_speed(row, fr, gc_files)
            row["opal_faults"] = opal_faults(paths, start, end)   # B284 (None: no read of the Opal covered it)
            cs = climb_steps(window(climb, start, end), start)   # B325: no climb row = no key (today's row)
            if cs:
                row["climb_steps"] = cs
            if "video" not in rep:
                row["sources"]["client_report"] = False
                row["played_why"] += " (no client end-of-session report: heartbeat rows only)"
            added.append(row)
    rows = sorted(added + launch_only, key=lambda r: r["start_utc"])
    if rows:
        os.makedirs(os.path.dirname(paths.table), exist_ok=True)
        with open(paths.table, "a") as fh:
            for r in rows:
                fh.write(json.dumps(r, sort_keys=True) + "\n")
    play = sum(1 for r in rows if r["played"] == "yes")
    out("ingest: %d added (%d play, %d not play or not known), %d already in the table -> %s"
        % (len(rows), play, len(rows) - play, len(have), os.path.relpath(paths.table, paths.repo)))
    return rows


# ------------------------------------------------------------------------------------------------------ review
def comparable(history, row, min_n=8):
    """B237: like with like -- the play sessions of the same device class (None with None), then of those the same
    system and pad count when there are min_n of them."""
    dev = row.get("device_class")
    pool = [h for h in history if h.get("device_class") == dev]
    name = DEVICE_NAME.get(dev, str(dev))
    same = [h for h in pool if h.get("system") == row.get("system") and h.get("pads_joined") == row.get("pads_joined")]
    if len(same) >= min_n:
        return same, "%s, same system and pad count" % name
    return pool, "all play sessions of %s" % name


def place(vals, x):
    """(rank, of, better): rank 1 = the worst (none larger), of = the history + this one, better = the share of the
    history strictly better (smaller) than x. Ties are not worse: a measure everyone shares picks nothing out."""
    v = [y for y in vals if y is not None]
    return 1 + sum(1 for y in v if y > x), len(v) + 1, (sum(1 for y in v if y < x) / len(v)) if v else 0.0


def plain_line(row, scores, basis):
    sysname = {"ps1": "PS1", "ps2": "PS2", "gc": "GameCube", "snes": "SNES", "n64": "N64"}.get(row.get("system"), str(row.get("system")))
    pads = row.get("pads_joined")
    pw = {1: "one pad", 2: "two pads", 3: "three pads", 4: "four pads"}.get(pads, "%s pads" % pads)
    head = "%s, %s, %s, %d min" % (DEVICE_NAME.get(row.get("device_class"), "device not known"), sysname, pw,
                                   round((row.get("length_s") or 0) / 60))
    worst = sorted((s for s in scores if s["value"] is not None), key=lambda s: -s["better_share"])
    if not worst:
        return head + ": nothing measured to compare."
    w = worst[0]
    if w["better_share"] < 0.5:
        verdict = "better than most of %d (%s)" % (w["of"], basis)
    else:
        verdict = "%s %s — %s of %d" % (w["label"], w["value"], "the worst" if w["rank"] == 1 else "number %d worst" % w["rank"], w["of"])
    why = []
    up = row.get("rung_steps_up")
    if up and (row.get("stale_per_min") or 0) > 0:
        why.append("the ladder climbed %d time%s while %s dropped late frames" % (up, "" if up == 1 else "s",
                                                                                DEVICE_NAME.get(row.get("device_class"), "the device")))
    if row.get("hub_sent_fps_p05") is not None and row["hub_sent_fps_p05"] < 55:
        why.append("the hub sent under 55 frames a second in its worst seconds")
    return head + ": " + verdict + ("; " + "; ".join(why) if why else "") + "."


def review(paths, session=None, out=print, write=True):
    rows = [r for r in read_table(paths.table) if r.get("played") == "yes"]
    if not rows:
        out("review: no play sessions in the table")
        return None
    rows.sort(key=lambda r: r["start_utc"])
    row = rows[-1] if session is None else next((r for r in rows if r["id"] == session), None)
    if row is None:
        out("review: %s is not a play session in the table" % session)
        return None
    history = [r for r in rows if r["start_utc"] < row["start_utc"]]
    comp, basis = comparable(history, row)
    scores = []
    for m, label in MEASURES:
        x = row.get(m)
        if x is None:
            scores.append({"measure": m, "label": label, "value": None, "rank": None, "of": None})
            continue
        rank, of, better = place([h.get(m) for h in comp], x)
        scores.append({"measure": m, "label": label, "value": x, "rank": rank, "of": of, "better_share": round(better, 3),
                       "p50": med([h.get(m) for h in comp]), "p90": pct([h.get(m) for h in comp], 0.9)})
    line = plain_line(row, scores, basis)
    rec = {"schema": REVIEW_SCHEMA, "id": row["id"], "reviewed_at_utc": iso(time.time()), "basis": basis,
           "history_n": len(history), "comparable_n": len(comp), "scores": scores, "line": line}
    props = proposals(history + [row])
    if write:
        os.makedirs(os.path.dirname(paths.reviews), exist_ok=True)
        with open(paths.reviews, "a") as fh:
            fh.write(json.dumps(rec, sort_keys=True) + "\n")
        os.makedirs(os.path.dirname(paths.proposals), exist_ok=True)
        with open(paths.proposals, "a") as fh:
            for p in props:
                p["after"] = row["id"]
                fh.write(json.dumps(p, sort_keys=True) + "\n")
    out(line)
    return rec


def proposals(rows, min_each=5):
    """Settings the record says would have helped, with the sessions that say so, made per device class (B237: a
    proposal never mixes the onn's sessions with the tablet's). Never applied."""
    out = []
    for dev in sorted({r.get("device_class") for r in rows}, key=lambda d: (d is None, str(d))):
        for p in proposals_one([r for r in rows if r.get("device_class") == dev], min_each):
            p["device_class"] = dev
            p["proposal"] = "%s: %s" % (DEVICE_NAME.get(dev, str(dev)), p["proposal"])
            out.append(p)
    return out


def proposals_one(rows, min_each=5):
    out = []
    # 1. Rung steps up with lateness: sessions where the ladder climbed and stale drops rose vs sessions held.
    climbed = [r for r in rows if (r.get("rung_steps_up") or 0) > 0 and r.get("stale_per_min") is not None]
    held = [r for r in rows if r.get("rung_steps_up") == 0 and r.get("stale_per_min") is not None]
    if len(climbed) >= min_each and len(held) >= min_each:
        a, b = med([r["stale_per_min"] for r in climbed]), med([r["stale_per_min"] for r in held])
        if a is not None and b is not None and a > 2 * max(b, 0.1):
            out.append({"proposal": "cap the remote ladder lower or hold it while the screen drops late frames",
                        "evidence": "late frames a minute, median %s where the ladder climbed (n=%d) vs %s where it did not (n=%d)" % (a, len(climbed), b, len(held)),
                        "sessions": [r["id"] for r in sorted(climbed, key=lambda r: -r["stale_per_min"])[:10]],
                        "status": "proposed, not adopted"})
    # 2. Per pad count: four-pad sessions worse than one/two-pad on the same system.
    for system in sorted({r.get("system") for r in rows if r.get("system")}):
        four = [r for r in rows if r.get("system") == system and (r.get("pads_joined") or 0) >= 3 and r.get("stale_per_min") is not None]
        few = [r for r in rows if r.get("system") == system and (r.get("pads_joined") or 0) in (1, 2) and r.get("stale_per_min") is not None]
        if len(four) >= min_each and len(few) >= min_each:
            a, b = med([r["stale_per_min"] for r in four]), med([r["stale_per_min"] for r in few])
            if a is not None and b is not None and a > 2 * max(b, 0.1):
                starts = sorted({r.get("start_rung") for r in four if r.get("start_rung") is not None})
                out.append({"proposal": "%s with three or four pads: hold the ladder at its start rung (%s), no climb; a lower rung needs a new rung"
                            % (system, "/".join(map(str, starts)) or "not recorded"),
                            "evidence": "late frames a minute, median %s with 3-4 pads (n=%d) vs %s with 1-2 (n=%d)" % (a, len(four), b, len(few)),
                            "sessions": [r["id"] for r in four][:10], "status": "proposed, not adopted"})
    return out


# ------------------------------------------------------------------------------------------- catchup and hook
NIGHTLY = (4 * 60 + 30, 5 * 60 + 30)   # 04:30-05:30Z
GUARD_MIN = 45


def in_quiet_window(t):
    d = _dt.datetime.fromtimestamp(t, _dt.timezone.utc)
    m = d.hour * 60 + d.minute
    a, b = NIGHTLY[0] - GUARD_MIN, NIGHTLY[1]
    return a <= m < b


def lower_priority():
    """The lowest CPU priority (nice 19) and the idle I/O class (ioprio_set, x86-64 syscall 251); the timer's unit
    sets both again (Nice=19, IOSchedulingClass=idle, CPUSchedulingPolicy=idle)."""
    try:
        os.nice(19)
    except OSError:
        pass
    try:
        import ctypes
        import platform
        if platform.machine() == "x86_64":
            ctypes.CDLL(None, use_errno=True).syscall(251, 1, 0, 3 << 13)   # IOPRIO_WHO_PROCESS, self, CLASS_IDLE
    except Exception:
        pass


def opal_faults(paths, start, end):
    """B284: the Opal's radio faults kept by update_check.py for this session's span; None where no read covered it."""
    try:
        import update_check
        return update_check.faults_in(paths.repo, start, end)
    except Exception:
        return None


def live_updates(paths, now):
    """B283: the update check's daily part (the Opal's faults first, so the rows ingest adds count them), only on the
    hub's own repo: a test's made-up folder never reaches the Opal, apt or the network."""
    if os.path.realpath(paths.repo) != os.path.realpath(REPO):
        return []
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import update_check
        return update_check.daily(update_check.Ctx(repo=paths.repo, now=now))
    except Exception as e:     # never stops the catch-up
        return ["updates: the check failed (%s)" % type(e).__name__]


def catchup(paths, now=None, out=print, settle_min=10.0, updates=live_updates):
    now = now or time.time()
    if in_quiet_window(now):
        out("catchup: in the nightly window or the 45 minutes before it; nothing done. catchup: 0 added, 0 skipped as not play")
        return 0, 0
    if live_now(paths, now):
        out("catchup: a session is live; nothing done (the next run picks it up). catchup: 0 added, 0 skipped as not play")
        return 0, 0
    lower_priority()
    upd = updates(paths, now) if updates else []     # B283 / B284: before ingest, so new rows count the faults
    rows = ingest(paths, settle_min=settle_min, now=now, out=lambda s: None)
    play = [r for r in rows if r["played"] == "yes"]
    for r in play:
        review(paths, r["id"], out=lambda s: None)
    raw_line = []
    keep_raw(paths, now=now, out=raw_line.append)      # B232: every play session without a raw copy, backfill included
    out("catchup: %d added, %d skipped as not play; %s" % (len(play), len(rows) - len(play), raw_line[0]))
    # B267: the home trial's one line, only once the table holds a trial session (none: today's output)
    if any(r.get("trial_arm") in TRIAL_ARMS for r in read_table(paths.table)):
        trial(paths, out=lambda s, _o=out: _o("catchup: " + s) if s.startswith("trial") else None)
    # B281: the air's one line, only once the table holds a qualifying session (none: today's output)
    a = air_catchup_line(paths, now=now)
    if a:
        out("catchup: " + a)
    for u in upd or ():       # B283: one line only when something waits; B284: the radio's faults, per session
        out("catchup: " + u)
    return len(play), len(rows) - len(play)


# ------------------------------------------------------------------------------------------- B232: raw rows kept
RAW_SOURCES = (("heartbeat", "native_stream_heartbeat.log", "received_at_utc", "sequence"),
               ("frames", "native_frame_sizes.jsonl", "at_utc", None),
               ("host", "host_resource_samples.jsonl", "at_utc", None),
               ("recovery", "native_stream_recovery.log", "at_utc", "event"),
               ("ladder", "adaptive_bitrate_shadow.jsonl", "at_utc", "event"),
               ("onn", "onn_samples.jsonl", "at_utc", None))     # B246 (only with the sampler; absent: no rows)
# Keys never copied: pad ids, game paths, device names, anything that could name a place or a thing.
RAW_DROP_KEYS = {"pad", "pads", "state_file", "keys", "devices", "device_args", "title", "serial", "mac", "ssid",
                 "address", "ip", "endpoint", "capture_description", "label_text"}
RAW_BATCH = 25


def scrub(o):
    """A copy with RAW_DROP_KEYS removed at every depth, any key naming a file or path (but path_class) removed,
    and any string holding a path separator removed."""
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            kl = str(k).lower()
            if kl in RAW_DROP_KEYS or (("file" in kl or "path" in kl) and kl != "path_class"):
                continue
            if isinstance(v, str) and ("/" in v or "\\" in v):
                continue
            out[k] = scrub(v)
        return out
    if isinstance(o, list):
        return [scrub(v) for v in o if not (isinstance(v, str) and ("/" in v or "\\" in v))]
    return o


def raw_dir(paths):
    return os.path.join(os.path.dirname(paths.table), "raw")


def raw_index(paths):
    idx = {}
    for r in jsonl(os.path.join(raw_dir(paths), "index.jsonl")):
        if r.get("id"):
            idx[r["id"]] = r
    return idx


def _file_span(p, tkey):
    """(first t, last t) of a log file from its first and last parsable rows; (None, None) if none."""
    first = last = None
    try:
        with open(p, "rb") as fh:
            for line in fh:
                try:
                    first = ts(json.loads(line).get(tkey))
                except ValueError:
                    continue
                if first is not None:
                    break
            fh.seek(0, 2)
            size = fh.tell()
            fh.seek(max(0, size - 262144))
            for line in fh.read().splitlines()[::-1]:
                try:
                    last = ts(json.loads(line).get(tkey))
                except ValueError:
                    continue
                if last is not None:
                    break
    except OSError:
        pass
    return first, last


def keep_raw(paths, now=None, out=print):
    """B232: for every play session in the table without a raw copy, its rows from every kept copy of the five
    logs, scrubbed, into raw/<id>.jsonl.gz (temp file, then a rename). Never twice, never removed; a session with no
    rows anywhere is noted "summary only". Returns (with_raw, new, summary_only, bytes)."""
    import bisect
    import gzip
    rdir = raw_dir(paths)
    idx = raw_index(paths)
    play = sorted((r for r in read_table(paths.table) if r.get("played") == "yes"), key=lambda r: r["start_utc"])
    todo = [r for r in play if r["id"] not in idx and not os.path.exists(os.path.join(rdir, r["id"] + ".jsonl.gz"))]
    new = 0
    if todo:
        os.makedirs(rdir, exist_ok=True)
        spans = {}
        for src, name, tkey, _ in RAW_SOURCES:
            spans[src] = [(p,) + _file_span(p, tkey) for p in paths.stream_files(name)]
        for b in range(0, len(todo), RAW_BATCH):
            batch = todo[b:b + RAW_BATCH]
            win = [(ts(r["start_utc"]) - 1, ts(r["end_utc"]) + 2, r["id"]) for r in batch]
            starts = [w[0] for w in win]
            lo, hi = min(w[0] for w in win), max(w[1] for w in win)
            got = {w[2]: {} for w in win}
            for src, name, tkey, kkey in RAW_SOURCES:
                for p, f0, f1 in spans[src]:
                    if f0 is not None and f1 is not None and (f1 < lo or f0 > hi):
                        continue
                    for row in jsonl(p):
                        t = ts(row.get(tkey))
                        if t is None or t < lo or t > hi:
                            continue
                        i = bisect.bisect_right(starts, t) - 1
                        for j in (i, i - 1):
                            if 0 <= j < len(win) and win[j][0] <= t <= win[j][1]:
                                key = (src, round(t, 3), str(row.get(kkey)) if kkey else "")
                                got[win[j][2]].setdefault(key, json.dumps(
                                    {"src": src, "t": iso(t), "row": scrub(row)}, sort_keys=True))
            for r in batch:
                rows = got[r["id"]]
                counts = {}
                for (src, _, _) in rows:
                    counts[src] = counts.get(src, 0) + 1
                entry = {"id": r["id"], "at_utc": iso(time.time()), "rows": counts}
                if rows:
                    final = os.path.join(rdir, r["id"] + ".jsonl.gz")
                    tmp = final + ".tmp"
                    with gzip.open(tmp, "wt", compresslevel=9) as fh:
                        for key in sorted(rows, key=lambda k: (k[1], k[0], k[2])):
                            fh.write(rows[key] + "\n")
                    os.replace(tmp, final)
                    entry.update(status="raw", bytes=os.path.getsize(final))
                    new += 1
                else:
                    entry.update(status="summary only", why="no row of the five logs is kept for its span")
                with open(os.path.join(rdir, "index.jsonl"), "a") as fh:
                    fh.write(json.dumps(entry, sort_keys=True) + "\n")
                idx[r["id"]] = entry
    with_raw = sum(1 for r in play if os.path.exists(os.path.join(rdir, r["id"] + ".jsonl.gz")))
    summary = sum(1 for r in play if (idx.get(r["id"]) or {}).get("status") == "summary only")
    used = sum(os.path.getsize(os.path.join(rdir, f)) for f in os.listdir(rdir)) if os.path.isdir(rdir) else 0
    out("raw: %d play sessions with raw rows (%d new), %d summary only, %.1f MB in %s"
        % (with_raw, new, summary, used / 1e6, os.path.relpath(rdir, paths.repo)))
    return with_raw, new, summary, used



# ------------------------------------------------------------------------------------- B237: the device, once
SET_ASIDE = ".before_b237_set_aside"


def add_device(paths, now=None, out=print):
    """Once: the device columns (THE DEVICE RULE) on every row that has none, from the row's own client report
    (matched on its start, +-1.5 s). The old file is first copied aside (never deleted, never overwritten); the new
    table replaces the old in one rename, and only if the table did not change while this ran. Nothing while a session
    is live or in the nightly window; ingest fills the columns from then on."""
    import shutil
    now = now or time.time()
    if in_quiet_window(now) or live_now(paths, now):
        out("add-device: a session is live or the nightly window is near; nothing done")
        return None
    aside = paths.table + SET_ASIDE
    if os.path.exists(aside):
        out("add-device: %s already exists (it ran once); nothing done" % os.path.basename(aside))
        return None
    if not os.path.exists(paths.table):
        out("add-device: no table; nothing done")
        return None
    with open(paths.table, "rb") as fh:
        before = fh.read()
    rows = [json.loads(l) for l in before.decode().splitlines() if l.strip()]
    reps = decoder_reports(paths)
    import bisect
    starts = [x[0] for x in reps]
    counts = {}
    for r in rows:
        if "device_class" in r:
            counts["kept"] = counts.get("kept", 0) + 1
            continue
        src = r.get("sources") or {}
        rep = None
        if src.get("client_report"):
            t = ts(r.get("start_utc"))
            i = bisect.bisect_left(starts, t - 1.5) if t is not None else len(starts)
            best = None
            for j in range(i, len(reps)):
                if reps[j][0] > t + 1.5:
                    break
                if best is None or abs(reps[j][0] - t) < abs(reps[best][0] - t):
                    best = j
            rep = reps[best][2] if best is not None else None
        if rep is None and str(r.get("played_why", "")).startswith("launch only"):
            f = {"device_class": None, "screen": None, "device_from": "not known (launch only)", "app_version": None}
        elif rep is None and src.get("client_report"):
            f = {"device_class": None, "screen": None, "device_from": "not known (its report not found)", "app_version": None}
        else:
            f = device_fields(rep or {})
        r.update(f)
        k = "%s %s" % (f["device_from"], f["device_class"])
        counts[k] = counts.get(k, 0) + 1
    shutil.copy2(paths.table, aside)
    tmp = paths.table + ".b237_new"
    with open(tmp, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True) + "\n")
    with open(paths.table, "rb") as fh:
        if fh.read() != before:
            os.rename(tmp, tmp + "_not_used")
            out("add-device: the table changed while this ran; nothing replaced (the copy aside and the unused file kept)")
            return None
    os.replace(tmp, paths.table)
    out("add-device: %d rows; %s; the old table kept as %s" % (len(rows), json.dumps(counts, sort_keys=True), os.path.basename(aside)))
    return counts


def after_session(paths, environ=None, out=print, settle_min=2.5, now=None):
    env = os.environ if environ is None else environ
    if env.get(FLAG) != "1":
        return None          # absent = today: nothing runs, nothing printed, nothing written
    return catchup(paths, now=now, out=out, settle_min=settle_min)


# ------------------------------------------------------------------------------------------------- B227 tables
def week_of(row):
    d = _dt.datetime.fromisoformat(row["start_utc"].replace("Z", "+00:00"))
    y, w, _ = d.isocalendar()
    return "%d-W%02d" % (y, w)


def table(rows, key, measures, title, out):
    groups = {}
    for r in rows:
        groups.setdefault(key(r), []).append(r)
    out("\n### " + title)
    out("| group | n | " + " | ".join("%s p50 / p90" % m for m in measures) + " |")
    out("|---|---|" + "---|" * len(measures))
    for g in sorted(groups, key=lambda x: (x is None, str(x))):
        rs = groups[g]
        cells = []
        for m in measures:
            v = [r.get(m) for r in rs if r.get(m) is not None]
            cells.append("%s / %s (n=%d)" % (med(v), pct(v, 0.9), len(v)) if v else "—")
        out("| %s | %d | %s |" % (g, len(rs), " | ".join(cells)))


def bucket(x, edges, unit=""):
    if x is None:
        return "not recorded"
    for e in edges:
        if x < e:
            return "<%s%s" % (e, unit)
    return ">=%s%s" % (edges[-1], unit)


# ------------------------------------------------------------------------------------------------------ B278
# The emulator's speed in a session row (`ingest --emu-speed`, or `emu-speed --table <a copy>` over existing rows).
# GameCube: Dolphin's own vblank times, one line a frame per launch (`LogRenderTimeToFile`, kept by B69 under
# data/games/gamecube/logs/<launch>-vblank_times.txt): the intervals inside the session, anchored at the file's last
# write (the launch's last frame). PS2 and the systems on the capture's timer: only a sign, the hub's unchanged
# pictures (B243's `small_frames`) less the share the 59.94-into-60 beat alone gives (B271): never "full speed".
# Rows with neither (older rows, other hubs) stay empty (None).
EMU_LATE_MS = 25.0                     # a vblank over 1.5 frames: the emulator ran late
EMU_FULL_LATE_PER_MIN = 1.0            # GameCube "full speed": at most one late vblank a minute ...
EMU_FULL_FPS = 59.8                    # ... and a mean at or above 59.8
BEAT_SHARE_PER_MIN = {"ps2": 3.6, "gc": 3.6}    # (60 - 59.94) x 60: one repeat a 16.7-s cycle; RetroArch runs at 60
HALF_RATE_SMALL = 25                   # a 1-s row with 25+ unchanged pictures: about half the pictures repeated
GC_LOGS = os.path.join("data", "games", "gamecube", "logs")


def gc_vblank_files(repo):
    """[(first, last, path)] for each kept launch's vblank file: last = the file's last write; first = last less the
    file's own intervals."""
    out = []
    for path in sorted(glob.glob(os.path.join(repo, GC_LOGS, "*-vblank_times.txt"))):
        try:
            last = os.path.getmtime(path)
            total = sum(float(x) for x in open(path) if x.strip()) / 1000.0
        except (OSError, ValueError):
            continue
        out.append((last - total, last, path))
    return out


def gc_speed(files, start, end):
    """Dolphin's vblank intervals inside [start, end] -> the speed fields, or None when no launch covers it."""
    for first, last, path in files:
        if last < start or first > end:
            continue
        try:
            iv = [float(x) for x in open(path) if x.strip()]
        except (OSError, ValueError):
            return None
        t, inside = last, []
        for ms in reversed(iv):                    # walk back from the last frame
            if start <= t <= end:
                inside.append(ms)
            t -= ms / 1000.0
            if t < start:
                break
        if len(inside) < 60:
            return None
        mins = sum(inside) / 60000.0
        late = sum(1 for x in inside if x > EMU_LATE_MS)
        fps = 1000.0 * len(inside) / sum(inside)
        late_pm = late / mins if mins else None
        return {"source": "dolphin_vblank", "vblanks": len(inside), "emu_fps_mean": rnd(fps, 3),
                "emu_late_per_min": rnd(late_pm, 2), "emu_vblank_max_ms": rnd(max(inside), 1),
                "full_speed": bool(late_pm is not None and late_pm <= EMU_FULL_LATE_PER_MIN and fps >= EMU_FULL_FPS)}
    return None


def small_sign(system, fr):
    """The hub's unchanged pictures over the session's 1-s rows -> a sign (never full_speed), or None without them."""
    small = [r.get("small") for _, r in fr if r.get("small") is not None]
    if not small:
        return None
    mins = len(small) / 60.0
    per_min = sum(small) / mins
    beat = BEAT_SHARE_PER_MIN.get(system, 0.0)
    return {"source": "hub_small_frames", "sign": True, "seconds": len(small), "small_per_min": rnd(per_min, 2),
            "beat_share_per_min": beat, "off_beat_per_min": rnd(max(0.0, per_min - beat), 2),
            "half_rate_seconds_share": rnd(sum(1 for x in small if x >= HALF_RATE_SMALL) / len(small), 3)}


def emu_speed(row, fr, gc_files):
    """B278: one row's emulator_speed: Dolphin's vblanks for GameCube; else the hub's sign; else None."""
    start, end = ts(row.get("start_utc")), ts(row.get("end_utc"))
    if not start or not end:
        return None
    if row.get("system") in ("gc", "gamecube"):
        got = gc_speed(gc_files, start, end)
        if got is not None:
            return got
    return small_sign(row.get("system"), window(fr, start, end))


def emu_speed_table(paths, out=print):
    """B278: emulator_speed filled for every row of a table copy (rewritten in place); the live table is refused."""
    live = os.path.realpath(Paths(repo=paths.repo).table)
    if os.path.realpath(paths.table) == live:
        raise SystemExit("emu-speed: give --table a copy; the hub's own table is not rewritten")
    rows = read_table(paths.table)
    if not rows:
        out("emu-speed: no rows in %s" % paths.table)
        return rows
    since = min(ts(r["start_utc"]) for r in rows if ts(r.get("start_utc"))) - 120
    fr = load_stream(paths, "native_frame_sizes.jsonl", "at_utc", ex_frames, since)
    gcf = gc_vblank_files(paths.repo)
    filled = 0
    for r in rows:
        r["emulator_speed"] = emu_speed(r, fr, gcf)
        filled += r["emulator_speed"] is not None
    with open(paths.table, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r, sort_keys=True) + "\n")
    out("emu-speed: %d of %d rows filled (%d from Dolphin's vblanks, %d a sign from the hub) -> %s"
        % (filled, len(rows), sum(1 for r in rows if (r["emulator_speed"] or {}).get("source") == "dolphin_vblank"),
           sum(1 for r in rows if (r["emulator_speed"] or {}).get("source") == "hub_small_frames"), paths.table))
    return rows


# ------------------------------------------------------------------------- B281: the air read from ordinary play
AIR_MIN_LEN_S = 300
AIR_MIN_EACH = 5
AIR_EVENING_START_H, AIR_EVENING_END_H = 20, 4     # an evening is 20:00-04:00Z, named by the UTC date it starts on
AIR_RULE = ("written 2026-12-02 before any change on the Opal (B281): among the onn's direct-path (lan) play sessions "
            "of 5 minutes or more that carry the arrivals (build F on), split at the --since date (UTC; a session "
            "starting on or after it is 'after'): with 5 or more sessions each side, the change is BETTER if the "
            "arrivals over 50 ms share and the slow-row share (each pooled over the sessions' counts) are both under "
            "two thirds of before's; WORSE if either is over one and a half times before's; else NOT SHOWN. Under 5 "
            "a side, or a share unrecorded on a side: NOT YET with the counts. A proposal row when BETTER, WORSE or "
            "NOT SHOWN; nothing changed")
# The width, from the rates (the onn's heartbeat carries the channel, link_frequency_mhz, but no width). Each rate the
# app reports (Android's whole Mbps, rounded down) is looked up in the VHT rate tables at 20, 40 and 80 MHz (one or
# two streams, either guard interval, MCS 0-9). A width is SEEN when a session reported a rate that only that width's
# tables hold; the 802.11a basic rates (6-54) and rates every width holds say nothing. None seen: "not known".
_VHT_20_LGI = (6.5, 13, 19.5, 26, 39, 52, 58.5, 65, 78)
_VHT_40_LGI = (13.5, 27, 40.5, 54, 81, 108, 121.5, 135, 162, 180)
_VHT_80_LGI = (29.25, 58.5, 87.75, 117, 175.5, 234, 263.25, 292.5, 351, 390)
_LEGACY = {6, 9, 12, 18, 24, 36, 48, 54}


def _width_table(lgi):
    out = set()
    for nss in (1, 2):
        for r in lgi:
            out.add(int(r * nss))
            out.add(int(r * nss * 10 / 9 + 1e-9))     # the short guard interval
    return out


AIR_RATE_TABLES = {20: _width_table(_VHT_20_LGI), 40: _width_table(_VHT_40_LGI), 80: _width_table(_VHT_80_LGI)}


def widths_seen(rates):
    seen = set()
    for x in rates:
        if not isinstance(x, (int, float)) or x <= 0 or int(x) in _LEGACY:
            continue
        holds = [w for w, tab in AIR_RATE_TABLES.items() if int(x) in tab]
        if len(holds) == 1:
            seen.add(holds[0])
    return sorted(seen)


def channel_of(mhz):
    if not isinstance(mhz, (int, float)):
        return None
    if 5000 <= mhz < 5950:
        return int((mhz - 5000) // 5)
    if 2400 <= mhz < 2490:
        return 14 if mhz == 2484 else int((mhz - 2407) // 5)
    return None


def ex_air(r):
    return {"_k": r.get("sequence"), "f": r.get("link_frequency_mhz"), "tx": r.get("link_tx_mbps"), "rx": r.get("link_rx_mbps")}


def air_rows(paths, rows=None):
    """The onn's direct-path play sessions of 5 minutes or more with the arrivals (build F on), each with the channel
    and width seen from its heartbeat rows (read-only)."""
    rows = read_table(paths.table) if rows is None else rows
    sel = [dict(r) for r in rows if r.get("device_class") == "tv" and r.get("path") == "lan" and r.get("played") == "yes"
           and (r.get("length_s") or 0) >= AIR_MIN_LEN_S and _hist5(r.get("arr_last_hist")) and ts(r.get("start_utc"))]
    if not sel:
        return sel
    hb = load_stream(paths, "native_stream_heartbeat.log", "received_at_utc", ex_air,
                     min(ts(r["start_utc"]) for r in sel) - 120)
    for r in sel:
        w = window(hb, ts(r["start_utc"]), (ts(r.get("end_utc")) or ts(r["start_utc"])) + 1)
        chans = sorted({c for c in (channel_of(x["f"]) for _, x in w) if c is not None})
        r["air_channels"] = chans or None
        r["air_widths"] = widths_seen([x["tx"] for _, x in w] + [x["rx"] for _, x in w]) or None
    return sorted(sel, key=lambda r: r["start_utc"])


def _pooled(rs, key):
    """A per-minute measure pooled over the sessions that carry it: the events over their minutes."""
    have = [r for r in rs if isinstance(r.get(key), (int, float))]
    m = sum((r.get("length_s") or 0) for r in have) / 60.0
    return rnd(sum(r[key] * (r.get("length_s") or 0) / 60.0 for r in have) / m, 2) if m else None


def air_stats(rs):
    h = _sum_hists([r.get("arr_last_hist") for r in rs])
    rx = sum(r["link_rx_rows"] for r in rs if isinstance(r.get("link_rx_rows"), int) and isinstance(r.get("link_slow_rows"), int))
    slow = sum(r["link_slow_rows"] for r in rs if isinstance(r.get("link_rx_rows"), int) and isinstance(r.get("link_slow_rows"), int))
    return {
        "sessions": len(rs), "minutes": rnd(sum((r.get("length_s") or 0) for r in rs) / 60.0, 1),
        "arr_over_50_share": _over50(h), "rssi_p50": med([r.get("link_rssi_p50") for r in rs]),
        "slow_row_share": rnd(slow / rx, 4) if rx else None,
        "loss_post_fec_per_min": _pooled(rs, "loss_post_fec_per_min"), "unrec_per_min": _pooled(rs, "unrec_per_min"),
        "stale_per_min": _pooled(rs, "stale_per_min"),
        "channels": sorted({c for r in rs for c in (r.get("air_channels") or [])}) or None,
        "widths": sorted({w for r in rs for w in (r.get("air_widths") or [])}) or None,
    }


def evening_of(t):
    d = _dt.datetime.fromtimestamp(t, _dt.timezone.utc)
    if d.hour >= AIR_EVENING_START_H:
        return d.strftime("%Y-%m-%d")
    if d.hour < AIR_EVENING_END_H:
        return (d - _dt.timedelta(days=1)).strftime("%Y-%m-%d")
    return None


def air_split(sel, since):
    t = ts(since if "T" in since else since + "T00:00:00Z")
    before = [r for r in sel if ts(r["start_utc"]) < t]
    after = [r for r in sel if ts(r["start_utc"]) >= t]
    b, a = air_stats(before), air_stats(after)
    out = {"rule": AIR_RULE, "since": since, "before": b, "after": a}
    if len(before) < AIR_MIN_EACH or len(after) < AIR_MIN_EACH:
        out["verdict"] = "not yet"
        out["why"] = "before %d, after %d play sessions (5 a side)" % (len(before), len(after))
        return out
    pairs = [(k, b[k], a[k]) for k in ("arr_over_50_share", "slow_row_share")]
    if any(x is None or y is None for _, x, y in pairs):
        out["verdict"], out["why"] = "not yet", "a share unrecorded on a side"
        return out
    why = "; ".join("%s %s against %s" % (k, y, x) for k, x, y in pairs)
    if all(y < x * 2 / 3 for _, x, y in pairs):
        out["verdict"] = "better"
    elif any(y > x * 1.5 for _, x, y in pairs):
        out["verdict"] = "worse"
    else:
        out["verdict"] = "not shown"
    out["why"] = why
    return out


def _cw(st):
    ch = "/".join(str(c) for c in st["channels"]) if st.get("channels") else "?"
    wd = "/".join(str(w) for w in st["widths"]) + " MHz" if st.get("widths") else "width not known"
    return "channel %s %s" % (ch, wd)


def air_line(label, st):
    f = lambda x, p=1: "-" if x is None else ("%.*f" % (p, x))
    return ("%s: %d sessions %s min; arrivals over 50 ms %s %%; signal %s dBm; slow rows %s %%; lost after FEC %s/min; "
            "unrecoverable %s/min; late frames %s/min; %s" % (
                label, st["sessions"], f(st["minutes"]), f(None if st["arr_over_50_share"] is None else 100 * st["arr_over_50_share"], 2),
                f(st["rssi_p50"], 0), f(None if st["slow_row_share"] is None else 100 * st["slow_row_share"]),
                f(st["loss_post_fec_per_min"]), f(st["unrec_per_min"], 2), f(st["stale_per_min"]), _cw(st)))


def air_change_day(sel):
    """The first UTC day whose sessions' channel or width differ from the day before it with sessions (None: none).
    B285: when the change fell inside that day (its first sessions still read as the day before), the split is the
    start of the first session that differs, so the day's earlier sessions stay 'before'."""
    days = {}
    for r in sel:
        days.setdefault(r["start_utc"][:10], []).append(r)
    prev = None
    for d in sorted(days):
        st = air_stats(days[d])
        cw = (tuple(st["channels"] or ()), tuple(st["widths"] or ()))
        if prev is not None and cw != prev and cw[0]:
            for i, r in enumerate(sorted(days[d], key=lambda r: r["start_utc"])):
                own = (tuple(r.get("air_channels") or ()), tuple(r.get("air_widths") or ()))
                if own[0] and own[1] and own != prev:
                    return d if i == 0 else r["start_utc"]
            return d
        if cw[0]:
            prev = cw
    return None


def air_proposal(paths, res, now=None):
    if res["verdict"] not in ("better", "worse", "not shown"):
        return False
    prev = [p for p in read_table(paths.proposals) if p.get("kind") == "air" and p.get("since") == res["since"]]
    if prev and prev[-1].get("verdict") == res["verdict"]:
        return False
    os.makedirs(os.path.dirname(paths.proposals), exist_ok=True)
    with open(paths.proposals, "a") as fh:
        fh.write(json.dumps({"schema": "privyhub_session_review_proposal_v1", "kind": "air", "at_utc": iso(now or time.time()),
                             "since": res["since"], "verdict": res["verdict"], "why": res["why"],
                             "counts": {"before": res["before"]["sessions"], "after": res["after"]["sessions"]},
                             "rule": AIR_RULE,
                             "proposal": {"better": "keep the Opal's new radio setting",
                                          "worse": "put the Opal's radio back to the values written before the change",
                                          "not shown": "the change did not show on the air; keeping it or not is the user's"}[res["verdict"]],
                             "changed": "nothing; the Opal is the user's"}) + "\n")
    return True


def air(paths, since=None, out=print, write=True, now=None):
    """B281: `session_review.py air [--since DATE]` -- per day and per evening (20-04Z), the onn's direct-path play
    sessions of 5 minutes or more; with --since, before against after by AIR_RULE and a proposal row. Changes nothing
    but the proposal row."""
    sel = air_rows(paths)
    if not sel:
        out("air: no direct-path play sessions of 5 minutes or more with the arrivals (build F) in the table")
        return None
    days, eves = {}, {}
    for r in sel:
        days.setdefault(r["start_utc"][:10], []).append(r)
        e = evening_of(ts(r["start_utc"]))
        if e:
            eves.setdefault(e, []).append(r)
    out("air: by day (UTC)")
    for d in sorted(days):
        out("  " + air_line(d, air_stats(days[d])))
    out("air: by evening (20-04Z, named by its first day)")
    for d in sorted(eves):
        out("  " + air_line(d, air_stats(eves[d])))
    res = None
    if since:
        res = air_split(sel, since)
        out("air: since %s: %s (%s)" % (since, res["verdict"].upper(), res["why"]))
        out("  " + air_line("before", res["before"]))
        out("  " + air_line("after", res["after"]))
        if write:
            air_proposal(paths, res, now)
    return res


def air_catchup_line(paths, now=None, write=True):
    """B281: the daily catch-up's one line -- the last day with play, and, from the first day the channel or width
    seen changed, the split by AIR_RULE (a proposal row by the rule). None when no session qualifies."""
    sel = air_rows(paths)
    if not sel:
        return None
    last = sel[-1]["start_utc"][:10]
    line = "air " + air_line(last, air_stats([r for r in sel if r["start_utc"][:10] == last]))
    d = air_change_day(sel)
    if d:
        res = air_split(sel, d)
        line += "; the channel or width changed on %s: %s (%s)" % (d, res["verdict"].upper(), res["why"])
        if write:
            air_proposal(paths, res, now)
    return line


BAD_RULE = "late frames >= 10 a minute or starved share >= 0.10"


def is_bad(r):
    return (r.get("stale_per_min") or 0) >= 10 or (r.get("starved_share") or 0) >= 0.10


BLAME_RULE = ("the hub if it sent under 58 fps in over 5 % of its seconds; else the link if loss after FEC >= 10 a "
              "minute or round trip p50 >= 200 ms; else the device (the onn or the tablet, B237) if late frames >= 10 a "
              "minute or starved >= 0.10 (frames that reached it and waited over 60 ms before the screen); else not known")


def blame(r):
    if r.get("hub_on_time") is False:
        return "the hub"
    if (r.get("loss_post_fec_per_min") or 0) >= 10 or (r.get("rtt_p50_ms") or 0) >= 200:
        return "the link"
    if (r.get("stale_per_min") or 0) >= 10 or (r.get("starved_share") or 0) >= 0.10:
        return {"tv": "the onn", "handheld": "the tablet"}.get(r.get("device_class"), "the device (not known)")
    return "not known"


def report(paths, out=print, device="all"):
    allrows = read_table(paths.table)
    if device not in (None, "all"):
        want = None if device == "none" else device
        allrows = [r for r in allrows if r.get("device_class") == want]
        out("device: %s (%s)" % (device, DEVICE_NAME.get(want, want)))
    rows = [r for r in allrows if r.get("played") == "yes"]
    why = {}
    for r in allrows:
        why[r.get("played_why")] = why.get(r.get("played_why"), 0) + 1
    out("rows %d; play %d; by rule: %s" % (len(allrows), len(rows), json.dumps(why, sort_keys=True)))
    M = ["stale_per_min", "starved_share", "queue_max", "rtt_p50_ms", "rtt_p95_ms", "loss_post_fec_per_min",
         "audio_underruns_per_10min", "pauses_per_10min"]
    table(rows, lambda r: "%s / %s screen (%s)" % (DEVICE_NAME.get(r.get("device_class")), r.get("screen"), r.get("device_from")),
          M[:3], "By device (THE DEVICE RULE; device_from says which line gave it)", out)
    table(rows, week_of, M, "By week (play sessions)", out)
    table(rows, lambda r: r.get("system"), M[:3] + ["pauses_per_10min"], "By system", out)
    table(rows, lambda r: r.get("pads_joined"), M[:3] + ["pauses_per_10min"], "By pads joined", out)
    table(rows, lambda r: r.get("top_rung"), M[:3], "By the highest rung reached (keeper start_rung + rung_history)", out)
    table(rows, lambda r: None if r.get("rung_steps_up") is None else min(r["rung_steps_up"], 3), M[:3], "By rung steps up (keeper rung_history; 3 = 3 or more)", out)
    table(rows, lambda r: r.get("profile"), M[:3], "By profile (gop / fec / alpha / capture)", out)
    table(rows, lambda r: bucket((r.get("length_s") or 0) / 60, [5, 15, 30, 60], " min"), M[:3], "By length", out)
    table(rows, lambda r: bucket(r.get("hub_load1_p50"), [2, 4, 6]), M[:3], "By hub load (load1 p50)", out)
    table(rows, lambda r: bucket(r.get("hub_temp_max_c"), [60, 70, 80], " C"), M[:3], "By hub heat (max)", out)
    table(rows, lambda r: r.get("onn_thermal_max"), M[:3], "By the onn's thermal status (max)", out)
    table(rows, lambda r: bucket(r.get("link_rssi_p50"), [-75, -67, -60], " dBm"), M[:3], "By the link's signal (rssi p50)", out)
    table(rows, lambda r: r.get("path"), M[:3], "By path", out)
    table(rows, lambda r: bucket(r.get("hub_sent_fps_p05"), [50, 55, 58], " fps"), M[:3], "By the hub's sent frame rate (p05 of 1-s rows)", out)
    # held fixed: system and path, then pads
    table(rows, lambda r: "%s %s" % (r.get("system"), r.get("path")), M[:3], "By system and path together", out)
    table([r for r in rows if r.get("system") == "ps2" and str(r.get("path")).startswith("remote")],
          lambda r: r.get("pads_joined"), M[:5], "PS2 away from home only, by pads joined", out)
    table([r for r in rows if r.get("system") == "ps1" and r.get("path") == "lan"],
          lambda r: r.get("pads_joined"), M[:5], "PS1 at home only, by pads joined", out)
    table([r for r in rows if str(r.get("path")).startswith("remote")], lambda r: r.get("top_rung"), M[:5],
          "Away from home only, by the highest rung reached", out)
    table([r for r in rows if str(r.get("path")).startswith("remote")], week_of, M[:5], "Away from home only, by week", out)
    table([r for r in rows if r.get("path") == "lan"], week_of, M[:3], "At home only, by week", out)
    # B237: do late frames go with the rung? home (always 7000) against away by the highest rung, the same pads
    table(rows, lambda r: "%s pads, %s, top %s" % (r.get("pads_joined"), "home" if r.get("path") == "lan" else r.get("path"),
                                                    r.get("top_rung")),
          M[:3], "By pads, path and the highest rung together (does lateness go with the rung?)", out)
    # bad against good
    bad = [r for r in rows if is_bad(r)]
    out("\n### Bad sessions (%s): %d of %d play sessions" % (BAD_RULE, len(bad), len(rows)))
    factors = [("system", lambda r: r.get("system")), ("path", lambda r: r.get("path")),
               ("pads joined", lambda r: r.get("pads_joined")), ("highest rung", lambda r: r.get("top_rung")),
               ("rung steps up", lambda r: None if r.get("rung_steps_up") is None else min(r["rung_steps_up"], 3)),
               ("length", lambda r: bucket((r.get("length_s") or 0) / 60, [5, 15, 30, 60], " min")),
               ("hub load", lambda r: bucket(r.get("hub_load1_p50"), [2, 4, 6])),
               ("hub heat", lambda r: bucket(r.get("hub_temp_max_c"), [60, 70, 80], " C")),
               ("onn thermal", lambda r: r.get("onn_thermal_max")),
               ("link rssi", lambda r: bucket(r.get("link_rssi_p50"), [-75, -67, -60], " dBm")),
               ("hub on time", lambda r: r.get("hub_on_time"))]
    out("| factor | group | n | bad | bad share | too few to tell? |")
    out("|---|---|---|---|---|---|")
    for name, f in factors:
        g = {}
        for r in rows:
            g.setdefault(f(r), []).append(r)
        for k in sorted(g, key=lambda x: (x is None, str(x))):
            n, b = len(g[k]), sum(1 for r in g[k] if is_bad(r))
            out("| %s | %s | %d | %d | %s | %s |" % (name, k, n, b, "%.0f%%" % (100.0 * b / n), "yes (n<10)" if n < 10 else ""))
    # worst ten
    out("\n### The worst ten play sessions of 5 minutes or more (by late frames a minute; %d of the overall worst ten are under 5 min)"
        % sum(1 for r in sorted(rows, key=lambda r: -(r.get("stale_per_min") or 0))[:10] if (r.get("length_s") or 0) < 300))
    out("| session | min | pads | path | top rung | late/min | starved | rtt p50/p95 | loss after FEC/min | pauses | hub sent fps p05 | hub load max | hub C | onn thermal | rssi p50 |")
    out("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in sorted([r for r in rows if (r.get("length_s") or 0) >= 300], key=lambda r: -(r.get("stale_per_min") or 0))[:10]:
        out("| %s | %s | %s | %s | %s | %s | %s | %s/%s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["id"], round((r.get("length_s") or 0) / 60), r.get("pads_joined"), r.get("path"), r.get("top_rung"),
            r.get("stale_per_min"), r.get("starved_share"), r.get("rtt_p50_ms"), r.get("rtt_p95_ms"),
            r.get("loss_post_fec_per_min"), json.dumps(r.get("pauses"), sort_keys=True) if r.get("pauses") else r.get("pauses"),
            r.get("hub_sent_fps_p05"), r.get("hub_load1_max"), r.get("hub_temp_max_c"), r.get("onn_thermal_max"), r.get("link_rssi_p50")))
    # was the hub on time
    on = [r for r in rows if r.get("hub_on_time") is True]
    late = [r for r in rows if r.get("hub_on_time") is False]
    unk = [r for r in rows if r.get("hub_on_time") is None]
    out("\n### Was the hub on time (sent >= 58 frames in 95 % of its 1-s rows, native_frame_sizes.jsonl frames)")
    out("on time %d, late %d, not recorded %d; of the %d bad sessions: on time %d, late %d, not recorded %d"
        % (len(on), len(late), len(unk), len(bad), sum(1 for r in bad if r.get("hub_on_time") is True),
           sum(1 for r in bad if r.get("hub_on_time") is False), sum(1 for r in bad if r.get("hub_on_time") is None)))
    out("\n### Whose lateness: %s" % BLAME_RULE)
    out("| whose | bad sessions | of them 5 min or more |")
    out("|---|---|---|")
    for k in ("the hub", "the link", "the onn", "the tablet", "the device (not known)", "not known"):
        bs = [r for r in bad if blame(r) == k]
        out("| %s | %d | %d |" % (k, len(bs), sum(1 for r in bs if (r.get("length_s") or 0) >= 300)))
    # sessions the rule cannot classify (before 2026-11-03): not in any statistic above
    nk = [r for r in allrows if r.get("played") == "not known" and (r.get("length_s") or 0) >= 300]
    table(nk, week_of, ["stale_per_min", "queue_max", "loss_post_fec_per_min"],
          "NOT PLAY STATISTICS: streams of 5 min or more before 2026-11-03 (pads not recorded), by week", out)


def minute_late(h):
    """B310: the late frames in one minute's heartbeats, summed pairwise (a decoder rebuild's reset skipped); None
    when no heartbeat in it carries the count (an older app), so the cell stays empty, never a made-up 0."""
    vals = [r.get("late") for _, r in h]
    if not any(v is not None for v in vals):
        return None
    n = 0
    for a, b in zip(vals, vals[1:]):
        if a is not None and b is not None and b >= a:
            n += b - a
    return n


def late_between(rows, a, b):
    """B310: late frames between two times (seconds) from one session's heartbeat rows [(t, row)]: the last count
    at or before b less the last at or before a (or the first in the span); None for an older app. A part's halves
    are late_between(start, mid) and late_between(mid, end)."""
    pts = [(t, r.get("late")) for t, r in rows if r.get("late") is not None]
    if not pts:
        return None
    upto_a = [v for t, v in pts if t <= a]
    upto_b = [v for t, v in pts if t <= b]
    if not upto_b:
        return None
    start = upto_a[-1] if upto_a else pts[0][1]
    return max(0, upto_b[-1] - start)


def minutes(paths, a, b, out=print):
    hb = load_stream(paths, "native_stream_heartbeat.log", "received_at_utc", ex_heartbeat, a - 60)
    hs = load_stream(paths, "host_resource_samples.jsonl", "at_utc", ex_host, a - 60)
    fr = load_stream(paths, "native_frame_sizes.jsonl", "at_utc", ex_frames, a - 60)
    rec = load_stream(paths, "native_stream_recovery.log", "at_utc", ex_recovery, a - 60)
    gaps = load_stream(paths, "native_stream_ctrl_gaps.log", "start_utc", ex_gap, a - 60)
    sh = load_stream(paths, "adaptive_bitrate_shadow.jsonl", "at_utc", ex_shadow, a - 60)
    out("| minute | onn fps | max out age ms | pads joined | pad updates | lost | late frames | onn thermal | rssi | hub fps min | hub load | hub C | silences | events |")
    out("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    t = a - a % 60
    while t < b:
        h = window(hb, t, t + 59.999)
        f = [r["frames"] for _, r in window(fr, t, t + 59.999) if r.get("frames") is not None]
        s = window(hs, t, t + 59.999)
        g = window(gaps, t, t + 59.999)
        ev = ["%s %s%s" % (iso(tt)[11:19], r["event"], ":" + str(r.get("reason") or r.get("trigger") or r.get("why") or r.get("via") or "")
              if (r.get("reason") or r.get("trigger") or r.get("why") or r.get("via")) else "") for tt, r in window(rec, t, t + 59.999)
              if r["event"] not in ("remote_config",)]
        ev += ["%s ladder %s %s" % (iso(tt)[11:19], r.get("event"), r.get("level")) for tt, r in window(sh, t, t + 59.999)
               if r.get("acted")]
        fps, dr, de = None, 0, 0.0
        for (_, p0), (_, p1) in zip(h, h[1:]):   # pairwise, skipping a counter reset (a decoder rebuild)
            if None in (p0.get("rendered"), p1.get("rendered"), p0.get("elapsed"), p1.get("elapsed")):
                continue
            if p1["rendered"] >= p0["rendered"] and p1["elapsed"] > p0["elapsed"]:
                dr += p1["rendered"] - p0["rendered"]
                de += (p1["elapsed"] - p0["elapsed"]) / 1000.0
        if de > 0:
            fps = rnd(dr / de, 1)
        upd = [r["upd"] for _, r in h if r.get("upd") is not None]
        lost = [r["lost"] for _, r in h if r.get("lost") is not None]
        late = minute_late(h)   # B310
        out("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            iso(t)[11:16], fps, max([r["age"] for _, r in h if r.get("age") is not None], default=None),
            max([r["joined"] for _, r in h if r.get("joined") is not None], default=None),
            (upd[-1] - upd[0]) if len(upd) >= 2 else None, (lost[-1] - lost[0]) if len(lost) >= 2 else None,
            "" if late is None else late,
            max([r["thermal"] for _, r in h if r.get("thermal") is not None], default=None),
            med([r["rssi"] for _, r in h]), min(f) if f else None, med([r["load1"] for _, r in s]),
            max([r["temp"] for _, r in s if r.get("temp") is not None], default=None),
            len(g), "; ".join(ev) or ""))
        t += 60


# --------------------------------------------------------------------------------------------------------- cli
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["ingest", "report", "minutes", "review", "catchup", "after-session", "add-device",
                                    "trial", "emu-speed", "air"])
    ap.add_argument("--since", help="B281 air: split before / after this UTC date (YYYY-MM-DD)")
    ap.add_argument("--device", default="all", choices=["all", "tv", "handheld", "none"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--table")
    ap.add_argument("--diag")
    ap.add_argument("--repo", default=REPO)
    ap.add_argument("--session")
    ap.add_argument("--settle-min", type=float, default=10.0)
    ap.add_argument("--emu-speed", action="store_true",
                    help="B278: fill emulator_speed on the rows ingest adds (Dolphin's vblanks; else a sign)")
    a = ap.parse_args(argv)
    paths = Paths(repo=a.repo, diag=a.diag, table=a.table, extras=None if a.repo == REPO else [])
    if a.cmd == "ingest":
        ingest(paths, settle_min=a.settle_min, emu=a.emu_speed)
    elif a.cmd == "emu-speed":
        emu_speed_table(paths)
    elif a.cmd == "report":
        report(paths, device=a.device)
    elif a.cmd == "add-device":
        add_device(paths)
    elif a.cmd == "minutes":
        t0 = ts(a.args[0])
        t1 = ts(a.args[1]) if len(a.args) > 1 else t0 + 3600
        minutes(paths, t0, t1)
    elif a.cmd == "review":
        review(paths, a.session)
    elif a.cmd == "catchup":
        catchup(paths, settle_min=a.settle_min)
    elif a.cmd == "trial":
        trial(paths)
    elif a.cmd == "air":
        air(paths, since=a.since)
    elif a.cmd == "after-session":
        after_session(paths, settle_min=a.settle_min)
    return 0


if __name__ == "__main__":
    sys.exit(main())
