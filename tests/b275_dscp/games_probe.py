#!/usr/bin/env python3
"""B275's probe, run in a subprocess: the games plugin's stream start and report routes (the companion tree in
argv[1]) with a made-up emulator and stream whose start marks a real socket as the relay does; rows and the report
under the project root argv[2]; argv[3] the client address. Prints the start's result, the report's hub side and the
recovery rows, as JSON lines."""
import importlib.util
import json
import socket
import sys
import types
from pathlib import Path

comp, root, client = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
sys.path.insert(0, str(comp))
from games import link_drop_recovery as ldr  # noqa: E402
import native_fec_relay  # noqa: E402

spec = importlib.util.spec_from_file_location("b275_games_plugin", comp / "plugins" / "games.py")
G = importlib.util.module_from_spec(spec)
spec.loader.exec_module(G)
rec = ldr.LinkDropRecovery(
    root, pause_game=lambda: None, resume_game=lambda: None, save_recovery_state=lambda: {},
    restart_encoder=lambda: {}, full_start_encoder=lambda: {}, stream_active=lambda: True,
    end_session=lambda: None, client_packet_age_ms=lambda: 10.0, recovery_save_detail=lambda: {})


class Emu:
    active_game = {"id": "g1", "system": "ps2", "title": "t"}
    _players_session = None

    def status(self):
        return {"active": True, "paused": True, "pid": 1}

    def pause(self):
        return self.status()


socks = []


def fake_start(client_ip, port, managed_process_id):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)     # what relay.start() does with its send socket
    socks.append(s)
    if getattr(native_fec_relay, "_dscp", None) is not None:
        native_fec_relay._dscp.mark(s, native_fec_relay._dscp.VIDEO, "video", client_ip)
    return {"ok": True}


p = object.__new__(G.GamesPlugin)
p.PROJECT_ROOT = root
p._emulator = Emu()
p._recovery = rec
p._native_stream = types.SimpleNamespace(_session_io=types.SimpleNamespace(controller=None), _fec_relay=None,
                                         start=fake_start, fec_pacing_status=lambda: {"pacing_us": 0})
p._diagnostic_heartbeat_interval_ms = lambda: 2000
try:
    p.handle_post_request("native-stream-start", "port=5000", client)
    print(json.dumps({"ok": True, "tos": socks[-1].getsockopt(socket.IPPROTO_IP, socket.IP_TOS)}))
except Exception as e:
    print(json.dumps({"ok": False, "error": type(e).__name__, "msg": str(e)[:200]}))
p.handle_decoder_session_log(json.dumps({"app_version": "x"}))
reports = sorted((root / "logs" / "games" / "decoder_sessions").glob("*.json"))
host = json.loads(reports[-1].read_text())["host"]
host.pop("host_thermal_c", None)
print(json.dumps({"host": host}))
log = root / "logs" / "games" / "native_stream_recovery.log"
for line in (log.read_text().splitlines() if log.exists() else []):
    print(line)
