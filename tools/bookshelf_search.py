#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path
from typing import Any


def normalize(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value or ""))
    return "".join(ch for ch in text if not unicodedata.combining(ch)).casefold()


def load_sessions(root: Path) -> list[dict[str, Any]]:
    path = root / "data" / "sessions.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise SystemExit(f"{path} does not contain a session list.")
    return [item for item in data if isinstance(item, dict)]


def searchable(record: dict[str, Any]) -> str:
    fields = ["title", "area", "project", "summary", "first_prompt", "last_user_message", "last_assistant_message", "paths", "tool_calls", "tags"]
    parts = []
    for field in fields:
        value = record.get(field)
        if isinstance(value, list):
            parts.extend(str(item) for item in value)
        else:
            parts.append(str(value or ""))
    for message in record.get("conversation") or []:
        if isinstance(message, dict):
            parts.append(str(message.get("text") or ""))
    return "\n".join(parts)


def score(record: dict[str, Any], terms: list[str]) -> int:
    weighted = {
        "title": 40,
        "project": 25,
        "area": 20,
        "summary": 14,
        "first_prompt": 10,
        "last_user_message": 10,
        "last_assistant_message": 8,
    }
    haystack = normalize(searchable(record))
    total = 0
    for term in terms:
        if term not in haystack:
            continue
        total += min(haystack.count(term), 6)
        for key, weight in weighted.items():
            if term in normalize(record.get(key)):
                total += weight
    return total


def search(root: Path, query: str, limit: int = 8) -> list[dict[str, Any]]:
    terms = [normalize(part) for part in re.findall(r"\w+", query) if part.strip()]
    if not terms:
        return []
    rows = []
    for record in load_sessions(root):
        value = score(record, terms)
        if value:
            rows.append((value, str(record.get("updated_at") or ""), record))
    rows.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return [record for _, _, record in rows[:limit]]


def main() -> int:
    parser = argparse.ArgumentParser(description="Search a generated Codex Bookshelf library.")
    parser.add_argument("query")
    parser.add_argument("--root", default="bookshelf-output")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    rows = search(Path(args.root).resolve(), args.query, args.limit)
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        for index, row in enumerate(rows, 1):
            print(f"{index}. {row.get('title')} [{row.get('area')} / {row.get('project')}]")
            print(f"   {row.get('summary')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
