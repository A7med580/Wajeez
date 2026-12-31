"""Rename the package in one command.

    python scripts/rename.py promptforge

It renames the package directory, the project name, the console script and every
import, and it renames the environment variable that points at the private
config directory. Nothing else refers to the old name, including this script:
it reads the current name from the package directory.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEXT_SUFFIXES = {".py", ".toml", ".md", ".cfg", ".txt", ".json"}


def current_name() -> str:
    for child in sorted(ROOT.iterdir()):
        if child.is_dir() and (child / "__init__.py").is_file() and (child / "cli.py").is_file():
            return child.name
    raise SystemExit("could not find the package directory")


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1 or not re.fullmatch(r"[a-z][a-z0-9_]{1,40}", argv[0]):
        print("usage: python scripts/rename.py newname   (lowercase, no dashes)")
        return 2
    old = current_name()
    new = argv[0]
    if new == old:
        print("that is already the name")
        return 1

    (ROOT / old).rename(ROOT / new)

    changed = 0
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix not in TEXT_SUFFIXES:
            continue
        if ".git" in path.parts or "__pycache__" in path.parts or path.name == "rename.py":
            continue
        text = path.read_text(encoding="utf-8")
        updated = text.replace(old.upper(), new.upper()).replace(old, new)
        if updated != text:
            path.write_text(updated, encoding="utf-8")
            changed += 1

    print(f"renamed {old} -> {new}: {changed} files updated")
    print("now run: python -m unittest discover -s tests -t .")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
