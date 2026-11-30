#!/usr/bin/env python3
"""B233's replay: what PRIVYHUB_STEP_HOLD_STARVED=1 would have done to the steps up of every play session since
2026-11-03. Reported, never a gate. Read-only on the record; writes nothing unless --out is given.

    python3 tools/step_hold_replay.py [--out FILE] [--detail <session id>]

For each play session in logs/session_review/sessions.jsonl with a raw copy (B232):
- the samples: its ladder `sample` rows (every client report the live policy saw; `dropped_actuating` rows never
  reached the policy and are skipped), rebuilt as `ab._sample` output;
- the stale drops per report: the client end-of-session report's slow events with `rx_to_decode_ms` > 60 (the
  stale rule is the same `latencyMs > 60`), placed at `elapsed_ms` and summed between consecutive samples. Before
  the session's last surface return the report holds no events (its decoder was rebuilt), so those reports are
  "not known" (None) -- the replay can under-count starved windows, never over-count;
- the policy: `companion/adaptive_bitrate_live.LivePolicy`, loaded once with the flag absent and once with it on;
  the ladder as the live hub's (remote: 4000-7000, the start rung the keeper recorded; LAN: 5000-7000 from 7000);
  guards all true; the clock the report's elapsed; every requested step applied at once (actuation_done ok).
The flag-absent run is checked against the steps the hub really took (agreement reported).
B237: every count again per device (the table's device_class: the onn "tv", the tablet "handheld", or not known).
"""
from __future__ import annotations

import argparse
import bisect
import datetime as dt
import glob
import gzip
import importlib.util
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPANION = os.path.join(REPO, "companion")
REMOTE_LADDER_KBPS = (4000, 5000, 5500, 6000, 7000)


def ts(s):
    try:
        return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def load_live(flag_on, name):
    """adaptive_bitrate_live under a clean environment for its import-time flags."""
    keep = dict(os.environ)
    try:
        for k in list(os.environ):
            if k.startswith("PRIVYHUB_"):
                del os.environ[k]
        if flag_on:
            os.environ["PRIVYHUB_STEP_HOLD_STARVED"] = "1"
        if COMPANION not in sys.path:
            sys.path.insert(0, COMPANION)
        spec = importlib.util.spec_from_file_location(name, os.path.join(COMPANION, "adaptive_bitrate_live.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        os.environ.clear()
        os.environ.update(keep)


def samples_of(raw_rows):
    out, steps = [], []
    for r in raw_rows:
        if r["src"] != "ladder":
            continue
        row = r["row"]
        if row.get("event") == "sample" and row.get("disposition") != "dropped_actuating":
            fresh = bool(row.get("fresh"))
            out.append({"available": fresh, "fresh": fresh, "elapsed_ms": row.get("session_elapsed_ms"),
                        "fps": row.get("fps"), "queue_depth": row.get("queue_depth"),
                        "output_gap_ms": row.get("output_gap_ms"), "waiting_for_idr": bool(row.get("waiting_for_idr")),
                        "lost_packets_delta": row.get("lost_packets_delta"), "recovered_packets_delta": None,
                        "_t": r["t"]})
        elif row.get("event") == "transition" and row.get("acted"):
            steps.append({"t": r["t"], "from": row.get("from_kbps"), "to": row.get("to_kbps"),
                          "elapsed_ms": row.get("session_elapsed_ms")})
    return out, steps


def report_for(end_utc, by_end):
    t = ts(end_utc)
    keys = sorted(by_end)
    i = bisect.bisect_left(keys, t - 2)
    for k in keys[i:i + 3]:
        if abs(k - t) <= 2:
            return by_end[k]
    return None


def late_events(rep):
    cols = rep.get("slow_event_columns") or []
    if "elapsed_ms" not in cols or "rx_to_decode_ms" not in cols:
        return None
    i, j = cols.index("elapsed_ms"), cols.index("rx_to_decode_ms")
    ev = set()
    for key in ("slow_events_ge_50_ms", "slow_events_top_latency", "slow_events_top_gap"):
        for row in rep.get(key) or []:
            if isinstance(row, list) and len(row) == len(cols):
                ev.add(tuple(row))
    return sorted(e[i] for e in ev if e[j] > 60)


def attach_stale(samples, late, known_from_ms):
    """Stale drops per sample from the late events in (previous elapsed, this elapsed]; None before known_from_ms."""
    prev = None
    for s in samples:
        e = s["elapsed_ms"]
        if not isinstance(e, (int, float)) or late is None or e < known_from_ms:
            s["stale_output_drops_delta"] = None
        else:
            lo = prev if prev is not None and prev < e else e - 2000
            s["stale_output_drops_delta"] = bisect.bisect_right(late, e) - bisect.bisect_right(late, lo)
        if isinstance(e, (int, float)):
            prev = e
    return samples


def run(mod, samples, start_kbps, remote):
    p = mod.LivePolicy()
    if remote:
        p.ladder = REMOTE_LADDER_KBPS
    if start_kbps in p.ladder:
        p.level_kbps = int(start_kbps)
    steps, refusals, levels = [], [], []
    for s in samples:
        e = s["elapsed_ms"]
        ctx = {"stream_kbps": p.level_kbps, "guards": {"all": True}}
        if isinstance(e, (int, float)):
            ctx["clock_ms"] = int(e)
        feed = {k: v for k, v in s.items() if not k.startswith("_")}
        for ev in p.feed(feed, ctx):
            if ev.get("event") == "transition" and ev.get("acted"):
                steps.append({"elapsed_ms": e, "t": s["_t"], "from": ev["from_kbps"], "to": ev["to_kbps"]})
                p.actuation_done(True, actual_kbps=ev["to_kbps"])
            elif ev.get("event") == "refused" and ev.get("reason") == "starved_recent":
                refusals.append({"elapsed_ms": e, "t": s["_t"], "ago_ms": ev.get("starved_window_ms_ago")})
        levels.append((e, p.level_kbps))
    return steps, refusals, levels, getattr(p, "_step_hold", None)


def lower_seconds(levels_a, levels_b):
    """Seconds the flag-on run's rung was lower than the flag-absent run's, report to report."""
    tot = 0.0
    for (e0, a0), (e1, _), (_, b0) in zip(levels_a, levels_a[1:], levels_b):
        if isinstance(e0, (int, float)) and isinstance(e1, (int, float)) and e1 > e0 and b0 < a0:
            tot += (e1 - e0) / 1000.0
    return tot


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--detail", action="append", default=[])
    a = ap.parse_args(argv)
    absent, on = load_live(False, "abl_absent"), load_live(True, "abl_on")
    assert absent.STEP_HOLD is None and on.STEP_HOLD is not None
    table = [json.loads(l) for l in open(os.path.join(REPO, "logs", "session_review", "sessions.jsonl"))]
    play = sorted((r for r in table if r.get("played") == "yes"), key=lambda r: r["start_utc"])
    by_end = {}
    for f in glob.glob(os.path.join(REPO, "logs", "games", "decoder_sessions", "native_decoder_*.json")):
        try:
            j = json.load(open(f))
        except (OSError, ValueError):
            continue
        t = ts(j.get("received_at_utc"))
        if t:
            by_end[t] = j.get("report") or {}
    lines, summary = [], {"sessions": 0, "with_samples": 0, "recorded_up": 0, "absent_up": 0, "agree": 0,
                          "on_up": 0, "blocked": 0, "lower_s": 0.0, "delays_s": [], "never": 0, "sessions_blocked": [], "stale_known_share": []}
    by_dev = {}
    for r in play:
        p = os.path.join(REPO, "logs", "session_review", "raw", r["id"] + ".jsonl.gz")
        if not os.path.exists(p):
            continue
        summary["sessions"] += 1
        dv = by_dev.setdefault(r.get("device_class"), {"sessions": 0, "with_samples": 0, "absent_up": 0, "on_up": 0,
                                                       "blocked": 0, "sessions_blocked": 0, "lower_s": 0.0})
        dv["sessions"] += 1
        with gzip.open(p, "rt") as fh:
            raw = [json.loads(l) for l in fh]
        samples, rec_steps = samples_of(raw)
        if not samples:
            continue
        summary["with_samples"] += 1
        dv["with_samples"] += 1
        rep = report_for(r["end_utc"], by_end) or {}
        late = late_events(rep)
        start = ts(r["start_utc"])
        rebuilt = ((rep.get("surface_hold") or {}).get("decoders_built") or 1) > 1
        known_from = 0
        if rebuilt:
            back = [ts(x["t"]) for x in raw if x["src"] == "recovery" and x["row"].get("event") == "surface_lost"]
            known_from = int((max(back) - start) * 1000) if back else 0
        attach_stale(samples, late, known_from)
        known = sum(1 for s in samples if s["stale_output_drops_delta"] is not None) / len(samples)
        summary["stale_known_share"].append(known)
        remote = str(r.get("path") or "").startswith("remote")
        start_kbps = r.get("start_rung") or (4000 if remote else 7000)
        sa, _, la, _ = run(absent, samples, start_kbps, remote)
        so, refused, lo, st = run(on, samples, start_kbps, remote)
        ups = lambda ss: [x for x in ss if x["to"] > x["from"]]
        rec_up, a_up, o_up = ups(rec_steps), ups(sa), ups(so)
        agree = sum(1 for x in a_up if any(abs((ts(x["t"]) or 0) - (ts(y["t"]) or 0)) <= 6 and y["to"] == x["to"]
                                           for y in rec_up))
        summary["recorded_up"] += len(rec_up)
        summary["absent_up"] += len(a_up)
        summary["agree"] += agree
        summary["on_up"] += len(o_up)
        # a step up is "blocked" when the flag-on run does not take it at the same report
        on_keys = {(x["elapsed_ms"], x["to"]) for x in o_up}
        blocked = [x for x in a_up if (x["elapsed_ms"], x["to"]) not in on_keys]
        low = lower_seconds(la, lo)
        summary["blocked"] += len(blocked)
        dv["absent_up"] += len(a_up)
        dv["on_up"] += len(o_up)
        dv["blocked"] += len(blocked)
        dv["lower_s"] += low
        dv["sessions_blocked"] += 1 if blocked else 0
        # the i-th step up of each run, paired: a delay, or never taken in the session
        for i, x in enumerate(a_up):
            if (x["elapsed_ms"], x["to"]) in on_keys:
                continue
            if i < len(o_up):
                summary["delays_s"].append((o_up[i]["elapsed_ms"] - x["elapsed_ms"]) / 1000.0)
            else:
                summary["never"] += 1
        summary["lower_s"] += low
        if blocked:
            summary["sessions_blocked"].append({"id": r["id"], "device": r.get("device_class"), "pads": r.get("pads_joined"), "path": r.get("path"),
                                                "blocked": len(blocked), "steps_up_absent": len(a_up),
                                                "seconds_a_rung_lower": round(low), "stale_known_share": round(known, 2),
                                                "starved_windows": (st or {}).get("starved")})
        if r["id"] in a.detail:
            lines.append("\n#### %s step by step" % r["id"])
            lines.append("recorded steps: " + "; ".join("%s %s->%s" % (y["t"][11:19], y["from"], y["to"]) for y in rec_steps))
            lines.append("flag absent:    " + "; ".join("%s %s->%s" % (x["t"][11:19], x["from"], x["to"]) for x in sa))
            lines.append("flag on:        " + "; ".join("%s %s->%s" % (x["t"][11:19], x["from"], x["to"]) for x in so))
            runs, prev = [], None
            for x in refused:
                if prev is None or x["elapsed_ms"] - prev > 2500:
                    runs.append([x, x])
                else:
                    runs[-1][1] = x
                prev = x["elapsed_ms"]
            lines.append("refused (starved_recent), runs: " + "; ".join(
                "%s-%s (window %.0f s before the first)" % (a0["t"][11:19], b0["t"][11:19], (a0["ago_ms"] or 0) / 1000)
                for a0, b0 in runs))
            lines.append("starved windows (rebuilt): %s of %s; stale known on %.0f%% of reports; seconds a rung lower: %d"
                         % ((st or {}).get("starved"), (st or {}).get("windows"), 100 * known, round(low)))
    ks = summary.pop("stale_known_share")
    head = ["sessions with a raw copy %d, with ladder samples %d" % (summary["sessions"], summary["with_samples"]),
            "steps up: recorded %d; replayed with the flag absent %d, of which %d at the recorded time (+-6 s) and rung"
            % (summary["recorded_up"], summary["absent_up"], summary["agree"]),
            "flag on: steps up %d; blocked at their report %d; seconds a rung lower in all %.0f (%.1f h)"
            % (summary["on_up"], summary["blocked"], summary["lower_s"], summary["lower_s"] / 3600),
            "blocked steps: %d delayed (median %.0f s, max %.0f s), %d never taken before the session ended"
            % (len(summary["delays_s"]), sorted(summary["delays_s"])[len(summary["delays_s"]) // 2] if summary["delays_s"] else 0,
               max(summary["delays_s"], default=0), summary["never"]),
            "stale drops known on a median %.0f%% of reports (the rest before a decoder rebuild)"
            % (100 * sorted(ks)[len(ks) // 2] if ks else 0),
            "sessions with a blocked step: %d" % len(summary["sessions_blocked"]),
            "", "By device (B237; the table's device_class):",
            "| device | sessions with a raw copy | with ladder samples | steps up (flag absent) | steps up (flag on) | blocked | sessions with a blocked step | seconds a rung lower |",
            "|---|---|---|---|---|---|---|---|"] + [
            "| %s | %d | %d | %d | %d | %d | %d | %.0f |" % ({"tv": "the onn", "handheld": "the tablet"}.get(d, "not known"), v["sessions"],
                                                        v["with_samples"], v["absent_up"], v["on_up"], v["blocked"],
                                                        v["sessions_blocked"], v["lower_s"])
            for d, v in sorted(by_dev.items(), key=lambda kv: (kv[0] is None, str(kv[0])))]
    rows = ["| session | device | pads | path | steps up (flag absent) | blocked | seconds a rung lower | starved windows | stale known |",
            "|---|---|---|---|---|---|---|---|---|"]
    for b in summary["sessions_blocked"]:
        rows.append("| %s | %s | %s | %s | %d | %d | %d | %s | %.0f%% |" % (b["id"], {"tv": "the onn", "handheld": "the tablet"}.get(b["device"], "not known"),
                                                                    b["pads"], b["path"], b["steps_up_absent"],
                                                                    b["blocked"], b["seconds_a_rung_lower"],
                                                                    b["starved_windows"], 100 * b["stale_known_share"]))
    text = "\n".join(head + [""] + rows + lines)
    print(text)
    if a.out:
        with open(a.out, "w") as fh:
            fh.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
