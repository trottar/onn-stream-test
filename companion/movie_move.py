"""B394 (queue DF): a movie moves between devices like a game — Play on <name>, Move to <name>, Switch here.

Only with `PRIVYHUB_MOVIE_MOVE=1`, read only with `PRIVYHUB_CAST=1` (the games plugin imports this module only when both
are set; it uses the cast broker's devices — paired, their names, on their menu, "Let other devices start games here" —
and its game owner, read only). **Absent = today byte for byte**: nothing imported, no action, no key, no row.

- **The movie's own light call** (`movie-beat`, every [BEAT_S] while a movie plays, and at its start and its end): the
  device tells the hub which movie (the 12-hex hash of its media path, and the catalog source to start it elsewhere,
  held in memory only), its position, and whether it plays; the answer carries the "moved" notice back (the menu's
  poll is off while a video plays, so a movie needs its own). A device's play with no beat for [PLAY_FRESH_S] is gone.
- **Play on <name>** (`movie-move` kind=play, from a movie's page) and **Move to <name>** (kind=move, from the playing
  movie): a request to the other device, picked up by its menu's poll (`movie_pickup`: the source and the position to
  start at). The first device of a move stops at once with "Moved to <name>" (the answer says so) and its menu shows the
  bar. **Switch here** (`movie-switch`, from this device's menu "Playing on <name>"): this device starts at once at the
  holder's position (extrapolated from its last beat), and the holder is told "Moved to <name>" at its next beat.
- **The place:** [start_position]: the position at the press (a move or a Play on) or the last beat's moved on by the
  time since it (a switch), less [LEAD_MS]. B409 (queue DH): the second device begins one second before the place the
  first device last showed, never after it (in the movie's first second: from the start). The lead is taken here and
  only here (the app opens the place it is handed as it is): where the place is read and applied, see [start_position].
- **The second device's start** (`movie-started` with its first picture, or failed): the move is done and it holds the
  movie. Not picked up in [PICKUP_S], not started in [START_S], or failed: the first device is told at once
  (`move_failed`, "RESUME" at its position: nothing lost, no 45-s wait).
- **Refused at once, in words, before anything stops:** a device playing a game is not a target for a movie and says
  why; a device whose polls do not say `mm=1` (an older build) is refused; a device not on its menu or with its setting
  off, as for a game. A movie never takes a game's ownership (the broker's owner is read, never written) and a game never
  a movie's.
- **More than one movie** playing on the user's devices: `movies` in each menu poll's answer names each (by the name
  its user gave the device), each with its own SWITCH HERE.
- **B417 / B418 (queue DI), one design with a game's:** each line in `movies` carries the holder's `id`, and Switch
  here names it (`holder=<id>`), so a press on one movie's line pulls that movie and no other (an older build that
  sends no holder: the newest, as before). The games status carries `cast.playing`: every thing playing on the user's
  devices, a game's and each movie's, with its kind, its holder's class and name, one entry each (none overwrites
  another). A game's Switch here pressed with no game running, while a movie plays, is answered with what is playing
  and where ([no_game_words]) instead of the game's bare words.
- **B428 (queue DL), the give-back follows what the second device says, not a clock alone:** while it starts, the
  second device's beat names the request and its start word (`req`, `start` = opened | reading | buffering | picture |
  failed, `read` = bytes so far). A device that has said nothing is given back at [START_S], as before; one that has
  said it is starting is given back only when it goes quiet for [QUIET_S] (and never before [START_S]) or at the
  ceiling [CEILING_S]; `failed` gives back at once; `picture` closes it done, as `movie-started` does. Once a request
  is given back, the second device's late picture is answered `given_back` ("Given back to <the first device>") and
  it stops itself; once it is done, no give-back is ever sent. A device that sends no start word: today's rule and rows.
  The states:

  | the request            | the second device's last word   | the hub                                      |
  |------------------------|---------------------------------|----------------------------------------------|
  | pending (not picked)   | —                               | given back at [PICKUP_S] (`not_picked`)      |
  | picked / switch        | none                            | given back at [START_S] (`no_picture`)       |
  | picked / switch        | starting, beat < [QUIET_S] ago  | waits, up to [CEILING_S] (`ceiling`)         |
  | picked / switch        | starting, beat >= [QUIET_S] ago | given back once past [START_S] (`quiet`)     |
  | picked / switch        | failed                          | given back at once (`failed`)                |
  | picked / switch        | picture (beat or started call)  | done; never given back                       |
  | given back             | picture or any beat for it      | answered `given_back`: it stops itself       |
- **Rows** (`movie_move` in the recovery log): classes, the names the users gave the devices, the movie's 12-hex hash,
  positions and ms; never a source id, title, path or address.
"""
from __future__ import annotations

import secrets
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping
from urllib.parse import unquote

import cast as _cast

FLAG_ENV = "PRIVYHUB_MOVIE_MOVE"
MOVIE_V = 1
BEAT_S = 2.0            # the playing device's light call; the "moved" notice of a Switch here waits at most this long
PLAY_FRESH_S = 8.0      # a play with no beat this long is gone (four beats missed)
PICKUP_S = 2.5          # the target's menu polls once a second: not picked up in this long, the move is given back
START_S = 6.0           # its first picture inside this from the press (twice the 3.0-s budget), else given back
# B428 (queue DL): a second device that says it is starting is waited for while it keeps saying so
QUIET_S = 5.0           # two and a half beats with no word: gone quiet (one lost beat is not quiet)
CEILING_S = 16.0        # the slowest first picture on record is 7.85 s (the TV box, 12-08 18:15Z); the slowest the reads
                        # allow (the index's 8.3 MB at the slowest path seen, 13 Mbit/s: 5.1 s, plus the TV box's first
                        # parse 3.9 s, the head and the place 1.5 s, the app 0.5 s) about 11 s: twice the slowest seen
START_WORDS = frozenset({"opened", "reading", "buffering", "picture", "failed"})
GIVEN_BACK_TEXT = "Given back to {name}"
LEAD_MS = 1000          # B409: the second device starts this much before the first's place (was 500: 451 ms after)
NOTICE_S = 30.0
ACTIONS = frozenset({"movie-beat", "movie-targets", "movie-move", "movie-switch", "movie-started", "movie-remote"})
# B429 (queue DM): a movie's row menu on another device: Stop or Restart it where it plays (told on that device's next
# beat or poll, never moved). Only to a holder whose poll said `rm=1` (an older build would only show the words).
REMOTE_DO = ("stop", "restart")
REMOTE_WORDS = {"stop": "Stopped from {name}", "restart": "Restarted from {name}"}
REMOTE_ANSWER = {"stop": "Stopping it on {name}…", "restart": "Starting it again on {name}…"}
REMOTE_NEEDS_UPDATE_WORDS = "{name}'s PrivyHub needs updating before its movie can be stopped or restarted from here."

REASON_WORDS = {
    "not_open": "{name} — open PrivyHub on it",
    "setting_off": "{name} — Let other devices start games here is off",
    "needs_update": "{name} — its PrivyHub needs updating",
    "playing_game": "{name} — playing a game",
    "playing_movie": "{name} — playing a movie",
}
GAME_WORDS = "{name} is playing a game. A movie can't start there until the game ends."
NEEDS_UPDATE_WORDS = "{name}'s PrivyHub needs updating before a movie can be moved there."
HOLDER_NEEDS_UPDATE_WORDS = ("{name}'s PrivyHub needs updating before its movie can be switched here. "
                             "Stop it there, or use Move to on {name}.")
# B417 (queue DI): the game's words with "movie" for "game" (was: "… RESUME plays it here from where it was."); RESUME
# is still the notice's button, at the place
GIVE_BACK_WORDS = "{name} didn't start it. The movie is paused here."
# B417: a game's Switch here pressed while no game runs and a movie plays (the sitting's two presses): what is where
NO_GAME_MOVIE_WORDS = "There's no game running. {where}. To bring the movie here, press its line, Playing on {name}."
GONE_WORDS = "That movie isn't playing on {name} any more."


BODY_MAX = 4096         # B398: a movie call's form body (source, hash, place) is small


def query_with_body(raw_query: str, headers: Any, rfile: Any) -> str:
    """B398: a movie call's fields travel in a form body (`application/x-www-form-urlencoded`), never in the URL the
    access log keeps. The body's fields are joined in front of the URL's, so the body wins where both carry a key (the
    handlers read the first value); an older build's URL fields still read. No body: the query as it came."""
    raw_len = headers.get("Content-Length") if headers is not None else None
    if raw_len in (None, "", "0"):
        return raw_query
    try:
        length = int(raw_len)
    except ValueError:
        raise ValueError("Invalid Content-Length") from None
    if length < 0 or length > BODY_MAX:
        raise ValueError("Movie call body too large")
    body = rfile.read(length).decode("utf-8")
    if not body:
        return raw_query
    return body + ("&" + raw_query if raw_query else "")


def movie_hash(movie: str) -> str:
    """B400: a row's movie is its 12-hex hash, or "unknown" (never a name, path or source id)."""
    m = (movie or "").strip().lower()
    return m if len(m) == 12 and all(c in "0123456789abcdef" for c in m) else "unknown"


def start_row_line(line: str, hash_of: Callable[[str], str] | None) -> str:
    """B414 (queue DH): the ordinary `POST /sources/<id>/start` access row names the action and the movie's 12-hex hash
    only (the hash B400's range rows carry), never the source id (it carries the file's name). Anything that is not a
    movie file's start (the hash unknown, another path): the line as it came."""
    if not isinstance(line, str) or hash_of is None:
        return line
    parts = line.split(" ")
    if len(parts) < 2:
        return line
    path = parts[1].split("?", 1)[0]
    if not (path.startswith("/sources/") and path.endswith("/start")):
        return line
    sid = unquote(path[len("/sources/"):-len("/start")].strip("/"))
    if not sid:
        return line
    try:
        h = movie_hash(hash_of(sid))
    except Exception:
        h = "unknown"
    if h == "unknown":
        return line
    return " ".join([parts[0], f"/sources/{h}/start", *parts[2:]])


def enabled(environ: Mapping[str, str]) -> bool:
    return (environ.get(FLAG_ENV) or "").strip() == "1"


def start_position(pos_ms: int, beat_age_s: float, playing: bool, lead_ms: int = LEAD_MS) -> int:
    """Where the second device starts: the first's place (moved on by the time since its last beat while it plays),
    less the lead; never below 0 (a place in the movie's first second starts it from the start).

    B409, the one place the lead is taken. The place is READ: for Move to and Play on, the app's `pos` in the move call
    (its player's position at the press; Play on from a movie's page sends 0); for Switch here, the holder's last beat
    (its player's position then) moved on by the beat's age while it plays. It is APPLIED by the second device, which
    opens the movie at the `pos_ms` it is handed (the pickup, or the Switch here answer) with no lead of its own. The
    first device goes on playing until it is told (a move: the answer, about 30 ms; a switch: its next beat, at most
    [BEAT_S]), so the start is at least [LEAD_MS] before the last place it showed."""
    moved_on = int(beat_age_s * 1000) if playing and beat_age_s > 0 else 0
    return max(0, int(pos_ms) + moved_on - int(lead_ms))


@dataclass
class _Play:
    name: str
    cls: str
    src: str             # the catalog source (memory only: to start the same movie elsewhere)
    movie: str           # the 12-hex hash (the rows' name for it)
    pos_ms: int
    at: float
    playing: bool


@dataclass
class _Req:
    id: str
    kind: str            # play | move | switch
    from_id: str
    from_name: str
    from_cls: str
    to_id: str
    to_name: str
    to_cls: str
    src: str
    movie: str
    pos_ms: int
    created: float
    state: str = "pending"
    picked_at: float | None = None
    closed_at: float | None = None
    told_first: bool = False
    stages: dict[str, int] = field(default_factory=dict)
    # B428: the second device's start words (none: today's rule)
    start_at: float | None = None
    start_word: str = ""
    start_read: int = -1
    start_beats: int = 0


class MovieMoves:
    def __init__(self, broker: Any, log: Callable[..., None], clock: Callable[[], float] | None = None) -> None:
        self.b = broker
        self._log = log
        self._clock = clock or getattr(broker, "_clock", time.monotonic)
        self._lock = threading.RLock()
        self.capable: set[str] = set()          # devices whose polls said mm=1
        self.remote_capable: set[str] = set()   # B429: devices whose polls said rm=1 (they act on a row's Stop / Restart)
        self.plays: dict[str, _Play] = {}
        self.reqs: dict[str, _Req] = {}
        self.notices: dict[str, dict[str, Any]] = {}
        self._told_ids: set[str] = set()       # B438: the remote calls whose "told" row is written
        # B400: the hub's own name for a source's movie (the range rows' 12-hex hash of its catalog path), set by the
        # service; a device that sent no hash (a long-press Play on, an older build) is named by it all the same
        self.hash_of: Callable[[str], str] | None = None
        # B402: a movie file's place on the hub's media server (type, port, path), set by the service; handed to the
        # device that starts it (a pickup, a Switch here) so it opens the file at once instead of waiting on
        # `/sources/<id>/start` first. Answers only, never a row.
        self.playback_of: Callable[[str], dict[str, Any] | None] | None = None

    # ---- helpers ------------------------------------------------------------------------------------------------

    def _row(self, step: str, req: _Req | None = None, **fields: Any) -> None:
        row: dict[str, Any] = {"step": step}
        if req is not None:
            row.update(kind=req.kind, request=req.id, movie=req.movie, from_class=req.from_cls,
                       from_name=req.from_name, to_class=req.to_cls, to_name=req.to_name, state=req.state)
        row.update(fields)
        try:
            self._log("movie_move", **row)
        except Exception:
            pass

    def _hash(self, movie: str, src: str) -> str:
        h = movie_hash(movie)
        if h == "unknown" and src and self.hash_of is not None:
            try:
                h = movie_hash(self.hash_of(src))
            except Exception:
                h = "unknown"
        return h

    def _playback(self, src: str) -> dict[str, Any] | None:
        if not src or self.playback_of is None:
            return None
        try:
            pb = self.playback_of(src)
        except Exception:
            return None
        if not isinstance(pb, dict) or pb.get("type") != "vod" or not pb.get("path"):
            return None
        try:
            port = int(pb.get("port") or 0)
        except (TypeError, ValueError):
            return None
        return {"type": "vod", "port": port, "path": str(pb["path"])} if port > 0 else None

    def _seen(self, cid: str) -> Any:
        return self.b._seen.get(cid)

    def _name(self, cid: str) -> str:
        s = self._seen(cid)
        return (s.name if s is not None else "") or "another device"

    def _cls(self, cid: str) -> str:
        s = self._seen(cid)
        return s.cls if s is not None else "unknown"

    def _fresh_plays(self) -> dict[str, _Play]:
        now = self._clock()
        for cid in [c for c, p in self.plays.items() if now - p.at > PLAY_FRESH_S]:
            self.plays.pop(cid, None)
        return self.plays

    def _expire(self) -> None:
        now = self._clock()
        self._fresh_plays()
        for req in list(self.reqs.values()):
            if req.closed_at is not None:
                if now - req.closed_at > NOTICE_S:
                    del self.reqs[req.id]
                continue
            if req.kind != "switch" and req.state == "pending" and now - req.created > PICKUP_S:
                self._give_back(req, "not_picked")
            elif now - req.created > START_S:
                if req.start_at is None:
                    self._give_back(req, "no_picture")
                elif now - req.created > CEILING_S:
                    self._give_back(req, "ceiling")      # B428
                elif now - req.start_at > QUIET_S:
                    self._give_back(req, "quiet")        # B428

    def _give_back(self, req: _Req, why: str) -> None:
        req.state = "failed"
        req.closed_at = self._clock()
        words = GIVE_BACK_WORDS.format(name=req.to_name or "The other device")
        if req.kind == "switch" and (self.notices.get(req.from_id) or {}).get("kind") == "moved":
            self.notices.pop(req.from_id, None)   # the holder was never told: it plays on, nothing to give back
        elif req.kind in ("move", "switch"):
            self.notices[req.from_id] = {"kind": "move_failed", "text": words, "request": req.id, "resume": True,
                                         "src": req.src, "movie": req.movie, "pos_ms": req.pos_ms,
                                         "at": self._clock()}
        elif req.kind == "play":
            self.notices[req.from_id] = {"kind": "play_failed", "text": words.split(" The movie")[0],
                                         "request": req.id, "at": self._clock()}
        extra: dict[str, Any] = {}
        if req.start_at is not None:                   # B428 (a device with no start words: today's row)
            extra = {"start_word": req.start_word, "start_read": req.start_read, "start_beats": req.start_beats,
                     "quiet_ms": int((self._clock() - req.start_at) * 1000)}
        self._row("movie_given_back", req, why=why, ms=int((self._clock() - req.created) * 1000), **extra)

    def _reason(self, cid: str) -> str | None:
        now = self._clock()
        seen = self._seen(cid)
        if self.b.owner is not None and self.b.owner.client_id == cid:
            return "playing_game"
        if cid in self._fresh_plays():
            return "playing_movie"
        if seen is None or not (seen.menu and now - seen.at <= _cast.MENU_FRESH_S):
            return "not_open"
        if not seen.takes:
            return "setting_off"
        if cid not in self.capable:
            return "needs_update"
        return None

    def _open_to(self, cid: str) -> _Req | None:
        return next((r for r in self.reqs.values() if r.to_id == cid and r.closed_at is None), None)

    def _open_from(self, cid: str) -> _Req | None:
        return next((r for r in self.reqs.values() if r.from_id == cid and r.closed_at is None), None)

    # ---- the status and the menu's poll ---------------------------------------------------------------------------

    @staticmethod
    def status_field() -> dict[str, Any]:
        return {"v": MOVIE_V, "beat_s": BEAT_S}

    def note_poll(self, caller: Any, query: Mapping[str, list[str]]) -> None:
        if not caller.paired:
            return
        mm = ((query.get("mm") or [""])[0] or "").strip()
        rm = ((query.get("rm") or [""])[0] or "").strip()
        with self._lock:
            if mm == "1":
                self.capable.add(caller.client_id)
            else:
                self.capable.discard(caller.client_id)
            if mm == "1" and rm == "1":               # B429
                self.remote_capable.add(caller.client_id)
            else:
                self.remote_capable.discard(caller.client_id)

    def poll_extra(self, caller: Any, reply: dict[str, Any]) -> dict[str, Any]:
        """The menu's poll answer gains `movies` (each other device's movie: its name and SWITCH HERE), the pickup of a
        movie sent here, and a notice of a movie that went back. Only for a device whose poll said mm=1."""
        if not isinstance(reply, dict) or not caller.paired or caller.client_id not in self.capable:
            return reply
        with self._lock:
            self._expire()
            cid = caller.client_id
            movies = []
            for pid, p in sorted(self._fresh_plays().items(), key=lambda kv: kv[1].name.lower()):
                if pid == cid:
                    continue
                movies.append({"id": pid, "name": p.name or "another device", "class": p.cls, "movie": p.movie,
                               "playing": p.playing, "switch_here": pid in self.capable,
                               "text": f"Playing on {p.name or 'another device'}"})
            if movies:
                reply["movies"] = movies
            req = self._open_to(cid)
            if req is not None and req.kind != "switch":
                if req.state == "pending":
                    req.state = "picked"
                    req.picked_at = self._clock()
                    req.stages["picked_ms"] = round((req.picked_at - req.created) * 1000)
                    self._row("movie_picked", req, ms=req.stages["picked_ms"])
                reply["movie_pickup"] = {"request": req.id, "kind": req.kind, "src": req.src, "movie": req.movie,
                                         "pos_ms": req.pos_ms, "from_name": req.from_name,
                                         "text": (f"Moved from {req.from_name}" if req.kind == "move"
                                                  else f"Sent from {req.from_name}")}
                pb = self._playback(req.src)          # B402 (absent: no key)
                if pb is not None:
                    reply["movie_pickup"]["playback"] = pb
            note = self.notices.get(cid)
            if note is not None and self._clock() - note["at"] <= NOTICE_S:
                reply["movie_notice"] = {k: v for k, v in note.items() if k != "at"}
                if note.get("kind") == "remote":
                    self._remote_told(note, cid, "poll")   # B438: told on the poll is told too (the row, once)
        return reply

    def playing_field(self, caller_id: str) -> list[dict[str, Any]]:
        """B418: every thing playing on the user's devices, one entry each: the game (the broker's owner, read only)
        and each movie, with its kind, its holder's class and name, and whether it is the caller's own."""
        with self._lock:
            out: list[dict[str, Any]] = []
            owner = getattr(self.b, "owner", None)
            if owner is not None:
                out.append({"kind": "game", "id": owner.client_id, "class": owner.cls or self._cls(owner.client_id),
                            "name": owner.name or "another device", "here": owner.client_id == caller_id})
            for pid, p in sorted(self._fresh_plays().items(), key=lambda kv: kv[1].name.lower()):
                out.append({"kind": "movie", "id": pid, "class": p.cls, "name": p.name or "another device",
                            "here": pid == caller_id, "playing": p.playing})
            return out

    def no_game_words(self, caller_id: str) -> str | None:
        """B417: the words for a game's Switch here with no game running while a movie plays (None: no movie plays
        anywhere, the game's own words stand)."""
        with self._lock:
            plays = self._fresh_plays()
            here = plays.get(caller_id)
            others = sorted((p for k, p in plays.items() if k != caller_id), key=lambda p: p.name.lower())
            if here is None and not others:
                return None
            if others:
                name = others[0].name or "another device"
                where = f"A movie is playing on {name}" + (" and here" if here is not None else "")
                return NO_GAME_MOVIE_WORDS.format(where=where, name=name)
            return "There's no game running. The movie is playing here; STOP stops it."

    # ---- the actions ----------------------------------------------------------------------------------------------

    def handle(self, caller: Any, action: str, query: Mapping[str, list[str]]) -> dict[str, Any]:
        q = lambda k: ((query.get(k) or [""])[0] or "").strip()   # noqa: E731
        if not caller.paired:
            return {"ok": False, "plugin": "games", "refused": "unpaired", "text": "Pair this device with the hub first."}
        with self._lock:
            self._expire()
            if action == "movie-beat":
                return self.beat(caller, q("src"), q("movie"), q("pos"), q("state"), q("req"), q("start"), q("read"))
            if action == "movie-targets":
                return self.targets(caller)
            if action == "movie-move":
                return self.move(caller, q("target"), q("kind") or "move", q("src"), q("movie"), q("pos"))
            if action == "movie-switch":
                return self.switch(caller, q("holder"))
            if action == "movie-started":
                return self.started(caller, q("request"), q("answer") or "started", q("gb") == "1")
            if action == "movie-remote":
                return self.remote(caller, q("holder"), q("do"))
        raise ValueError(f"Unknown movie action: {action}")

    def _given_back_answer(self, req: _Req, out: dict[str, Any], via: str) -> dict[str, Any]:
        """B428: the second device's word for a request already given back: it stops itself, in these words."""
        text = GIVEN_BACK_TEXT.format(name=req.from_name or "the other device")
        out["notice"] = {"kind": "given_back", "text": text, "request": req.id}
        out.update(given_back=True, text=text)
        self.plays.pop(req.to_id, None)
        self._row("movie_late_stopped", req, via=via, after_ms=int((self._clock() - (req.closed_at or 0.0)) * 1000))
        return out

    def _start_word(self, cid: str, request: str, word: str, read: str, out: dict[str, Any]) -> dict[str, Any] | None:
        """B428: a start word on the second device's beat. Returns the answer when the beat is answered by it."""
        req = self.reqs.get(request)
        if req is None or req.to_id != cid or word not in START_WORDS:
            return None
        if req.closed_at is not None:
            return self._given_back_answer(req, out, "beat") if req.state == "failed" else None
        if word == "failed":
            self._give_back(req, "failed")
            return None
        if word == "picture":
            self._done(req, "beat")
            return None
        req.start_at = self._clock()
        req.start_word = word
        req.start_beats += 1
        try:
            req.start_read = max(-1, int(read))
        except ValueError:
            pass
        return None

    def beat(self, caller: Any, src: str, movie: str, pos: str, state: str, request: str = "", start: str = "",
             read: str = "") -> dict[str, Any]:
        cid = caller.client_id
        out: dict[str, Any] = {"ok": True, "plugin": "games", "movie": {"v": MOVIE_V, "beat_s": BEAT_S}}
        if request and start:                         # B428 (no start word: today's beat)
            said = self._start_word(cid, request, start, read, out)
            if said is not None:
                return said
        # a "moved" notice for this device (a Switch here pulled its movie away): said once, the play dropped
        note = self.notices.get(cid)
        if note is not None and note.get("kind") == "moved" and self._clock() - note["at"] <= NOTICE_S:
            out["notice"] = {k: v for k, v in note.items() if k != "at"}
            self.notices.pop(cid, None)
            self.plays.pop(cid, None)
            return out
        # B429: a row's Stop or Restart from another device: said once; a Stop drops the play at once
        if note is not None and note.get("kind") == "remote" and self._clock() - note["at"] <= NOTICE_S:
            out["notice"] = {k: v for k, v in note.items() if k != "at"}
            self.notices.pop(cid, None)
            self._remote_told(note, cid, "beat")
            if note.get("do") == "stop":
                self.plays.pop(cid, None)
                return out
        if state == "ended" or not src:
            self.plays.pop(cid, None)
            return out
        try:
            pos_ms = max(0, int(pos))
        except ValueError:
            pos_ms = 0
        self.plays[cid] = _Play(self._name(cid) if caller.name == "" else caller.name, self._cls(cid), src[:200],
                                self._hash(movie, src), pos_ms, self._clock(), state != "paused")
        return out

    def targets(self, caller: Any) -> dict[str, Any]:
        can: list[dict[str, Any]] = []
        cannot: list[dict[str, Any]] = []
        for cid, seen in self.b._seen.items():
            if cid == caller.client_id:
                continue
            name = seen.name or "a paired device"
            reason = self._reason(cid)
            if reason is None:
                can.append({"id": cid, "name": name, "class": seen.cls})
            else:
                cannot.append({"id": cid, "name": name, "class": seen.cls, "reason": reason,
                               "text": REASON_WORDS[reason].format(name=name)})
        can.sort(key=lambda d: d["name"].lower())
        cannot.sort(key=lambda d: d["name"].lower())
        return {"ok": True, "plugin": "games", "targets": can, "unable": cannot, "movie": MOVIE_V}

    def _refuse(self, reason: str, text: str, **fields: Any) -> dict[str, Any]:
        self._row("movie_refused", None, reason=reason, **fields)
        return {"ok": False, "plugin": "games", "refused": reason, "text": text}

    def move(self, caller: Any, target: str, kind: str, src: str, movie: str, pos: str) -> dict[str, Any]:
        t0 = self._clock()
        cid = caller.client_id
        kind = "play" if kind == "play" else "move"
        base = {"from_class": self._cls(cid), "from_name": caller.name, "to_class": self._cls(target),
                "to_name": self._name(target), "kind": kind}
        if not target or target == cid or self._seen(target) is None:
            return self._refuse("no_target", "That device isn't available.", **base)
        if not src:
            return self._refuse("no_movie", "There's no movie to send.", **base)
        reason = self._reason(target)
        name = self._name(target)
        if reason == "playing_game":
            return self._refuse(reason, GAME_WORDS.format(name=name), **base)
        if reason == "needs_update":
            return self._refuse(reason, NEEDS_UPDATE_WORDS.format(name=name), **base)
        if reason is not None:
            return self._refuse(reason, REASON_WORDS[reason].format(name=name), **base)
        if self._open_to(target) is not None or self._open_from(cid) is not None:
            return self._refuse("busy", "A movie is already on its way. Try again in a moment.", **base)
        try:
            pos_ms = max(0, int(pos or 0))
        except ValueError:
            pos_ms = 0
        req = _Req(secrets.token_hex(6), kind, cid, caller.name, self._cls(cid), target, name, self._cls(target),
                   src[:200], self._hash(movie, src),
                   start_position(pos_ms, 0.0, False), t0)          # B409: Move to and Play on alike
        self.reqs[req.id] = req
        if kind == "move":
            self.plays.pop(cid, None)         # the first device stops now ("Moved to <name>"); its place kept here
            req.told_first = True
        self._row("movie_started", req, pos_ms=req.pos_ms, told_ms=int((self._clock() - t0) * 1000))
        text = f"Moved to {name}" if kind == "move" else f"Starting on {name}…"
        return {"ok": True, "plugin": "games", "movie_move": req.id, "kind": kind, "state": req.state,
                "text": text, "stop_here": kind == "move", "pos_ms": pos_ms, "bound_s": START_S}

    def switch(self, caller: Any, holder: str = "") -> dict[str, Any]:
        """Switch here: the named holder's movie (B417: the line pressed), else the newest other device's, comes to
        the caller now."""
        t0 = self._clock()
        cid = caller.client_id
        plays = {k: v for k, v in self._fresh_plays().items() if k != cid}
        if holder and holder != cid and holder not in plays:   # B417: the line's movie ended meanwhile
            return self._refuse("gone", GONE_WORDS.format(name=self._name(holder)), to_name=caller.name)
        if holder and holder in plays:
            plays = {holder: plays[holder]}
        if not plays:
            return self._refuse("no_movie", "There's no movie playing on another device.", to_name=caller.name)
        if self.b.owner is not None and self.b.owner.client_id == cid:
            return self._refuse("playing_game", "This device is playing a game. End it first.", to_name=caller.name)
        if self._open_to(cid) is not None:
            return self._refuse("busy", "A movie is already on its way here.", to_name=caller.name)
        holder_id, p = max(plays.items(), key=lambda kv: kv[1].at)
        if holder_id not in self.capable:
            return self._refuse("holder_needs_update", HOLDER_NEEDS_UPDATE_WORDS.format(name=p.name),
                                from_name=p.name, to_name=caller.name)
        pos = start_position(p.pos_ms, self._clock() - p.at, p.playing)
        req = _Req(secrets.token_hex(6), "switch", holder_id, p.name, p.cls, cid, caller.name, self._cls(cid),
                   p.src, p.movie, pos, t0, state="picked", picked_at=t0)
        self.reqs[req.id] = req
        self.notices[holder_id] = {"kind": "moved", "text": f"Moved to {caller.name or 'another device'}",
                                   "request": req.id, "at": self._clock()}
        self._row("movie_started", req, pos_ms=pos, beat_age_ms=int((self._clock() - p.at) * 1000))
        out = {"ok": True, "plugin": "games", "movie_move": req.id, "kind": "switch", "src": p.src,
               "movie": p.movie, "pos_ms": pos, "from_name": p.name, "text": f"Switching here from {p.name}…",
               "bound_s": START_S}
        pb = self._playback(p.src)                    # B402 (absent: no key)
        if pb is not None:
            out["playback"] = pb
        return out

    def _remote_told(self, note: dict[str, Any], cid: str, via: str) -> None:
        """B438 (queue DP): a row's Stop or Restart said to the device that plays it writes its "told" row once, on
        whichever channel said it first (its poll or its beat). Before, only the beat wrote it: on 12-08 the first of
        two Restarts was said on the TV box's poll and replaced by the second before its beat, so it had no row."""
        rid = str(note.get("request") or "")
        if rid in self._told_ids:
            return
        if len(self._told_ids) > 256:
            self._told_ids.clear()
        self._told_ids.add(rid)
        self._row("movie_remote_told", None, do=note.get("do"), via=via, to_class=self._cls(cid),
                  after_ms=int((self._clock() - note["at"]) * 1000))

    def remote(self, caller: Any, holder: str, do: str) -> dict[str, Any]:
        """B429: a movie's row menu on another device: Stop or Restart that movie where it plays. Nothing moves; the
        holder is told on its next beat (or poll) and does it there, as its own STOP and RESTART do."""
        cid = caller.client_id
        if do not in REMOTE_DO:
            return self._refuse("bad_call", "A movie's menu can only stop or restart it.", to_name=caller.name)
        plays = {k: v for k, v in self._fresh_plays().items() if k != cid}
        if not holder or holder not in plays:
            return self._refuse("gone", GONE_WORDS.format(name=self._name(holder) if holder else "that device"),
                                to_name=caller.name)
        p = plays[holder]
        if holder not in self.remote_capable:
            return self._refuse("holder_needs_update", REMOTE_NEEDS_UPDATE_WORDS.format(name=p.name),
                                from_name=p.name, to_name=caller.name)
        if self._open_from(holder) is not None or (self.notices.get(holder) or {}).get("kind") == "moved":
            return self._refuse("moving", "That movie is moving to another device right now.", to_name=caller.name)
        rid = secrets.token_hex(6)
        self.notices[holder] = {"kind": "remote", "do": do, "text": REMOTE_WORDS[do].format(
            name=caller.name or "another device"), "request": rid, "at": self._clock()}
        self._row("movie_remote", None, do=do, request=rid, from_class=self._cls(cid), from_name=caller.name,
                  to_class=p.cls, to_name=p.name)
        return {"ok": True, "plugin": "games", "remote": do, "request": rid, "within_s": BEAT_S,
                "text": REMOTE_ANSWER[do].format(name=p.name)}

    def started(self, caller: Any, request: str, answer: str, stops_itself: bool = False) -> dict[str, Any]:
        req = self.reqs.get(request)
        if req is None or req.to_id != caller.client_id:
            return {"ok": False, "plugin": "games", "refused": "unknown_request"}
        if req.closed_at is not None:
            if req.state == "failed" and answer == "started" and (stops_itself or req.start_at is not None):
                # B428: its picture came after the give-back: it stops itself (a device that says neither `gb=1` nor
                # a start word, an older build, is answered as before)
                return self._given_back_answer(req, {"ok": True, "plugin": "games", "state": req.state}, "started")
            return {"ok": True, "plugin": "games", "state": req.state}
        if answer != "started":
            self._give_back(req, "failed")
            return {"ok": True, "plugin": "games", "state": req.state}
        self._done(req, "started")
        return {"ok": True, "plugin": "games", "state": "done"}

    def _done(self, req: _Req, via: str) -> None:
        req.state = "done"
        req.closed_at = self._clock()
        req.stages["picture_ms"] = round((req.closed_at - req.created) * 1000)
        extra: dict[str, Any] = {}
        if req.start_at is not None or via != "started":   # B428 (no start word: today's row)
            extra = {"via": via, "start_beats": req.start_beats}
        self._row("movie_done", req, **req.stages, **extra)
