from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from games import ps1_look  # C5-M5B

# B20: PRIVYHUB_LINK_RECOVERY=1 implies the six stack lines (an explicit one wins), before B4's read below. Absent = today.
if (os.environ.get("PRIVYHUB_LINK_RECOVERY") or "").strip():
    import link_recovery as _link_recovery
    _link_recovery.apply(os.environ)

# B4: RetroArch's rewind in the launch config, only with PRIVYHUB_INPUT_HOLD and PRIVYHUB_INPUT_HOLD_REWIND set.
# Absent = today's config byte for byte: nothing imported.
_hold_rewind = None
if ((os.environ.get("PRIVYHUB_INPUT_HOLD") or "").strip()
        and (os.environ.get("PRIVYHUB_INPUT_HOLD_REWIND") or "").strip()):
    import hold_rewind as _hold_rewind

# B49: the PS2 launch kind (PCSX2), only with PRIVYHUB_PS2=1. Absent = today: nothing imported, a `ps2` title refused.
_ps2 = None
if (os.environ.get("PRIVYHUB_PS2") or "").strip() == "1":
    import ps2_session as _ps2

PS2_NO_STATES = "Save states are not available for a PS2 session"

# B59: the N64 system (RetroArch + an N64 core, titles in place), only with PRIVYHUB_N64=1. Absent = today: nothing
# imported, an `n64` title refused (no `n64` profile in emulators.json).
_n64 = None
if (os.environ.get("PRIVYHUB_N64") or "").strip() == "1":
    import n64_session as _n64

# B69: the GameCube launch kind (Dolphin), only with PRIVYHUB_GAMECUBE=1. Absent = today: nothing imported, a
# `gamecube` title refused (no `gamecube` profile in emulators.json), nothing under data/games/gamecube/ touched.
_gc = None
if (os.environ.get("PRIVYHUB_GAMECUBE") or "").strip() == "1":
    import gamecube_session as _gc

# B108: the board game's launch kind (Godot), only with PRIVYHUB_PARTY=1. Absent = today: nothing imported, a `party`
# title never listed or launched.
_party = None
if (os.environ.get("PRIVYHUB_PARTY") or "").strip() == "1":
    import party_session as _party

# B71: "Change disc" on a multi-disc PS1 (.m3u) session; PRIVYHUB_DISC_SWAP=0 (read at each launch) = today
import disc_swap as _disc_swap  # noqa: E402
import cheat_clean as _cheat_clean  # noqa: E402  (B85: heading rows read with the knob on)


class EmulatorError(RuntimeError):
    pass


class EmulatorManager:
    """PrivyHub-owned emulator process manager.

    The API never accepts an executable path, core path, or arbitrary content
    path from the client. Callers provide a trusted game record produced by the
    Games library scanner; all executable/core/content paths are resolved from
    project-local configuration and then boundary-checked.
    """

    def __init__(
        self,
        project_root: Path,
        config_path: Path | None = None,
    ) -> None:
        self.project_root = project_root.resolve()
        self.config_path = (
            config_path
            if config_path is not None
            else (
                self.project_root
                / "companion"
                / "games"
                / "config"
                / "emulators.json"
            )
        ).resolve()

        self.lock = threading.RLock()
        self.process: subprocess.Popen[Any] | None = None
        self.log_handle: Any | None = None
        self.active_game: dict[str, Any] | None = None
        self.started_at: float | None = None
        self._hotkey_sender: Callable[[str], dict[str, Any]] | None = None
        self._paused = False

        # PrivyHub A4: best-effort Windows host coexistence state.
        # RetroArch stays rendered/non-iconic for WGC, but is pushed behind
        # normal host applications without being activated.
        self._host_window_policy: dict[str, Any] | None = None

        # PrivyHub A2/A3 patch 03: RetroArch's documented Network Control
        # Interface is session-scoped and uses a per-launch ephemeral port.
        # Companion commands are sent only to IPv4 loopback.
        self._network_cmd_port: int | None = None

        # B46: the session's ports from the chooser's pick (`players_chosen` on the launch); None = today's
        self._players_session: dict[str, Any] | None = None

        # B49: "pcsx2" while a PS2 session runs (None = RetroArch, today) and its process helper
        self._launch_kind: str | None = None
        self._ps2: Any = None
        # G6-SCREEN1b: the PS2 session was a handheld launch (its widescreen patch off); False on every other launch
        self._ps2_handheld = False
        self._ps2_ws_journaled = False
        # B69: the Dolphin process helper ("dolphin" kind) and the last Dolphin's session id (its AppImage helper,
        # waited for at the next GameCube launch); both None outside a GameCube session (today)
        self._gc: Any = None
        self._gc_helper_sid: int | None = None
        # B61: the N64 core while an N64 session runs (only with PRIVYHUB_N64=1); None = every other session (today)
        self._n64_core: str | None = None
        # B65: the last N64 load's row for the plugin (continue_load / continue_skipped); None otherwise
        self._n64_continue_event: dict[str, Any] | None = None
        # B66: the last RetroArch launch's --device arguments (the plugin's launch_ports row); [] for PCSX2
        self._last_device_args: list[str] = []

        # PrivyHub A7.3: optional per-launch deterministic cheat profile.
        # A non-null session always uses isolated save/state storage, and any
        # requested enabled indexes are applied and verified before launch returns.
        self._active_cheat_session: dict[str, Any] | None = None

    def _load_config(self) -> dict[str, Any]:
        if not self.config_path.exists():
            raise EmulatorError(
                f"Emulator config not found: {self.config_path}"
            )

        try:
            data = json.loads(
                self.config_path.read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            raise EmulatorError(
                f"Unable to read emulator config: {exc}"
            ) from exc

        if not isinstance(data, dict):
            raise EmulatorError("Emulator config root must be an object")

        return data

    def _project_path(
        self,
        relative: str,
        *,
        must_exist: bool = False,
        directory: bool = False,
    ) -> Path:
        candidate = (self.project_root / relative).resolve()

        try:
            candidate.relative_to(self.project_root)
        except ValueError as exc:
            raise EmulatorError(
                f"Configured path escapes project root: {relative}"
            ) from exc

        if must_exist and not candidate.exists():
            raise EmulatorError(
                f"Required path not found: {relative}"
            )

        if must_exist and directory and not candidate.is_dir():
            raise EmulatorError(
                f"Required directory not found: {relative}"
            )

        if must_exist and not directory and not candidate.is_file():
            raise EmulatorError(
                f"Required file not found: {relative}"
            )

        return candidate

    @staticmethod
    def _close_quietly(handle: Any | None) -> None:
        if handle is None:
            return
        try:
            handle.close()
        except Exception:
            pass

    def _refresh_process(self) -> None:
        if self.process is None:
            return

        if self.process.poll() is None:
            return

        cheat_runtime_cleanup = (
            isinstance(self._active_cheat_session, dict)
            and self._active_cheat_session.get("session_kind", "cheat") == "cheat"
        )

        # B69: a Dolphin that ended by itself: its helper waited for at the next launch, its logs collected
        if self._launch_kind == "dolphin" and self._gc is not None:
            self._dolphin_ended(self.process.pid)
        self._close_quietly(self.process.stdin)
        self._close_quietly(self.log_handle)
        self.process = None
        self.log_handle = None
        self.active_game = None
        self.started_at = None
        self._paused = False
        self._host_window_policy = None
        self._network_cmd_port = None
        self._disc_session = None   # B71
        self._active_cheat_session = None
        self._players_session = None
        self._launch_kind = None
        self._ps2 = None
        self._gc = None
        self._n64_core = None
        if _party is not None and self._party is not None:   # B108: the board ended by itself
            _party.row(self._project_path, {"step": "exited", "code": getattr(self._party, "last_code", None),
                                            "why": "ended by itself"})
            self._party = None

        if cheat_runtime_cleanup:
            self._cleanup_cheat_runtime()

    # PrivyHub D-077 platform-aware RetroArch runtime selection
    @staticmethod
    def _runtime_platform_key() -> str:
        if os.name == "nt":
            return "windows"
        if sys.platform.startswith("linux"):
            return "linux"
        return sys.platform.casefold() or os.name.casefold()

    def _effective_runtime_config(
        self,
        config: dict[str, Any],
    ) -> tuple[dict[str, Any], str, bool]:
        """Return the trusted host-specific runtime view of emulators.json."""
        platform_key = self._runtime_platform_key()
        retroarch = config.get("retroarch")
        systems = config.get("systems")

        if not isinstance(retroarch, dict):
            raise EmulatorError("Missing retroarch config")
        if not isinstance(systems, dict):
            raise EmulatorError("Missing systems config")

        effective = dict(config)
        effective_retroarch = dict(retroarch)
        effective_systems: dict[str, Any] = {
            str(system_id): (
                dict(system_config)
                if isinstance(system_config, dict)
                else system_config
            )
            for system_id, system_config in systems.items()
        }
        effective["retroarch"] = effective_retroarch
        effective["systems"] = effective_systems

        platforms = config.get("platforms")
        if platforms is None:
            return effective, platform_key, False
        if not isinstance(platforms, dict):
            raise EmulatorError("Emulator platform overrides must be an object")

        platform_override = platforms.get(platform_key)
        if platform_override is None:
            return effective, platform_key, False
        if not isinstance(platform_override, dict):
            raise EmulatorError(
                f"Emulator platform override is invalid: {platform_key}"
            )

        retroarch_override = platform_override.get("retroarch")
        core_overrides = platform_override.get("cores")
        if not isinstance(retroarch_override, dict):
            raise EmulatorError(
                f"RetroArch platform override is invalid: {platform_key}"
            )
        if not isinstance(core_overrides, dict):
            raise EmulatorError(
                f"Core platform overrides are invalid: {platform_key}"
            )

        required_retroarch_overrides = (
            "executable",
            "cores_directory",
        )
        missing_retroarch_overrides = [
            key
            for key in required_retroarch_overrides
            if not isinstance(retroarch_override.get(key), str)
            or not str(retroarch_override.get(key)).strip()
        ]
        if missing_retroarch_overrides:
            raise EmulatorError(
                f"Incomplete {platform_key} RetroArch override: "
                + ", ".join(missing_retroarch_overrides)
            )

        unknown_core_overrides = sorted(
            set(str(key) for key in core_overrides)
            - set(effective_systems)
        )
        if unknown_core_overrides:
            raise EmulatorError(
                "Core platform overrides reference unknown systems: "
                + ", ".join(unknown_core_overrides)
            )

        effective_retroarch.update(retroarch_override)

        for system_id, system_config in effective_systems.items():
            if not isinstance(system_config, dict):
                continue
            base_core = system_config.get("core")
            if not isinstance(base_core, str) or not base_core.strip():
                continue

            selected_core = core_overrides.get(system_id)
            if not isinstance(selected_core, str) or not selected_core.strip():
                raise EmulatorError(
                    f"Missing {platform_key} core override for system: {system_id}"
                )
            system_config["core"] = selected_core.strip()

        return effective, platform_key, True

    def _runtime_details(self) -> dict[str, Any]:
        raw_config = self._load_config()
        config, runtime_platform, platform_override = (
            self._effective_runtime_config(raw_config)
        )
        retroarch = config.get("retroarch")
        systems = config.get("systems")

        if not isinstance(retroarch, dict):
            raise EmulatorError("Missing retroarch config")

        if not isinstance(systems, dict):
            raise EmulatorError("Missing systems config")

        executable_rel = retroarch.get("executable")
        config_rel = retroarch.get("config")
        cores_rel = retroarch.get("cores_directory")

        if not all(
            isinstance(item, str) and item.strip()
            for item in (executable_rel, config_rel, cores_rel)
        ):
            raise EmulatorError("RetroArch paths are incomplete")

        executable = self._project_path(str(executable_rel))
        retroarch_config = self._project_path(str(config_rel))
        cores_directory = self._project_path(str(cores_rel))

        core_status: dict[str, dict[str, Any]] = {}

        for system_id, system_config in systems.items():
            if not isinstance(system_config, dict):
                continue

            core_file = system_config.get("core")
            if not isinstance(core_file, str) or not core_file:
                continue

            core_path = (cores_directory / core_file).resolve()
            try:
                core_path.relative_to(cores_directory.resolve())
            except ValueError as exc:
                raise EmulatorError(
                    f"Core path escapes core directory: {core_file}"
                ) from exc

            core_status[str(system_id)] = {
                "name": str(system_config.get("name", system_id)),
                "core": core_file,
                "installed": core_path.is_file(),
            }

        return {
            "config": config,
            "executable": executable,
            "retroarch_config": retroarch_config,
            "cores_directory": cores_directory,
            "core_status": core_status,
            "runtime_platform": runtime_platform,
            "platform_override": platform_override,
        }

    def status(self) -> dict[str, Any]:
        with self.lock:
            self._refresh_process()

            try:
                runtime = self._runtime_details()
                runtime_error = None
            except EmulatorError as exc:
                runtime = None
                runtime_error = str(exc)

            installed = False
            configured = False
            core_status: dict[str, Any] = {}

            if runtime is not None:
                installed = runtime["executable"].is_file()
                configured = runtime["retroarch_config"].is_file()
                core_status = runtime["core_status"]

            active = (
                self.process is not None
                and self.process.poll() is None
            )

            elapsed_seconds: int | None = None
            if active and self.started_at is not None:
                elapsed_seconds = max(
                    0,
                    int(time.monotonic() - self.started_at),
                )

            missing_cores = [
                system_id
                for system_id, item in core_status.items()
                if not bool(item.get("installed"))
            ]

            ready = (
                runtime_error is None
                and installed
                and configured
                and not missing_cores
            )

            payload = {
                "ok": True,
                "kind": "game_session",
                "title": "Game Session",
                "active": active,
                "paused": bool(active and self._paused),
                "host_window_policy": (
                    dict(self._host_window_policy)
                    if active and self._host_window_policy is not None
                    else None
                ),
                "ready": ready,
                "retroarch_installed": installed,
                "retroarch_configured": configured,
                "missing_cores": missing_cores,
                "cores": core_status,
                "runtime_error": runtime_error,
                "game": (
                    {
                        "id": self.active_game.get("id"),
                        "title": self.active_game.get("title"),
                        "system": self.active_game.get("system"),
                        "system_name": self.active_game.get("system_name"),
                    }
                    if active and self.active_game is not None
                    else None
                ),
                "pid": (
                    self.process.pid
                    if active and self.process is not None
                    else None
                ),
                "elapsed_seconds": elapsed_seconds,
                "save_state_slots": list(self.SAVE_STATE_SLOTS),
                "save_state_slot_details": (
                    self._save_state_slot_details()
                    if active
                    else []
                ),
                "cheat_session": (
                    {
                        "profile_schema": self.CHEAT_PROFILE_SCHEMA,
                        "profile_id": self._active_cheat_session.get("profile_id"),
                        "source_index": self._active_cheat_session.get("source_index"),
                        "source_filename": self._active_cheat_session.get("source_filename"),
                        "enabled_cheat_indexes": list(
                            self._active_cheat_session.get("enabled_cheat_indexes", [])
                        ),
                        "enabled_cheats": list(
                            self._active_cheat_session.get("enabled_cheats", [])
                        ),
                        "activation_verified": bool(
                            self._active_cheat_session.get("activation_verified")
                        ),
                    }
                    if (
                        active
                        and isinstance(self._active_cheat_session, dict)
                        and self._active_cheat_session.get("session_kind", "cheat") == "cheat"
                    )
                    else None
                ),
                "mod_session": (
                    {
                        "profile_schema": self.MOD_PROFILE_SCHEMA,
                        "profile_id": self._active_cheat_session.get("profile_id"),
                        "mod_index": self._active_cheat_session.get("mod_index"),
                        "filename": self._active_cheat_session.get("mod_filename"),
                        "format": self._active_cheat_session.get("mod_format"),
                        "sha256": self._active_cheat_session.get("mod_sha256"),
                    }
                    if (
                        active
                        and isinstance(self._active_cheat_session, dict)
                        and self._active_cheat_session.get("session_kind") == "mod"
                    )
                    else None
                ),
                "message": (
                    "A PrivyHub-managed game is running on the companion."
                    if active
                    else (
                        "Emulator runtime is ready."
                        if ready
                        else (
                            "Run scripts/setup_retroarch_portable.ps1 "
                            "from the project root."
                        )
                    )
                ),
            }
            # B71: a multi-disc session's discs / disc (absent on every other session: today's payload)
            if active and self._disc_session is not None:
                self._disc_refresh()
                payload["discs"] = int(self._disc_session["discs"])
                payload["disc"] = self._disc_session.get("disc")
            # B108: the board game's session (only with PRIVYHUB_PARTY=1 and the board running)
            if _party is not None and active and self._launch_kind == _party.LAUNCH_KIND and self._party is not None:
                payload["launch_kind"] = _party.LAUNCH_KIND
                payload["party"] = {"renderer": getattr(self._party, "renderer", None),
                                    "window": self._party.window_id is not None,
                                    "paused_by_key": self._party.paused_by_key}
            # G6-SCREEN1b: a handheld PS2 launch ran without the widescreen patch (absent on every other session)
            if active and self._launch_kind == "pcsx2" and self._ps2_handheld:
                payload["widescreen"] = False
            return payload

    def _resolve_game(
        self,
        game: dict[str, Any],
        runtime: dict[str, Any],
    ) -> tuple[Path, Path]:
        system_id = str(game.get("system", "")).strip()
        relative_path = str(game.get("relative_path", "")).strip()

        if not system_id or not relative_path:
            raise EmulatorError("Game record is incomplete")

        systems = runtime["config"].get("systems", {})
        system_config = systems.get(system_id)

        if not isinstance(system_config, dict):
            raise EmulatorError(
                f"No emulator profile configured for system: {system_id}"
            )

        allowed_extensions = {
            str(item).casefold()
            for item in system_config.get("extensions", [])
            if isinstance(item, str)
        }

        content_path = self._project_path(
            relative_path,
            must_exist=True,
        )

        games_root = self._project_path(
            "games",
            must_exist=True,
            directory=True,
        )

        try:
            content_path.relative_to(games_root)
        except ValueError as exc:
            raise EmulatorError(
                "Game content escaped the trusted games library"
            ) from exc

        if (
            allowed_extensions
            and content_path.suffix.casefold() not in allowed_extensions
        ):
            raise EmulatorError(
                f"Unsupported {system_id} content format: "
                f"{content_path.suffix}"
            )

        core_file = system_config.get("core")
        # E3-S4: a lighter SNES core by name (PRIVYHUB_SNES_CORE=snes9x -> snes9x_libretro.so in the same cores
        # directory). Absent = the configured core (bsnes), unchanged.
        snes_core = os.environ.get("PRIVYHUB_SNES_CORE", "")
        if system_id == "snes" and snes_core:
            if not re.fullmatch(r"[a-z0-9_]+", snes_core):
                raise EmulatorError("PRIVYHUB_SNES_CORE is not a core name")
            core_file = f"{snes_core}_libretro.so"
        if not isinstance(core_file, str) or not core_file:
            raise EmulatorError(
                f"No core configured for system: {system_id}"
            )

        core_path = (
            runtime["cores_directory"] / core_file
        ).resolve()

        try:
            core_path.relative_to(
                runtime["cores_directory"].resolve()
            )
        except ValueError as exc:
            raise EmulatorError("Configured core path is invalid") from exc

        if not core_path.is_file():
            raise EmulatorError(
                f"Core is not installed: {core_file}. "
                "Run scripts/setup_retroarch_portable.ps1."
            )

        return content_path, core_path

    def _n64_layout(self, game: dict[str, Any]) -> tuple[str, str | None]:
        """B62 (only with PRIVYHUB_N64=1): the title's layout from controller_overrides.json (`n64_layout`)."""
        try:
            entry = self._load_controller_overrides()["games"].get(str(game.get("id", "")).strip())
        except EmulatorError:
            entry = None
        return _n64.layout_of(entry)

    def _resolve_n64(
        self,
        game: dict[str, Any],
        runtime: dict[str, Any],
    ) -> tuple[Path, Path]:
        """B59 (only with PRIVYHUB_N64=1): the title from the in-place folder, the core from the cores directory."""
        try:
            content = _n64.resolve_title(_n64.read_dir(self.project_root), str(game.get("relative_path", "")))
            core = _n64.core_path(runtime["cores_directory"])
        except _n64.N64Error as exc:
            raise EmulatorError(f"N64 launch refused: {exc}") from exc
        return content, core

    def _controller_overrides_path(
        self,
    ) -> Path:
        path = self._project_path(
            "data/games/retroarch/controller_overrides.json"
        )
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        return path

    def _load_controller_overrides(
        self,
    ) -> dict[str, Any]:
        path = self._controller_overrides_path()

        if not path.is_file():
            return {
                "version": 1,
                "games": {},
            }

        try:
            payload = json.loads(
                path.read_text(
                    encoding="utf-8"
                )
            )
        except (OSError, json.JSONDecodeError) as exc:
            raise EmulatorError(
                f"Unable to read controller overrides: {exc}"
            ) from exc

        if not isinstance(payload, dict):
            raise EmulatorError(
                "Controller overrides root must be an object"
            )

        games = payload.get(
            "games",
            {},
        )

        if not isinstance(games, dict):
            raise EmulatorError(
                "Controller overrides games entry must be an object"
            )

        return {
            "version": 1,
            "games": games,
        }

    def _write_controller_overrides(
        self,
        payload: dict[str, Any],
    ) -> None:
        path = self._controller_overrides_path()
        temporary = path.with_name(
            path.name + ".tmp"
        )

        try:
            temporary.write_text(
                json.dumps(
                    payload,
                    indent=2,
                ) + "\n",
                encoding="utf-8",
            )
            temporary.replace(path)
        except OSError as exc:
            try:
                temporary.unlink(
                    missing_ok=True
                )
            except OSError:
                pass

            raise EmulatorError(
                f"Unable to write controller overrides: {exc}"
            ) from exc

    # PRIVYHUB_A8_PATCH_01_INPUT_PROFILE_BACKEND
    INPUT_PROFILE_SCHEMA = 1
    INPUT_PROFILE_DEFAULT_ID = "default"
    INPUT_PROFILE_MAX_CUSTOM = 64
    INPUT_PROFILE_MAX_NAME_LENGTH = 48
    # PRIVYHUB_PHASE_A_FOUR_PLAYER_A8_PROFILE_EXTENSION
    INPUT_PROFILE_PLAYERS = (
        "player1",
        "player2",
        "player3",
        "player4",
    )
    # PRIVYHUB_A8_PATCH_04_DIRECTIONAL_ENDPOINTS
    INPUT_PROFILE_DIRECTIONAL_TARGETS = (
        "up",
        "down",
        "left",
        "right",
        "a",
        "b",
        "x",
        "y",
        "l",
        "r",
        "l2",
        "r2",
        "l3",
        "r3",
        "select",
        "start",
        "left_stick_left",
        "left_stick_right",
        "left_stick_up",
        "left_stick_down",
        "right_stick_left",
        "right_stick_right",
        "right_stick_up",
        "right_stick_down",
    )
    INPUT_PROFILE_DIRECTIONAL_SOURCES = (
        *INPUT_PROFILE_DIRECTIONAL_TARGETS,
    )
    INPUT_PROFILE_LEGACY_AXIS_TOKENS = (
        "left_x",
        "left_y",
        "right_x",
        "right_y",
    )
    INPUT_PROFILE_TARGETS = (
        *INPUT_PROFILE_DIRECTIONAL_TARGETS,
        *INPUT_PROFILE_LEGACY_AXIS_TOKENS,
    )
    INPUT_PROFILE_SOURCES = (
        *INPUT_PROFILE_DIRECTIONAL_SOURCES,
        *INPUT_PROFILE_LEGACY_AXIS_TOKENS,
    )
    # This reproduces RetroArch's validated Xbox/XInput autoconfig rather than
    # assuming that libretro face-button names match the labels printed on an
    # Xbox-style controller.
    INPUT_PROFILE_EDITOR_DEFAULT_MAPPING = {
        "up": "up",
        "down": "down",
        "left": "left",
        "right": "right",
        "a": "b",
        "b": "a",
        "x": "y",
        "y": "x",
        "l": "l",
        "r": "r",
        "l2": "l2",
        "r2": "r2",
        "l3": "l3",
        "r3": "r3",
        "select": "select",
        "start": "start",
        "left_stick_left": "left_stick_left",
        "left_stick_right": "left_stick_right",
        "left_stick_up": "left_stick_up",
        "left_stick_down": "left_stick_down",
        "right_stick_left": "right_stick_left",
        "right_stick_right": "right_stick_right",
        "right_stick_up": "right_stick_up",
        "right_stick_down": "right_stick_down",
    }

    def _input_profiles_path(
        self,
    ) -> Path:
        path = self._project_path(
            "data/games/input_profiles.json"
        )
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        return path

    @classmethod
    def _empty_input_profiles_payload(
        cls,
    ) -> dict[str, Any]:
        return {
            "schema": cls.INPUT_PROFILE_SCHEMA,
            "next_profile_sequence": 1,
            "profiles": [],
            "assignments": {},
        }

    @classmethod
    def _normalize_input_profile_name(
        cls,
        value: Any,
    ) -> str:
        name = str(
            value
            if value is not None
            else ""
        ).strip()

        if not name:
            raise EmulatorError(
                "Input profile name cannot be blank"
            )

        if len(name) > cls.INPUT_PROFILE_MAX_NAME_LENGTH:
            raise EmulatorError(
                "Input profile name is too long"
            )

        if any(
            ord(character) < 32
            for character in name
        ):
            raise EmulatorError(
                "Input profile name contains control characters"
            )

        return name

    @classmethod
    def _normalize_input_mapping(
        cls,
        value: Any,
    ) -> dict[str, dict[str, str]]:
        if value is None:
            value = {}

        if not isinstance(
            value,
            dict,
        ):
            raise EmulatorError(
                "Input profile mapping must be an object"
            )

        unknown_players = (
            set(value.keys())
            - set(cls.INPUT_PROFILE_PLAYERS)
        )

        if unknown_players:
            raise EmulatorError(
                "Input profile mapping contains unsupported player keys"
            )

        allowed_targets = set(
            cls.INPUT_PROFILE_TARGETS
        )
        allowed_sources = set(
            cls.INPUT_PROFILE_SOURCES
        )

        normalized: dict[
            str,
            dict[str, str],
        ] = {
            player: {}
            for player in cls.INPUT_PROFILE_PLAYERS
        }

        for player in cls.INPUT_PROFILE_PLAYERS:
            raw_player = value.get(
                player,
                {},
            )

            if raw_player is None:
                raw_player = {}

            if not isinstance(
                raw_player,
                dict,
            ):
                raise EmulatorError(
                    f"Input mapping for {player} must be an object"
                )

            if len(raw_player) > len(
                cls.INPUT_PROFILE_TARGETS
            ):
                raise EmulatorError(
                    f"Input mapping for {player} has too many entries"
                )

            used_sources: set[str] = set()

            for (
                raw_target,
                raw_source,
            ) in raw_player.items():
                target = str(
                    raw_target
                ).strip().casefold()

                source = str(
                    raw_source
                ).strip().casefold()

                if target not in allowed_targets:
                    raise EmulatorError(
                        "Unsupported RetroPad target in input profile: "
                        f"{target or '<blank>'}"
                    )

                if source not in allowed_sources:
                    raise EmulatorError(
                        "Unsupported physical source in input profile: "
                        f"{source or '<blank>'}"
                    )

                if source in used_sources:
                    raise EmulatorError(
                        f"Physical source {source} is mapped more than once "
                        f"for {player}"
                    )

                used_sources.add(
                    source
                )
                normalized[
                    player
                ][
                    target
                ] = source

        return normalized

    def _load_input_profiles(
        self,
    ) -> dict[str, Any]:
        path = self._input_profiles_path()

        if not path.is_file():
            return (
                self._empty_input_profiles_payload()
            )

        try:
            payload = json.loads(
                path.read_text(
                    encoding="utf-8-sig"
                )
            )
        except (
            OSError,
            json.JSONDecodeError,
        ) as exc:
            raise EmulatorError(
                f"Unable to read input profiles: {exc}"
            ) from exc

        if not isinstance(
            payload,
            dict,
        ):
            raise EmulatorError(
                "Input profiles root must be an object"
            )

        schema = payload.get(
            "schema"
        )

        if (
            not isinstance(schema, int)
            or isinstance(schema, bool)
            or schema != self.INPUT_PROFILE_SCHEMA
        ):
            raise EmulatorError(
                "Unsupported input profile schema"
            )

        next_sequence = payload.get(
            "next_profile_sequence"
        )

        if (
            not isinstance(next_sequence, int)
            or isinstance(next_sequence, bool)
            or next_sequence < 1
            or next_sequence > 999999
        ):
            raise EmulatorError(
                "Invalid next input profile sequence"
            )

        raw_profiles = payload.get(
            "profiles"
        )
        raw_assignments = payload.get(
            "assignments"
        )

        if not isinstance(
            raw_profiles,
            list,
        ):
            raise EmulatorError(
                "Input profiles entry must be an array"
            )

        if not isinstance(
            raw_assignments,
            dict,
        ):
            raise EmulatorError(
                "Input profile assignments entry must be an object"
            )

        if len(
            raw_profiles
        ) > self.INPUT_PROFILE_MAX_CUSTOM:
            raise EmulatorError(
                "Too many custom input profiles"
            )

        profiles: list[
            dict[str, Any]
        ] = []
        profile_ids: set[str] = set()
        profile_names: set[str] = set()
        maximum_sequence = 0

        for raw_profile in raw_profiles:
            if not isinstance(
                raw_profile,
                dict,
            ):
                raise EmulatorError(
                    "Input profile entry must be an object"
                )

            if set(
                raw_profile.keys()
            ) != {
                "id",
                "name",
                "mapping",
            }:
                raise EmulatorError(
                    "Input profile entry contains unexpected fields"
                )

            profile_id = str(
                raw_profile.get(
                    "id",
                    "",
                )
            ).strip().casefold()

            match = re.fullmatch(
                r"profile_(\d{6})",
                profile_id,
            )

            if match is None:
                raise EmulatorError(
                    "Invalid custom input profile id"
                )

            if profile_id in profile_ids:
                raise EmulatorError(
                    "Duplicate custom input profile id"
                )

            sequence = int(
                match.group(1)
            )

            if sequence < 1:
                raise EmulatorError(
                    "Invalid custom input profile sequence"
                )

            name = (
                self._normalize_input_profile_name(
                    raw_profile.get(
                        "name"
                    )
                )
            )

            folded_name = (
                name.casefold()
            )

            if folded_name == "default":
                raise EmulatorError(
                    "Custom input profile cannot use the reserved Default name"
                )

            if folded_name in profile_names:
                raise EmulatorError(
                    "Duplicate input profile name"
                )

            mapping = (
                self._normalize_input_mapping(
                    raw_profile.get(
                        "mapping"
                    )
                )
            )

            profiles.append(
                {
                    "id": profile_id,
                    "name": name,
                    "mapping": mapping,
                }
            )
            profile_ids.add(
                profile_id
            )
            profile_names.add(
                folded_name
            )
            maximum_sequence = max(
                maximum_sequence,
                sequence,
            )

        if next_sequence <= maximum_sequence:
            raise EmulatorError(
                "Input profile sequence is not monotonic"
            )

        assignments: dict[
            str,
            str,
        ] = {}

        for (
            raw_game_id,
            raw_profile_id,
        ) in raw_assignments.items():
            game_id = str(
                raw_game_id
            ).strip()

            profile_id = str(
                raw_profile_id
            ).strip().casefold()

            if (
                not game_id
                or not all(
                    character.isalnum()
                    or character in {
                        "_",
                        "-",
                    }
                    for character in game_id
                )
            ):
                raise EmulatorError(
                    "Invalid game id in input profile assignments"
                )

            if profile_id not in profile_ids:
                raise EmulatorError(
                    "Input profile assignment references a missing custom profile"
                )

            assignments[
                game_id
            ] = profile_id

        return {
            "schema": self.INPUT_PROFILE_SCHEMA,
            "next_profile_sequence": next_sequence,
            "profiles": profiles,
            "assignments": assignments,
        }

    def _write_input_profiles(
        self,
        payload: dict[str, Any],
    ) -> None:
        path = self._input_profiles_path()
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

            raise EmulatorError(
                f"Unable to write input profiles: {exc}"
            ) from exc

    @classmethod
    def _public_input_profile(
        cls,
        profile: dict[str, Any],
        *,
        builtin: bool,
    ) -> dict[str, Any]:
        mapping = (
            cls._normalize_input_mapping(
                profile.get(
                    "mapping"
                )
            )
        )

        return {
            "id": str(
                profile.get(
                    "id",
                    "",
                )
            ),
            "name": str(
                profile.get(
                    "name",
                    "",
                )
            ),
            "builtin": bool(
                builtin
            ),
            "mapping": {
                player: dict(
                    mapping[
                        player
                    ]
                )
                for player
                in cls.INPUT_PROFILE_PLAYERS
            },
        }

    @classmethod
    def _default_input_profile(
        cls,
    ) -> dict[str, Any]:
        return (
            cls._public_input_profile(
                {
                    "id": (
                        cls.INPUT_PROFILE_DEFAULT_ID
                    ),
                    "name": "Default",
                    "mapping": {},
                },
                builtin=True,
            )
        )

    @staticmethod
    def _input_profile_game_id(
        game: dict[str, Any],
    ) -> str:
        game_id = str(
            game.get(
                "id",
                "",
            )
        ).strip()

        if (
            not game_id
            or not all(
                character.isalnum()
                or character
                in {
                    "_",
                    "-",
                }
                for character in game_id
            )
        ):
            raise EmulatorError(
                "Game record is missing a valid stable id"
            )

        return game_id

    def _effective_input_profile_unlocked(
        self,
        payload: dict[str, Any],
        game: dict[str, Any],
    ) -> dict[str, Any]:
        game_id = (
            self._input_profile_game_id(
                game
            )
        )

        assigned_id = str(
            payload[
                "assignments"
            ].get(
                game_id,
                "",
            )
        ).strip().casefold()

        if assigned_id:
            selected = next(
                (
                    profile
                    for profile
                    in payload[
                        "profiles"
                    ]
                    if profile[
                        "id"
                    ]
                    == assigned_id
                ),
                None,
            )

            if selected is None:
                raise EmulatorError(
                    "Input profile assignment references a missing profile"
                )

            public = (
                self._public_input_profile(
                    selected,
                    builtin=False,
                )
            )
            source = (
                "game_assignment"
            )
        else:
            public = (
                self._default_input_profile()
            )
            source = "default"

        return {
            "game_id": game_id,
            "profile_id": public[
                "id"
            ],
            "profile_name": public[
                "name"
            ],
            "source": source,
            "profile": public,
        }

    def input_profiles(
        self,
        game: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        with self.lock:
            payload = (
                self._load_input_profiles()
            )

            profiles = [
                self._default_input_profile(),
                *[
                    self._public_input_profile(
                        profile,
                        builtin=False,
                    )
                    for profile
                    in payload[
                        "profiles"
                    ]
                ],
            ]

            effective = (
                self._effective_input_profile_unlocked(
                    payload,
                    game,
                )
                if game is not None
                else None
            )

            return {
                "schema": (
                    self.INPUT_PROFILE_SCHEMA
                ),
                "profiles": profiles,
                "effective": effective,
                "capabilities": {
                    "players": list(
                        self.INPUT_PROFILE_PLAYERS
                    ),
                    "targets": list(
                        self.INPUT_PROFILE_TARGETS
                    ),
                    "sources": list(
                        self.INPUT_PROFILE_SOURCES
                    ),
                    "editor_model": (
                        "directional_permutation_v1"
                    ),
                    "editor_targets": list(
                        self.INPUT_PROFILE_DIRECTIONAL_TARGETS
                    ),
                    "editor_sources": list(
                        self.INPUT_PROFILE_DIRECTIONAL_SOURCES
                    ),
                    "editor_default_mapping": dict(
                        self.INPUT_PROFILE_EDITOR_DEFAULT_MAPPING
                    ),
                    "editor_complete_mapping_required": True,
                    "editor_unique_sources_required": True,
                    "meta_controls_remapped": False,
                    "runtime_application": (
                        "a8_directional_session_adapter"
                    ),
                },
            }

    def input_profile_for_game(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        with self.lock:
            payload = (
                self._load_input_profiles()
            )
            return (
                self._effective_input_profile_unlocked(
                    payload,
                    game,
                )
            )

    def create_input_profile(
        self,
        name: str,
        mapping: Any = None,
    ) -> dict[str, Any]:
        with self.lock:
            payload = (
                self._load_input_profiles()
            )

            if len(
                payload[
                    "profiles"
                ]
            ) >= self.INPUT_PROFILE_MAX_CUSTOM:
                raise EmulatorError(
                    "Maximum custom input profile count reached"
                )

            normalized_name = (
                self._normalize_input_profile_name(
                    name
                )
            )

            folded_name = (
                normalized_name.casefold()
            )

            if folded_name == "default":
                raise EmulatorError(
                    "Default is a reserved input profile name"
                )

            if any(
                str(
                    profile[
                        "name"
                    ]
                ).casefold()
                == folded_name
                for profile
                in payload[
                    "profiles"
                ]
            ):
                raise EmulatorError(
                    "An input profile with that name already exists"
                )

            normalized_mapping = (
                self._normalize_input_mapping(
                    mapping
                )
            )

            sequence = int(
                payload[
                    "next_profile_sequence"
                ]
            )
            existing_ids = {
                str(
                    profile[
                        "id"
                    ]
                )
                for profile
                in payload[
                    "profiles"
                ]
            }

            while True:
                if sequence > 999999:
                    raise EmulatorError(
                        "Input profile id space is exhausted"
                    )

                profile_id = (
                    f"profile_{sequence:06d}"
                )

                if profile_id not in existing_ids:
                    break

                sequence += 1

            profile = {
                "id": profile_id,
                "name": normalized_name,
                "mapping": normalized_mapping,
            }

            payload[
                "profiles"
            ].append(
                profile
            )
            payload[
                "next_profile_sequence"
            ] = (
                sequence
                + 1
            )

            self._write_input_profiles(
                payload
            )

            return (
                self._public_input_profile(
                    profile,
                    builtin=False,
                )
            )

    def update_input_profile(
        self,
        profile_id: str,
        *,
        name: str | None = None,
        mapping: Any = None,
        mapping_supplied: bool = False,
    ) -> dict[str, Any]:
        with self.lock:
            requested_id = str(
                profile_id
            ).strip().casefold()

            if (
                requested_id
                == self.INPUT_PROFILE_DEFAULT_ID
            ):
                raise EmulatorError(
                    "Default input profile is immutable"
                )

            payload = (
                self._load_input_profiles()
            )

            profile = next(
                (
                    item
                    for item
                    in payload[
                        "profiles"
                    ]
                    if item[
                        "id"
                    ]
                    == requested_id
                ),
                None,
            )

            if profile is None:
                raise EmulatorError(
                    "Unknown input profile id"
                )

            if (
                name is None
                and not mapping_supplied
            ):
                raise EmulatorError(
                    "Input profile update supplied no changes"
                )

            if name is not None:
                normalized_name = (
                    self._normalize_input_profile_name(
                        name
                    )
                )

                folded_name = (
                    normalized_name.casefold()
                )

                if folded_name == "default":
                    raise EmulatorError(
                        "Default is a reserved input profile name"
                    )

                if any(
                    other is not profile
                    and str(
                        other[
                            "name"
                        ]
                    ).casefold()
                    == folded_name
                    for other
                    in payload[
                        "profiles"
                    ]
                ):
                    raise EmulatorError(
                        "An input profile with that name already exists"
                    )

                profile[
                    "name"
                ] = normalized_name

            if mapping_supplied:
                profile[
                    "mapping"
                ] = (
                    self._normalize_input_mapping(
                        mapping
                    )
                )

            self._write_input_profiles(
                payload
            )

            return (
                self._public_input_profile(
                    profile,
                    builtin=False,
                )
            )

    def delete_input_profile(
        self,
        profile_id: str,
    ) -> dict[str, Any]:
        with self.lock:
            requested_id = str(
                profile_id
            ).strip().casefold()

            if (
                requested_id
                == self.INPUT_PROFILE_DEFAULT_ID
            ):
                raise EmulatorError(
                    "Default input profile cannot be deleted"
                )

            payload = (
                self._load_input_profiles()
            )

            profile = next(
                (
                    item
                    for item
                    in payload[
                        "profiles"
                    ]
                    if item[
                        "id"
                    ]
                    == requested_id
                ),
                None,
            )

            if profile is None:
                raise EmulatorError(
                    "Unknown input profile id"
                )

            assigned_games = sorted(
                game_id
                for (
                    game_id,
                    assigned_id,
                ) in payload[
                    "assignments"
                ].items()
                if assigned_id
                == requested_id
            )

            if assigned_games:
                raise EmulatorError(
                    "Input profile is assigned to "
                    f"{len(assigned_games)} game(s); "
                    "reassign them before deletion"
                )

            payload[
                "profiles"
            ] = [
                item
                for item
                in payload[
                    "profiles"
                ]
                if item[
                    "id"
                ]
                != requested_id
            ]

            self._write_input_profiles(
                payload
            )

            return {
                "deleted": True,
                "profile_id": requested_id,
                "profile_name": str(
                    profile[
                        "name"
                    ]
                ),
            }

    def assign_input_profile(
        self,
        game: dict[str, Any],
        profile_id: str,
    ) -> dict[str, Any]:
        with self.lock:
            game_id = (
                self._input_profile_game_id(
                    game
                )
            )

            requested_id = str(
                profile_id
            ).strip().casefold()

            if not requested_id:
                raise EmulatorError(
                    "Missing input profile id"
                )

            payload = (
                self._load_input_profiles()
            )

            if (
                requested_id
                == self.INPUT_PROFILE_DEFAULT_ID
            ):
                payload[
                    "assignments"
                ].pop(
                    game_id,
                    None,
                )
            else:
                if not any(
                    profile[
                        "id"
                    ]
                    == requested_id
                    for profile
                    in payload[
                        "profiles"
                    ]
                ):
                    raise EmulatorError(
                        "Unknown input profile id"
                    )

                payload[
                    "assignments"
                ][
                    game_id
                ] = requested_id

            self._write_input_profiles(
                payload
            )

            return (
                self._effective_input_profile_unlocked(
                    payload,
                    game,
                )
            )


    def _controller_profile_catalog(
        self,
        game: dict[str, Any],
    ) -> tuple[str, str, dict[str, dict[str, Any]]]:
        system_id = str(
            game.get(
                "system",
                "",
            )
        ).strip()

        # B49: a PS2 title has no RetroArch controller profiles (Core default, not selectable)
        if _ps2 is not None and system_id == _ps2.SYSTEM_ID:
            return system_id, "", {}
        # B59: nor an N64 title (Core default; its ports are the launch's four, n64_session.plan)
        if _n64 is not None and system_id == _n64.SYSTEM_ID:
            return system_id, "", {}
        # B69: nor a GameCube title (Core default; Dolphin's four ports, GCPadNew.ini)
        if _gc is not None and system_id == _gc.SYSTEM_ID:
            return system_id, "", {}
        # B108: nor the board game (it reads its own pads; no mapping editor)
        if _party is not None and system_id == _party.SYSTEM_ID:
            return system_id, "", {}

        config = self._load_config()
        systems = config.get(
            "systems",
            {},
        )
        system_config = systems.get(
            system_id
        )

        if not isinstance(
            system_config,
            dict,
        ):
            raise EmulatorError(
                f"No emulator profile configured for system: {system_id}"
            )

        controls = system_config.get(
            "controls",
            {},
        )

        if controls is None:
            controls = {}

        if not isinstance(
            controls,
            dict,
        ):
            raise EmulatorError(
                f"Invalid controls profile for system: {system_id}"
            )

        raw_profiles = controls.get(
            "controller_profiles",
            {},
        )

        if raw_profiles is None:
            raw_profiles = {}

        if not isinstance(
            raw_profiles,
            dict,
        ):
            raise EmulatorError(
                f"Invalid controller profile map for system: {system_id}"
            )

        profiles: dict[str, dict[str, Any]] = {}

        for profile_id, raw_profile in raw_profiles.items():
            normalized_id = str(
                profile_id
            ).strip().casefold()

            if (
                not normalized_id
                or not isinstance(
                    raw_profile,
                    dict,
                )
            ):
                raise EmulatorError(
                    f"Invalid controller profile for system: {system_id}"
                )

            label = str(
                raw_profile.get(
                    "label",
                    normalized_id,
                )
            ).strip()

            device = raw_profile.get(
                "libretro_device"
            )

            if (
                not isinstance(device, int)
                or isinstance(device, bool)
                or device < 0
                or device > 65535
            ):
                raise EmulatorError(
                    "Invalid libretro controller device for "
                    f"{system_id}/{normalized_id}"
                )

            profiles[normalized_id] = {
                "label": (
                    label
                    if label
                    else normalized_id
                ),
                "libretro_device": device,
            }

        default_profile = str(
            controls.get(
                "controller_default",
                "",
            )
        ).strip().casefold()

        if profiles and default_profile not in profiles:
            raise EmulatorError(
                "Controller default is missing from the profile map for "
                f"{system_id}: {default_profile or '<blank>'}"
            )

        return (
            system_id,
            default_profile,
            profiles,
        )

    def controller_profile(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        with self.lock:
            (
                system_id,
                default_profile,
                profiles,
            ) = self._controller_profile_catalog(
                game
            )

            if not profiles:
                return {
                    "system": system_id,
                    "profile": "core_default",
                    "default_profile": "core_default",
                    # B62: an N64 title's label is its layout (the onn's details line); every other: today's
                    "label": (
                        _n64.layout_label(self._n64_layout(game)[0])
                        if _n64 is not None and system_id == _n64.SYSTEM_ID
                        else "Core default"
                    ),
                    "source": "core_default",
                    "libretro_device": None,
                    "selectable": False,
                    "options": [],
                }

            game_id = str(
                game.get(
                    "id",
                    "",
                )
            ).strip()

            if not game_id:
                raise EmulatorError(
                    "Game record is missing its stable id"
                )

            overrides = self._load_controller_overrides()
            games = overrides["games"]
            raw_override = games.get(
                game_id
            )

            override_profile = ""

            if isinstance(
                raw_override,
                dict,
            ):
                override_profile = str(
                    raw_override.get(
                        "controller_profile",
                        "",
                    )
                ).strip().casefold()

            if override_profile in profiles:
                selected = override_profile
                source = "game_override"
            else:
                selected = default_profile
                source = "system_default"

            selected_profile = profiles[
                selected
            ]

            options = [
                {
                    "id": profile_id,
                    "label": str(
                        profile["label"]
                    ),
                }
                for profile_id, profile in profiles.items()
            ]

            return {
                "system": system_id,
                "profile": selected,
                "default_profile": default_profile,
                "label": str(
                    selected_profile["label"]
                ),
                "source": source,
                "libretro_device": int(
                    selected_profile[
                        "libretro_device"
                    ]
                ),
                "selectable": len(
                    profiles
                ) > 1,
                "options": options,
            }

    def set_controller_profile(
        self,
        game: dict[str, Any],
        profile: str,
    ) -> dict[str, Any]:
        with self.lock:
            (
                _system_id,
                default_profile,
                profiles,
            ) = self._controller_profile_catalog(
                game
            )

            requested = str(
                profile
            ).strip().casefold()

            if not profiles:
                raise EmulatorError(
                    "This emulator system does not expose selectable "
                    "controller profiles"
                )

            if requested not in profiles:
                raise EmulatorError(
                    "Unsupported controller profile: "
                    f"{requested or '<blank>'}"
                )

            game_id = str(
                game.get(
                    "id",
                    "",
                )
            ).strip()

            if not game_id:
                raise EmulatorError(
                    "Game record is missing its stable id"
                )

            payload = self._load_controller_overrides()
            games = payload["games"]

            # PRIVYHUB_PHASE_A_PS1_MULTITAP_GAME_OPTIONS
            existing = games.get(
                game_id
            )
            if not isinstance(
                existing,
                dict,
            ):
                existing = {}
            else:
                existing = dict(
                    existing
                )

            if requested == default_profile:
                existing.pop(
                    "controller_profile",
                    None,
                )
                if existing:
                    games[game_id] = existing
                else:
                    games.pop(
                        game_id,
                        None,
                    )
            else:
                existing[
                    "controller_profile"
                ] = requested
                games[game_id] = existing

            self._write_controller_overrides(
                payload
            )

            return self.controller_profile(
                game
            )

    # B49: class defaults, so a manager made without __init__ (a test's) reads RetroArch (today)
    _launch_kind: str | None = None
    _ps2: Any = None
    # B69
    _gc: Any = None
    _gc_helper_sid: int | None = None
    # B108: the board game's session (party_session.Session) while it runs, else None
    _party: Any = None
    # B110: the board's session fields while a party mini game holds the manager (else None); the mini-game layer's
    # stop hook (else None)
    _party_stash: Any = None
    _party_mg_stop_hook: Any = None
    # B139: {key: value} written into the next session config by a party mini game's own launch (set and cleared by the
    # mini-game layer around that one launch, the manager's lock held); None = today (every other launch)
    _party_session_settings: dict[str, str] | None = None
    # B71: {"discs": n, "disc": i | None} on a multi-disc PS1 session, else None (= today)
    _disc_session: dict[str, Any] | None = None
    _disc_tail: Any = None
    _disc_event: dict[str, Any] | None = None

    # PRIVYHUB_PHASE_A_PS1_MULTITAP_GAME_OPTIONS
    PS1_MULTITAP_CORE_LIBRARY = "Beetle PSX HW"
    # PRIVYHUB_PHASE_A_PS1_MULTITAP_ONOFF_FLAG
    # Product ceiling is four local players. PrivyHub therefore exposes only
    # Port-1 multitap; Port 2 is always forced disabled.
    PS1_MULTITAP_MODES = {
        "off",
        "port1",
    }
    PS1_MULTITAP_OPTION_KEYS = {
        "port1": "beetle_psx_hw_enable_multitap_port1",
        "port2": "beetle_psx_hw_enable_multitap_port2",
    }

    def ps1_multitap_capable(
        self,
        game: dict[str, Any],
    ) -> bool:
        """B63: the title's metadata says it is multitap-capable (`ps1_multitap: port1` or `ps1_multitap_capable:
        true`); unknown = not. A non-PS1 title is not."""
        if str(game.get("system", "")).strip().casefold() != "ps1":
            return False
        try:
            entry = self._load_controller_overrides()["games"].get(self._input_profile_game_id(game))
        except EmulatorError:
            return False
        if not isinstance(entry, dict):
            return False
        return (str(entry.get("ps1_multitap", "")).strip().casefold() == "port1"
                or entry.get("ps1_multitap_capable") is True)

    def ps1_multitap(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        with self.lock:
            system_id = str(
                game.get(
                    "system",
                    "",
                )
            ).strip().casefold()

            if system_id != "ps1":
                return {
                    "selectable": False,
                    "enabled": False,
                    "label": "Off",
                    "source": "unsupported_system",
                    "mode": "off",
                }

            game_id = self._input_profile_game_id(
                game
            )
            payload = self._load_controller_overrides()
            raw_override = payload[
                "games"
            ].get(
                game_id
            )

            mode = ""
            if isinstance(
                raw_override,
                dict,
            ):
                mode = str(
                    raw_override.get(
                        "ps1_multitap",
                        "",
                    )
                ).strip().casefold()

            if (
                mode
                and mode
                not in self.PS1_MULTITAP_MODES
            ):
                raise EmulatorError(
                    "Unsupported PS1 multitap mode: "
                    f"{mode}"
                )

            enabled = (
                mode
                == "port1"
            )

            return {
                "selectable": True,
                "enabled": enabled,
                "label": (
                    "On"
                    if enabled
                    else "Off"
                ),
                "source": (
                    "game_override"
                    if mode
                    else "default_off"
                ),
                "mode": (
                    "port1"
                    if enabled
                    else "off"
                ),
            }

    def set_ps1_multitap(
        self,
        game: dict[str, Any],
        enabled: bool,
    ) -> dict[str, Any]:
        with self.lock:
            system_id = str(
                game.get(
                    "system",
                    "",
                )
            ).strip().casefold()

            if system_id != "ps1":
                raise EmulatorError(
                    "PS1 multitap is only available for PlayStation games"
                )

            game_id = self._input_profile_game_id(
                game
            )
            payload = self._load_controller_overrides()
            games = payload[
                "games"
            ]

            existing = games.get(
                game_id
            )
            if not isinstance(
                existing,
                dict,
            ):
                existing = {}
            else:
                existing = dict(
                    existing
                )

            # Store Off explicitly so a previously enabled title is still
            # launched through a managed game-specific .opt with both ports
            # deterministically disabled.
            existing[
                "ps1_multitap"
            ] = (
                "port1"
                if bool(
                    enabled
                )
                else "off"
            )
            games[
                game_id
            ] = existing

            self._write_controller_overrides(
                payload
            )

            return self.ps1_multitap(
                game
            )

    # PRIVYHUB_D087_LINUX_PS1_MULTITAP_CONFIG_PATH
    def _retroarch_config_directory(
        self,
        runtime: dict[str, Any],
    ) -> Path:
        platform = str(
            runtime.get(
                "runtime_platform",
                "",
            )
        ).strip().casefold()

        executable = Path(
            runtime[
                "executable"
            ]
        ).resolve()

        if platform == "windows":
            config_directory = (
                executable.parent
                / "config"
            ).resolve()
            try:
                config_directory.relative_to(
                    self.project_root
                )
            except ValueError as exc:
                raise EmulatorError(
                    "Windows RetroArch Config directory escaped the project root"
                ) from exc
            return config_directory

        if platform == "linux":
            raw_xdg = str(
                os.environ.get(
                    "XDG_CONFIG_HOME",
                    "",
                )
            ).strip()
            if raw_xdg:
                config_home = Path(
                    os.path.expanduser(
                        raw_xdg
                    )
                )
                if not config_home.is_absolute():
                    raise EmulatorError(
                        "XDG_CONFIG_HOME must be an absolute path"
                    )
                config_home = config_home.resolve()
            else:
                config_home = (
                    Path.home()
                    / ".config"
                ).resolve()

            retroarch_root = (
                config_home
                / "retroarch"
            ).resolve()
            config_directory = (
                retroarch_root
                / "config"
            ).resolve()
            try:
                config_directory.relative_to(
                    retroarch_root
                )
            except ValueError as exc:
                raise EmulatorError(
                    "Linux RetroArch Config directory escaped its trusted root"
                ) from exc
            return config_directory

        raise EmulatorError(
            "PS1 multitap has no RetroArch Config-directory adapter for "
            f"host platform: {platform or '<blank>'}"
        )

    # PRIVYHUB_D087R1_LINUX_PS1_MULTITAP_METADATA_PATH
    def _retroarch_options_metadata_path(
        self,
        target_options: Path,
        config_directory: Path,
        runtime_platform: str,
    ) -> str:
        platform = str(runtime_platform).strip().casefold()
        target = target_options.resolve()
        if platform == "windows":
            try:
                relative = target.relative_to(self.project_root)
            except ValueError as exc:
                raise EmulatorError(
                    "Windows multitap options metadata escaped the project root"
                ) from exc
            return str(relative).replace("\\", "/")
        if platform == "linux":
            trusted_config = config_directory.resolve()
            try:
                relative = target.relative_to(trusted_config)
            except ValueError as exc:
                raise EmulatorError(
                    "Linux multitap options metadata escaped the RetroArch Config directory"
                ) from exc
            return "retroarch-config/" + str(relative).replace("\\", "/")
        raise EmulatorError(
            "PS1 multitap has no metadata-path adapter for host platform: "
            + (platform or "<blank>")
        )

    # C5-M5B: the PS1 look (companion/games/ps1_look.py)
    def _ps1_look_session_options_path(self) -> Path:
        return (
            self._project_path("data/games/retroarch/config")
            / ps1_look.SESSION_OPTIONS_NAME
        ).resolve()

    def _remove_ps1_look_session_options(self) -> None:
        try:
            self._ps1_look_session_options_path().unlink(missing_ok=True)
        except OSError:
            pass

    def _end_ps1_look_session(self) -> dict[str, Any] | None:
        written = getattr(self, "_ps1_look_written", None)
        self._ps1_look_written = None
        target = self._ps1_look_session_options_path()
        if written is None and not target.exists():
            return None
        record: dict[str, Any] = {
            "at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            "event": "ps1_look_session_end",
        }
        if written is not None:
            record.update({k: v for k, v in written.items() if k != "text"})
            try:
                after = target.read_text(encoding="utf-8")
            except OSError:
                after = None
            if after is None:
                record["rewritten_keys"] = None
            else:
                before = dict(
                    re.findall(r'(?m)^(\S+) = "([^"\n]*)"$', written["text"])
                )
                now = dict(re.findall(r'(?m)^(\S+) = "([^"\n]*)"$', after))
                record["rewritten_keys"] = {
                    k: {"written": before.get(k), "after_exit": now.get(k)}
                    for k in sorted(set(before) | set(now))
                    if before.get(k) != now.get(k)
                }
        self._remove_ps1_look_session_options()
        record["removed"] = not target.exists()
        try:
            log = self._project_path("logs/games") / "ps1_look_sessions.jsonl"
            log.parent.mkdir(parents=True, exist_ok=True)
            with log.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, sort_keys=True) + "\n")
        except OSError:
            pass
        return record

    def _prepare_ps1_look(
        self,
        game: dict[str, Any],
        runtime: dict[str, Any],
        core_path: Path,
    ) -> dict[str, Any]:
        # A stale session file never carries into another launch.
        self._ps1_look_written = None
        self._remove_ps1_look_session_options()
        name, keys, ignored = ps1_look.look_from_env()
        info: dict[str, Any] = {
            "preset": name,
            "keys": dict(keys),
            "ignored_value": ignored,
            "options_path": None,
            "applied": False,
            "cfg_text": "",
        }
        if not keys:
            return info
        system_id = str(game.get("system", "")).strip().casefold()
        if system_id != "ps1" or "psx_hw" not in core_path.name:
            info["not_applied"] = "not a Beetle PSX HW launch"
            return info
        adopted = (
            self._retroarch_config_directory(runtime)
            / ps1_look.CORE_LIBRARY
            / (ps1_look.CORE_LIBRARY + ".opt")
        ).resolve()
        target = self._ps1_look_session_options_path()
        try:
            text = ps1_look.session_options_text(
                adopted.read_text(encoding="utf-8"),
                keys,
            )
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        except (OSError, ValueError) as exc:
            raise EmulatorError(
                f"PS1 look {name} could not be prepared: {exc}"
            ) from exc
        info["options_path"] = str(target)
        info["applied"] = True
        self._ps1_look_written = {
            "preset": name,
            "keys": dict(keys),
            "options_path": str(target),
            "text": text,
        }
        info["cfg_text"] = ps1_look.session_cfg_text(
            str(name),
            str(target).replace("\\", "/"),
        )
        return info

    # B46: the content stems (hashed) whose PS1 .opt a chooser pick wrote; nothing here runs without a pick ever made
    PLAYERS_SESSION_OPTS = "data/games/retroarch/players_session_opts.json"

    def _players_session_opt_listed(
        self,
        content_path: Path,
        *,
        add: bool = False,
        remove: bool = False,
    ) -> bool:
        path = self._project_path(self.PLAYERS_SESSION_OPTS)
        key = hashlib.sha256(
            ("privyhub-opt:" + content_path.stem).encode("utf-8")
        ).hexdigest()[:16]
        try:
            stems = set(json.loads(path.read_text(encoding="utf-8")).get("stems", []))
        except (OSError, ValueError, AttributeError):
            if not add:
                return False
            stems = set()
        listed = key in stems
        if add and not listed:
            stems.add(key)
        elif remove and listed:
            stems.discard(key)
        else:
            return listed
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"stems": sorted(stems)}) + "\n", encoding="utf-8")
        return listed

    def _prepare_ps1_multitap_options(
        self,
        game: dict[str, Any],
        runtime: dict[str, Any],
        content_path: Path,
        session_mode: str | None = None,
    ) -> dict[str, Any]:
        game_id = self._input_profile_game_id(
            game
        )
        overrides = self._load_controller_overrides()
        raw_override = overrides[
            "games"
        ].get(
            game_id
        )

        mode = ""
        if isinstance(
            raw_override,
            dict,
        ):
            mode = str(
                raw_override.get(
                    "ps1_multitap",
                    "",
                )
            ).strip().casefold()

        # B46: a pick's mode replaces the metadata's for this launch (the metadata is not written)
        metadata_mode = mode
        if session_mode is not None:
            mode = str(session_mode).strip().casefold()
        elif (
            not mode
            and str(game.get("system", "")).strip().casefold() == "ps1"
            and self._players_session_opt_listed(content_path)
        ):
            # B46's stale guard: a .opt a pick wrote, now launched with no pick and no metadata value -> both off
            mode = "off"

        if not mode:
            return {
                "managed": False,
                "enabled": False,
                "mode": "off",
                "port1": False,
                "port2": False,
                "options_file": None,
                "options_source": None,
            }

        system_id = str(
            game.get(
                "system",
                "",
            )
        ).strip().casefold()
        if system_id != "ps1":
            raise EmulatorError(
                "PS1 multitap override is only valid for PlayStation games"
            )
        if mode not in self.PS1_MULTITAP_MODES:
            raise EmulatorError(
                "Unsupported PS1 multitap mode: "
                f"{mode or '<blank>'}"
            )

        config_directory = (
            self._retroarch_config_directory(
                runtime
            )
        )
        options_directory = (
            config_directory
            / self.PS1_MULTITAP_CORE_LIBRARY
        ).resolve()
        try:
            options_directory.relative_to(
                config_directory
            )
        except ValueError as exc:
            raise EmulatorError(
                "PS1 core-options directory escaped the RetroArch Config directory"
            ) from exc

        base_options = (
            options_directory
            / (self.PS1_MULTITAP_CORE_LIBRARY + ".opt")
        ).resolve()
        target_options = (
            options_directory
            / (content_path.stem + ".opt")
        ).resolve()
        try:
            base_options.relative_to(
                options_directory
            )
            target_options.relative_to(
                options_directory
            )
        except ValueError as exc:
            raise EmulatorError(
                "Generated PS1 core-options path escaped its core directory"
            ) from exc

        source_options = (
            target_options
            if target_options.is_file()
            else base_options
        )
        if not source_options.is_file():
            raise EmulatorError(
                "Beetle PSX HW core-options file is unavailable for multitap launch"
            )

        try:
            raw = source_options.read_bytes()
        except OSError as exc:
            raise EmulatorError(
                f"Unable to read Beetle PSX HW core options: {exc}"
            ) from exc
        if len(raw) > 2 * 1024 * 1024:
            raise EmulatorError(
                "Beetle PSX HW core-options file exceeds PrivyHub safety limit"
            )

        bom = raw.startswith(b"\xef\xbb\xbf")
        try:
            text = raw.decode(
                "utf-8-sig"
            )
        except UnicodeDecodeError as exc:
            raise EmulatorError(
                "Beetle PSX HW core-options file is not UTF-8"
            ) from exc
        newline = (
            "\r\n"
            if b"\r\n" in raw
            else "\n"
        )
        text = text.replace(
            "\r\n",
            "\n",
        ).replace(
            "\r",
            "\n",
        )

        port1 = (
            mode
            == "port1"
        )
        # Four-player product ceiling: never enable the second PS1 multitap.
        port2 = False

        for port, enabled in (
            ("port1", port1),
            ("port2", port2),
        ):
            key = self.PS1_MULTITAP_OPTION_KEYS[
                port
            ]
            pattern = re.compile(
                rf"(?m)^\s*{re.escape(key)}\s*=.*$"
            )
            matches = pattern.findall(
                text
            )
            if len(matches) > 1:
                raise EmulatorError(
                    "Beetle PSX HW core options contain ambiguous "
                    f"{key} assignments"
                )
            setting = (
                f'{key} = "'
                + (
                    "enabled"
                    if enabled
                    else "disabled"
                )
                + '"'
            )
            if matches:
                text = pattern.sub(
                    setting,
                    text,
                    count=1,
                )
            else:
                text = (
                    text.rstrip("\n")
                    + "\n"
                    + setting
                    + "\n"
                )

        normalized = text.rstrip(
            "\n"
        ) + "\n"
        encoded_text = normalized.replace(
            "\n",
            newline,
        ).encode(
            "utf-8"
        )
        output = (
            b"\xef\xbb\xbf"
            if bom
            else b""
        ) + encoded_text

        options_directory.mkdir(
            parents=True,
            exist_ok=True,
        )
        temporary = target_options.with_name(
            target_options.name + ".privyhub.tmp"
        )
        try:
            temporary.write_bytes(
                output
            )
            if temporary.read_bytes() != output:
                raise EmulatorError(
                    "Generated PS1 game core options failed byte verification"
                )
            temporary.replace(
                target_options
            )
        except Exception:
            try:
                temporary.unlink(
                    missing_ok=True
                )
            except OSError:
                pass
            raise

        if target_options.read_bytes() != output:
            raise EmulatorError(
                "Installed PS1 game core options failed byte verification"
            )

        # B46: a pick's .opt is listed (by a hash of the content stem); the guard's rewrite unlists it
        if session_mode is not None:
            self._players_session_opt_listed(content_path, add=True)
        elif not metadata_mode:
            self._players_session_opt_listed(content_path, remove=True)   # the guard's rewrite done

        return {
            "managed": True,
            "enabled": bool(
                port1
                or port2
            ),
            "mode": mode,
            "port1": port1,
            "port2": port2,
            "options_file": self._retroarch_options_metadata_path(
                target_options,
                config_directory,
                str(runtime.get("runtime_platform", "")),
            ),
            "options_source": (
                "existing_game_options"
                if source_options == target_options
                else "active_core_options"
            ),
        }

    # PRIVYHUB_A8_PATCH_02_RETROARCH_INPUT_ADAPTER
    # PRIVYHUB_A8_PATCH_04_DIRECTIONAL_ENDPOINTS
    # Physical source tokens describe the canonical XUSB state emitted by the
    # already-validated PHI1 -> ViGEm path. A8 remaps only RetroArch gameplay
    # bindings; it does not modify controller transport.
    A8_XINPUT_DIGITAL_SOURCES = {
        "a": "0",
        "b": "1",
        "x": "2",
        "y": "3",
        "l": "4",
        "r": "5",
        "start": "6",
        "select": "7",
        "l3": "8",
        "r3": "9",
        "up": "h0up",
        "down": "h0down",
        "left": "h0left",
        "right": "h0right",
    }
    A8_XINPUT_AXIS_DIRECTION_SOURCES = {
        "l2": "+4",
        "r2": "+5",
        "left_stick_left": "-0",
        "left_stick_right": "+0",
        # XInput Y is positive upward; RetroArch's directional axis bindings
        # therefore use +Y for physical up and -Y for physical down.
        "left_stick_up": "+1",
        "left_stick_down": "-1",
        "right_stick_left": "-2",
        "right_stick_right": "+2",
        "right_stick_up": "+3",
        "right_stick_down": "-3",
    }
    # Legacy whole-axis tokens remain accepted so existing A8.2 profiles keep
    # working. The A8.3 v4 editor writes directional endpoints instead.
    A8_XINPUT_STICK_SOURCES = {
        "left_x": ("+0", "-0"),
        "left_y": ("-1", "+1"),
        "right_x": ("+2", "-2"),
        "right_y": ("-3", "+3"),
    }
    # PRIVYHUB_D084_LINUX_A8_PLATFORM_ADAPTER
    # A8 profile source tokens are canonical physical controls. D-076 keeps
    # those semantics on Linux, but RetroArch's udev frontend sees Linux
    # joystick indices rather than the original XInput indices.
    # PRIVYHUB_D085_LINUX_UDEV_HAT_MAPPING
    A8_LINUX_UDEV_DIGITAL_SOURCES = {
        "a": "0",
        "b": "1",
        "x": "3",
        "y": "2",
        "l": "4",
        "r": "5",
        "select": "6",
        "start": "7",
        "l3": "8",
        "r3": "9",
        "up": "h0up",
        "down": "h0down",
        "left": "h0left",
        "right": "h0right",
    }
    A8_LINUX_UDEV_AXIS_DIRECTION_SOURCES = {
        "l2": "+2",
        "r2": "+5",
        "left_stick_left": "-0",
        "left_stick_right": "+0",
        "left_stick_up": "-1",
        "left_stick_down": "+1",
        "right_stick_left": "-3",
        "right_stick_right": "+3",
        "right_stick_up": "-4",
        "right_stick_down": "+4",
    }
    A8_LINUX_UDEV_STICK_SOURCES = {
        "left_x": ("+0", "-0"),
        "left_y": ("+1", "-1"),
        "right_x": ("+3", "-3"),
        "right_y": ("+4", "-4"),
    }

    A8_RETROPAD_AXIS_TARGETS = {
        "left_x": ("l_x_plus", "l_x_minus"),
        "left_y": ("l_y_plus", "l_y_minus"),
        "right_x": ("r_x_plus", "r_x_minus"),
        "right_y": ("r_y_plus", "r_y_minus"),
    }
    A8_RETROPAD_DIRECTION_TARGETS = {
        "left_stick_left": "l_x_minus",
        "left_stick_right": "l_x_plus",
        "left_stick_up": "l_y_minus",
        "left_stick_down": "l_y_plus",
        "right_stick_left": "r_x_minus",
        "right_stick_right": "r_x_plus",
        "right_stick_up": "r_y_minus",
        "right_stick_down": "r_y_plus",
    }

    @classmethod
    def _a8_runtime_source_maps(
        cls,
        runtime_platform: str,
    ) -> tuple[
        dict[str, str],
        dict[str, str],
        dict[str, tuple[str, str]],
    ]:
        platform = str(
            runtime_platform
        ).strip().casefold()

        if platform == "windows":
            return (
                cls.A8_XINPUT_DIGITAL_SOURCES,
                cls.A8_XINPUT_AXIS_DIRECTION_SOURCES,
                cls.A8_XINPUT_STICK_SOURCES,
            )

        if platform == "linux":
            return (
                cls.A8_LINUX_UDEV_DIGITAL_SOURCES,
                cls.A8_LINUX_UDEV_AXIS_DIRECTION_SOURCES,
                cls.A8_LINUX_UDEV_STICK_SOURCES,
            )

        raise EmulatorError(
            "A8 gameplay input profiles have no RetroArch source map for "
            f"host platform: {platform or '<blank>'}"
        )

    @classmethod
    def _a8_validate_runtime_mapping(
        cls,
        mapping: dict[str, dict[str, str]],
    ) -> None:
        for player in cls.INPUT_PROFILE_PLAYERS:
            player_mapping = mapping.get(
                player,
                {},
            )

            if not isinstance(
                player_mapping,
                dict,
            ):
                raise EmulatorError(
                    f"Input profile mapping for {player} is invalid"
                )

            for target, source in player_mapping.items():
                if target in cls.A8_RETROPAD_AXIS_TARGETS:
                    if source not in cls.A8_XINPUT_STICK_SOURCES:
                        raise EmulatorError(
                            "Legacy analog RetroPad targets require a whole "
                            f"analog-stick source: {player}/{target} <- {source}"
                        )
                    continue

                if (
                    source not in cls.A8_XINPUT_DIGITAL_SOURCES
                    and source not in cls.A8_XINPUT_AXIS_DIRECTION_SOURCES
                ):
                    raise EmulatorError(
                        "Directional RetroPad targets require a button, D-pad, "
                        "trigger, or stick-direction source: "
                        f"{player}/{target} <- {source}"
                    )

    @classmethod
    def _a8_retroarch_profile_lines(
        cls,
        effective: dict[str, Any],
        *,
        runtime_platform: str,
    ) -> list[str]:
        profile = effective.get(
            "profile"
        )

        if not isinstance(
            profile,
            dict,
        ):
            raise EmulatorError(
                "Effective input profile is invalid"
            )

        mapping = cls._normalize_input_mapping(
            profile.get(
                "mapping"
            )
        )
        cls._a8_validate_runtime_mapping(
            mapping
        )

        (
            digital_sources,
            axis_direction_sources,
            stick_sources,
        ) = cls._a8_runtime_source_maps(
            runtime_platform
        )

        lines: list[str] = []

        for player_index, player in enumerate(
            cls.INPUT_PROFILE_PLAYERS,
            start=1,
        ):
            player_mapping = mapping[player]

            for target in cls.INPUT_PROFILE_TARGETS:
                source = player_mapping.get(
                    target
                )

                if not source:
                    continue

                prefix = f"input_player{player_index}_"

                legacy_axis_target = cls.A8_RETROPAD_AXIS_TARGETS.get(
                    target
                )

                if legacy_axis_target is not None:
                    source_axes = stick_sources[
                        source
                    ]
                    plus_name, minus_name = legacy_axis_target
                    plus_axis, minus_axis = source_axes
                    lines.extend(
                        [
                            f'{prefix}{plus_name}_axis = "{plus_axis}"',
                            f'{prefix}{plus_name}_btn = "nul"',
                            f'{prefix}{minus_name}_axis = "{minus_axis}"',
                            f'{prefix}{minus_name}_btn = "nul"',
                        ]
                    )
                    continue

                target_name = cls.A8_RETROPAD_DIRECTION_TARGETS.get(
                    target,
                    target,
                )

                if source in digital_sources:
                    lines.extend(
                        [
                            (
                                f'{prefix}{target_name}_btn = '
                                f'"{digital_sources[source]}"'
                            ),
                            f'{prefix}{target_name}_axis = "nul"',
                        ]
                    )
                    continue

                lines.extend(
                    [
                        f'{prefix}{target_name}_btn = "nul"',
                        (
                            f'{prefix}{target_name}_axis = '
                            f'"{axis_direction_sources[source]}"'
                        ),
                    ]
                )

        return lines


    def _device_args(
        self,
        input_profile: dict[str, Any],
        ps1_multitap: dict[str, Any],
        players_plan: dict[str, Any] | None = None,
    ) -> list[str]:
        """The `--device` arguments. B46: a pick's plan replaces today's loop; None = today's list exactly."""
        if players_plan is not None:
            return list(players_plan["device_args"])
        args: list[str] = []
        libretro_device = input_profile.get(
            "libretro_device"
        )

        if isinstance(
            libretro_device,
            int,
        ):
            explicit_device_players = (
                len(self.INPUT_PROFILE_PLAYERS)
                if bool(
                    ps1_multitap.get(
                        "enabled"
                    )
                )
                else 2
            )
            for player_index in range(
                1,
                explicit_device_players + 1,
            ):
                args.append(
                    f"--device={player_index}:{libretro_device}"
                )
        return args

    def _prepare_input_override(
        self,
        game: dict[str, Any],
        runtime: dict[str, Any],
        *,
        ps1_multitap: dict[str, Any] | None = None,
    ) -> tuple[Path, dict[str, Any]]:
        """Build the active RetroArch input/controller profile.

        The native controller transport always carries both digital D-pad
        bits and true analog axes. The append-config only controls analog-to-
        digital mirroring. PS1 emulated controller selection is applied on
        the RetroArch command line at launch time because modern RetroArch
        does not honor input_libretro_device_pN from ordinary config files.
        """
        system_id = str(
            game.get("system", "")
        ).strip()

        systems = runtime["config"].get(
            "systems",
            {},
        )
        system_config = systems.get(
            system_id
        )

        if not isinstance(
            system_config,
            dict,
        ):
            raise EmulatorError(
                f"No emulator profile configured for system: {system_id}"
            )

        controls = system_config.get(
            "controls",
            {},
        )

        if controls is None:
            controls = {}

        if not isinstance(
            controls,
            dict,
        ):
            raise EmulatorError(
                f"Invalid controls profile for system: {system_id}"
            )

        analog_dpad = str(
            controls.get(
                "analog_dpad",
                "none",
            )
        ).strip().casefold()

        analog_dpad_values = {
            "none": 0,
            "left": 1,
            "right": 2,
        }

        if analog_dpad not in analog_dpad_values:
            raise EmulatorError(
                "Unsupported analog_dpad mode for "
                f"{system_id}: {analog_dpad}. "
                "Expected none, left, or right."
            )

        retroarch_value = analog_dpad_values[
            analog_dpad
        ]

        controller = self.controller_profile(
            game
        )


        # PrivyHub A8.2: named gameplay profiles are resolved only at session
        # preparation time. The Default profile produces no explicit binds,
        # preserving RetroArch's validated controller autoconfiguration.
        runtime_platform = str(
            runtime.get(
                "runtime_platform",
                "",
            )
        ).strip().casefold()
        if not runtime_platform:
            raise EmulatorError(
                "Emulator runtime did not report its host platform"
            )

        a8_input_profile = (
            self.input_profile_for_game(
                game
            )
        )
        a8_profile_lines = (
            self._a8_retroarch_profile_lines(
                a8_input_profile,
                runtime_platform=runtime_platform,
            )
        )

        config_directory = self._project_path(
            "data/games/retroarch/config"
        )
        config_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        config_path = (
            config_directory
            / "privyhub-input.cfg"
        ).resolve()

        try:
            config_path.relative_to(
                config_directory.resolve()
            )
        except ValueError as exc:
            raise EmulatorError(
                "Generated RetroArch input config escaped its data directory"
            ) from exc

        command_port = self._allocate_network_command_port()

        lines = [
            "# PrivyHub Phase A controller profile",
            "# Generated for the active emulator system; do not edit.",
            *[
                (
                    f"input_player{player_index}_analog_dpad_mode = "
                    f'"{retroarch_value}"'
                )
                for player_index in range(
                    1,
                    len(self.INPUT_PROFILE_PLAYERS) + 1,
                )
            ],
            *(
                ['game_specific_options = "true"']
                if (
                    isinstance(
                        ps1_multitap,
                        dict,
                    )
                    and bool(
                        ps1_multitap.get(
                            "managed"
                        )
                    )
                )
                else []
            ),
            # PrivyHub A2/A3 patch 03: use RetroArch's documented runtime
            # command interface instead of unproven controller meta binds.
            'network_cmd_enable = "true"',
            f'network_cmd_port = "{command_port}"',
            # B62: an N64 launch loads its core remap and never rewrites it (only with PRIVYHUB_N64=1)
            *(
                list(_n64.INPUT_CFG_LINES)
                if _n64 is not None and system_id.casefold() == _n64.SYSTEM_ID
                else []
            ),
        ]

        libretro_device = controller.get(
            "libretro_device"
        )


        if a8_profile_lines:
            lines.extend(
                [
                    "# PrivyHub A8.2 named gameplay input profile",
                    *a8_profile_lines,
                ]
            )

        config_text = (
            "\n".join(lines)
            + "\n"
        )

        try:
            config_path.write_text(
                config_text,
                encoding="utf-8",
            )
        except OSError as exc:
            raise EmulatorError(
                f"Unable to write RetroArch input override: {exc}"
            ) from exc

        self._network_cmd_port = command_port

        return (
            config_path,
            {
                "analog_dpad": analog_dpad,
                "retroarch_analog_dpad_mode": retroarch_value,
                "controller_profile": controller["profile"],
                "controller_label": controller["label"],
                "controller_source": controller["source"],

                "input_profile_id": (
                    a8_input_profile[
                        "profile_id"
                    ]
                ),
                "input_profile_name": (
                    a8_input_profile[
                        "profile_name"
                    ]
                ),
                "input_profile_source": (
                    a8_input_profile[
                        "source"
                    ]
                ),
                "input_profile_override_count": (
                    len(
                        a8_profile_lines
                    )
                ),
                "input_profile_runtime_platform": runtime_platform,
                "libretro_device": libretro_device,
                "network_cmd_port": command_port,
            },
        )


    # PRIVYHUB_A7_PATCH_11_A7_4_SOFTPATCH_MODS_ADB_FIX
    # PRIVYHUB_A7_PATCH_12_DETERMINISTIC_IPS_DERIVED_CONTENT
    IPS_MAX_PATCH_BYTES = 16 * 1024 * 1024
    IPS_MAX_OUTPUT_BYTES = 64 * 1024 * 1024

    @staticmethod
    def _ips_u24(data: bytes) -> int:
        if len(data) != 3:
            raise EmulatorError("Invalid IPS 24-bit value")
        return (data[0] << 16) | (data[1] << 8) | data[2]

    def _apply_ips_patch_bytes(
        self,
        base_bytes: bytes,
        patch_bytes: bytes,
    ) -> bytes:
        if len(patch_bytes) > self.IPS_MAX_PATCH_BYTES:
            raise EmulatorError("IPS patch exceeds PrivyHub safety limit")
        if not patch_bytes.startswith(b"PATCH"):
            raise EmulatorError("IPS patch is missing PATCH header")

        output = bytearray(base_bytes)
        cursor = 5
        records = 0

        while True:
            if cursor + 3 > len(patch_bytes):
                raise EmulatorError("IPS patch ended before EOF marker")

            if patch_bytes[cursor:cursor + 3] == b"EOF":
                cursor += 3
                break

            if cursor + 5 > len(patch_bytes):
                raise EmulatorError("IPS record header is truncated")

            offset = self._ips_u24(patch_bytes[cursor:cursor + 3])
            size = int.from_bytes(patch_bytes[cursor + 3:cursor + 5], "big")
            cursor += 5

            if size == 0:
                if cursor + 3 > len(patch_bytes):
                    raise EmulatorError("IPS RLE record is truncated")
                run_size = int.from_bytes(patch_bytes[cursor:cursor + 2], "big")
                value = patch_bytes[cursor + 2]
                cursor += 3
                if run_size <= 0:
                    raise EmulatorError("IPS RLE record has zero length")
                end = offset + run_size
                if end > self.IPS_MAX_OUTPUT_BYTES:
                    raise EmulatorError("IPS output exceeds PrivyHub safety limit")
                if end > len(output):
                    output.extend(b"\x00" * (end - len(output)))
                output[offset:end] = bytes((value,)) * run_size
            else:
                if cursor + size > len(patch_bytes):
                    raise EmulatorError("IPS data record is truncated")
                end = offset + size
                if end > self.IPS_MAX_OUTPUT_BYTES:
                    raise EmulatorError("IPS output exceeds PrivyHub safety limit")
                if end > len(output):
                    output.extend(b"\x00" * (end - len(output)))
                output[offset:end] = patch_bytes[cursor:cursor + size]
                cursor += size

            records += 1

        remaining = len(patch_bytes) - cursor
        if remaining == 3:
            truncate_size = self._ips_u24(patch_bytes[cursor:cursor + 3])
            if truncate_size > self.IPS_MAX_OUTPUT_BYTES:
                raise EmulatorError("IPS truncate size exceeds PrivyHub safety limit")
            if truncate_size < len(output):
                del output[truncate_size:]
            elif truncate_size > len(output):
                output.extend(b"\x00" * (truncate_size - len(output)))
            cursor += 3
        elif remaining != 0:
            raise EmulatorError("IPS patch has unexpected trailing bytes")

        if records == 0:
            raise EmulatorError("IPS patch contains no records")
        if len(output) > self.IPS_MAX_OUTPUT_BYTES:
            raise EmulatorError("IPS output exceeds PrivyHub safety limit")
        if bytes(output) == base_bytes:
            raise EmulatorError("IPS patch produced unchanged content")
        return bytes(output)

    def _prepare_ips_derived_content(
        self,
        content_path: Path,
        patch_path: Path,
        mod_session: dict[str, Any],
    ) -> Path:
        profile_relative = str(mod_session.get("profile_root", "")).strip()
        expected_patch_sha = str(mod_session.get("mod_sha256", "")).strip().upper()
        if not profile_relative or not expected_patch_sha:
            raise EmulatorError("IPS mod profile is incomplete")

        profile_root = self._project_path(profile_relative)
        content_root = (profile_root / "content").resolve()
        content_root.relative_to(profile_root.resolve())
        derived_path = (content_root / content_path.name).resolve()
        derived_path.relative_to(content_root)
        metadata_path = (content_root / "privyhub_derived_content.json").resolve()
        metadata_path.relative_to(content_root)

        try:
            base_bytes = content_path.read_bytes()
            patch_bytes = patch_path.read_bytes()
        except OSError as exc:
            raise EmulatorError(f"Unable to read IPS source content: {exc}") from exc

        if len(base_bytes) > self.IPS_MAX_OUTPUT_BYTES:
            raise EmulatorError("Base content exceeds PrivyHub IPS safety limit")
        patch_sha = hashlib.sha256(patch_bytes).hexdigest().upper()
        if patch_sha != expected_patch_sha:
            raise EmulatorError("Selected IPS mod changed before derivation")
        base_sha = hashlib.sha256(base_bytes).hexdigest().upper()
        derived_bytes = self._apply_ips_patch_bytes(base_bytes, patch_bytes)
        derived_sha = hashlib.sha256(derived_bytes).hexdigest().upper()

        metadata = {
            "schema": 1,
            "method": "privyhub_ips",
            "base_relative_path": str(content_path.relative_to(self.project_root)).replace("\\", "/"),
            "base_sha256": base_sha,
            "patch_relative_path": str(patch_path.relative_to(self.project_root)).replace("\\", "/"),
            "patch_sha256": patch_sha,
            "derived_filename": content_path.name,
            "derived_sha256": derived_sha,
            "derived_size_bytes": len(derived_bytes),
        }

        content_root.mkdir(parents=True, exist_ok=True)
        reusable = False
        if derived_path.is_file() and metadata_path.is_file():
            try:
                existing_metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
                reusable = (
                    existing_metadata == metadata
                    and self._sha256_file(derived_path) == derived_sha
                    and derived_path.stat().st_size == len(derived_bytes)
                )
            except (OSError, json.JSONDecodeError):
                reusable = False

        if not reusable:
            data_tmp = derived_path.with_name(derived_path.name + ".tmp")
            metadata_tmp = metadata_path.with_name(metadata_path.name + ".tmp")
            try:
                data_tmp.write_bytes(derived_bytes)
                if self._sha256_file(data_tmp) != derived_sha:
                    raise EmulatorError("Generated IPS content failed SHA-256 verification")
                metadata_tmp.write_text(
                    json.dumps(metadata, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8",
                )
                data_tmp.replace(derived_path)
                metadata_tmp.replace(metadata_path)
            except Exception:
                try:
                    data_tmp.unlink(missing_ok=True)
                except OSError:
                    pass
                try:
                    metadata_tmp.unlink(missing_ok=True)
                except OSError:
                    pass
                raise

        if self._sha256_file(derived_path) != derived_sha:
            raise EmulatorError("Installed IPS derived content failed SHA-256 verification")

        mod_session["patch_application"] = "privyhub_ips"
        mod_session["base_content_sha256"] = base_sha
        mod_session["derived_content_sha256"] = derived_sha
        mod_session["derived_content_relative_path"] = str(
            derived_path.relative_to(self.project_root)
        ).replace("\\", "/")
        return derived_path

    # A7.4 softpatch mods. These use RetroArch's frontend patch arguments and
    # deliberately reuse the proven A7.3 isolated profile storage plumbing.
    MOD_USER_CONTENT_ROOT = "data/games/user_content"
    MOD_PROFILE_ROOT = "data/games/retroarch/mod_profiles"
    MOD_PROFILE_SCHEMA = 1
    MOD_FORMAT_FLAGS = {
        ".ips": "--ips",
        ".bps": "--bps",
        ".ups": "--ups",
        ".xdelta": "--xdelta",
    }
    # Current PrivyHub cores with documented RetroArch softpatch support.
    # Beetle PSX HW explicitly reports Softpatching = unsupported.
    MOD_SUPPORTED_SYSTEMS = {"nes", "snes", "genesis"}

    @staticmethod
    def _sha256_file(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            while True:
                chunk = handle.read(1024 * 1024)
                if not chunk:
                    break
                digest.update(chunk)
        return digest.hexdigest().upper()

    def _mod_catalog_unlocked(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        game_id = str(game.get("id", "")).strip()
        system = str(game.get("system", "")).strip().casefold()
        relative_path = str(game.get("relative_path", "")).strip().replace("\\", "/")
        if not game_id or not system or not relative_path:
            raise EmulatorError("Game record is incomplete")

        managed_root = self._project_path(
            f"{self.MOD_USER_CONTENT_ROOT}/{game_id}/mods"
        )
        managed_relative = str(
            managed_root.relative_to(self.project_root)
        ).replace("\\", "/")

        if system not in self.MOD_SUPPORTED_SYSTEMS:
            return {
                "game_id": game_id,
                "system": system,
                "status": "unsupported",
                "supported": False,
                "reason": "core_softpatching_unsupported",
                "managed_directory": managed_relative,
                "mods": [],
            }

        mods: list[dict[str, Any]] = []
        if managed_root.is_dir():
            candidates = sorted(
                (
                    path
                    for path in managed_root.rglob("*")
                    if path.is_file()
                    and path.suffix.casefold() in self.MOD_FORMAT_FLAGS
                    and not path.name.startswith(".")
                ),
                key=lambda path: str(path).casefold(),
            )
            for path in candidates:
                resolved = path.resolve()
                try:
                    resolved.relative_to(managed_root.resolve())
                    project_relative = str(
                        resolved.relative_to(self.project_root)
                    ).replace("\\", "/")
                    stat = resolved.stat()
                    digest = self._sha256_file(resolved)
                except (OSError, ValueError) as exc:
                    raise EmulatorError(
                        f"Unable to validate managed mod file: {exc}"
                    ) from exc
                suffix = resolved.suffix.casefold()
                mods.append(
                    {
                        "mod_index": len(mods),
                        "filename": resolved.name,
                        "relative_path": project_relative,
                        "format": suffix.lstrip("."),
                        "cli_flag": self.MOD_FORMAT_FLAGS[suffix],
                        "sha256": digest,
                        "size_bytes": int(stat.st_size),
                    }
                )

        return {
            "game_id": game_id,
            "system": system,
            "status": "available" if mods else "empty",
            "supported": True,
            "reason": None,
            "managed_directory": managed_relative,
            "mods": mods,
        }

    def mod_catalog(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        with self.lock:
            return self._mod_catalog_unlocked(game)

    def _prepare_mod_profile_storage(
        self,
        game: dict[str, Any],
        mod_record: dict[str, Any],
    ) -> dict[str, Any]:
        identity = {
            "schema": self.MOD_PROFILE_SCHEMA,
            "game_id": str(game.get("id", "")).strip(),
            "system": str(game.get("system", "")).strip(),
            "relative_path": str(
                game.get("relative_path", "")
            ).strip().replace("\\", "/"),
            "mod_relative_path": str(mod_record.get("relative_path", "")).strip(),
            "mod_sha256": str(mod_record.get("sha256", "")).strip().upper(),
        }
        if any(not str(identity[key]).strip() for key in (
            "game_id", "system", "relative_path", "mod_relative_path", "mod_sha256"
        )):
            raise EmulatorError("Mod profile identity is incomplete")

        canonical = json.dumps(
            identity,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        profile_id = hashlib.sha256(canonical).hexdigest().upper()

        profile_root = self._project_path(self.MOD_PROFILE_ROOT)
        game_root = (profile_root / identity["game_id"]).resolve()
        game_root.relative_to(profile_root.resolve())
        root = (game_root / profile_id).resolve()
        root.relative_to(game_root)
        saves = (root / "saves").resolve()
        states = (root / "states").resolve()
        slot_index = (root / "privyhub_state_slots.json").resolve()
        profile_path = (root / "profile.json").resolve()
        for candidate in (saves, states, slot_index, profile_path):
            candidate.relative_to(root)

        metadata = {
            "schema": self.MOD_PROFILE_SCHEMA,
            "profile_id": profile_id,
            "identity": identity,
            "mod": {
                "filename": str(mod_record.get("filename", "")),
                "format": str(mod_record.get("format", "")),
                "cli_flag": str(mod_record.get("cli_flag", "")),
                "sha256": str(mod_record.get("sha256", "")).upper(),
                "relative_path": str(mod_record.get("relative_path", "")),
            },
        }

        root.mkdir(parents=True, exist_ok=True)
        saves.mkdir(parents=True, exist_ok=True)
        states.mkdir(parents=True, exist_ok=True)
        if profile_path.is_file():
            try:
                existing = json.loads(profile_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise EmulatorError(
                    f"Unable to read mod profile metadata: {exc}"
                ) from exc
            if existing != metadata:
                raise EmulatorError(
                    "Mod profile metadata does not match its deterministic identity"
                )
        else:
            temporary = profile_path.with_name(profile_path.name + ".tmp")
            try:
                temporary.write_text(
                    json.dumps(metadata, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8",
                )
                temporary.replace(profile_path)
            except OSError as exc:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
                raise EmulatorError(
                    f"Unable to write mod profile metadata: {exc}"
                ) from exc

        return {
            "profile_id": profile_id,
            "profile_path": str(profile_path.relative_to(self.project_root)).replace("\\", "/"),
            "profile_root": str(root.relative_to(self.project_root)).replace("\\", "/"),
            "savefile_directory": str(saves.relative_to(self.project_root)).replace("\\", "/"),
            "savestate_directory": str(states.relative_to(self.project_root)).replace("\\", "/"),
            "state_slot_index": str(slot_index.relative_to(self.project_root)).replace("\\", "/"),
        }

    def _prepare_mod_runtime(
        self,
        game: dict[str, Any],
        mod_index: int,
    ) -> tuple[str, Path, dict[str, Any]]:
        catalog = self._mod_catalog_unlocked(game)
        if not bool(catalog.get("supported")):
            raise EmulatorError(
                "Softpatch mods are not supported by the configured core for this system"
            )
        mods = catalog.get("mods", [])
        try:
            selected_index = int(mod_index)
        except (TypeError, ValueError) as exc:
            raise EmulatorError("Mod index must be an integer") from exc
        if (
            not isinstance(mods, list)
            or selected_index < 0
            or selected_index >= len(mods)
        ):
            raise EmulatorError("Mod index is out of range")
        record = mods[selected_index]
        if not isinstance(record, dict):
            raise EmulatorError("Selected mod record is invalid")

        patch_path = self._project_path(
            str(record.get("relative_path", "")),
            must_exist=True,
        )
        managed_root = self._project_path(
            f"{self.MOD_USER_CONTENT_ROOT}/{str(game.get('id', '')).strip()}/mods"
        )
        try:
            patch_path.resolve().relative_to(managed_root.resolve())
        except ValueError as exc:
            raise EmulatorError("Selected mod escaped managed user content") from exc
        if self._sha256_file(patch_path) != str(record.get("sha256", "")).upper():
            raise EmulatorError("Selected mod changed after catalog validation")

        profile = self._prepare_mod_profile_storage(game, record)
        session = {
            "session_kind": "mod",
            "game_id": str(game.get("id", "")).strip(),
            "mod_index": selected_index,
            "mod_filename": str(record.get("filename", "")),
            "mod_format": str(record.get("format", "")),
            "mod_relative_path": str(record.get("relative_path", "")),
            "mod_sha256": str(record.get("sha256", "")).upper(),
            **profile,
        }
        return str(record.get("cli_flag", "")), patch_path, session

    def mod_profiles(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        with self.lock:
            catalog = self._mod_catalog_unlocked(game)
            game_id = str(game.get("id", "")).strip()
            system = str(game.get("system", "")).strip()
            relative_path = str(game.get("relative_path", "")).strip().replace("\\", "/")
            result: dict[str, Any] = {
                "game_id": game_id,
                "system": system,
                "status": catalog.get("status", "unavailable"),
                "supported": bool(catalog.get("supported")),
                "reason": catalog.get("reason"),
                "profile_schema": self.MOD_PROFILE_SCHEMA,
                "profiles": [],
                "invalid_profiles": [],
            }
            if not result["supported"]:
                return result

            mods = catalog.get("mods", [])
            if not isinstance(mods, list):
                raise EmulatorError("Validated mod catalog is unavailable")
            by_identity = {
                (
                    str(item.get("relative_path", "")),
                    str(item.get("sha256", "")).upper(),
                ): item
                for item in mods
                if isinstance(item, dict)
            }

            root = self._project_path(self.MOD_PROFILE_ROOT)
            game_root = (root / game_id).resolve()
            game_root.relative_to(root.resolve())
            if not game_root.is_dir():
                return result

            for profile_root in sorted(path for path in game_root.iterdir() if path.is_dir()):
                profile_path = (profile_root / "profile.json").resolve()
                if not profile_path.is_file():
                    result["invalid_profiles"].append(
                        {"profile_id": profile_root.name, "reason": "missing_profile_metadata"}
                    )
                    continue
                try:
                    metadata = json.loads(profile_path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    result["invalid_profiles"].append(
                        {"profile_id": profile_root.name, "reason": "invalid_profile_metadata"}
                    )
                    continue
                identity = metadata.get("identity") if isinstance(metadata, dict) else None
                if not isinstance(identity, dict) or metadata.get("schema") != self.MOD_PROFILE_SCHEMA:
                    result["invalid_profiles"].append(
                        {"profile_id": profile_root.name, "reason": "invalid_profile_identity"}
                    )
                    continue
                expected_base = {
                    "schema": self.MOD_PROFILE_SCHEMA,
                    "game_id": game_id,
                    "system": system,
                    "relative_path": relative_path,
                    "mod_relative_path": str(identity.get("mod_relative_path", "")),
                    "mod_sha256": str(identity.get("mod_sha256", "")).upper(),
                }
                if identity != expected_base:
                    result["invalid_profiles"].append(
                        {"profile_id": profile_root.name, "reason": "profile_identity_mismatch"}
                    )
                    continue
                record = by_identity.get(
                    (expected_base["mod_relative_path"], expected_base["mod_sha256"])
                )
                if not isinstance(record, dict):
                    result["invalid_profiles"].append(
                        {"profile_id": profile_root.name, "reason": "mod_source_unavailable"}
                    )
                    continue
                canonical = json.dumps(
                    expected_base,
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode("utf-8")
                expected_id = hashlib.sha256(canonical).hexdigest().upper()
                if (
                    profile_root.name.upper() != expected_id
                    or str(metadata.get("profile_id", "")).upper() != expected_id
                ):
                    result["invalid_profiles"].append(
                        {"profile_id": profile_root.name, "reason": "profile_hash_mismatch"}
                    )
                    continue
                slots = self._cheat_profile_slot_summaries(
                    game,
                    expected_id,
                    profile_root,
                )
                saves_root = (profile_root / "saves").resolve()
                persistent = False
                if saves_root.is_dir():
                    try:
                        persistent = any(
                            path.is_file() and path.stat().st_size > 0
                            for path in saves_root.rglob("*")
                        )
                    except OSError:
                        persistent = False
                result["profiles"].append(
                    {
                        "profile_id": expected_id,
                        "mod_index": int(record.get("mod_index", -1)),
                        "filename": str(record.get("filename", "")),
                        "format": str(record.get("format", "")),
                        "relative_path": str(record.get("relative_path", "")),
                        "sha256": str(record.get("sha256", "")).upper(),
                        "persistent_save_present": persistent,
                        "state_slots": slots,
                        "occupied_slots": [
                            item["slot"] for item in slots if item.get("exists")
                        ],
                    }
                )
            result["profiles"].sort(key=lambda item: (str(item.get("filename", "")).casefold(), item["profile_id"]))
            return result

    # PrivyHub A7.3: generic cheat catalog/staging backend. Cheat sessions
    # use deterministic, profile-isolated save/state namespaces and fixed
    # enabled-index profiles verified through RetroArch NCI before use.
    CHEAT_MANIFEST_RELATIVE = "data/games/cheats.json"
    CHEAT_RUNTIME_ROOT = "data/games/retroarch/cheat_runtime"
    CHEAT_PROFILE_ROOT = "data/games/retroarch/cheat_profiles"
    CHEAT_PROFILE_SCHEMA = 2
    CHEAT_MAX_CODES_PER_FILE = 4096
    CHEAT_CORE_LIBRARY_NAMES = {
        "nes": "FCEUmm",
        "snes": "bsnes",
        "genesis": "BlastEm",
        "ps1": "Beetle PSX HW",
    }

    # B78: N64's core library name (the cheat runtime folder), only with PRIVYHUB_N64=1 and PRIVYHUB_N64_CHEATS not "0"
    N64_CHEAT_CORE_LIBRARY_NAME = "Mupen64Plus-Next"

    def _cheat_core_library_name(self, system_id: str) -> str | None:
        name = self.CHEAT_CORE_LIBRARY_NAMES.get(system_id)
        # B90: RetroArch looks under the library name of the core it runs: snes9x is "Snes9x" (PRIVYHUB_CHEAT_STAGED=0:
        # today's "bsnes" folder, which snes9x never reads)
        if (system_id == "snes" and name is not None and self._cheat_staged_on()
                and (os.environ.get("PRIVYHUB_SNES_CORE") or "").strip() == "snes9x"):
            return "Snes9x"
        if (name is None and _n64 is not None and system_id == _n64.SYSTEM_ID
                and (os.environ.get("PRIVYHUB_N64_CHEATS") or "").strip() != "0"):
            return self.N64_CHEAT_CORE_LIBRARY_NAME
        return name

    # PrivyHub A7.3: NCI cheat hotkeys are one-frame virtual input pulses.
    # Patch 03f runtime-validated a quiet interval on both sides of CHEAT_TOGGLE.
    CHEAT_TOGGLE_SETTLE_SECONDS = 0.25

    _CHEAT_COUNT_RE = re.compile(
        r'^\s*cheats\s*=\s*["\']?([0-9]+)["\']?\s*$',
        re.IGNORECASE,
    )
    _CHEAT_KEY_RE = re.compile(
        r'^\s*cheat([0-9]+)_([A-Za-z0-9_]+)\s*=\s*(.*?)\s*$',
    )

    @staticmethod
    def _cheat_scalar_text(value: str) -> str:
        text = str(value).strip()
        if len(text) >= 2 and text[0] == text[-1] and text[0] in ('"', "'"):
            text = text[1:-1]
        return text

    def _cleanup_cheat_runtime(self) -> str | None:
        root = self._project_path(self.CHEAT_RUNTIME_ROOT)
        if not root.exists():
            return None
        try:
            shutil.rmtree(root)
            return None
        except OSError as exc:
            return str(exc)

    def _read_cheat_source(
        self,
        relative_path: str,
        expected_sha256: str,
    ) -> dict[str, Any]:
        source = self._project_path(
            relative_path,
            must_exist=True,
        )
        try:
            raw = source.read_bytes()
            text = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise EmulatorError(
                f"Unable to read cached cheat file: {exc}"
            ) from exc

        digest = hashlib.sha256(raw).hexdigest().upper()
        wanted_digest = str(expected_sha256).strip().upper()
        if not wanted_digest or digest != wanted_digest:
            raise EmulatorError(
                "Cached cheat file SHA-256 does not match its A7.2 manifest"
            )

        declared_count: int | None = None
        fields: dict[int, dict[str, str]] = {}

        for line in text.splitlines():
            count_match = self._CHEAT_COUNT_RE.match(line)
            if count_match is not None:
                declared_count = int(count_match.group(1))
                continue

            key_match = self._CHEAT_KEY_RE.match(line)
            if key_match is None:
                continue

            index = int(key_match.group(1))
            key = key_match.group(2).casefold()
            value = key_match.group(3)
            fields.setdefault(index, {})[key] = value

        if (
            declared_count is None
            or declared_count < 1
            or declared_count > self.CHEAT_MAX_CODES_PER_FILE
        ):
            raise EmulatorError(
                "Cached cheat file has an invalid declared cheat count"
            )

        if any(index >= declared_count for index in fields):
            raise EmulatorError(
                "Cached cheat file references an index beyond its declared count"
            )

        entries: list[dict[str, Any]] = []
        for index in range(declared_count):
            item = fields.get(index, {})
            description = self._cheat_scalar_text(
                item.get("desc", "")
            ).strip()
            code = self._cheat_scalar_text(
                item.get("code", "")
            ).strip()
            enabled = self._cheat_scalar_text(
                item.get("enable", "false")
            ).strip().casefold()

            # B85: a named entry with an empty code is a heading row of RetroArch's list (hidden by the cleaner);
            # PRIVYHUB_CHEAT_CLEAN=0 -> today's refusal of the whole file
            if not description or (not code and not _cheat_clean.enabled()):
                raise EmulatorError(
                    "Cached cheat file is missing a cheat description or payload"
                )

            if enabled in {"true", "yes", "1"}:
                raise EmulatorError(
                    "PrivyHub refuses a cached cheat source containing pre-enabled cheats"
                )

            entries.append(
                {
                    "index": index,
                    "description": description,
                    "enabled": False,
                }
            )

        return {
            "path": source,
            "raw": raw,
            "sha256": digest,
            "cheat_count": declared_count,
            "entries": entries,
        }

    def _cheat_catalog_unlocked(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        """B81: today's catalog, then the user's own `.cht` files for a PS1 / SNES title (none: today's dict)."""
        import cheat_dropins as _dropins
        if not _dropins.enabled():
            return self._cheat_catalog_base_unlocked(game)
        files = _dropins.user_cht_files(self.project_root, game)
        if not files:
            return self._cheat_catalog_base_unlocked(game)
        manifest = self.project_root / self.CHEAT_MANIFEST_RELATIVE
        if manifest.is_file():
            base = self._cheat_catalog_base_unlocked(game)
        else:   # today's "no record" shape: the user's files need no fetched manifest
            base = {"game_id": str(game.get("id", "")).strip(), "system": str(game.get("system", "")).strip(),
                    "status": "no_manifest_record", "activation_available": False,
                    "activation_locked_reason": "isolated_cheat_profile_launch_required", "sources": []}
        sources = list(base.get("sources") or [])
        skipped = 0
        for f in files:
            rel = f.relative_to(self.project_root).as_posix()
            try:
                digest = hashlib.sha256(f.read_bytes()).hexdigest().upper()
                parsed = self._read_cheat_source(rel, digest)
            except (OSError, EmulatorError):
                skipped += 1
                continue
            sources.append({"source_index": len(sources), "provider": _dropins.USER_PROVIDER, "filename": f.name,
                            "local_path": rel, "sha256": parsed["sha256"], "cheat_count": parsed["cheat_count"],
                            "entries": parsed["entries"]})
        out = dict(base)
        out["sources"] = sources
        if sources:
            out["status"] = "cached"
        out["user_files_skipped"] = skipped
        return out

    def _cheat_catalog_base_unlocked(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        game_id = str(game.get("id", "")).strip()
        relative_path = str(
            game.get("relative_path", "")
        ).strip().replace("\\", "/")
        system_id = str(game.get("system", "")).strip()

        if not game_id or not relative_path or not system_id:
            raise EmulatorError("Game record is incomplete")

        manifest = self._project_path(
            self.CHEAT_MANIFEST_RELATIVE,
            must_exist=True,
        )
        try:
            payload = json.loads(
                manifest.read_text(encoding="utf-8-sig")
            )
        except (OSError, json.JSONDecodeError) as exc:
            raise EmulatorError(
                f"Unable to read cheat manifest: {exc}"
            ) from exc

        games = payload.get("games") if isinstance(payload, dict) else None
        if not isinstance(games, dict):
            raise EmulatorError("Cheat manifest games entry is invalid")

        record = games.get(game_id)
        if not isinstance(record, dict):
            return {
                "game_id": game_id,
                "system": system_id,
                "status": "no_manifest_record",
                "activation_available": False,
                "activation_locked_reason": (
                    "isolated_cheat_profile_launch_required"
                ),
                "sources": [],
            }

        if str(record.get("id", "")).strip() != game_id:
            raise EmulatorError("Cheat manifest game identity mismatch")
        if str(record.get("system", "")).strip() != system_id:
            raise EmulatorError("Cheat manifest system identity mismatch")
        if str(record.get("relative_path", "")).strip().replace("\\", "/") != relative_path:
            raise EmulatorError("Cheat manifest content identity mismatch")

        status = str(record.get("status", "")).strip()
        raw_files = record.get("files", [])
        if status != "cached" or not isinstance(raw_files, list):
            return {
                "game_id": game_id,
                "system": system_id,
                "status": status or "unavailable",
                "activation_available": False,
                "activation_locked_reason": (
                    "isolated_cheat_profile_launch_required"
                ),
                "sources": [],
            }

        sources: list[dict[str, Any]] = []
        for source_index, file_record in enumerate(raw_files):
            if not isinstance(file_record, dict):
                raise EmulatorError("Cheat manifest source record is invalid")

            local_path = str(file_record.get("local_path", "")).strip()
            local_sha256 = str(file_record.get("local_sha256", "")).strip()
            if not local_path or not local_sha256:
                raise EmulatorError("Cheat manifest source record is incomplete")

            parsed = self._read_cheat_source(
                local_path,
                local_sha256,
            )
            manifest_count = int(file_record.get("cheat_count", 0) or 0)
            if manifest_count != int(parsed["cheat_count"]):
                raise EmulatorError(
                    "Cheat source count does not match its A7.2 manifest"
                )

            sources.append(
                {
                    "source_index": source_index,
                    "provider": str(record.get("provider", "libretro")),
                    "filename": str(file_record.get("local_filename", "")).strip(),
                    "local_path": local_path.replace("\\", "/"),
                    "sha256": parsed["sha256"],
                    "cheat_count": parsed["cheat_count"],
                    "entries": parsed["entries"],
                }
            )

        return {
            "game_id": game_id,
            "system": system_id,
            "status": "cached",
            "activation_available": False,
            "activation_locked_reason": (
                "isolated_cheat_profile_launch_required"
            ),
            "sources": sources,
        }

    def cheat_catalog(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        with self.lock:
            self._dropin_folders_once()   # B81
            ext = self._ext_cheat_catalog(game)   # B79 / B81: None = today's code
            if ext is not None:
                return {k: v for k, v in ext.items() if not k.startswith("_")}   # the disc id stays on the hub
            return self._cheat_catalog_unlocked(game)

    # --- B79: GameCube's codes from Dolphin's bundled files (no download) ------------------------------------------

    def _ext_cheat_catalog(self, game: dict[str, Any]) -> dict[str, Any] | None:
        """The onn's Cheats list for a title whose cheats are not RetroArch's (None = today's code path)."""
        system_id = str(game.get("system", "")).strip().casefold()
        if _gc is not None and system_id == _gc.SYSTEM_ID:
            import gc_cheats as _gc_cheats
            if _gc_cheats.enabled():
                return self._gc_cheat_catalog(game)
        if _ps2 is not None and system_id == _ps2.SYSTEM_ID and self._ps2_dropins_on():
            return self._ps2_cheat_catalog(game)
        return None

    # --- B81: the user's PS2 .pnach files (no download) -----------------------------------------------------------

    def _dropin_folders_once(self) -> None:
        """B81: the empty drop-in folders, made at the first Cheats list this process serves (knob 0: never)."""
        if getattr(self, "_dropin_folders_done", False):
            return
        self._dropin_folders_done = True
        import cheat_dropins as _dropins
        if _dropins.enabled():
            _dropins.ensure_folders(self.project_root, _ps2 is not None)

    @staticmethod
    def _ps2_dropins_on() -> bool:
        import cheat_dropins as _dropins
        import ps2_patches as _patches
        return _dropins.enabled() and _patches.enabled()

    def _ps2_cheat_catalog(self, game: dict[str, Any]) -> dict[str, Any]:
        import cheat_dropins as _dropins
        import ps2_patches as _patches
        result: dict[str, Any] = {"game_id": str(game.get("id", "")).strip(), "system": _ps2.SYSTEM_ID,
                                  "status": "unavailable", "provider": _dropins.PNACH_PROVIDER,
                                  "activation_available": False,
                                  "activation_locked_reason": "isolated_cheat_profile_launch_required", "sources": []}
        ids = _patches.title_ids(self.project_root, game, Path(self.project_root) / _ps2.DATA_DIR / "logs")
        if ids is None:   # PCSX2 has not shown this title's serial yet (its first PrivyHub launch)
            return result
        files = _dropins.pnach_files(self.project_root, ids[0])
        result["status"] = "cached" if files else "no_files"
        if files:
            result["sources"] = [{"source_index": 0, "provider": _dropins.PNACH_PROVIDER,
                                  "filename": _dropins.PNACH_SOURCE_NAME, "cheat_count": len(files),
                                  "entries": [{"index": i, "description": f.name, "kind": "pnach"}
                                              for i, f in enumerate(files)]}]
        result["_ids"] = ids
        result["_files"] = files
        return result

    def _ps2_cheat_pick(self, game: dict[str, Any], source_index: Any,
                        indexes: list[int] | tuple[int, ...] | None) -> dict[str, Any]:
        catalog = self._ps2_cheat_catalog(game)
        try:
            src = int(source_index)
        except (TypeError, ValueError) as exc:
            raise EmulatorError("Cheat source index must be an integer") from exc
        files = catalog.get("_files") or []
        if src != 0 or not files:
            raise EmulatorError("No PS2 cheat files are available for this game")
        picked = sorted({int(i) for i in (indexes or [])})
        if not picked:
            raise EmulatorError("Select at least one cheat")
        if any(i < 0 or i >= len(files) for i in picked):
            raise EmulatorError("Cheat index is out of range")
        return {"ids": catalog["_ids"], "files": [files[i] for i in picked]}

    def _gc_cheat_catalog(self, game: dict[str, Any]) -> dict[str, Any]:
        import gc_cheats as _gc_cheats
        game_id = str(game.get("id", "")).strip()
        result: dict[str, Any] = {"game_id": game_id, "system": _gc.SYSTEM_ID, "status": "no_codes",
                                  "provider": _gc_cheats.PROVIDER, "activation_available": False,
                                  "activation_locked_reason": "isolated_cheat_profile_launch_required",
                                  "sources": []}
        root = self.project_root
        try:
            content = _gc.resolve_title(_gc.read_dir(root), str(game.get("relative_path", "")))
            appimage = _gc.find_appimage(root)
            st, ast = content.stat(), appimage.stat()
        except (_gc.GCError, OSError):
            result["status"] = "unavailable"
            return result
        key = (game_id, st.st_size, st.st_mtime_ns, str(appimage), ast.st_mtime_ns)
        cache = getattr(self, "_gc_cheat_cache", None)
        if cache is None:
            cache = self._gc_cheat_cache = {}
        if key not in cache:
            gid = _gc_cheats.disc_id(content)
            codes = (_gc_cheats.codes_for(gid, lambda name: _gc_cheats.read_bundled(appimage, name))
                     if gid else [])
            cache[key] = (gid, codes)
        gid, codes = cache[key]
        result["game_id_known"] = gid is not None
        if codes:
            result["status"] = "cached"
            result["sources"] = [{"source_index": 0, "provider": _gc_cheats.PROVIDER,
                                  "filename": _gc_cheats.SOURCE_NAME, "cheat_count": len(codes),
                                  "entries": [dict(c) for c in codes]}]
        result["_gid"] = gid
        return result

    def _gc_cheat_pick(self, game: dict[str, Any], source_index: Any,
                       indexes: list[int] | tuple[int, ...] | None) -> dict[str, Any]:
        catalog = self._gc_cheat_catalog(game)
        sources = catalog.get("sources") or []
        try:
            src = int(source_index)
        except (TypeError, ValueError) as exc:
            raise EmulatorError("Cheat source index must be an integer") from exc
        if src != 0 or not sources:
            raise EmulatorError("No Dolphin codes are available for this game")
        entries = sources[0]["entries"]
        picked = sorted({int(i) for i in (indexes or [])})
        if not picked:
            raise EmulatorError("Select at least one cheat")
        if any(i < 0 or i >= len(entries) for i in picked):
            raise EmulatorError("Cheat index is out of range")
        ar = [entries[i]["description"] for i in picked if entries[i]["kind"] == "ar"]
        gecko = [entries[i]["description"] for i in picked if entries[i]["kind"] == "gecko"]
        return {"gid": catalog["_gid"], "ar": ar, "gecko": gecko, "count": len(picked)}

    def _cheat_profile_slot_summaries(
        self,
        game: dict[str, Any],
        profile_id: str,
        profile_root: Path,
    ) -> list[dict[str, Any]]:
        summaries = [
            {
                "slot": slot,
                "exists": False,
                "invalid": False,
                "overwrite_requires_confirmation": False,
            }
            for slot in self.SAVE_STATE_SLOTS
        ]

        index_path = (profile_root / "privyhub_state_slots.json").resolve()
        index_path.relative_to(profile_root.resolve())
        if not index_path.is_file():
            return summaries

        try:
            payload = json.loads(index_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            for item in summaries:
                item["invalid"] = True
                item["invalid_reason"] = "invalid_slot_index"
                item["overwrite_requires_confirmation"] = True
            return summaries

        games = payload.get("games") if isinstance(payload, dict) else None
        if not isinstance(games, dict):
            for item in summaries:
                item["invalid"] = True
                item["invalid_reason"] = "invalid_slot_index"
                item["overwrite_requires_confirmation"] = True
            return summaries

        relative_path = str(game.get("relative_path", "")).strip().replace("\\", "/")
        system = str(game.get("system", "")).strip()
        game_key = system.casefold() + "::" + relative_path.casefold()
        entry = games.get(game_key)
        if not isinstance(entry, dict):
            return summaries

        if str(entry.get("cheat_profile_id", "")).strip().upper() != profile_id.upper():
            for item in summaries:
                item["invalid"] = True
                item["invalid_reason"] = "profile_identity_mismatch"
                item["overwrite_requires_confirmation"] = True
            return summaries

        slots = entry.get("slots")
        if not isinstance(slots, dict):
            return summaries

        states_root = (profile_root / "states").resolve()
        for item in summaries:
            record = slots.get(str(item["slot"]))
            if not isinstance(record, dict):
                continue
            relative = str(record.get("state_file", "")).strip()
            if not relative:
                item["invalid"] = True
                item["invalid_reason"] = "missing_state_file"
                item["overwrite_requires_confirmation"] = True
                continue
            try:
                path = self._project_path(relative, must_exist=True)
                path.relative_to(states_root)
                stat = path.stat()
            except (EmulatorError, OSError, ValueError):
                item["invalid"] = True
                item["invalid_reason"] = "profile_state_path_mismatch"
                item["overwrite_requires_confirmation"] = True
                continue
            if stat.st_size <= 0:
                item["invalid"] = True
                item["invalid_reason"] = "zero_byte_state"
                item["overwrite_requires_confirmation"] = True
                continue
            item.update(
                {
                    "exists": True,
                    "size_bytes": int(stat.st_size),
                    "modified_unix_ms": int(stat.st_mtime * 1000),
                    "state_file": str(path.relative_to(self.project_root)).replace("\\", "/"),
                    "overwrite_requires_confirmation": True,
                }
            )
        return summaries

    def cheat_profiles(
        self,
        game: dict[str, Any],
    ) -> dict[str, Any]:
        with self.lock:
            self._dropin_folders_once()   # B81
            ext = self._ext_cheat_catalog(game)   # B79 / B81: no saved cheat profiles for these (None = today)
            if ext is not None:
                return {"game_id": ext["game_id"], "system": ext["system"], "status": ext["status"],
                        "profile_schema": self.CHEAT_PROFILE_SCHEMA, "profiles": [], "legacy_profiles_ignored": 0,
                        "invalid_profiles": []}
            catalog = self._cheat_catalog_unlocked(game)
            game_id = str(game.get("id", "")).strip()
            system = str(game.get("system", "")).strip()
            relative_path = str(game.get("relative_path", "")).strip().replace("\\", "/")
            if not game_id or not system or not relative_path:
                raise EmulatorError("Game record is incomplete")

            result: dict[str, Any] = {
                "game_id": game_id,
                "system": system,
                "status": catalog.get("status", "unavailable"),
                "profile_schema": self.CHEAT_PROFILE_SCHEMA,
                "profiles": [],
                "legacy_profiles_ignored": 0,
                "invalid_profiles": [],
            }
            if catalog.get("status") != "cached":
                return result

            sources = catalog.get("sources", [])
            if not isinstance(sources, list):
                raise EmulatorError("Validated cheat sources are unavailable")

            profile_root = self._project_path(self.CHEAT_PROFILE_ROOT)
            game_root = (profile_root / game_id).resolve()
            game_root.relative_to(profile_root.resolve())
            if not game_root.is_dir():
                return result

            for root in sorted(path for path in game_root.iterdir() if path.is_dir()):
                profile_path = (root / "profile.json").resolve()
                try:
                    profile_path.relative_to(root.resolve())
                except ValueError:
                    continue
                if not profile_path.is_file():
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "missing_profile_metadata"}
                    )
                    continue
                try:
                    metadata = json.loads(profile_path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "invalid_profile_metadata"}
                    )
                    continue
                if not isinstance(metadata, dict):
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "invalid_profile_metadata"}
                    )
                    continue
                schema = metadata.get("schema")
                if schema != self.CHEAT_PROFILE_SCHEMA:
                    result["legacy_profiles_ignored"] += 1
                    continue
                identity = metadata.get("identity")
                if not isinstance(identity, dict):
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "invalid_profile_identity"}
                    )
                    continue
                try:
                    source_index = int(identity.get("source_index"))
                except (TypeError, ValueError):
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "invalid_source_index"}
                    )
                    continue
                if source_index < 0 or source_index >= len(sources):
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "source_index_out_of_range"}
                    )
                    continue
                source = sources[source_index]
                raw_indexes = identity.get("enabled_cheat_indexes")
                if not isinstance(raw_indexes, list) or any(isinstance(v, bool) for v in raw_indexes):
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "invalid_enabled_indexes"}
                    )
                    continue
                try:
                    enabled_indexes = [int(value) for value in raw_indexes]
                except (TypeError, ValueError):
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "invalid_enabled_indexes"}
                    )
                    continue
                if enabled_indexes != sorted(set(enabled_indexes)):
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "invalid_enabled_indexes"}
                    )
                    continue

                entries = source.get("entries", [])
                entry_by_index = {
                    int(item["index"]): item
                    for item in entries
                    if isinstance(item, dict) and isinstance(item.get("index"), int)
                }
                if any(index not in entry_by_index for index in enabled_indexes):
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "enabled_index_out_of_range"}
                    )
                    continue

                expected_identity = {
                    "schema": self.CHEAT_PROFILE_SCHEMA,
                    "game_id": game_id,
                    "system": system,
                    "relative_path": relative_path,
                    "source_index": source_index,
                    "source_sha256": str(source.get("sha256", "")).upper(),
                    "enabled_cheat_indexes": enabled_indexes,
                }
                if identity != expected_identity:
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "profile_identity_mismatch"}
                    )
                    continue
                canonical = json.dumps(
                    expected_identity,
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode("utf-8")
                expected_profile_id = hashlib.sha256(canonical).hexdigest().upper()
                if (
                    root.name.upper() != expected_profile_id
                    or str(metadata.get("profile_id", "")).strip().upper() != expected_profile_id
                ):
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "profile_hash_mismatch"}
                    )
                    continue

                expected_enabled = [
                    {
                        "index": index,
                        "description": str(entry_by_index[index].get("description", "")),
                    }
                    for index in enabled_indexes
                ]
                if metadata.get("enabled_cheats") != expected_enabled:
                    result["invalid_profiles"].append(
                        {"profile_id": root.name, "reason": "enabled_cheat_metadata_mismatch"}
                    )
                    continue

                slots = self._cheat_profile_slot_summaries(
                    game,
                    expected_profile_id,
                    root,
                )
                saves_root = (root / "saves").resolve()
                saves_root.relative_to(root.resolve())
                persistent_save_present = False
                if saves_root.is_dir():
                    try:
                        persistent_save_present = any(
                            path.is_file() and path.stat().st_size > 0
                            for path in saves_root.rglob("*")
                        )
                    except OSError:
                        persistent_save_present = False

                result["profiles"].append(
                    {
                        "profile_id": expected_profile_id,
                        "source_index": source_index,
                        "source_filename": str(source.get("filename", "")),
                        "source_sha256": str(source.get("sha256", "")).upper(),
                        "enabled_cheat_indexes": enabled_indexes,
                        "enabled_cheats": expected_enabled,
                        "persistent_save_present": persistent_save_present,
                        "state_slots": slots,
                        "occupied_slots": [
                            item["slot"] for item in slots if item.get("exists")
                        ],
                    }
                )

            result["profiles"].sort(key=lambda item: item["profile_id"])
            return result

    def _prepare_cheat_profile_storage(
        self,
        game: dict[str, Any],
        source_record: dict[str, Any],
        enabled_indexes: list[int] | tuple[int, ...] | None,
    ) -> dict[str, Any]:
        raw_indexes = [] if enabled_indexes is None else list(enabled_indexes)
        normalized: list[int] = []
        for value in raw_indexes:
            if isinstance(value, bool):
                raise EmulatorError("Cheat indexes must be integers")
            try:
                index = int(value)
            except (TypeError, ValueError) as exc:
                raise EmulatorError("Cheat indexes must be integers") from exc
            normalized.append(index)

        if len(set(normalized)) != len(normalized):
            raise EmulatorError("Cheat profile contains duplicate indexes")

        normalized.sort()
        entries = source_record.get("entries", [])
        if not isinstance(entries, list):
            raise EmulatorError("Validated cheat source entries are unavailable")

        entry_by_index = {
            int(item.get("index")): item
            for item in entries
            if isinstance(item, dict) and isinstance(item.get("index"), int)
        }
        for index in normalized:
            if index not in entry_by_index:
                raise EmulatorError("Cheat profile index is out of range")

        identity = {
            "schema": self.CHEAT_PROFILE_SCHEMA,
            "game_id": str(game.get("id", "")).strip(),
            "system": str(game.get("system", "")).strip(),
            "relative_path": str(
                game.get("relative_path", "")
            ).strip().replace("\\", "/"),
            "source_index": int(source_record["source_index"]),
            "source_sha256": str(source_record["sha256"]).upper(),
            "enabled_cheat_indexes": normalized,
        }
        if not identity["game_id"] or not identity["system"] or not identity["relative_path"]:
            raise EmulatorError("Game record is incomplete")

        canonical = json.dumps(
            identity,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        profile_id = hashlib.sha256(canonical).hexdigest().upper()

        profile_root = self._project_path(self.CHEAT_PROFILE_ROOT)
        game_root = (profile_root / identity["game_id"]).resolve()
        game_root.relative_to(profile_root.resolve())
        root = (game_root / profile_id).resolve()
        root.relative_to(game_root)

        savefile_directory = (root / "saves").resolve()
        savestate_directory = (root / "states").resolve()
        state_slot_index = (root / "privyhub_state_slots.json").resolve()
        profile_path = (root / "profile.json").resolve()
        for candidate in (
            savefile_directory,
            savestate_directory,
            state_slot_index,
            profile_path,
        ):
            candidate.relative_to(root)

        enabled = [
            {
                "index": index,
                "description": str(entry_by_index[index].get("description", "")),
            }
            for index in normalized
        ]
        metadata = {
            "schema": self.CHEAT_PROFILE_SCHEMA,
            "profile_id": profile_id,
            "identity": identity,
            "source_filename": str(source_record.get("filename", "")),
            "enabled_cheats": enabled,
        }

        root.mkdir(parents=True, exist_ok=True)
        savefile_directory.mkdir(parents=True, exist_ok=True)
        savestate_directory.mkdir(parents=True, exist_ok=True)

        if profile_path.is_file():
            try:
                existing = json.loads(profile_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise EmulatorError(
                    f"Unable to read cheat profile metadata: {exc}"
                ) from exc
            if existing != metadata:
                raise EmulatorError(
                    "Cheat profile metadata does not match its deterministic identity"
                )
        else:
            temporary = profile_path.with_name(profile_path.name + ".tmp")
            try:
                temporary.write_text(
                    json.dumps(metadata, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8",
                )
                temporary.replace(profile_path)
            except OSError as exc:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
                raise EmulatorError(
                    f"Unable to write cheat profile metadata: {exc}"
                ) from exc

        return {
            "profile_id": profile_id,
            "profile_path": str(
                profile_path.relative_to(self.project_root)
            ).replace("\\", "/"),
            "profile_root": str(root.relative_to(self.project_root)).replace(
                "\\", "/"
            ),
            "savefile_directory": str(
                savefile_directory.relative_to(self.project_root)
            ).replace("\\", "/"),
            "savestate_directory": str(
                savestate_directory.relative_to(self.project_root)
            ).replace("\\", "/"),
            "state_slot_index": str(
                state_slot_index.relative_to(self.project_root)
            ).replace("\\", "/"),
            "enabled_cheat_indexes": normalized,
            "enabled_cheats": enabled,
        }

    def _prepare_cheat_runtime(
        self,
        game: dict[str, Any],
        content_path: Path,
        source_index: int,
        enabled_indexes: list[int] | tuple[int, ...] | None = None,
    ) -> tuple[Path, dict[str, Any]]:
        catalog = self._cheat_catalog_unlocked(game)
        if catalog.get("status") != "cached":
            raise EmulatorError("No cached cheats are available for this game")

        try:
            selected_index = int(source_index)
        except (TypeError, ValueError) as exc:
            raise EmulatorError("Cheat source index must be an integer") from exc

        sources = catalog.get("sources", [])
        if (
            not isinstance(sources, list)
            or selected_index < 0
            or selected_index >= len(sources)
        ):
            raise EmulatorError("Cheat source index is out of range")

        system_id = str(game.get("system", "")).strip()
        core_library_name = self._cheat_core_library_name(system_id)   # B78
        if not core_library_name:
            raise EmulatorError(
                f"No validated RetroArch cheat library name for system: {system_id}"
            )

        cleanup_error = self._cleanup_cheat_runtime()
        if cleanup_error:
            raise EmulatorError(
                "Unable to clean prior cheat runtime staging: " + cleanup_error
            )

        source_record = sources[selected_index]
        parsed = self._read_cheat_source(
            str(source_record["local_path"]),
            str(source_record["sha256"]),
        )

        root = self._project_path(self.CHEAT_RUNTIME_ROOT)
        target_dir = (root / core_library_name).resolve()
        target_dir.relative_to(self.project_root)
        target_dir.mkdir(parents=True, exist_ok=True)
        target = (target_dir / f"{content_path.stem}.cht").resolve()
        target.relative_to(root.resolve())
        temporary = target.with_name(target.name + ".tmp")

        # B90: on a measured core with picks, only the session's cheats, each enabled (else today's whole file)
        staged_build: dict[str, Any] | None = None
        if (self._cheat_staged_on() and core_library_name in self.CHEAT_STAGED_CORES
                and enabled_indexes is not None and len(list(enabled_indexes)) > 0):
            try:
                staged_build = self._staged_cheat_file(parsed["raw"], list(enabled_indexes))
            except (ValueError, TypeError, UnicodeDecodeError):
                staged_build = None   # the profile storage below refuses the picks with today's message
        staged_bytes = staged_build["bytes"] if staged_build is not None else parsed["raw"]

        try:
            temporary.write_bytes(staged_bytes)
            temporary.replace(target)
        except OSError as exc:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
            self._cleanup_cheat_runtime()
            raise EmulatorError(
                f"Unable to stage cheat source: {exc}"
            ) from exc

        staged_sha = hashlib.sha256(target.read_bytes()).hexdigest().upper()
        if staged_build is not None:   # B90: the staged bytes against what was built; the source was verified on read
            if staged_sha != staged_build["session"]["staged"]["sha256"]:
                self._cleanup_cheat_runtime()
                raise EmulatorError("Staged cheat source failed SHA-256 verification")
            staged_sha = str(source_record["sha256"]).upper()
        elif staged_sha != str(source_record["sha256"]).upper():
            self._cleanup_cheat_runtime()
            raise EmulatorError("Staged cheat source failed SHA-256 verification")

        # B87: RetroArch looks for the file under the content's name with one more dot-suffix stripped ("X v1.1.v64" ->
        # "X v1.cht"); the same bytes under that name too when it differs (PRIVYHUB_CHEAT_READY=0: today's one file)
        retroarch_name = self._retroarch_cheat_name(content_path)
        if retroarch_name is not None:
            try:
                (target_dir / f"{retroarch_name}.cht").resolve().relative_to(root.resolve())
                (target_dir / f"{retroarch_name}.cht").write_bytes(staged_bytes)
            except (OSError, ValueError) as exc:
                self._cleanup_cheat_runtime()
                raise EmulatorError(f"Unable to stage cheat source: {exc}") from exc

        try:
            profile = self._prepare_cheat_profile_storage(
                game,
                source_record,
                enabled_indexes,
            )
        except Exception:
            self._cleanup_cheat_runtime()
            raise

        session = {
            "session_kind": "cheat",
            "game_id": str(game.get("id", "")).strip(),
            "source_index": selected_index,
            "source_filename": source_record["filename"],
            "source_sha256": staged_sha,
            "cheat_count": source_record["cheat_count"],
            "entries": source_record["entries"],
            "staged_file": str(
                target.relative_to(self.project_root)
            ).replace("\\", "/"),
            **profile,
            "activation_available": False,
            "activation_locked_reason": (
                "isolated_cheat_profile_launch_required"
            ),
        }
        if staged_build is not None:
            session.update(staged_build["session"])
        return root, session

    def active_cheats(self) -> dict[str, Any]:
        with self.lock:
            self._refresh_process()
            if self.process is None or self.process.poll() is not None:
                raise EmulatorError("No PrivyHub game session is running")

            if (
                self._active_cheat_session is None
                or self._active_cheat_session.get("session_kind", "cheat") != "cheat"
            ):
                return {
                    "active": False,
                    "activation_available": False,
                    "activation_locked_reason": "cheat_source_not_staged",
                }

            return {
                "active": True,
                **dict(self._active_cheat_session),
            }

    def _wait_for_cheat_state_line(
        self,
        offset: int,
        *,
        index: int,
        description: str,
        timeout: float = 1.0,
    ) -> tuple[str, bool] | None:
        marker = f"Cheat #{int(index)}: {str(description).strip()}: "
        wanted = marker.casefold()
        deadline = time.monotonic() + max(0.25, float(timeout))
        while time.monotonic() < deadline:
            for line in reversed(self._retroarch_session_log_since(offset)):
                folded = line.casefold().strip()
                if wanted not in folded:
                    continue
                if folded.endswith(": on"):
                    return line, True
                if folded.endswith(": off"):
                    return line, False
            time.sleep(0.05)
        return None

    def _select_cheat_index_state(
        self,
        session: dict[str, Any],
        target_index: int,
    ) -> tuple[str, bool]:
        entries = session.get("entries", [])
        if not isinstance(entries, list) or not entries:
            raise EmulatorError("Active cheat source entries are unavailable")
        by_index = {
            int(item["index"]): item
            for item in entries
            if isinstance(item, dict) and isinstance(item.get("index"), int)
        }
        target = by_index.get(int(target_index))
        if not isinstance(target, dict):
            raise EmulatorError("Cheat index is not present in the active source")
        description = str(target.get("description", "")).strip()
        if not description:
            raise EmulatorError("Active cheat entry has no description")

        # NCI cheat-index actions are one-frame virtual input pulses. Send the
        # next pulse only after RetroArch has logged the result of the previous
        # one. This makes selection deterministic without assuming the current
        # frontend cheat index.
        for _ in range(len(by_index) + 1):
            offset = self._retroarch_session_log_position()
            self._retroarch_network_request(
                "CHEAT_INDEX_PLUS",
                expect_response=False,
                retries=1,
            )
            deadline = time.monotonic() + 1.0
            observed_index: int | None = None
            observed_state = False
            observed_line = ""
            while time.monotonic() < deadline and observed_index is None:
                for line in reversed(self._retroarch_session_log_since(offset)):
                    folded = line.casefold().strip()
                    for item_index, item in by_index.items():
                        description_text = str(item.get("description", "")).strip()
                        marker = (
                            f"Cheat #{item_index}: {description_text}: "
                        ).casefold()
                        if marker not in folded:
                            continue
                        if folded.endswith(": on"):
                            observed_state = True
                        elif folded.endswith(": off"):
                            observed_state = False
                        else:
                            continue
                        observed_index = item_index
                        observed_line = line
                        break
                    if observed_index is not None:
                        break
                if observed_index is None:
                    time.sleep(0.05)
            if observed_index is None:
                raise EmulatorError(
                    "RetroArch did not report cheat-index navigation state"
                )
            if observed_index == int(target_index):
                return observed_line, observed_state

        raise EmulatorError("Unable to select requested cheat index")

    def _validate_active_cheat_profile_identity(
        self,
        session: dict[str, Any],
    ) -> None:
        profile_path = self._project_path(
            str(session.get("profile_path", "")),
            must_exist=True,
        )
        try:
            metadata = json.loads(profile_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise EmulatorError(
                f"Unable to read active cheat profile metadata: {exc}"
            ) from exc
        if not isinstance(metadata, dict):
            raise EmulatorError("Active cheat profile metadata is invalid")
        identity = metadata.get("identity")
        if not isinstance(identity, dict):
            raise EmulatorError("Active cheat profile identity is invalid")
        checks = {
            "schema": self.CHEAT_PROFILE_SCHEMA,
            "game_id": str(session.get("game_id", "")).strip(),
            "source_index": int(session.get("source_index", -1)),
            "source_sha256": str(session.get("source_sha256", "")).upper(),
            "enabled_cheat_indexes": list(session.get("enabled_cheat_indexes", [])),
        }
        for key, expected in checks.items():
            if identity.get(key) != expected:
                raise EmulatorError(
                    "Active cheat profile metadata does not match the running session"
                )
        if str(metadata.get("profile_id", "")).upper() != str(
            session.get("profile_id", "")
        ).upper():
            raise EmulatorError("Active cheat profile ID mismatch")

    # B87: before any cheat command, RetroArch's own evidence that the cheat file is loaded and that the content runs
    # (PRIVYHUB_CHEAT_READY=0: today's order, the first pulse at PLAYING)
    CHEAT_READY_ENV = "PRIVYHUB_CHEAT_READY"
    CHEAT_READY_BOUND_SECONDS = 10.0
    CHEAT_READY_PROBE_SECONDS = 0.25
    CHEAT_NOT_READY = "cheats not ready — the game did not finish loading"

    @classmethod
    def _cheat_ready_on(cls) -> bool:
        return str(os.environ.get(cls.CHEAT_READY_ENV, "")).strip() != "0"

    @classmethod
    def _retroarch_cheat_name(cls, content_path: Path) -> str | None:
        """RetroArch's own name for the game-specific cheat file when it differs from the content's stem."""
        if not cls._cheat_ready_on():
            return None
        stem = Path(content_path).stem
        if "." not in stem.lstrip("."):
            return None
        name = Path(stem).stem
        return name if name and name != stem else None

    def _wait_for_cheats_ready(self) -> None:
        """RetroArch's `Load game-specific cheatfile` line in this launch's log, then a cheat-index pulse answered
        (the content running), within the bound; a miss raises the plain error before any toggle."""
        deadline = time.monotonic() + self.CHEAT_READY_BOUND_SECONDS
        while not any("Load game-specific cheatfile" in line for line in self._retroarch_session_log_since(0)):
            if time.monotonic() >= deadline:
                raise EmulatorError(self.CHEAT_NOT_READY)
            time.sleep(0.05)
        while True:
            offset = self._retroarch_session_log_position()
            self._retroarch_network_request("CHEAT_INDEX_PLUS", expect_response=False, retries=1)
            probe_end = time.monotonic() + self.CHEAT_READY_PROBE_SECONDS
            while time.monotonic() < probe_end:
                if any("[Cheats] Cheat #" in line for line in self._retroarch_session_log_since(offset)):
                    return
                time.sleep(0.02)
            if time.monotonic() >= deadline:
                raise EmulatorError(self.CHEAT_NOT_READY)

    # B90: only the session's cheats staged, each enabled; RetroArch applies them at load (apply_cheats_after_load) and
    # the hub verifies from RetroArch's own evidence instead of walking the list (PRIVYHUB_CHEAT_STAGED=0: today)
    CHEAT_STAGED_ENV = "PRIVYHUB_CHEAT_STAGED"
    CHEAT_STAGED_CORES = frozenset({"Mupen64Plus-Next", "Snes9x", "Beetle PSX HW"})   # measured headless (B90)
    CHEAT_STAGED_CONFIG_LINES = 'apply_cheats_after_load = "true"\n'
    CHEAT_STAGED_BOUND_SECONDS = 10.0
    CHEAT_STAGED_PULSE_GAP_SECONDS = 0.1
    CHEAT_STAGED_RESEND_SECONDS = 0.5
    _CHEAT_STAGED_LINE_RE = re.compile(r"\[Cheats\] Cheat #(\d+): (.*): (on|off)\s*$", re.IGNORECASE)

    @classmethod
    def _cheat_staged_on(cls) -> bool:
        return str(os.environ.get(cls.CHEAT_STAGED_ENV, "")).strip() != "0"

    @classmethod
    def _staged_cheat_file(cls, raw: bytes, indexes: list[int]) -> dict[str, Any]:
        """The source's entries at `indexes` only, in the source's order, renumbered 0..k-1, every key copied as read,
        each enabled. ValueError when an index is not a distinct entry of the file."""
        wanted = sorted(int(i) for i in indexes)
        if not wanted or len(set(wanted)) != len(wanted) or any(isinstance(i, bool) for i in indexes):
            raise ValueError("no distinct picks")
        keys: dict[int, list[tuple[str, str]]] = {}
        for line in raw.decode("utf-8-sig").splitlines():
            match = cls._CHEAT_KEY_RE.match(line)
            if match:
                keys.setdefault(int(match.group(1)), []).append((match.group(2), match.group(3)))
        if any(i not in keys for i in wanted):
            raise ValueError("a pick is not in the file")
        out = [f"cheats = {len(wanted)}", ""]
        descriptions: list[str] = []
        for j, i in enumerate(wanted):
            pairs = [(k, v) for k, v in keys[i] if k.lower() != "enable"]
            out += [f"cheat{j}_{k} = {v}" for k, v in pairs]
            out += [f"cheat{j}_enable = true", ""]
            descriptions.append(next((cls._cheat_scalar_text(v) for k, v in pairs if k.lower() == "desc"), ""))
        data = ("\n".join(out) + "\n").encode("utf-8")
        return {"bytes": data,
                "session": {"staged": {"count": len(wanted), "source_indexes": wanted, "descriptions": descriptions,
                                       "sha256": hashlib.sha256(data).hexdigest().upper()}}}

    def _verify_staged_cheats(self, session: dict[str, Any], desired: list[int]) -> dict[str, Any]:
        """RetroArch's `Applying cheat changes.` after its cheat-file line (the apply at load), then every staged cheat
        reported `on` by an index pulse's answer: at most 2k + 4 paced pulses within the bound. Raises on a miss."""
        staged = session["staged"]
        count = int(staged["count"])
        descriptions = [str(d).strip() for d in staged["descriptions"]]
        deadline = time.monotonic() + self.CHEAT_STAGED_BOUND_SECONDS
        apply_line = ""
        while not apply_line:
            lines = self._retroarch_session_log_since(0)
            loaded = next((n for n, line in enumerate(lines) if "Load game-specific cheatfile" in line), None)
            if loaded is not None:
                apply_line = next((line for line in lines[loaded:] if "Applying cheat changes" in line), "")
            if not apply_line:
                if time.monotonic() >= deadline:
                    raise EmulatorError("RetroArch did not apply the staged cheats at load")
                time.sleep(0.05)
        seen: dict[int, str] = {}
        pulses = 0
        while len(seen) < count:
            if pulses >= 2 * count + 4 or time.monotonic() >= deadline:
                raise EmulatorError("RetroArch did not report every staged cheat")
            offset = self._retroarch_session_log_position()
            self._retroarch_network_request("CHEAT_INDEX_PLUS", expect_response=False, retries=1)
            pulses += 1
            resend_at = time.monotonic() + self.CHEAT_STAGED_RESEND_SECONDS
            answer = None
            while answer is None and time.monotonic() < resend_at:
                for line in self._retroarch_session_log_since(offset):
                    found = self._CHEAT_STAGED_LINE_RE.search(line.strip())
                    if found:
                        answer = (line, found)
                        break
                if answer is None:
                    time.sleep(0.02)
            if answer is not None:
                line, found = answer
                j = int(found.group(1))
                if j >= count or found.group(2).strip().casefold() != descriptions[j].casefold():
                    raise EmulatorError("RetroArch's cheat list does not match the staged file")
                if found.group(3).lower() != "on":
                    raise EmulatorError("RetroArch reports a staged cheat off")
                seen[j] = line
            time.sleep(self.CHEAT_STAGED_PULSE_GAP_SECONDS)
        session["activation_available"] = True
        session["activation_locked_reason"] = None
        session["activation_verified"] = True
        session["active_enabled_cheat_indexes"] = list(desired)
        session["activation_verification_lines"] = [apply_line] + [seen[j] for j in range(count)]
        session["activation_mode"] = "staged"
        session["activation_pulses"] = pulses
        return dict(session)

    def _apply_active_cheat_profile(self) -> dict[str, Any]:
        session = self._active_cheat_session
        if not isinstance(session, dict):
            raise EmulatorError("No isolated cheat profile is active")
        self._validate_active_cheat_profile_identity(session)
        desired = list(session.get("enabled_cheat_indexes", []))
        if not desired:
            session["activation_available"] = True
            session["activation_locked_reason"] = None
            session["activation_verified"] = True
            session["active_enabled_cheat_indexes"] = []
            return dict(session)

        initial_state = self._retroarch_network_status()
        if initial_state != "PLAYING":
            raise EmulatorError(
                "Cheat profile activation requires RetroArch to begin in PLAYING state"
            )

        if self._cheat_ready_on():   # B87: no cheat command before RetroArch has loaded the file and runs the content
            try:
                self._wait_for_cheats_ready()
            except EmulatorError:
                session["activation_available"] = False
                session["activation_verified"] = False
                session["activation_error"] = self.CHEAT_NOT_READY
                process = self.process
                if process is not None and process.poll() is None:
                    self._force_stop_process(process)
                self._refresh_process()
                raise

        if isinstance(session.get("staged"), dict) and self._cheat_staged_on():   # B90: no walk, no toggle
            try:
                return self._verify_staged_cheats(session, desired)
            except Exception as exc:
                session["activation_available"] = False
                session["activation_verified"] = False
                session["activation_error"] = str(exc)
                process = self.process
                if process is not None and process.poll() is None:
                    self._force_stop_process(process)
                self._refresh_process()
                raise EmulatorError("Cheat profile activation failed closed: " + str(exc)) from exc

        self.pause()
        toggled_indexes: list[int] = []
        verification_lines: list[str] = []
        try:
            for index in desired:
                selected_line, selected_on = self._select_cheat_index_state(
                    session,
                    int(index),
                )
                verification_lines.append(selected_line)
                if selected_on:
                    raise EmulatorError(
                        "Requested cheat was unexpectedly enabled before profile activation"
                    )

                # Keep a full quiet window on both sides of CHEAT_TOGGLE. Patch
                # 03f runtime-validated this as necessary for NCI hotkey pulses.
                time.sleep(self.CHEAT_TOGGLE_SETTLE_SECONDS)
                self._retroarch_network_request(
                    "CHEAT_TOGGLE",
                    expect_response=False,
                    retries=1,
                )
                toggled_indexes.append(int(index))
                time.sleep(self.CHEAT_TOGGLE_SETTLE_SECONDS)

                verified_line, verified_on = self._select_cheat_index_state(
                    session,
                    int(index),
                )
                verification_lines.append(verified_line)
                if not verified_on:
                    raise EmulatorError(
                        "RetroArch did not verify the requested cheat as enabled"
                    )

            session["activation_available"] = True
            session["activation_locked_reason"] = None
            session["activation_verified"] = True
            session["active_enabled_cheat_indexes"] = list(desired)
            session["activation_verification_lines"] = list(verification_lines)
            self.resume()
            return dict(session)

        except Exception as exc:
            # Once any toggle pulse has been sent, do not resume or flush a
            # potentially uncertain session. The isolated namespace protects
            # normal saves, and the frontend is terminated without SAVE_FILES.
            session["activation_available"] = False
            session["activation_verified"] = False
            session["activation_error"] = str(exc)
            process = self.process
            if process is not None and process.poll() is None:
                self._force_stop_process(process)
            self._refresh_process()
            raise EmulatorError(
                "Cheat profile activation failed closed: " + str(exc)
            ) from exc

    def set_cheat_enabled(
        self,
        index: int,
        enabled: bool,
    ) -> dict[str, Any]:
        # Cheat profiles are immutable for the lifetime of a session. The UI
        # will create/launch a different deterministic profile instead of
        # mutating the cheat set underneath existing save metadata.
        del index, enabled
        raise EmulatorError(
            "Active cheat sets are fixed by profile; launch a different "
            "isolated cheat profile to change enabled cheats"
        )

    # PrivyHub A2/A3 patch 08: full per-session base config
    def _prepare_retroarch_session_config(
        self,
        retroarch_config: Path,
        input_override: Path,
        *,
        cheat_database_path: Path | None = None,
        cheat_session: dict[str, Any] | None = None,
        mod_session: dict[str, Any] | None = None,
        look_override: str = "",
    ) -> Path:
        # Create the exact base config RetroArch will read at startup.
        # Session-critical controller and Network Command Interface settings
        # are copied into the base config instead of relying on --appendconfig.
        config_directory = self._project_path(
            "data/games/retroarch/config"
        )
        config_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        session_config = (
            config_directory
            / "privyhub-session.cfg"
        ).resolve()

        try:
            session_config.relative_to(
                config_directory.resolve()
            )
        except ValueError as exc:
            raise EmulatorError(
                "Generated RetroArch session config escaped its data directory"
            ) from exc

        try:
            base_text = retroarch_config.read_text(
                encoding="utf-8-sig",
            )
            override_text = input_override.read_text(
                encoding="utf-8-sig",
            )
        except OSError as exc:
            raise EmulatorError(
                f"Unable to read RetroArch session config inputs: {exc}"
            ) from exc

        # PrivyHub D-076R1: RetroArch resolves relative autoconfig paths
        # from the process working directory. EmulatorManager launches from
        # executable.parent, so keep the persistent config portable and make
        # the generated Linux session config point at the project-owned path.
        if sys.platform.startswith("linux"):
            autoconfig_pattern = re.compile(
                r'(?m)^[ \t]*joypad_autoconfig_dir[ \t]*=[ \t]*"([^"\r\n]+)"[ \t]*$'
            )
            autoconfig_matches = autoconfig_pattern.findall(
                base_text
            )
            if len(autoconfig_matches) != 1:
                raise EmulatorError(
                    "Persistent RetroArch config must contain exactly one "
                    "joypad_autoconfig_dir assignment on Linux"
                )

            configured_autoconfig = (
                autoconfig_matches[0].strip()
            )
            if not configured_autoconfig:
                raise EmulatorError(
                    "Persistent RetroArch joypad_autoconfig_dir is empty"
                )

            configured_path = Path(
                configured_autoconfig
            )
            if configured_path.is_absolute():
                autoconfig_path = configured_path.resolve()
                try:
                    autoconfig_path.relative_to(
                        self.project_root
                    )
                except ValueError as exc:
                    raise EmulatorError(
                        "RetroArch joypad autoconfig directory escaped "
                        "the project root"
                    ) from exc
            else:
                autoconfig_path = self._project_path(
                    configured_autoconfig
                )

            if not autoconfig_path.is_dir():
                raise EmulatorError(
                    "RetroArch joypad autoconfig directory is missing: "
                    f"{configured_autoconfig}"
                )

            autoconfig_value = str(
                autoconfig_path
            ).replace("\\", "/")
            base_text = autoconfig_pattern.sub(
                f'joypad_autoconfig_dir = "{autoconfig_value}"',
                base_text,
                count=1,
            )

        required_settings = (
            'network_cmd_enable = "true"',
            "network_cmd_port = ",
        )
        for setting in required_settings:
            if setting not in override_text:
                raise EmulatorError(
                    "Generated RetroArch input override is missing "
                    f"required session setting: {setting}"
                )

        cheat_override = ""
        if cheat_database_path is not None:
            cheat_database_path.resolve().relative_to(self.project_root)
            cheat_path = str(cheat_database_path.resolve()).replace("\\", "/")
            cheat_override = (
                "\n\n# PrivyHub A7.3 session-only cheat database\n"
                + f'cheat_database_path = "{cheat_path}"\n'
            )
            # B90: a staged session's cheats (each enabled) applied by RetroArch at load; exactly one assignment
            if isinstance((cheat_session or {}).get("staged"), dict) and self._cheat_staged_on():
                base_text = re.sub(r"(?m)^[ \t]*apply_cheats_after_load[ \t]*=.*\n?", "", base_text)
                override_text = re.sub(r"(?m)^[ \t]*apply_cheats_after_load[ \t]*=.*\n?", "", override_text)
                cheat_override += self.CHEAT_STAGED_CONFIG_LINES

        cheat_storage_override = ""
        expected_storage_settings: dict[str, str] = {}
        if cheat_session is not None and mod_session is not None:
            raise EmulatorError("A session cannot combine cheat and mod profiles")
        isolated_session = cheat_session if cheat_session is not None else mod_session
        if isolated_session is not None:
            savefile_directory = self._project_path(
                str(isolated_session.get("savefile_directory", "")),
                directory=True,
            )
            savestate_directory = self._project_path(
                str(isolated_session.get("savestate_directory", "")),
                directory=True,
            )
            savefile_directory.mkdir(parents=True, exist_ok=True)
            savestate_directory.mkdir(parents=True, exist_ok=True)
            savefile_path = str(savefile_directory).replace("\\", "/")
            savestate_path = str(savestate_directory).replace("\\", "/")

            # PrivyHub A7.3 patch 06b: RetroArch did not honor duplicate
            # savefile_directory/savestate_directory assignments appended to
            # the generated session config. Replace the persistent settings
            # in-place so a cheat-profile session contains exactly one
            # effective assignment for each isolated storage path.
            expected_storage_settings = {
                "savefile_directory": savefile_path,
                "savestate_directory": savestate_path,
            }
            for key, value in expected_storage_settings.items():
                pattern = re.compile(
                    rf"(?m)^\s*{re.escape(key)}\s*=.*$"
                )
                matches = pattern.findall(base_text)
                if len(matches) != 1:
                    raise EmulatorError(
                        "Persistent RetroArch config must contain exactly one "
                        f"{key} assignment for isolated-profile storage"
                    )
                base_text = pattern.sub(
                    f'{key} = "{value}"',
                    base_text,
                    count=1,
                )

            cheat_storage_override = (
                "\n\n# PrivyHub A7.3 cheat-profile storage isolation\n"
                + "# Persistent save/state directory settings were replaced in-place.\n"
            )

        session_text = (
            base_text.rstrip()
            + "\n\n"
            + "# PrivyHub session-only overrides\n"
            + "# Generated from persistent retroarch.cfg + active profile.\n"
            + override_text.rstrip()
            + cheat_override
            + cheat_storage_override
            + "\n\n"
            + "# PrivyHub A4 host coexistence\n"
            + "# Only explicit PrivyHub navigation controls emulator pause.\n"
            + 'pause_nonactive = "false"\n'
            + look_override
        )

        if expected_storage_settings:
            session_lines = session_text.splitlines()
            for key, value in expected_storage_settings.items():
                assignment_pattern = re.compile(
                    rf"^\s*{re.escape(key)}\s*=.*$"
                )
                assignments = [
                    line.strip()
                    for line in session_lines
                    if assignment_pattern.match(line)
                ]
                expected = f'{key} = "{value}"'
                if assignments != [expected]:
                    raise EmulatorError(
                        "Generated cheat-profile session config has an "
                        f"ambiguous {key} assignment"
                    )

        # B139: a party mini game's title launch only — its settings replace any assignment of theirs (RetroArch does
        # not honour an appended duplicate); every other launch: today
        party_settings = getattr(self, "_party_session_settings", None)
        if party_settings:
            for key in party_settings:
                session_text = re.sub(rf"(?m)^[ \t]*{re.escape(key)}[ \t]*=.*\n?", "", session_text)
            session_text = (session_text.rstrip("\n") + "\n\n# PrivyHub B139 party mini game: RetroArch's on-screen text off\n"
                            + "".join(f'{k} = "{v}"\n' for k, v in party_settings.items()))

        # B4: the rewind keys for the hold's release (flag on only; a base that sets one is left alone)
        if _hold_rewind is not None:
            session_text = _hold_rewind.apply_session_config(
                session_text, getattr(self, "_hold_rewind_core", ""), os.environ)

        temporary = session_config.with_name(
            session_config.name + ".tmp"
        )

        try:
            temporary.write_text(
                session_text,
                encoding="utf-8",
            )
            temporary.replace(
                session_config
            )
        except OSError as exc:
            try:
                temporary.unlink(
                    missing_ok=True
                )
            except OSError:
                pass
            raise EmulatorError(
                f"Unable to write RetroArch session config: {exc}"
            ) from exc

        return session_config

    # PrivyHub A4 host coexistence
    @staticmethod
    def _windows_foreground_window() -> int:
        if os.name != "nt":
            return 0

        try:
            import ctypes
            from ctypes import wintypes

            user32 = ctypes.WinDLL(
                "user32",
                use_last_error=True,
            )
            user32.GetForegroundWindow.argtypes = []
            user32.GetForegroundWindow.restype = wintypes.HWND

            hwnd = user32.GetForegroundWindow()
            return int(hwnd or 0)

        except Exception:
            return 0

    @staticmethod
    def _apply_windows_host_coexistence(
        process: subprocess.Popen[Any],
        previous_foreground_hwnd: int,
        *,
        timeout_seconds: float = 2.5,
    ) -> dict[str, Any]:
        result: dict[str, Any] = {
            "mode": "background_nonintrusive",
            "supported": os.name == "nt",
            "applied": False,
            "window_found": False,
            "sent_to_bottom": False,
            "foreground_restore_attempted": False,
            "foreground_restored": False,
            "retroarch_iconic": False,
            "error": None,
        }

        if os.name != "nt":
            result["error"] = "not_windows"
            return result

        if process.poll() is not None:
            result["error"] = "process_exited"
            return result

        try:
            import ctypes
            from ctypes import wintypes

            user32 = ctypes.WinDLL(
                "user32",
                use_last_error=True,
            )

            callback_type = ctypes.WINFUNCTYPE(
                wintypes.BOOL,
                wintypes.HWND,
                wintypes.LPARAM,
            )

            user32.EnumWindows.argtypes = [
                callback_type,
                wintypes.LPARAM,
            ]
            user32.EnumWindows.restype = wintypes.BOOL
            user32.IsWindow.argtypes = [
                wintypes.HWND,
            ]
            user32.IsWindow.restype = wintypes.BOOL
            user32.IsWindowVisible.argtypes = [
                wintypes.HWND,
            ]
            user32.IsWindowVisible.restype = wintypes.BOOL
            user32.IsIconic.argtypes = [
                wintypes.HWND,
            ]
            user32.IsIconic.restype = wintypes.BOOL
            user32.GetWindowThreadProcessId.argtypes = [
                wintypes.HWND,
                ctypes.POINTER(wintypes.DWORD),
            ]
            user32.GetWindowThreadProcessId.restype = wintypes.DWORD
            user32.GetClientRect.argtypes = [
                wintypes.HWND,
                ctypes.POINTER(wintypes.RECT),
            ]
            user32.GetClientRect.restype = wintypes.BOOL
            user32.ShowWindowAsync.argtypes = [
                wintypes.HWND,
                ctypes.c_int,
            ]
            user32.ShowWindowAsync.restype = wintypes.BOOL
            user32.SetWindowPos.argtypes = [
                wintypes.HWND,
                wintypes.HWND,
                ctypes.c_int,
                ctypes.c_int,
                ctypes.c_int,
                ctypes.c_int,
                wintypes.UINT,
            ]
            user32.SetWindowPos.restype = wintypes.BOOL
            user32.SetForegroundWindow.argtypes = [
                wintypes.HWND,
            ]
            user32.SetForegroundWindow.restype = wintypes.BOOL
            user32.GetForegroundWindow.argtypes = []
            user32.GetForegroundWindow.restype = wintypes.HWND

            SW_SHOWNOACTIVATE = 4
            HWND_BOTTOM = 1
            SWP_NOSIZE = 0x0001
            SWP_NOMOVE = 0x0002
            SWP_NOACTIVATE = 0x0010
            SWP_ASYNCWINDOWPOS = 0x4000

            target_pid = int(process.pid)
            deadline = (
                time.monotonic()
                + max(
                    0.1,
                    float(timeout_seconds),
                )
            )
            target_hwnd = 0

            while (
                target_hwnd <= 0
                and time.monotonic() < deadline
                and process.poll() is None
            ):
                matches: list[
                    tuple[int, int]
                ] = []

                @callback_type
                def visit_window(
                    hwnd: int,
                    _lparam: int,
                ) -> bool:
                    try:
                        pid = wintypes.DWORD()
                        user32.GetWindowThreadProcessId(
                            hwnd,
                            ctypes.byref(pid),
                        )

                        if int(pid.value) != target_pid:
                            return True

                        if not user32.IsWindowVisible(
                            hwnd
                        ):
                            return True

                        if user32.IsIconic(
                            hwnd
                        ):
                            return True

                        rect = wintypes.RECT()

                        if not user32.GetClientRect(
                            hwnd,
                            ctypes.byref(rect),
                        ):
                            return True

                        width = max(
                            0,
                            int(
                                rect.right
                                - rect.left
                            ),
                        )
                        height = max(
                            0,
                            int(
                                rect.bottom
                                - rect.top
                            ),
                        )

                        if (
                            width < 64
                            or height < 64
                        ):
                            return True

                        matches.append(
                            (
                                int(hwnd),
                                width * height,
                            )
                        )
                    except Exception:
                        return True

                    return True

                user32.EnumWindows(
                    visit_window,
                    0,
                )

                if matches:
                    target_hwnd = max(
                        matches,
                        key=lambda item: item[1],
                    )[0]
                    break

                time.sleep(
                    0.05
                )

            if target_hwnd <= 0:
                result["error"] = "retroarch_window_not_found"
                return result

            result["window_found"] = True
            result["retroarch_iconic"] = bool(
                user32.IsIconic(
                    target_hwnd
                )
            )

            # Keep the window rendered and non-iconic for WGC, but do not
            # activate it. Probe A4-02 established that fully occluded,
            # non-iconic capture continues at the normal fresh-frame rate.
            user32.ShowWindowAsync(
                target_hwnd,
                SW_SHOWNOACTIVATE,
            )

            sent_to_bottom = bool(
                user32.SetWindowPos(
                    target_hwnd,
                    HWND_BOTTOM,
                    0,
                    0,
                    0,
                    0,
                    (
                        SWP_NOMOVE
                        | SWP_NOSIZE
                        | SWP_NOACTIVATE
                        | SWP_ASYNCWINDOWPOS
                    ),
                )
            )
            result["sent_to_bottom"] = sent_to_bottom

            previous = int(
                previous_foreground_hwnd
                or 0
            )

            if (
                previous > 0
                and previous != target_hwnd
                and user32.IsWindow(
                    previous
                )
            ):
                result[
                    "foreground_restore_attempted"
                ] = True

                user32.SetForegroundWindow(
                    previous
                )

                time.sleep(
                    0.03
                )

                foreground = int(
                    user32.GetForegroundWindow()
                    or 0
                )

                result[
                    "foreground_restored"
                ] = (
                    foreground
                    == previous
                )

            result["applied"] = bool(
                sent_to_bottom
            )
            return result

        except Exception as exc:
            result["error"] = (
                f"{type(exc).__name__}: {exc}"
            )
            return result


    def launch(
        self,
        game: dict[str, Any],
        *,
        entry_slot: int | None = None,
        cheat_source_index: int | None = None,
        cheat_enabled_indexes: list[int] | tuple[int, ...] | None = None,
        mod_index: int | None = None,
        players_chosen: int | None = None,
        start_disc: Any = None,
        display: str | None = None,
    ) -> dict[str, Any]:
        with self.lock:
            self._refresh_process()

            if self.process is not None:
                raise EmulatorError(
                    "A PrivyHub game session is already running"
                )

            # B71: no disc session until a multi-disc .m3u launch below sets one
            self._disc_session = None
            self._disc_tail = None

            # B49: a PS2 title launches PCSX2 (only with PRIVYHUB_PS2=1; absent = today's refusal below)
            if _ps2 is not None and str(game.get("system", "")).strip().casefold() == _ps2.SYSTEM_ID:
                # B81: the ticked .pnach files reach PCSX2 (PRIVYHUB_CHEAT_DROPINS=0: today's call, the arguments dropped)
                # G6-SCREEN1b: `display=handheld` -> this launch without the widescreen patch (absent: today's calls)
                hh = {"handheld": True} if display == "handheld" else {}
                if self._ps2_dropins_on() and cheat_source_index is not None:
                    return self._launch_pcsx2(game, players_chosen, cheat_source_index, cheat_enabled_indexes, **hh)
                return self._launch_pcsx2(game, players_chosen, **hh)
            # B69: a GameCube title launches Dolphin (only with PRIVYHUB_GAMECUBE=1; absent = today's refusal below)
            if _gc is not None and str(game.get("system", "")).strip().casefold() == _gc.SYSTEM_ID:
                # B79: the ticked codes reach Dolphin (PRIVYHUB_GC_CHEATS=0: today's call, the arguments dropped)
                import gc_cheats as _gc_cheats
                if _gc_cheats.enabled() and cheat_source_index is not None:
                    return self._launch_dolphin(game, players_chosen, cheat_source_index, cheat_enabled_indexes)
                return self._launch_dolphin(game, players_chosen)

            # B108: the board game (only with PRIVYHUB_PARTY=1; absent: never listed, never reached)
            if _party is not None and str(game.get("system", "")).strip().casefold() == _party.SYSTEM_ID:
                return self._launch_party(game, cheat_source_index, mod_index)

            # B46: the chooser's pick for this launch (None = today: the metadata alone)
            players_plan: dict[str, Any] | None = None
            if players_chosen is not None:
                import players_session as _players_session
                if _players_session.parse(players_chosen) is None:
                    raise EmulatorError("players_chosen must be 1, 2 or 4")

            runtime = self._runtime_details()
            # B59: an N64 title: the profile injected into this launch's runtime copy only (absent: never true)
            n64_launch = _n64 is not None and str(game.get("system", "")).strip().casefold() == _n64.SYSTEM_ID
            if n64_launch:
                try:
                    runtime = _n64.runtime_with_profile(runtime)
                except _n64.N64Error as exc:
                    raise EmulatorError(f"N64 launch refused: {exc}") from exc
            executable = runtime["executable"]
            retroarch_config = runtime["retroarch_config"]

            if not executable.is_file():
                raise EmulatorError(
                    "RetroArch is not installed. Run "
                    "scripts/setup_retroarch_portable.ps1."
                )

            if not retroarch_config.is_file():
                raise EmulatorError(
                    "PrivyHub RetroArch config is missing. Run "
                    "scripts/setup_retroarch_portable.ps1."
                )

            if n64_launch:   # B59: the title in place on the drive, the N64 core by name
                content_path, core_path = self._resolve_n64(game, runtime)
            else:
                content_path, core_path = self._resolve_game(
                    game,
                    runtime,
                )

            # B46: with a pick, the PS1 multitap for this launch from the pick (None = today's metadata read)
            if players_chosen is not None:
                # B63: a PS1 title's capability caps the pick / the join (None with the knob 0 = today's plan)
                ps1_capable = (
                    self.ps1_multitap_capable(game)
                    if str(game.get("system", "")).strip().casefold() == "ps1"
                    and _players_session.capability_rule_on()
                    else None
                )
                players_plan = _players_session.plan(
                    str(game.get("system", "")),
                    int(players_chosen),
                    self.controller_profile(game).get("libretro_device"),
                    capable=ps1_capable,
                )
            # B59: four ports on every N64 launch, whatever the pick or the join (no multitap, no relaunch)
            n64_options: dict[str, Any] | None = None
            if n64_launch:
                players_plan = _n64.plan()
                try:
                    n64_options = _n64.write_options(self._retroarch_config_directory(runtime), core_path.name)
                    # B62: the layout's core remap, written and verified before the launch
                    n64_layout, n64_layout_ignored = self._n64_layout(game)
                    n64_remap = _n64.write_remap(self._retroarch_config_directory(runtime), core_path.name,
                                                 n64_layout)
                except (_n64.N64Error, OSError) as exc:
                    raise EmulatorError(f"N64 launch refused: {exc}") from exc
            ps1_multitap = self._prepare_ps1_multitap_options(
                game,
                runtime,
                content_path,
                session_mode=(
                    players_plan["ps1_mode"]
                    if players_plan is not None
                    else None
                ),
            )

            # C5-M5B: the PS1 look for this launch only (PRIVYHUB_PS1_LOOK;
            # unset or "4x" -> nothing written, the session cfg unchanged).
            ps1_look_session = self._prepare_ps1_look(
                game,
                runtime,
                core_path,
            )
            # B4: the core whose savestate size sizes the rewind buffer
            if _hold_rewind is not None:
                self._hold_rewind_core = core_path.name

            if cheat_source_index is None and cheat_enabled_indexes is not None:
                raise EmulatorError(
                    "Cheat indexes require an explicit cheat source index"
                )

            cheat_database_path: Path | None = None
            cheat_session: dict[str, Any] | None = None
            mod_session: dict[str, Any] | None = None
            mod_cli_flag: str | None = None
            mod_path: Path | None = None
            if cheat_source_index is not None and mod_index is not None:
                raise EmulatorError("Cheat and mod profiles cannot be combined in one session")
            if cheat_source_index is not None:
                cheat_database_path, cheat_session = self._prepare_cheat_runtime(
                    game,
                    content_path,
                    cheat_source_index,
                    cheat_enabled_indexes,
                )
            elif mod_index is not None:
                mod_cli_flag, mod_path, mod_session = self._prepare_mod_runtime(
                    game,
                    mod_index,
                )
                if str(mod_session.get("mod_format", "")).casefold() == "ips":
                    content_path = self._prepare_ips_derived_content(
                        content_path,
                        mod_path,
                        mod_session,
                    )
                    mod_cli_flag = None
                    mod_path = None

            input_override, input_profile = (
                self._prepare_input_override(
                    game,
                    runtime,
                    ps1_multitap=ps1_multitap,
                )
            )

            session_config = (
                self._prepare_retroarch_session_config(
                    retroarch_config,
                    input_override,
                    cheat_database_path=cheat_database_path,
                    cheat_session=cheat_session,
                    mod_session=mod_session,
                    look_override=ps1_look_session["cfg_text"],
                )
            )

            # B74: a multi-disc set starts on the asked disc (1 unless chosen): RetroArch's disk index record is set
            # before it starts. start_disc None (B54's relaunch, or PRIVYHUB_DISC_SWAP=0) -> nothing written.
            disc_start = self._disc_start_prepare(game, content_path, core_path, session_config, start_disc)

            logs_dir = self._project_path("logs/games")
            logs_dir.mkdir(parents=True, exist_ok=True)

            timestamp = time.strftime("%Y%m%d-%H%M%S")
            safe_game_id = str(game.get("id", "game"))[:80]
            log_path = logs_dir / f"{timestamp}-{safe_game_id}.log"
            log_handle = log_path.open(
                "a",
                encoding="utf-8",
                buffering=1,
            )

            # PrivyHub Phase A PS1 controller CLI device
            command = [
                str(executable),
                "--config",
                str(session_config),
            ]

            command.extend(
                self._device_args(
                    input_profile,
                    ps1_multitap,
                    players_plan,
                )
            )
            # B46: the session's ports, read back from what was written (None = today: no key)
            if players_plan is not None:
                players_plan["device_args"] = [
                    a for a in command if a.startswith("--device=")
                ]
                players_plan["ps1_opt_multitap"] = (
                    bool(ps1_multitap.get("port1"))
                    if bool(ps1_multitap.get("managed"))
                    else None
                )

            if entry_slot is not None:
                try:
                    launch_entry_slot = int(entry_slot)
                except (TypeError, ValueError) as exc:
                    raise EmulatorError(
                        "RetroArch entry-state slot must be an integer"
                    ) from exc

                if not 0 <= launch_entry_slot <= 999:
                    raise EmulatorError(
                        "RetroArch entry-state slot must be between 0 and 999"
                    )

                command.append(
                    f"--entryslot={launch_entry_slot}"
                )

            if mod_session is not None and mod_cli_flag is not None:
                if mod_path is None:
                    raise EmulatorError("Validated mod launch arguments are incomplete")
                command.extend([mod_cli_flag, str(mod_path)])

            command.extend(
                [
                    "--verbose",
                    "-L",
                    str(core_path),
                    str(content_path),
                ]
            )

            creationflags = 0
            previous_foreground_hwnd = 0
            if os.name == "nt":
                creationflags = subprocess.CREATE_NEW_PROCESS_GROUP
                previous_foreground_hwnd = (
                    self._windows_foreground_window()
                )

            log_handle.write("PrivyHub game session\n")
            log_handle.write(f"Game ID: {game.get('id')}\n")
            log_handle.write(f"Title: {game.get('title')}\n")
            log_handle.write(f"System: {game.get('system')}\n")
            log_handle.write(f"Core: {core_path.name}\n")
            if mod_session is not None:
                log_handle.write(
                    "Mod: "
                    + str(mod_session.get("mod_filename", ""))
                    + " ["
                    + str(mod_session.get("mod_sha256", ""))
                    + "]\n"
                )
                if mod_session.get("patch_application") == "privyhub_ips":
                    log_handle.write(
                        "IPS derived content: "
                        + str(mod_session.get("derived_content_relative_path", ""))
                        + " ["
                        + str(mod_session.get("derived_content_sha256", ""))
                        + "]\n"
                    )
            log_handle.write(
                f"Analog D-pad: {input_profile['analog_dpad']}\n"
            )
            log_handle.write(
                "Controller: "
                f"{input_profile['controller_label']} "
                f"({input_profile['controller_source']})\n"
            )
            log_handle.write(
                "Input profile: "
                f"{input_profile['input_profile_name']} "
                f"({input_profile['input_profile_source']}; "
                f"platform={input_profile['input_profile_runtime_platform']}; "
                f"override_lines={input_profile['input_profile_override_count']})\n"
            )
            if bool(
                ps1_multitap.get(
                    "managed"
                )
            ):
                log_handle.write(
                    "PS1 multitap: "
                    + str(
                        ps1_multitap.get(
                            "mode",
                            "off",
                        )
                    )
                    + "\n"
                )
                log_handle.write(
                    "PS1 game core options: "
                    + str(
                        ps1_multitap.get(
                            "options_file",
                            "",
                        )
                    )
                    + "\n"
                )
            if ps1_look_session["preset"] or ps1_look_session["ignored_value"]:
                log_handle.write(
                    "PS1 look (C5-M5B): "
                    + json.dumps(
                        {k: v for k, v in ps1_look_session.items() if k != "cfg_text"},
                        sort_keys=True,
                    )
                    + "\n"
                )
            if players_plan is not None and players_plan.get("capped_from"):   # B63
                log_handle.write(
                    f"PS1 ports capped: {players_plan['capped_from']} -> {players_plan['ports']} "
                    "(not multitap-capable)\n"
                )
            if n64_launch and n64_options is not None:   # B59
                for line in _n64.log_lines(core_path.name, int(players_plan["ports"]), n64_options):
                    log_handle.write(line + "\n")
                log_handle.write(_n64.remap_line(n64_remap, n64_layout_ignored) + "\n")   # B62
            if disc_start is not None:   # B74
                log_handle.write(f"PS1 start disc: {disc_start[0]} of {disc_start[1]} (record {disc_start[2]})\n")
            log_handle.write("Command uses project-local paths only.\n\n")
            log_handle.flush()

            try:
                process = subprocess.Popen(
                    command,
                    cwd=str(executable.parent),
                    stdin=subprocess.DEVNULL,
                    stdout=log_handle,
                    stderr=subprocess.STDOUT,
                    creationflags=creationflags,
                )
            except Exception:
                log_handle.close()
                if cheat_session is not None:
                    self._cleanup_cheat_runtime()
                raise

            self.process = process
            self.log_handle = log_handle
            self.active_game = dict(game)
            # B71: a PS1 .m3u with more than one disc (None for every other launch, or PRIVYHUB_DISC_SWAP=0)
            self._disc_session = _disc_swap.session_for(content_path, str(game.get("system", "")))
            self._disc_tail = _disc_swap.LogTail(log_path) if self._disc_session is not None else None
            if self._disc_session is not None:   # B74: the disc the launch put in the tray (its own line)
                self._disc_session["launched_disc"] = None
                self._disc_session["_launch_line_open"] = True
                if disc_start is not None:
                    self._disc_session.update(disc=disc_start[0], start_disc=disc_start[0])
            # B46: the session's ports from the pick (None = today)
            self._players_session = players_plan
            # B61: an N64 session (no state save is ever sent into its running core); None for every other launch
            self._n64_core = core_path.name if n64_launch else None
            self._last_device_args = [a for a in command if a.startswith("--device=")]   # B66
            self.started_at = time.monotonic()
            self._paused = False
            isolated_session = cheat_session if cheat_session is not None else mod_session
            self._active_cheat_session = (
                dict(isolated_session)
                if isolated_session is not None
                else None
            )

            self._reset_retroarch_command_log()

            self._reset_save_state_probe(
                game=game,
                command=command,
                retroarch_config=session_config,
                input_override=input_override,
                session_log=log_path,
                process=process,
            )

            # Catch immediate startup failures without adding meaningful delay.
            time.sleep(0.15)
            if process.poll() is not None:
                exit_code = process.returncode
                self._refresh_process()
                if cheat_session is not None:
                    self._cleanup_cheat_runtime()
                raise EmulatorError(
                    f"RetroArch exited during startup (code {exit_code}). "
                    f"See {log_path.relative_to(self.project_root)}"
                )

            try:
                command_state = self._wait_for_retroarch_command_ready()
            except EmulatorError:
                self._force_stop_process(
                    process
                )
                self._refresh_process()
                if cheat_session is not None:
                    self._cleanup_cheat_runtime()
                raise

            if cheat_session is not None:
                try:
                    self._apply_active_cheat_profile()
                except Exception:
                    if self.process is not None and self.process.poll() is None:
                        self._force_stop_process(self.process)
                    self._refresh_process()
                    self._cleanup_cheat_runtime()
                    raise

            host_window_policy = (
                self._apply_windows_host_coexistence(
                    process,
                    previous_foreground_hwnd,
                )
            )

            self._host_window_policy = (
                host_window_policy
            )

            log_handle.write(
                "Host coexistence: "
                + json.dumps(
                    host_window_policy,
                    sort_keys=True,
                )
                + "\n"
            )
            log_handle.flush()

            self.record_save_state_probe_event(
                "host_window_policy",
                **host_window_policy,
            )

            payload = self.status()
            payload["retroarch_command_state"] = command_state
            payload["host_window_policy"] = (
                host_window_policy
            )
            payload["action"] = "launch"
            payload["input_profile"] = input_profile
            payload["ps1_multitap"] = (
                dict(ps1_multitap)
                if bool(
                    ps1_multitap.get(
                        "managed"
                    )
                )
                else None
            )
            # B46: the pick's ports, only for a launch that carried one (no key = today's payload)
            if players_plan is not None:
                payload["players_session"] = dict(players_plan)
            # B59: the N64 launch's core, ports and options (only on an N64 launch)
            if n64_launch and n64_options is not None:
                payload["n64_session"] = {"core": core_path.name, "ports": int(players_plan["ports"]),
                                          "options_keys": int(n64_options["keys"]), "layout": n64_remap["layout"],
                                          "remap_binds": int(n64_remap["binds"])}
            payload["ps1_look"] = (
                {k: v for k, v in ps1_look_session.items() if k != "cfg_text"}
                if ps1_look_session["preset"] or ps1_look_session["ignored_value"]
                else None
            )
            payload["cheat_session"] = (
                dict(self._active_cheat_session)
                if isinstance(self._active_cheat_session, dict)
                and self._active_cheat_session.get("session_kind", "cheat") == "cheat"
                else None
            )
            payload["mod_session"] = (
                dict(self._active_cheat_session)
                if isinstance(self._active_cheat_session, dict)
                and self._active_cheat_session.get("session_kind") == "mod"
                else None
            )
            payload["log"] = log_path.relative_to(
                self.project_root
            ).as_posix()
            return payload

    # PrivyHub Phase A2 saves and states
    SAVE_STATE_SLOTS = (1, 2, 3)

    def _normalize_save_state_slot(
        self,
        slot: int,
    ) -> int:
        try:
            normalized = int(slot)
        except (TypeError, ValueError) as exc:
            raise EmulatorError(
                "Save-state slot must be 1, 2, or 3"
            ) from exc

        if normalized not in self.SAVE_STATE_SLOTS:
            raise EmulatorError(
                "Save-state slot must be 1, 2, or 3"
            )

        return normalized

    # PrivyHub A2/A3 patch 03: verified RetroArch loopback control.
    # RetroArch NCI reports PAUSED/PLAYING through GET_STATUS, allowing the
    # manager to verify lifecycle transitions instead of setting a local flag
    # after an unverified controller chord.
    RETROARCH_COMMAND_HOST = "127.0.0.1"
    RETROARCH_COMMAND_TIMEOUT = 0.45
    RETROARCH_COMMAND_RETRIES = 3
    RETROARCH_COMMAND_LOG_RELATIVE = (
        "logs/games/retroarch_control_probe.txt"
    )

    @staticmethod
    def _allocate_network_command_port() -> int:
        try:
            with socket.socket(
                socket.AF_INET,
                socket.SOCK_DGRAM,
            ) as probe:
                probe.bind(("127.0.0.1", 0))
                port = int(
                    probe.getsockname()[1]
                )
        except OSError as exc:
            raise EmulatorError(
                f"Unable to allocate RetroArch command port: {exc}"
            ) from exc

        if not (1024 <= port <= 65535):
            raise EmulatorError(
                "RetroArch command port allocation returned an invalid port"
            )

        return port

    def _retroarch_command_log_path(self) -> Path:
        return self._project_path(
            self.RETROARCH_COMMAND_LOG_RELATIVE
        )

    def _reset_retroarch_command_log(self) -> None:
        try:
            path = self._retroarch_command_log_path()
            path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )
            path.write_text(
                "",
                encoding="utf-8",
            )
        except Exception:
            pass

    def _record_retroarch_command(
        self,
        event: str,
        **fields: Any,
    ) -> None:
        try:
            path = self._retroarch_command_log_path()
            path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )
            record: dict[str, Any] = {
                "time_unix": time.time(),
                "event": event,
            }
            record.update(fields)
            with path.open(
                "a",
                encoding="utf-8",
                buffering=1,
            ) as handle:
                handle.write(
                    json.dumps(
                        record,
                        sort_keys=True,
                        default=str,
                    )
                    + "\n"
                )
        except Exception:
            pass

        # Mirror the low-level NCI exchange into the per-launch unified trace.
        self.record_save_state_probe_event(
            "retroarch_command",
            command_event=event,
            **fields,
        )

    def _retroarch_network_request(
        self,
        command: str,
        *,
        expect_response: bool,
        timeout: float | None = None,
        retries: int | None = None,
    ) -> str | None:
        self._refresh_process()

        process = self.process
        if process is None or process.poll() is not None:
            raise EmulatorError(
                "No PrivyHub game session is running"
            )

        port = self._network_cmd_port
        if port is None:
            raise EmulatorError(
                "RetroArch network command interface is unavailable"
            )

        normalized = str(command).strip()
        if not normalized:
            raise EmulatorError(
                "RetroArch network command is blank"
            )

        wait = (
            self.RETROARCH_COMMAND_TIMEOUT
            if timeout is None
            else max(0.05, float(timeout))
        )
        attempts = (
            self.RETROARCH_COMMAND_RETRIES
            if retries is None
            else max(1, int(retries))
        )
        payload = normalized.encode(
            "utf-8"
        )
        last_error = ""

        for attempt in range(1, attempts + 1):
            try:
                with socket.socket(
                    socket.AF_INET,
                    socket.SOCK_DGRAM,
                ) as client:
                    client.bind((
                        self.RETROARCH_COMMAND_HOST,
                        0,
                    ))
                    client.settimeout(wait)
                    client.sendto(
                        payload,
                        (
                            self.RETROARCH_COMMAND_HOST,
                            int(port),
                        ),
                    )

                    if not expect_response:
                        self._record_retroarch_command(
                            "command_sent",
                            command=normalized,
                            attempt=attempt,
                            port=int(port),
                        )
                        return None

                    while True:
                        response, source = client.recvfrom(4096)
                        if (
                            source[0]
                            != self.RETROARCH_COMMAND_HOST
                            or int(source[1])
                            != int(port)
                        ):
                            continue

                        text = response.decode(
                            "utf-8",
                            errors="replace",
                        ).strip()
                        self._record_retroarch_command(
                            "command_response",
                            command=normalized,
                            response=text,
                            attempt=attempt,
                            port=int(port),
                        )
                        return text

            except (OSError, socket.timeout) as exc:
                last_error = str(exc)
                self._record_retroarch_command(
                    "command_retry",
                    command=normalized,
                    attempt=attempt,
                    error=last_error,
                    port=int(port),
                )

        raise EmulatorError(
            "RetroArch network command did not respond: "
            f"{normalized}"
            + (
                f" ({last_error})"
                if last_error
                else ""
            )
        )

    def _retroarch_network_status(self) -> str:
        response = self._retroarch_network_request(
                "GET_STATUS",
                expect_response=True,
            )

        if not response:
            raise EmulatorError(
                "RetroArch GET_STATUS returned no response"
            )

        upper = response.upper()
        if upper.startswith("GET_STATUS PAUSED"):
            return "PAUSED"
        if upper.startswith("GET_STATUS PLAYING"):
            return "PLAYING"
        if upper.startswith("GET_STATUS CONTENTLESS"):
            return "CONTENTLESS"

        raise EmulatorError(
            f"Unexpected RetroArch GET_STATUS response: {response}"
        )

    def _wait_for_retroarch_state(
        self,
        wanted: str,
        *,
        timeout: float = 1.5,
    ) -> str:
        target = str(wanted).strip().upper()
        deadline = time.monotonic() + max(
            0.25,
            float(timeout),
        )
        last_state = ""
        last_error = ""

        while time.monotonic() < deadline:
            try:
                last_state = self._retroarch_network_status()
                if last_state == target:
                    return last_state
            except EmulatorError as exc:
                last_error = str(exc)

            time.sleep(0.05)

        raise EmulatorError(
            f"RetroArch did not reach {target}"
            + (
                f"; last state was {last_state}"
                if last_state
                else ""
            )
            + (
                f"; {last_error}"
                if last_error
                else ""
            )
        )

    def _wait_for_retroarch_command_ready(
        self,
        *,
        timeout: float = 2.5,
    ) -> str:
        deadline = time.monotonic() + max(
            0.5,
            float(timeout),
        )
        last_error = ""

        while time.monotonic() < deadline:
            try:
                return self._retroarch_network_status()
            except EmulatorError as exc:
                last_error = str(exc)
                time.sleep(0.05)

        raise EmulatorError(
            "RetroArch network control interface did not become ready"
            + (
                f": {last_error}"
                if last_error
                else ""
            )
        )

    # PrivyHub Phase A2 controller-hotkey state bridge
    HOTKEY_STATE_VERSION = "controller_hotkey_slot0_copy_v0.1"

    def set_hotkey_sender(
        self,
        sender: Callable[[str], dict[str, Any]],
    ) -> None:
        self._hotkey_sender = sender

    def _send_retroarch_hotkey(
        self,
        action: str,
    ) -> dict[str, Any]:
        self._refresh_process()

        process = self.process
        if process is None or process.poll() is not None:
            raise EmulatorError(
                "No PrivyHub game session is running"
            )

        sender = self._hotkey_sender
        if sender is None:
            raise EmulatorError(
                "Native controller hotkey bridge is unavailable"
            )

        self.record_save_state_probe_event(
            "retroarch_hotkey_attempt",
            action=action,
            pid=process.pid,
        )

        try:
            result = sender(action)
        except Exception as exc:
            self.record_save_state_probe_event(
                "retroarch_hotkey_result",
                action=action,
                ok=False,
                error=str(exc),
            )
            raise EmulatorError(
                f"RetroArch controller hotkey failed: {exc}"
            ) from exc

        self.record_save_state_probe_event(
            "retroarch_hotkey_result",
            action=action,
            ok=True,
            result=result,
        )
        return result

    def _active_state_stem(self) -> str:
        game = self.active_game
        if not isinstance(game, dict):
            raise EmulatorError(
                "No PrivyHub game session is running"
            )

        relative_path = str(
            game.get("relative_path", "")
        ).strip()
        if not relative_path:
            raise EmulatorError(
                "Active game record has no content path"
            )

        stem = Path(relative_path).stem
        if not stem:
            raise EmulatorError(
                "Unable to determine active save-state name"
            )
        return stem

    def _state_root(self) -> Path:
        cheat_session = self._active_cheat_session
        if isinstance(cheat_session, dict):
            relative = str(
                cheat_session.get("savestate_directory", "")
            ).strip()
            if not relative:
                raise EmulatorError(
                    "Active isolated profile has no savestate directory"
                )
            root = self._project_path(relative)
        else:
            root = self._project_path(
                "data/games/retroarch/states"
            )
        root.mkdir(
            parents=True,
            exist_ok=True,
        )
        return root

    def _find_state_files(
        self,
        filename: str,
    ) -> list[Path]:
        root = self._state_root()
        wanted = filename.casefold()
        matches: list[Path] = []
        for path in root.rglob("*"):
            if (
                path.is_file()
                and path.name.casefold() == wanted
            ):
                matches.append(path)
        return matches

    # PrivyHub A2/A3 patch 07: per-game slot identity
    def _active_game_state_identity(
        self,
    ) -> dict[str, str]:
        game = self.active_game
        if not isinstance(game, dict):
            raise EmulatorError(
                "No PrivyHub game session is running"
            )

        relative_path = str(
            game.get("relative_path", "")
        ).strip().replace("\\", "/")
        if not relative_path:
            raise EmulatorError(
                "Active game record has no content path"
            )

        system = str(
            game.get("system", "")
        ).strip()

        title = str(
            game.get("title", "")
        ).strip()
        if not title:
            title = Path(relative_path).stem

        key = (
            system.casefold()
            + "::"
            + relative_path.casefold()
        )

        identity = {
            "game_key": key,
            "game_title": title,
            "game_system": system,
            "game_relative_path": relative_path,
        }
        cheat_session = self._active_cheat_session
        if isinstance(cheat_session, dict):
            profile_id = str(cheat_session.get("profile_id", "")).strip()
            if not profile_id:
                raise EmulatorError(
                    "Active isolated profile has no deterministic profile id"
                )
            identity["cheat_profile_id"] = profile_id
        return identity

    def _state_slot_index_path(
        self,
    ) -> Path:
        cheat_session = self._active_cheat_session
        if isinstance(cheat_session, dict):
            relative = str(
                cheat_session.get("state_slot_index", "")
            ).strip()
            if not relative:
                raise EmulatorError(
                    "Active isolated profile has no state-slot index"
                )
            path = self._project_path(relative)
        else:
            path = self._project_path(
                "data/games/retroarch/privyhub_state_slots.json"
            )
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        return path

    def _read_state_slot_index(
        self,
    ) -> dict[str, Any]:
        path = self._state_slot_index_path()
        if not path.is_file():
            return {
                "schema": 1,
                "games": {},
            }

        try:
            payload = json.loads(
                path.read_text(
                    encoding="utf-8"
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

        if not isinstance(payload, dict):
            return {
                "schema": 1,
                "games": {},
            }

        games = payload.get(
            "games",
            {},
        )
        if not isinstance(games, dict):
            games = {}

        return {
            "schema": 1,
            "games": games,
        }

    def _write_state_slot_index(
        self,
        payload: dict[str, Any],
    ) -> None:
        path = self._state_slot_index_path()
        temporary = path.with_name(
            path.name + ".tmp"
        )

        try:
            temporary.write_text(
                json.dumps(
                    payload,
                    indent=2,
                    sort_keys=True,
                ) + "\n",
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
            raise EmulatorError(
                f"Unable to write save-state slot index: {exc}"
            ) from exc

    def _record_state_slot_index(
        self,
        slot: int,
        path: Path,
    ) -> None:
        identity = (
            self._active_game_state_identity()
        )
        payload = (
            self._read_state_slot_index()
        )
        games = payload["games"]

        entry = games.get(
            identity["game_key"]
        )
        if not isinstance(
            entry,
            dict,
        ):
            entry = {}

        slots = entry.get(
            "slots",
            {},
        )
        if not isinstance(
            slots,
            dict,
        ):
            slots = {}

        try:
            stat = path.stat()
            if stat.st_size <= 0:
                raise EmulatorError(
                    "Refusing to index an empty 0-byte savestate"
                )
            relative = str(
                path.relative_to(
                    self.project_root
                )
            ).replace("\\", "/")
        except (
            OSError,
            ValueError,
        ) as exc:
            raise EmulatorError(
                f"Unable to index save-state slot: {exc}"
            ) from exc

        slots[str(slot)] = {
            "state_file": relative,
            "size_bytes": int(
                stat.st_size
            ),
            "modified_unix_ms": int(
                stat.st_mtime
                * 1000
            ),
        }

        entry.update(
            identity
        )
        entry["slots"] = slots
        games[
            identity["game_key"]
        ] = entry
        payload["games"] = games

        self._write_state_slot_index(
            payload
        )

    def _save_state_slot_detail(
        self,
        slot: int,
    ) -> dict[str, Any]:
        normalized = (
            self._normalize_save_state_slot(
                slot
            )
        )
        identity = (
            self._active_game_state_identity()
        )

        base: dict[str, Any] = {
            "slot": normalized,
            **identity,
        }

        payload = (
            self._read_state_slot_index()
        )
        indexed_game = payload[
            "games"
        ].get(
            identity["game_key"]
        )

        if isinstance(
            indexed_game,
            dict,
        ):
            active_profile_id = identity.get("cheat_profile_id")
            if active_profile_id is not None and str(
                indexed_game.get("cheat_profile_id", "")
            ).strip().upper() != str(active_profile_id).strip().upper():
                return {
                    **base,
                    "exists": False,
                    "invalid": True,
                    "invalid_reason": "profile_identity_mismatch",
                    "ambiguous": False,
                    "overwrite_requires_confirmation": True,
                    "source": "privyhub_game_slot_index",
                }
            slots = indexed_game.get(
                "slots",
                {},
            )
            if isinstance(
                slots,
                dict,
            ):
                indexed_slot = slots.get(
                    str(normalized)
                )
                if isinstance(
                    indexed_slot,
                    dict,
                ):
                    relative = str(
                        indexed_slot.get(
                            "state_file",
                            "",
                        )
                    ).strip()

                    if relative:
                        try:
                            indexed_path = (
                                self._project_path(
                                    relative,
                                    must_exist=True,
                                )
                            )
                            if active_profile_id is not None:
                                try:
                                    indexed_path.relative_to(
                                        self._state_root().resolve()
                                    )
                                except ValueError:
                                    return {
                                        **base,
                                        "exists": False,
                                        "invalid": True,
                                        "invalid_reason": "profile_state_path_mismatch",
                                        "ambiguous": False,
                                        "overwrite_requires_confirmation": True,
                                        "state_file": str(
                                            indexed_path.relative_to(self.project_root)
                                        ).replace("\\", "/"),
                                        "source": "privyhub_game_slot_index",
                                    }
                            stat = (
                                indexed_path.stat()
                            )
                            if stat.st_size <= 0:
                                return {
                                    **base,
                                    "exists": False,
                                    "invalid": True,
                                    "invalid_reason": "zero_byte_state",
                                    "ambiguous": False,
                                    "size_bytes": 0,
                                    "modified_unix_ms": int(
                                        stat.st_mtime
                                        * 1000
                                    ),
                                    "state_file": str(
                                        indexed_path.relative_to(
                                            self.project_root
                                        )
                                    ).replace(
                                        "\\",
                                        "/",
                                    ),
                                    "source": (
                                        "privyhub_game_slot_index"
                                    ),
                                }
                            return {
                                **base,
                                "exists": True,
                                "ambiguous": False,
                                "size_bytes": int(
                                    stat.st_size
                                ),
                                "modified_unix_ms": int(
                                    stat.st_mtime
                                    * 1000
                                ),
                                "state_file": str(
                                    indexed_path.relative_to(
                                        self.project_root
                                    )
                                ).replace(
                                    "\\",
                                    "/",
                                ),
                                "source": (
                                    "privyhub_game_slot_index"
                                ),
                            }
                        except (
                            EmulatorError,
                            OSError,
                            ValueError,
                        ):
                            pass

        stem = (
            self._active_state_stem()
        )
        candidates = (
            self._find_state_files(
                f"{stem}.state{normalized}"
            )
        )

        if not candidates:
            return {
                **base,
                "exists": False,
                "ambiguous": False,
                "source": "legacy_discovery",
            }

        if len(candidates) != 1:
            return {
                **base,
                "exists": True,
                "ambiguous": True,
                "match_count": len(
                    candidates
                ),
                "source": "legacy_discovery",
            }

        path = candidates[0]
        try:
            stat = path.stat()
        except OSError as exc:
            return {
                **base,
                "exists": True,
                "ambiguous": False,
                "error": str(exc),
                "source": "legacy_discovery",
            }

        if stat.st_size <= 0:
            return {
                **base,
                "exists": False,
                "invalid": True,
                "invalid_reason": "zero_byte_state",
                "ambiguous": False,
                "size_bytes": 0,
                "modified_unix_ms": int(
                    stat.st_mtime
                    * 1000
                ),
                "state_file": str(
                    path.relative_to(
                        self.project_root
                    )
                ).replace("\\", "/"),
                "source": "legacy_discovery",
            }

        return {
            **base,
            "exists": True,
            "ambiguous": False,
            "size_bytes": int(
                stat.st_size
            ),
            "modified_unix_ms": int(
                stat.st_mtime
                * 1000
            ),
            "state_file": str(
                path.relative_to(
                    self.project_root
                )
            ).replace("\\", "/"),
            "source": "legacy_discovery",
        }

    def _save_state_slot_details(
        self,
    ) -> list[dict[str, Any]]:
        details = [
            self._save_state_slot_detail(slot)
            for slot in self.SAVE_STATE_SLOTS
        ]
        if isinstance(self._active_cheat_session, dict):
            for item in details:
                item["overwrite_requires_confirmation"] = bool(
                    item.get("exists")
                    or item.get("invalid")
                    or item.get("ambiguous")
                )
        return details

    @staticmethod
    def _copy_state_file(
        source: Path,
        destination: Path,
    ) -> None:
        destination.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        destination.write_bytes(
            source.read_bytes()
        )

    # PrivyHub A2/A3 patch 03: verified paused game-session lifecycle.
    # ------------------------------------------------------------------
    # B49: the PS2 launch kind (PCSX2), reached only with PRIVYHUB_PS2=1
    # ------------------------------------------------------------------

    def _ext_profile_layouts(self, game: dict[str, Any], kind: str) -> tuple[list | None, str]:
        """B77: the assigned Input Profile as PCSX2's (kind "ps2") / Dolphin's (kind "gamecube") four pad tables, and
        the game log's line. None = today's tables: the knob 0, the Default profile (or one equal to the identity),
        or a profile that fails the RetroArch path's own checks (logged; the launch goes on)."""
        import profile_layouts as _layouts
        what = "PS2" if kind == "ps2" else "GC"
        if not _layouts.enabled():
            return None, ""
        try:
            effective = self.input_profile_for_game(game)
            profile = effective.get("profile") if isinstance(effective, dict) else None
            if not isinstance(profile, dict):
                raise EmulatorError("Effective input profile is invalid")
            mapping = self._normalize_input_mapping(profile.get("mapping"))
            self._a8_validate_runtime_mapping(mapping)
        except Exception as exc:
            return None, f"{what} input profile: unusable ({type(exc).__name__}); today's layout"
        source = "assigned" if str(effective.get("source", "")) == "game_assignment" else "default"
        if _layouts.is_default(mapping):
            return None, f"{what} input profile: {source} overrides=0"
        if kind == "ps2":
            tables = _layouts.per_player(mapping, "ps2", _ps2.DS2_BINDINGS)
        else:
            tables = _layouts.per_player(mapping, "gamecube", _gc.PAD_LAYOUT)
        return tables, f"{what} input profile: {source} overrides={_layouts.overridden_players(mapping)}"

    def _ps2_patch_offer(self, game: dict[str, Any]) -> dict[str, Any] | None:
        """B80: the patches PCSX2's bundle has for this PS2 title and the user's toggles; None = nothing to offer
        (the knob 0, the title's serial / CRC not yet seen in PCSX2's log, or no patch in the bundle)."""
        import ps2_patches as _patches
        if _ps2 is None or not _patches.enabled():
            return None
        root = self.project_root
        ids = _patches.title_ids(root, game, Path(root) / _ps2.DATA_DIR / "logs")
        if ids is None:
            return None
        try:
            appimage = _ps2.find_appimage(root)
        except (_ps2.PS2Error, OSError):
            return None
        offered = _patches.available(_patches.bundle_groups(appimage, ids[0], ids[1]))
        if not offered:
            return None
        toggles = _patches.get_toggles(root, str(game.get("id", "")))
        return {"ids": ids, "available": offered, "toggles": toggles}

    def ps2_patches(self, game: dict[str, Any]) -> dict[str, Any] | None:
        """B80: the details' `ps2_patches` (no id, no serial: the available keys and the ones on)."""
        offer = self._ps2_patch_offer(game)
        if offer is None:
            return None
        on = [k for k in offer["available"] if (offer["toggles"] or {}).get(k)]
        return {"available": list(offer["available"]), "on": on}

    def set_ps2_patches(self, game: dict[str, Any], wanted: dict[str, bool]) -> dict[str, Any]:
        import ps2_patches as _patches
        offer = self._ps2_patch_offer(game)
        if offer is None:
            raise EmulatorError("No PCSX2 patch is available for this title")
        try:
            rec = _patches.set_toggles(self.project_root, str(game.get("id", "")), wanted, offer["available"])
        except ValueError as exc:
            raise EmulatorError(str(exc)) from exc
        return {"available": list(offer["available"]), "on": [k for k in offer["available"] if rec.get(k)]}

    def _ps2_game_settings(self, game: dict[str, Any], cheat_extra: dict[str, Any] | None = None,
                           handheld: bool = False) -> list[str]:
        """B80 (+ B81's cheats): the game's settings file before PCSX2 starts; the game log's lines. Nothing is
        written for a title without a toggle record and without a cheat pick (today).
        G6-SCREEN1b: `handheld` with the title's widescreen on -> its files journalled, then written with it off."""
        import ps2_patches as _patches
        # G6-SCREEN1b: a handheld launch's files not yet put back (a crash) are put back first (no journal: a no-op)
        _patches.restore_journal(self.project_root)
        self._ps2_ws_journaled = False
        if not _patches.enabled():
            return []
        root = self.project_root
        ids = _patches.title_ids(root, game, Path(root) / _ps2.DATA_DIR / "logs")
        toggles = _patches.get_toggles(root, str(game.get("id", "")))
        if ids is None:
            return []
        gamesettings = _ps2.ini_path(root).parent.parent / "gamesettings"
        if toggles is None and cheat_extra is None:
            # B81: a file this writer made before (a cheat launch's switch) is rewritten with cheats off; else today
            import cheat_dropins as _dropins
            if not (_dropins.enabled() and _patches.wrote_before(gamesettings, ids[0], ids[1])):
                return []
            cheat_extra = {"cheats": False}
        if handheld and toggles is not None and toggles.get("ws"):
            _patches.journal_game_ini(root, gamesettings, ids[0], ids[1])
            self._ps2_ws_journaled = True
            toggles = _patches.handheld_toggles(toggles)
        text = _patches.game_ini_text(toggles, cheat_extra)
        _patches.write_game_ini(gamesettings, ids[0], ids[1], text)
        return [_patches.log_line(toggles or {})]

    def _ps2_handheld_put_back(self, pcsx2_log: Path | None = None) -> str | None:
        """G6-SCREEN1b: a handheld launch's game settings files back to their earlier bytes; the game log's line."""
        import ps2_patches as _patches
        if not self._ps2_ws_journaled:
            return None
        self._ps2_ws_journaled = False
        seen = False
        try:
            seen = pcsx2_log is not None and _patches.settings_read_in_log(pcsx2_log.read_text(errors="replace"))
        except OSError:
            pass
        _patches.restore_journal(self.project_root)
        return f"PS2 handheld: game settings put back (PCSX2 had read them: {'yes' if seen else 'not seen'})"

    def _launch_pcsx2(
        self,
        game: dict[str, Any],
        players_chosen: int | None,
        cheat_source_index: int | None = None,
        cheat_enabled_indexes: list[int] | tuple[int, ...] | None = None,
        handheld: bool = False,
    ) -> dict[str, Any]:
        import players_session as _players_session

        # B81: a cheat launch's files, checked before anything is written (None = today)
        ps2_cheat_pick = None
        if cheat_source_index is not None:
            ps2_cheat_pick = self._ps2_cheat_pick(game, cheat_source_index, cheat_enabled_indexes)

        root = self.project_root
        try:
            paths = _ps2.read_paths(root)
            content = _ps2.resolve_title(paths["games_dir"], str(game.get("relative_path", "")))
            appimage = _ps2.find_appimage(root)
            data = self._project_path(_ps2.DATA_DIR)
            for sub in ("config", "memcards", "sstates", "bios"):
                (data / sub).mkdir(parents=True, exist_ok=True)
            _ps2.bios_copy_once(paths["bios_dir"], data / "bios")
            # B50: the slots' cards formatted on the hub when absent or all 0xFF (H3-P2's "Save failed")
            memcards = _ps2.ensure_memcards(root)
            ini = _ps2.ini_path(root)
            text = ini.read_text(encoding="utf-8") if ini.is_file() else ""
            bios = _ps2.choose_bios(data / "bios", _ps2.ini_get(text, "Filenames", "BIOS"))
        except (_ps2.PS2Error, OSError) as exc:
            raise EmulatorError(f"PS2 launch refused: {exc}") from exc

        chosen = _players_session.parse(players_chosen) if players_chosen is not None else None
        plan = _players_session.plan(_ps2.SYSTEM_ID, chosen or 2, None)
        adapter = _ps2.pick_adapter(_ps2.ini_get(text, "EmuCore/GS", "Adapter"), _ps2.default_runner)
        # B77: the assigned Input Profile onto the DualShock 2 bindings (None = today's)
        profile_tables, profile_line = self._ext_profile_layouts(game, "ps2")
        merged = _ps2.ini_merge(
            text,
            _ps2.settings_for(root, bios, adapter, int(plan["ports"]), bool(plan["multitap"]),
                              profile_tables),
        )
        ini.parent.mkdir(parents=True, exist_ok=True)
        temporary = ini.with_name(ini.name + ".privyhub.tmp")
        temporary.write_text(merged, encoding="utf-8")
        temporary.replace(ini)
        # B80: the title's patch toggles in its game settings file (no record: nothing written, as today)
        # B81: a cheat launch stages the ticked files as PCSX2's cheats file and switches cheats on for this title
        try:
            cheat_extra = None
            if ps2_cheat_pick is not None:
                import cheat_dropins as _dropins
                serial, crc = ps2_cheat_pick["ids"]
                _staged, groups = _dropins.stage_pnach(ini.parent.parent / "cheats", serial, crc,
                                                       ps2_cheat_pick["files"])
                cheat_extra = {"cheats": True, "cheat_groups": groups}
            patch_lines = self._ps2_game_settings(game, cheat_extra, handheld=handheld)
            if ps2_cheat_pick is not None:
                patch_lines.append(f"PS2 cheats: {len(ps2_cheat_pick['files'])} files enabled")
            if handheld:   # G6-SCREEN1b (absent on every other launch: today's log)
                import ps2_patches as _patches
                patch_lines.append(_patches.handheld_line(self._ps2_ws_journaled))
        except (OSError, ValueError) as exc:
            self._ps2_handheld_put_back()
            raise EmulatorError(f"PS2 launch refused: {exc}") from exc

        logs_dir = self._project_path("logs/games")
        logs_dir.mkdir(parents=True, exist_ok=True)
        log_path = logs_dir / (time.strftime("%Y%m%d-%H%M%S") + "-ps2.log")
        log_handle = log_path.open("a", encoding="utf-8", buffering=1)
        def utc_ms() -> str:
            t = time.time()
            return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(t)) + f".{int((t % 1) * 1000):03d}Z"

        log_handle.write("PrivyHub game session (PS2)\n")
        log_handle.write(
            f"{utc_ms()} PS2 launch: pcsx2 players={plan['ports']} multitap={str(bool(plan['multitap'])).lower()} "
            f"adapter={'named' if adapter else 'unset'}\n"
        )
        # B50: what the launch did to the slots' cards (created / formatted / kept)
        log_handle.write(
            f"{utc_ms()} PS2 memcards: " + " ".join(f"{k}={v}" for k, v in sorted(memcards.items())) + "\n"
        )
        if profile_line:   # B77 (empty with the knob 0: today's log)
            log_handle.write(f"{utc_ms()} {profile_line}\n")
        for line in patch_lines:   # B80 (none without a record: today's log)
            log_handle.write(f"{utc_ms()} {line}\n")
        log_handle.flush()

        # B53: PCSX2's own log for this launch, kept 30 days (the name: the UTC launch time only)
        launched_at = time.time()
        pcsx2_log = _ps2.pcsx2_log_for_launch(root, launched_at)
        pcsx2_log.parent.mkdir(parents=True, exist_ok=True)
        _ps2.prune_pcsx2_logs(pcsx2_log.parent, launched_at)
        log_handle.write(f"{utc_ms()} PS2 pcsx2-log: {pcsx2_log.name}\n")
        try:
            process = subprocess.Popen(
                _ps2.command(appimage, root, content, logfile=pcsx2_log),
                cwd=str(root),
                stdin=subprocess.DEVNULL,
                stdout=log_handle,
                stderr=subprocess.STDOUT,
                env=_ps2.launch_env(os.environ),
                start_new_session=True,
            )
        except Exception as exc:
            self._ps2_handheld_put_back()
            log_handle.close()
            raise EmulatorError(f"PS2 launch failed: {exc}") from exc

        def log_line(line: str) -> None:
            try:
                log_handle.write(f"{utc_ms()} {line}\n")   # UTC, for A's pause / resume timings
                log_handle.flush()
            except Exception:
                pass

        self.process = process
        self.log_handle = log_handle
        self.active_game = dict(game)
        self.started_at = time.monotonic()
        self._paused = False
        self._host_window_policy = None
        self._network_cmd_port = None
        self._disc_session = None   # B71
        self._active_cheat_session = None
        self._players_session = plan if chosen is not None else None
        self._hold_rewind_core = None
        self._launch_kind = "pcsx2"
        self._ps2_handheld = bool(handheld)   # G6-SCREEN1b
        self._last_device_args = []       # B66: PCSX2 takes its ports from its ini
        # B52: the session reads PCSX2's own log (the ELF line, the TLB check)
        self._ps2 = _ps2.Session(process.pid, log_line, log_path=pcsx2_log)

        if self._ps2.wait_window(alive=lambda: process.poll() is None) is None:
            self._ps2_handheld_put_back()
            try:
                self._pcsx2_stop()
            except Exception:
                pass
            raise EmulatorError("PS2 launch failed: PCSX2 showed no window")

        # H3-P2 (A, 2026-11-08): PCSX2 opens its PulseAudio stream ~10-15 s after its window; the stream's start
        # (and its stabilization pause) must not come before it, or the session's audio finds no sink-input.
        # B50: kept (the sink-input is the earliest proof of the audio stream), on the session's injectable clock
        waited = self._ps2.wait_audio(alive=lambda: process.poll() is None)
        log_line(f"PS2 audio: sink-input {'%.1fs' % waited if waited is not None else 'none'}")
        # G6-SCREEN1b: PCSX2 read its game settings at the disc (~1 s in, before its window and audio); put them back
        put_back = self._ps2_handheld_put_back(pcsx2_log)
        if put_back:
            log_line(put_back)

        payload = self.status()
        payload["action"] = "launch"
        payload["launch_kind"] = "pcsx2"
        payload["ps2_mode"] = True
        payload["ps2_multitap"] = bool(plan["multitap"])
        if chosen is not None:
            payload["players_session"] = dict(plan)
        return payload

    # B51: PrivyHub's SAVE / LOAD buttons for a PS2 session, through PINE (MsgSaveState 0x09 / MsgLoadState 0x0A)
    def _pcsx2_save_state(self, slot: int, replace: bool = False) -> dict[str, Any]:
        with self.lock:
            normalized = self._normalize_save_state_slot(slot)
            self._refresh_process()
            if self.process is None or self.active_game is None or self._ps2 is None:
                raise EmulatorError("No PrivyHub game session is running")
            existing = self._save_state_slot_detail(normalized)
            replacing = bool(existing.get("exists") or existing.get("invalid"))
            try:
                self._ps2.ensure_pine_pause()
            except _ps2.PS2Error as exc:
                raise EmulatorError(str(exc)) from exc
            folder = self._project_path(_ps2.DATA_DIR) / "sstates"
            folder.mkdir(parents=True, exist_ok=True)
            before = _ps2.state_files(folder)
            result = self._ps2.state_message(_ps2.MSG_SAVE_STATE, normalized)
            if result != _ps2.PINE_OK:
                self._ps2.log(f"PS2 save: slot {normalized} pine 0x09 {'no answer' if result is None else 'fail'}")
                raise EmulatorError("PCSX2 did not acknowledge the save state")
            got = self._ps2.wait_state_file(folder, normalized, before)
            if got is None:
                self._ps2.log(f"PS2 save: slot {normalized} pine 0x09 ok; file not complete in {_ps2.SAVE_BOUND_S:.1f}s")
                raise EmulatorError("PrivyHub could not verify the saved PS2 state")
            path, seconds = got
            self._record_state_slot_index(normalized, path)
            self._ps2.log(f"PS2 save: slot {normalized} pine 0x09 ok; file complete {seconds:.1f}s")
            payload = self.status()
            payload["action"] = "save_state"
            payload["slot"] = normalized
            payload["accepted"] = True
            payload["confirmed"] = True
            payload["replaced_existing"] = replacing
            payload["overwrite_requires_confirmation"] = False
            payload["control"] = "pcsx2_pine_save_state"
            payload["pine_response"] = "ok"
            payload["slot_detail"] = self._save_state_slot_detail(normalized)
            payload["state_file"] = str(path.relative_to(self.project_root)).replace("\\", "/")
            return payload

    def ps2_await_ready(self) -> bool | None:
        """B334: a PS2 launch paused by SIGSTOP (PINE not up yet): run it until PINE answers and its hotkey pause holds
        (`_ps2.PINE_READY_S`). None = not a PS2 session, or already paused by its hotkey (nothing done)."""
        with self.lock:
            sess = self._ps2 if self._launch_kind == "pcsx2" else None
            if sess is None or sess.paused_by != "sigstop":
                return None
            if _ps2.ready_check_on() and sess.log_path is None:     # B348: the boot's line is read from its log
                sess.log_path = _ps2.pcsx2_log_path(self.project_root)
            return sess.await_pine_pause()

    def _pcsx2_load_state(self, slot: int) -> dict[str, Any]:
        with self.lock:
            normalized = self._normalize_save_state_slot(slot)
            self._refresh_process()
            if self.process is None or self.active_game is None or self._ps2 is None:
                raise EmulatorError("No active game session is available to load")
            if not self._paused:
                raise EmulatorError("Load State requires the game to be paused")
            detail = self._save_state_slot_detail(normalized)
            if detail.get("invalid_reason") == "zero_byte_state":
                raise EmulatorError(f"Slot {normalized} contains an invalid 0-byte savestate; create a new save")
            if not detail.get("exists"):
                raise EmulatorError(f"No save state exists in Slot {normalized}")
            sess = self._ps2
            if sess.log_path is None:
                sess.log_path = _ps2.pcsx2_log_path(self.project_root)
            try:
                # B334 (PRIVYHUB_CAST=1): a PCSX2 still starting is waited for (a bound, then plain words); absent: today
                if (os.environ.get("PRIVYHUB_CAST") or "").strip() == "1" and sess.paused_by == "sigstop":
                    if not sess.await_pine_pause():
                        raise EmulatorError(_ps2.NOT_READY)
                else:
                    sess.ensure_pine_pause()
                # B52: hold the load until this launch's game has booted (PCSX2's `ELF Loading:` line); at the relaunch's
                # paused start that means letting PCSX2 run to it, then pausing again
                if not sess.elf_started():
                    sess.resume()
                    booted = sess.wait_elf()
                    sess.pause()
                    if not booted:
                        sess.log(f"PS2 load: slot {normalized} held; the game's ELF not up in {_ps2.ELF_WAIT_S:.0f}s")
                        raise EmulatorError("The game is still starting; play a moment, then load again")
            except _ps2.PS2Error as exc:
                raise EmulatorError(str(exc)) from exc
            # B348: the pause must really hold before the load (its check's resume press is a toggle); PCSX2 found
            # running is paused first, or the load is refused in words (absent: today)
            if _ps2.ready_check_on() and sess.status() == _ps2.PINE_RUNNING:
                if not (sess._hotkey() and sess._await(_ps2.PINE_PAUSED)):
                    sess.log(f"PS2 load: slot {normalized} held; PCSX2 was running and did not pause")
                    raise EmulatorError(_ps2.NOT_READY)
                sess.paused_by = "hotkey"
                sess.log(f"PS2 load: slot {normalized}; PCSX2 was running: paused first")
            pre = sess.picture()
            offset = sess.log_size()
            result = sess.state_message(_ps2.MSG_LOAD_STATE, normalized)
            if result != _ps2.PINE_OK:
                sess.log(f"PS2 load: slot {normalized} pine 0x0a {'no answer' if result is None else 'fail'}")
                raise EmulatorError("PCSX2 did not acknowledge the load state")
            sess.wait_log_line(sess.log_path, offset, f"Loaded state from slot {normalized}.")
            # B52: "confirmed" = the game runs from the state -- resume, check the window's picture, pause again
            try:
                sess.resume()
                verdict, seconds = sess.check_picture(pre[0] if pre else None, offset)
            except _ps2.PS2Error:
                verdict, seconds = "static", 0.0
            try:
                sess.pause()
            except _ps2.PS2Error:
                pass
            sess.log(f"PS2 load: slot {normalized} pine 0x0a ok; picture {verdict} {seconds:.1f}s")
            if verdict != "ok":
                raise EmulatorError("The game did not resume from the save")
            payload = self.status()
            payload["action"] = "load_state"
            payload["slot"] = normalized
            payload["accepted"] = True
            payload["confirmed"] = True
            payload["verification"] = "picture"
            payload["paused"] = True
            payload["control"] = "pcsx2_pine_load_state"
            payload["pine_response"] = "ok"
            payload["slot_detail"] = self._save_state_slot_detail(normalized)
            payload["state_file"] = detail.get("state_file")
            return payload

    # --- B55: the PS2 recovery save and the prompt's paths (only in a PCSX2 session, i.e. with PRIVYHUB_PS2=1) ------

    def _pcsx2_save_recovery_state(self) -> dict[str, Any]:
        """PINE 0x09 to the reserved slot 8, the file waited, the recovery index written as PS1's."""
        with self.lock:
            self._refresh_process()
            if self.process is None or self.active_game is None or self._ps2 is None:
                raise EmulatorError("No PrivyHub game session is running")
            slot = _ps2.RECOVERY_SLOT
            try:
                self._ps2.ensure_pine_pause()
            except _ps2.PS2Error as exc:
                raise EmulatorError(str(exc)) from exc
            folder = self._project_path(_ps2.DATA_DIR) / "sstates"
            folder.mkdir(parents=True, exist_ok=True)
            before = _ps2.state_files(folder)
            result = self._ps2.state_message(_ps2.MSG_SAVE_STATE, slot)
            if result != _ps2.PINE_OK:
                self._ps2.log(f"PS2 recovery save: slot {slot} pine 0x09 {'no answer' if result is None else 'fail'}")
                raise EmulatorError("PCSX2 did not acknowledge the save state")
            got = self._ps2.wait_state_file(folder, slot, before)
            if got is None:
                self._ps2.log(f"PS2 recovery save: slot {slot} pine 0x09 ok; file not complete in "
                              f"{_ps2.SAVE_BOUND_S:.1f}s")
                raise EmulatorError("PrivyHub could not verify the recovery savestate")
            path, seconds = got
            identity = self._active_game_state_identity()
            game = self.active_game if isinstance(self.active_game, dict) else {}
            relative = str(path.relative_to(self.project_root)).replace("\\", "/")
            saved_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
            self._write_recovery_index({
                "schema": "privyhub_recovery_save_v1",
                "state_file": relative,
                "saved_at": saved_at,
                "game_id": game.get("id"),
                "game_title": identity.get("game_title"),
                "game_key": identity.get("game_key"),
            })
            self._ps2.log(f"PS2 recovery save: slot {slot} pine 0x09 ok; file complete {seconds:.1f}s")
            return {
                "ok": True,
                "action": "save_recovery_state",
                "state_file": relative,
                "saved_at": saved_at,
                "size_bytes": int(path.stat().st_size),
                "ps2_states": "pine",
            }

    def _pcsx2_recovery_source(self) -> Path:
        detail = self.recovery_state_detail()
        if not detail.get("exists") or not detail.get("state_file"):
            raise EmulatorError("No recovery save exists for this game")
        source = self._project_path(str(detail["state_file"]))
        if not source.name.endswith(f".{_ps2.RECOVERY_SLOT:02d}.p2s"):
            raise EmulatorError("The recovery save is not this session's PS2 state")
        return source

    def _pcsx2_save_relaunch_state(self) -> dict[str, Any]:
        """B57: PINE 0x09 to the reserved slot 7, B52's file-complete check; no index (as PS1's relaunch save)."""
        with self.lock:
            self._refresh_process()
            if self.process is None or self.active_game is None or self._ps2 is None:
                raise EmulatorError("No PrivyHub game session is running")
            slot = _ps2.RELAUNCH_SLOT
            try:
                self._ps2.ensure_pine_pause()
            except _ps2.PS2Error as exc:
                raise EmulatorError(str(exc)) from exc
            folder = self._project_path(_ps2.DATA_DIR) / "sstates"
            folder.mkdir(parents=True, exist_ok=True)
            before = _ps2.state_files(folder)
            result = self._ps2.state_message(_ps2.MSG_SAVE_STATE, slot)
            if result != _ps2.PINE_OK:
                self._ps2.log(f"PS2 relaunch save: slot {slot} pine 0x09 {'no answer' if result is None else 'fail'}")
                raise EmulatorError("PCSX2 did not acknowledge the save state")
            got = self._ps2.wait_state_file(folder, slot, before)
            if got is None:
                self._ps2.log(f"PS2 relaunch save: slot {slot} pine 0x09 ok; file not complete in "
                              f"{_ps2.SAVE_BOUND_S:.1f}s")
                raise EmulatorError("PrivyHub could not verify the relaunch savestate")
            path, seconds = got
            self._ps2.log(f"PS2 relaunch save: slot {slot} pine 0x09 ok; file complete {seconds:.1f}s")
            return {
                "ok": True,
                "action": "save_relaunch_state",
                "state_path": path,
                "size_bytes": int(path.stat().st_size),
                "slot": slot,
                "ps2_states": "pine",
            }

    def _pcsx2_load_recovery_state_running(self, relaunch_source: Path | None = None) -> dict[str, Any]:
        """The prompt's Resume in a fresh PS2 launch: B52's ELF hold, PINE 0x0A slot 8, the picture; left running.

        B57: `relaunch_source` (the relaunch's `.07.p2s`) loads slot 7 the same way; a static / faulted picture raises
        with `ps2_picture` set (the state was loaded and the game did not run from it)."""
        with self.lock:
            self._refresh_process()
            if self.process is None or self.active_game is None or self._ps2 is None:
                raise EmulatorError("No active game session is available to load")
            if self._paused:
                raise EmulatorError("The running-core recovery load requires the game to be running")
            if relaunch_source is None:
                source = self._pcsx2_recovery_source()
                slot = _ps2.RECOVERY_SLOT
                what = "recovery"
            else:
                source = Path(relaunch_source)
                slot = _ps2.RELAUNCH_SLOT
                what = "relaunch"
                if not source.name.endswith(f".{slot:02d}.p2s") or not source.is_file():
                    raise EmulatorError("The relaunch save is not this session's PS2 state")
            sess = self._ps2
            if sess.log_path is None:
                sess.log_path = _ps2.pcsx2_log_path(self.project_root)
            try:
                if not sess.elf_started() and not sess.wait_elf():
                    sess.log(f"PS2 {what} load: slot {slot} held; the game's ELF not up in {_ps2.ELF_WAIT_S:.0f}s")
                    raise EmulatorError("The game is still starting; play a moment, then load again")
                sess.ensure_pine_pause()
            except _ps2.PS2Error as exc:
                raise EmulatorError(str(exc)) from exc
            pre = sess.picture()
            offset = sess.log_size()
            result = sess.state_message(_ps2.MSG_LOAD_STATE, slot)
            if result != _ps2.PINE_OK:
                sess.log(f"PS2 {what} load: slot {slot} pine 0x0a {'no answer' if result is None else 'fail'}")
                try:
                    sess.resume()
                except _ps2.PS2Error:
                    pass
                raise EmulatorError("PCSX2 did not acknowledge the load state")
            sess.wait_log_line(sess.log_path, offset, f"Loaded state from slot {slot}.")
            try:
                sess.resume()
                verdict, seconds = sess.check_picture(pre[0] if pre else None, offset)
            except _ps2.PS2Error:
                verdict, seconds = "static", 0.0
            sess.log(f"PS2 {what} load: slot {slot} pine 0x0a ok; picture {verdict} {seconds:.1f}s")
            if verdict != "ok":
                error = EmulatorError("The game did not resume from the save")
                error.ps2_picture = verdict
                raise error
            payload = self.status()
            payload["action"] = "load_recovery_state_running"
            payload["accepted"] = True
            payload["verification"] = "picture"
            payload["retroarch_response"] = None
            payload["retroarch_loading_line"] = None
            payload["source_sha256"] = self._state_file_diagnostic(source).get("sha256")
            payload["ps2_states"] = "pine"
            if relaunch_source is not None:
                payload["slot"] = slot
            return payload

    def _pcsx2_copy_recovery_state_to_slot(self, slot: int, *, replace: bool = False) -> dict[str, Any]:
        """The slot-8 file copied to the user slot's PCSX2 name (`.0N.p2s`), verified, the slot index written."""
        with self.lock:
            normalized = self._normalize_save_state_slot(slot)
            source = self._pcsx2_recovery_source()
            source_diag = self._state_file_diagnostic(source)
            if int(source_diag.get("size_bytes", 0) or 0) <= 0:
                raise EmulatorError("The recovery save is an invalid 0-byte file")
            prefix = source.name[: -len(f".{_ps2.RECOVERY_SLOT:02d}.p2s")]
            destination = source.with_name(f"{prefix}.{normalized:02d}.p2s")
            self._copy_state_file(source, destination)
            destination_diag = self._state_file_diagnostic(destination)
            if (
                int(destination_diag.get("size_bytes", 0) or 0) <= 0
                or destination_diag.get("sha256") != source_diag.get("sha256")
            ):
                raise EmulatorError("PrivyHub could not verify the copied savestate")
            self._record_state_slot_index(normalized, destination)
            payload = self.status()
            payload["action"] = "copy_recovery_state"
            payload["slot"] = normalized
            payload["accepted"] = True
            payload["confirmed"] = True
            payload["replaced_existing"] = False
            payload["slot_detail"] = self._save_state_slot_detail(normalized)
            payload["state_file"] = str(destination.relative_to(self.project_root)).replace("\\", "/")
            payload["ps2_states"] = "pine"
            return payload

    def _pcsx2_pause_resume(self, action: str) -> dict[str, Any]:
        try:
            how = self._ps2.pause() if action == "pause" else self._ps2.resume()
        except Exception as exc:
            raise EmulatorError(f"PS2 {action} failed: {exc}") from exc
        self._paused = action == "pause"
        payload = self.status()
        payload["action"] = action
        payload["paused"] = self._paused
        payload["ps2_" + action] = how
        payload["ps2_mode"] = True
        return payload

    def _pcsx2_stop(self) -> dict[str, Any]:
        process = self.process
        how = "gone"
        if process is not None and self._ps2 is not None:
            how = self._ps2.stop(process)
        self._close_quietly(self.log_handle)
        self.process = None
        self.log_handle = None
        self.active_game = None
        self.started_at = None
        self._paused = False
        self._host_window_policy = None
        self._network_cmd_port = None
        self._disc_session = None   # B71
        self._active_cheat_session = None
        self._players_session = None
        self._launch_kind = None
        self._ps2 = None
        self._gc = None
        self._n64_core = None
        payload = self.status()
        payload["action"] = "stop"
        payload["stopped"] = True
        payload["graceful"] = how.startswith("sigterm")
        payload["save_flush_confirmed"] = how.startswith("sigterm")
        payload["ps2_exit"] = how
        return payload

    # ------------------------------------------------------------------
    # B108: the board game's launch kind (Godot), reached only with PRIVYHUB_PARTY=1
    # ------------------------------------------------------------------

    def _party_row(self, fields: dict[str, Any]) -> None:
        _party.row(self._project_path, fields)

    def _launch_party(self, game: dict[str, Any], cheat_source_index: int | None = None,
                      mod_index: int | None = None) -> dict[str, Any]:
        if cheat_source_index is not None or mod_index is not None:
            self._party_row({"step": "refused", "why": _party.NO_EXTRAS})
            raise EmulatorError(_party.NO_EXTRAS)
        try:
            cfg = _party.read_config(os.environ)
        except _party.PartyError as exc:
            self._party_row({"step": "refused", "why": str(exc)})
            raise EmulatorError(str(exc)) from exc
        logs_dir = self._project_path("logs/games")
        logs_dir.mkdir(parents=True, exist_ok=True)
        log_handle = (logs_dir / (time.strftime("%Y%m%d-%H%M%S") + "-party.log")).open("a", encoding="utf-8",
                                                                                         buffering=1)
        log_handle.write(f"PrivyHub game session (the board game) renderer={cfg['renderer']}\n")
        try:
            _party.prepare(cfg, self._party_row, log_handle, os.environ)   # B148: the board's resources imported first
        except Exception as exc:
            self._party_row({"step": "board_import", "error": type(exc).__name__})   # launched as today all the same
        try:
            process = _party.start(cfg, log_handle, os.environ)
        except Exception as exc:
            log_handle.close()
            self._party_row({"step": "refused", "why": "the board did not start"})
            raise EmulatorError(f"The board game did not start: {type(exc).__name__}") from exc
        self._party_row({"step": "launch", "renderer": cfg["renderer"], "fullscreen": True,
                         "fields": sorted(k for k in cfg if cfg[k])})
        self.process = process
        self.log_handle = log_handle
        self.active_game = dict(game)
        self.started_at = time.monotonic()
        self._paused = False
        self._host_window_policy = None
        self._network_cmd_port = None
        self._disc_session = None
        self._active_cheat_session = None
        self._players_session = None
        self._hold_rewind_core = None
        self._launch_kind = _party.LAUNCH_KIND
        self._last_device_args = []
        sess = _party.Session(process.pid, self._party_row, **getattr(self, "_party_session_kwargs", {}))
        sess.renderer = cfg["renderer"]
        self._party = sess
        alive = lambda: process.poll() is None  # noqa: E731
        waited = sess.wait_window(alive)
        self._party_row({"step": "window", "found": waited is not None, "class": _party.WINDOW_CLASS,
                         "seconds": round(waited, 2) if waited is not None else None})
        if waited is None:
            try:
                self._party_stop()
            except Exception:
                pass
            raise EmulatorError("The board game showed no window")
        heard = sess.wait_audio(alive)
        self._party_row({"step": "audio", "sink_input": heard is not None,
                         "seconds": round(heard, 2) if heard is not None else None})
        self._party_row({"step": "pads", "in_event_order": _party.pads_in_order(sess.devices)})
        payload = self.status()
        payload["action"] = "launch"
        payload["launch_kind"] = _party.LAUNCH_KIND
        payload["party_mode"] = True
        return payload

    _PARTY_FIELDS = ("process", "log_handle", "active_game", "started_at", "_paused", "_host_window_policy",
                     "_network_cmd_port", "_disc_session", "_disc_tail", "_active_cheat_session", "_players_session",
                     "_hold_rewind_core", "_launch_kind", "_last_device_args", "_party")

    def _party_stash_begin(self) -> dict[str, Any]:
        """B110: the board's session set aside (its process keeps running) so the manager can run a mini game's title."""
        with self.lock:
            if self._party_stash is not None or self._launch_kind != _party.LAUNCH_KIND or self._party is None:
                raise EmulatorError("the board game is not the running session")
            stash = {name: getattr(self, name, None) for name in self._PARTY_FIELDS}
            for name in self._PARTY_FIELDS:
                setattr(self, name, None)
            self._paused = False
            self._last_device_args = []
            self._party_stash = stash
            return stash

    def _party_stash_end(self) -> None:
        """B110: the board's session back (the mini game's title already stopped)."""
        with self.lock:
            stash = self._party_stash
            if stash is None:
                return
            for name in self._PARTY_FIELDS:
                setattr(self, name, stash[name])
            self._party_stash = None

    def _party_pause_resume(self, action: str) -> dict[str, Any]:
        try:
            how = self._party.pause() if action == "pause" else self._party.resume()
        except Exception as exc:
            raise EmulatorError(f"The board game's {action} failed: {exc}") from exc
        self._paused = action == "pause"
        payload = self.status()
        payload["action"] = action
        payload["paused"] = self._paused
        payload["party_" + action] = how
        payload["party_mode"] = True
        return payload

    def _party_stop(self) -> dict[str, Any]:
        process = self.process
        how = "gone"
        if process is not None and self._party is not None:
            how = self._party.stop(process)
        self._close_quietly(self.log_handle)
        self.process = None
        self.log_handle = None
        self.active_game = None
        self.started_at = None
        self._paused = False
        self._host_window_policy = None
        self._network_cmd_port = None
        self._disc_session = None
        self._active_cheat_session = None
        self._players_session = None
        self._launch_kind = None
        self._party = None
        payload = self.status()
        payload["action"] = "stop"
        payload["stopped"] = True
        payload["graceful"] = how.startswith("quit")
        payload["save_flush_confirmed"] = how.startswith("quit")
        payload["party_exit"] = how
        return payload

    # ------------------------------------------------------------------
    # B69: the GameCube launch kind (Dolphin), reached only with PRIVYHUB_GAMECUBE=1
    # ------------------------------------------------------------------

    def _launch_dolphin(
        self,
        game: dict[str, Any],
        players_chosen: int | None,
        cheat_source_index: int | None = None,
        cheat_enabled_indexes: list[int] | tuple[int, ...] | None = None,
    ) -> dict[str, Any]:
        root = self.project_root
        try:
            content = _gc.resolve_title(_gc.read_dir(root), str(game.get("relative_path", "")))
            appimage = _gc.find_appimage(root)
        except (_gc.GCError, OSError) as exc:
            raise EmulatorError(f"GameCube launch refused: {exc}") from exc
        # B79: a cheat launch's codes, checked against the title's list before anything is written (None = today)
        gc_cheat_pick = None
        if cheat_source_index is not None:
            gc_cheat_pick = self._gc_cheat_pick(game, cheat_source_index, cheat_enabled_indexes)

        # four native ports on every launch, whatever the pick or the join (no multitap, no relaunch)
        plan = _gc.plan()
        user = self._project_path(_gc.USER_DIR)
        helper = None
        if self._gc_helper_sid is not None:
            # the previous Dolphin's AppImage helper (<= 10 s, then SIGKILL) before the next Popen
            helper = _gc.wait_helpers(self._gc_helper_sid)
            self._gc_helper_sid = None
        # B77: the assigned Input Profile onto the GameCube layout (None = today's GCPadNew.ini)
        profile_tables, profile_line = self._ext_profile_layouts(game, "gamecube")
        try:
            if gc_cheat_pick is not None:   # B79
                import gc_cheats as _gc_cheats
                _gc_cheats.write_enabled(user, gc_cheat_pick["gid"], gc_cheat_pick["ar"], gc_cheat_pick["gecko"])
                _gc.write_config(user, profile_tables, cheats=True)
            elif profile_tables is not None:
                _gc.write_config(user, profile_tables)
            else:
                _gc.write_config(user)
        except OSError as exc:
            raise EmulatorError(f"GameCube launch refused: {exc}") from exc

        logs_dir = self._project_path("logs/games")
        logs_dir.mkdir(parents=True, exist_ok=True)
        log_path = logs_dir / (time.strftime("%Y%m%d-%H%M%S") + "-gamecube.log")
        log_handle = log_path.open("a", encoding="utf-8", buffering=1)

        def utc_ms() -> str:
            t = time.time()
            return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(t)) + f".{int((t % 1) * 1000):03d}Z"

        log_handle.write("PrivyHub game session (GameCube)\n")
        log_handle.write(f"{utc_ms()} GC launch: dolphin ports={plan['ports']} backend=vulkan adapter=0 config=whole\n")
        if helper is not None:
            log_handle.write(f"{utc_ms()} GC helper: {helper}\n")
        if profile_line:   # B77 (empty with the knob 0: today's log)
            log_handle.write(f"{utc_ms()} {profile_line}\n")
        if gc_cheat_pick is not None:   # B79: the count only (no code name, no id)
            log_handle.write(f"{utc_ms()} GC cheats: {gc_cheat_pick['count']} enabled\n")
        # Dolphin's own log for this launch, kept 30 days (the name: the UTC launch time only)
        launched_at = time.time()
        dolphin_log = _gc.log_for_launch(root, launched_at)
        try:
            _gc.prune_logs(dolphin_log.parent, launched_at)
            kept = _gc.link_log(user, dolphin_log)
        except OSError as exc:
            log_handle.close()
            raise EmulatorError(f"GameCube launch refused: {exc}") from exc
        log_handle.write(f"{utc_ms()} GC dolphin-log: {dolphin_log.name}"
                         + (f" (kept an earlier one: {kept})" if kept != "none" else "") + "\n")
        log_handle.flush()
        try:
            process = subprocess.Popen(
                _gc.command(appimage, user, content),
                cwd=str(user),
                stdin=subprocess.DEVNULL,
                stdout=log_handle,
                stderr=subprocess.STDOUT,
                env=_gc.launch_env(os.environ),   # B72 (e): SDL kept off the virtual pads (=1 knob: today's)
                start_new_session=True,
            )
        except Exception as exc:
            log_handle.close()
            raise EmulatorError(f"GameCube launch failed: {exc}") from exc

        def log_line(line: str) -> None:
            try:
                log_handle.write(f"{utc_ms()} {line}\n")
                log_handle.flush()
            except Exception:
                pass

        self.process = process
        self.log_handle = log_handle
        self.active_game = dict(game)
        self.started_at = time.monotonic()
        self._paused = False
        self._host_window_policy = None
        self._network_cmd_port = None
        self._disc_session = None   # B71
        self._active_cheat_session = None
        self._players_session = plan
        self._hold_rewind_core = None
        self._launch_kind = "dolphin"
        self._last_device_args = []       # B66: Dolphin takes its ports from Dolphin.ini / GCPadNew.ini
        self._gc = _gc.Session(process.pid, log_line, log_path=dolphin_log, user_dir=user)

        sess = self._gc
        t0 = sess.clock()
        if sess.wait_window(alive=lambda: process.poll() is None) is None:
            try:
                self._dolphin_stop()
            except Exception:
                pass
            raise EmulatorError("GameCube launch failed: Dolphin showed no window")
        log_line(f"GC window: {sess.clock() - t0:.1f}s")
        # the shader pre-compile window (the emulation starts after it), then the audio stream (B50's lesson): the
        # stream's start and its stabilization pause come after both
        boot = sess.wait_boot(alive=lambda: process.poll() is None)
        log_line(f"GC boot: cpu thread {'%.1fs' % boot if boot is not None else 'none'}")
        waited = sess.wait_audio(alive=lambda: process.poll() is None)
        log_line(f"GC audio: sink-input {'%.1fs' % waited if waited is not None else 'none'}")
        try:
            sess.note_pads(force=True)
        except Exception:
            pass

        payload = self.status()
        payload["action"] = "launch"
        payload["launch_kind"] = "dolphin"
        payload["gc_mode"] = True
        payload["players_session"] = dict(plan)
        if gc_cheat_pick is not None:   # B79
            payload["gc_cheats"] = gc_cheat_pick["count"]
        return payload

    def _dolphin_ended(self, pid: int) -> None:
        """The exit's bookkeeping: the helper's session for the next launch, Dolphin's logs collected."""
        self._gc_helper_sid = int(pid)
        sess = self._gc
        if sess is not None and sess.user_dir is not None and sess.log_path is not None:
            try:
                _gc.collect_after_exit(sess.user_dir, sess.log_path)
            except OSError:
                pass

    def _dolphin_state_folder(self) -> Path:
        folder = self._project_path(_gc.USER_DIR) / "StateSaves"
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def _dolphin_save_slot(self, slot: int, what: str, bound: float) -> tuple[Path, float]:
        """Shift+F<slot> and the file's stable check (the caller holds the lock and made the pause hotkey-able)."""
        sess = self._gc
        folder = self._dolphin_state_folder()
        before = _gc.state_files(folder)
        if not sess.press_save(slot):
            sess.log(f"GC {what}: slot {slot} hotkey not sent (no window)")
            raise EmulatorError("Dolphin's window was not found for the save key")
        got = sess.wait_state_file(folder, slot, before, bound=bound)
        if got is None:
            sess.log(f"GC {what}: slot {slot} hotkey; file not stable in {bound:.1f}s")
            raise EmulatorError("PrivyHub could not verify the saved GameCube state")
        sess.log(f"GC {what}: slot {slot} hotkey; file stable {got[1]:.1f}s")
        return got

    # B69: PrivyHub's SAVE / LOAD buttons for a GameCube session, through Dolphin's state hotkeys
    def _dolphin_save_state(self, slot: int, replace: bool = False) -> dict[str, Any]:
        with self.lock:
            normalized = self._normalize_save_state_slot(slot)
            self._refresh_process()
            if self.process is None or self.active_game is None or self._gc is None:
                raise EmulatorError("No PrivyHub game session is running")
            existing = self._save_state_slot_detail(normalized)
            replacing = bool(existing.get("exists") or existing.get("invalid"))
            try:
                self._gc.ensure_hotkey_pause()
            except _gc.GCError as exc:
                raise EmulatorError(str(exc)) from exc
            path, _ = self._dolphin_save_slot(normalized, "save", _gc.SAVE_BOUND_S)
            self._record_state_slot_index(normalized, path)
            payload = self.status()
            payload["action"] = "save_state"
            payload["slot"] = normalized
            payload["accepted"] = True
            payload["confirmed"] = True
            payload["replaced_existing"] = replacing
            payload["overwrite_requires_confirmation"] = False
            payload["control"] = "dolphin_hotkey_save_state"
            payload["hotkey"] = f"Shift+F{normalized}"
            payload["slot_detail"] = self._save_state_slot_detail(normalized)
            payload["state_file"] = str(path.relative_to(self.project_root)).replace("\\", "/")
            return payload

    def _dolphin_load_slot(self, slot: int, what: str) -> tuple[str, float]:
        """Paused: F<slot>, a settle, the resume, B52's picture check (the caller pauses again or leaves it running)."""
        sess = self._gc
        if not sess.booted():
            sess.log(f"GC {what}: slot {slot} held; the CPU thread is not up")
            raise EmulatorError("The game is still starting; play a moment, then load again")
        try:
            sess.ensure_hotkey_pause()
        except _gc.GCError as exc:
            raise EmulatorError(str(exc)) from exc
        pre = sess.picture()
        if not sess.press_load(slot):
            sess.log(f"GC {what}: slot {slot} hotkey not sent (no window)")
            raise EmulatorError("Dolphin's window was not found for the load key")
        sess.sleep(_gc.LOAD_SETTLE_S)
        try:
            sess.resume()
            verdict, seconds = sess.check_picture(pre[0] if pre else None)
        except _gc.GCError:
            verdict, seconds = "static", 0.0
        sess.log(f"GC {what}: slot {slot} hotkey; picture {verdict} {seconds:.1f}s")
        return verdict, seconds

    def _dolphin_load_state(self, slot: int) -> dict[str, Any]:
        with self.lock:
            normalized = self._normalize_save_state_slot(slot)
            self._refresh_process()
            if self.process is None or self.active_game is None or self._gc is None:
                raise EmulatorError("No active game session is available to load")
            if not self._paused:
                raise EmulatorError("Load State requires the game to be paused")
            detail = self._save_state_slot_detail(normalized)
            if detail.get("invalid_reason") == "zero_byte_state":
                raise EmulatorError(f"Slot {normalized} contains an invalid 0-byte savestate; create a new save")
            if not detail.get("exists"):
                raise EmulatorError(f"No save state exists in Slot {normalized}")
            verdict, _ = self._dolphin_load_slot(normalized, "load")
            try:
                self._gc.pause()
            except _gc.GCError:
                pass
            if verdict != "ok":
                raise EmulatorError("The game did not resume from the save")
            payload = self.status()
            payload["action"] = "load_state"
            payload["slot"] = normalized
            payload["accepted"] = True
            payload["confirmed"] = True
            payload["verification"] = "picture"
            payload["paused"] = True
            payload["control"] = "dolphin_hotkey_load_state"
            payload["hotkey"] = f"F{normalized}"
            payload["slot_detail"] = self._save_state_slot_detail(normalized)
            payload["state_file"] = detail.get("state_file")
            return payload

    def _dolphin_save_recovery_state(self) -> dict[str, Any]:
        """Shift+F8 (the reserved slot), the file waited, the recovery index written as PS1's."""
        with self.lock:
            self._refresh_process()
            if self.process is None or self.active_game is None or self._gc is None:
                raise EmulatorError("No PrivyHub game session is running")
            try:
                self._gc.ensure_hotkey_pause()
            except _gc.GCError as exc:
                raise EmulatorError(str(exc)) from exc
            path, _ = self._dolphin_save_slot(_gc.RECOVERY_SLOT, "recovery save", _gc.RECOVERY_BOUND_S)
            identity = self._active_game_state_identity()
            game = self.active_game if isinstance(self.active_game, dict) else {}
            relative = str(path.relative_to(self.project_root)).replace("\\", "/")
            saved_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
            self._write_recovery_index({
                "schema": "privyhub_recovery_save_v1",
                "state_file": relative,
                "saved_at": saved_at,
                "game_id": game.get("id"),
                "game_title": identity.get("game_title"),
                "game_key": identity.get("game_key"),
            })
            return {
                "ok": True,
                "action": "save_recovery_state",
                "state_file": relative,
                "saved_at": saved_at,
                "size_bytes": int(path.stat().st_size),
                "gc_states": "hotkey",
            }

    def _dolphin_recovery_source(self) -> Path:
        detail = self.recovery_state_detail()
        if not detail.get("exists") or not detail.get("state_file"):
            raise EmulatorError("No recovery save exists for this game")
        source = self._project_path(str(detail["state_file"]))
        if not source.name.endswith(_gc.slot_suffix(_gc.RECOVERY_SLOT)):
            raise EmulatorError("The recovery save is not this session's GameCube state")
        return source

    def _dolphin_load_recovery_state_running(self) -> dict[str, Any]:
        """The prompt's Resume in a fresh GameCube launch: F8 into the paused game, the picture, left running."""
        with self.lock:
            self._refresh_process()
            if self.process is None or self.active_game is None or self._gc is None:
                raise EmulatorError("No active game session is available to load")
            if self._paused:
                raise EmulatorError("The running-core recovery load requires the game to be running")
            source = self._dolphin_recovery_source()
            sess = self._gc
            if not sess.booted():
                raise EmulatorError("The game is still starting; play a moment, then load again")
            try:
                if sess.paused_by is None:
                    sess.pause()
            except _gc.GCError as exc:
                raise EmulatorError(str(exc)) from exc
            verdict, _ = self._dolphin_load_slot(_gc.RECOVERY_SLOT, "recovery load")
            if sess.paused_by is not None:
                try:
                    sess.resume()
                except _gc.GCError:
                    pass
            if verdict != "ok":
                raise EmulatorError("The game did not resume from the save")
            payload = self.status()
            payload["action"] = "load_recovery_state_running"
            payload["accepted"] = True
            payload["verification"] = "picture"
            payload["retroarch_response"] = None
            payload["retroarch_loading_line"] = None
            payload["source_sha256"] = self._state_file_diagnostic(source).get("sha256")
            payload["gc_states"] = "hotkey"
            return payload

    def _dolphin_copy_recovery_state_to_slot(self, slot: int, *, replace: bool = False) -> dict[str, Any]:
        """The slot-8 file copied to the user slot's Dolphin name (`.s0N`), verified, the slot index written."""
        with self.lock:
            normalized = self._normalize_save_state_slot(slot)
            source = self._dolphin_recovery_source()
            source_diag = self._state_file_diagnostic(source)
            if int(source_diag.get("size_bytes", 0) or 0) <= 0:
                raise EmulatorError("The recovery save is an invalid 0-byte file")
            prefix = source.name[: -len(_gc.slot_suffix(_gc.RECOVERY_SLOT))]
            destination = source.with_name(prefix + _gc.slot_suffix(normalized))
            self._copy_state_file(source, destination)
            destination_diag = self._state_file_diagnostic(destination)
            if (
                int(destination_diag.get("size_bytes", 0) or 0) <= 0
                or destination_diag.get("sha256") != source_diag.get("sha256")
            ):
                raise EmulatorError("PrivyHub could not verify the copied savestate")
            self._record_state_slot_index(normalized, destination)
            payload = self.status()
            payload["action"] = "copy_recovery_state"
            payload["slot"] = normalized
            payload["accepted"] = True
            payload["confirmed"] = True
            payload["replaced_existing"] = False
            payload["slot_detail"] = self._save_state_slot_detail(normalized)
            payload["state_file"] = str(destination.relative_to(self.project_root)).replace("\\", "/")
            payload["gc_states"] = "hotkey"
            return payload

    def _dolphin_pause_resume(self, action: str) -> dict[str, Any]:
        try:
            how = self._gc.pause() if action == "pause" else self._gc.resume()
        except Exception as exc:
            raise EmulatorError(f"GameCube {action} failed: {exc}") from exc
        self._paused = action == "pause"
        payload = self.status()
        payload["action"] = action
        payload["paused"] = self._paused
        payload["gc_" + action] = how
        payload["gc_mode"] = True
        return payload

    def _dolphin_stop(self) -> dict[str, Any]:
        process = self.process
        how = "gone"
        if process is not None and self._gc is not None:
            how = self._gc.stop(process)
            self._dolphin_ended(process.pid)
        self._close_quietly(self.log_handle)
        self.process = None
        self.log_handle = None
        self.active_game = None
        self.started_at = None
        self._paused = False
        self._host_window_policy = None
        self._network_cmd_port = None
        self._disc_session = None   # B71
        self._active_cheat_session = None
        self._players_session = None
        self._launch_kind = None
        self._ps2 = None
        self._gc = None
        self._n64_core = None
        payload = self.status()
        payload["action"] = "stop"
        payload["stopped"] = True
        payload["graceful"] = how.startswith("sigterm")
        payload["save_flush_confirmed"] = how.startswith("sigterm")
        payload["gc_exit"] = how
        return payload

    def pause(self) -> dict[str, Any]:
        with self.lock:
            self._refresh_process()
            if self.process is None or self.process.poll() is not None:
                raise EmulatorError(
                    "No PrivyHub game session is running"
                )
            # B49: PCSX2's pause (the hotkey confirmed by PINE, else SIGSTOP)
            if self._launch_kind == "pcsx2":
                return self._pcsx2_pause_resume("pause")
            # B69: Dolphin's pause (the F10 hotkey confirmed by the CPU thread's clock, else SIGSTOP)
            if self._launch_kind == "dolphin":
                return self._dolphin_pause_resume("pause")
            # B108: the board's own pause action (Esc once; none before its first release)
            if _party is not None and self._launch_kind == _party.LAUNCH_KIND:
                return self._party_pause_resume("pause")

            observed = self._retroarch_network_status()

            if observed != "PAUSED":
                self._retroarch_network_request(
                    "PAUSE_TOGGLE",
                    expect_response=False,
                )
                observed = self._wait_for_retroarch_state(
                        "PAUSED"
                    )

            self._paused = True
            payload = self.status()
            payload["action"] = "pause"
            payload["paused"] = True
            payload["retroarch_state"] = observed
            self.record_save_state_probe_event(
                "lifecycle",
                action="pause",
                retroarch_state=observed,
                pid=(
                    self.process.pid
                    if self.process is not None
                    else None
                ),
            )
            return payload

    def resume(self) -> dict[str, Any]:
        with self.lock:
            self._refresh_process()
            if self.process is None or self.process.poll() is not None:
                raise EmulatorError(
                    "No PrivyHub game session is running"
                )
            # B49: PCSX2's resume (the way it was paused)
            if self._launch_kind == "pcsx2":
                return self._pcsx2_pause_resume("resume")
            # B69: Dolphin's resume (the way it was paused)
            if self._launch_kind == "dolphin":
                return self._dolphin_pause_resume("resume")
            # B108: the board's resume (Esc once if it was paused by key)
            if _party is not None and self._launch_kind == _party.LAUNCH_KIND:
                return self._party_pause_resume("resume")

            observed = self._retroarch_network_status()

            if observed != "PLAYING":
                self._retroarch_network_request(
                    "PAUSE_TOGGLE",
                    expect_response=False,
                )
                observed = self._wait_for_retroarch_state(
                        "PLAYING"
                    )

            self._paused = False
            payload = self.status()
            payload["action"] = "resume"
            payload["paused"] = False
            payload["retroarch_state"] = observed
            self.record_save_state_probe_event(
                "lifecycle",
                action="resume",
                retroarch_state=observed,
                pid=(
                    self.process.pid
                    if self.process is not None
                    else None
                ),
            )
            return payload

    # ------------------------------------------------------------------
    # D-BASE-R3: the recovery save. Its own file, never one of the three
    # player slots. `_normalize_save_state_slot` still rejects anything but
    # 1-3, so no existing path can reach this file by accident, and it is
    # never listed as a slot.
    # ------------------------------------------------------------------

    RECOVERY_STATE_SUFFIX = ".recovery"
    # B54: the multitap relaunch's own state (the user's slots, the slot index and the recovery index untouched)
    RELAUNCH_STATE_SUFFIX = ".relaunch"
    RECOVERY_INDEX_PATH = (
        "data/games/retroarch/privyhub_recovery_save.json"
    )

    def _recovery_index_path(self) -> Path:
        path = self._project_path(
            self.RECOVERY_INDEX_PATH
        )
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        return path

    def _read_recovery_index(self) -> dict[str, Any]:
        try:
            raw = self._recovery_index_path().read_text(
                encoding="utf-8"
            )
        except (OSError, ValueError):
            return {}

        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            return {}

        return payload if isinstance(payload, dict) else {}

    def _write_recovery_index(
        self,
        payload: dict[str, Any] | None,
    ) -> None:
        path = self._recovery_index_path()

        if not payload:
            try:
                path.unlink()
            except FileNotFoundError:
                pass
            except OSError:
                pass
            return

        path.write_text(
            json.dumps(payload, indent=2) + "\n",
            encoding="utf-8",
        )

    def recovery_state_detail(self) -> dict[str, Any]:
        """What the launcher needs to offer the recovery prompt."""
        payload = self._read_recovery_index()
        relative = str(
            payload.get("state_file", "")
        ).strip()

        detail: dict[str, Any] = {
            "exists": False,
            "state_file": relative or None,
            "saved_at": payload.get("saved_at"),
            "game_id": payload.get("game_id"),
            "game_title": payload.get("game_title"),
            "game_key": payload.get("game_key"),
            "size_bytes": 0,
        }

        if not relative:
            return detail

        try:
            path = self._project_path(relative)
        except Exception:
            return detail

        if not path.is_file():
            return detail

        try:
            size = int(path.stat().st_size)
        except OSError:
            return detail

        detail["exists"] = size > 0
        detail["size_bytes"] = size
        return detail

    def _recovery_state_path_for_active(
        self,
        *,
        must_exist: bool = True,
    ) -> Path:
        """Where this game's recovery save actually is.

        RetroArch's sort_savestates puts states under a per-core directory,
        so the file is not directly under the state root; save_state learns
        the real path from the probe diff and this must not re-guess it.
        The index written at save time is authoritative; the recursive
        search is the fallback for an index that is missing or stale.
        """
        stem = self._active_state_stem()
        filename = f"{stem}.state{self.RECOVERY_STATE_SUFFIX}"

        payload = self._read_recovery_index()
        relative = str(
            payload.get("state_file", "")
        ).strip()

        if relative:
            try:
                indexed = self._project_path(relative)
            except Exception:
                indexed = None

            if (
                indexed is not None
                and indexed.name.casefold() == filename.casefold()
                and indexed.is_file()
            ):
                return indexed

        matches = self._find_state_files(filename)

        if len(matches) == 1:
            return matches[0]

        if len(matches) > 1:
            raise EmulatorError(
                "Multiple recovery savestates match this game; "
                "refusing an ambiguous load"
            )

        if must_exist:
            raise EmulatorError(
                "No recovery save exists for this game"
            )

        return (
            self._state_root()
            / filename
        )

    def save_recovery_state(self) -> dict[str, Any]:
        """Same SAVE_STATE_SLOT 0 + copy mechanism, recovery destination."""
        # B49 skipped it; B55: a PS2 session's give-up save goes through PINE (slot 8), the recovery index as PS1's
        if self._launch_kind == "pcsx2":
            return self._pcsx2_save_recovery_state()
        # B69: a GameCube session's give-up save: Shift+F8, the file, the recovery index as PS1's
        if self._launch_kind == "dolphin":
            return self._dolphin_save_recovery_state()
        # B108: no save state of any kind for the board game (refused plainly, nothing sent)
        if _party is not None and (self._launch_kind == _party.LAUNCH_KIND or self._party_stash is not None):
            raise EmulatorError(_party.NO_STATES)
        with self.lock:
            self._refresh_process()
            if (
                self.process is None
                or self.process.poll() is not None
            ):
                raise EmulatorError(
                    "No PrivyHub game session is running"
                )

            captured = self._capture_slot0_state(
                probe_action="save_state_link_drop_recovery",
                probe_slot=0,
            )

            source = captured["source"]
            source_diag = captured["source_diag"]

            destination = source.with_name(
                source.name + self.RECOVERY_STATE_SUFFIX
            )

            self._copy_state_file(
                source,
                destination,
            )

            source_png = Path(str(source) + ".png")
            destination_png = Path(str(destination) + ".png")

            if source_png.is_file():
                self._copy_state_file(
                    source_png,
                    destination_png,
                )

            destination_diag = (
                self._state_file_diagnostic(
                    destination
                )
            )

            if (
                int(
                    destination_diag.get("size_bytes", 0) or 0
                )
                <= 0
                or destination_diag.get("sha256")
                != source_diag.get("sha256")
            ):
                self.record_save_state_probe_event(
                    "save_state_failure",
                    slot=0,
                    reason="recovery_copy_verification_failed",
                    source=source_diag,
                    destination=destination_diag,
                )
                raise EmulatorError(
                    "PrivyHub could not verify the recovery savestate"
                )

            identity = self._active_game_state_identity()
            game = (
                self.active_game
                if isinstance(self.active_game, dict)
                else {}
            )
            relative = str(
                destination.relative_to(self.project_root)
            ).replace("\\", "/")

            saved_at = (
                datetime.now(timezone.utc)
                .isoformat(timespec="seconds")
                .replace("+00:00", "Z")
            )

            self._write_recovery_index(
                {
                    "schema": "privyhub_recovery_save_v1",
                    "state_file": relative,
                    "saved_at": saved_at,
                    "game_id": game.get("id"),
                    "game_title": identity.get("game_title"),
                    "game_key": identity.get("game_key"),
                }
            )

            self.record_save_state_probe_event(
                "save_state_observation",
                slot=0,
                control="link_drop_recovery_save",
                source=source_diag,
                destination=destination_diag,
            )

            return {
                "ok": True,
                "action": "save_recovery_state",
                "state_file": relative,
                "saved_at": saved_at,
                "size_bytes": int(
                    destination_diag.get("size_bytes", 0) or 0
                ),
            }

    def load_recovery_state(self) -> dict[str, Any]:
        """Stage <stem>.state.recovery as slot 0 and LOAD_STATE_SLOT 0."""
        # B49: refused in a PS2 session
        if self._launch_kind == "pcsx2":
            raise EmulatorError(PS2_NO_STATES)
        # B69: and in a GameCube session (its recovery load is the running one below)
        if self._launch_kind == "dolphin":
            raise EmulatorError("The paused recovery load is not used in a GameCube session")
        # B108: no save state of any kind for the board game (refused plainly, nothing sent)
        if _party is not None and (self._launch_kind == _party.LAUNCH_KIND or self._party_stash is not None):
            raise EmulatorError(_party.NO_STATES)
        with self.lock:
            self._refresh_process()
            if (
                self.process is None
                or self.process.poll() is not None
                or self.active_game is None
            ):
                raise EmulatorError(
                    "No active game session is available to load"
                )

            if not self._paused:
                raise EmulatorError(
                    "Load State requires the game to be paused"
                )

            source = self._recovery_state_path_for_active()
            source_diag = self._state_file_diagnostic(source)

            if int(
                source_diag.get("size_bytes", 0) or 0
            ) <= 0:
                raise EmulatorError(
                    "The recovery save is an invalid 0-byte file"
                )

            stem = self._active_state_stem()
            scratch = source.with_name(f"{stem}.state")

            self._copy_state_file(
                source,
                scratch,
            )

            scratch_diag = self._state_file_diagnostic(scratch)

            if (
                scratch_diag.get("sha256")
                != source_diag.get("sha256")
                or int(
                    scratch_diag.get("size_bytes", 0) or 0
                )
                <= 0
            ):
                raise EmulatorError(
                    "PrivyHub could not verify the staged "
                    "recovery savestate"
                )

            source_png = Path(str(source) + ".png")
            scratch_png = Path(str(scratch) + ".png")

            if source_png.is_file():
                self._copy_state_file(
                    source_png,
                    scratch_png,
                )

            log_offset = (
                self._retroarch_session_log_position()
            )

            self.record_save_state_probe_event(
                "manager_action",
                action="load_state_link_drop_recovery",
                slot=0,
                source=source_diag,
                scratch=scratch_diag,
            )

            response = (
                self._retroarch_network_request(
                    "LOAD_STATE_SLOT 0",
                    expect_response=True,
                    timeout=2.0,
                    retries=1,
                )
            )

            if (
                not response
                or not response.upper().startswith(
                    "LOAD_STATE_SLOT 0"
                )
            ):
                raise EmulatorError(
                    "RetroArch nightly did not acknowledge "
                    "LOAD_STATE_SLOT 0"
                )

            time.sleep(0.30)

            failed_lines = [
                line
                for line in self._retroarch_session_log_since(
                    log_offset
                )
                if "failed to load state" in line.casefold()
            ]

            if failed_lines:
                raise EmulatorError(
                    "RetroArch reported Failed to load state"
                )

            payload = self.status()
            payload["action"] = "load_recovery_state"
            payload["accepted"] = True
            payload["retroarch_response"] = response
            return payload

    def save_relaunch_state(self) -> dict[str, Any]:
        """B54: the SAVE_STATE_SLOT 0 capture the recovery save uses, copied to `<stem>.state.relaunch` and verified.

        Only the multitap relaunch calls this (`relaunch_ports.py`); no index is written, and the file is overwritten at
        the title's next relaunch. RetroArch sessions only.
        """
        # B54 refused it; B57: a PS2 relaunch saves to PINE's reserved slot 7 (B52's file-complete check)
        if self._launch_kind == "pcsx2":
            return self._pcsx2_save_relaunch_state()
        # B69: four native ports never relaunch
        if self._launch_kind == "dolphin":
            raise EmulatorError(_gc.NO_RELAUNCH)
        # B108: no save state of any kind for the board game (refused plainly, nothing sent)
        if _party is not None and (self._launch_kind == _party.LAUNCH_KIND or self._party_stash is not None):
            raise EmulatorError(_party.NO_STATES)
        with self.lock:
            self._refresh_process()
            if self.process is None or self.process.poll() is not None:
                raise EmulatorError("No PrivyHub game session is running")
            captured = self._capture_slot0_state(probe_action="save_state_relaunch_ports", probe_slot=0)
            source = captured["source"]
            source_diag = captured["source_diag"]
            destination = source.with_name(source.name + self.RELAUNCH_STATE_SUFFIX)
            self._copy_state_file(source, destination)
            destination_diag = self._state_file_diagnostic(destination)
            if (
                int(destination_diag.get("size_bytes", 0) or 0) <= 0
                or destination_diag.get("sha256") != source_diag.get("sha256")
            ):
                raise EmulatorError("PrivyHub could not verify the relaunch savestate")
            self.record_save_state_probe_event(
                "save_state_observation",
                slot=0,
                control="relaunch_ports_save",
                source=source_diag,
                destination=destination_diag,
            )
            return {
                "ok": True,
                "action": "save_relaunch_state",
                "state_path": destination,
                "size_bytes": int(destination_diag.get("size_bytes", 0) or 0),
            }

    def load_recovery_state_running(self, source: Path | None = None) -> dict[str, Any]:
        """D-BASE-R3c2: load the recovery save into a RUNNING core.

        B54: `source` (the relaunch save) replaces the recovery save as the file staged; None = today's path exactly.

        The user's option A (2026-09-22). A recovery save captured mid-FMV
        loops when loaded into a paused core, fresh or not, and plays when
        loaded into a running one (D-BASE-R3c arms P/Q vs R). This is the
        recovery path only: `load_recovery_state` (paused) and the
        player Save/Load path are unchanged. Same staging, same
        verification, same LOAD_STATE_SLOT 0; the precondition is inverted
        and RetroArch's own `[State] Loading` line is required.
        """
        # B49 refused it; B55: a PS2 recovery save loads through PINE (B52's ELF hold and picture check)
        if self._launch_kind == "pcsx2":
            # B57: the relaunch's slot-7 save when `source` names it; None = B55's slot-8 call exactly
            if source is None:
                return self._pcsx2_load_recovery_state_running()
            return self._pcsx2_load_recovery_state_running(source)
        # B69: a GameCube recovery save loads by F8 (the picture checked), left running; no relaunch source
        if self._launch_kind == "dolphin":
            if source is not None:
                raise EmulatorError(_gc.NO_RELAUNCH)
            return self._dolphin_load_recovery_state_running()
        # B108: no save state of any kind for the board game (refused plainly, nothing sent)
        if _party is not None and (self._launch_kind == _party.LAUNCH_KIND or self._party_stash is not None):
            raise EmulatorError(_party.NO_STATES)
        with self.lock:
            self._refresh_process()
            if (
                self.process is None
                or self.process.poll() is not None
                or self.active_game is None
            ):
                raise EmulatorError(
                    "No active game session is available to load"
                )

            if self._paused:
                raise EmulatorError(
                    "The running-core recovery load requires the game "
                    "to be running"
                )

            observed = self._retroarch_network_status()
            if observed != "PLAYING":
                raise EmulatorError(
                    "RetroArch is not PLAYING "
                    f"({observed or 'no status'}); not loading"
                )

            source = source if source is not None else self._recovery_state_path_for_active()
            source_diag = self._state_file_diagnostic(source)

            if int(
                source_diag.get("size_bytes", 0) or 0
            ) <= 0:
                raise EmulatorError(
                    "The recovery save is an invalid 0-byte file"
                )

            stem = self._active_state_stem()
            scratch = source.with_name(f"{stem}.state")

            self._copy_state_file(
                source,
                scratch,
            )

            scratch_diag = self._state_file_diagnostic(scratch)

            if (
                scratch_diag.get("sha256")
                != source_diag.get("sha256")
                or int(
                    scratch_diag.get("size_bytes", 0) or 0
                )
                <= 0
            ):
                raise EmulatorError(
                    "PrivyHub could not verify the staged "
                    "recovery savestate"
                )

            source_png = Path(str(source) + ".png")
            scratch_png = Path(str(scratch) + ".png")

            if source_png.is_file():
                self._copy_state_file(
                    source_png,
                    scratch_png,
                )

            log_offset = (
                self._retroarch_session_log_position()
            )

            self.record_save_state_probe_event(
                "manager_action",
                action="load_state_link_drop_recovery_running",
                slot=0,
                source=source_diag,
                scratch=scratch_diag,
            )

            response = (
                self._retroarch_network_request(
                    "LOAD_STATE_SLOT 0",
                    expect_response=True,
                    timeout=2.0,
                    retries=1,
                )
            )

            if (
                not response
                or not response.upper().startswith(
                    "LOAD_STATE_SLOT 0"
                )
            ):
                raise EmulatorError(
                    "RetroArch nightly did not acknowledge "
                    "LOAD_STATE_SLOT 0"
                )

            loading_lines: list[str] = []
            deadline = time.monotonic() + 2.0

            while time.monotonic() < deadline:
                lines = self._retroarch_session_log_since(
                    log_offset
                )

                if any(
                    "failed to load state" in line.casefold()
                    for line in lines
                ):
                    raise EmulatorError(
                        "RetroArch reported Failed to load state"
                    )

                loading_lines = [
                    line
                    for line in lines
                    if "[state] loading state" in line.casefold()
                ]

                if loading_lines:
                    break

                time.sleep(0.10)

            if not loading_lines:
                raise EmulatorError(
                    "RetroArch acknowledged LOAD_STATE_SLOT 0 but logged "
                    "no [State] Loading line"
                )

            payload = self.status()
            payload["action"] = "load_recovery_state_running"
            payload["accepted"] = True
            payload["retroarch_response"] = response
            payload["retroarch_loading_line"] = loading_lines[-1][:300]
            payload["source_sha256"] = source_diag.get("sha256")
            return payload

    def copy_recovery_state_to_slot(
        self,
        slot: int,
        *,
        replace: bool = False,
    ) -> dict[str, Any]:
        """Put the recovery file into a player slot.

        Same destination naming, same copy verification and same slot index
        write as a manual save, and the same occupied-slot confirmation.
        The live emulator state is not re-saved: the recovery file is what
        the user is choosing to keep.
        """
        # B49 refused it; B55: the PS2 recovery file copied to the user slot's PCSX2 name
        if self._launch_kind == "pcsx2":
            return self._pcsx2_copy_recovery_state_to_slot(slot, replace=replace)
        # B69: the GameCube recovery file copied to the user slot's Dolphin name
        if self._launch_kind == "dolphin":
            return self._dolphin_copy_recovery_state_to_slot(slot, replace=replace)
        # B108: no save state of any kind for the board game (refused plainly, nothing sent)
        if _party is not None and (self._launch_kind == _party.LAUNCH_KIND or self._party_stash is not None):
            raise EmulatorError(_party.NO_STATES)
        with self.lock:
            normalized = self._normalize_save_state_slot(slot)

            replacing_existing = False
            if isinstance(self._active_cheat_session, dict):
                existing_detail = self._save_state_slot_detail(
                    normalized
                )
                replacing_existing = bool(
                    existing_detail.get("exists")
                    or existing_detail.get("invalid")
                    or existing_detail.get("ambiguous")
                )
                if replacing_existing and not bool(replace):
                    raise EmulatorError(
                        f"Profile save Slot {normalized} is already "
                        "occupied; explicit replacement confirmation "
                        "is required"
                    )

            source = self._recovery_state_path_for_active()
            source_diag = self._state_file_diagnostic(source)

            if int(
                source_diag.get("size_bytes", 0) or 0
            ) <= 0:
                raise EmulatorError(
                    "The recovery save is an invalid 0-byte file"
                )

            stem = self._active_state_stem()
            destination = source.with_name(
                f"{stem}.state{normalized}"
            )

            self._copy_state_file(
                source,
                destination,
            )

            source_png = Path(str(source) + ".png")
            destination_png = Path(str(destination) + ".png")

            if source_png.is_file():
                self._copy_state_file(
                    source_png,
                    destination_png,
                )

            destination_diag = self._state_file_diagnostic(
                destination
            )

            if (
                int(
                    destination_diag.get("size_bytes", 0) or 0
                )
                <= 0
                or destination_diag.get("sha256")
                != source_diag.get("sha256")
            ):
                raise EmulatorError(
                    "PrivyHub could not verify the copied savestate"
                )

            self._record_state_slot_index(
                normalized,
                destination,
            )

            payload = self.status()
            payload["action"] = "copy_recovery_state"
            payload["slot"] = normalized
            payload["accepted"] = True
            payload["confirmed"] = True
            payload["replaced_existing"] = bool(replacing_existing)
            payload["slot_detail"] = self._save_state_slot_detail(
                normalized
            )
            payload["state_file"] = str(
                destination.relative_to(self.project_root)
            ).replace("\\", "/")
            return payload

    # B389 (queue DF, used only under PRIVYHUB_SWITCH_SAVE_ASIDE): a switch's kept save has its own place and its own
    # discard. It never writes, replaces or deletes the recovery index (`privyhub_recovery_save.json`) or the files it
    # names, of this game or any other (proof 6: a switch's kept save went through the one recovery index and its
    # discard at the move's done removed the user's own recovery save). RetroArch: slot 0 captured as the recovery
    # save does, copied to `<stem>.state.switch`. PS2 / GameCube: the scratch slot (9; never the recovery slot 8),
    # copied to `<file>.switch`. Its own index `privyhub_switch_save.json`; nothing offers it at a start.
    SWITCH_STATE_SUFFIX = ".switch"
    SWITCH_INDEX_PATH = "data/games/retroarch/privyhub_switch_save.json"

    def _switch_index_path(self) -> Path:
        path = self._project_path(self.SWITCH_INDEX_PATH)
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def _switch_copy(self, source: Path) -> tuple[Path, dict[str, Any]]:
        """The kept file beside its source (and its picture), verified by hash."""
        destination = source.with_name(source.name + self.SWITCH_STATE_SUFFIX)
        self._copy_state_file(source, destination)
        source_png = Path(str(source) + ".png")
        if source_png.is_file():
            self._copy_state_file(source_png, Path(str(destination) + ".png"))
        src = self._state_file_diagnostic(source)
        dst = self._state_file_diagnostic(destination)
        if int(dst.get("size_bytes", 0) or 0) <= 0 or dst.get("sha256") != src.get("sha256"):
            raise EmulatorError("PrivyHub could not verify the switch's kept save")
        return destination, dst

    def save_switch_state(self) -> dict[str, Any]:
        """B389: the switch's kept save, in its own place (see above); the recovery index and its files untouched."""
        with self.lock:
            self._refresh_process()
            if self.process is None or self.process.poll() is not None:
                raise EmulatorError("No PrivyHub game session is running")
            if _party is not None and (self._launch_kind == _party.LAUNCH_KIND or self._party_stash is not None):
                raise EmulatorError(_party.NO_STATES)
            if self._launch_kind == "pcsx2":
                if self.active_game is None or self._ps2 is None:
                    raise EmulatorError("No PrivyHub game session is running")
                try:
                    self._ps2.ensure_pine_pause()
                except _ps2.PS2Error as exc:
                    raise EmulatorError(str(exc)) from exc
                folder = self._project_path(_ps2.DATA_DIR) / "sstates"
                folder.mkdir(parents=True, exist_ok=True)
                before = _ps2.state_files(folder)
                slot = _ps2.SCRATCH_SLOT
                if self._ps2.state_message(_ps2.MSG_SAVE_STATE, slot) != _ps2.PINE_OK:
                    raise EmulatorError("PCSX2 did not acknowledge the save state")
                got = self._ps2.wait_state_file(folder, slot, before)
                if got is None:
                    raise EmulatorError("PrivyHub could not verify the switch's kept save")
                source = got[0]
            elif self._launch_kind == "dolphin":
                if self.active_game is None or self._gc is None:
                    raise EmulatorError("No PrivyHub game session is running")
                try:
                    self._gc.ensure_hotkey_pause()
                except _gc.GCError as exc:
                    raise EmulatorError(str(exc)) from exc
                source, _ = self._dolphin_save_slot(_gc.SCRATCH_SLOT, "switch save", _gc.RECOVERY_BOUND_S)
            else:
                captured = self._capture_slot0_state(probe_action="save_state_switch_kept", probe_slot=0)
                source = captured["source"]
            destination, diag = self._switch_copy(Path(source))
            identity = self._active_game_state_identity()
            game = self.active_game if isinstance(self.active_game, dict) else {}
            relative = str(destination.relative_to(self.project_root)).replace("\\", "/")
            saved_at = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
            self._switch_index_path().write_text(json.dumps({
                "schema": "privyhub_switch_save_v1",
                "state_file": relative,
                "saved_at": saved_at,
                "game_id": game.get("id"),
                "game_key": identity.get("game_key"),
            }, indent=2) + "\n", encoding="utf-8")
            return {"ok": True, "action": "save_switch_state", "state_file": relative, "saved_at": saved_at,
                    "size_bytes": int(diag.get("size_bytes", 0) or 0)}

    def discard_switch_state(self) -> dict[str, Any]:
        """B389: the switch's own discard: its kept file (and picture) and its own index; nothing of the recovery's."""
        with self.lock:
            path = self._switch_index_path()
            removed = False
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                payload = {}
            relative = str(payload.get("state_file", "") if isinstance(payload, dict) else "").strip()
            if relative.endswith(self.SWITCH_STATE_SUFFIX):     # only ever a kept file of its own
                try:
                    kept = self._project_path(relative)
                except Exception:
                    kept = None
                if kept is not None:
                    for candidate in (kept, Path(str(kept) + ".png")):
                        try:
                            candidate.unlink()
                            removed = True
                        except FileNotFoundError:
                            pass
                        except OSError as exc:
                            raise EmulatorError(f"Unable to remove the switch's kept save: {exc}") from exc
            try:
                path.unlink()
            except FileNotFoundError:
                pass
            return {"ok": True, "action": "discard_switch_state", "removed": removed}

    def discard_recovery_state(self) -> dict[str, Any]:
        with self.lock:
            detail = self.recovery_state_detail()
            relative = detail.get("state_file")

            removed = False

            if relative:
                try:
                    path = self._project_path(str(relative))
                except Exception:
                    path = None

                if path is not None:
                    for candidate in (
                        path,
                        Path(str(path) + ".png"),
                    ):
                        try:
                            candidate.unlink()
                            removed = True
                        except FileNotFoundError:
                            pass
                        except OSError as exc:
                            raise EmulatorError(
                                "Unable to remove the recovery save: "
                                f"{exc}"
                            ) from exc

            self._write_recovery_index(None)

            return {
                "ok": True,
                "action": "discard_recovery_state",
                "removed": removed,
            }

    # D-BASE-R3: the slot-0 capture half of save_state, extracted so the
    # recovery save uses the identical RetroArch command, the identical
    # artifact observation and the identical stability wait. Only the
    # destination differs, and the recovery destination is never a slot.
    N64_LOAD_PAUSED_BOUND_S = 1.5    # B65

    def _n64_confirm_paused_for_load(self, slot: int) -> int:
        """B65 (an N64 session only): GET_STATUS must answer PAUSED within the bound before the load; else the load is
        refused (never sent) with a `continue_skipped` event for the plugin's row. Returns the ms it took."""
        t0 = time.monotonic()
        deadline = t0 + self.N64_LOAD_PAUSED_BOUND_S
        last = None
        while True:
            try:
                last = self._retroarch_network_status()
                if last == "PAUSED":
                    return int((time.monotonic() - t0) * 1000.0)
            except EmulatorError:
                pass
            if time.monotonic() >= deadline:
                break
            time.sleep(0.05)
        reason = f"n64: core not paused {last}" if last else "n64: command port silent"
        self._n64_continue_event = {"event": "continue_skipped", "slot": slot, "reason": reason}
        self.record_save_state_probe_event("load_state_failure", slot=slot, reason=reason)
        raise EmulatorError(f"N64 load refused: {reason}")

    def _n64_pause_for_save(self, probe_slot: int) -> bool:
        """B61 (an N64 session only): pause a PLAYING core before its save. True = it was paused here (resume after).
        A core that does not pause refuses the save (never sent into a running N64 core)."""
        observed = self._retroarch_network_status()
        if observed == "PAUSED":
            return False
        self._retroarch_network_request("PAUSE_TOGGLE", expect_response=False)
        try:
            self._wait_for_retroarch_state("PAUSED")
        except EmulatorError as exc:
            raise EmulatorError(f"N64: the core did not pause for the save ({exc})") from exc
        self.record_save_state_probe_event("n64_paused_for_save", slot=probe_slot)
        return True

    def _n64_resume_after_save(self) -> None:
        """B61: the PAUSE_TOGGLE back after a save the N64 path paused for (best effort; the session's own resume
        path still applies if this fails)."""
        try:
            self._retroarch_network_request("PAUSE_TOGGLE", expect_response=False)
            self._wait_for_retroarch_state("PLAYING")
        except EmulatorError:
            pass

    def _capture_slot0_state(
        self,
        *,
        probe_action: str,
        probe_slot: int,
    ) -> dict[str, Any]:
        stem = self._active_state_stem()
        before = self._save_state_probe_snapshot()
        log_offset = (
            self._retroarch_session_log_position()
        )

        self.record_save_state_probe_event(
            "manager_action",
            action=probe_action,
            slot=probe_slot,
            state_files_before=before,
            game=(
                dict(self.active_game)
                if isinstance(
                    self.active_game,
                    dict,
                )
                else None
            ),
        )

        # B61: an N64 core is never saved while running (C23's hang): paused first, resumed after
        n64_resume_after = False
        if getattr(self, "_n64_core", None):
            n64_resume_after = self._n64_pause_for_save(probe_slot)
        try:
            command_response = (
                self._retroarch_network_request(
                    "SAVE_STATE_SLOT 0",
                    expect_response=True,
                    timeout=2.0,
                    retries=1,
                )
            )
        finally:
            if n64_resume_after:
                self._n64_resume_after_save()

        if (
            not command_response
            or not command_response.upper().startswith(
                "SAVE_STATE_SLOT 0"
            )
        ):
            self.record_save_state_probe_event(
                "save_state_failure",
                slot=probe_slot,
                reason="direct_command_not_acknowledged",
                retroarch_response=command_response,
                retroarch_log=(
                    self._retroarch_session_log_since(
                        log_offset
                    )
                ),
            )
            raise EmulatorError(
                "RetroArch nightly did not acknowledge "
                "SAVE_STATE_SLOT 0"
            )

        # The direct action may queue an asynchronous save task. Observe the
        # slot-0 artifact, then wait until it is non-zero and stable before
        # copying it anywhere.
        deadline = time.monotonic() + 5.0
        matching: list[dict[str, Any]] = []
        changes: dict[str, list[dict[str, Any]]] = {
            "created": [],
            "modified": [],
            "removed": [],
        }
        wanted_name = (
            stem + ".state"
        ).casefold()

        while time.monotonic() < deadline:
            time.sleep(0.05)
            after = self._save_state_probe_snapshot()
            changes = self._save_state_probe_diff(
                before,
                after,
            )
            matching = [
                item
                for item in (
                    changes["created"]
                    + changes["modified"]
                )
                if Path(
                    str(item.get("path", ""))
                ).name.casefold() == wanted_name
            ]
            if matching:
                break

        if len(matching) != 1:
            self.record_save_state_probe_event(
                "save_state_failure",
                slot=probe_slot,
                reason="slot0_not_created_or_modified",
                changes=changes,
                matching_slot0_changes=matching,
                retroarch_response=command_response,
                retroarch_log=(
                    self._retroarch_session_log_since(
                        log_offset
                    )
                ),
            )
            raise EmulatorError(
                "RetroArch did not create or update the slot-0 "
                "savestate after SAVE_STATE_SLOT 0"
            )

        relative = Path(
            str(matching[0]["path"])
        )
        source = (
            self._state_root()
            / relative
        )

        source_diag = (
            self._wait_for_nonzero_stable_state(
                source,
                timeout=5.0,
            )
        )
        source_size = int(
            source_diag.get(
                "size_bytes",
                0,
            )
            or 0
        )

        if source_size <= 0:
            self.record_save_state_probe_event(
                "save_state_failure",
                slot=probe_slot,
                reason="zero_byte_slot0",
                changes=changes,
                source=source_diag,
                retroarch_response=command_response,
                retroarch_log=(
                    self._retroarch_session_log_since(
                        log_offset
                    )
                ),
            )
            raise EmulatorError(
                "RetroArch produced an empty 0-byte savestate; "
                "the save was rejected and was not indexed"
            )

        return {
            "stem": stem,
            "source": source,
            "source_diag": source_diag,
            "changes": changes,
            "matching": matching,
            "command_response": command_response,
            "log_offset": log_offset,
        }

    def save_state(
        self,
        slot: int,
        *,
        replace: bool = False,
    ) -> dict[str, Any]:
        # B51: a PS2 session saves through PINE, answering exactly as the PS1 path (B49's refusal gone for the button)
        if self._launch_kind == "pcsx2":
            return self._pcsx2_save_state(slot, replace)
        # B69: a GameCube session saves by Shift+F<n>, answering exactly as the PS1 path
        if self._launch_kind == "dolphin":
            return self._dolphin_save_state(slot, replace)
        # B108: no save state of any kind for the board game (refused plainly, nothing sent)
        if _party is not None and (self._launch_kind == _party.LAUNCH_KIND or self._party_stash is not None):
            raise EmulatorError(_party.NO_STATES)
        with self.lock:
            normalized = self._normalize_save_state_slot(
                slot
            )
            replacing_existing = False
            if isinstance(self._active_cheat_session, dict):
                existing_detail = self._save_state_slot_detail(normalized)
                replacing_existing = bool(
                    existing_detail.get("exists")
                    or existing_detail.get("invalid")
                    or existing_detail.get("ambiguous")
                )
                if replacing_existing and not bool(replace):
                    raise EmulatorError(
                        f"Profile save Slot {normalized} is already occupied; "
                        "explicit replacement confirmation is required"
                    )
            captured = self._capture_slot0_state(
                probe_action="save_state_nightly_direct",
                probe_slot=normalized,
            )

            stem = captured["stem"]
            source = captured["source"]
            source_diag = captured["source_diag"]
            changes = captured["changes"]
            matching = captured["matching"]
            command_response = captured["command_response"]
            log_offset = captured["log_offset"]

            destination = source.with_name(
                source.name + str(normalized)
            )
            self._copy_state_file(
                source,
                destination,
            )

            source_png = Path(
                str(source) + ".png"
            )
            destination_png = Path(
                str(destination) + ".png"
            )
            if source_png.is_file():
                self._copy_state_file(
                    source_png,
                    destination_png,
                )
            elif replacing_existing and destination_png.exists():
                try:
                    destination_png.unlink()
                except OSError as exc:
                    raise EmulatorError(
                        f"Unable to remove stale replaced savestate preview: {exc}"
                    ) from exc

            destination_diag = (
                self._state_file_diagnostic(
                    destination
                )
            )

            if (
                int(
                    destination_diag.get(
                        "size_bytes",
                        0,
                    )
                    or 0
                )
                <= 0
                or destination_diag.get(
                    "sha256"
                )
                != source_diag.get(
                    "sha256"
                )
            ):
                self.record_save_state_probe_event(
                    "save_state_failure",
                    slot=normalized,
                    reason="slot_copy_verification_failed",
                    source=source_diag,
                    destination=destination_diag,
                    retroarch_response=command_response,
                    retroarch_log=(
                        self._retroarch_session_log_since(
                            log_offset
                        )
                    ),
                )
                raise EmulatorError(
                    "PrivyHub could not verify the copied savestate"
                )

            self.record_save_state_probe_event(
                "save_state_observation",
                slot=normalized,
                changes=changes,
                matching_slot0_changes=matching,
                state_file_observed=True,
                control=(
                    "retroarch_nightly_save_state_slot"
                ),
                source=source_diag,
                destination=destination_diag,
                retroarch_response=command_response,
                retroarch_log=(
                    self._retroarch_session_log_since(
                        log_offset
                    )
                ),
            )

            self._record_state_slot_index(
                normalized,
                destination,
            )

            payload = self.status()
            payload["action"] = "save_state"
            payload["slot"] = normalized
            payload["accepted"] = True
            payload["confirmed"] = True
            payload["replaced_existing"] = bool(replacing_existing)
            payload["overwrite_requires_confirmation"] = False
            payload["control"] = (
                "retroarch_nightly_save_state_slot"
            )
            payload["retroarch_response"] = (
                command_response
            )
            payload["slot_detail"] = (
                self._save_state_slot_detail(
                    normalized
                )
            )
            payload["state_file"] = str(
                destination.relative_to(
                    self.project_root
                )
            ).replace("\\", "/")
            return payload

    # --- B71: "Change disc" (a multi-disc PS1 session only; every other session never reaches these) ----------------

    def _disc_refresh(self) -> None:
        """RetroArch's own `Setting disc in tray: k/n` lines since the last read (the launch's, a swap's)."""
        sess, tail = self._disc_session, self._disc_tail
        if sess is None or tail is None:
            return
        text = tail.read()
        if sess.get("_launch_line_open") and sess.get("launched_disc") is None:   # B74: the first line is the launch's
            sess["launched_disc"] = _disc_swap.first_index(text, int(sess["discs"]))
        k = _disc_swap.last_index(text, int(sess["discs"]))
        if k is not None:
            sess["disc"] = k

    def _disc_start_prepare(self, game: dict[str, Any], content_path: Any, core_path: Any, session_config: Any,
                            start_disc: Any) -> tuple[int, int, str] | None:
        """B74: (disc, discs, record result) for a multi-disc set's library launch, after its record is set; else None."""
        if start_disc is None:
            return None
        sess = _disc_swap.session_for(content_path, str(game.get("system", "")))
        if sess is None:
            return None
        n = int(sess["discs"])
        j = _disc_swap.parse_start_disc(start_disc, n)
        result = _disc_swap.ldci_set(_disc_swap.savefile_dir_from_config(session_config),
                                     Path(str(core_path)).name, content_path, j)
        return j, n, result

    def _disc_game_log(self, line: str) -> None:
        try:
            if self.log_handle is not None:
                self.log_handle.write(line + "\n")
                self.log_handle.flush()
        except (OSError, ValueError):
            pass

    def disc_swap(self, disc: Any) -> dict[str, Any]:
        """Open the tray, step to `disc`, close the tray; the game left paused. The PS1-shaped reply."""
        with self.lock:
            self._refresh_process()
            sess = self._disc_session
            if self.process is None or self.process.poll() is not None or sess is None:
                raise EmulatorError("This game has one disc")
            if self._launch_kind not in (None, "retroarch"):
                raise EmulatorError("Change disc is only for a PlayStation game")
            n = int(sess["discs"])
            try:
                target = int(str(disc).strip())
            except (TypeError, ValueError) as exc:
                raise EmulatorError(f"disc must be 1 to {n}") from exc
            if not 1 <= target <= n:
                raise EmulatorError(f"disc must be 1 to {n}")
            if not self._paused:
                raise EmulatorError("Pause the game to change disc")
            self._disc_refresh()
            sess["_launch_line_open"] = False   # B74: after this, a line is a swap's, never the launch's
            start = sess.get("disc")
            t0 = time.monotonic()
            if start == target:
                result = {"disc": target, "steps": 0}
                changed = False
            else:
                swapper = _disc_swap.Swapper(
                    lambda cmd: self._retroarch_network_request(cmd, expect_response=False),
                    self._disc_tail, n)
                try:
                    result = swapper.run(start, target)
                except _disc_swap.DiscSwapError as exc:
                    sess["disc"] = exc.disc
                    ms = round((time.monotonic() - t0) * 1000.0)
                    self._disc_game_log(f"PS1 disc swap failed: {start if start is not None else '?'} -> {target} ({exc})")
                    self._disc_event = {"event": "disc_swap", "ok": False, "from_disc": start, "disc": exc.disc,
                                        "target": target, "discs": n, "steps": len(swapper.sent), "ms": ms,
                                        "reason": str(exc), "launched_disc": sess.get("launched_disc")}
                    raise EmulatorError("PrivyHub could not change the disc") from exc
                changed = True
                sess["disc"] = result["disc"]
            ms = round((time.monotonic() - t0) * 1000.0)
            # the pause is never toggled; it must still hold
            state = self._retroarch_network_status()
            if state != "PAUSED":
                raise EmulatorError("The game is no longer paused after the disc change")
            if changed:
                self._disc_game_log(f"PS1 disc swap: {start if start is not None else '?'} -> {target}")
            self._disc_event = {"event": "disc_swap", "ok": True, "from_disc": start, "disc": target, "discs": n,
                                "changed": changed, "steps": int(result["steps"]), "ms": ms,
                                "launched_disc": sess.get("launched_disc")}   # B74
            payload = self.status()
            payload["action"] = "disc_swap"
            payload["accepted"] = True
            payload["confirmed"] = True
            payload["control"] = _disc_swap.CONTROL
            payload["from_disc"] = start
            payload["disc"] = target
            payload["discs"] = n
            payload["changed"] = changed
            payload["steps"] = int(result["steps"])
            return payload

    def disc_after_load(self, payload: Any) -> Any:
        """A LOAD on a multi-disc session: the state may carry another disc (no log line says which) -> unknown."""
        if self._disc_session is not None:
            self._disc_session["disc"] = None
            if isinstance(payload, dict) and "discs" in payload:
                payload["disc"] = None
        return payload

    # PrivyHub A2/A3 patch 07: nightly live-state load
    def load_state(
        self,
        slot: int,
    ) -> dict[str, Any]:
        # B51: a PS2 session loads through PINE, answering exactly as the PS1 path
        if self._launch_kind == "pcsx2":
            return self._pcsx2_load_state(slot)
        # B69: a GameCube session loads by F<n> (B52's picture check), answering exactly as the PS1 path
        if self._launch_kind == "dolphin":
            return self._dolphin_load_state(slot)
        # B108: no save state of any kind for the board game (refused plainly, nothing sent)
        if _party is not None and (self._launch_kind == _party.LAUNCH_KIND or self._party_stash is not None):
            raise EmulatorError(_party.NO_STATES)
        with self.lock:
            normalized = (
                self._normalize_save_state_slot(
                    slot
                )
            )

            self._refresh_process()
            if (
                self.process is None
                or self.process.poll()
                is not None
                or self.active_game
                is None
            ):
                raise EmulatorError(
                    "No active game session is available to load"
                )

            if not self._paused:
                raise EmulatorError(
                    "Load State requires the game to be paused"
                )

            detail = (
                self._save_state_slot_detail(
                    normalized
                )
            )

            if detail.get(
                "invalid",
                False,
            ):
                self.record_save_state_probe_event(
                    "load_state_failure",
                    slot=normalized,
                    reason=detail.get(
                        "invalid_reason",
                        "invalid_slot",
                    ),
                    slot_detail=detail,
                )
                raise EmulatorError(
                    f"Slot {normalized} contains an invalid "
                    "0-byte savestate; create a new save"
                )

            if not detail.get(
                "exists",
                False,
            ):
                raise EmulatorError(
                    f"No save state exists in Slot {normalized}"
                )

            if detail.get(
                "ambiguous",
                False,
            ):
                raise EmulatorError(
                    f"Multiple save-state files match Slot {normalized}; "
                    "refusing an ambiguous load"
                )

            relative = str(
                detail.get(
                    "state_file",
                    "",
                )
            ).strip()
            if not relative:
                raise EmulatorError(
                    f"Slot {normalized} has no indexed state file"
                )

            source = (
                self._project_path(
                    relative,
                    must_exist=True,
                )
            )
            source_diag = (
                self._state_file_diagnostic(
                    source
                )
            )

            if (
                int(
                    source_diag.get(
                        "size_bytes",
                        0,
                    )
                    or 0
                )
                <= 0
            ):
                self.record_save_state_probe_event(
                    "load_state_failure",
                    slot=normalized,
                    reason="zero_byte_source",
                    source=source_diag,
                )
                raise EmulatorError(
                    f"Slot {normalized} contains an invalid "
                    "0-byte savestate; create a new save"
                )

            stem = (
                self._active_state_stem()
            )
            scratch = source.with_name(
                f"{stem}.state"
            )

            self._copy_state_file(
                source,
                scratch,
            )
            scratch_diag = (
                self._state_file_diagnostic(
                    scratch
                )
            )

            if (
                scratch_diag.get(
                    "sha256"
                )
                != source_diag.get(
                    "sha256"
                )
                or int(
                    scratch_diag.get(
                        "size_bytes",
                        0,
                    )
                    or 0
                )
                <= 0
            ):
                self.record_save_state_probe_event(
                    "load_state_failure",
                    slot=normalized,
                    reason="slot0_staging_verification_failed",
                    source=source_diag,
                    scratch=scratch_diag,
                )
                raise EmulatorError(
                    "PrivyHub could not verify the staged slot-0 savestate"
                )

            source_png = Path(
                str(source)
                + ".png"
            )
            scratch_png = Path(
                str(scratch)
                + ".png"
            )
            if source_png.is_file():
                self._copy_state_file(
                    source_png,
                    scratch_png,
                )

            log_offset = (
                self._retroarch_session_log_position()
            )

            self.record_save_state_probe_event(
                "manager_action",
                action="load_state_nightly_direct",
                slot=normalized,
                source=source_diag,
                scratch=scratch_diag,
            )

            # B65: an N64 load only into a core that answers PAUSED right now (B61: never a state into a running core)
            n64_status_ms = None
            if getattr(self, "_n64_core", None):
                n64_status_ms = self._n64_confirm_paused_for_load(normalized)
            t_load = time.monotonic()

            response = (
                self._retroarch_network_request(
                    "LOAD_STATE_SLOT 0",
                    expect_response=True,
                    timeout=2.0,
                    retries=1,
                )
            )
            if n64_status_ms is not None and response and response.upper().startswith("LOAD_STATE_SLOT 0"):
                self._n64_continue_event = {"event": "continue_load", "slot": normalized,
                                            "status_ms": n64_status_ms,
                                            "load_ms": int((time.monotonic() - t_load) * 1000.0)}

            if (
                not response
                or not response.upper().startswith(
                    "LOAD_STATE_SLOT 0"
                )
            ):
                self.record_save_state_probe_event(
                    "load_state_failure",
                    slot=normalized,
                    reason="direct_command_not_acknowledged",
                    source=source_diag,
                    scratch=scratch_diag,
                    retroarch_response=response,
                    retroarch_log=(
                        self._retroarch_session_log_since(
                            log_offset
                        )
                    ),
                )
                raise EmulatorError(
                    "RetroArch nightly did not acknowledge "
                    "LOAD_STATE_SLOT 0"
                )

            time.sleep(
                0.30
            )

            state_log = (
                self._retroarch_session_log_since(
                    log_offset
                )
            )
            failed_lines = [
                line
                for line in state_log
                if "failed to load state"
                in line.casefold()
            ]

            if failed_lines:
                self.record_save_state_probe_event(
                    "load_state_failure",
                    slot=normalized,
                    reason="retroarch_rejected_state",
                    source=source_diag,
                    scratch=scratch_diag,
                    retroarch_response=response,
                    retroarch_log=state_log,
                )
                raise EmulatorError(
                    "RetroArch reported Failed to load state"
                )

            observed = (
                self._retroarch_network_status()
            )

            if observed != "PAUSED":
                self._paused = False
                pause_result = self.pause()
                observed = str(
                    pause_result.get(
                        "retroarch_state",
                        "",
                    )
                ).upper()

            if observed != "PAUSED":
                raise EmulatorError(
                    "RetroArch did not return to PAUSED after "
                    "the load-state action"
                )

            self._paused = True

            success_lines = [
                line
                for line in state_log
                if (
                    "[State]" in line
                    and "loaded"
                    in line.casefold()
                    and "failed"
                    not in line.casefold()
                )
            ]

            self.record_save_state_probe_event(
                "load_state_observation",
                slot=normalized,
                source=source_diag,
                scratch=scratch_diag,
                process_alive=True,
                control=(
                    "retroarch_nightly_load_state_slot"
                ),
                response=response,
                retroarch_state=observed,
                retroarch_log=state_log,
                retroarch_success_lines=success_lines,
            )

            payload = self.status()
            payload["action"] = (
                "load_state"
            )
            payload["slot"] = (
                normalized
            )
            payload["accepted"] = True
            payload["confirmed"] = bool(
                success_lines
            )
            payload["verification"] = (
                "retroarch_log"
                if success_lines
                else "visual_required"
            )
            payload["paused"] = True
            payload["control"] = (
                "retroarch_nightly_load_state_slot"
            )
            payload["retroarch_response"] = (
                response
            )
            payload["slot_detail"] = (
                self._save_state_slot_detail(
                    normalized
                )
            )
            payload["state_file"] = (
                relative
            )
            return payload


    @staticmethod
    def _request_graceful_frontend_close(
        process: subprocess.Popen[Any],
    ) -> str:
        if process.poll() is not None:
            return "already_exited"

        if os.name != "nt":
            process.terminate()
            return "sigterm"

        try:
            import ctypes
            from ctypes import wintypes

            user32 = ctypes.WinDLL(
                "user32",
                use_last_error=True,
            )
            WM_CLOSE = 0x0010
            target_pid = int(process.pid)
            posted = 0

            callback_type = ctypes.WINFUNCTYPE(
                wintypes.BOOL,
                wintypes.HWND,
                wintypes.LPARAM,
            )

            user32.EnumWindows.argtypes = [
                callback_type,
                wintypes.LPARAM,
            ]
            user32.EnumWindows.restype = wintypes.BOOL
            user32.GetWindowThreadProcessId.argtypes = [
                wintypes.HWND,
                ctypes.POINTER(wintypes.DWORD),
            ]
            user32.GetWindowThreadProcessId.restype = wintypes.DWORD
            user32.PostMessageW.argtypes = [
                wintypes.HWND,
                wintypes.UINT,
                wintypes.WPARAM,
                wintypes.LPARAM,
            ]
            user32.PostMessageW.restype = wintypes.BOOL

            @callback_type
            def visit_window(
                hwnd: int,
                _lparam: int,
            ) -> bool:
                nonlocal posted
                pid = wintypes.DWORD()
                user32.GetWindowThreadProcessId(
                    hwnd,
                    ctypes.byref(pid),
                )
                if int(pid.value) == target_pid:
                    if user32.PostMessageW(
                        hwnd,
                        WM_CLOSE,
                        0,
                        0,
                    ):
                        posted += 1
                return True

            user32.EnumWindows(
                visit_window,
                0,
            )

            if posted <= 0:
                raise EmulatorError(
                    "No RetroArch window accepted WM_CLOSE"
                )

            return f"wm_close:{posted}"

        except EmulatorError:
            raise
        except Exception as exc:
            raise EmulatorError(
                f"Unable to request graceful RetroArch window close: {exc}"
            ) from exc

    @staticmethod
    def _force_stop_process(
        process: subprocess.Popen[Any],
    ) -> None:
        if process.poll() is not None:
            return

        if os.name == "nt":
            subprocess.run(
                [
                    "taskkill",
                    "/PID",
                    str(process.pid),
                    "/T",
                    "/F",
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        else:
            process.terminate()

        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                pass

    # PrivyHub A2/A3 patch 10: self-diagnosing savestate control
    # One fresh per-launch trace now covers lifecycle, NCI, file evidence,
    # RetroArch state-loader output, and save/load verification.
    SAVE_STATE_PROBE_VERSION = "a2_a3_game_session_trace_v0.2"
    SAVE_STATE_PROBE_RELATIVE = "logs/games/save_state_probe.txt"

    def _save_state_probe_path(self) -> Path:
        return self._project_path(
            self.SAVE_STATE_PROBE_RELATIVE
        )

    def _save_state_probe_config_lines(
        self,
        path: Path,
    ) -> list[str]:
        if not path.is_file():
            return ["<missing>"]

        patterns = (
            "stdin_cmd_enable",
            "network_cmd_enable",
            "network_cmd_port",
            "input_joypad_driver",
            "input_enable_hotkey",
            "input_save_state",
            "input_load_state",
            "savefile_directory",
            "savestate_directory",
            "sort_savestates",
            "cheat_database_path",
        )
        try:
            return [
                line.strip()
                for line in path.read_text(
                    encoding="utf-8",
                    errors="replace",
                ).splitlines()
                if any(
                    pattern in line.casefold()
                    for pattern in patterns
                )
            ]
        except OSError as exc:
            return [f"<read error: {exc}>"]

    def _save_state_probe_snapshot(self) -> list[dict[str, Any]]:
        root = self._state_root()
        if not root.is_dir():
            return []

        rows: list[dict[str, Any]] = []
        try:
            for path in sorted(root.rglob("*")):
                if not path.is_file():
                    continue
                try:
                    stat = path.stat()
                except OSError:
                    continue
                rows.append(
                    {
                        "path": path.relative_to(root).as_posix(),
                        "size": int(stat.st_size),
                        "mtime_ns": int(stat.st_mtime_ns),
                    }
                )
        except OSError:
            return rows
        return rows

    @staticmethod
    def _save_state_probe_diff(
        before: list[dict[str, Any]],
        after: list[dict[str, Any]],
    ) -> dict[str, list[dict[str, Any]]]:
        before_map = {
            str(item.get("path")): item
            for item in before
        }
        after_map = {
            str(item.get("path")): item
            for item in after
        }
        created = [
            after_map[path]
            for path in sorted(after_map.keys() - before_map.keys())
        ]
        removed = [
            before_map[path]
            for path in sorted(before_map.keys() - after_map.keys())
        ]
        modified = [
            after_map[path]
            for path in sorted(after_map.keys() & before_map.keys())
            if (
                after_map[path].get("size") != before_map[path].get("size")
                or after_map[path].get("mtime_ns") != before_map[path].get("mtime_ns")
            )
        ]
        return {
            "created": created,
            "modified": modified,
            "removed": removed,
        }

    def _state_file_diagnostic(
        self,
        path: Path,
    ) -> dict[str, Any]:
        result: dict[str, Any] = {
            "path": str(path),
            "exists": path.is_file(),
        }

        if not path.is_file():
            return result

        try:
            stat = path.stat()
            result["size_bytes"] = int(
                stat.st_size
            )
            result["mtime_ns"] = int(
                stat.st_mtime_ns
            )
            if stat.st_size > 0:
                digest = hashlib.sha256()
                with path.open("rb") as handle:
                    while True:
                        chunk = handle.read(
                            1024 * 1024
                        )
                        if not chunk:
                            break
                        digest.update(
                            chunk
                        )
                result["sha256"] = (
                    digest.hexdigest().upper()
                )
            else:
                result["sha256"] = None
        except OSError as exc:
            result["error"] = str(exc)

        try:
            result["project_relative"] = str(
                path.resolve().relative_to(
                    self.project_root
                )
            ).replace("\\", "/")
        except (
            OSError,
            ValueError,
        ):
            pass

        return result

    def _wait_for_nonzero_stable_state(
        self,
        path: Path,
        *,
        timeout: float = 5.0,
    ) -> dict[str, Any]:
        deadline = time.monotonic() + max(
            0.25,
            float(timeout),
        )
        previous: tuple[int, int] | None = None
        stable_hits = 0
        last = self._state_file_diagnostic(
            path
        )

        while time.monotonic() < deadline:
            last = self._state_file_diagnostic(
                path
            )
            size = int(
                last.get(
                    "size_bytes",
                    0,
                )
                or 0
            )
            mtime_ns = int(
                last.get(
                    "mtime_ns",
                    0,
                )
                or 0
            )

            if size > 0:
                current = (
                    size,
                    mtime_ns,
                )
                if current == previous:
                    stable_hits += 1
                else:
                    stable_hits = 0
                    previous = current

                if stable_hits >= 2:
                    return last
            else:
                previous = None
                stable_hits = 0

            time.sleep(
                0.05
            )

        return last

    def _retroarch_session_log_position(
        self,
    ) -> int:
        try:
            if self.log_handle is None:
                return 0
            self.log_handle.flush()
            name = getattr(
                self.log_handle,
                "name",
                "",
            )
            if not name:
                return 0
            return int(
                Path(name).stat().st_size
            )
        except (
            OSError,
            ValueError,
        ):
            return 0

    def _retroarch_session_log_since(
        self,
        offset: int,
    ) -> list[str]:
        try:
            if self.log_handle is None:
                return []
            self.log_handle.flush()
            name = getattr(
                self.log_handle,
                "name",
                "",
            )
            if not name:
                return []

            path = Path(
                str(name)
            )
            with path.open(
                "rb"
            ) as handle:
                handle.seek(
                    max(
                        0,
                        int(offset),
                    )
                )
                text = handle.read(
                    256 * 1024
                ).decode(
                    "utf-8",
                    errors="replace",
                )

            interesting = (
                "[State]",
                "[Command]",
                "[Cheats]",
                "savestate",
                "serialize",
                "unserialize",
                "ERROR",
                "WARN",
            )
            lines = [
                line.strip()
                for line in text.splitlines()
                if any(
                    token.casefold()
                    in line.casefold()
                    for token in interesting
                )
            ]
            return lines[-160:]
        except (
            OSError,
            ValueError,
        ):
            return []

    def record_save_state_probe_event(
        self,
        event: str,
        **fields: Any,
    ) -> None:
        try:
            path = self._save_state_probe_path()
            path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )
            record: dict[str, Any] = {
                "probe": self.SAVE_STATE_PROBE_VERSION,
                "time_unix": time.time(),
                "event": event,
            }
            record.update(fields)
            with path.open(
                "a",
                encoding="utf-8",
                buffering=1,
            ) as handle:
                handle.write(
                    json.dumps(
                        record,
                        sort_keys=True,
                        default=str,
                    )
                    + "\n"
                )
        except Exception:
            # The diagnostic path must never destabilize game control.
            pass

    def _reset_save_state_probe(
        self,
        *,
        game: dict[str, Any],
        command: list[str],
        retroarch_config: Path,
        input_override: Path,
        session_log: Path,
        process: subprocess.Popen[Any],
    ) -> None:
        path = self._save_state_probe_path()
        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )
        path.write_text("", encoding="utf-8")
        self.record_save_state_probe_event(
            "launch",
            game_id=game.get("id"),
            title=game.get("title"),
            system=game.get("system"),
            pid=process.pid,
            command=command,
            base_config=str(retroarch_config),
            append_config=str(input_override),
            session_log=str(session_log),
            base_config_lines=self._save_state_probe_config_lines(
                retroarch_config
            ),
            append_config_lines=self._save_state_probe_config_lines(
                input_override
            ),
            state_files=self._save_state_probe_snapshot(),
        )


    def stop(self) -> dict[str, Any]:
        with self.lock:
            self._refresh_process()

            if self.process is None:
                self._end_ps1_look_session()
                payload = self.status()
                payload["action"] = "stop"
                payload["stopped"] = False
                payload["graceful"] = True
                payload["save_flush_confirmed"] = True
                return payload

            # B110: a party mini game on: it ends first (the emulator stopped, the board restored), then the board's stop
            if _party is not None and self._party_mg_stop_hook is not None:
                hook, self._party_mg_stop_hook = self._party_mg_stop_hook, None
                return hook()
            # B49: a PCSX2 session ends by SIGTERM (SIGKILL after 5 s)
            if self._launch_kind == "pcsx2":
                return self._pcsx2_stop()
            # B69: a Dolphin session ends by SIGTERM (SIGKILL after 5 s)
            if self._launch_kind == "dolphin":
                return self._dolphin_stop()
            # B108: the board ends by its quit action (F10), SIGTERM only after QUIT_WAIT_S with no exit
            if _party is not None and self._launch_kind == _party.LAUNCH_KIND:
                return self._party_stop()

            process = self.process
            active_cheat_session = (
                dict(self._active_cheat_session)
                if isinstance(self._active_cheat_session, dict)
                else None
            )
            cheat_runtime_cleanup = (
                active_cheat_session is not None
                and active_cheat_session.get("session_kind", "cheat") == "cheat"
            )
            save_flush_response = ""
            close_method = ""
            close_requested = False
            network_quit_fallback = False
            forced = False

            try:
                response = self._retroarch_network_request(
                    "SAVE_FILES",
                    expect_response=True,
                    timeout=0.75,
                    retries=3,
                )
                save_flush_response = (
                    response or ""
                ).strip()
            except EmulatorError as exc:
                save_flush_response = (
                    "ERROR: " + str(exc)
                )

            try:
                close_method = self._request_graceful_frontend_close(
                    process
                )
                close_requested = True
                self._record_retroarch_command(
                    "frontend_close_requested",
                    method=close_method,
                    pid=process.pid,
                    save_flush_response=save_flush_response,
                )
            except EmulatorError as exc:
                close_method = "ERROR: " + str(exc)
                self._record_retroarch_command(
                    "frontend_close_failed",
                    error=str(exc),
                    pid=process.pid,
                    save_flush_response=save_flush_response,
                )

            if close_requested:
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    pass

            if process.poll() is None:
                # RetroArch's simple network QUIT command is only a one-frame
                # virtual input pulse, so it is a fallback rather than the
                # primary shutdown path.
                for _ in range(3):
                    try:
                        self._retroarch_network_request(
                            "QUIT",
                            expect_response=False,
                            retries=1,
                        )
                        network_quit_fallback = True
                    except EmulatorError:
                        break
                    try:
                        process.wait(timeout=0.75)
                        break
                    except subprocess.TimeoutExpired:
                        continue

            if process.poll() is None:
                forced = True
                self._force_stop_process(
                    process
                )

            self._record_retroarch_command(
                "frontend_close_result",
                pid=process.pid,
                method=close_method,
                close_requested=close_requested,
                network_quit_fallback=network_quit_fallback,
                forced=forced,
                returncode=process.poll(),
                save_flush_response=save_flush_response,
            )
            self.record_save_state_probe_event(
                "lifecycle",
                action="stop",
                pid=process.pid,
                graceful=(not forced),
                close_method=close_method,
                network_quit_fallback=network_quit_fallback,
                save_flush_response=save_flush_response,
                state_files=self._save_state_probe_snapshot(),
            )

            self._close_quietly(
                process.stdin
            )
            self._close_quietly(
                self.log_handle
            )
            self.process = None
            self.log_handle = None
            self.active_game = None
            self.started_at = None
            self._paused = False
            self._network_cmd_port = None
            self._disc_session = None   # B71
            self._active_cheat_session = None
            self._players_session = None
            self._launch_kind = None
            self._ps2 = None
            self._gc = None
            self._n64_core = None

            if cheat_runtime_cleanup:
                cleanup_error = self._cleanup_cheat_runtime()
                if cleanup_error:
                    self.record_save_state_probe_event(
                        "a7_3_cheat_runtime_cleanup_error",
                        error=cleanup_error,
                    )

            # C5-M5B: the look's session file goes with the session, after
            # RetroArch has exited (it rewrites a rejected value on exit).
            ps1_look_end = self._end_ps1_look_session()

            payload = self.status()
            payload["action"] = "stop"
            payload["stopped"] = True
            if ps1_look_end is not None:
                payload["ps1_look_end"] = ps1_look_end
            payload["graceful"] = not forced
            payload["frontend_close_requested"] = close_requested
            payload["frontend_close_method"] = close_method
            payload["network_quit_fallback"] = network_quit_fallback
            payload["save_flush_requested"] = True
            payload["save_flush_confirmed"] = (
                save_flush_response.upper() == "OK"
            )
            payload["save_flush_response"] = save_flush_response
            payload["control"] = "retroarch_network_direct_slot"
            return payload
