"""B425 (queue DK): a device still called by the app's default name is shown to a person by its class word — "TV",
"Tablet", "Phone" (two of a word: "TV", "TV 2", by the order they were paired) — behind `PRIVYHUB_CLASS_NAMES=1`
(built off). **Absent = today's hub byte for byte**: the games plugin constructs nothing here and rewrites nothing.

What is rewritten: only the hub's answers to the app (the targets lists, the owner's and the moving names, the notices'
and refusals' words). The hub's rows and logs keep the stored names, as now.

Where a person can name a device today: only in the app's pairing box ("Name for this device", pre-filled with the
app's default), at pairing. A name typed there is shown as given; the default is shown as its class word.

The class word: from the app's `form` on its poll (phone | tablet | tv; a build without it sends none), else from the
poll's class: tv → "TV", handheld → "Phone or tablet".
"""

from __future__ import annotations

import json
import os
import threading
from pathlib import Path
from typing import Any, Callable, Mapping

FLAG_ENV = "PRIVYHUB_CLASS_NAMES"
APP_DEFAULT = "privyhub client"          # the app's pairing box's pre-filled name (MainActivity), compared folded
WORDS = {"tv": "TV", "tablet": "Tablet", "phone": "Phone"}
HANDHELD_WORD = "Phone or tablet"
NAME_KEYS = ("name", "owner_name", "to_name", "from_name", "to", "from")


def enabled(environ: Mapping[str, str] | None = None) -> bool:
    env = os.environ if environ is None else environ
    return (env.get(FLAG_ENV) or "").strip() == "1"


def is_default(name: str | None) -> bool:
    return " ".join(str(name or "").split()).casefold() in ("", APP_DEFAULT)


def pair_order_from(path: Path) -> Callable[[], list[str]]:
    """The device ids in the order they were paired (the store's list is appended at each pairing). Ids only."""
    def read() -> list[str]:
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
            return [str(d.get("device_id")) for d in doc.get("devices", []) if isinstance(d, dict)]
        except Exception:
            return []
    return read


class Names:
    def __init__(self, pair_order: Callable[[], list[str]] | None = None) -> None:
        self._lock = threading.Lock()
        self.forms: dict[str, str] = {}
        self._first_seen: list[str] = []
        self._pair_order = pair_order or (lambda: [])

    def note_poll(self, client_id: str, form: str, cls: str) -> None:
        if not client_id:
            return
        with self._lock:
            f = (form or "").strip().lower()
            if f in WORDS:
                self.forms[client_id] = f
            elif (cls or "") == "tv":
                self.forms.setdefault(client_id, "tv")
            if client_id not in self._first_seen:
                self._first_seen.append(client_id)

    def word(self, client_id: str, cls: str) -> str:
        f = self.forms.get(client_id)
        if f is None and cls == "tv":
            f = "tv"
        return WORDS.get(f or "", HANDHELD_WORD)

    def shown(self, client_id: str, stored: str, cls: str, seen: Mapping[str, Any]) -> str:
        """A given name as given; the default as its class word, numbered within its word by pairing order."""
        if not is_default(stored):
            return stored
        word = self.word(client_id, cls)
        same = [cid for cid, s in seen.items()
                if is_default(getattr(s, "name", "")) and self.word(cid, getattr(s, "cls", "")) == word]
        if client_id not in same:
            same.append(client_id)
        if len(same) < 2:
            return word
        order = self._pair_order()
        with self._lock:
            first = list(self._first_seen)
        rank = {cid: i for i, cid in enumerate(order)}
        later = {cid: len(order) + i for i, cid in enumerate(first)}
        same.sort(key=lambda cid: (rank.get(cid, later.get(cid, 10 ** 6)), cid))
        n = same.index(client_id) + 1
        return word if n == 1 else f"{word} {n}"

    # ---- the answer's words -----------------------------------------------------------------------------------------

    def rewrite(self, answer: Any, broker: Any, caller_id: str) -> Any:
        """The answer with each default name shown as its word. A list entry with an id: by its id. A name or a text
        naming the default: the one defaulted device it can be (not the caller), else the answer's own request's other
        party, else the owner; when none can be told apart the words are left as they are."""
        with broker._lock:
            seen = dict(broker._seen)
            owner = getattr(broker, "owner", None)
            requests = dict(getattr(broker, "_requests", {}))
        defaulted = [cid for cid, s in seen.items() if is_default(getattr(s, "name", ""))]
        if not defaulted:
            return answer

        def by_id(cid: str) -> str | None:
            s = seen.get(cid)
            return self.shown(cid, getattr(s, "name", ""), getattr(s, "cls", ""), seen) if s is not None else None

        def context(d: Mapping[str, Any]) -> str | None:
            others = [cid for cid in defaulted if cid != caller_id]
            if len(others) == 1:
                return others[0]
            rid = d.get("request") or d.get("move") or d.get("switch")
            req = requests.get(str(rid)) if rid else None
            if req is not None:
                for cid in (req.to_id, req.from_id):
                    if cid != caller_id and cid in defaulted:
                        return cid
            if owner is not None and owner.client_id != caller_id and owner.client_id in defaulted:
                return owner.client_id
            return None

        def fix_text(text: str, d: Mapping[str, Any], ctx: list[str | None]) -> str:
            low = text.casefold()
            i = low.find(APP_DEFAULT)
            if i < 0:
                return text
            if ctx[0] is None:
                ctx[0] = context(d) or ""
            if not ctx[0]:
                return text
            word = by_id(ctx[0]) or text
            out, start = [], 0
            while i >= 0:
                out.append(text[start:i])
                out.append(word)
                start = i + len(APP_DEFAULT)
                i = low.find(APP_DEFAULT, start)
            out.append(text[start:])
            return "".join(out)

        def walk(x: Any, parent: Mapping[str, Any] | None) -> Any:
            if isinstance(x, dict):
                d = dict(x)
                ctx: list[str | None] = [None]
                cid = d.get("id") if isinstance(d.get("id"), str) else None
                for k, v in list(d.items()):
                    if isinstance(v, (dict, list)):
                        d[k] = walk(v, d)
                    elif isinstance(v, str) and k == "name" and cid is not None and cid in seen:
                        d[k] = by_id(cid) or v
                    elif isinstance(v, str) and (k in NAME_KEYS or k in ("text", "words", "message")):
                        if k in NAME_KEYS and is_default(v) and v:
                            fixed = fix_text(APP_DEFAULT, d, ctx)
                            d[k] = v if fixed == APP_DEFAULT else fixed
                        else:
                            d[k] = fix_text(v, d, ctx)
                return d
            if isinstance(x, list):
                return [walk(v, parent) for v in x]
            return x

        return walk(answer, None)
