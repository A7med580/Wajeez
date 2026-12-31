"""Where the private, exclusive part of the tool lives.

Nothing here ships with the package: the prompt library, a trusted model table
and the run history stay on the machine that ran it.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

__all__ = [
    "home", "models_override_path", "library_path", "history_path", "glossary_path",
    "ensure_home", "env_paths",
]

APP_DIR = "wajeez"




def home() -> Path:
    explicit = os.environ.get("WAJEEZ_HOME")
    if explicit:
        return Path(explicit).expanduser()
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg:
        return Path(xdg).expanduser() / APP_DIR
    return Path.home() / ".config" / APP_DIR


def models_override_path() -> Path:
    return home() / "models.json"


def library_path() -> Path:
    return home() / "prompts.json"


def history_path() -> Path:
    return home() / "history.jsonl"


def glossary_path() -> Path:
    return home() / "glossary.json"


def ensure_home() -> Path:
    directory = home()
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def env_paths() -> dict:
    return {
        "home": str(home()),
        "models": str(models_override_path()),
        "library": str(library_path()),
        "history": str(history_path()),
        "glossary": str(glossary_path()),
    }


def read_json(path: Path, default):
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return default


def write_json(path: Path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    os.replace(tmp, path)

