"""A prompt library that stays on your machine. Another private feature."""

from __future__ import annotations

from datetime import datetime, timezone

from . import config

__all__ = ["save", "get", "names", "delete", "load_all"]


def load_all() -> dict:
    return config.read_json(config.library_path(), {}) or {}


def save(name: str, prompt: str, tags=None, notes: str = "") -> dict:
    if not name.strip():
        raise ValueError("a library entry needs a name")
    entries = load_all()
    entries[name.strip()] = {
        "prompt": prompt,
        "tags": list(tags or []),
        "notes": notes,
        "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    config.write_json(config.library_path(), entries)
    return entries[name.strip()]


def get(name: str) -> dict:
    entries = load_all()
    if name not in entries:
        known = ", ".join(sorted(entries)) or "none yet"
        raise KeyError(f"no prompt named {name!r}. In the library: {known}")
    return entries[name]


def names() -> list:
    return sorted(load_all())


def delete(name: str) -> bool:
    entries = load_all()
    if name not in entries:
        return False
    del entries[name]
    config.write_json(config.library_path(), entries)
    return True
