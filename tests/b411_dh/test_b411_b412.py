#!/usr/bin/env python3
"""Queue DH, B411 (an index of the devices' session reports, under PRIVYHUB_ROWS_MORE) and B412 (the hub watches its
own link: tools/link_watch.py, written and not installed).

    python3 -B -m unittest discover -s tests/b411_dh -p 'test_b411_b412.py' -v

Everything on fakes in temp folders (removed at exit): made-up reports and movie rows, a fake probe (no ping, no
overlay read), a hand-driven clock. The real report writer (companion/games/decoder_session_log.py) is loaded twice,
with the line absent and with it set. What this cannot show: a real device's report arriving at the live hub, and the
real router's answers over a day (only the installed watch shows those).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib
import importlib.util
import json
import os
import shutil
import socket
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import rows_more  # noqa: E402


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


si = _load("sessions_index", "tools/sessions_index.py")
lw = _load("link_watch", "tools/link_watch.py")

SENTINELS = ("SENTINEL_DEVICE_ID", "SENTINEL_NAME", "SENTINEL_TITLE", "SENTINEL_HOST")


def fake_report(cls="handheld", path="overlay_in_app", why="lan_silent", by="setting", conn="direct",
                dur=444919, lost=12, stalls=3, **extra):
    r = {"device_class": cls, "path": path, "path_why": why, "overlay_decided_by": by, "overlay_conn": conn,
         "duration_ms": dur, "video": {"lost_packets": lost, "packets": 1000}, "stall_signal_stalls_sent": stalls,
         "client_id": SENTINELS[0], "device_name": SENTINELS[1], "title": SENTINELS[2], "host": SENTINELS[3],
         "debug_properties": {"x": SENTINELS[1]}}
    r.update(extra)
    return r


def doc_for(report, t="2026-12-07T23:04:17.400Z"):
    return {"schema": "privyhub_native_decoder_session_log_v1", "received_at_utc": t, "report": report,
            "host": {"host_thermal_c": None, "where": SENTINELS[3]}}


class Tmp(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="b411_", dir=os.environ.get("TMPDIR")))
        self.addCleanup(shutil.rmtree, self.root, True)


# ---- B411: the line ------------------------------------------------------------------------------------------------

class IndexLine(unittest.TestCase):
    def test_exact_keys_and_values(self):
        line = rows_more.session_index_line(doc_for(fake_report()), "native_decoder_20261207_230417_400.json")
        self.assertEqual(tuple(line.keys()), rows_more.INDEX_KEYS)
        self.assertEqual(line, {"t": "2026-12-07T23:04:17.400Z", "file": "native_decoder_20261207_230417_400.json",
                                "device_class": "handheld", "path": "overlay_in_app", "path_why": "lan_silent",
                                "overlay_decided_by": "setting", "overlay_conn": "direct", "length_s": 444.9,
                                "lost_packets": 12, "stalls": 3})

    def test_nothing_else_passes(self):
        text = json.dumps(rows_more.session_index_line(doc_for(fake_report()),
                                                       "native_decoder_20261207_230417_400.json"))
        for s in SENTINELS:
            self.assertNotIn(s, text)

    def test_a_value_not_a_short_word_becomes_other(self):
        r = fake_report(cls="Living Room", path="a.b.c.d", why="x:y", by="SENTINEL_NAME", conn="d" * 41)
        line = rows_more.session_index_line(doc_for(r), "native_decoder_20261207_230417_400.json")
        for k in ("device_class", "path", "path_why", "overlay_decided_by", "overlay_conn"):
            self.assertEqual(line[k], "other", k)
        self.assertNotIn("SENTINEL", json.dumps(line))

    def test_bad_file_time_and_counts_are_none(self):
        r = fake_report(dur="long", lost=True, stalls=-1)
        line = rows_more.session_index_line(doc_for(r, t="yesterday SENTINEL_HOST"), "some/where/SENTINEL_TITLE.json")
        self.assertEqual((line["t"], line["file"], line["length_s"], line["lost_packets"], line["stalls"]),
                         (None, None, None, None, None))
        missing = rows_more.session_index_line({"report": {}}, "native_decoder_20261207_230417_400.json")
        self.assertEqual(missing["device_class"], None)


# ---- B411: the hub's hook, absent and set --------------------------------------------------------------------------

class HubHook(Tmp):
    def _writer(self, flag: str | None):
        old = os.environ.pop("PRIVYHUB_ROWS_MORE", None)
        try:
            if flag is not None:
                os.environ["PRIVYHUB_ROWS_MORE"] = flag
            import games.decoder_session_log as dsl
            return importlib.reload(dsl)
        finally:
            os.environ.pop("PRIVYHUB_ROWS_MORE", None)
            if old is not None:
                os.environ["PRIVYHUB_ROWS_MORE"] = old

    def tearDown(self) -> None:
        self._writer(None)   # leave the module as the hub has it without the line

    def test_absent_no_index_and_nothing_imported(self):
        for flag in (None, "", "0", "true"):
            w = self._writer(flag)
            self.assertIsNone(w._rows_more, flag)
            out = w.write_decoder_session_log(self.root, json.dumps(fake_report()))
            self.assertEqual(set(out), {"ok", "saved", "log_path"})
            self.assertEqual(sorted(p.name for p in (self.root / "logs" / "games").iterdir()), ["decoder_sessions"])
            self.assertFalse(rows_more.index_path(self.root).exists())

    def test_absent_report_file_unchanged(self):
        w = self._writer(None)
        out = w.write_decoder_session_log(self.root, json.dumps(fake_report()), host_extra={"fec_pacing": None})
        saved = json.loads((self.root / out["log_path"]).read_text())
        self.assertEqual(list(saved), ["schema", "received_at_utc", "report", "host"])
        self.assertEqual(saved["report"], fake_report())

    def test_set_one_line_per_report_in_the_one_file(self):
        w = self._writer("1")
        self.assertIsNotNone(w._rows_more)
        outs = []
        for c, k in (("tv", "relayed"), ("handheld", "direct")):
            time.sleep(0.003)            # a report's file name is its millisecond: two in one would be one file
            outs.append(w.write_decoder_session_log(self.root, json.dumps(fake_report(cls=c, conn=k))))
        idx = self.root / "logs" / "games" / "decoder_sessions_index.jsonl"
        self.assertTrue(idx.exists())
        self.assertEqual(sorted(p.name for p in (self.root / "logs" / "games").iterdir()),
                         ["decoder_sessions", "decoder_sessions_index.jsonl"])
        lines = [json.loads(x) for x in idx.read_text().splitlines()]
        self.assertEqual(len(lines), 2)
        for out, line in zip(outs, lines):
            saved = json.loads((self.root / out["log_path"]).read_text())
            self.assertEqual(line, rows_more.session_index_line(saved, Path(out["log_path"]).name))
            self.assertEqual(line["file"], Path(out["log_path"]).name)
        self.assertEqual([(x["device_class"], x["overlay_conn"]) for x in lines], [("tv", "relayed"),
                                                                                 ("handheld", "direct")])
        for s in SENTINELS:
            self.assertNotIn(s, idx.read_text())

    def test_set_index_failure_never_fails_the_save(self):
        w = self._writer("1")
        (self.root / "logs" / "games" / "decoder_sessions_index.jsonl").mkdir(parents=True)
        out = w.write_decoder_session_log(self.root, json.dumps(fake_report()))
        self.assertTrue(out["saved"])
        self.assertTrue((self.root / out["log_path"]).exists())


# ---- B411: the tool ------------------------------------------------------------------------------------------------

class Tool(Tmp):
    NOW = dt.datetime(2026, 12, 8, 1, 0, tzinfo=dt.timezone.utc)

    def _reports(self):
        d = self.root / "logs" / "games" / "decoder_sessions"
        d.mkdir(parents=True)
        made = {}
        for i, (stamp, cls, conn) in enumerate((("20261120_010000_000", "tv", "direct"),        # 18 days: out
                                                ("20261125_010000_000", "tv", "relayed"),
                                                ("20261207_230417_400", "handheld", "direct"),
                                                ("20261208_004906_682", "handheld", "relayed"))):
            n = f"native_decoder_{stamp}.json"
            t = dt.datetime.strptime(stamp[:15], "%Y%m%d_%H%M%S").strftime("%Y-%m-%dT%H:%M:%S.000Z")
            (d / n).write_text(json.dumps(doc_for(fake_report(cls=cls, conn=conn), t=t)))
            made[n] = hashlib.sha256((d / n).read_bytes()).hexdigest()
        (d / "native_decoder_20261207_120000_000.json").write_text("{not json")
        (d / "notes.txt").write_text("SENTINEL_TITLE")
        return d, made

    def test_fourteen_days_one_file_reports_untouched(self):
        d, made = self._reports()
        before = {p.name: (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()) for p in d.iterdir()}
        self.assertEqual(si.main(["--days", "14"], root=self.root, now=self.NOW), 0)
        after = {p.name: (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()) for p in d.iterdir()}
        self.assertEqual(before, after)
        files = sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*") if p.is_file())
        self.assertEqual(files, sorted(["logs/games/decoder_sessions_index.jsonl"]
                                       + [f"logs/games/decoder_sessions/{n}" for n in before]))
        lines = [json.loads(x) for x in rows_more.index_path(self.root).read_text().splitlines()]
        self.assertEqual([x["file"] for x in lines], ["native_decoder_20261125_010000_000.json",
                                                      "native_decoder_20261207_230417_400.json",
                                                      "native_decoder_20261208_004906_682.json"])
        self.assertEqual(lines[1], rows_more.session_index_line(
            json.loads((d / "native_decoder_20261207_230417_400.json").read_text()),
            "native_decoder_20261207_230417_400.json"))
        for s in SENTINELS:
            self.assertNotIn(s, rows_more.index_path(self.root).read_text())

    def test_refuses_an_existing_index_without_replace(self):
        self._reports()
        si.main(["--days", "14"], root=self.root, now=self.NOW)
        with self.assertRaises(SystemExit):
            si.main(["--days", "14"], root=self.root, now=self.NOW)
        self.assertEqual(si.main(["--days", "1", "--replace"], root=self.root, now=self.NOW), 0)
        self.assertEqual(len(rows_more.index_path(self.root).read_text().splitlines()), 2)

    def test_refuses_a_link_in_its_place(self):
        self._reports()
        elsewhere = self.root / "elsewhere.jsonl"
        elsewhere.write_text("")
        os.symlink(elsewhere, rows_more.index_path(self.root))
        with self.assertRaises(SystemExit):
            si.main(["--days", "14", "--replace"], root=self.root, now=self.NOW)
        self.assertEqual(elsewhere.read_text(), "")

    def test_summary_by_class_and_connection_only(self):
        lines = [rows_more.session_index_line(doc_for(fake_report(cls="tv", conn="relayed")),
                                              "native_decoder_20261207_230417_400.json")]
        self.assertEqual(si.summary(lines), "1 lines\n  tv  path=overlay_in_app  conn=relayed")


# ---- B412: link_watch ----------------------------------------------------------------------------------------------

def at(h, m, s=0, day=7):
    return dt.datetime(2026, 12, day, h, m, s, tzinfo=dt.timezone.utc).timestamp()


class FakeProbe:
    def __init__(self):
        self.gw = "gw"                       # a stand-in; the watch never writes it
        self.answer = True
        self.relay_now = "up"
        self.pinged = []

    def gateway(self):
        return self.gw

    def ping(self, addr):
        self.pinged.append(addr)
        return self.answer

    def relay(self):
        return self.relay_now


def rows(p: Path):
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


class Gateway(unittest.TestCase):
    HEAD = "Iface\tDestination\tGateway \tFlags\tRefCnt\tUse\tMetric\tMask\t\tMTU\tWindow\tIRTT\n"

    def _line(self, iface, dest, gw_hex, flags, metric, mask="00000000"):
        return f"{iface}\t{dest}\t{gw_hex}\t{flags}\t0\t0\t{metric}\t{mask}\t0\t0\t0\n"

    def test_lowest_metric_default_route_with_a_gateway(self):
        a, b = os.urandom(4).hex().upper(), os.urandom(4).hex().upper()   # made up each run
        text = (self.HEAD + self._line("x0", "00000000", a, "0003", 600) + self._line("x1", "00000000", b, "0003", 100)
                + self._line("x1", "0000000A", "00000000", "0001", 0, "000000FF"))
        self.assertEqual(lw.default_gateway(text), socket.inet_ntoa(bytes.fromhex(b)[::-1]))

    def test_none_without_a_default_route(self):
        self.assertIsNone(lw.default_gateway(self.HEAD + self._line("x0", "0000000A", "00000000", "0001", 0,
                                                                     "000000FF")))
        self.assertIsNone(lw.default_gateway(""))


class Watch(Tmp):
    def test_a_row_per_missed_second_and_a_minute_row(self):
        p, log = FakeProbe(), lw.DayLog(self.root)
        w = lw.Watcher(p, log)
        w.note_relay("up")
        for s in range(60):
            p.answer = not (10 <= s < 14 or s in (30, 50, 51))
            if s == 40:
                w.note_relay("down")
            w.second(at(12, 0, s))
        w.second(at(12, 1, 0))                  # the next minute's first second writes the minute row
        rs = rows(log.path)
        miss = [r for r in rs if r["event"] == "miss"]
        self.assertEqual(len(miss), 7)
        self.assertEqual([r["run"] for r in miss], [1, 2, 3, 4, 1, 1, 2])
        self.assertEqual(miss[0], {"t": "2026-12-07T12:00:10Z", "event": "miss", "run": 1, "why": "no_answer"})
        minute = [r for r in rs if r["event"] == "minute"]
        self.assertEqual(minute, [{"t": "2026-12-07T12:00:00Z", "event": "minute", "pings": 60, "misses": 7,
                                   "longest_run": 4, "relay": "down", "relay_up": 1, "relay_down": 1,
                                   "relay_unknown": 0}])

    def test_no_route_is_a_miss_and_no_address_is_written(self):
        p, log = FakeProbe(), lw.DayLog(self.root)
        p.gw = None
        w = lw.Watcher(p, log)
        w.second(at(12, 0, 0))
        self.assertEqual(rows(log.path)[0]["why"], "no_route")
        self.assertEqual(p.pinged, [])
        p.gw = "SENTINEL_HOST"
        p.answer = False
        w.second(at(12, 0, 1))
        w.flush(partial=True)
        self.assertNotIn("SENTINEL_HOST", log.path.read_text())

    def test_answered_seconds_write_no_row(self):
        p, log = FakeProbe(), lw.DayLog(self.root)
        w = lw.Watcher(p, log)
        for s in range(59):
            w.second(at(12, 0, s))
        self.assertFalse(log.path.exists())

    def test_a_new_file_each_day_and_fourteen_kept(self):
        log = lw.DayLog(self.root)
        for d in range(1, 31):
            (self.root / f"link_watch.2026-11-{d:02d}.jsonl").write_text("{}\n")
        log.write({"t": "2026-12-06T23:59:59Z", "event": "miss"})
        log.write({"t": "2026-12-07T00:00:00Z", "event": "miss"})
        self.assertEqual(rows(self.root / "link_watch.2026-12-06.jsonl"), [{"t": "2026-12-06T23:59:59Z",
                                                                           "event": "miss"}])
        self.assertEqual(rows(log.path), [{"t": "2026-12-07T00:00:00Z", "event": "miss"}])
        days = sorted(n for n in os.listdir(self.root) if lw.DAY_FILE.match(n))
        self.assertEqual(days[0], "link_watch.2026-11-23.jsonl")      # 12-07 less 14 days
        self.assertEqual(days[-1], "link_watch.2026-12-06.jsonl")

    def test_a_restart_on_a_new_day_turns_the_old_file_over(self):
        lw.DayLog(self.root).write({"t": "2026-12-06T10:00:00Z", "event": "start"})
        lw.DayLog(self.root).write({"t": "2026-12-07T10:00:00Z", "event": "start"})
        self.assertTrue((self.root / "link_watch.2026-12-06.jsonl").exists())
        self.assertEqual(len(rows(self.root / "link_watch.jsonl")), 1)

    def test_watch_runs_seconds_and_reads_the_relay(self):
        p, log = FakeProbe(), lw.DayLog(self.root)
        p.answer = False
        clock = [at(12, 0, 30)]
        mono = [0.0]

        def sleep(s):
            clock[0] += s
            mono[0] += s

        def tick():
            return clock[0]

        w = lw.watch(p, log, seconds=5, clock=tick, mono=lambda: mono[0], sleep=sleep)
        rs = rows(log.path)
        self.assertEqual([r["event"] for r in rs], ["start"] + ["miss"] * 5 + ["minute", "stop"])
        self.assertTrue(rs[-2].get("partial"))
        self.assertEqual((rs[-2]["relay"], rs[-2]["relay_up"]), ("up", 1))   # the first read, before the pings
        self.assertEqual(w.run, 5)


class Report(Tmp):
    def _setup(self, index=True):
        logs = self.root / "logs"
        (logs / "games").mkdir(parents=True)
        # a game 12:00:00-12:10:00 on a handheld, relayed; a movie 13:00:00-13:05:00 on a tv
        game = {"t": "2026-12-07T12:10:00.000Z", "file": "native_decoder_20261207_121000_000.json",
                "device_class": "handheld", "path": "overlay_in_app", "path_why": "lan_silent",
                "overlay_decided_by": "setting", "overlay_conn": "relayed", "length_s": 600.0, "lost_packets": 1,
                "stalls": 0}
        if index:
            (logs / "games" / "decoder_sessions_index.jsonl").write_text(json.dumps(game) + "\n")
        else:
            d = logs / "games" / "decoder_sessions"
            d.mkdir()
            (d / game["file"]).write_text(json.dumps(doc_for(fake_report(conn="relayed", dur=600000),
                                                             t=game["t"])))
        st = int(at(13, 0) * 1000)
        movie = [{"at_utc": f"2026-12-07T13:0{m}:00.000Z", "event": "movie_session", "class": "tv",
                  "user_name": "SENTINEL_NAME", "movie": "SENTINEL_TITLE", "seq": m, "final": m == 5,
                  "record": {"started_at_ms": st, "conn_at_start": "in_app_direct"}} for m in (1, 5)]
        (logs / "movie_sessions.jsonl").write_text("".join(json.dumps(r) + "\n" for r in movie) + "\n")
        wl = lw.DayLog(logs)
        for t in [at(12, 5, s) for s in range(3)] + [at(13, 2, 0)] + [at(14, 0, s) for s in range(4)]:
            wl.write({"t": lw.iso(t), "event": "miss", "run": 1, "why": "no_answer"})
        wl.write({"t": "2026-12-07T14:00:00Z", "event": "minute", "pings": 60, "misses": 4, "longest_run": 4,
                  "relay": "down", "relay_up": 0, "relay_down": 6, "relay_unknown": 0})
        wl.write({"t": "2026-12-08T00:00:01Z", "event": "miss", "run": 9, "why": "no_answer"})   # the next day
        return logs

    def test_sessions_beside_misses(self):
        logs = self._setup()
        dest, text = lw.report(self.root, "2026-12-07")
        self.assertEqual(dest, logs / "link_watch_report_2026-12-07.txt")
        self.assertEqual(dest.read_text(), text)
        lines = text.splitlines()
        self.assertIn("8 missed seconds (longest run 4 s); 1 min with the relay read down", lines[1])
        game = next(x for x in lines if x.startswith("game"))
        movie = next(x for x in lines if x.startswith("movie"))
        self.assertIn("handheld", game)
        self.assertIn("overlay_in_app / relayed", game)
        self.assertIn("12:00:00-12:10:00", game)
        self.assertIn("10 min 0 s", game)
        self.assertTrue(game.endswith("misses 3 (longest run 3 s)"))
        self.assertIn("tv", movie)
        self.assertIn("in_app_direct", movie)
        self.assertTrue(movie.endswith("misses 1 (longest run 1 s)"))
        self.assertEqual(lines[-1], "Nothing playing: 4 missed seconds (longest run 4 s; first 14:00:00, last "
                                    "14:00:03)")
        for s in SENTINELS:
            self.assertNotIn(s, text)

    def test_from_the_reports_when_the_index_has_no_line(self):
        self._setup(index=False)
        _, text = lw.report(self.root, "2026-12-07")
        self.assertIn("the index had no line for this day", text)
        self.assertTrue(next(x for x in text.splitlines() if x.startswith("game")).endswith("misses 3 (longest run 3 s)"))

    def test_refuses_a_bad_date(self):
        self._setup()
        for bad in ("../x", "2026-12-7", "", "2026-12-07/../../x"):
            with self.assertRaises(SystemExit):
                lw.report(self.root, bad)
        self.assertEqual(sorted(p.name for p in (self.root / "logs").iterdir() if p.name.startswith("link_watch_r")),
                         [])


class Unit(unittest.TestCase):
    def test_user_unit_no_root_runs_the_tool(self):
        u = (ROOT / "tools" / "systemd" / "link-watch.service").read_text()
        body = "\n".join(x for x in u.splitlines() if not x.startswith("#"))
        self.assertIn("ExecStart=/usr/bin/python3 -B %h/Projects/onn-stream-test/tools/link_watch.py", body)
        self.assertIn("WantedBy=default.target", body)
        for no in ("User=", "sudo", "/usr/local/sbin", "CAP_"):
            self.assertNotIn(no, body)


if __name__ == "__main__":
    unittest.main()
