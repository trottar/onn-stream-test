#!/usr/bin/env python3
"""E3: the adopted state (since the two measuring switches, 2026-11-30, twenty-one; twenty-two with the cast, 2026-12-05; twenty-five with the switch, the stale-stall bound and the PS2 ready check, 2026-12-05; twenty-seven with the switch's fail-fast give-back and the PS2 boot wait, 2026-12-05: live, the guide index, Snes9x, recovery v2, the SNES capture fix output_rate, the overlay provider, session identity v2, the Opus audio path, the client's link report, the link-recovery stack, the fast restart, the fast restart unlocked, the WAN lines on a remote session, the step in place, the movie range log, the PS2 launch kind, the N64 launch kind, the GameCube launch kind, the step hold, the shown pace, the press timing, the cast, the switch, the stale-stall bound, the PS2 ready check, the switch's fail-fast give-back, the PS2 boot wait; the list and the drop-in checks are e1_suite's ADOPTED / preflight) as one JSON line (preflight -- since E4-S2 also no e4_constraint.conf --, PS1 files, APK, no game / RetroArch / encoder). Read-only."""
import sys, json, importlib.util
spec=importlib.util.spec_from_file_location('s','/home/privyhub/Projects/onn-stream-test/tools/e1_suite.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
mp=m.mainpid()
pf=m.preflight()
# B306 (queue CO): the APK from adb when it answers, else from what the app itself reports (no adb); an older app on the
# pin's build sends no hash: UNREAD, not a fail. `onn` says when the onn is on its own connection.
apk,apk_how=m.apk_state(m.apk_hash() if pf["adb"] else None, m.onn_app_report())
d={"at_utc":m.utc(),"preflight":pf,"ps1_files_identical":m.ps1_files_identical(),"apk":apk,"apk_how":apk_how,"retroarch":len(m.retroarch_pids()),"encoder":len(m.encoder_pids()),"mainpid_serves_8765":mp==m.serving_pid()}
if pf.get("onn"): d["onn"]=pf["onn"]
d["ok"]=pf["ok"] and d["ps1_files_identical"] and m.apk_ok(apk,apk_how,pf["adb"]) and not pf["game_active"] and d["retroarch"]==0 and d["encoder"]==0
# B20: the six PRIVYHUB_LINK_RECOVERY implies, as they will act -- only when the service's environ carries it (absent: no key)
if any(x.startswith("PRIVYHUB_LINK_RECOVERY=") for x in d["preflight"]["environ"]):
    sys.path.insert(0,'/home/privyhub/Projects/onn-stream-test/companion'); import link_recovery; d["link_recovery"]=link_recovery.describe(d["preflight"]["environ"])
print(json.dumps(d))
