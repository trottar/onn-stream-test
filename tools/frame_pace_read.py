#!/usr/bin/env python3
"""B251 / B252: one session's frame pacing and panel counts, read from the client's decoder report (read only).

    python3 tools/frame_pace_read.py [REPORT.json]      # default: the newest logs/games/decoder_sessions/native_decoder_*.json

Prints one JSON object: the session's length; shown pace (refreshes missed a minute, share of gaps over 50 ms); B251's
panel counts (frames never shown, refreshes shown twice, each a minute; release to panel p50 / p95; the trust line);
B252's frame_pace (target, dropped a minute, added delay p50 / p95); the stale cut a minute over the report's own length
(the session review's "late frames" is the same counter over the hub's session length: use that one for late frames); press timing
(press to shown p50 / p95, rx_to_shown p50). Absent parts are null. No title, path, address or id is printed.
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS = os.path.join(ROOT, "logs", "games", "decoder_sessions")


def newest(d=REPORTS):
    files = sorted(glob.glob(os.path.join(d, "native_decoder_*.json")))
    return files[-1] if files else None


def per_min(n, mins):
    return round(n / mins, 2) if isinstance(n, (int, float)) and mins else None


def read(rep):
    r = rep.get("report", rep)
    mins = (r.get("duration_ms") or 0) / 60000.0 or None
    sp = r.get("shown_pace") if isinstance(r.get("shown_pace"), dict) else None
    pn = sp.get("panel") if sp and isinstance(sp.get("panel"), dict) else None
    fp = r.get("frame_pace") if isinstance(r.get("frame_pace"), dict) else None
    pt = r.get("press_timing") if isinstance(r.get("press_timing"), dict) else None
    dec = r.get("decoder") or {}
    hist = sp.get("hist") if sp and isinstance(sp.get("hist"), list) and len(sp["hist"]) == 5 else None
    out = {
        "minutes": round(mins, 2) if mins else None,
        "app_version": r.get("app_version"),
        "frame_pace_property": (r.get("debug_properties") or {}).get("debug.privyhub.frame_pace")
        if isinstance(r.get("debug_properties"), dict) else None,
        "stale_cut_per_min": per_min(dec.get("stale_output_drops"), mins),
        "shown_missed_per_min": per_min(sp.get("refreshes_missed"), mins) if sp else None,
        "shown_over_50_share": round((hist[3] + hist[4]) / sum(hist), 4) if hist and sum(hist) else None,
        "panel": None,
        "frame_pace": None,
        "press_to_shown_p50_ms": pt.get("press_to_shown_p50_ms") if pt else None,
        "press_to_shown_p95_ms": pt.get("press_to_shown_p95_ms") if pt else None,
        "rx_to_shown_p50_ms": (pt.get("stage_p50_ms") or {}).get("rx_to_shown") if pt else None,
        "presses": pt.get("presses") if pt else None,
    }
    if pn:
        ph = pn.get("hist") if isinstance(pn.get("hist"), list) and len(pn["hist"]) == 5 else None
        out["panel"] = {
            "trust": pn.get("trust"),
            "never_shown_per_min": per_min(pn.get("never_shown"), mins),
            "shown_twice_per_min": per_min(pn.get("refreshes_shown_twice"), mins),
            "panel_over_50_share": round((ph[3] + ph[4]) / sum(ph), 4) if ph and sum(ph) else None,
            "release_to_panel_p50_ms": pn.get("release_to_panel_p50_ms"),
            "release_to_panel_p95_ms": pn.get("release_to_panel_p95_ms"),
            "on_vsync_grid_share": pn.get("on_vsync_grid_share"),
            "echo_share": pn.get("echo_share"),
            "callbacks": pn.get("callbacks"),
            "releases": pn.get("releases"),
        }
    if fp:
        out["frame_pace"] = {
            "target_refreshes": fp.get("target_refreshes"),
            "dropped_per_min": per_min(fp.get("dropped_to_catch_up"), mins),
            "rate_drops_expected_per_min": fp.get("rate_drops_expected_per_min"),
            "empty_beats_per_min": per_min(fp.get("empty_beats"), mins),
            "added_delay_p50_ms": fp.get("added_delay_p50_ms"),
            "added_delay_p95_ms": fp.get("added_delay_p95_ms"),
        }
    return out


def main(argv):
    path = argv[1] if len(argv) > 1 else newest()
    if not path or not os.path.isfile(path):
        print(json.dumps({"error": "no report"}))
        return 1
    with open(path) as f:
        print(json.dumps(read(json.load(f)), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
