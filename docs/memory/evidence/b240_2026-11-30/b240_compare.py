#!/usr/bin/env python3
"""B240 / B241: the onn's session on C against the onn's own sessions -- every figure the client report, the 2-s
heartbeat rows, the recovery events, the 1-s frame-size rows, the host samples and PCSX2's own log hold, each as a
place in the comparison set. Read-only; prints markdown. Numbers and session ids only (no title, no pad id).

    python3 docs/memory/evidence/b240_2026-11-30/b240_compare.py <table copy with C's row>

Sets (the table's play rows of the onn, `device_class` "tv"):
  PIN_HOME  at home (path lan), 5 min or more, on the pinned build (start at or after 2026-11-11T07:34Z, HOME-12V's
            install; the onn ran nothing else until C at 2026-11-30T02:00Z);
  PIN_PS2_1 PS2, one pad, 5 min or more, pinned, any path (none of them at home);
  the queue's set (PS2, home, one pad, 5 min or more, pinned) is counted and is empty.
"""
from __future__ import annotations

import bisect
import glob
import gzip
import importlib.util
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
spec = importlib.util.spec_from_file_location("sr", os.path.join(REPO, "tools", "session_review.py"))
sr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sr)
C_ID = "20261130T020600Z-ps2"
PIN_FROM = sr.ts("2026-11-11T07:34:00Z")
DIAG = os.path.expanduser("~/privyhub_diag")


def reports():
    reps = sr.decoder_reports(sr.Paths())
    return reps, [x[0] for x in reps]


def report_of(row, reps, starts):
    t = sr.ts(row["start_utc"])
    i = bisect.bisect_left(starts, t - 1.5)
    best = None
    for j in range(i, len(reps)):
        if reps[j][0] > t + 1.5:
            break
        best = j
    return reps[best][2] if best is not None else {}


def raw_rows(row):
    p = os.path.join(REPO, "logs", "session_review", "raw", row["id"] + ".jsonl.gz")
    out = {"heartbeat": [], "frames": [], "host": [], "recovery": []}
    if os.path.exists(p):
        with gzip.open(p, "rt") as fh:
            for l in fh:
                r = json.loads(l)
                if r["src"] in out:
                    out[r["src"]].append((sr.ts(r["t"]), r["row"]))
        return out, "raw copy"
    # not yet copied (C's session): the live logs, read-only
    a, b = sr.ts(row["start_utc"]), sr.ts(row["end_utc"])
    paths = sr.Paths()
    for src, name, key in (("heartbeat", "native_stream_heartbeat.log", "received_at_utc"),
                           ("frames", "native_frame_sizes.jsonl", "at_utc"), ("host", "host_resource_samples.jsonl", "at_utc"),
                           ("recovery", "native_stream_recovery.log", "at_utc")):
        seen = {}
        for f in paths.stream_files(name):
            for r in sr.jsonl(f):
                t = sr.ts(r.get(key))
                if t is not None and a - 1 <= t <= b + 2:
                    seen[(round(t, 3), json.dumps(r, sort_keys=True)[:200])] = (t, r)
        out[src] = sorted(seen.values(), key=lambda x: x[0])
    return out, "live logs"


PCSX2_KINDS = {"vu_program_compiled": re.compile(r"microVU\d: Cached Prog"), "vu_branch_stall": re.compile(r"cycle stall on branch"),
               "vif_unpack_compiled": re.compile(r"recVifUnpk: Bucket"), "pine_client": re.compile(r"PINE: New client")}


def pcsx2_counts(row):
    """Lines a minute of each kind in PCSX2's own per-launch log within the session (the keeper's raw copies)."""
    a, b = sr.ts(row["start_utc"]), sr.ts(row["end_utc"])
    best = None
    for d in glob.glob(os.path.join(DIAG, "*", "raw", "ps2logs__*-pcsx2.log")):
        m = re.search(r"(\d{8}T\d{6}Z)-pcsx2\.log$", d)
        t0 = sr.ts(m.group(1)[:4] + "-" + m.group(1)[4:6] + "-" + m.group(1)[6:8] + "T" + m.group(1)[9:11] + ":" +
                   m.group(1)[11:13] + ":" + m.group(1)[13:15] + "Z")
        if t0 <= a and (best is None or t0 > best[0]):
            best = (t0, d)
    if best is None or a - best[0] > 6 * 3600:
        return None
    t0, d = best
    c = {k: 0 for k in PCSX2_KINDS}
    seen = False
    for f in sorted(glob.glob(os.path.join(d, "*"))):
        for line in open(f, errors="replace"):
            m = re.match(r"^\[\s*([\d.]+)\]\s(.*)", line)
            if not m:
                continue
            t = t0 + float(m.group(1))
            if t > b + 60:
                seen = True
            if a <= t <= b:
                for k, rx in PCSX2_KINDS.items():
                    if rx.search(m.group(2)):
                        c[k] += 1
    mins = (b - a) / 60.0
    return {k: round(v / mins, 2) for k, v in c.items()} if (seen or c) else None


def measures(row, rep, raw):
    L = row["length_s"]
    mins, per10 = L / 60.0, L / 600.0
    dec, vid, aud = rep.get("decoder") or {}, rep.get("video") or {}, rep.get("audio") or {}
    m = {}
    # heartbeat 2-s rows: rendered frames a second between consecutive rows (a counter reset skipped)
    hb = [r for _, r in raw["heartbeat"]]
    fps = []
    for p0, p1 in zip(hb, hb[1:]):
        if None in (p0.get("rendered_frames"), p1.get("rendered_frames"), p0.get("elapsed_ms"), p1.get("elapsed_ms")):
            continue
        de = (p1["elapsed_ms"] - p0["elapsed_ms"]) / 1000.0
        if p1["rendered_frames"] >= p0["rendered_frames"] and 1.0 < de < 4.0:
            fps.append((p1["rendered_frames"] - p0["rendered_frames"]) / de)
    m["hb rows"] = len(fps)
    m["hb share of 2-s rows under 58 fps"] = round(sum(1 for x in fps if x < 58) / len(fps), 3) if fps else None
    m["hb share of 2-s rows under 50 fps"] = round(sum(1 for x in fps if x < 50) / len(fps), 3) if fps else None
    m["hb lowest 2-s rate (fps)"] = round(min(fps), 1) if fps else None
    m["rendered fps (decoder.rendered_frames / length)"] = round(dec["rendered_frames"] / L, 2) if dec.get("rendered_frames") else None
    gaps = [e[6] for e in rep.get("slow_events_top_gap") or [] if isinstance(e, list) and len(e) > 6]
    m["max output gap ms (decoder.max_output_gap_ms)"] = dec.get("max_output_gap_ms")
    m["16th largest output gap ms (slow_events_top_gap)"] = min(gaps) if len(gaps) == 16 else None
    m["of the 16 largest gaps, over 100 ms"] = sum(1 for g in gaps if g > 100) if gaps else None
    m["of the 16 largest gaps, over 250 ms"] = sum(1 for g in gaps if g > 250) if gaps else None
    m["late frames / min (decoder.stale_output_drops)"] = row.get("stale_per_min")
    m["decoder drops / 10 min (decoder.dropped_frames)"] = round(dec["dropped_frames"] / per10, 2) if dec.get("dropped_frames") is not None else None
    m["video drops / 10 min (video.dropped_frames)"] = round(vid["dropped_frames"] / per10, 2) if vid.get("dropped_frames") is not None else None
    m["codec spikes >=50 ms / min (decoder.spike_50_ms)"] = round(dec["spike_50_ms"] / mins, 2) if dec.get("spike_50_ms") is not None else None
    m["codec spikes >=80 ms / min (decoder.spike_80_ms)"] = round(dec["spike_80_ms"] / mins, 2) if dec.get("spike_80_ms") is not None else None
    m["max codec ms (decoder.max_codec_ms)"] = dec.get("max_codec_ms")
    m["max codec in flight (decoder.max_codec_in_flight)"] = dec.get("max_codec_in_flight")
    m["queue max (decoder.max_queue_depth)"] = dec.get("max_queue_depth")
    m["queue overflow drops / 10 min"] = round(dec["queue_overflow_drops"] / per10, 2) if dec.get("queue_overflow_drops") is not None else None
    h = dec.get("rx_to_output_histogram_ms")
    m["share rx->output >= 40 ms (rx_to_output_histogram_ms)"] = round(sum(h[2:]) / sum(h), 4) if isinstance(h, list) and sum(h) else None
    m["slow events >=50 ms / min (slow_events_ge_50_ms)"] = round(len(rep["slow_events_ge_50_ms"]) / mins, 2) if isinstance(rep.get("slow_events_ge_50_ms"), list) else None
    m["audio underruns / 10 min (audio.underruns)"] = row.get("audio_underruns_per_10min")
    m["audio starvation events (audio.prolonged_starvation_events)"] = aud.get("prolonged_starvation_events")
    m["lost packets / min (video.lost_packets)"] = round(vid["lost_packets"] / mins, 2) if vid.get("lost_packets") is not None else None
    m["FEC unrecoverable groups / 10 min"] = round(vid["fec_unrecoverable_groups"] / per10, 2) if vid.get("fec_unrecoverable_groups") is not None else None
    m["loss guard episodes / 10 min (loss_guard_episodes)"] = round(rep["loss_guard_episodes"] / per10, 2) if rep.get("loss_guard_episodes") is not None else None
    m["loss guard frames held / 10 min (loss_guard_frames_held)"] = round(rep["loss_guard_frames_held"] / per10, 2) if rep.get("loss_guard_frames_held") is not None else None
    m["loss guard longest hold ms (loss_guard_max_hold_ms)"] = rep.get("loss_guard_max_hold_ms")
    m["stall signals sent / 10 min (stall_signal_stalls_sent)"] = round(rep["stall_signal_stalls_sent"] / per10, 2) if rep.get("stall_signal_stalls_sent") is not None else None
    m["round trip p50 ms (table rtt_p50_ms)"] = row.get("rtt_p50_ms")
    m["pauses / 10 min (table pauses_per_10min)"] = row.get("pauses_per_10min")
    # frame-size rows, 1 s: the hub's sent frames and how small they were
    fr = [r for _, r in raw["frames"] if r.get("frames")]
    m["hub seconds under 58 frames, share"] = round(sum(1 for r in fr if r["frames"] < 58) / len(fr), 3) if fr else None
    mp = sorted(r.get("mean_packets") for r in fr if r.get("mean_packets") is not None)
    m["hub mean packets a frame, p50 (frame sizes)"] = mp[len(mp) // 2] if mp else None
    m["hub seconds with mean under 2 packets a frame, share"] = round(sum(1 for x in mp if x < 2) / len(mp), 3) if mp else None
    hs = [r for _, r in raw["host"]]
    m["hub load1 max (host samples)"] = max((r["loadavg"][0] for r in hs if isinstance(r.get("loadavg"), list) and r["loadavg"]), default=None)
    m["hub temp max C (host samples)"] = max((r["host_thermal_c"] for r in hs if r.get("host_thermal_c") is not None), default=None)
    enc = [sr.ex_host(r)["enc_cpu"] for r in hs if sr.ex_host(r)["enc_cpu"] is not None]
    emu = [sr.ex_host(r)["emu_cpu"] for r in hs if sr.ex_host(r)["emu_cpu"] is not None]
    m["hub encoder CPU % p50 (host samples)"] = sr.med(enc)
    m["hub emulator CPU % p50 (host samples)"] = sr.med(emu)
    m["host samples"] = len(hs)
    if row.get("system") == "ps2":
        pc = pcsx2_counts(row)
        if pc:
            for k, v in pc.items():
                m["PCSX2 %s lines / min" % k] = v
    return m


def place(x, vals):
    v = sorted(y for y in vals if y is not None)
    if x is None or not v:
        return "not known", len(v), None
    above = sum(1 for y in v if y > x)
    below = sum(1 for y in v if y < x)
    p10, p90 = sr.pct(v, 0.1), sr.pct(v, 0.9)
    if x > v[-1] or x < v[0]:
        verdict = "differs (outside all %d)" % len(v)
    elif x > p90 or x < p10:
        verdict = "at the edge (beyond p90/p10)"
    else:
        verdict = "does not differ"
    return verdict, len(v), "%d below, %d above" % (below, above)


def main(argv):
    table = [json.loads(l) for l in open(argv[1])]
    onn = [r for r in table if r.get("played") == "yes" and r.get("device_class") == "tv"]
    c = next(r for r in onn if r["id"] == C_ID)
    pinned = [r for r in onn if r["id"] != C_ID and PIN_FROM <= sr.ts(r["start_utc"]) < sr.ts("2026-11-30T02:00:00Z")]
    home = [r for r in pinned if r.get("path") == "lan" and r["length_s"] >= 300]
    ps2_1 = [r for r in pinned if r.get("system") == "ps2" and r.get("pads_joined") == 1 and r["length_s"] >= 300]
    queue_set = [r for r in ps2_1 if r.get("path") == "lan"]
    reps, starts = reports()
    title_of = lambda rep: (rep.get("capture_description") or "").split("\n")[-1]
    crep = report_of(c, reps, starts)
    craw, csrc = raw_rows(c)
    cm = measures(c, crep, craw)
    sets = {}
    for name, rs in (("home", home), ("ps2_1", ps2_1)):
        out = []
        for r in rs:
            rep = report_of(r, reps, starts)
            raw, _ = raw_rows(r)
            mm = measures(r, rep, raw)
            mm["_same_game"] = bool(title_of(rep)) and title_of(rep) == title_of(crep)
            mm["_id"] = r["id"]
            out.append(mm)
        sets[name] = out
    print("C's session %s (%s rows); the queue's set (PS2, home, one pad, 5 min+, pinned): %d sessions; PIN_HOME %d; "
          "PIN_PS2_1 %d (of them the same game as C: %d)" % (C_ID, csrc, len(queue_set), len(home), len(ps2_1),
                                                              sum(1 for m in sets["ps2_1"] if m["_same_game"])))
    print("\n| measure (file, field) | C | onn home 5 min+, pinned: p10 / p50 / p90 (n) | C's place | PS2 one pad 5 min+, pinned: p50 (n) | C's place |")
    print("|---|---|---|---|---|---|")
    for k, x in cm.items():
        hv = [m.get(k) for m in sets["home"]]
        pv = [m.get(k) for m in sets["ps2_1"]]
        vh, nh, _ = place(x, hv)
        vp, npp, _ = place(x, pv)
        hvv = [y for y in hv if y is not None]
        print("| %s | %s | %s / %s / %s (%d) | %s | %s (%d) | %s |" % (k, x, sr.pct(hvv, 0.1), sr.med(hvv), sr.pct(hvv, 0.9), nh, vh,
                                                                     sr.med([y for y in pv if y is not None]), npp, vp))
    # C's own lists: the 16 largest gaps with when; the pauses; the recovery rows
    a = sr.ts(c["start_utc"])
    print("\nC's 16 largest output gaps (slow_events_top_gap: elapsed s, gap ms): " + ", ".join(
        "%.0f s %d" % (e[0] / 1000, e[6]) for e in sorted(crep.get("slow_events_top_gap") or [], key=lambda e: -e[6])))
    print("\nC's recovery rows (native_stream_recovery.log), seconds into the session:")
    for t, r in craw["recovery"]:
        print("- %+.1f s %s %s" % (t - a, r.get("event"), {k: r[k] for k in ("reason", "trigger", "why", "outcome", "age_ms", "away_ms", "via") if k in r}))
    fps = []
    hb = [r for _, r in craw["heartbeat"]]
    for p0, p1 in zip(hb, hb[1:]):
        if None not in (p0.get("rendered_frames"), p1.get("rendered_frames"), p0.get("elapsed_ms"), p1.get("elapsed_ms")):
            de = (p1["elapsed_ms"] - p0["elapsed_ms"]) / 1000.0
            if p1["rendered_frames"] >= p0["rendered_frames"] and 1.0 < de < 4.0:
                fps.append((p1["elapsed_ms"] / 1000, round((p1["rendered_frames"] - p0["rendered_frames"]) / de, 1)))
    print("\nC's 2-s rows under 58 fps (elapsed s, fps): " + ", ".join("%.0f %s" % x for x in fps if x[1] < 58))
    lows = [(sr.ts(r.get("at_utc")) - a, r["frames"], r.get("mean_packets")) for _, r in craw["frames"] if r.get("frames") and r["frames"] < 58]
    print("\nC's hub seconds under 58 frames (s, frames, mean packets): " + ", ".join("%.0f %d %s" % x for x in lows))
    print("\nPS2 one-pad pinned sessions, the same game as C or not: " + ", ".join(
        "%s %s late/min %s gap %s" % (m["_id"], "same" if m["_same_game"] else "other", m.get("late frames / min (decoder.stale_output_drops)"),
                                      m.get("max output gap ms (decoder.max_output_gap_ms)")) for m in sets["ps2_1"]))


if __name__ == "__main__":
    main(sys.argv)
