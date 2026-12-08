#!/usr/bin/env python3
"""B411 (queue DH): build the index of the devices' session reports from the reports already on disk.

The hub (under PRIVYHUB_ROWS_MORE=1) appends one line to logs/games/decoder_sessions_index.jsonl at each report it
saves. This tool writes the same lines (companion/rows_more.py's session_index_line, the one rule for both) for the
reports of the last N days (by the time in the report's file name, UTC):

    python3 -B tools/sessions_index.py --days 14 [--replace] [--summary]

What it touches. It READS logs/games/decoder_sessions/native_decoder_*.json (opened read-only; never written, moved
or deleted) and WRITES one file, logs/games/decoder_sessions_index.jsonl (through a .tmp beside it, renamed into
place). The output's place is fixed (no option names it); it refuses to run if that place is a link, or is not under
the repository's logs/, or if the file is already there (unless --replace). A line holds the time, the report's file
name, the device's class, its connection fields, the session's length, its lost packets and stalls: no id, name,
title or address. A report that cannot be read is counted and skipped.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "companion"))
import rows_more  # noqa: E402  (the index's one rule; importing it starts nothing)

REPORT_NAME = re.compile(r"^native_decoder_(\d{8})_(\d{6})_\d{3}\.json$")


def reports_dir(root: Path) -> Path:
    return Path(root) / "logs" / "games" / "decoder_sessions"


def report_time(name: str) -> dt.datetime | None:
    m = REPORT_NAME.match(name)
    if not m:
        return None
    try:
        return dt.datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S").replace(tzinfo=dt.timezone.utc)
    except ValueError:
        return None


def build_lines(root: Path, since: dt.datetime | None, until: dt.datetime | None = None) -> tuple[list[dict], int]:
    """(lines, unreadable) for the reports whose file-name time is in [since, until), oldest first. Read-only."""
    d = reports_dir(root)
    lines: list[dict[str, Any]] = []
    bad = 0
    try:
        names = sorted(n for n in os.listdir(d) if REPORT_NAME.match(n))
    except OSError:
        return [], 0
    for n in names:
        t = report_time(n)
        if t is None or (since is not None and t < since) or (until is not None and t >= until):
            continue
        try:
            with open(d / n, "rb") as f:          # read-only
                doc = json.loads(f.read().decode("utf-8"))
        except (OSError, ValueError):
            bad += 1
            continue
        lines.append(rows_more.session_index_line(doc, n))
    return lines, bad


def safe_output(root: Path) -> Path:
    """The one place this tool writes; refuses anything that would land elsewhere."""
    root = Path(root).resolve()
    out = rows_more.index_path(root)
    logs = root / "logs"
    if out.is_symlink() or out.parent.is_symlink():
        raise SystemExit("refused: the index's place is a link")
    real = out.parent.resolve() / out.name
    if logs not in real.parents:
        raise SystemExit("refused: the index's place is not under logs/")
    if reports_dir(root).resolve() in real.parents or real.parent == reports_dir(root).resolve():
        raise SystemExit("refused: the index's place is among the reports")
    return real


def write_index(root: Path, lines: list[dict[str, Any]], replace: bool) -> Path:
    out = safe_output(root)
    if out.exists() and not replace:
        raise SystemExit("refused: " + out.name + " is already there (--replace to rebuild it)")
    tmp = out.with_name(out.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(json.dumps(line, separators=(",", ":")) + "\n")
    os.replace(tmp, out)
    return out


def summary(lines: list[dict[str, Any]], last: int = 10) -> str:
    out = [f"{len(lines)} lines"]
    for x in lines[-last:]:
        out.append(f"  {x.get('device_class')}  path={x.get('path')}  conn={x.get('overlay_conn')}")
    return "\n".join(out)


def main(argv: list[str] | None = None, root: Path | None = None, now: dt.datetime | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--days", type=float, default=14.0)
    ap.add_argument("--replace", action="store_true")
    ap.add_argument("--summary", action="store_true", help="print the count and the last ten by class/connection")
    a = ap.parse_args(argv)
    root = Path(root) if root is not None else ROOT
    now = now or dt.datetime.now(dt.timezone.utc)
    lines, bad = build_lines(root, now - dt.timedelta(days=a.days))
    out = write_index(root, lines, a.replace)
    print(f"wrote {len(lines)} lines to {out.relative_to(Path(root).resolve())} ({bad} unreadable reports skipped)")
    if a.summary:
        print(summary(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
