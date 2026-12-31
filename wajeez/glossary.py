"""Egyptian Arabic tech terms, mapped to the English term the industry uses.

This is the part that makes the tool different from a prompt helper: no model
guesses what "الديبلويمنت" or "الباكدج" means, because the mapping is data.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import config

__all__ = ["load", "apply", "add", "remove", "terms", "GLOSSARY_PATH"]

GLOSSARY_PATH = Path(__file__).with_name("glossary.json")

_PREFIX = r"(?:ال|بال|لل|وال|فال|كال)"
_SUFFIX_PLURAL = ("ات", "ين")
_SUFFIX_OTHER = ("ها", "هم")
_BOUND_LEFT = r"(?<![\w\u0600-\u06FF])"
_BOUND_RIGHT = r"(?![\w\u0600-\u06FF])"


def _read(path: Path) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return {}
    terms = data.get("terms") if isinstance(data, dict) else None
    return terms if isinstance(terms, dict) else {}


def load() -> dict:
    """Shipped glossary, with the user's local additions merged over it."""
    table = _read(GLOSSARY_PATH)
    local = config.read_json(config.glossary_path(), None)
    if isinstance(local, dict):
        additions = local.get("terms", local)
        if isinstance(additions, dict):
            for arabic, english in additions.items():
                if isinstance(arabic, str) and isinstance(english, str):
                    table[arabic.strip()] = english.strip()
    return table


def terms() -> dict:
    return load()


def _pluralise(english: str) -> str:
    if english.endswith(("s", "S")):
        return english
    return english + "s"


def _build(table: dict):
    keys = sorted(table, key=len, reverse=True)
    alternation = "|".join(re.escape(key) for key in keys)
    suffix = "|".join(_SUFFIX_PLURAL + _SUFFIX_OTHER)
    pattern = re.compile(
        _BOUND_LEFT + _PREFIX + "?(" + alternation + ")(" + suffix + ")?" + _BOUND_RIGHT
    )
    return pattern


def apply(text: str, table: dict = None) -> tuple:
    """Replace Egyptian tech terms with the English term. Returns (text, applied)."""
    table = table if table is not None else load()
    if not text or not table:
        return text, []
    pattern = _build(table)
    applied = []

    def replace(match):
        arabic, ending = match.group(1), match.group(2) or ""
        english = table.get(arabic, arabic)
        if ending in _SUFFIX_PLURAL:
            english = _pluralise(english)
        applied.append((arabic, english))
        return english

    return pattern.sub(replace, text), applied


def add(arabic: str, english: str) -> Path:
    """Add or change one term, stored locally so upgrades keep it."""
    arabic, english = (arabic or "").strip(), (english or "").strip()
    if not arabic or not english:
        raise ValueError("both the Arabic term and the English term are required")
    config.ensure_home()
    local = config.read_json(config.glossary_path(), {}) or {}
    additions = local.get("terms", local)
    if not isinstance(additions, dict):
        additions = {}
    additions[arabic] = english
    payload = {"terms": additions, "updated_from": "user"}
    config.write_json(config.glossary_path(), payload)
    return config.glossary_path()


def remove(arabic: str) -> bool:
    arabic = (arabic or "").strip()
    local = config.read_json(config.glossary_path(), {}) or {}
    additions = local.get("terms", local)
    if not isinstance(additions, dict) or arabic not in additions:
        return False
    del additions[arabic]
    config.write_json(config.glossary_path(), {"terms": additions, "updated_from": "user"})
    return True
