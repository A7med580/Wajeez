"""Command line entry point. Everything here works offline."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__, config, glossary, history, library, routing
from .core import WHY_IT_MATTERS, CompileError, compile_prompt

__all__ = ["main", "build_parser"]

COMMANDS = ("compile", "models", "glossary", "history", "library", "doctor", "version")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wajeez",
        description="Turn messy Arabic or rough English into one lean prompt. Works fully offline.",
    )
    parser.add_argument("--version", action="version", version=f"wajeez {__version__}")
    subparsers = parser.add_subparsers(dest="command")

    compile_parser = subparsers.add_parser("compile", help="compile text into one prompt (the default)")
    compile_parser.add_argument("text", nargs="*", help="the request, in Arabic or English")
    compile_parser.add_argument("-f", "--file", help="read the request from a text file")
    compile_parser.add_argument("--shape", default="mixed", choices=("mixed", "ar", "en"),
                                help="mixed (default): English scaffold around your words; ar: Arabic scaffold; en: English scaffold")
    compile_parser.add_argument("--task", default="", help="force a routing category, e.g. coding, vision, cheap_bulk")
    compile_parser.add_argument("--use", default="", help="start from a prompt saved in your library")
    compile_parser.add_argument("--save", default="", help="save the result to your library under this name")
    compile_parser.add_argument("--example", default="", help="an example to keep only if it pays for itself")
    compile_parser.add_argument("--long-document", action="store_true", help="this is a long document task")
    compile_parser.add_argument("--bulk", action="store_true", help="the same job on many items")
    compile_parser.add_argument("--image", action="store_true", help="the task involves an image")
    compile_parser.add_argument("--no-glossary", action="store_true", help="do not swap Egyptian tech terms")
    compile_parser.add_argument("--exact", action="store_true", help="use a real tokenizer if tiktoken is installed")
    compile_parser.add_argument("--no-history", action="store_true", help="do not record this run")
    compile_parser.add_argument("--json", action="store_true", help="machine-readable output")
    compile_parser.add_argument("--quiet", action="store_true", help="print the prompt only")

    models_parser = subparsers.add_parser("models", help="show the model table")
    models_parser.add_argument("--task", default="", help="one category only")
    models_parser.add_argument("--json", action="store_true")

    glossary_parser = subparsers.add_parser("glossary", help="list, add or remove Egyptian tech terms")
    glossary_parser.add_argument("action", nargs="?", default="list", choices=("list", "add", "remove", "path"))
    glossary_parser.add_argument("arabic", nargs="?", default="")
    glossary_parser.add_argument("english", nargs="?", default="")
    glossary_parser.add_argument("--json", action="store_true")

    history_parser = subparsers.add_parser("history", help="your recent runs")
    history_parser.add_argument("--limit", type=int, default=20)
    history_parser.add_argument("--json", action="store_true")

    library_parser = subparsers.add_parser("library", help="your saved prompts")
    library_parser.add_argument("action", nargs="?", default="list", choices=("list", "show", "delete"))
    library_parser.add_argument("name", nargs="?", default="")
    library_parser.add_argument("--json", action="store_true")

    subparsers.add_parser("doctor", help="show what is installed and where your files live")
    subparsers.add_parser("version", help="print the version")
    return parser


def _read_input(args) -> str:
    if args.file:
        with open(args.file, "r", encoding="utf-8") as handle:
            return handle.read()
    text = " ".join(args.text).strip()
    if not text and not sys.stdin.isatty():
        text = sys.stdin.read().strip()
    return text


def _print_compile(result, quiet: bool, as_json: bool) -> None:
    if as_json:
        print(json.dumps(result.as_dict(), ensure_ascii=False, indent=2))
        return
    if quiet:
        print(result.prompt)
        return

    method = result.before.method
    print(f"before   {result.before.tokens} tokens ({method})")
    print(f"after    {result.after.tokens} tokens")
    print(f"saved    {result.saved_tokens} tokens, {result.saved_percent}%")
    print()
    print(f"the bigger saving is {WHY_IT_MATTERS.split('the bigger saving is ', 1)[1]}")
    print()
    analysis = result.analysis
    print(f"shape    {result.shape} · structure {result.level} · {analysis.language}/{analysis.dialect} · {analysis.task_type}")
    rec = result.recommendation
    print(f"model    {rec.model} ({rec.provider}) for {rec.category}")
    print(f"why      {rec.why}")
    print()
    print("--- prompt ---")
    print(result.prompt)
    print("--- end ---")
    if result.notes:
        print()
        for note in result.notes:
            print(f"note     {note}")


def _cmd_models(args) -> int:
    table = routing.load_table()
    if args.json:
        print(json.dumps(table, ensure_ascii=False, indent=2))
        return 0
    print(f"model table {table.get('table_version')} · checked {table.get('checked_on')}")
    print(f"edit it at {routing.DEFAULT_TABLE_PATH}")
    print(f"or override any category at {config.models_override_path()}")
    print()
    wanted = [args.task] if args.task else list(table.get("categories", {}))
    for name in wanted:
        entry = table.get("categories", {}).get(name)
        if not entry:
            print(f"{name}: not in the table. Have: {', '.join(table.get('categories', {}))}")
            return 1
        pick = entry.get("pick", {})
        print(f"{name} — {pick.get('model')} ({pick.get('provider')})")
        print(f"  when: {entry.get('when', '')}")
        print(f"  why:  {pick.get('why', '')}")
        for alternate in entry.get("alternates", []):
            print(f"  alt:  {alternate.get('model')} ({alternate.get('provider')}) — {alternate.get('why')}")
        print()
    return 0


def _cmd_glossary(args) -> int:
    if args.action == "path":
        print(config.glossary_path())
        return 0
    if args.action == "add":
        if not args.arabic or not args.english:
            print('usage: wajeez glossary add "الديبلويمنت" "deployment"', file=sys.stderr)
            return 2
        path = glossary.add(args.arabic, args.english)
        print(f"added {args.arabic} -> {args.english} in {path}")
        return 0
    if args.action == "remove":
        if not args.arabic:
            print('usage: wajeez glossary remove "الديبلويمنت"', file=sys.stderr)
            return 2
        removed = glossary.remove(args.arabic)
        print("removed" if removed else "that term is not in your local additions")
        return 0 if removed else 1
    table = glossary.terms()
    if args.json:
        print(json.dumps(table, ensure_ascii=False, indent=2))
        return 0
    print(f"{len(table)} terms · shipped file {glossary.GLOSSARY_PATH}")
    print(f"your additions go to {config.glossary_path()}")
    print()
    for arabic, english in list(table.items()):
        print(f"{arabic} -> {english}")
    return 0


def _cmd_history(args) -> int:
    entries = history.recent(args.limit)
    if args.json:
        print(json.dumps(entries, ensure_ascii=False, indent=2))
        return 0
    if not entries:
        print(f"no runs yet. They will be recorded in {config.history_path()}")
        return 0
    for entry in entries:
        print(
            f"{entry.get('at', '')}  {entry.get('before', '?')} -> {entry.get('after', '?')} tokens "
            f"({entry.get('saved_percent', '?')}%)  {entry.get('task_type', '')}  {entry.get('model', '')}"
        )
    return 0


def _cmd_library(args) -> int:
    if args.action == "show":
        try:
            entry = library.get(args.name)
        except KeyError as error:
            print(str(error), file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(entry, ensure_ascii=False, indent=2))
        else:
            print(entry["prompt"])
        return 0
    if args.action == "delete":
        ok = library.delete(args.name)
        print("deleted" if ok else "no such prompt")
        return 0 if ok else 1
    names = library.names()
    if args.json:
        print(json.dumps(library.load_all(), ensure_ascii=False, indent=2))
        return 0
    if not names:
        print(f"no saved prompts yet. Save one with: wajeez --save my-name \"...\"")
        return 0
    for name in names:
        print(name)
    return 0


def _cmd_doctor() -> int:
    from .tokens import count_tokens

    print(f"wajeez {__version__}")
    print(f"python     {sys.version.split()[0]}")
    paths = config.env_paths()
    for key, value in paths.items():
        print(f"{key:<10} {value}")
    probe = count_tokens("one two three", exact=True)
    print(f"tokenizer  {probe.method}")
    table = routing.load_table()
    print(f"table      {table.get('table_version')} checked {table.get('checked_on')}")
    print(f"glossary   {len(glossary.terms())} terms")
    print(f"library    {len(library.names())} prompts")
    print(f"history    {history.count()} runs")
    print("network    none: this version makes no network calls at all")
    return 0


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not any(token in COMMANDS for token in argv) and not any(
        token in ("-h", "--help", "--version") for token in argv
    ):
        argv = ["compile"] + argv
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command in (None, "compile"):
            if args.command is None:
                parser.print_help()
                return 0
            text = _read_input(args)
            result = compile_prompt(
                text,
                shape=args.shape,
                task=args.task,
                exact_tokens=args.exact,
                keep_history=not args.no_history,
                use=args.use,
                save_as=args.save,
                example=args.example,
                long_document=args.long_document,
                bulk=args.bulk,
                has_image=args.image,
                use_glossary=not args.no_glossary,
            )
            _print_compile(result, args.quiet, args.json)
            return 0
        if args.command == "models":
            return _cmd_models(args)
        if args.command == "glossary":
            return _cmd_glossary(args)
        if args.command == "history":
            return _cmd_history(args)
        if args.command == "library":
            return _cmd_library(args)
        if args.command == "doctor":
            return _cmd_doctor()
        if args.command == "version":
            print(f"wajeez {__version__}")
            return 0
    except CompileError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    except (FileNotFoundError, ValueError, KeyError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    parser.print_help()
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
