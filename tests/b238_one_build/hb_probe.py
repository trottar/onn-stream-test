#!/usr/bin/env python3
"""B238's probe, run in a subprocess: one hub's heartbeat route (the companion tree in argv[1]) given the queries in
argv[3:], rows written under the project root argv[2]; prints the heartbeat log's rows as JSON lines."""
import importlib.util
import json
import socket
import sys
import types
from pathlib import Path

comp, root = Path(sys.argv[1]), Path(sys.argv[2])
LOOP = socket.inet_ntoa(bytes([127, 0, 0, 1]))   # loopback, built here so no address literal sits in a record
sys.path.insert(0, str(comp))
from games import link_drop_recovery as ldr  # noqa: E402

spec = importlib.util.spec_from_file_location("b238_games_plugin", comp / "plugins" / "games.py")
G = importlib.util.module_from_spec(spec)
spec.loader.exec_module(G)
rec = ldr.LinkDropRecovery(
    root, pause_game=lambda: None, resume_game=lambda: None, save_recovery_state=lambda: {},
    restart_encoder=lambda: {}, full_start_encoder=lambda: {}, stream_active=lambda: True,
    end_session=lambda: None, client_packet_age_ms=lambda: 10.0, recovery_save_detail=lambda: {})


class Emu:
    active_game = {"id": "g1", "system": "ps1", "title": "t"}
    _players_session = None

    def status(self):
        return {"active": True, "paused": False, "pid": 1}


p = object.__new__(G.GamesPlugin)
p.PROJECT_ROOT = root
p._emulator = Emu()
p._recovery = rec
p._native_stream = types.SimpleNamespace(_session_io=types.SimpleNamespace(controller=None))
p._diagnostic_heartbeat_interval_ms = lambda: 2000
for q in sys.argv[3:]:
    try:
        r = p.handle_post_request("native-stream-heartbeat", q, LOOP)
        print(json.dumps({"ok": bool(r.get("ok"))}))
    except Exception as e:  # a refused heartbeat is a result too
        print(json.dumps({"ok": False, "error": type(e).__name__}))
log = root / "logs" / "games" / "native_stream_heartbeat.log"
for line in (log.read_text().splitlines() if log.exists() else []):
    print(line)
