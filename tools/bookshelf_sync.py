#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = REPO_ROOT / "bookshelf-output"


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def device_name(value: str | None) -> str:
    raw = value or platform.node() or "device"
    return "".join(ch if ch.isalnum() or ch in "-_" else "-" for ch in raw).strip("-") or "device"


def export_sessions(root: Path, hub: Path, device: str) -> dict:
    sessions_path = root / "data" / "sessions.json"
    if not sessions_path.exists():
        raise SystemExit(f"Missing generated sessions file: {sessions_path}")
    rows = load_json(sessions_path)
    if not isinstance(rows, list):
        raise SystemExit(f"{sessions_path} does not contain a session list.")

    target_dir = hub / "devices" / device
    target_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(sessions_path, target_dir / "sessions.json")
    manifest = {
        "device": device,
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "session_count": len(rows),
        "source_root": str(root),
        "format": "codex-bookshelf-sync-v1",
    }
    write_json(target_dir / "manifest.json", manifest)
    return manifest


def list_devices(hub: Path) -> list[dict]:
    rows = []
    for manifest_path in sorted(hub.glob("devices/*/manifest.json")):
        try:
            manifest = load_json(manifest_path)
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(manifest, dict):
            rows.append(manifest)
    return rows


def write_windows_scheduled_task(hub: Path, device: str, root: Path, task_name: str) -> str:
    python = Path(sys.executable)
    script = REPO_ROOT / "tools" / "bookshelf_sync.py"
    command = f'"{python}" "{script}" export --root "{root}" --hub "{hub}" --device "{device}"'
    cmd_path = REPO_ROOT / f"{task_name}.export.cmd"
    cmd_path.write_text(f"@echo off\n{command}\n", encoding="utf-8")
    ps = f"""
$Action = New-ScheduledTaskAction -Execute {str(cmd_path)!r}
$Trigger = New-ScheduledTaskTrigger -Daily -At 18:00
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName {task_name!r} -Action $Action -Trigger $Trigger -Settings $Settings -Description 'Export Codex Bookshelf sessions to the shared private hub.' -Force
"""
    target = REPO_ROOT / f"{task_name}.install.ps1"
    target.write_text(ps.strip() + "\n", encoding="utf-8")
    return str(target)


def main() -> int:
    parser = argparse.ArgumentParser(description="Export and inspect Codex Bookshelf multi-computer sync bundles.")
    sub = parser.add_subparsers(dest="command", required=True)

    export = sub.add_parser("export", help="Export generated sessions to a shared Bookshelf hub.")
    export.add_argument("--root", default=str(DEFAULT_ROOT), help="Generated Bookshelf output root")
    export.add_argument("--hub", required=True, help="Shared Bookshelf hub folder")
    export.add_argument("--device", help="Device name for this export")

    listing = sub.add_parser("list", help="List devices exported into a shared Bookshelf hub.")
    listing.add_argument("--hub", required=True, help="Shared Bookshelf hub folder")
    listing.add_argument("--json", action="store_true")

    task = sub.add_parser("install-task", help="Create a Windows scheduled-task installer script for automatic exports.")
    task.add_argument("--hub", required=True, help="Shared Bookshelf hub folder")
    task.add_argument("--root", default=str(DEFAULT_ROOT), help="Generated Bookshelf output root")
    task.add_argument("--device", help="Device name for this export")
    task.add_argument("--task-name", default="CodexBookshelfExport", help="Windows scheduled task name")

    args = parser.parse_args()
    if args.command == "export":
        manifest = export_sessions(Path(args.root).expanduser().resolve(), Path(args.hub).expanduser().resolve(), device_name(args.device))
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
        return 0

    if args.command == "install-task":
        script = write_windows_scheduled_task(
            Path(args.hub).expanduser().resolve(),
            device_name(args.device),
            Path(args.root).expanduser().resolve(),
            args.task_name,
        )
        print(f"Installer script written: {script}")
        print("Review it, then run it in PowerShell to register the scheduled task.")
        return 0

    rows = list_devices(Path(args.hub).expanduser().resolve())
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        for row in rows:
            print(f"{row.get('device')}: {row.get('session_count')} sessions, exported {row.get('exported_at')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
