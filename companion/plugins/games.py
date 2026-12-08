from __future__ import annotations

import hashlib
import json
import os
import threading
import time

from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlencode

from games.emulator_manager import EmulatorError, EmulatorManager
from games.decoder_session_log import write_decoder_session_log
from games.native_stream_heartbeat import (
    append_native_stream_heartbeat,
    latest_native_stream_heartbeat,
    loss_per_min_recent,
)
from games.link_drop_recovery import (
    DESYNC_MS,
    LinkDropRecovery,
)
from games.startup_reconcile import run_startup_metadata_reconcile
from native_stream import NativeStreamError, NativeStreamManager
import adaptive_bitrate_live
from adaptive_bitrate_live import get_controller as adaptive_bitrate_controller

# B20: PRIVYHUB_LINK_RECOVERY=1 implies the six stack lines below (an explicit one wins), before any of them is read.
# Absent = today: nothing imported.
_link_recovery = None
if (os.environ.get("PRIVYHUB_LINK_RECOVERY") or "").strip():
    import link_recovery as _link_recovery
    _link_recovery.apply(os.environ)

# B22: a guarded client restart's start answered before the old teardown, only with PRIVYHUB_RESTART_FAST=1.
# Absent = today: nothing imported.
_restart_fast = None
if (os.environ.get("PRIVYHUB_RESTART_FAST") or "").strip() == "1":
    import restart_fast as _restart_fast

# B24: inside the adopted fast restart, the ready at the new encoder's check (the old audio after it, outside the lock),
# only with PRIVYHUB_RESTART_FAST_UNLOCK=1 as well. Absent = the adopted G-A5 worker: nothing imported.
_restart_fast_unlock = None
if _restart_fast is not None and (os.environ.get("PRIVYHUB_RESTART_FAST_UNLOCK") or "").strip() == "1":
    import restart_fast_unlock as _restart_fast_unlock

# B23: the hold's H and the stall's threshold per path class (WAN-R1), only with PRIVYHUB_LINK_RECOVERY_WAN=1.
# Absent = today: nothing imported.
_link_recovery_wan = None
if (os.environ.get("PRIVYHUB_LINK_RECOVERY_WAN") or "").strip() == "1":
    import link_recovery_wan as _link_recovery_wan

# B28: PRIVYHUB_REMOTE=1 -- the four WAN lines, each acting only on a remote-class session (the LAN as today).
# Absent = today: nothing imported.
_remote_umbrella = None
if (os.environ.get("PRIVYHUB_REMOTE") or "").strip() == "1":
    import remote_umbrella as _remote_umbrella

# B246: the onn's background load -- the sampler (PRIVYHUB_ONN_SAMPLER=1) and the quiet stop at a session's start
# (PRIVYHUB_ONN_QUIET=1). Both absent = today: nothing imported, nothing run.
_onn_background = None
_onn_quiet = (os.environ.get("PRIVYHUB_ONN_QUIET") or "").strip() == "1"
if (os.environ.get("PRIVYHUB_ONN_SAMPLER") or "").strip() == "1" or _onn_quiet:
    import onn_background as _onn_background

# B266: the home trial, one arm a direct-path tv session (PRIVYHUB_HOME_TRIAL=fec). Absent = today: nothing imported.
_home_trial = None
if (os.environ.get("PRIVYHUB_HOME_TRIAL") or "").strip().lower() == "fec":
    import home_trial as _home_trial

# B275: the stream's packets marked for the Wi-Fi's queues (PRIVYHUB_DSCP=1): a start row and the report's hub side
# say what was asked and what each socket read back. Absent = today: nothing imported, no row, no key.
_dscp = None
if (os.environ.get("PRIVYHUB_DSCP") or "").strip() == "1":
    import dscp_mark as _dscp

# B276: the capture at a 59.94 source's own rate (PRIVYHUB_CAPTURE_SOURCE_RATE=1): the rate set on the stream manager
# at each start, by the emulator's launch kind, and a start row. Absent = today: nothing imported, nothing set.
_capture_source_rate = None
if (os.environ.get("PRIVYHUB_CAPTURE_SOURCE_RATE") or "").strip() == "1":
    import capture_source_rate as _capture_source_rate

# B3: the client's Wi-Fi link fields in the heartbeat, only with PRIVYHUB_LINK_REPORT=1. Absent = today.
_LINK_FIELDS = None
if (os.environ.get("PRIVYHUB_LINK_REPORT") or "").strip() == "1":
    from games.native_stream_heartbeat import LINK_FIELDS as _LINK_FIELDS

# B14: the client's link notice in the heartbeat (rides on B3's PRIVYHUB_LINK_REPORT=1). Absent = today: nothing imported.
_link_notice = None
if (os.environ.get("PRIVYHUB_LINK_REPORT") or "").strip() == "1":
    import link_notice as _link_notice

# B10: the client's keyframe request and the heartbeat's loss-guard counters, only with PRIVYHUB_LOSS_GUARD set.
_keyframe_request = None
_LOSS_GUARD_FIELDS = None
if (os.environ.get("PRIVYHUB_LOSS_GUARD") or "").strip():
    import keyframe_request as _keyframe_request
    from games.native_stream_heartbeat import LOSS_GUARD_FIELDS as _LOSS_GUARD_FIELDS

# B318: a returning client's fresh picture, only with PRIVYHUB_RETURN_KEYFRAME set. Absent = today: nothing imported.
_return_keyframe = None
if (os.environ.get("PRIVYHUB_RETURN_KEYFRAME") or "").strip():
    import return_keyframe as _return_keyframe

# B324: the pause that stuck, only with PRIVYHUB_CLIENT_PAUSE_EXIT set. Absent = today: nothing imported.
_client_pause_exit = None
if (os.environ.get("PRIVYHUB_CLIENT_PAUSE_EXIT") or "").strip():
    import client_pause_exit as _client_pause_exit

# B2: the fast input hold, only with PRIVYHUB_INPUT_HOLD set. Absent = today: nothing imported.
_input_hold = None
if (os.environ.get("PRIVYHUB_INPUT_HOLD") or "").strip():
    import input_hold as _input_hold

# B4: rewind on the hold's release, only with PRIVYHUB_INPUT_HOLD and PRIVYHUB_INPUT_HOLD_REWIND set. Absent = B2.
_hold_rewind = None
if _input_hold is not None and (os.environ.get("PRIVYHUB_INPUT_HOLD_REWIND") or "").strip():
    import hold_rewind as _hold_rewind

# B6: the hold's trigger, cap rule and resume from BENCH-R1's data, only with PRIVYHUB_INPUT_HOLD_B6 set. Absent = B2/B4.
_hold_tuning = None
if _input_hold is not None and (os.environ.get("PRIVYHUB_INPUT_HOLD_B6") or "").strip():
    import hold_tuning as _hold_tuning

# B7: the client's stall signal (a picture-only drop pauses the game), only with PRIVYHUB_STALL_SIGNAL set. Absent = today.
_stall_signal = None
if (os.environ.get("PRIVYHUB_STALL_SIGNAL") or "").strip():
    import stall_signal as _stall_signal

# B8: the hold / stall ownership at the link's return, only with PRIVYHUB_INPUT_HOLD_B8 set. Absent = B7.
_hold_ownership = None
if _input_hold is not None and (os.environ.get("PRIVYHUB_INPUT_HOLD_B8") or "").strip():
    import hold_ownership as _hold_ownership

# B12: the stall's resume inside the one owner, only with PRIVYHUB_STALL_RESUME set (and the stall signal). Absent = today.
_stall_owner = None
if (os.environ.get("PRIVYHUB_STALL_RESUME") or "").strip() and _stall_signal is not None:
    import stall_owner as _stall_owner

# B332: who owns the game, Play on TV and Move, only with PRIVYHUB_CAST=1. Absent = today: nothing imported or called.
_cast = None
if (os.environ.get("PRIVYHUB_CAST") or "").strip() == "1":
    import cast as _cast
# B346: switch between any devices and owner-only calls, only with PRIVYHUB_SWITCH=1 read under PRIVYHUB_CAST=1.
# Absent = today: nothing imported or called.
_switch = None
if _cast is not None and (os.environ.get("PRIVYHUB_SWITCH") or "").strip() == "1":
    import switch as _switch
# B424 (queue DK): a game's Move to the Switch here way, used only with SWITCH_SAVE_ASIDE, _ONE_CALL and _WARM all on
# (`move_fast.on`). Absent any of them: nothing in it is called.
_move_fast = None
if _switch is not None:
    import move_fast as _move_fast
# B425 (queue DK): a default device name shown by its class word in the answers, only with PRIVYHUB_CLASS_NAMES=1 (and
# CAST). Absent = today: nothing imported, nothing rewritten.
_class_names = None
if _cast is not None and (os.environ.get("PRIVYHUB_CLASS_NAMES") or "").strip() == "1":
    import class_names as _class_names

# B394 (queue DF): a movie moves between devices like a game, only with PRIVYHUB_MOVIE_MOVE=1 (and CAST). Absent = today.
_movie_move = None
if _cast is not None and (os.environ.get("PRIVYHUB_MOVIE_MOVE") or "").strip() == "1":
    import movie_move as _movie_move

# B393 (queue DF): the hub's missing rows (start_steps, move_left), only with PRIVYHUB_ROWS_MORE=1. Absent = today.
_rows_more = None
if (os.environ.get("PRIVYHUB_ROWS_MORE") or "").strip() == "1":
    import rows_more as _rows_more

# LAN-R2: PRIVYHUB_LAN_LOSS_RULE=bidir -- the ladder's rule steps down when the link is bad in both directions (its
# own uplink silences). The ladder's module global is set here, so adaptive_bitrate_live is untouched. Absent = today.
_lan_bidir = None
if (os.environ.get("PRIVYHUB_LAN_LOSS_RULE") or "").strip() == "bidir":
    import lan_loss_rule as _lan_bidir
    adaptive_bitrate_live.LAN_LOSS_RULE = _lan_bidir.from_environ(os.environ)

# B1: the impairment shim's uplink blackout, only with PRIVYHUB_IMPAIRMENT set
# (a gate only for `blackout-<D>s@both`). Absent = today: nothing imported.
_impairment_uplink = None
if (os.environ.get("PRIVYHUB_IMPAIRMENT") or "").strip():
    import impairment as _impairment

    _impairment_uplink = _impairment.uplink_gate_from_environ(os.environ)


# B49: the PS2 system and launch kind, only with PRIVYHUB_PS2=1. Absent = today: nothing imported, SYSTEMS unchanged.
_ps2_session = None
if (os.environ.get("PRIVYHUB_PS2") or "").strip() == "1":
    import ps2_session as _ps2_session

# B59: the N64 system listed in place (RetroArch + an N64 core), only with PRIVYHUB_N64=1. Absent = today: nothing
# imported, SYSTEMS unchanged.
_n64_session = None
if (os.environ.get("PRIVYHUB_N64") or "").strip() == "1":
    import n64_session as _n64_session

# B69: the GameCube system listed in place (Dolphin), only with PRIVYHUB_GAMECUBE=1. Absent = today: nothing imported,
# SYSTEMS unchanged.
_gc_session = None
if (os.environ.get("PRIVYHUB_GAMECUBE") or "").strip() == "1":
    import gamecube_session as _gc_session

# B108: the board game listed as one entry of its own system (Godot), only with PRIVYHUB_PARTY=1. Absent = today:
# nothing imported, SYSTEMS unchanged.
_party_session = None
if (os.environ.get("PRIVYHUB_PARTY") or "").strip() == "1":
    import party_session as _party_session

# B110: the party mini game (an emulator title played from inside the board), only with PRIVYHUB_PARTY=1 and
# PRIVYHUB_H7=1 (the board as the session and the end-screen watcher); either absent = today: no route.
_party_minigame = None
if _party_session is not None and (os.environ.get("PRIVYHUB_H7") or "").strip() == "1":
    import party_minigame as _party_minigame

# B71: "Change disc" (a multi-disc PS1 session's action; PRIVYHUB_DISC_SWAP=0 = today's unknown action)
import disc_swap as _disc_swap  # noqa: E402
# B85: the cheat list cleaned for the TV (PRIVYHUB_CHEAT_CLEAN=0 = today's raw list; read per request)
import cheat_clean as _cheat_clean  # noqa: E402

# B99: H7's live read (GET h7-read: who is ahead in the running game, by a kept rule), only with PRIVYHUB_H7=1.
# Absent / 0 = today: nothing imported, the action unknown, no rules folder looked at.
_h7_live = None
_h7_contest = None
_h7_minigame = None
if (os.environ.get("PRIVYHUB_H7") or "").strip() == "1":
    import h7_live_read as _h7_live
    import h7_contest as _h7_contest          # B101: the timed contest (the same flag)
    import h7_minigame as _h7_minigame        # B103: the mini game's start and result (the same flag)

# B56: an import's marks on the list (NEW for 7 days, a hidden .iso, "(OpenBIOS)"), only with PRIVYHUB_IMPORT=1.
# Absent = today: nothing imported.
_import_marks = None
if (os.environ.get("PRIVYHUB_IMPORT") or "").strip() == "1":
    import import_marks as _import_marks


class GamesPlugin:
    """Trusted-local, catalog-only Games plugin for PrivyHub."""

    PLUGIN_ID = "games"
    PAGE_SIZE = 80
    CACHE_SECONDS = 5.0
    MAX_GAMES = 10_000

    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    GAMES_ROOT = PROJECT_ROOT / "games"
    LIBRARY_STATE_PATH = (
        PROJECT_ROOT
        / "data"
        / "games"
        / "library_state.json"
    )
    SAVE_STATE_INDEX_PATH = (
        PROJECT_ROOT
        / "data"
        / "games"
        / "retroarch"
        / "privyhub_state_slots.json"
    )

    SYSTEMS = {
        "nes": {
            "name": "NES",
            "folder": "nes",
            "extensions": {".nes"},
        },
        "snes": {
            "name": "SNES",
            "folder": "snes",
            "extensions": {".sfc", ".smc"},
        },
        "genesis": {
            "name": "Genesis",
            "folder": "genesis",
            "extensions": {".md", ".gen", ".bin"},
        },
        "ps1": {
            "name": "PlayStation",
            "folder": "ps1",
            "extensions": {".chd", ".cue", ".m3u", ".iso"},
        },
    }

    @classmethod
    def listed_systems(cls) -> dict[str, dict[str, Any]]:
        """B82: the systems the list shows -- the class's four, plus the in-place systems their flags imported (B49 PS2,
        B59 N64, B69 GameCube; instance only). Shared by __init__ and the tools' scan (scan_privyhub_games), so the
        scan's systems are always the list's. Absent (no flag): the class dict itself."""
        systems = cls.SYSTEMS
        # B49: the PS2 system listed from the drive's games folder
        if _ps2_session is not None:
            systems = {**systems, _ps2_session.SYSTEM_ID: {
                "name": _ps2_session.SYSTEM_NAME, "folder": None, "extensions": set()}}
        # B59: the N64 system listed from the drive's N64 folder
        if _n64_session is not None:
            systems = {**systems, _n64_session.SYSTEM_ID: {
                "name": _n64_session.SYSTEM_NAME, "folder": None, "extensions": set()}}
        # B69: the GameCube system listed from the drive's GameCube folder
        if _gc_session is not None:
            systems = {**systems, _gc_session.SYSTEM_ID: {
                "name": _gc_session.SYSTEM_NAME, "folder": None, "extensions": set()}}
        # B108: the board game's own system (one entry; its paths in a config file off the repo)
        if _party_session is not None:
            systems = {**systems, _party_session.SYSTEM_ID: {
                "name": _party_session.SYSTEM_NAME, "folder": None, "extensions": set()}}
        return systems

    @classmethod
    def folder_available(cls, project_root: Path, system_id: str) -> bool:
        """B82: the folder _scan reads for `system_id` is named and is a directory (read-only: no mkdir, no write)."""
        root = Path(project_root)
        if _ps2_session is not None and system_id == _ps2_session.SYSTEM_ID:
            folder = _ps2_session.read_paths(root)["games_dir"]
        elif _n64_session is not None and system_id == _n64_session.SYSTEM_ID:
            folder = _n64_session.read_dir(root)
        elif _gc_session is not None and system_id == _gc_session.SYSTEM_ID:
            folder = _gc_session.read_dir(root)
        elif _party_session is not None and system_id == _party_session.SYSTEM_ID:
            return True           # B108: always listed; a launch without its config is refused plainly
        else:
            config = cls.SYSTEMS.get(system_id)
            folder = root / "games" / str(config["folder"]) if config else None
        try:
            return folder is not None and Path(folder).is_dir()
        except OSError:
            return False

    def __init__(self) -> None:
        # B49 / B59 / B69: the in-place systems (instance only; absent = the class dict, today) -- B82's shared builder
        systems = type(self).listed_systems()
        if systems is not type(self).SYSTEMS:
            self.SYSTEMS = systems
        self._lock = threading.RLock()
        self._cached_at = 0.0
        self._cached_games: list[dict[str, Any]] = []
        self._emulator = EmulatorManager(
            self.PROJECT_ROOT
        )
        self._native_stream = NativeStreamManager(
            self.PROJECT_ROOT
        )
        self._emulator.set_hotkey_sender(
            self._native_stream.retroarch_hotkey
        )

        # D-BASE-R3 link-drop self-recovery. Every callback goes through an
        # existing validated path: EmulatorManager.pause()/resume() (never a
        # raw PAUSE_TOGGLE), the C3.L1 encoder-only restart primitive, and
        # the SAVE_STATE_SLOT 0 + copy mechanism with a non-slot destination.
        self._recovery = LinkDropRecovery(
            self.PROJECT_ROOT,
            pause_game=self._emulator.pause,
            resume_game=self._emulator.resume,
            save_recovery_state=self._emulator.save_recovery_state,
            # C3-F1: level-preserving at any ladder level (the continuity
            # diagnostic itself refuses off 7000; this calls it at 7000).
            restart_encoder=self._recovery_restart_encoder,
            full_start_encoder=self._recovery_full_start_encoder,
            stream_active=self._recovery_stream_active,
            end_session=self._recovery_end_session,
            client_packet_age_ms=(
                self._native_stream
                ._session_io
                .controller
                .last_client_packet_age_ms
            ),
            recovery_save_detail=(
                self._emulator.recovery_state_detail
            ),
        )

        # E3-R1: PRIVYHUB_RECOVERY_TRIGGER=v2 -> the host's controller-silence trigger needs 5 s of silence, seen on
        # two checks 250 ms apart (uplink stalls of 1-3 s with the client still playing paused the game). The
        # client-posted desync and everything after the pause are unchanged. Absent = DESYNC_MS, first check.
        trigger_v2 = os.environ.get("PRIVYHUB_RECOVERY_TRIGGER") == "v2"
        self._native_stream._session_io.controller.set_client_silence_callback(
            self._recovery.note_client_silence,
            5_000 if trigger_v2 else DESYNC_MS,
            confirm_ms=250 if trigger_v2 else 0,
        )
        # E3-R2: with v2, a controller_silence pause also resumes by itself when the packets return and the client's
        # output is fresh (link_drop_recovery), and the silence-gap log runs (also alone: PRIVYHUB_RECOVERY_GAP_LOG=1;
        # logs/games/native_stream_ctrl_gaps.log, beside the recovery log). Absent = neither.
        self._recovery.enable_controller_exit(trigger_v2)
        # B332: the casts' broker, its rows in the recovery log (absent: none)
        self._cast_broker = _cast.CastBroker(self._recovery._log) if _cast is not None else None
        # B346: the switch beside the broker (absent: none)
        self._switch = (_switch.Switch(self._cast_broker, self._recovery._log)
                        if _switch is not None and self._cast_broker is not None else None)
        # B425: the names shown by class (absent: none)
        self._class_names = (_class_names.Names(_class_names.pair_order_from(
            Path.home() / ".config" / "privyhub" / "paired_devices.json"))
            if _class_names is not None and self._cast_broker is not None else None)
        # B394: the movies' own broker beside the game's (absent: none)
        self._movie_moves = (_movie_move.MovieMoves(self._cast_broker, self._recovery._log)
                             if _movie_move is not None and self._cast_broker is not None else None)
        # B393: a move given back says who is left holding the game (absent: the broker untouched)
        if _rows_more is not None and self._cast_broker is not None:
            _rows_more.install_broker_rows(self._cast_broker, self._recovery._log, self._rows_more_stream_running)
        # B20: the umbrella's read-back, beside each module's own config row
        # B21: the import-time apply's result (no second apply here); `reapply` [] = nothing new since
        if _link_recovery is not None:
            self._recovery._log("link_recovery_config", **_link_recovery.config_row(os.environ))
        # B22: the fast restart (its config row beside the others)
        if _restart_fast is not None:
            self._restart_fast = _restart_fast.RestartFast(self._recovery._log)
            self._recovery._log("restart_fast_config", **self._restart_fast.config())
        # B24: the unlocked worker in place of the adopted one (its config row beside G-A5's)
        if _restart_fast_unlock is not None:
            self._restart_fast = _restart_fast_unlock.RestartFastUnlock(self._recovery._log)
            self._recovery._log("restart_fast_unlock_config", **self._restart_fast.config())
        # B2: the fast input hold -- a second, faster trigger inside the same recovery state machine
        if _input_hold is not None:
            _input_hold.wire(self._recovery, self._native_stream._session_io.controller,
                             lambda: bool(getattr(self._emulator, "_paused", False)), os.environ)
        # B4: the rewind inside the hold's own release (one owner: the recovery)
        if _hold_rewind is not None:
            _hold_rewind.wire(self._recovery, self._native_stream._session_io.controller, self._emulator,
                              os.environ, self.PROJECT_ROOT)
        # B18: the session's end reads the stream sender's packet count (B9's state path only)
        if getattr(self._recovery, "_session_end", None) is not None:
            self._recovery._session_end.packets = lambda: self._native_stream._session_io._linux_packets_sent
        # B6: after B2's and B4's wires (H, the cap rule, the resume, B4's cap default)
        if _hold_tuning is not None:
            _hold_tuning.wire(self._recovery, self._native_stream._session_io.controller, os.environ)
        # B7: after the hold's wires (it uses B4's rewinder when present)
        if _stall_signal is not None:
            _stall_signal.wire(self._recovery, self._native_stream._session_io.controller, os.environ)
        # B8: after B6's and B7's wires (it needs both)
        if _hold_ownership is not None:
            _hold_ownership.wire(self._recovery, self._native_stream._session_io.controller, os.environ)
        # B12: after B7's (and B8's) wires
        if _stall_owner is not None:
            _stall_owner.wire(self._recovery, self._native_stream._session_io.controller, os.environ)
        # B23: after every threshold's own wire (B2 / B6 / B7 / B8 / B12): the per-path-class sets
        if _link_recovery_wan is not None:
            self._link_recovery_wan = _link_recovery_wan.wire(
                self._recovery, self._native_stream._session_io.controller, os.environ,
                config_row=(lambda: _link_recovery.config_row(os.environ)) if _link_recovery is not None else None)
        # B14: the link notice's transitions, one per plugin (the recovery log)
        if _link_notice is not None:
            self._link_notice_log = _link_notice.NoticeLog()
        # B10: the client's keyframe request on the controller socket (today's encoder control forces nothing)
        if _keyframe_request is not None:
            _keyframe_request.wire(self._recovery, self._native_stream._session_io.controller, os.environ)
        # B318: after B10's wire (a request it reads is passed on to B10's parser)
        if _return_keyframe is not None:
            _return_keyframe.wire(self._recovery, self._native_stream._session_io.controller, os.environ)
        # B324: the client-reported pause's own exit and the stale report's hold
        if _client_pause_exit is not None:
            _client_pause_exit.wire(self._recovery, os.environ)
        # LAN-R2: the controller bridge feeds the rule's uplink term
        if _lan_bidir is not None:
            self._native_stream._session_io.controller.set_uplink_silences(_lan_bidir.UPLINK)
        if trigger_v2 or os.environ.get("PRIVYHUB_RECOVERY_GAP_LOG") == "1":
            self._native_stream._session_io.controller.set_gap_log(
                self.PROJECT_ROOT / "logs" / "games" / "native_stream_ctrl_gaps.log"
            )

        # The client target of the live native-stream session, remembered so
        # a recovery can bring the encoder up again without the client.
        self._recovery_start_args: dict[str, Any] = {}

        # C3-L4-L1: with PRIVYHUB_ADAPTIVE_BITRATE_MODE=live the controller
        # acts through the same actuator the loopback
        # c3-validated-bitrate-transition route calls, under the stream
        # manager's lock -- the lock recovery's restart and full start take --
        # and only while recovery reads PLAYING. Any other mode: nothing bound.
        self._adaptive_bitrate = adaptive_bitrate_controller(
            self.PROJECT_ROOT
        )
        if adaptive_bitrate_live.is_live(self._adaptive_bitrate):
            self._adaptive_bitrate.bind(
                # C5-M5: the sized entry point; between two 720p levels it
                # is diagnostic_c3_validated_bitrate_transition, unchanged.
                actuator=(
                    self._native_stream
                    .adaptive_level_transition
                ),
                context=self._adaptive_bitrate_context,
                serial_lock=self._native_stream._lock,
                recovery_state=self._recovery.current_state,
            )
        # B28: the four WAN lines per session's path class (after the live controller exists)
        if _remote_umbrella is not None:
            self._remote_umbrella = _remote_umbrella.wire(self._recovery, os.environ, controller=self._adaptive_bitrate)

        self._metadata_reconcile_thread = threading.Thread(
            target=run_startup_metadata_reconcile,
            kwargs={
                "project_root": self.PROJECT_ROOT,
                "invalidate_cache": self._invalidate_scan_cache,
            },
            name="PrivyHubGameMetadataReconcile",
            daemon=True,
        )
        self._metadata_reconcile_thread.start()

    def _adaptive_bitrate_context(self) -> dict[str, Any]:
        """C3-L4-L1: the guard inputs the stream status does not carry."""
        game = self._emulator.status()
        return {
            "game_active": bool(game.get("active", False)),
            "game_paused": bool(game.get("paused", False)),
            "recovery_state": self._recovery.current_state(),
        }

    def _adaptive_bitrate_session_ended(self) -> None:
        if adaptive_bitrate_live.is_live(self._adaptive_bitrate):
            self._adaptive_bitrate.session_ended()

    def _recovery_restart_encoder(self) -> dict[str, Any]:
        """C3-F1's level-preserving restart; the live controller blacks out after it."""
        try:
            return self._native_stream.recovery_restart_encoder()
        finally:
            if adaptive_bitrate_live.is_live(self._adaptive_bitrate):
                self._adaptive_bitrate.note_recovery_restart("recovery_restart")

    def _recovery_stream_active(self) -> bool:
        """Does the session still have a live encoder?"""
        try:
            return bool(
                self._native_stream.status().get(
                    "active",
                    False,
                )
            )
        except Exception:
            return False

    def _recovery_full_start_encoder(self) -> dict[str, Any]:
        """Bring the encoder up the way `native-stream-start` does.

        D-BASE-R3a fix 1. The C3.L1 cycle can only replace a *running*
        encoder; once it has failed, the session has none and every further
        cycle raises. This is the same `NativeStreamManager.start()` the
        `native-stream-start` action calls, with the client target and port
        remembered from that action and the managed RetroArch process as it
        stands now. It deliberately does **not** go through the action
        itself: the action pauses the game, and during a recovery the game
        is already paused and must stay exactly as it is.
        """
        args = self._recovery_start_args

        if not isinstance(args, dict) or not args.get("client_ip"):
            raise RuntimeError(
                "no remembered native-stream client for a full start"
            )

        game_status = self._emulator.status()

        if not game_status.get("active", False):
            raise RuntimeError(
                "game session is not active"
            )

        try:
            return self._native_stream.start(
                client_ip=str(args["client_ip"]),
                port=int(
                    args.get(
                        "port",
                        NativeStreamManager.DEFAULT_PORT,
                    )
                ),
                managed_process_id=game_status.get("pid"),
            )
        finally:
            # C3-L4-L1: a full start is a new SSRC at 7000 (C1).
            if adaptive_bitrate_live.is_live(self._adaptive_bitrate):
                self._adaptive_bitrate.note_recovery_restart("recovery_full_start")

    def _recovery_end_session(self) -> dict[str, Any]:
        """Graceful end at END_MS. The recovery save is already on disk."""
        self._adaptive_bitrate_session_ended()
        payload = self._emulator.stop()

        try:
            payload["native_stream"] = (
                self._native_stream.end_game_session()
            )
        except Exception as exc:
            payload["native_stream_warning"] = str(exc)

        return payload

    # ------------------------------------------------------------------
    # D-BASE-R3c2: the recovery flow under the user's decisions of
    # 2026-09-22 — a recovery state never loads into a live core, and
    # (option A) it loads into a fresh core while it is RUNNING, because a
    # mid-FMV save loaded paused loops (D-BASE-R3c). The paused handoff a
    # normal launch leaves is restored before the stream starts.
    # ------------------------------------------------------------------
    RECOVERY_LOAD_SETTLE_S = 1.0

    def _live_session(self) -> dict[str, Any] | None:
        status = self._emulator.status()
        if not status.get("active", False):
            return None
        game = status.get("game") or {}
        return {
            "game_id": game.get("id"),
            "title": game.get("title") or status.get("title"),
            "paused": bool(status.get("paused", False)),
        }

    def _tile_session_fields(self, game_id: str) -> dict[str, Any]:
        detail = self._emulator.recovery_state_detail()
        return {
            "live_session": self._live_session(),
            "recovery_available": bool(
                game_id
                and detail.get("exists")
                and detail.get("game_id") == game_id
            ),
            "recovery_saved_at": detail.get("saved_at"),
        }

    def _set_discs(self, game_id: str) -> int:
        """B74: the disc count of a PS1 `.m3u` set in the library (0 for every other game, or when unreadable)."""
        try:
            return self._game_discs(self._find_game_by_id(game_id)) if game_id else 0
        except Exception:
            return 0

    def _game_discs(self, game: Any) -> int:
        """B74: as `_set_discs`, for a game record already found."""
        try:
            rel = str(game.get("relative_path", "")).strip()
            if not rel:
                return 0
            sess = _disc_swap.session_for(self._emulator._project_path(rel), str(game.get("system", "")))
            return int(sess["discs"]) if sess else 0
        except Exception:
            return 0

    def _end_live_session(self) -> None:
        """The normal stop path: recovery ended, SAVE_FILES, encoder down."""
        if self._emulator.status().get("active", False):
            self.handle_post("stop", "")

    def _recovery_game_id(self) -> str:
        detail = self._emulator.recovery_state_detail()
        if not detail.get("exists"):
            raise RuntimeError("No recovery save exists")
        game_id = str(detail.get("game_id") or "").strip()
        if not game_id:
            raise RuntimeError("The recovery save names no game")
        return game_id

    def _launch_for_recovery(
        self,
        game_id: str,
        client_ip: str,
    ) -> dict[str, Any]:
        launched = self.handle_post_request(
            "launch",
            urlencode({"id": game_id}),
            client_ip,
        )
        if not launched.get("active", False):
            raise RuntimeError(
                "The recovery launch did not start a game session"
            )
        return launched

    def _recovery_resume_fresh(self, client_ip: str) -> dict[str, Any]:
        game_id = self._recovery_game_id()

        # Never into a live core: whatever is running ends first.
        self._end_live_session()

        self._launch_for_recovery(game_id, client_ip)

        try:
            self._emulator.resume()
            time.sleep(self.RECOVERY_LOAD_SETTLE_S)
            loaded = self._emulator.load_recovery_state_running()
            paused = self._emulator.pause()
        except Exception as exc:
            # Keep the recovery save; leave no half-loaded session behind,
            # so the launcher offers the prompt again.
            try:
                self._end_live_session()
            except Exception:
                pass
            raise RuntimeError(
                f"Recovery resume failed; the recovery save is kept: {exc}"
            ) from exc

        discarded = self._emulator.discard_recovery_state()

        return {
            "ok": True,
            "plugin": self.PLUGIN_ID,
            **paused,
            "action": "recovery_resume_fresh",
            "recovery_load": {
                key: loaded.get(key)
                for key in (
                    "retroarch_response",
                    "retroarch_loading_line",
                    "source_sha256",
                )
            },
            "recovery_discarded": bool(discarded.get("removed")),
            "native_stream": self._native_stream.status(),
        }

    def _recovery_copy_and_launch(
        self,
        slot: int,
        replace: bool,
        client_ip: str,
    ) -> dict[str, Any]:
        game_id = self._recovery_game_id()
        live = self._live_session()

        # The slot bookkeeping is keyed on the live session's identity, so
        # the copy runs inside a plain session of the recovery's title.
        if not live or live.get("game_id") != game_id:
            self._end_live_session()
            self._launch_for_recovery(game_id, client_ip)

        payload = self._emulator.copy_recovery_state_to_slot(
            slot,
            replace=replace,
        )
        discarded = self._emulator.discard_recovery_state()
        payload["recovery_discarded"] = bool(discarded.get("removed"))
        payload["native_stream"] = self._native_stream.status()
        return {
            "ok": True,
            "plugin": self.PLUGIN_ID,
            **payload,
        }

    @staticmethod
    def _diagnostic_heartbeat_interval_ms() -> int:
        """D-BASE-P8: PRIVYHUB_HEARTBEAT_MS, clamped to 1,000-10,000."""
        raw = os.environ.get("PRIVYHUB_HEARTBEAT_MS", "").strip()
        try:
            value = int(raw) if raw else 2000
        except ValueError:
            value = 2000
        return max(1000, min(10000, value))

    def _invalidate_scan_cache(self) -> None:
        with self._lock:
            self._cached_at = 0.0
            self._cached_games = []

    @staticmethod
    def _clean_name(path: Path) -> str:
        name = path.stem.replace("_", " ").strip()
        if not name:
            return path.name

        cleaned = " ".join(name.split())
        letters = [char for char in cleaned if char.isalpha()]

        if letters and (
            all(char.islower() for char in letters)
            or all(char.isupper() for char in letters)
        ):
            cleaned = cleaned.title()

        return cleaned

    @staticmethod
    def _stable_id(system: str, relative_path: str) -> str:
        normalized = relative_path.replace("\\", "/").casefold()
        digest = hashlib.sha1(
            f"{system}:{normalized}".encode("utf-8")
        ).hexdigest()[:16]
        return f"game_{system}_{digest}"

    @staticmethod
    def _first(
        query: dict[str, list[str]],
        key: str,
        default: str = "",
    ) -> str:
        values = query.get(key)
        return values[0] if values else default

    @staticmethod
    def _parse_int(value: str, default: int) -> int:
        try:
            return int(value)
        except (TypeError, ValueError):
            return default

    @staticmethod
    def _lazy_category(
        node_id: str,
        name: str,
        lazy_path: str,
    ) -> dict[str, Any]:
        return {
            "id": node_id,
            "name": name,
            "node_type": "category",
            "children": [],
            "lazy_path": lazy_path,
        }

    @staticmethod
    def _safe_relative(
        file_path: Path,
        root: Path,
    ) -> str | None:
        try:
            resolved = file_path.resolve()
            relative = resolved.relative_to(root.resolve())
        except (OSError, ValueError):
            return None

        return relative.as_posix()

    @staticmethod
    def _m3u_references(
        playlist: Path,
        system_root: Path,
    ) -> set[Path]:
        references: set[Path] = set()

        try:
            text = playlist.read_text(
                encoding="utf-8",
                errors="replace",
            )
        except OSError:
            return references

        for raw in text.splitlines():
            line = raw.strip()

            if not line or line.startswith("#"):
                continue

            candidate = (playlist.parent / line).resolve()

            try:
                candidate.relative_to(system_root.resolve())
            except (OSError, ValueError):
                continue

            if candidate.is_file():
                references.add(candidate)

        return references

    # PrivyHub Phase A6: companion-owned library state.
    @staticmethod
    def _nonnegative_int(
        value: Any,
        default: int = 0,
    ) -> int:
        try:
            return max(
                0,
                int(value),
            )
        except (
            TypeError,
            ValueError,
        ):
            return default

    @staticmethod
    def _game_state_key(
        game: dict[str, Any],
    ) -> str:
        return (
            str(
                game.get(
                    "system",
                    "",
                )
            ).casefold()
            + "::"
            + str(
                game.get(
                    "relative_path",
                    "",
                )
            ).casefold()
        )

    @staticmethod
    def _empty_library_state() -> dict[str, Any]:
        return {
            "schema": 1,
            "games": {},
        }

    def _read_library_state(
        self,
    ) -> dict[str, Any]:
        path = self.LIBRARY_STATE_PATH

        if not path.is_file():
            return self._empty_library_state()

        try:
            payload = json.loads(
                path.read_text(
                    encoding="utf-8-sig"
                )
            )
        except (
            OSError,
            json.JSONDecodeError,
        ):
            return self._empty_library_state()

        if not isinstance(
            payload,
            dict,
        ):
            return self._empty_library_state()

        games = payload.get(
            "games",
            {},
        )

        if not isinstance(
            games,
            dict,
        ):
            games = {}

        return {
            "schema": 1,
            "games": games,
        }

    def _write_library_state(
        self,
        payload: dict[str, Any],
    ) -> None:
        path = self.LIBRARY_STATE_PATH

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        temporary = path.with_name(
            path.name
            + ".tmp"
        )

        try:
            temporary.write_text(
                json.dumps(
                    payload,
                    indent=2,
                    sort_keys=True,
                )
                + "\n",
                encoding="utf-8",
            )

            temporary.replace(
                path
            )

        except OSError as exc:
            try:
                temporary.unlink(
                    missing_ok=True
                )
            except OSError:
                pass

            raise RuntimeError(
                "Unable to update game library state: "
                f"{exc}"
            ) from exc

    def _read_save_state_index(
        self,
    ) -> dict[str, Any]:
        path = self.SAVE_STATE_INDEX_PATH

        if not path.is_file():
            return {
                "schema": 1,
                "games": {},
            }

        try:
            payload = json.loads(
                path.read_text(
                    encoding="utf-8-sig"
                )
            )
        except (
            OSError,
            json.JSONDecodeError,
        ):
            return {
                "schema": 1,
                "games": {},
            }

        if not isinstance(
            payload,
            dict,
        ):
            return {
                "schema": 1,
                "games": {},
            }

        games = payload.get(
            "games",
            {},
        )

        if not isinstance(
            games,
            dict,
        ):
            games = {}

        return {
            "schema": 1,
            "games": games,
        }

    def _continue_state_timestamp(
        self,
        game: dict[str, Any],
        state_games: dict[str, Any],
    ) -> int:
        entry = state_games.get(
            self._game_state_key(
                game
            )
        )

        if not isinstance(
            entry,
            dict,
        ):
            return 0

        slots = entry.get(
            "slots",
            {},
        )

        if not isinstance(
            slots,
            dict,
        ):
            return 0

        latest = 0

        for raw_slot in slots.values():
            if not isinstance(
                raw_slot,
                dict,
            ):
                continue

            size_bytes = self._nonnegative_int(
                raw_slot.get(
                    "size_bytes",
                    0,
                )
            )

            state_file = str(
                raw_slot.get(
                    "state_file",
                    "",
                )
            ).strip()

            if (
                size_bytes <= 0
                or not state_file
            ):
                continue

            candidate = (
                self.PROJECT_ROOT
                / state_file
            ).resolve()

            try:
                candidate.relative_to(
                    self.PROJECT_ROOT.resolve()
                )
            except ValueError:
                continue

            try:
                if (
                    not candidate.is_file()
                    or candidate.stat().st_size <= 0
                ):
                    continue
            except OSError:
                continue

            latest = max(
                latest,
                self._nonnegative_int(
                    raw_slot.get(
                        "modified_unix_ms",
                        0,
                    )
                ),
            )

        return latest

    # PrivyHub Phase A6.2: search and explicit player metadata.
    # PrivyHub Phase A6 box art: local-first stable artwork cache.
    @staticmethod
    def _box_art_extensions(
    ) -> tuple[str, ...]:
        return (
            ".png",
            ".jpg",
            ".jpeg",
            ".webp",
        )

    def _box_art_cache_root(
        self,
    ) -> Path:
        return (
            self.PROJECT_ROOT
            / "media"
            / "games"
            / "box_art"
        )

    def _box_art_manual_relative_path(
        self,
        game: dict[str, Any],
    ) -> str:
        return (
            Path("media")
            / "games"
            / "box_art"
            / (
                str(
                    game.get(
                        "id",
                        "game",
                    )
                )
                + ".png"
            )
        ).as_posix()

    def _box_art_sidecar_hint(
        self,
        game: dict[str, Any],
    ) -> str:
        relative = Path(
            str(
                game.get(
                    "relative_path",
                    "",
                )
            )
        )

        if not relative.name:
            return ""

        return relative.with_name(
            relative.stem
            + ".cover.png"
        ).as_posix()

    def _resolve_box_art(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        game_id = str(
            game.get(
                "id",
                "",
            )
        ).strip()

        result = {
            "box_art_available": False,
            "artwork_path": "",
            "box_art_source": "",
            "box_art_manual_path": (
                self._box_art_manual_relative_path(
                    game
                )
            ),
            "box_art_sidecar_hint": (
                self._box_art_sidecar_hint(
                    game
                )
            ),
        }

        if (
            not game_id
            or not all(
                character.isalnum()
                or character in {"_", "-"}
                for character in game_id
            )
        ):
            return result

        cache_root = (
            self._box_art_cache_root()
        )

        extensions = (
            self._box_art_extensions()
        )

        for extension in extensions:
            candidate = (
                cache_root
                / (
                    game_id
                    + extension
                )
            )

            try:
                if (
                    candidate.is_file()
                    and candidate.stat().st_size > 0
                ):
                    return {
                        **result,
                        "box_art_available": True,
                        "artwork_path": (
                            "/games/box_art/"
                            + candidate.name
                        ),
                        "box_art_source": (
                            "stable_cache"
                        ),
                    }
            except OSError:
                continue

        raw_relative = str(
            game.get(
                "relative_path",
                "",
            )
        ).strip()

        if not raw_relative:
            return result

        game_path = (
            self.PROJECT_ROOT
            / raw_relative
        ).resolve()

        try:
            game_path.relative_to(
                self.GAMES_ROOT.resolve()
            )
        except (
            OSError,
            ValueError,
        ):
            return result

        sidecars: list[Path] = []

        for extension in extensions:
            sidecars.extend(
                [
                    game_path.with_name(
                        game_path.stem
                        + ".cover"
                        + extension
                    ),
                    game_path.with_name(
                        game_path.stem
                        + extension
                    ),
                ]
            )

        sidecar: Path | None = None

        for candidate in sidecars:
            try:
                if (
                    candidate.is_file()
                    and candidate.stat().st_size > 0
                ):
                    sidecar = candidate
                    break
            except OSError:
                continue

        if sidecar is None:
            return result

        extension = (
            sidecar.suffix.casefold()
        )

        if extension not in extensions:
            return result

        destination = (
            cache_root
            / (
                game_id
                + extension
            )
        )

        temporary: Path | None = None

        try:
            cache_root.mkdir(
                parents=True,
                exist_ok=True,
            )

            source_stat = (
                sidecar.stat()
            )

            copy_needed = True

            try:
                destination_stat = (
                    destination.stat()
                )

                copy_needed = (
                    destination_stat.st_size
                    != source_stat.st_size
                    or destination_stat.st_mtime_ns
                    < source_stat.st_mtime_ns
                )

            except OSError:
                copy_needed = True

            if copy_needed:
                temporary = (
                    destination.with_name(
                        destination.name
                        + ".tmp"
                    )
                )

                __import__(
                    "shutil"
                ).copy2(
                    sidecar,
                    temporary,
                )

                temporary.replace(
                    destination
                )

            if (
                destination.is_file()
                and destination.stat().st_size > 0
            ):
                return {
                    **result,
                    "box_art_available": True,
                    "artwork_path": (
                        "/games/box_art/"
                        + destination.name
                    ),
                    "box_art_source": (
                        "sidecar_cache"
                    ),
                }

        except OSError:
            if temporary is not None:
                try:
                    temporary.unlink(
                        missing_ok=True
                    )
                except OSError:
                    pass

        return result

# PrivyHub Phase A6.4: enrich Patch 05 artwork records from metadata.json.
    def _read_game_metadata(
        self,
    ) -> dict[str, Any]:
        path = (
            self.PROJECT_ROOT
            / "data"
            / "games"
            / "metadata.json"
        )

        if not path.is_file():
            return {
                "schema_version": 1,
                "games": {},
            }

        try:
            payload = json.loads(
                path.read_text(
                    encoding="utf-8-sig"
                )
            )
        except (
            OSError,
            json.JSONDecodeError,
        ):
            return {
                "schema_version": 1,
                "games": {},
            }

        if not isinstance(
            payload,
            dict,
        ):
            return {
                "schema_version": 1,
                "games": {},
            }

        games = payload.get(
            "games",
            {},
        )

        if not isinstance(
            games,
            dict,
        ):
            games = {}

        return {
            "schema_version": (
                self._nonnegative_int(
                    payload.get(
                        "schema_version",
                        1,
                    ),
                    1,
                )
            ),
            "games": games,
        }
    def _decorate_game(
        self,
        game: dict[str, Any],
        library_games: dict[str, Any],
        state_games: dict[str, Any],
        metadata_games: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        game_id = str(
            game.get(
                "id",
                "",
            )
        )

        entry = library_games.get(
            game_id
        )

        if not isinstance(
            entry,
            dict,
        ):
            entry = {}

        if metadata_games is None:
            metadata_games = (
                self._read_game_metadata()[
                    "games"
                ]
            )

        metadata_entry = (
            metadata_games.get(
                game_id
            )
        )

        if not isinstance(
            metadata_entry,
            dict,
        ):
            metadata_entry = {}

        match = metadata_entry.get(
            "match",
            {},
        )

        if not isinstance(
            match,
            dict,
        ):
            match = {}

        metadata_available = (
            str(
                match.get(
                    "status",
                    "",
                )
            ).casefold()
            == "matched"
        )

        metadata = match.get(
            "metadata",
            {},
        )

        if not isinstance(
            metadata,
            dict,
        ):
            metadata = {}

        canonical_title = (
            str(
                match.get(
                    "canonical_title",
                    "",
                )
            ).strip()
            if metadata_available
            else ""
        )

        max_players = (
            self._nonnegative_int(
                metadata.get(
                    "max_players",
                    0,
                )
            )
            if metadata_available
            else 0
        )

        suggested_mode = (
            str(
                metadata.get(
                    "player_mode_suggested",
                    "",
                )
            ).strip().casefold()
            if metadata_available
            else ""
        )

        if suggested_mode not in {
            "single",
            "multi",
        }:
            suggested_mode = (
                "single"
                if max_players == 1
                else (
                    "multi"
                    if max_players > 1
                    else ""
                )
            )

        manual_mode = str(
            entry.get(
                "player_mode",
                "",
            )
        ).strip().casefold()

        if manual_mode not in {
            "single",
            "multi",
        }:
            manual_mode = ""

        player_mode = (
            manual_mode
            or suggested_mode
            or "unknown"
        )

        player_mode_source = (
            "manual"
            if manual_mode
            else (
                "metadata"
                if suggested_mode
                else "unknown"
            )
        )

        continue_timestamp = (
            self._continue_state_timestamp(
                game,
                state_games,
            )
        )

        box_art = (
            self._resolve_box_art(
                game
            )
        )

        return {
            **game,
            **box_art,
            "metadata_available": (
                metadata_available
            ),
            "metadata_provider": (
                str(
                    match.get(
                        "provider",
                        "",
                    )
                )
                if metadata_available
                else ""
            ),
            "metadata_match_method": (
                str(
                    match.get(
                        "method",
                        "",
                    )
                )
                if metadata_available
                else ""
            ),
            "canonical_title": (
                canonical_title
            ),
            "region": (
                str(
                    metadata.get(
                        "region",
                        "",
                    )
                ).strip()
                if metadata_available
                else ""
            ),
            "developer": (
                str(
                    metadata.get(
                        "developer",
                        "",
                    )
                ).strip()
                if metadata_available
                else ""
            ),
            "publisher": (
                str(
                    metadata.get(
                        "publisher",
                        "",
                    )
                ).strip()
                if metadata_available
                else ""
            ),
            "genre": (
                str(
                    metadata.get(
                        "genre",
                        "",
                    )
                ).strip()
                if metadata_available
                else ""
            ),
            "release_year": (
                self._nonnegative_int(
                    metadata.get(
                        "release_year",
                        0,
                    )
                )
                if metadata_available
                else 0
            ),
            "max_players": (
                max_players
            ),
            "player_mode_suggested": (
                suggested_mode
                or "unknown"
            ),
            "player_mode_source": (
                player_mode_source
            ),
            "favorite": bool(
                entry.get(
                    "favorite",
                    False,
                )
            ),
            "last_played_unix_ms": (
                self._nonnegative_int(
                    entry.get(
                        "last_played_unix_ms",
                        0,
                    )
                )
            ),
            "play_count": (
                self._nonnegative_int(
                    entry.get(
                        "play_count",
                        0,
                    )
                )
            ),
            "player_mode": (
                player_mode
            ),
            "continue_available": (
                continue_timestamp > 0
            ),
            "continue_modified_unix_ms": (
                continue_timestamp
            ),
        }

    def _annotated_games(
        self,
    ) -> list[dict[str, Any]]:
        games = self._scan()
        library = self._read_library_state()
        state_index = (
            self._read_save_state_index()
        )
        metadata_index = (
            self._read_game_metadata()
        )

        library_games = library[
            "games"
        ]
        state_games = state_index[
            "games"
        ]
        metadata_games = metadata_index[
            "games"
        ]

        return [
            self._decorate_game(
                game,
                library_games,
                state_games,
                metadata_games,
            )
            for game in games
        ]

    def _toggle_favorite(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        with self._lock:
            payload = (
                self._read_library_state()
            )
            games = payload[
                "games"
            ]

            game_id = str(
                game["id"]
            )

            entry = games.get(
                game_id
            )

            if not isinstance(
                entry,
                dict,
            ):
                entry = {}

            entry = dict(
                entry
            )

            entry["favorite"] = not bool(
                entry.get(
                    "favorite",
                    False,
                )
            )

            games[
                game_id
            ] = entry

            payload[
                "games"
            ] = games

            self._write_library_state(
                payload
            )

            state_games = (
                self._read_save_state_index()[
                    "games"
                ]
            )

            return self._decorate_game(
                game,
                games,
                state_games,
            )

    def _set_player_mode(
        self,
        game: dict[str, Any],
        mode: str,
    ) -> dict[str, Any]:
        normalized = str(
            mode
        ).strip().casefold()

        if normalized not in {
            "unknown",
            "single",
            "multi",
        }:
            raise ValueError(
                "Invalid player mode"
            )

        with self._lock:
            payload = (
                self._read_library_state()
            )
            games = payload[
                "games"
            ]

            game_id = str(
                game["id"]
            )

            entry = games.get(
                game_id
            )

            if not isinstance(
                entry,
                dict,
            ):
                entry = {}

            entry = dict(
                entry
            )

            if normalized == "unknown":
                entry.pop(
                    "player_mode",
                    None,
                )
            else:
                entry[
                    "player_mode"
                ] = normalized

            if entry:
                games[
                    game_id
                ] = entry
            else:
                games.pop(
                    game_id,
                    None,
                )

            payload[
                "games"
            ] = games

            self._write_library_state(
                payload
            )

            state_games = (
                self._read_save_state_index()[
                    "games"
                ]
            )

            return self._decorate_game(
                game,
                games,
                state_games,
            )

    def _record_game_launch(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        with self._lock:
            payload = (
                self._read_library_state()
            )
            games = payload[
                "games"
            ]

            game_id = str(
                game["id"]
            )

            entry = games.get(
                game_id
            )

            if not isinstance(
                entry,
                dict,
            ):
                entry = {}

            entry = dict(
                entry
            )

            entry[
                "last_played_unix_ms"
            ] = int(
                time.time()
                * 1000.0
            )

            entry[
                "play_count"
            ] = (
                self._nonnegative_int(
                    entry.get(
                        "play_count",
                        0,
                    )
                )
                + 1
            )

            games[
                game_id
            ] = entry

            payload[
                "games"
            ] = games

            self._write_library_state(
                payload
            )

            state_games = (
                self._read_save_state_index()[
                    "games"
                ]
            )

            return self._decorate_game(
                game,
                games,
                state_games,
            )

    def _scan(self) -> list[dict[str, Any]]:
        now = time.monotonic()

        with self._lock:
            if (
                self._cached_games
                and now - self._cached_at < self.CACHE_SECONDS
            ):
                return list(self._cached_games)

        self.GAMES_ROOT.mkdir(
            parents=True,
            exist_ok=True,
        )

        games: list[dict[str, Any]] = []

        for system_id, config in self.SYSTEMS.items():
            # B49: PS2 titles read from the drive's folder, never written (no mkdir there); absent: never reached
            if _ps2_session is not None and system_id == _ps2_session.SYSTEM_ID:
                games.extend(_ps2_session.titles_for_plugin(
                    _ps2_session.read_paths(self.PROJECT_ROOT)["games_dir"], self._stable_id, self._clean_name)
                    [:max(0, self.MAX_GAMES - len(games))])
                if len(games) >= self.MAX_GAMES:
                    break
                continue
            # B59: N64 titles read in place from the folder the paths file names, never written; absent: never reached
            if _n64_session is not None and system_id == _n64_session.SYSTEM_ID:
                games.extend(_n64_session.titles_for_plugin(
                    _n64_session.read_dir(self.PROJECT_ROOT), self._stable_id, self._clean_name)
                    [:max(0, self.MAX_GAMES - len(games))])
                if len(games) >= self.MAX_GAMES:
                    break
                continue
            # B69: GameCube titles read in place from the folder the paths file names, never written; absent: never
            # reached
            if _gc_session is not None and system_id == _gc_session.SYSTEM_ID:
                games.extend(_gc_session.titles_for_plugin(
                    _gc_session.read_dir(self.PROJECT_ROOT), self._stable_id, self._clean_name)
                    [:max(0, self.MAX_GAMES - len(games))])
                if len(games) >= self.MAX_GAMES:
                    break
                continue
            # B108: the board game, one entry (absent: never reached)
            if _party_session is not None and system_id == _party_session.SYSTEM_ID:
                games.extend(_party_session.titles_for_plugin(self._stable_id)[:max(0, self.MAX_GAMES - len(games))])
                if len(games) >= self.MAX_GAMES:
                    break
                continue
            system_root = (
                self.GAMES_ROOT / str(config["folder"])
            )
            system_root.mkdir(
                parents=True,
                exist_ok=True,
            )

            extensions = {
                str(extension).casefold()
                for extension in config["extensions"]
            }

            files = sorted(
                (
                    item
                    for item in system_root.rglob("*")
                    if item.is_file()
                    and not item.name.startswith(".")
                    and item.suffix.casefold() in extensions
                ),
                key=lambda item: str(item).casefold(),
            )

            represented_files: set[Path] = set()

            if system_id == "ps1":
                for item in files:
                    if item.suffix.casefold() == ".m3u":
                        represented_files.update(
                            self._m3u_references(
                                item,
                                system_root,
                            )
                        )

            for item in files:
                resolved = item.resolve()

                if (
                    resolved in represented_files
                    and item.suffix.casefold() != ".m3u"
                ):
                    continue

                relative_inside_system = self._safe_relative(
                    item,
                    system_root,
                )

                if relative_inside_system is None:
                    continue

                project_relative = (
                    Path("games")
                    / str(config["folder"])
                    / relative_inside_system
                ).as_posix()

                try:
                    size_bytes = item.stat().st_size
                except OSError:
                    size_bytes = 0

                games.append(
                    {
                        "id": self._stable_id(
                            system_id,
                            project_relative,
                        ),
                        "title": self._clean_name(item),
                        "system": system_id,
                        "system_name": str(config["name"]),
                        "relative_path": project_relative,
                        "format": item.suffix.casefold().lstrip("."),
                        "size_bytes": size_bytes,
                    }
                )

                if len(games) >= self.MAX_GAMES:
                    break

            if len(games) >= self.MAX_GAMES:
                break

        # B56: a library .iso the import marked hidden (a .chd of the title exists) is left out (absent: never)
        # B58: and a title the import is copying or left half-placed (its journal)
        if _import_marks is not None:
            hidden = {**_import_marks.read(self.PROJECT_ROOT)["hide"], **_import_marks.pending(self.PROJECT_ROOT)}
            if hidden:
                games = [g for g in games if g["id"] not in hidden]

        games.sort(
            key=lambda item: (
                str(item["system_name"]).casefold(),
                str(item["title"]).casefold(),
                str(item["relative_path"]).casefold(),
            )
        )

        with self._lock:
            self._cached_at = now
            self._cached_games = games

        return list(games)

    def systems(self) -> dict[str, Any]:
        games = self._annotated_games()

        counts = {
            system_id: 0
            for system_id in self.SYSTEMS
        }

        for game in games:
            counts[
                str(
                    game["system"]
                )
            ] += 1

        favorite_count = sum(
            1
            for game in games
            if bool(
                game.get(
                    "favorite",
                    False,
                )
            )
        )

        recent_count = sum(
            1
            for game in games
            if self._nonnegative_int(
                game.get(
                    "last_played_unix_ms",
                    0,
                )
            )
            > 0
        )

        saved_count = sum(
            1
            for game in games
            if bool(
                game.get(
                    "continue_available",
                    False,
                )
            )
        )

        single_count = sum(
            1
            for game in games
            if game.get(
                "player_mode"
            ) == "single"
        )

        multi_count = sum(
            1
            for game in games
            if game.get(
                "player_mode"
            ) == "multi"
        )

        # PrivyHub Phase A3 pause/resume session routing
        game_status = self._emulator.status()

        session_name = (
            "Resume Playing"
            if (
                game_status.get(
                    "active",
                    False,
                )
                and game_status.get(
                    "paused",
                    False,
                )
            )
            else "Game Session"
        )

        nodes = [
            {
                "id": "games_session_status",
                "name": session_name,
                "node_type": "game",
                "lazy_path": (
                    f"/plugins/{self.PLUGIN_ID}/status"
                ),
            },
            self._lazy_category(
                node_id=(
                    "games_continue"
                ),
                name=(
                    "Continue Playing "
                    f"({recent_count})"
                ),
                lazy_path=(
                    f"/plugins/{self.PLUGIN_ID}/games?"
                    + urlencode(
                        {
                            "view": "recent",
                        }
                    )
                ),
            ),
            self._lazy_category(
                node_id=(
                    "games_favorites"
                ),
                name=(
                    "Favorites "
                    f"({favorite_count})"
                ),
                lazy_path=(
                    f"/plugins/{self.PLUGIN_ID}/games?"
                    + urlencode(
                        {
                            "view": "favorites",
                        }
                    )
                ),
            ),
            self._lazy_category(
                node_id=(
                    "games_saved_states"
                ),
                name=(
                    "Saved States "
                    f"({saved_count})"
                ),
                lazy_path=(
                    f"/plugins/{self.PLUGIN_ID}/games?"
                    + urlencode(
                        {
                            "view": "continue",
                        }
                    )
                ),
            ),
            {
                "id": "games_search",
                "name": "Search Games",
                "node_type": "game",
            },
            self._lazy_category(
                node_id=(
                    "games_single_player"
                ),
                name=(
                    "Single Player "
                    f"({single_count})"
                ),
                lazy_path=(
                    f"/plugins/{self.PLUGIN_ID}/games?"
                    + urlencode(
                        {
                            "view": "single",
                        }
                    )
                ),
            ),
            self._lazy_category(
                node_id=(
                    "games_multiplayer"
                ),
                name=(
                    "Multiplayer "
                    f"({multi_count})"
                ),
                lazy_path=(
                    f"/plugins/{self.PLUGIN_ID}/games?"
                    + urlencode(
                        {
                            "view": "multi",
                        }
                    )
                ),
            ),
        ]

        for system_id, config in (
            self.SYSTEMS.items()
        ):
            params = urlencode(
                {
                    "system": system_id,
                }
            )

            nodes.append(
                self._lazy_category(
                    node_id=(
                        "games_system_"
                        + system_id
                    ),
                    name=(
                        f"{config['name']}"
                        # B56: PlayStation on its built-in OpenBIOS until a real BIOS is imported (absent: never)
                        + (_import_marks.OPENBIOS_LABEL if _import_marks is not None and system_id == "ps1"
                           and not _import_marks.ps1_bios_present(self.PROJECT_ROOT) else "")
                        + " "
                        f"({counts[system_id]})"
                    ),
                    lazy_path=(
                        f"/plugins/{self.PLUGIN_ID}/games?"
                        f"{params}"
                    ),
                )
            )

        return {
            "ok": True,
            "plugin": self.PLUGIN_ID,
            "games_root": str(
                self.GAMES_ROOT
            ),
            "total": len(games),
            "favorites": favorite_count,
            "recent": recent_count,
            "saved_states": saved_count,
            "single_player": single_count,
            "multiplayer": multi_count,
            "nodes": nodes,
        }

    def games(
        self,
        query: dict[str, list[str]],
    ) -> dict[str, Any]:
        system_id = (
            self._first(
                query,
                "system",
            )
            .strip()
            .casefold()
        )

        view = (
            self._first(
                query,
                "view",
            )
            .strip()
            .casefold()
        )

        search_text = (
            self._first(
                query,
                "q",
            )
            .strip()
        )

        all_games = (
            self._annotated_games()
        )

        view_name = ""
        base_params: dict[
            str,
            Any,
        ]

        if view:
            if view not in {
                "continue",
                "favorites",
                "recent",
                "search",
                "single",
                "multi",
            }:
                raise ValueError(
                    "Invalid game library view"
                )

            base_params = {
                "view": view,
            }

            if view == "favorites":
                view_name = "Favorites"

                matching = [
                    game
                    for game in all_games
                    if bool(
                        game.get(
                            "favorite",
                            False,
                        )
                    )
                ]

                matching.sort(
                    key=lambda item: (
                        str(
                            item[
                                "title"
                            ]
                        ).casefold(),
                        str(
                            item[
                                "system_name"
                            ]
                        ).casefold(),
                    )
                )

            elif view == "recent":
                view_name = (
                    "Continue Playing"
                )

                matching = [
                    game
                    for game in all_games
                    if self._nonnegative_int(
                        game.get(
                            "last_played_unix_ms",
                            0,
                        )
                    )
                    > 0
                ]

                matching.sort(
                    key=lambda item: (
                        -self._nonnegative_int(
                            item.get(
                                "last_played_unix_ms",
                                0,
                            )
                        ),
                        str(
                            item[
                                "title"
                            ]
                        ).casefold(),
                    )
                )

            elif view == "search":
                terms = [
                    term
                    for term in (
                        search_text
                        .casefold()
                        .split()
                    )
                    if term
                ]

                view_name = (
                    "Search Games"
                    if not search_text
                    else (
                        "Search: "
                        + search_text
                    )
                )

                base_params[
                    "q"
                ] = search_text

                matching = [
                    game
                    for game in all_games
                    if terms
                    and all(
                        term
                        in (
                            str(
                                game.get(
                                    "title",
                                    "",
                                )
                            )
                            + " "
                            + str(
                                game.get(
                                    "system_name",
                                    "",
                                )
                            )
                        ).casefold()
                        for term in terms
                    )
                ]

                matching.sort(
                    key=lambda item: (
                        str(
                            item[
                                "title"
                            ]
                        ).casefold(),
                        str(
                            item[
                                "system_name"
                            ]
                        ).casefold(),
                    )
                )

            elif view in {
                "single",
                "multi",
            }:
                required_mode = (
                    "single"
                    if view == "single"
                    else "multi"
                )

                view_name = (
                    "Single Player"
                    if required_mode == "single"
                    else "Multiplayer"
                )

                matching = [
                    game
                    for game in all_games
                    if game.get(
                        "player_mode"
                    )
                    == required_mode
                ]

                matching.sort(
                    key=lambda item: (
                        str(
                            item[
                                "title"
                            ]
                        ).casefold(),
                        str(
                            item[
                                "system_name"
                            ]
                        ).casefold(),
                    )
                )

            else:
                view_name = (
                    "Saved States"
                )

                matching = [
                    game
                    for game in all_games
                    if bool(
                        game.get(
                            "continue_available",
                            False,
                        )
                    )
                ]

                matching.sort(
                    key=lambda item: (
                        -self._nonnegative_int(
                            item.get(
                                "continue_modified_unix_ms",
                                0,
                            )
                        ),
                        -self._nonnegative_int(
                            item.get(
                                "last_played_unix_ms",
                                0,
                            )
                        ),
                        str(
                            item[
                                "title"
                            ]
                        ).casefold(),
                    )
                )

        else:
            if (
                system_id
                not in self.SYSTEMS
            ):
                raise ValueError(
                    "Missing or invalid game system"
                )

            base_params = {
                "system": system_id,
            }

            view_name = str(
                self.SYSTEMS[
                    system_id
                ][
                    "name"
                ]
            )

            matching = [
                game
                for game in all_games
                if (
                    game[
                        "system"
                    ]
                    == system_id
                )
            ]

        offset_text = self._first(
            query,
            "offset",
        )

        offset_supplied = bool(
            offset_text
        )

        offset = max(
            0,
            self._parse_int(
                offset_text,
                0,
            ),
        )

        limit = self._parse_int(
            self._first(
                query,
                "limit",
            ),
            self.PAGE_SIZE,
        )

        limit = min(
            max(
                1,
                limit,
            ),
            self.PAGE_SIZE,
        )

        if (
            not offset_supplied
            and len(matching)
            > self.PAGE_SIZE
        ):
            nodes = []
            page = 1

            for start in range(
                0,
                len(matching),
                self.PAGE_SIZE,
            ):
                end = min(
                    start
                    + self.PAGE_SIZE,
                    len(matching),
                )

                params = {
                    **base_params,
                    "offset": start,
                    "limit": (
                        self.PAGE_SIZE
                    ),
                }

                node_prefix = (
                    "games_view_"
                    + view
                    if view
                    else (
                        "games_"
                        + system_id
                    )
                )

                nodes.append(
                    self._lazy_category(
                        node_id=(
                            f"{node_prefix}_page_"
                            f"{page:02d}"
                        ),
                        name=(
                            f"Page {page:02d} "
                            f"({start + 1}-{end})"
                        ),
                        lazy_path=(
                            f"/plugins/{self.PLUGIN_ID}/games?"
                            + urlencode(
                                params
                            )
                        ),
                    )
                )

                page += 1

            return {
                "ok": True,
                "plugin": self.PLUGIN_ID,
                "system": system_id,
                "system_name": (
                    view_name
                ),
                "view": view,
                "view_name": (
                    view_name
                ),
                "query": search_text,
                "total": len(
                    matching
                ),
                "nodes": nodes,
            }

        selected = matching[
            offset:
            offset + limit
        ]

        nodes = [
            {
                "id": str(
                    game[
                        "id"
                    ]
                ),
                "name": (
                    str(
                        game[
                            "title"
                        ]
                    )
                    if not view
                    else (
                        str(
                            game[
                                "title"
                            ]
                        )
                        + " - "
                        + str(
                            game[
                                "system_name"
                            ]
                        )
                    )
                ),
                "node_type": "game",
                "artwork_path": str(
                    game.get(
                        "artwork_path",
                        "",
                    )
                ),
                "lazy_path": (
                    f"/plugins/{self.PLUGIN_ID}/details?"
                    + urlencode(
                        {
                            "id": str(
                                game[
                                    "id"
                                ]
                            )
                        }
                    )
                ),
            }
            for game in selected
        ]

        # B56: " · NEW" after a title imported in the last 7 days (absent: never)
        if _import_marks is not None and nodes:
            marks = _import_marks.read(self.PROJECT_ROOT)
            if marks["new"]:
                now_ms = int(time.time() * 1000)
                for node in nodes:
                    if _import_marks.is_new(marks, node["id"], now_ms):
                        node["name"] = node["name"] + _import_marks.NEW_TAG

        if not nodes:
            if view:
                empty_id = (
                    "games_empty_view_"
                    + view
                )

                empty_name = {
                    "continue": (
                        "No saved states yet"
                    ),
                    "favorites": (
                        "No favorite games yet"
                    ),
                    "recent": (
                        "No games played yet"
                    ),
                    "search": (
                        "No games match this search"
                    ),
                    "single": (
                        "No games classified as single player"
                    ),
                    "multi": (
                        "No games classified as multiplayer"
                    ),
                }[
                    view
                ]

            else:
                empty_id = (
                    "games_empty_"
                    + system_id
                )

                empty_name = (
                    "No games found - add files under "
                    f"games/{self.SYSTEMS[system_id]['folder']}/"
                )

            nodes.append(
                {
                    "id": empty_id,
                    "name": empty_name,
                    "node_type": "game",
                    "lazy_path": (
                        f"/plugins/{self.PLUGIN_ID}/details?"
                        + urlencode(
                            {
                                "id": empty_id,
                            }
                        )
                    ),
                }
            )

        return {
            "ok": True,
            "plugin": self.PLUGIN_ID,
            "system": system_id,
            "system_name": (
                view_name
            ),
            "view": view,
            "view_name": (
                view_name
            ),
            "query": search_text,
            "total": len(
                matching
            ),
            "offset": offset,
            "count": len(
                selected
            ),
            "nodes": nodes,
        }

    # PrivyHub Phase A7.1: catalog user-supplied cheats/mods only.
    # Nothing discovered here is enabled, copied into RetroArch, or applied
    # to game content in this phase.
    def _game_user_content(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        game_id = str(
            game.get(
                "id",
                "",
            )
        ).strip()

        relative_path = str(
            game.get(
                "relative_path",
                "",
            )
        ).strip()

        empty = {
            "user_content_catalog_only": True,
            "cheat_file_count": 0,
            "mod_file_count": 0,
            "cheat_files": [],
            "mod_files": [],
            "user_content_managed_hint": (
                f"data/games/user_content/{game_id}/"
                if game_id
                else ""
            ),
            "user_content_sidecar_hint": "",
        }

        if (
            not game_id
            or not relative_path
        ):
            return empty

        project_root = (
            self.PROJECT_ROOT.resolve()
        )
        games_root = (
            self.GAMES_ROOT.resolve()
        )

        try:
            game_path = (
                self.PROJECT_ROOT
                / relative_path
            ).resolve()

            game_path.relative_to(
                games_root
            )

        except (
            OSError,
            ValueError,
        ):
            return empty

        managed_root = (
            self.PROJECT_ROOT
            / "data"
            / "games"
            / "user_content"
            / game_id
        )

        sidecar_root = (
            game_path.parent
            / (
                game_path.stem
                + ".privyhub"
            )
        )

        try:
            sidecar_hint = (
                sidecar_root.resolve()
                .relative_to(
                    project_root
                )
                .as_posix()
                + "/"
            )
        except (
            OSError,
            ValueError,
        ):
            sidecar_hint = ""

        result = {
            **empty,
            "user_content_sidecar_hint": (
                sidecar_hint
            ),
        }

        categories = (
            (
                "cheat_files",
                "cheats",
                {
                    ".cht",
                },
            ),
            (
                "mod_files",
                "mods",
                {
                    ".ips",
                    ".bps",
                    ".ups",
                    ".xdelta",
                },
            ),
        )

        roots = (
            (
                "managed",
                managed_root,
            ),
            (
                "sidecar",
                sidecar_root,
            ),
        )

        maximum_files = 256

        for (
            result_key,
            folder_name,
            extensions,
        ) in categories:
            entries: list[
                dict[str, Any]
            ] = []

            seen: set[
                str
            ] = set()

            for source, root in roots:
                folder = (
                    root
                    / folder_name
                )

                if not folder.is_dir():
                    continue

                try:
                    files = sorted(
                        (
                            item
                            for item in folder.rglob(
                                "*"
                            )
                            if item.is_file()
                            and not item.name.startswith(
                                "."
                            )
                            and item.suffix.casefold()
                            in extensions
                        ),
                        key=lambda item: (
                            str(
                                item
                            ).casefold()
                        ),
                    )
                except OSError:
                    continue

                for item in files:
                    if len(
                        entries
                    ) >= maximum_files:
                        break

                    try:
                        resolved = (
                            item.resolve()
                        )

                        relative = (
                            resolved
                            .relative_to(
                                project_root
                            )
                            .as_posix()
                        )

                        key = str(
                            resolved
                        ).casefold()

                        if key in seen:
                            continue

                        seen.add(
                            key
                        )

                        try:
                            size_bytes = (
                                resolved.stat()
                                .st_size
                            )
                        except OSError:
                            size_bytes = 0

                        entries.append(
                            {
                                "name": (
                                    item.name
                                ),
                                "relative_path": (
                                    relative
                                ),
                                "source": source,
                                "size_bytes": (
                                    size_bytes
                                ),
                            }
                        )

                    except (
                        OSError,
                        ValueError,
                    ):
                        continue

                if len(
                    entries
                ) >= maximum_files:
                    break

            result[
                result_key
            ] = entries

        result[
            "cheat_file_count"
        ] = len(
            result[
                "cheat_files"
            ]
        )

        result[
            "mod_file_count"
        ] = len(
            result[
                "mod_files"
            ]
        )

        return result

    def details(
        self,
        query: dict[str, list[str]],
    ) -> dict[str, Any]:
        game_id = self._first(
            query,
            "id",
        ).strip()

        if not game_id:
            raise ValueError(
                "Missing game id"
            )

        if game_id.startswith(
            "games_empty_view_"
        ):
            view = game_id.removeprefix(
                "games_empty_view_"
            )

            messages = {
                "continue": (
                    "Save a PrivyHub state in any slot, then this game will "
                    "appear under Saved States."
                ),
                "favorites": (
                    "Open a game, choose Options, and add it to Favorites."
                ),
                "recent": (
                    "Games appear here after a successful PrivyHub launch."
                ),
                "search": (
                    "No games matched this search."
                ),
                "single": (
                    "Classify a game as Single Player from its Options menu."
                ),
                "multi": (
                    "Classify a game as Multiplayer from its Options menu."
                ),
            }

            if view not in messages:
                raise ValueError(
                    "Unknown game library view"
                )

            return {
                "ok": True,
                "plugin": self.PLUGIN_ID,
                "id": game_id,
                "title": (
                    {
                        "continue": (
                            "Saved States"
                        ),
                        "favorites": (
                            "Favorites"
                        ),
                        "recent": (
                            "Continue Playing"
                        ),
                        "search": (
                            "Search Games"
                        ),
                        "single": (
                            "Single Player"
                        ),
                        "multi": (
                            "Multiplayer"
                        ),
                    }[
                        view
                    ]
                ),
                "system": "",
                "system_name": "Games",
                "relative_path": "",
                "format": "",
                "size_bytes": 0,
                "favorite": False,
                "last_played_unix_ms": 0,
                "play_count": 0,
                "player_mode": "unknown",
                "continue_available": False,
                "catalog_only": True,
                "message": messages[
                    view
                ],
            }

        if game_id.startswith(
            "games_empty_"
        ):
            system_id = (
                game_id.removeprefix(
                    "games_empty_"
                )
            )

            config = self.SYSTEMS.get(
                system_id
            )

            if config is None:
                raise ValueError(
                    "Unknown game id"
                )

            return {
                "ok": True,
                "plugin": self.PLUGIN_ID,
                "id": game_id,
                "title": "No games found",
                "system": system_id,
                "system_name": str(
                    config[
                        "name"
                    ]
                ),
                "relative_path": (
                    f"games/{config['folder']}/"
                ),
                "format": "",
                "size_bytes": 0,
                "favorite": False,
                "last_played_unix_ms": 0,
                "play_count": 0,
                "player_mode": "unknown",
                "continue_available": False,
                "catalog_only": True,
                "message": (
                    "Add supported game files to this folder on the "
                    "companion, then reopen Games."
                ),
            }

        game = next(
            (
                item
                for item in (
                    self._annotated_games()
                )
                if item[
                    "id"
                ]
                == game_id
            ),
            None,
        )

        if game is None:
            raise ValueError(
                "Unknown game id"
            )

        # PrivyHub Phase A PS1 controller profiles
        controller = (
            self._emulator.controller_profile(
                game
            )
        )

        # PRIVYHUB_PHASE_A_PS1_MULTITAP_ONOFF_API
        multitap = (
            self._emulator.ps1_multitap(
                game
            )
        )

        user_content = (
            self._game_user_content(
                game
            )
        )

        return {
            "ok": True,
            "plugin": self.PLUGIN_ID,
            **game,
            **user_content,
            "controller_profile": (
                controller[
                    "profile"
                ]
            ),
            "controller_profile_label": (
                controller[
                    "label"
                ]
            ),
            "controller_profile_source": (
                controller[
                    "source"
                ]
            ),
            "controller_profile_selectable": (
                controller[
                    "selectable"
                ]
            ),
            "controller_profile_options": (
                controller[
                    "options"
                ]
            ),
            "ps1_multitap_selectable": (
                multitap[
                    "selectable"
                ]
            ),
            "ps1_multitap_enabled": (
                multitap[
                    "enabled"
                ]
            ),
            "ps1_multitap_label": (
                multitap[
                    "label"
                ]
            ),
            "ps1_multitap_source": (
                multitap[
                    "source"
                ]
            ),
            "catalog_only": True,
            "message": (
                "PrivyHub can launch this game on the companion."
            ),
        }

    def _ps2_patches_save(self, query: dict[str, list[str]]) -> dict[str, Any]:
        """B80's save of a PS2 title's patch toggles; served on GET (as before) and, B88, on POST (the onn's Save)."""
        game_id = self._first(query, "id").strip()
        if not game_id:
            raise ValueError("Missing game id")
        game = self._find_game_by_id(game_id)
        wanted = {key: self._first(query, name).strip() == "1"
                  for key, name in (("ws", "ws"), ("ni", "ni"), ("60", "fps60"))}
        payload = self._emulator.set_ps2_patches(game, wanted)
        return {"ok": True, "plugin": self.PLUGIN_ID, "game_id": game_id, "ps2_patches": payload}

    def handle(
        self,
        action: str,
        raw_query: str,
    ) -> dict[str, Any]:
        query = parse_qs(
            raw_query,
            keep_blank_values=False,
        )

        # B114: with a party mini game on, status answers within 2 s (the last good answer if it cannot be read now)
        if (_party_minigame is not None and action in ("status", "native-stream-status")
                and getattr(self, "_party_minigame_obj", None) is not None and not _party_minigame.inside()):
            read = self._party_minigame_obj.bounded_read(action, lambda: self.handle(action, raw_query))
            if read is not None:
                return read

        if action == "systems":
            return self.systems()

        if action == "games":
            return self.games(query)

        if action == "details":
            payload = self.details(query)
            # D-BASE-R3c2: what the launcher tile decides on.
            payload.update(
                self._tile_session_fields(
                    str(payload.get("id", ""))
                )
            )
            # B74: a multi-disc set's disc count, for the client's "Start on disc..." (absent on every other game)
            if _disc_swap.enabled():
                discs = self._set_discs(str(payload.get("id", "")))
                if discs > 1:
                    payload["discs"] = discs
            # B80: a PS2 title's PCSX2 patches (absent unless the bundle has one for it; PRIVYHUB_PS2_PATCHES=0: never)
            if _ps2_session is not None and str(payload.get("system", "")) == _ps2_session.SYSTEM_ID:
                try:
                    offer = self._emulator.ps2_patches(self._find_game_by_id(str(payload.get("id", ""))))
                except Exception:
                    offer = None
                if offer:
                    payload["ps2_patches"] = offer
            # B332: whether the live game is this device's (the app asks before Resume takes it; absent: today)
            if _cast is not None and getattr(self, "_cast_broker", None) is not None:
                payload["cast"] = self._cast_broker.status_field(_cast.current_caller())
                if getattr(self, "_movie_moves", None) is not None:   # B394 (absent: no key)
                    payload["cast"]["movie"] = self._movie_moves.status_field()
                    # B418 (queue DI): every thing playing, a game's and each movie's, one entry each (absent: no key)
                    payload["cast"]["playing"] = self._movie_moves.playing_field(
                        getattr(_cast.current_caller(), "client_id", ""))
                if _switch is not None and getattr(self, "_switch", None) is not None:   # B346 (absent: no key)
                    payload["cast"]["switch"] = self._switch.status_field(payload["cast"])   # B356: lines only
                if _class_names is not None and getattr(self, "_class_names", None) is not None:   # B425 (absent: as is)
                    payload["cast"] = self._class_names.rewrite(payload["cast"], self._cast_broker,
                                                                getattr(_cast.current_caller(), "client_id", ""))
            return payload

        # B80: remember a PS2 title's patch toggles (read at its next launch)
        if action == "ps2-patches" and _ps2_session is not None:
            return self._ps2_patches_save(query)

        # PRIVYHUB_A8_PATCH_01_INPUT_PROFILE_BACKEND
        if action == "input-profiles":
            game_id = self._first(
                query,
                "id",
            ).strip()

            game = (
                self._find_game_by_id(
                    game_id
                )
                if game_id
                else None
            )

            payload = (
                self._emulator.input_profiles(
                    game
                )
            )

            return {
                "ok": True,
                "plugin": self.PLUGIN_ID,
                **payload,
            }


        if action == "status":
            payload = self._emulator.status()
            payload["native_stream"] = self._native_stream.status()
            # D-BASE-R3: what the launcher needs to say "the stream was
            # lost and the game was saved", and what a reader needs to tell
            # a recovering session from a playing one.
            payload["recovery"] = self._recovery.status()
            # B332: the app shows Play on TV / Move only when this is here (absent: today's status)
            if _cast is not None and getattr(self, "_cast_broker", None) is not None:
                payload["cast"] = self._cast_broker.status_field(_cast.current_caller())
                if getattr(self, "_movie_moves", None) is not None:   # B394 (absent: no key)
                    payload["cast"]["movie"] = self._movie_moves.status_field()
                    # B418 (queue DI): every thing playing, a game's and each movie's, one entry each (absent: no key)
                    payload["cast"]["playing"] = self._movie_moves.playing_field(
                        getattr(_cast.current_caller(), "client_id", ""))
                if _switch is not None and getattr(self, "_switch", None) is not None:   # B346 (absent: no key)
                    payload["cast"]["switch"] = self._switch.status_field(payload["cast"])   # B356: lines only
                if _class_names is not None and getattr(self, "_class_names", None) is not None:   # B425 (absent: as is)
                    payload["cast"] = self._class_names.rewrite(payload["cast"], self._cast_broker,
                                                                getattr(_cast.current_caller(), "client_id", ""))
            return payload


        if action == "native-stream-status":
            payload = self._native_stream.status()
            payload["recovery"] = self._recovery.status()
            # C3-L4-S1 / C3-L4-L1: the controller's state (schema
            # privyhub_adaptive_bitrate_v1). Reads `mode: off` unless
            # PRIVYHUB_ADAPTIVE_BITRATE_MODE is shadow or live; in shadow
            # `acted` is false always; live adds level, last_action,
            # transitions_this_session and rate_limited.
            payload["adaptive_bitrate"] = self._adaptive_bitrate.status()
            # D-BASE-R2: newest client heartbeat, or None if none has
            # arrived. Read from the log, so it survives a companion
            # restart and says nothing about liveness by itself — compare
            # its received_at_utc against now.
            payload["last_heartbeat"] = (
                latest_native_stream_heartbeat(
                    self.PROJECT_ROOT
                )
            )
            # D-BASE-R5: loss over the last 60 s of the current session,
            # so a live session can be watched without waiting for its
            # report. None when no client has sent the counters, when
            # there is no session, or when the window holds fewer than two
            # heartbeats — never a substituted 0.
            payload["loss_per_min_recent"] = (
                loss_per_min_recent(
                    self.PROJECT_ROOT
                )
            )
            # D-BASE-P5: the relay keeps a bounded per-second frame-size
            # ring (1,800 s) and `relay.status()` carries it in full. That
            # is ~1,800 rows, so this endpoint — which several probes poll
            # every couple of seconds through a whole session — drops the
            # rows unless `frame_series=1` is asked for. The summary,
            # including the percentiles and the session maximum, is always
            # here, and `logs/games/native_frame_sizes.jsonl` holds every
            # row regardless.
            if self._first(query, "frame_series") != "1":
                frame_sizes = (
                    payload.get("fec", {})
                    .get("frame_sizes")
                )

                if isinstance(frame_sizes, dict):
                    frame_sizes["buckets_omitted"] = len(
                        frame_sizes.pop("buckets", ())
                    )

            return payload

        # B99: H7's live read (PRIVYHUB_H7=1 only; the hub's own route for A's watcher, not a client call)
        if action == "h7-read" and _h7_live is not None:
            return self._h7_reader().read()

        # B101: the timed contest's state or last outcome (PRIVYHUB_H7=1 only)
        if action == "h7-contest" and _h7_contest is not None:
            return self._h7_contest_runner().status()

        # B103: the mini game's result, read from the game's own end screen (PRIVYHUB_H7=1 only)
        if action == "h7-result" and _h7_minigame is not None:
            return self._h7_minigame_runner().result()

        # B110: the party mini games and the current one's result (PRIVYHUB_PARTY=1 and PRIVYHUB_H7=1 only)
        if action == "party-minigames" and _party_minigame is not None:
            return self._party_minigame_runner().listing()
        if action == "party-minigame-result" and _party_minigame is not None:
            return self._party_minigame_runner().result()

        raise ValueError(
            f"Unknown Games plugin action: {action}"
        )

    def _h7_reader(self):
        """B99 / B101: one live reader per plugin (PRIVYHUB_H7=1 only)."""
        reader = getattr(self, "_h7_live_reader", None)
        if reader is None:
            reader = self._h7_live_reader = _h7_live.LiveRead(self._emulator, self._emulator._project_path)
        return reader

    def _h7_contest_runner(self):
        """B101: one contest runner per plugin (PRIVYHUB_H7=1 only)."""
        runner = getattr(self, "_h7_contest_obj", None)
        if runner is None:
            runner = self._h7_contest_obj = _h7_contest.Contest(self._emulator, self._h7_reader(), self._native_stream,
                                                                self._emulator._project_path)
        return runner

    def _party_minigame_runner(self):
        """B110: one party mini-game layer per plugin (PRIVYHUB_PARTY=1 and PRIVYHUB_H7=1 only)."""
        runner = getattr(self, "_party_minigame_obj", None)
        if runner is None:
            runner = self._party_minigame_obj = _party_minigame.PartyMinigames(self)
        return runner

    def _h7_minigame_runner(self):
        """B103: one mini-game watcher per plugin (PRIVYHUB_H7=1 only)."""
        runner = getattr(self, "_h7_minigame_obj", None)
        if runner is None:
            runner = self._h7_minigame_obj = _h7_minigame.MiniGame(self._emulator, self._native_stream,
                                                                   self._emulator._project_path)
        return runner

    def _find_game_by_id(
        self,
        game_id: str,
    ) -> dict[str, Any]:
        game = next(
            (
                item
                for item in self._scan()
                if item["id"] == game_id
            ),
            None,
        )

        if game is None:
            raise ValueError("Unknown game id")

        return game


    # PRIVYHUB_A7_PATCH_09V2_GAMES_CHEAT_API
    @staticmethod
    def _parse_cheat_indexes(value: str) -> list[int]:
        text = str(value or "").strip()
        if not text:
            return []
        result: list[int] = []
        for raw in text.split(","):
            item = raw.strip()
            if not item:
                raise ValueError("Cheat indexes must be comma-separated integers")
            try:
                index = int(item)
            except ValueError as exc:
                raise ValueError("Cheat indexes must be comma-separated integers") from exc
            if index < 0:
                raise ValueError("Cheat indexes must be non-negative")
            result.append(index)
        return sorted(set(result))

    def _parse_cheat_launch_request(
        self,
        query: dict[str, list[str]],
    ) -> tuple[int | None, list[int] | None]:
        source_text = self._first(query, "cheat_source").strip()
        indexes_text = self._first(query, "cheat_indexes").strip()
        if not source_text and not indexes_text:
            return None, None
        if not source_text:
            raise ValueError("cheat_source is required when cheat_indexes are supplied")
        try:
            source_index = int(source_text)
        except ValueError as exc:
            raise ValueError("cheat_source must be a non-negative integer") from exc
        if source_index < 0:
            raise ValueError("cheat_source must be a non-negative integer")
        return source_index, self._parse_cheat_indexes(indexes_text)

    @classmethod
    def _query_bool(
        cls,
        query: dict[str, list[str]],
        key: str,
        default: bool = False,
    ) -> bool:
        value = cls._first(query, key).strip().casefold()
        if not value:
            return bool(default)
        if value in {"1", "true", "yes", "on"}:
            return True
        if value in {"0", "false", "no", "off"}:
            return False
        raise ValueError(f"{key} must be true or false")

    # PRIVYHUB_A8_PATCH_01_INPUT_PROFILE_BACKEND
    @staticmethod
    def _parse_input_profile_mapping(
        value: str,
        *,
        supplied: bool,
    ) -> Any:
        if not supplied:
            return None

        text = str(
            value
        ).strip()

        if not text:
            return {}

        try:
            mapping = json.loads(
                text
            )
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Input profile mapping must be valid JSON"
            ) from exc

        if not isinstance(
            mapping,
            dict,
        ):
            raise ValueError(
                "Input profile mapping must be a JSON object"
            )

        return mapping


    def handle_post_request(
        self,
        action: str,
        raw_query: str,
        client_ip: str,
    ) -> dict[str, Any]:
        # B425 (PRIVYHUB_CLASS_NAMES only): the answer's default names shown by class; absent: today's call, as is
        names = getattr(self, "_class_names", None) if _class_names is not None else None
        if names is None:
            return self._handle_post_request_today(action, raw_query, client_ip)
        caller = _cast.current_caller()
        if action == "cast-poll":
            q = parse_qs(raw_query)
            names.note_poll(caller.client_id, (q.get("form") or [""])[0], (q.get("class") or [""])[0])
        try:
            out = self._handle_post_request_today(action, raw_query, client_ip)
        except RuntimeError as exc:
            words = names.rewrite({"text": str(exc)}, self._cast_broker, caller.client_id)["text"]
            if words == str(exc):
                raise
            raise RuntimeError(words) from exc
        if action.startswith(("cast-", "movie-")) or action in ("launch", "stop", "native-stream-start"):
            return names.rewrite(out, self._cast_broker, caller.client_id)
        return out

    def _handle_post_request_today(
        self,
        action: str,
        raw_query: str,
        client_ip: str,
    ) -> dict[str, Any]:
        query = parse_qs(
            raw_query,
            keep_blank_values=False,
        )

        # B394: the movies' own calls, and the menu's poll noted (PRIVYHUB_MOVIE_MOVE=1; absent: today)
        _mm = getattr(self, "_movie_moves", None) if _movie_move is not None else None
        if _mm is not None:
            if action in _movie_move.ACTIONS:
                return _mm.handle(_cast.current_caller(), action, query)
            if action == "cast-poll":
                _mm.note_poll(_cast.current_caller(), query)

        # B346: Switch here, the target list with reasons, and the owner-only calls (PRIVYHUB_SWITCH=1; absent: today)
        if _switch is not None and getattr(self, "_switch", None) is not None:
            switched = self._switch.before_post(
                _cast.current_caller(), action, query, self._live_session, self._cast_pause_keep_and_stop,
                # B356 / B357: used only under PRIVYHUB_SWITCH_INFLIGHT / _SAVE_ASIDE / _ONE_CALL (absent: unread)
                discard_kept=self._emulator.discard_recovery_state, pause_and_stop=self._cast_pause_and_stop,
                # B389: a switch's kept save in its own place, with its own discard (never the recovery index)
                keep=self._emulator.save_switch_state, discard_aside=self._emulator.discard_switch_state,
                # B401: a move's kept save in the switch's own place (used only under SAVE_ASIDE)
                pause_keep_aside_and_stop=self._cast_pause_keep_aside_and_stop,
                # B361: the one call's join re-aims the running pads (no new pads, no 0.35-s wait)
                join=lambda who, gid: self._cast_join(who, gid, client_ip, owns_now=False, reaim=True))
            if switched is not None:
                if _mm is not None and action == "cast-poll":   # B394: the poll's movies, pickup and notice
                    switched = _mm.poll_extra(_cast.current_caller(), switched)
                # B417 (queue DI): a game's Switch here with no game while a movie plays: what is playing and where
                if (_mm is not None and action == "cast-switch" and isinstance(switched, dict)
                        and switched.get("refused") == "no_game"):
                    _words = _mm.no_game_words(getattr(_cast.current_caller(), "client_id", ""))
                    if _words:
                        switched["text"] = _words
                # B393: a refused switch says who is left holding the game (absent: no row)
                if _rows_more is not None and isinstance(switched, dict) and switched.get("refused") and \
                        action in ("cast-switch", "launch"):
                    _rows_more.move_left_row(self._recovery._log, "refused:" + str(switched.get("refused"))[:24],
                                             None, getattr(self._cast_broker, "owner", None),
                                             self._rows_more_stream_running)
                return switched

        # B131: the onn's SAVE / LOAD while a hub mini game is starting or playing: refused plainly, nothing sent
        if (_party_minigame is not None and action in ("save-state", "load-state")
                and getattr(self, "_party_minigame_obj", None) is not None and not _party_minigame.inside()):
            refused = self._party_minigame_obj.state_refusal(action)
            if refused is not None:
                raise ValueError(refused)
        # B114: with a party mini game on, Home / RESUME / END are taken at once onto its queue, acted on in order
        if (_party_minigame is not None and action in _party_minigame.TAKEN
                and getattr(self, "_party_minigame_obj", None) is not None and not _party_minigame.inside()):
            taken = self._party_minigame_obj.take(action, lambda: self.handle_post_request(action, raw_query, client_ip))
            if taken is not None:
                return taken

        # B332: the casts' own calls (PRIVYHUB_CAST=1 only; absent: unknown actions, as today)
        if (_cast is not None and getattr(self, "_cast_broker", None) is not None
                and action in self.CAST_ACTIONS):
            out = self._cast_action(action, query)
            if _mm is not None and action == "cast-poll":   # B394: the poll's movies, pickup and notice
                out = _mm.poll_extra(_cast.current_caller(), out)
            return out
        # B332: only the device that owns the game starts or stops its stream (a move's device excepted)
        if (_cast is not None and getattr(self, "_cast_broker", None) is not None
                and action in ("native-stream-start", "native-stream-stop")):
            guarded = self._cast_broker.stream_guard(_cast.current_caller(), action)
            if guarded is not None:
                return guarded

        # PRIVYHUB_A7_PATCH_11_A7_4_SOFTPATCH_MODS_ADB_FIX API
        if action == "mod-catalog":
            game_id = self._first(query, "id").strip()
            if not game_id:
                raise ValueError("Missing game id")
            game = self._find_game_by_id(game_id)
            payload = self._emulator.mod_catalog(game)
            return {"ok": True, "plugin": self.PLUGIN_ID, **payload}

        if action == "mod-profiles":
            game_id = self._first(query, "id").strip()
            if not game_id:
                raise ValueError("Missing game id")
            game = self._find_game_by_id(game_id)
            payload = self._emulator.mod_profiles(game)
            return {"ok": True, "plugin": self.PLUGIN_ID, **payload}


        # PRIVYHUB_A7_PATCH_09V2_GAMES_CHEAT_API endpoints
        if action == "cheat-catalog":
            game_id = self._first(query, "id").strip()
            if not game_id:
                raise ValueError("Missing game id")
            game = self._find_game_by_id(game_id)
            payload = self._emulator.cheat_catalog(game)
            # B85: the list cleaned for the TV (raw=1 or PRIVYHUB_CHEAT_CLEAN=0: today's raw list)
            if _cheat_clean.enabled() and self._first(query, "raw").strip() != "1":
                payload = _cheat_clean.clean(payload, self.PROJECT_ROOT)
            return {"ok": True, "plugin": self.PLUGIN_ID, **payload}

        if action == "cheat-profiles":
            game_id = self._first(query, "id").strip()
            if not game_id:
                raise ValueError("Missing game id")
            game = self._find_game_by_id(game_id)
            payload = self._emulator.cheat_profiles(game)
            return {"ok": True, "plugin": self.PLUGIN_ID, **payload}

        if action == "active-cheats":
            payload = self._emulator.active_cheats()
            return {"ok": True, "plugin": self.PLUGIN_ID, **payload}


        if action == "launch":
            # D-BASE-R3c2: a live session of a DIFFERENT title is ended
            # cleanly first. The same title stays: its tile is Resume.
            live = self._live_session()
            requested_id = self._first(query, "id").strip()
            # B332: the game belongs to the device playing it -- another device is asked first (absent: today)
            cast_caller = None
            if _cast is not None and getattr(self, "_cast_broker", None) is not None:
                cast_caller = _cast.current_caller()
                verdict, question = self._cast_broker.check_launch(
                    cast_caller, requested_id, (live or {}).get("game_id"),
                    self._first(query, "take_over") == "1", self._first(query, "cast").strip() or None)
                if verdict == "ask":
                    return question or {"ok": False}
                if verdict == "move":
                    self._cast_stop_stream()
                # B336: the same title moving to this device joins the kept, paused game -- no second emulator, no
                # restart, no slot load (the manager refuses a second start while a game runs: the proof's case 7)
                if verdict in ("move", "join"):
                    # B424: a move that took the switch's way joins as a switch does (the pads re-aimed, the held
                    # stream left for the warm start); absent the three lines: today's join
                    _mj_id = (_move_fast.fast_join(getattr(self, "_switch", None), cast_caller)
                              if verdict == "join" and _move_fast is not None else None)
                    if _mj_id:
                        _mj_t0 = time.monotonic()
                        _joined = self._cast_join(cast_caller, requested_id, client_ip, owns_now=False, reaim=True)
                        _move_fast.joined(self._switch, _mj_id)
                        _parts, self._switch.join_parts = self._switch.join_parts, {}
                        self._recovery._log("switch", step="move_join", request=_mj_id, ok=True,
                                            ms=int((time.monotonic() - _mj_t0) * 1000), **_parts)
                        return _joined
                    return self._cast_join(cast_caller, requested_id, client_ip, owns_now=verdict == "move")
            if live and requested_id and live.get("game_id") != requested_id:
                self._end_live_session()

            # PRIVYHUB_A8_PATCH_02B_CONTROLLER_PREFLIGHT_ORDER_V1
            try:
                self._native_stream.ensure_game_controller(client_ip)
            except Exception as exc:
                try:
                    self._native_stream.end_game_session()
                except Exception:
                    pass
                raise RuntimeError(
                    "Unable to establish game controller before launch: "
                    f"{exc}"
                ) from exc

            try:
                payload = self.handle_post(action, raw_query)
            except Exception as exc:
                try:
                    self._native_stream.end_game_session()
                except Exception:
                    pass
                # B336 (PRIVYHUB_CAST=1): the manager's own line never reaches a screen; absent: today's raise
                if cast_caller is not None and _cast.MANAGER_BUSY in str(exc):
                    raise RuntimeError(_cast.BUSY_WORDS) from exc
                raise

            if not payload.get("active", False):
                try:
                    self._native_stream.end_game_session()
                except Exception:
                    pass
                return payload

            if payload.get("active", False):
                try:
                    paused = self._emulator.pause()
                except Exception as exc:
                    try:
                        self._emulator.stop()
                    finally:
                        try:
                            self._native_stream.end_game_session()
                        except Exception:
                            pass
                    raise RuntimeError(f"Unable to establish paused game session: {exc}") from exc
                # B334 (PRIVYHUB_CAST=1): a PS2 game paused before PCSX2 could answer is waited for inside the start, so
                # Continue's load finds it ready; absent: today
                if _cast is not None and hasattr(self._emulator, "ps2_await_ready"):
                    _t0 = time.monotonic()
                    ready = self._emulator.ps2_await_ready()
                    if ready is not None:
                        payload["ps2_ready"] = ready
                        self._recovery._log("ps2_start_wait", ready=ready, seconds=round(time.monotonic() - _t0, 1))
                payload["paused"] = bool(paused.get("paused", False))
                payload["game_session"] = paused
                payload["native_stream"] = self._native_stream.status()
                if cast_caller is not None:   # B332: this device owns it now
                    self._cast_broker.on_launched(cast_caller, requested_id)

                # A successful paused handoff is the point at which a game
                # counts as played. Library-history failure must never tear
                # down an otherwise healthy game session.
                try:
                    launched_game_id = self._first(
                        query,
                        "id",
                    ).strip()

                    if launched_game_id:
                        launched_game = (
                            self._find_game_by_id(
                                launched_game_id
                            )
                        )

                        payload["library"] = (
                            self._record_game_launch(
                                launched_game
                            )
                        )

                except Exception as exc:
                    payload["library_warning"] = (
                        "Game launched, but library history could not "
                        f"be updated: {exc}"
                    )

            return payload

        if action == "c3-actuator-continuity-cycle":
            # Development diagnostic: never expose a remotely triggerable
            # encoder-cycle primitive. The probe tool calls only from loopback.
            if client_ip not in {
                "127.0.0.1",
                "::1",
            }:
                raise RuntimeError(
                    "C3 actuator continuity diagnostic is loopback-only"
                )

            try:
                return (
                    self._native_stream
                    .diagnostic_c3_actuator_continuity_cycle()
                )
            except NativeStreamError as exc:
                raise RuntimeError(
                    str(exc)
                ) from exc

        if action == "c3-fixed-bitrate-6000-cycle":
            # Development characterization only. Never expose a remotely
            # triggerable bitrate-change primitive.
            if client_ip not in {
                "127.0.0.1",
                "::1",
            }:
                raise RuntimeError(
                    "C3 fixed-bitrate characterization is loopback-only"
                )

            try:
                return (
                    self._native_stream
                    .diagnostic_c3_fixed_bitrate_6000_cycle()
                )
            except NativeStreamError as exc:
                raise RuntimeError(
                    str(exc)
                ) from exc

        if action == "c3-fixed-bitrate-5000-cycle":
            # Development characterization only. Never expose a remotely
            # triggerable bitrate-change primitive.
            if client_ip not in {
                "127.0.0.1",
                "::1",
            }:
                raise RuntimeError(
                    "C3 fixed-bitrate characterization is loopback-only"
                )

            try:
                return (
                    self._native_stream
                    .diagnostic_c3_fixed_bitrate_5000_cycle()
                )
            except NativeStreamError as exc:
                raise RuntimeError(
                    str(exc)
                ) from exc

        if action == "c3-fixed-bitrate-5500-cycle":
            # Development characterization only. Never expose a remotely
            # triggerable bitrate-change primitive.
            if client_ip not in {
                "127.0.0.1",
                "::1",
            }:
                raise RuntimeError(
                    "C3 fixed-bitrate characterization is loopback-only"
                )

            try:
                return (
                    self._native_stream
                    .diagnostic_c3_fixed_bitrate_5500_cycle()
                )
            except NativeStreamError as exc:
                raise RuntimeError(
                    str(exc)
                ) from exc

        if action == "c3-recovery-restart":
            # C3-F1 diagnostic: the exact callable link-drop recovery uses,
            # without the loss that normally triggers it. Loopback-only.
            if client_ip not in {
                "127.0.0.1",
                "::1",
            }:
                raise RuntimeError(
                    "C3 recovery restart diagnostic is loopback-only"
                )

            try:
                return (
                    self._native_stream
                    .recovery_restart_encoder()
                )
            except NativeStreamError as exc:
                raise RuntimeError(
                    str(exc)
                ) from exc

        if action == "c3-validated-bitrate-transition":
            # Diagnostic-only actuator surface. Never expose bitrate actuation
            # to non-loopback callers before the C3 controller owns policy.
            if client_ip not in {
                "127.0.0.1",
                "::1",
            }:
                raise RuntimeError(
                    "C3 validated bitrate transition is loopback-only"
                )

            target = self._parse_int(
                self._first(
                    query,
                    "target",
                ),
                0,
            )

            if target not in {
                5000,
                5500,
                6000,
                7000,
            }:
                raise ValueError(
                    "target must be one of 5000, 5500, 6000, or 7000"
                )

            try:
                return (
                    self._native_stream
                    .diagnostic_c3_validated_bitrate_transition(
                        target
                    )
                )
            except NativeStreamError as exc:
                raise RuntimeError(
                    str(exc)
                ) from exc

        # D-BASE-R2 piece 2: trace only. The client posts this every two
        # seconds while a session is open; a stall that never ends simply
        # stops posting, and the gap in the log is the evidence. Nothing
        # acts on it here — automatic recovery is a separate item and is not
        # authorized. Unknown query keys are ignored, not recorded.
        if action == "native-stream-heartbeat":
            # B1: the shim's uplink blackout -- this heartbeat never arrived
            if _impairment_uplink is not None and _impairment_uplink.drop("heartbeat"):
                return {"plugin": self.PLUGIN_ID, "ok": False, "impairment": "uplink_blackout"}
            values = {}

            for field in (
                "sequence",
                "interval_ms",
                "last_output_age_ms",
                "rendered_frames",
                "queued_frames",
                "rx_packets",
                "elapsed_ms",
                # D-BASE-R5: the receiver's cumulative loss counters,
                # passed straight through. Each is optional so an older
                # client simply records nothing for it.
                "lost_packets",
                "lost_packets_in_resyncs",
                "forward_gap_events",
                "max_forward_gap_packets",
                "stream_resyncs",
                "fec_recovered_packets",
                "fec_unrecoverable_groups",
                # B310 (queue CO): the decoder's late frames and its queue's overflows, same rule
                "stale_output_drops",
                "queue_overflow_drops",
                # D-BASE-P7: the audio counters, same rule — optional, so
                # an older client records nothing for them. This list is
                # the whitelist: a key the client sends but that is not
                # named here is silently dropped, which is exactly how the
                # first P7 build came back with no audio fields at all.
                "audio_prolonged_starvation_events",
                "audio_lost_packets",
                "audio_rx_packets",
                "audio_concealed_underruns",
                "audio_concealed_loss_packets",
                "audio_underruns",
                "audio_queue_depth",
                "audio_queue_ms",
                "audio_max_arrival_gap_ms",
                "audio_session_max_arrival_gap_ms",
            ):
                if field not in query:
                    continue

                values[field] = self._parse_int(
                    self._first(query, field),
                    -1,
                )

            # D-BASE-T1: the onn's thermal fields, each optional and each
            # kept in its own type. A device that does not report one sends
            # nothing for it, and nothing is recorded for it.
            thermal_status = self._first(
                query,
                "thermal_status",
            ).strip()

            if thermal_status:
                values["thermal_status"] = self._parse_int(
                    thermal_status,
                    -1,
                )

            thermal_headroom = self._first(
                query,
                "thermal_headroom",
            ).strip()

            if thermal_headroom:
                try:
                    values["thermal_headroom"] = float(
                        thermal_headroom
                    )
                except (TypeError, ValueError):
                    pass

            thermal_zones = self._first(
                query,
                "thermal_zones_c",
            ).strip()

            if thermal_zones:
                values["thermal_zones_c"] = thermal_zones[:512]

            # B3: the client's Wi-Fi link fields (ints), when the flag is set
            if _LINK_FIELDS is not None:
                for field in _LINK_FIELDS:
                    if field in query:
                        values[field] = self._parse_int(self._first(query, field), -1)

            # B14: the client's link notice (bits), with the link report's flag
            if _link_notice is not None and "link_notice" in query:
                values["link_notice"] = self._parse_int(self._first(query, "link_notice"), 0)

            # B10: the client's loss-guard counters (ints), when the flag is set
            if _LOSS_GUARD_FIELDS is not None:
                for field in _LOSS_GUARD_FIELDS:
                    if field in query:
                        values[field] = self._parse_int(self._first(query, field), -1)

            # B34: the client's stable slot map (only a client with debug.privyhub.pad_slots=stable sends it)
            if "pad_slots" in query:
                import pad_slots as _pad_slots
                if getattr(self, "_pad_slots_log", None) is None:
                    self._pad_slots_log = _pad_slots.SlotsLog()
                self._pad_slots_log.heartbeat(self._recovery, self._first(query, "pad_slots"), values,
                                              _pad_slots.updates_by_player(self._native_stream._session_io.controller),
                                              # B41: the prompt's claims (only a client with player_prompt=1 sends them)
                                              claims=self._first(query, "pad_claims") if "pad_claims" in query else None,
                                              # B46: the chooser's pick (only a client that picked sends it)
                                              **({"players_chosen": _pad_slots.parse_chosen(self._first(query, "players_chosen"))}
                                                 if "players_chosen" in query else {}),
                                              # B54: hold-to-join's count (only a hold-to-join client sends it)
                                              **({"players_joined": _pad_slots.parse_joined(self._first(query, "players_joined"))}
                                                 if "players_joined" in query else {}))

            if not values:
                raise ValueError(
                    "Missing native stream heartbeat fields"
                )
            # B238: the app's build and device, each checked (an older app sends none: no key, as today)
            from games.native_stream_heartbeat import identity_values as _identity_values
            values.update(_identity_values(lambda k: self._first(query, k) if k in query else ""))
            # B243: the frames shown in the window (PRIVYHUB_SHOWN_PACE=1 only; absent = today: nothing)
            # B247: the display's active mode (an older app sends none: no key)
            from games.native_stream_heartbeat import display_values as _display_values
            values.update(_display_values(lambda k: self._first(query, k) if k in query else ""))
            from games.native_stream_heartbeat import shown_pace_values as _shown_pace_values
            values.update(_shown_pace_values(lambda k: self._first(query, k) if k in query else ""))
            # B246: the onn sampler sees the heartbeat (two assignments; its own thread does the adb reads)
            if _onn_background is not None and (os.environ.get("PRIVYHUB_ONN_SAMPLER") or "").strip() == "1":
                if getattr(self, "_onn_sampler", None) is None:
                    self._onn_sampler = _onn_background.Sampler(self.PROJECT_ROOT / "logs" / "games" / "onn_samples.jsonl")
                self._onn_sampler.note_heartbeat(values)
            # B266: the trial learns the app's class and the drawn stream's last heartbeat; its arm in the row
            if _home_trial is not None:
                _ht = self._home_trial_obj()
                _ht.note_device(client_ip, values.get("device_class"))
                _ht.note_alive(client_ip)
                values.update(_ht.heartbeat_values(client_ip))
            # B49: every heartbeat row of a PS2 session says so (absent: never set)
            if _ps2_session is not None and _ps2_session.active(self._emulator):
                values["ps2_mode"] = True
            # B69: and of a GameCube session (absent: never set)
            if _gc_session is not None and _gc_session.active(self._emulator):
                values["gc_mode"] = True
            # B71: and a multi-disc session's discs / disc (absent on every other session)
            disc_session = getattr(self._emulator, "_disc_session", None)
            if isinstance(disc_session, dict):
                values["discs"] = disc_session.get("discs")
                values["disc"] = disc_session.get("disc")

            result = append_native_stream_heartbeat(
                self.PROJECT_ROOT,
                values,
            )

            # B14: a transition of the client's link notice, in the recovery log (the user was told)
            if _link_notice is not None and "link_notice" in values:
                self._link_notice_log.note(self._recovery, values["link_notice"], values)

            # B32: the client's surface_lost row (only a debug.privyhub.surface_hold client sends it; no key = today)
            if "surface_lost" in query:
                import surface_lost_row as _surface_lost_row
                _surface_lost_row.note(self._recovery, self._first(query, "surface_lost"), values.get("sequence"))

            # D-BASE-R3 reads it; D-BASE-R2 only recorded it.
            heartbeat = result.get("heartbeat")

            if isinstance(heartbeat, dict):
                self._recovery.note_heartbeat(heartbeat)

            return {
                "plugin": self.PLUGIN_ID,
                **result,
            }

        # D-BASE-R3: the client's own desync detector. Best-effort and
        # one-shot per episode by design; the host treats it exactly like
        # controller silence.
        if action == "native-stream-desync":
            # B1b: the shim's uplink blackout -- this desync never arrived (the client does not retry it)
            if _impairment_uplink is not None and _impairment_uplink.drop("desync"):
                return {"plugin": self.PLUGIN_ID, "ok": False, "impairment": "uplink_blackout"}
            reason = self._first(
                query,
                "reason",
            ).strip() or "output_silence"

            age_ms = self._parse_int(
                self._first(query, "age_ms"),
                -1,
            )

            # B115: a party mini game's planned switch: the client's desync accepted, not acted on
            planned = getattr(self._recovery, "_planned_switch", None) if _party_minigame is not None else None
            if planned is None or not planned.swallow("desync"):
                self._recovery.note_client_desync(
                    reason,
                    float(age_ms),
                )

            return {
                "ok": True,
                "plugin": self.PLUGIN_ID,
                "accepted": True,
                "recovery": self._recovery.status(),
            }

        if action == "recovery-resume":
            return self._recovery_resume_fresh(client_ip)

        if action == "recovery-copy":
            slot = self._parse_int(
                self._first(query, "slot"),
                0,
            )
            replace = self._first(
                query,
                "replace",
            ).strip().casefold() in (
                "1",
                "true",
                "yes",
            )
            return self._recovery_copy_and_launch(
                slot,
                replace,
                client_ip,
            )

        if action == "recovery-discard":
            payload = self._emulator.discard_recovery_state()
            return {
                "ok": True,
                "plugin": self.PLUGIN_ID,
                **payload,
            }

        if action == "native-stream-start":
            # B17: a guarded client restart ends the old session here, in the same request, before the new start (the
            # stop's bookkeeping; the start's own _stop_locked() ends the stream). Absent: today.
            guard_end = self._first(query, "guard_end") == "1"
            if guard_end:
                self._recovery.session_ended()
                self._adaptive_bitrate_session_ended()
            # B362: under PRIVYHUB_SWITCH_WARM a switch's device reads the pause's status while the kept save runs
            # (the emulator's own status waits on its lock, which the save holds: B357's finding); else today's read
            _rm_t0 = time.monotonic()   # B393 (PRIVYHUB_ROWS_MORE only: read below)
            _warm_status = (self._switch.join_status(_cast.current_caller())
                            if self._switch_warm() is not None else None)
            game_status = _warm_status if _warm_status is not None else self._emulator.status()
            _rm_t1 = time.monotonic()
            if not game_status.get("active", False):
                raise RuntimeError("Launch a game before starting Native Video Alpha.")
            # B246: the quiet stop on the onn (PRIVYHUB_ONN_QUIET=1 and a non-empty local list; its own thread)
            if _onn_background is not None and _onn_quiet:
                _onn_background.quiet_in_background(self.PROJECT_ROOT / "data" / "onn_quiet_packages.txt",
                                                    self.PROJECT_ROOT / "logs" / "games" / "onn_quiet.jsonl")
            port = self._parse_int(self._first(query, "port"), NativeStreamManager.DEFAULT_PORT)
            # B266: the home trial's draw for this stream, its row first, the relay's scheme set before the start
            if _home_trial is not None:
                _ht = self._home_trial_obj()
                self._recovery._log("home_trial", **_ht.on_stream_start(client_ip))
                _relay = getattr(self._native_stream, "_fec_relay", None)
                if _relay is not None:
                    _relay.trial_scheme = _ht.scheme()
            # D-BASE-R3: a client re-entering the stream during a recovery is
            # expected, not an error. The game is already paused in that
            # state, so the pause below is skipped and the gate below still
            # owns the resume.
            if _dscp is not None:   # B275: this stream's marks only (absent: nothing)
                _dscp.clear()
            if _capture_source_rate is not None:   # B276: this stream's capture rate (absent: nothing)
                _kind = getattr(self._emulator, "_launch_kind", None)
                _rate = _capture_source_rate.rate_for(_kind)
                self._native_stream._source_rate = _rate
                self._recovery._log("capture_source_rate", **_capture_source_rate.row(_rate, _kind))
            self._recovery.note_stream_start()
            # B23: this session's thresholds by its path class (absent: today's)
            if _link_recovery_wan is not None and getattr(self, "_link_recovery_wan", None) is not None:
                self._link_recovery_wan.note_stream_start(client_ip)
            # B28: this session's WAN lines by its path class, before the start (absent: today's)
            if _remote_umbrella is not None and getattr(self, "_remote_umbrella", None) is not None:
                self._remote_umbrella.note_stream_start(client_ip)
            # B34: the client's stable slot map at this start (only a client with pad_slots=stable sends it)
            if "pad_slots" in query:
                import pad_slots as _pad_slots
                if getattr(self, "_pad_slots_log", None) is None:
                    self._pad_slots_log = _pad_slots.SlotsLog()
                self._pad_slots_log.start(self._recovery, self._first(query, "pad_slots"),
                                          # B41: the prompt's claims (only a client with player_prompt=1 sends them)
                                          claims=self._first(query, "pad_claims") if "pad_claims" in query else None,
                                          # B46: the chooser's pick (only a client that picked sends it)
                                          **({"players_chosen": _pad_slots.parse_chosen(self._first(query, "players_chosen"))}
                                             if "players_chosen" in query else {}),
                                          # B54: hold-to-join's count (only a hold-to-join client sends it)
                                          **({"players_joined": _pad_slots.parse_joined(self._first(query, "players_joined"))}
                                             if "players_joined" in query else {}))
                # B38: count only the slots whose state changes (a stable-slot client's key turns it on)
                _pad_slots.enable_changes(getattr(getattr(self._native_stream, "_session_io", None), "controller", None))
            _rm_parts = None
            if _rows_more is not None:   # B393: the stream's own parts (stop, spawn, check) into this dict
                _rm_parts = {}
                try:
                    self._native_stream.start_parts = _rm_parts
                except Exception:
                    _rm_parts = None
            _rm_t2 = _rm_t3 = None
            try:
                if not game_status.get("paused", False):
                    try:
                        game_status = self._emulator.pause()
                    except EmulatorError as exc:
                        raise RuntimeError(
                            f"Unable to pause game for stream stabilization: {exc}"
                        ) from exc

                    if not game_status.get("paused", False):
                        raise RuntimeError(
                            "Game did not remain paused for stream stabilization."
                        )

                _rm_t2 = time.monotonic()
                # B22: a guarded restart on a running stream answers before the old teardown (absent: today's start)
                if _restart_fast is not None and guard_end and _restart_fast.RestartFast.eligible(self._native_stream):
                    payload = self._restart_fast.start(
                        self._native_stream,
                        client_ip=client_ip,
                        port=port,
                        managed_process_id=game_status.get("pid"),
                    )
                elif self._switch_warm() is not None:
                    # B362 (PRIVYHUB_SWITCH_WARM=1): a switch's held stream re-aimed at this device, else today's start
                    _gs = game_status
                    payload = self._switch_warm().start(
                        self._native_stream, client_ip, port, _gs.get("pid"),
                        fresh=lambda: self._native_stream.start(client_ip=client_ip, port=port,
                                                                managed_process_id=_gs.get("pid")))
                else:
                    payload = self._native_stream.start(
                        client_ip=client_ip,
                        port=port,
                        managed_process_id=game_status.get("pid"),
                    )
                self._recovery_start_args = {
                    "client_ip": client_ip,
                    "port": port,
                }
                if _rows_more is not None:   # B393: the start's steps, in ms
                    _rm_t3 = time.monotonic()
                    _rows_more.start_steps_row(self._recovery._log, int((_rm_t1 - _rm_t0) * 1000),
                                               int((_rm_t2 - _rm_t1) * 1000), int((_rm_t3 - _rm_t2) * 1000),
                                               _rm_parts, True, "warm" if self._switch_warm() is not None else
                                               ("restart_fast" if guard_end and _restart_fast is not None else "fresh"))
                # B275: the marks asked and read back so far (the video's at the relay's start; the pad's and the
                # audio's as their sockets open), never the address (absent: no row)
                if _dscp is not None:
                    self._recovery._log("dscp", **_dscp.status()["dscp"])
                # G5-S3: the session's routing class for the ladder's context, only with
                # PRIVYHUB_REMOTE_LADDER=1 (the class is kept, never the address).
                if adaptive_bitrate_live.REMOTE_LADDER is not None:
                    adaptive_bitrate_live.REMOTE_LADDER.note_stream_start(client_ip)
                payload["game_session"] = game_status
                payload["paused"] = True
                payload["stabilization_required"] = True
                # D-BASE-P8, diagnostic only: the client's heartbeat
                # interval, read once per stream start. Unset means the
                # 2,000 ms default; the heartbeat can be slowed, never
                # disabled (link-drop recovery reads it).
                payload["heartbeat_interval_ms"] = (
                    self._diagnostic_heartbeat_interval_ms()
                )
                # B16: the client's ready as soon as it has a decodable frame, only with B12's owner wired (absent:
                # no key)
                if getattr(self._recovery, "_stall_owner", None) is not None:
                    payload["stall_resume"] = self._recovery._stall_owner.client_hint()
                # B17: the guarded client's end acknowledged (absent: no key)
                if guard_end:
                    payload["guard_end"] = True
                # B49: a PS2 session: no save states (the four behaviours off), said in the response and a row
                if _ps2_session is not None and _ps2_session.active(self._emulator):
                    payload["ps2_mode"] = True
                    # B51: SAVE / LOAD go through PINE; B55: so do the automatic ones (`pine`), only the rewind is off
                    self._recovery._log("ps2_session", ps2_mode=True, savestates="pine", ps2_states="pine",
                                        pine=list(_ps2_session.PINE_BEHAVIOURS),
                                        off=list(_ps2_session.OFF_BEHAVIOURS))
                # B69: a GameCube session: the states by Dolphin's hotkeys, said in the response and a row (with the
                # pads Dolphin's log has added so far)
                if _gc_session is not None and _gc_session.active(self._emulator):
                    payload["gc_mode"] = True
                    sess = getattr(self._emulator, "_gc", None)
                    try:
                        pads = sess.note_pads() if sess is not None else None
                    except Exception:
                        pads = None
                    self._recovery._log("gc_session", gc_mode=True, gc_states="hotkey",
                                        live=list(_gc_session.LIVE_BEHAVIOURS), off=list(_gc_session.OFF_BEHAVIOURS),
                                        pads=pads)
                # B108: the board game: no save states, its own pause, said in the response and a row
                if _party_session is not None and _party_session.active(self._emulator):
                    payload["party_mode"] = True
                    self._recovery._log("party_session", party_mode=True, states="none", pause="board_key",
                                        quit="board_key")
                # B41: the title's player count for the client's prompt (only a client with player_prompt=1 asks)
                if self._first(query, "player_prompt") == "1":
                    import player_count as _player_count
                    payload.update(_player_count.for_start(self, game_status))
                    # B46: the session's ports as the launch set them (the chooser caps its claims by them)
                    import players_session as _players_session
                    payload.update(_players_session.ports_set(self._emulator, game_status))
                return payload
            except NativeStreamError as exc:
                raise RuntimeError(str(exc)) from exc
            except EmulatorError as exc:
                try:
                    self._native_stream.stop()
                except Exception:
                    pass
                raise RuntimeError(f"Native stream started but game resume failed: {exc}") from exc

        if action == "native-stream-ready":
            # B367 (PRIVYHUB_SWITCH_WARM only): while a warm join's step down holds the stream's lock, the start's own
            # answer (absent: the stream's status, as tonight)
            _stepping = self._switch_warm().stepping_status() if self._switch_warm() is not None else None
            stream_status = _stepping if _stepping is not None else self._native_stream.status()
            if not stream_status.get("active", False):
                raise RuntimeError(
                    "Native stream is not active; gameplay remains paused."
                )
            # B357: a switch's device is never resumed before the kept save beside it ends (SAVE_ASIDE only)
            if _switch is not None and getattr(self, "_switch", None) is not None and self._switch.save_aside:
                self._switch.before_resume(_cast.current_caller())

            # B8: a ready while a hold's stall-owned pause stands: the hold's rewind and resume first (the core paused)
            if _hold_ownership is not None and self._recovery._input_hold_b8 is not None:
                self._recovery._input_hold_b8.ready_resume(self._recovery)
            # B12: a ready while a stall-owned pause stands: the stall's load and resume first (the core paused)
            if _stall_owner is not None and self._recovery._stall_owner is not None:
                self._recovery._stall_owner.ready_resume(self._recovery)

            game_status = self._emulator.status()
            if not game_status.get("active", False):
                raise RuntimeError(
                    "Game session is not active."
                )

            if game_status.get("paused", False):
                try:
                    game_status = self._emulator.resume()
                except EmulatorError as exc:
                    raise RuntimeError(
                        f"Unable to release stabilized gameplay: {exc}"
                    ) from exc

            if game_status.get("paused", False):
                raise RuntimeError(
                    "Game remained paused after stabilization release."
                )

            # D-BASE-R3: the same gate serves startup and recovery; this is
            # where the host learns which one just happened.
            released = self._recovery.note_gameplay_released()
            # B332: a move's second device has its picture up: it owns the game; the move's recovery save goes
            cast_ready = None
            if _cast is not None and getattr(self, "_cast_broker", None) is not None:
                discard = self._emulator.discard_recovery_state
                # B389 (PRIVYHUB_SWITCH_SAVE_ASIDE only): a switch's own kept save is discarded from its own place
                if (_switch is not None and getattr(self, "_switch", None) is not None
                        and getattr(self._switch, "save_aside", False)):
                    discard = self._switch.ready_discard(_cast.current_caller(), discard)
                cast_ready = self._cast_broker.on_ready(_cast.current_caller(), discard)
            # C3-L4-L1: a session that starts starts at 7000 with no history.
            if not released.get("recovered", False):
                self._adaptive_bitrate_session_ended()
            if self._switch_warm() is not None:   # B367: a warm join's step up, once the game resumed (absent: none)
                self._switch_warm().resumed()

            return {
                "ready": True,
                "released": True,
                "paused": False,
                "game_session": game_status,
                "native_stream": stream_status,
                "recovered": bool(released.get("recovered", False)),
                "recovery": self._recovery.status(),
                **({"cast_move": cast_ready} if cast_ready else {}),
            }

        # B54: a hold-to-join client's third pad: the same title relaunched with the multitap at once (no request =
        # nothing runs)
        if action == "native-stream-relaunch-ports":
            import relaunch_ports as _relaunch_ports
            import players_session as _players_session
            target = self._parse_int(self._first(query, "players"), 0)
            joined = (_players_session.parse_joined(self._first(query, "players_joined"))
                      if "players_joined" in query else None)
            try:
                result = _relaunch_ports.run(self, target, joined)
            except _relaunch_ports.RelaunchRefused as exc:
                self._recovery._log("relaunch_ports", ok=False, refused=str(exc)[:200], players=target,
                                    players_joined=joined)
                return {"plugin": self.PLUGIN_ID, "ok": False, "refused": str(exc),
                        **_players_session.ports_set(self._emulator, self._emulator.status())}
            return {"plugin": self.PLUGIN_ID, **result}

        if action == "native-stream-stop":
            self._recovery.session_ended()
            self._adaptive_bitrate_session_ended()
            game_status = self._emulator.status()
            if game_status.get("active", False) and not game_status.get("paused", False):
                try:
                    paused = self._emulator.pause()
                except EmulatorError as exc:
                    try:
                        self._emulator.stop()
                    finally:
                        try:
                            self._native_stream.end_game_session()
                        except Exception:
                            pass
                    raise RuntimeError(
                        f"Unable to pause game while leaving fullscreen; the game was stopped instead: {exc}"
                    ) from exc
            else:
                paused = game_status
            # B424: the owner going to its menu while another device can take the game: the stream held warm (the
            # three switch lines only; absent, or no device able to take it: today's stop)
            if _move_fast is not None and _cast is not None:
                _held = _move_fast.menu_hold(getattr(self, "_switch", None), self._native_stream,
                                             _cast.current_caller(), paused)
                if _held is not None:
                    _held["game_session"] = paused
                    _held["paused"] = bool(paused.get("paused", False))
                    return _held
            try:
                payload = self._native_stream.stop()
                payload["game_session"] = paused
                payload["paused"] = bool(paused.get("paused", False))
                return payload
            except NativeStreamError as exc:
                raise RuntimeError(str(exc)) from exc

        # B101: start a timed contest (PRIVYHUB_H7=1 only)
        if action == "h7-contest" and _h7_contest is not None:
            return self._h7_contest_runner().start(self._first(parse_qs(raw_query), "seconds"))

        # B103: the mini game's start — B101's load step alone, then the watcher (PRIVYHUB_H7=1 only)
        if action == "h7-start" and _h7_minigame is not None:
            q = parse_qs(raw_query)
            # B112: ?bench=1 — no stream check, for a loopback caller while no client's stream is up (absent: today)
            if "bench" in q:
                if self._first(q, "bench") != "1":
                    raise ValueError("bench is 1")
                if str(client_ip or "") not in _h7_minigame.LOOPBACK:
                    raise ValueError(_h7_minigame.BENCH_LOOPBACK)
                return self._h7_minigame_runner().start(self._first(q, "load"), self._first(q, "keep"), bench=True)
            return self._h7_minigame_runner().start(self._first(q, "load"), self._first(q, "keep"))

        # B112: the running game's pause released with no stream (PRIVYHUB_H7=1, loopback, no client's stream up)
        if action == "bench-release" and _h7_minigame is not None:
            return self._h7_minigame_runner().bench_release(client_ip)

        # B110: a party mini game started / ended by the board (PRIVYHUB_PARTY=1 and PRIVYHUB_H7=1 only)
        if action == "party-minigame-start" and _party_minigame is not None:
            q = parse_qs(raw_query)
            bench = False
            if "bench" in q:                             # B112: the mini game with no stream (loopback, none up)
                if self._first(q, "bench") != "1":
                    raise ValueError("bench is 1")
                if str(client_ip or "") not in _h7_minigame.LOOPBACK:
                    raise ValueError(_h7_minigame.BENCH_LOOPBACK)
                if self._native_stream.status().get("active"):
                    raise ValueError(_h7_minigame.BENCH_STREAM_UP)
                bench = True
            hold = False
            if "hold" in q:                              # B133: prepared behind the board, handed over on the go
                if self._first(q, "hold") != "1":
                    raise ValueError("hold is 1")
                hold = True
            if hold:
                return self._party_minigame_runner().start(self._first(q, "id"), self._first(q, "seats"), bench=bench,
                                                           hold=True)
            return self._party_minigame_runner().start(self._first(q, "id"), self._first(q, "seats"), bench=bench)
        # B133 / B134: the board's go for a held start (practice=1: a practice)
        if action == "party-minigame-go" and _party_minigame is not None:
            return self._party_minigame_runner().go(self._first(parse_qs(raw_query), "practice"))
        if action == "party-minigame-end" and _party_minigame is not None:
            return self._party_minigame_runner().end(by="board")
        # B162: the add-a-game tool's solo — one title listed for its player count (loopback; memory only)
        if action == "party-minigame-only" and _party_minigame is not None:
            if str(client_ip or "") not in _h7_minigame.LOOPBACK:
                raise ValueError(_h7_minigame.BENCH_LOOPBACK)
            q = parse_qs(raw_query)
            return self._party_minigame_runner().set_only(self._first(q, "game"), self._first(q, "clear"))

        # B105: the mini game's watch ended by a call, the game untouched (PRIVYHUB_H7=1 only)
        if action == "h7-stop" and _h7_minigame is not None:
            return self._h7_minigame_runner().stop()

        return self.handle_post(action, raw_query)

    # B332 (PRIVYHUB_CAST=1 only) ------------------------------------------------------------------------------
    CAST_ACTIONS = frozenset({"cast-poll", "cast-targets", "cast-request", "cast-answer", "cast-result",
                              "cast-move", "cast-status"})

    def _cast_action(self, action: str, query: dict[str, list[str]]) -> dict[str, Any]:
        broker = self._cast_broker
        caller = _cast.current_caller()
        q = lambda key: self._first(query, key).strip()   # noqa: E731
        if action == "cast-poll":
            return broker.poll(caller, q("class"), q("menu") == "1", q("takes") == "1")
        if action == "cast-targets":
            return broker.targets(caller, q("class") or None)
        if action == "cast-status":
            return broker.notice(caller)
        if action == "cast-answer":
            return broker.answer(caller, q("request"), q("answer"), q("text"))
        if action == "cast-result":
            return broker.result(caller, q("request"))
        if action == "cast-request":
            game_id = q("id")
            if not game_id:
                raise ValueError("Missing game id")
            game = self._find_game_by_id(game_id)
            live = self._live_session()
            return broker.request_cast(caller, q("target"), game_id, str(game.get("title") or "the game"),
                                       q("take_over") == "1", (live or {}).get("game_id"),
                                       self._end_live_session)
        if action == "cast-move":
            return broker.move(caller, q("target"), self._live_session(), self._cast_pause_keep_and_stop)
        raise ValueError(f"Unknown cast action: {action}")

    def _cast_stop_stream(self) -> dict[str, Any]:
        """The stream leaves the first device; the game stays, paused (native-stream-stop's own steps)."""
        self._recovery.session_ended()
        self._adaptive_bitrate_session_ended()
        status = self._emulator.status()
        if status.get("active", False) and not status.get("paused", False):
            status = self._emulator.pause()
        try:
            self._native_stream.stop()
        except Exception:
            pass
        return status

    def _rows_more_stream_running(self) -> bool | None:
        """B393: whether a stream is running now (for `move_left`); None when it cannot be read."""
        try:
            return bool((self._native_stream.status() or {}).get("active"))
        except Exception:
            return None

    def _cast_pause_keep_and_stop(self) -> dict[str, Any]:
        """A move: paused, the hub's own recovery save (as a stall keeps one; never a user slot), the stream down."""
        self._recovery.session_ended()
        self._adaptive_bitrate_session_ended()
        status = self._emulator.status()
        if status.get("active", False) and not status.get("paused", False):
            self._emulator.pause()
        kept = self._emulator.save_recovery_state()
        try:
            self._native_stream.stop()
        except Exception:
            pass
        return kept

    def _cast_pause_keep_aside_and_stop(self) -> dict[str, Any]:
        """B401 (PRIVYHUB_SWITCH_SAVE_ASIDE=1 only): a move as `_cast_pause_keep_and_stop`, its kept save in the
        switch's own place (`save_switch_state`); the recovery index and its files untouched."""
        self._recovery.session_ended()
        self._adaptive_bitrate_session_ended()
        status = self._emulator.status()
        if status.get("active", False) and not status.get("paused", False):
            self._emulator.pause()
        kept = self._emulator.save_switch_state()
        try:
            self._native_stream.stop()
        except Exception:
            pass
        return kept

    def _cast_pause_and_stop(self) -> dict[str, Any]:
        """B357 (PRIVYHUB_SWITCH_SAVE_ASIDE=1 only): a switch's pause and the stream down, the kept save left to run
        beside it (`switch.Switch._keep_aside`). Answers the status the pause left."""
        t0 = time.monotonic()
        self._recovery.session_ended()
        self._adaptive_bitrate_session_ended()
        t1 = time.monotonic()
        status = self._emulator.status()
        if status.get("active", False) and not status.get("paused", False):
            status = self._emulator.pause()
        t2 = time.monotonic()
        # B360: the first device's stream down with B153's kill at once (before: SIGTERM and a wait — the old sound's
        # capture ran out its 2-s wait in the 2.6-2.8-s cases). B362: under PRIVYHUB_SWITCH_WARM the stream is held
        # (its packets stopped, the capture and encoder running) for the re-aim at the join.
        warm = getattr(self._switch, "warm", None) if getattr(self, "_switch", None) is not None else None
        held = False
        if warm is not None:
            held = warm.hold(self._native_stream, status)
        if not held:
            try:
                try:
                    self._native_stream.stop(fast=True)
                except TypeError:                     # a stream object without B360's `fast` (a stand-in)
                    self._native_stream.stop()
            except Exception:
                pass
        t3 = time.monotonic()
        if getattr(self, "_switch", None) is not None:   # the parts, on the switch's own `switch_paused` row
            self._switch.pause_parts = {"ended_ms": int((t1 - t0) * 1000), "pause_ms": int((t2 - t1) * 1000),
                                        "stop_ms": int((t3 - t2) * 1000), "stream": "held" if held else "stopped_fast"}
        return status

    def _switch_warm(self) -> Any:
        """B362: the warm stream's object, only with PRIVYHUB_SWITCH_WARM (and SAVE_ASIDE); else None (today)."""
        if _switch is None or getattr(self, "_switch", None) is None:
            return None
        return getattr(self._switch, "warm", None)

    def _cast_join(self, caller: Any, game_id: str, client_ip: str, owns_now: bool,
                   reaim: bool = False) -> dict[str, Any]:
        """B336: a move's device "launching" the moved game joins the kept, paused game: its own pads for the
        controller, the paused handoff answered as a launch's, nothing started, restarted or loaded. Its stream start
        and `native-stream-ready` then resume it (the move done there). `reaim` (B361, the switch's one call only):
        the running pads re-aimed at this device, and each part of the join timed (on the `switch_one_call` row)."""
        t0 = time.monotonic()
        # B357: a switch whose kept save still runs answers from the pause's status (absent / no save running: today)
        aside = (self._switch.join_status(caller)
                 if _switch is not None and getattr(self, "_switch", None) is not None else None)
        status = aside if aside is not None else self._emulator.status()
        if not status.get("active", False):
            raise RuntimeError(_cast.GONE_WORDS)
        t1 = time.monotonic()
        reaimed = False
        try:
            if reaim and hasattr(self._native_stream, "reaim_game_controller"):
                pads = self._native_stream.reaim_game_controller(client_ip)
                reaimed = bool(isinstance(pads, dict) and pads.get("reaimed"))
            else:
                self._native_stream.ensure_game_controller(client_ip)
        except Exception as exc:
            raise RuntimeError("The hub couldn't set up this device's controllers. Try again.") from exc
        t2 = time.monotonic()
        if not status.get("paused", False) and aside is None:
            status = self._emulator.pause()
        t3 = time.monotonic()
        if owns_now:                       # the same title taken over by the question's answer: this device's now
            self._cast_broker.on_launched(caller, game_id)
        self._recovery._log("cast", step="move_joined", from_class=self._cast_broker._cls(caller.client_id),
                            from_name=caller.name)
        answer = {"ok": True, "plugin": self.PLUGIN_ID, "active": True, "paused": bool(status.get("paused", False)),
                  "game_session": status, "native_stream": self._native_stream.status(), "cast_joined": True}
        if reaim and getattr(self, "_switch", None) is not None:   # the parts, on the `switch_one_call` row
            t4 = time.monotonic()
            self._switch.join_parts = {"status_ms": int((t1 - t0) * 1000), "pads_ms": int((t2 - t1) * 1000),
                                       "pads": "reaimed" if reaimed else "new", "pause_ms": int((t3 - t2) * 1000),
                                       "answer_ms": int((t4 - t3) * 1000),
                                       "status_from": "pause" if aside is not None else "emulator"}
        return answer

    def handle_decoder_session_log(
        self,
        report: str,
    ) -> dict[str, Any]:
        """CL-B1: the decoder session report from a POST body. The same write
        as the target form, so both forms store identical files."""
        return write_decoder_session_log(
            self.PROJECT_ROOT,
            report,
            host_extra={
                "fec_pacing": (
                    self._native_stream.fec_pacing_status()
                ),
                **self._home_trial_host(),   # B266 (absent: nothing)
                **(_dscp.status() if _dscp is not None else {}),   # B275 (absent: nothing)
            },
        )

    def _home_trial_obj(self):
        """B266: the one trial object (only under PRIVYHUB_HOME_TRIAL=fec)."""
        if getattr(self, "_home_trial_inst", None) is None:
            self._home_trial_inst = _home_trial.HomeTrial()
        return self._home_trial_inst

    def _home_trial_host(self) -> dict[str, Any]:
        """B266: the report's hub side: the latest stream's arm and draw, when drawn (absent / not drawn: {})."""
        if _home_trial is None:
            return {}
        cur = self._home_trial_obj().current()
        return {"home_trial": cur} if cur else {}

    # B72 (g): what SAVE / LOAD answered, as one recovery row -- a fixed list of the reply's scalar keys, never its
    # state file, slot detail, game, title or a path. PRIVYHUB_STATE_REPLY_ROWS=0 = today (no row).
    STATE_REPLY_KEYS = ("accepted", "confirmed", "control", "verification", "replaced_existing",
                        "overwrite_requires_confirmation", "paused", "hotkey", "gc_states", "disc", "discs")

    def _row_load_holder(self, query: dict[str, list[str]]) -> str | None:
        """B432: the playing device's shown name when this Load is a row's (`row=1`, PRIVYHUB_MOVIE_MOVE) from a device
        that does not play the game, and the game is playing (not paused); else None (today's load, unchanged)."""
        sw = getattr(self, "_switch", None) if _switch is not None else None
        if sw is None or not sw.row_menu or self._first(query, "row").strip() != "1":
            return None
        broker = self._cast_broker
        caller = _cast.current_caller()
        with broker._lock:
            owner = broker.owner
            if owner is None or owner.client_id == getattr(caller, "client_id", ""):
                return None
            name = owner.name or "the other device"
        import row_load as _row_load     # noqa: PLC0415  (B432: imported only under the line)
        return name if _row_load.playing(self._emulator.status()) else None

    def _row_load_playing(self, slot: int, holder_name: str) -> dict[str, Any]:
        """B432: pause, the same load and check, resume; the rows and the playing device's word."""
        import row_load as _row_load     # noqa: PLC0415

        def _load() -> dict[str, Any]:
            try:
                p = self._emulator.load_state(slot)
                p = self._emulator.disc_after_load(p)
            except Exception as exc:
                self._state_reply_row("load-state", slot, error=exc)
                raise
            self._state_reply_row("load-state", slot, p)
            return p

        try:
            payload = _row_load.load_playing(self._emulator, slot, _load, holder_name, self._recovery._log)
        finally:
            event = getattr(self._emulator, "_n64_continue_event", None)
            if isinstance(event, dict):
                self._recovery._log(str(event.get("event")), **{k: v for k, v in event.items() if k != "event"})
                self._emulator._n64_continue_event = None
        if payload.get("ok", True) is not False:
            caller = _cast.current_caller()
            broker = self._cast_broker
            with broker._lock:
                owner = broker.owner
                if owner is not None:
                    broker._notice(owner.client_id, "said", _row_load.LOADED_HERE_WORDS.format(
                        slot=slot, name=getattr(caller, "name", "") or "another device"))
        return payload

    def _state_reply_row(self, action: str, slot: Any, payload: Any = None, error: BaseException | None = None) -> None:
        try:
            if (os.environ.get("PRIVYHUB_STATE_REPLY_ROWS") or "").strip() == "0":
                return
            import re as _re
            fields: dict[str, Any] = {"action": action, "slot": slot, "ok": error is None}
            if error is None and isinstance(payload, dict):
                for key in self.STATE_REPLY_KEYS:
                    value = payload.get(key)
                    if key in payload and (value is None or isinstance(value, (bool, int, float, str))):
                        fields[key] = value
            if error is not None:
                text = _re.sub(r"(?:[A-Za-z]:)?[\\/]?(?:[\w.-]+[\\/])+[\w.-]*", "<path>", str(error))
                fields["error"] = text[:160]
            self._recovery._log("state_reply", **fields)
        except Exception:
            pass

    def _log_launch_ports(self, game: dict[str, Any], payload: dict[str, Any], query: dict[str, list[str]]) -> None:
        """B66: a `launch_ports` recovery row after a launch -- the --device arguments, the ports echo (with B63's
        capable / capped_from), an N64 launch's layout. Never raises (a launch is never failed by its row)."""
        try:
            import players_session as _ps
            emu = self._emulator
            n64 = payload.get("n64_session") if isinstance(payload, dict) else None
            fields: dict[str, Any] = {
                "system": str(game.get("system", "")),
                "kind": getattr(emu, "_launch_kind", None) or "retroarch",
                "device_args": list(getattr(emu, "_last_device_args", []) or []),
                "ports_set": _ps.ports_set(emu, None).get("ports_set"),
            }
            if isinstance(n64, dict):
                fields.update(layout=n64.get("layout"), remap_binds=n64.get("remap_binds"))
            # B71: a multi-disc session's discs / disc (absent on every other launch)
            if isinstance(payload, dict) and "discs" in payload:
                fields.update(discs=payload.get("discs"), disc=payload.get("disc"))
                # B74: the disc asked for and the one the launch's own line put in the tray (a set's launch only)
                disc_session = getattr(emu, "_disc_session", None)
                if isinstance(disc_session, dict) and "start_disc" in disc_session:
                    fields.update(start_disc=disc_session.get("start_disc"),
                                  launched_disc=disc_session.get("launched_disc"))
            for key in ("players_joined", "players_chosen"):
                if key in query:
                    fields[key] = self._first(query, key)
            self._recovery._log("launch_ports", **fields)
        except Exception:
            pass

    def launch_orphaned(self, reason: str, seconds: float, pid: Any = None) -> dict[str, Any]:
        """B90: the launch's client has gone before its answer: the game it started is stopped by the onn's own Stop
        path (never a game started since), and one `launch_orphaned` row is written."""
        stopped = False
        error = None
        emulator = self._emulator
        with emulator.lock:   # the check and the emulator's stop as one step: never a game a later launch started
            process = getattr(emulator, "process", None)
            same = (process is not None and process.poll() is None
                    and (pid is None or getattr(process, "pid", None) == pid))
            if same:
                try:
                    result = emulator.stop()   # the onn's Stop: RetroArch's save flush, its graceful close
                    stopped = bool(result.get("stopped")) if isinstance(result, dict) else False
                except Exception as exc:   # the row is still written
                    error = type(exc).__name__
        if same:   # the rest of the onn's Stop path, outside the emulator's lock
            for step in (self._recovery.session_ended, self._adaptive_bitrate_session_ended,
                         self._native_stream.end_game_session):
                try:
                    step()
                except Exception as exc:
                    error = error or type(exc).__name__
        row: dict[str, Any] = {"reason": reason, "seconds": seconds, "stopped": stopped,
                               "game_running_was_this_launch": same}
        if error:
            row["error"] = error
        self._recovery._log("launch_orphaned", **row)
        return row

    def handle_post(
        self,
        action: str,
        raw_query: str,
    ) -> dict[str, Any]:
        query = parse_qs(
            raw_query,
            keep_blank_values=False,
        )

        try:
            # PRIVYHUB_A8_PATCH_01_INPUT_PROFILE_BACKEND
            if action == "input-profile-create":
                name = self._first(
                    query,
                    "name",
                ).strip()

                if not name:
                    raise ValueError(
                        "Missing input profile name"
                    )

                mapping_supplied = (
                    "mapping"
                    in query
                )
                mapping = (
                    self._parse_input_profile_mapping(
                        self._first(
                            query,
                            "mapping",
                        ),
                        supplied=(
                            mapping_supplied
                        ),
                    )
                )

                profile = (
                    self._emulator.create_input_profile(
                        name,
                        (
                            mapping
                            if mapping_supplied
                            else {}
                        ),
                    )
                )

                return {
                    "ok": True,
                    "plugin": self.PLUGIN_ID,
                    "profile": profile,
                }

            if action == "input-profile-update":
                profile_id = self._first(
                    query,
                    "profile_id",
                ).strip()

                if not profile_id:
                    raise ValueError(
                        "Missing input profile id"
                    )

                name_supplied = (
                    "name"
                    in query
                )
                mapping_supplied = (
                    "mapping"
                    in query
                )

                if (
                    not name_supplied
                    and not mapping_supplied
                ):
                    raise ValueError(
                        "Input profile update supplied no changes"
                    )

                name = (
                    self._first(
                        query,
                        "name",
                    ).strip()
                    if name_supplied
                    else None
                )

                mapping = (
                    self._parse_input_profile_mapping(
                        self._first(
                            query,
                            "mapping",
                        ),
                        supplied=(
                            mapping_supplied
                        ),
                    )
                )

                profile = (
                    self._emulator.update_input_profile(
                        profile_id,
                        name=name,
                        mapping=mapping,
                        mapping_supplied=(
                            mapping_supplied
                        ),
                    )
                )

                return {
                    "ok": True,
                    "plugin": self.PLUGIN_ID,
                    "profile": profile,
                }

            if action == "input-profile-delete":
                profile_id = self._first(
                    query,
                    "profile_id",
                ).strip()

                if not profile_id:
                    raise ValueError(
                        "Missing input profile id"
                    )

                payload = (
                    self._emulator.delete_input_profile(
                        profile_id
                    )
                )

                return {
                    "ok": True,
                    "plugin": self.PLUGIN_ID,
                    **payload,
                }

            if action == "input-profile-assign":
                game_id = self._first(
                    query,
                    "id",
                ).strip()

                profile_id = self._first(
                    query,
                    "profile_id",
                ).strip()

                if not game_id:
                    raise ValueError(
                        "Missing game id"
                    )

                if not profile_id:
                    raise ValueError(
                        "Missing input profile id"
                    )

                game = (
                    self._find_game_by_id(
                        game_id
                    )
                )

                payload = (
                    self._emulator.assign_input_profile(
                        game,
                        profile_id,
                    )
                )

                return {
                    "ok": True,
                    "plugin": self.PLUGIN_ID,
                    **payload,
                }


            if action == "decoder-session-log":
                # The target form (`?report=`), unchanged; the body form is
                # handle_decoder_session_log (CL-B1).
                report = self._first(
                    query,
                    "report",
                ).strip()

                return write_decoder_session_log(
                    self.PROJECT_ROOT,
                    report,
                    host_extra={
                        "fec_pacing": (
                            self._native_stream.fec_pacing_status()
                        ),
                        **self._home_trial_host(),   # B266 (absent: nothing)
                        **(_dscp.status() if _dscp is not None else {}),   # B275 (absent: nothing)
                    },
                )

            # PrivyHub Phase A6: persistent favorite state.
            if action == "favorite":
                game_id = self._first(
                    query,
                    "id",
                ).strip()

                if not game_id:
                    raise ValueError(
                        "Missing game id"
                    )

                game = self._find_game_by_id(
                    game_id
                )

                library_game = (
                    self._toggle_favorite(
                        game
                    )
                )

                return {
                    "ok": True,
                    "plugin": self.PLUGIN_ID,
                    "id": game_id,
                    "favorite": bool(
                        library_game[
                            "favorite"
                        ]
                    ),
                    "library": (
                        library_game
                    ),
                }

            # PrivyHub Phase A6: explicit player grouping metadata.
            if action == "player-mode":
                game_id = self._first(
                    query,
                    "id",
                ).strip()

                mode = self._first(
                    query,
                    "mode",
                ).strip().casefold()

                if not game_id:
                    raise ValueError(
                        "Missing game id"
                    )

                game = self._find_game_by_id(
                    game_id
                )

                library_game = (
                    self._set_player_mode(
                        game,
                        mode,
                    )
                )

                return {
                    "ok": True,
                    "plugin": self.PLUGIN_ID,
                    "id": game_id,
                    "player_mode": str(
                        library_game[
                            "player_mode"
                        ]
                    ),
                    "library": (
                        library_game
                    ),
                }

            if action == "controller-profile":
                game_id = self._first(
                    query,
                    "id",
                ).strip()

                profile = self._first(
                    query,
                    "profile",
                ).strip()

                if not game_id:
                    raise ValueError("Missing game id")

                if not profile:
                    raise ValueError("Missing controller profile")

                game = self._find_game_by_id(
                    game_id
                )

                controller = self._emulator.set_controller_profile(
                    game,
                    profile,
                )

                return {
                    "ok": True,
                    "plugin": self.PLUGIN_ID,
                    "id": game_id,
                    **controller,
                }

            # PRIVYHUB_PHASE_A_PS1_MULTITAP_ONOFF_API
            if action == "ps1-multitap":
                game_id = self._first(
                    query,
                    "id",
                ).strip()

                enabled_text = self._first(
                    query,
                    "enabled",
                ).strip()

                if not game_id:
                    raise ValueError(
                        "Missing game id"
                    )

                if not enabled_text:
                    raise ValueError(
                        "Missing multitap enabled value"
                    )

                enabled = self._query_bool(
                    query,
                    "enabled",
                    False,
                )

                game = self._find_game_by_id(
                    game_id
                )

                multitap = self._emulator.set_ps1_multitap(
                    game,
                    enabled,
                )

                return {
                    "ok": True,
                    "plugin": self.PLUGIN_ID,
                    "id": game_id,
                    **multitap,
                }

            # B71: "Change disc" on a multi-disc PS1 session (PRIVYHUB_DISC_SWAP=0: today's unknown action)
            if action == "disc-swap" and _disc_swap.enabled():
                self._emulator._disc_event = None
                try:
                    return self._emulator.disc_swap(self._first(query, "disc"))
                finally:
                    event = getattr(self._emulator, "_disc_event", None)
                    if isinstance(event, dict):
                        self._recovery._log("disc_swap", **{k: v for k, v in event.items() if k != "event"})
                        self._emulator._disc_event = None

            # PrivyHub Phase A2 save-state actions
            if action in {
                "save-state",
                "load-state",
            }:
                slot = self._parse_int(
                    self._first(
                        query,
                        "slot",
                    ),
                    0,
                )

                self._emulator.record_save_state_probe_event(
                    "plugin_request",
                    action=action,
                    slot=slot,
                )

                if action == "save-state":
                    try:
                        payload = self._emulator.save_state(
                            slot,
                            replace=self._query_bool(query, "replace", False),
                        )
                    except Exception as exc:
                        self._state_reply_row(action, slot, error=exc)   # B72 (g)
                        raise
                    self._state_reply_row(action, slot, payload)
                else:
                    # B65: an N64 load's row (continue_load / continue_skipped); None for every other system
                    self._emulator._n64_continue_event = None
                    # B432 (PRIVYHUB_MOVIE_MOVE): a row's Load on a game that is playing: paused, loaded, resumed
                    _held_by = self._row_load_holder(query)
                    if _held_by is not None:
                        return self._row_load_playing(slot, _held_by)
                    try:
                        payload = self._emulator.load_state(
                            slot
                        )
                        # B71: after a LOAD a multi-disc session's disc is unknown (a no-op on every other session)
                        payload = self._emulator.disc_after_load(payload)
                    except Exception as exc:
                        self._state_reply_row(action, slot, error=exc)   # B72 (g)
                        raise
                    else:
                        self._state_reply_row(action, slot, payload)
                    finally:
                        event = getattr(self._emulator, "_n64_continue_event", None)
                        if isinstance(event, dict):
                            self._recovery._log(str(event.get("event")), **{k: v for k, v in event.items()
                                                                            if k != "event"})
                            self._emulator._n64_continue_event = None

                return payload

            if action == "launch":
                game_id = self._first(
                    query,
                    "id",
                ).strip()

                if not game_id:
                    raise ValueError("Missing game id")

                game = self._find_game_by_id(
                    game_id
                )



                cheat_source_index, cheat_enabled_indexes = (
                    self._parse_cheat_launch_request(query)
                )
                # B85: the picks from the cleaned list -> the file's real indexes (its parts, its "must be on" codes);
                # PRIVYHUB_CHEAT_CLEAN=0 or cheat_raw=1 -> today's indexes as sent
                if (cheat_source_index is not None and _cheat_clean.enabled()
                        and self._first(query, "cheat_raw").strip() != "1"):
                    cheat_enabled_indexes = _cheat_clean.expand(
                        _cheat_clean.clean(self._emulator.cheat_catalog(game), self.PROJECT_ROOT),
                        cheat_source_index, cheat_enabled_indexes)
                mod_index_text = self._first(query, "mod_index").strip()
                mod_index = None
                if mod_index_text:
                    try:
                        mod_index = int(mod_index_text)
                    except ValueError as exc:
                        raise ValueError("mod_index must be a non-negative integer") from exc
                    if mod_index < 0:
                        raise ValueError("mod_index must be a non-negative integer")
                # B46: the chooser's last pick for this title sets the session's ports (no key = today's call)
                launch_extra: dict[str, Any] = {}
                joined_source = False
                # B54: hold-to-join's count (1 / 2 -> two ports, 3 / 4 -> the multitap); B46's key still accepted
                if "players_joined" in query:
                    import players_session as _players_session
                    joined = _players_session.parse_joined(self._first(query, "players_joined"))
                    if joined:   # 0 or a malformed value: today's launch
                        launch_extra["players_chosen"] = _players_session.ports_for_joined(joined)
                        joined_source = True
                elif "players_chosen" in query:
                    import players_session as _players_session
                    chosen = _players_session.parse(self._first(query, "players_chosen"))
                    if chosen is not None:   # a malformed value: today's launch
                        launch_extra["players_chosen"] = chosen
                # B74: a library launch of a multi-disc set starts on disc 1, or the disc the user chose (`disc=j`).
                # Every other game, or PRIVYHUB_DISC_SWAP=0 -> today's call.
                if _disc_swap.enabled() and self._game_discs(game) > 1:
                    launch_extra["start_disc"] = self._first(query, "disc").strip() or 1
                # G6-SCREEN1b: the tablet's portrait handheld screen (`display=handheld`); absent: today's call
                if self._first(query, "display").strip() == "handheld":
                    launch_extra["display"] = "handheld"
                payload = self._emulator.launch(
                    game,
                    cheat_source_index=cheat_source_index,
                    cheat_enabled_indexes=cheat_enabled_indexes,
                    mod_index=mod_index,
                    **launch_extra,
                )
                # B54: the session's ports came from the joined count
                if joined_source and isinstance(getattr(self._emulator, "_players_session", None), dict):
                    self._emulator._players_session["source"] = "join"
                # B66: what the launch set, as one row (a read need not parse the game log)
                self._log_launch_ports(game, payload, query)

                return payload

            if action == "stop":
                if _cast is not None and getattr(self, "_cast_broker", None) is not None:
                    self._cast_broker.on_stopped()   # B332
                self._recovery.session_ended()
                self._adaptive_bitrate_session_ended()
                payload = self._emulator.stop()
                try:
                    payload["native_stream"] = self._native_stream.end_game_session()
                except NativeStreamError as exc:
                    payload["native_stream_warning"] = str(exc)
                # B431 (PRIVYHUB_MOVIE_MOVE): a row's End answers the asker "Ended on <name>" (absent line: no key)
                if _switch is not None and getattr(self, "_switch", None) is not None:
                    _words = self._switch.remote_end_words(_cast.current_caller())
                    if _words:
                        payload["ended_text"] = _words
                return payload

            # B88: the onn's Patches… → Save is a POST (the GET stays for the same call)
            if action == "ps2-patches" and _ps2_session is not None:
                return self._ps2_patches_save(query)

        except EmulatorError as exc:
            raise RuntimeError(str(exc)) from exc

        raise ValueError(
            f"Unknown Games plugin POST action: {action}"
        )
