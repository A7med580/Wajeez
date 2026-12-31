"""Every run, kept locally. This is one of the private features."""

from __future__ import annotations

import json
from datetime import datetime, timezone

from . import config

__all__ = ["record", "recent", "count"]


def record(entry: dict) -> None:
    config.ensure_home()
    entry = dict(entry)
    entry.setdefault("at", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    with open(config.history_path(), "a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")


def recent(limit: int = 20) -> list:
    path = config.history_path()
    try:
        with open(path, "r", encoding="utf-8") as handle:
            lines = handle.readlines()
    except (FileNotFoundError, OSError):
        return []
    out = []
    for line in lines[-limit:]:
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def count() -> int:
    path = config.history_path()
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return sum(1 for line in handle if line.strip())
    except (FileNotFoundError, OSError):
        return 0
