#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import bookshelf_bridge
import bookshelf_build
import bookshelf_search


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


class BuildLock:
    def __init__(self, path: Path, timeout: float = 30.0) -> None:
        self.path = path
        self.timeout = timeout
        self.fd: int | None = None

    def __enter__(self) -> "BuildLock":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        deadline = time.monotonic() + self.timeout
        while True:
            try:
                self.fd = os.open(str(self.path), os.O_CREAT | os.O_EXCL | os.O_RDWR)
                os.write(self.fd, str(os.getpid()).encode("ascii", errors="ignore"))
                return self
            except FileExistsError:
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Timed out waiting for Bookshelf build lock: {self.path}")
                time.sleep(0.25)

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None
        try:
            self.path.unlink()
        except FileNotFoundError:
            pass


def ensure_library(demo: bool = False, output: str | None = None) -> Path:
    config = bookshelf_build.load_config()
    root = bookshelf_build.output_root(config, output)
    with BuildLock(root / ".bookshelf-build.lock"):
        records = bookshelf_build.load_sessions(config, demo)
        bookshelf_build.build(root, records)
    return root


def load_records(root: Path) -> list[dict[str, Any]]:
    return bookshelf_search.load_sessions(root)


def compact_result(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": record.get("id"),
        "title": record.get("title"),
        "area": record.get("area"),
        "project": record.get("project"),
        "updated_at": record.get("updated_at"),
        "summary": record.get("summary"),
        "message_count": record.get("message_count"),
        "href": record.get("href"),
    }


def command_recover(args: argparse.Namespace) -> int:
    root = ensure_library(demo=args.demo, output=args.output)
    rows = load_records(root)
    imported = [row for row in rows if "imported" in (row.get("tags") or [])]
    synced = [row for row in rows if "synced" in (row.get("tags") or [])]
    payload = {
        "ok": True,
        "root": str(root),
        "sessions": len(rows),
        "imported_sessions": len(imported),
        "synced_sessions": len(synced),
        "mode": "demo" if args.demo else "local",
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2) if args.json else recover_text(payload))
    return 0


def recover_text(payload: dict[str, Any]) -> str:
    return "\n".join(
        [
            "Codex Bookshelf recovery complete.",
            f"- Library: {payload['root']}",
            f"- Sessions indexed: {payload['sessions']}",
            f"- Local imported sessions: {payload['imported_sessions']}",
            f"- Synced sessions: {payload['synced_sessions']}",
            f"- Mode: {payload['mode']}",
        ]
    )


def command_search(args: argparse.Namespace) -> int:
    root = ensure_library(demo=args.demo, output=args.output) if args.build else Path(args.root).resolve()
    rows = bookshelf_search.search(root, args.query, args.limit)
    compact_rows = [compact_result(row) for row in rows]
    if args.json:
        print(json.dumps(compact_rows, ensure_ascii=False, indent=2))
    else:
        if not compact_rows:
            print("No matching Bookshelf sessions found.")
            return 0
        for index, row in enumerate(compact_rows, 1):
            print(f"{index}. {row.get('title')} [{row.get('id')}]")
            print(f"   {row.get('summary')}")
            print(f"   Area/project: {row.get('area')} / {row.get('project')}")
    return 0


def command_context(args: argparse.Namespace) -> int:
    root = ensure_library(demo=args.demo, output=args.output) if args.build else Path(args.root).resolve()
    session_ids = list(args.session_id or [])
    if args.query:
        session_ids.extend(str(row.get("id")) for row in bookshelf_search.search(root, args.query, args.limit))
    pack = bookshelf_bridge.build_context_pack(root, session_ids)
    if args.question:
        pack["prompt"] = bookshelf_bridge.build_prompt(pack, args.question)
    if args.json:
        print(json.dumps(pack, ensure_ascii=False, indent=2))
    else:
        print(pack.get("prompt") or pack.get("markdown") or "No context pack created.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Codex Bookshelf phase-1 skill helper.")
    parser.add_argument("--demo", action="store_true", help="Use bundled demo data instead of local Codex history.")
    parser.add_argument("--output", help="Override generated Bookshelf output root.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    recover = subparsers.add_parser("recover", help="Import local Codex history and report indexed sessions.")
    recover.add_argument("--json", action="store_true")
    recover.set_defaults(func=command_recover)

    search = subparsers.add_parser("search", help="Search generated Bookshelf sessions.")
    search.add_argument("query")
    search.add_argument("--root", default="bookshelf-output")
    search.add_argument("--limit", type=int, default=8)
    search.add_argument("--build", action="store_true", help="Rebuild before searching.")
    search.add_argument("--json", action="store_true")
    search.set_defaults(func=command_search)

    context = subparsers.add_parser("context", help="Create a context pack from session ids or a search query.")
    context.add_argument("session_id", nargs="*")
    context.add_argument("--query")
    context.add_argument("--question")
    context.add_argument("--root", default="bookshelf-output")
    context.add_argument("--limit", type=int, default=3)
    context.add_argument("--build", action="store_true", help="Rebuild before creating context.")
    context.add_argument("--json", action="store_true")
    context.set_defaults(func=command_context)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
