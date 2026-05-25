from __future__ import annotations

import json
import argparse
import os
from pathlib import Path


def user_home() -> Path:
    try:
        return Path.home()
    except RuntimeError:
        for key in ("USERPROFILE", "HOME"):
            value = os.environ.get(key)
            if value:
                return Path(value)
        drive = os.environ.get("HOMEDRIVE")
        path = os.environ.get("HOMEPATH")
        if drive and path:
            return Path(drive + path)
    return Path.cwd()


def ask_path(prompt: str, default: str) -> str:
    value = input(f"{prompt} [{default}]: ").strip()
    return value or default


def count_jsonl(root: str) -> int:
    path = Path(root).expanduser()
    if path.is_file() and path.suffix.lower() == ".jsonl":
        return 1
    if path.exists():
        return sum(1 for _ in path.rglob("*.jsonl"))
    return 0


def ask_session_roots(default: str) -> list[str]:
    roots = [ask_path("Codex session folder", default)]
    print("Add any extra Codex archive/history folders. Press Enter on an empty path to finish.")
    while True:
        extra = input("Additional session/archive folder: ").strip()
        if not extra:
            break
        roots.append(extra)
    return roots


def ask_areas() -> list[dict[str, object]]:
    print("Define your Bookshelf areas. Press Enter on an empty name to finish.")
    areas: list[dict[str, object]] = []
    defaults = ["Work", "Personal", "Research"]
    for default in defaults:
        name = input(f"Area name [{default}]: ").strip() or default
        keywords = input(f"Keywords for {name}, comma-separated: ").strip()
        areas.append({
            "name": name,
            "keywords": [item.strip() for item in keywords.split(",") if item.strip()],
        })
    while True:
        name = input("Additional area name: ").strip()
        if not name:
            break
        keywords = input(f"Keywords for {name}, comma-separated: ").strip()
        areas.append({
            "name": name,
            "keywords": [item.strip() for item in keywords.split(",") if item.strip()],
        })
    return areas


def default_config(repo_root: Path, assume_yes: bool) -> dict[str, object]:
    repo_root = Path(__file__).resolve().parents[1]
    default_sessions = str(user_home() / ".codex" / "sessions")
    default_archived = user_home() / ".codex" / "archived_sessions"
    default_output = str(repo_root / "bookshelf-output")

    if assume_yes:
        areas = [
            {"name": "Work", "keywords": ["client", "project", "meeting", "report"]},
            {"name": "Personal", "keywords": ["personal", "home", "learning"]},
            {"name": "Research", "keywords": ["research", "notes", "source", "paper"]},
        ]
        session_roots = [default_sessions]
        if default_archived.exists():
            session_roots.append(str(default_archived))
        output_root = default_output
    else:
        session_roots = ask_session_roots(default_sessions)
        output_root = ask_path("Bookshelf output folder", default_output)
        areas = ask_areas()

    return {
        "version": 1,
        "session_roots": session_roots,
        "output_root": output_root,
        "demo_source": str(repo_root / "demo" / "sessions.demo.json"),
        "areas": areas,
        "privacy": {
            "local_first": True,
            "publish_generated_data": False,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a Codex Bookshelf local config.")
    parser.add_argument("--yes", action="store_true", help="Write a default config without prompts")
    args = parser.parse_args()
    repo_root = Path(__file__).resolve().parents[1]
    config = default_config(repo_root, args.yes)
    target = repo_root / "codex-bookshelf.config.json"
    target.write_text(json.dumps(config, indent=2), encoding="utf-8")
    print(f"Config written to {target}")
    total = sum(count_jsonl(str(root)) for root in config.get("session_roots", []))
    print(f"Session/archive files detected: {total}")


if __name__ == "__main__":
    main()
