#!/usr/bin/env python3
"""B266's probe, run in a subprocess: the hub's heartbeat and start routes (the companion tree in argv[1]) with a
made-up emulator and stream; rows under the project root argv[2]; argv[3:] are steps: `hb:<query>` or `start`.
Prints each step's result, then the heartbeat and recovery rows, as JSON lines."""
import importlib.util
import json
import socket
import sys
import types
from pathlib import Path

comp, root = Path(sys.argv[1]), Path(sys.argv[2])
LOOP = socket.inet_ntoa(bytes([127, 0, 0, 1]))
sys.path.insert(0, str(comp))
from games import link_drop_recovery as ldr  # noqa: E402
import native_fec_relay  # noqa: E402

spec = importlib.util.spec_from_file_location("b266_games_plugin", comp / "plugins" / "games.py")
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
        return {"active": True, "paused": True, "pid": 1}

    def pause(self):
        return self.status()


relay = native_fec_relay.NativeVideoFecRelay(local_port=0)
schemes = []


def fake_start(client_ip, port, managed_process_id):
    relay._configure_scheme(client_ip)          # what relay.start() does with the client
    schemes.append([relay.fec_scheme, relay.fec_scheme_source])
    return {"ok": True}


p = object.__new__(G.GamesPlugin)
p.PROJECT_ROOT = root
p._emulator = Emu()
p._recovery = rec
p._native_stream = types.SimpleNamespace(_session_io=types.SimpleNamespace(controller=None), _fec_relay=relay,
                                         start=fake_start)
p._diagnostic_heartbeat_interval_ms = lambda: 2000
if getattr(G, "_home_trial", None) is not None:
    p._home_trial_inst = G._home_trial.HomeTrial(root / "trial_state.json")
print(json.dumps({"imported": getattr(G, "_home_trial", None) is not None}))
for step in sys.argv[3:]:
    try:
        if step == "start":
            p.handle_post_request("native-stream-start", "port=5000", LOOP)
            print(json.dumps({"ok": True, "scheme": schemes[-1]}))
        else:
            r = p.handle_post_request("native-stream-heartbeat", step[3:], LOOP)
            print(json.dumps({"ok": bool(r.get("ok"))}))
    except Exception as e:
        print(json.dumps({"ok": False, "error": type(e).__name__, "msg": str(e)[:200]}))
print(json.dumps({"host": p._home_trial_host() if hasattr(p, "_home_trial_host") else None}))
for name in ("native_stream_heartbeat.log", "native_stream_recovery.log"):
    log = root / "logs" / "games" / name
    for line in (log.read_text().splitlines() if log.exists() else []):
        print(line)
