"""B410 (queue DH): a source's start never waits on the outside.

Only with `PRIVYHUB_START_LOCAL=1` (the service reads the line once, where the start acts). **Absent = today byte for
byte**: this module is never imported, the overlay reader is not wrapped, the start route calls the start as before.

**What a movie's start asked of the outside.** `POST /sources/<id>/start` answers with the hub's status, and builds it
twice (the old source's stop returns one, the answer carries one). With the overlay line on
(`PRIVYHUB_OVERLAY_PROVIDER`), the status's `overlay` object is read from the overlay's own command line whenever its
10-s cache is old: its status (local) and then its network check, which asks the outside (it looks up the relay
servers by name and probes them). With the outside gone, the name lookups time out (5 s) and the start waits for them:
the proof's 5,033 and 5,037 ms against 282 ms. Nothing else in a movie file's start asks the outside (the file's
place, its size, the media server's process are all local). A game's start does not build the status in its request.

**Under the line**, while a start runs on its request's thread, the overlay object is the last one read (none read yet:
`{"reason": "not_read_yet"}`), and one fresh read runs on its own thread after, so the next status is fresh. Every
other caller (`/status`, the telemetry) reads as today.
"""
from __future__ import annotations

import threading
from typing import Any, Callable, Mapping

FLAG_ENV = "PRIVYHUB_START_LOCAL"
NOT_READ_YET = {"reason": "not_read_yet"}


def enabled(environ: Mapping[str, str]) -> bool:
    return (environ.get(FLAG_ENV) or "").strip() == "1"


def _daemon(fn: Callable[[], None]) -> None:
    threading.Thread(target=fn, name="PrivyHub-StartLocal", daemon=True).start()


class StartLocal:
    def __init__(self, spawn: Callable[[Callable[[], None]], None] | None = None) -> None:
        self._tl = threading.local()
        self._lock = threading.Lock()
        self._last: dict[str, Any] | None = None
        self._reading = False
        self._spawn = spawn or _daemon
        self.read_after = 0          # reads put after a start (the tests read it)

    def in_start(self) -> bool:
        return getattr(self._tl, "depth", 0) > 0

    def run(self, fn: Callable[..., Any], *args: Any, **kw: Any) -> Any:
        """The start itself, marked as a start on this thread for its length."""
        self._tl.depth = getattr(self._tl, "depth", 0) + 1
        try:
            return fn(*args, **kw)
        finally:
            self._tl.depth -= 1

    def wrap(self, reporter: Any) -> None:
        """The overlay reporter's `status_field`, on this instance only: inside a start, the last one read."""
        if getattr(reporter, "_start_local", None) is self:
            return
        read = reporter.status_field

        def status_field() -> dict[str, Any]:
            if self.in_start():
                return self._last_and_read_after(read)
            value = read()
            with self._lock:
                self._last = value
            return value

        reporter.status_field = status_field
        reporter._start_local = self

    def _last_and_read_after(self, read: Callable[[], dict[str, Any]]) -> dict[str, Any]:
        with self._lock:
            last = self._last
            go = not self._reading
            if go:
                self._reading = True
                self.read_after += 1
        if go:
            def after() -> None:
                try:
                    value = read()
                    with self._lock:
                        self._last = value
                except Exception:
                    pass
                finally:
                    with self._lock:
                        self._reading = False
            try:
                self._spawn(after)
            except Exception:
                with self._lock:
                    self._reading = False
        return dict(last) if last is not None else dict(NOT_READ_YET)
