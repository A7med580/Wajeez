"""Which model to use for this kind of task.

The picks live in models.json as data, dated, with the reason for each one. This
module only reads that table and decides which category a request belongs to.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import config

__all__ = ["Recommendation", "load_table", "categories", "recommend", "pick_category", "DEFAULT_TABLE_PATH"]

DEFAULT_TABLE_PATH = Path(__file__).with_name("models.json")


@dataclass
class Recommendation:
    category: str
    model: str
    provider: str
    why: str
    why_ar: str = ""
    alternates: list = field(default_factory=list)
    table_version: str = ""
    checked_on: str = ""

    def as_dict(self) -> dict:
        return {
            "category": self.category,
            "model": self.model,
            "provider": self.provider,
            "why": self.why,
            "why_ar": self.why_ar,
            "alternates": self.alternates,
            "table_version": self.table_version,
            "checked_on": self.checked_on,
        }


def _merge(base: dict, override: dict) -> dict:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_table(with_local: bool = True) -> dict:
    with open(DEFAULT_TABLE_PATH, "r", encoding="utf-8") as handle:
        table = json.load(handle)
    if with_local:
        local = config.read_json(config.models_override_path(), None)
        if isinstance(local, dict) and local:
            table = _merge(table, local)
    return table


def categories(table: dict = None) -> list:
    table = table or load_table()
    return list(table.get("categories", {}).keys())


def pick_category(task_type: str = "", language: str = "", has_image: bool = False,
                  long_document: bool = False, bulk: bool = False, table: dict = None) -> str:
    table = table or load_table()
    priority = table.get("priority") or ["vision", "cheap_bulk", "long_document", "coding", "arabic_heavy", "quick_chat"]
    flags = {
        "vision": has_image,
        "cheap_bulk": bulk,
        "long_document": long_document,
        "coding": task_type in ("coding", "data"),
        "arabic_heavy": language in ("ar", "mixed"),
        "quick_chat": True,
    }
    for category in priority:
        if flags.get(category):
            return category
    return "quick_chat"


def recommend(task_type: str = "", language: str = "", has_image: bool = False,
              long_document: bool = False, bulk: bool = False,
              category: str = "", table: dict = None) -> Recommendation:
    table = table or load_table()
    known = table.get("categories", {})
    chosen = category or pick_category(task_type, language, has_image, long_document, bulk, table)
    if chosen not in known:
        raise KeyError(f"no category named {chosen!r}. In the table: {', '.join(sorted(known))}")
    entry = known[chosen]
    pick = entry.get("pick", {})
    return Recommendation(
        category=chosen,
        model=pick.get("model", ""),
        provider=pick.get("provider", ""),
        why=pick.get("why", ""),
        why_ar=pick.get("why_ar", ""),
        alternates=entry.get("alternates", []),
        table_version=table.get("table_version", ""),
        checked_on=table.get("checked_on", ""),
    )
