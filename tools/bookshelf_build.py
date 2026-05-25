#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = REPO_ROOT / "codex-bookshelf.config.json"
DEMO_SESSIONS = REPO_ROOT / "demo" / "sessions.demo.json"
DEFAULT_OUTPUT = REPO_ROOT / "bookshelf-output"


def user_home() -> Path:
    try:
        return Path.home()
    except RuntimeError:
        import os

        for key in ("USERPROFILE", "HOME"):
            value = os.environ.get(key)
            if value:
                return Path(value)
        drive = os.environ.get("HOMEDRIVE")
        path = os.environ.get("HOMEPATH")
        if drive and path:
            return Path(drive + path)
    return REPO_ROOT


def slugify(value: object) -> str:
    text = str(value or "general").lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "general"


def load_json(path: Path, fallback: Any) -> Any:
    if not path.exists():
        return fallback
    return json.loads(path.read_text(encoding="utf-8"))


def load_config() -> dict[str, Any]:
    config = load_json(CONFIG_PATH, {})
    if not config:
        config = {
            "version": 1,
            "session_roots": [str(user_home() / ".codex" / "sessions")],
            "sync_roots": [],
            "output_root": str(DEFAULT_OUTPUT),
            "demo_source": str(DEMO_SESSIONS),
            "areas": [
                {"name": "Work", "keywords": ["client", "project", "meeting", "report"]},
                {"name": "Personal", "keywords": ["personal", "home", "learning"]},
                {"name": "Research", "keywords": ["research", "notes", "source", "paper"]},
            ],
        }
    return config


def normalize_record(raw: dict[str, Any]) -> dict[str, Any]:
    record = dict(raw)
    record.setdefault("id", slugify(record.get("title")))
    record.setdefault("title", "Untitled session")
    record.setdefault("area", "Unsorted")
    record.setdefault("project", "General")
    record.setdefault("updated_at", "")
    record.setdefault("summary", "")
    record.setdefault("first_prompt", "")
    record.setdefault("last_user_message", "")
    record.setdefault("last_assistant_message", "")
    record.setdefault("paths", [])
    record.setdefault("tool_calls", [])
    record["href"] = f"library/{slugify(record['area'])}/{slugify(record['project'])}/{record['id']}.html"
    return record


def content_text(content: object) -> str:
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    parts: list[str] = []
    for item in content:
        if not isinstance(item, dict):
            continue
        text = item.get("text") or item.get("message") or ""
        if text and item.get("type") in {None, "input_text", "output_text", "text"}:
            parts.append(str(text))
    return "\n".join(parts).strip()


def clean_text(value: object, limit: int | None = None) -> str:
    text = str(value or "").replace("\x00", "")
    text = re.sub(r"\s+", " ", text).strip()
    if limit and len(text) > limit:
        return text[: limit - 1].rstrip() + "..."
    return text


SECRET_PATTERNS = [
    re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bgh[opsu]_[A-Za-z0-9_]{16,}\b"),
    re.compile(r"(?i)\b(OPENAI_API_KEY|ANTHROPIC_API_KEY|GITHUB_TOKEN|GH_TOKEN)\s*=\s*[^\s\"']+"),
    re.compile(r"(?i)\b(Bearer\s+)[A-Za-z0-9._~+/=-]{20,}"),
]


def redact_secrets(text: str) -> str:
    redacted = text
    for pattern in SECRET_PATTERNS:
        if pattern.pattern.startswith("(?i)\\b(") and "Bearer" not in pattern.pattern:
            redacted = pattern.sub(lambda match: f"{match.group(1)}=[REDACTED]", redacted)
        elif "Bearer" in pattern.pattern:
            redacted = pattern.sub(lambda match: f"{match.group(1)}[REDACTED]", redacted)
        else:
            redacted = pattern.sub("[REDACTED_SECRET]", redacted)
    return redacted


def is_session_scaffold(text: str) -> bool:
    stripped = text.lstrip()
    return (
        stripped.startswith("# AGENTS.md instructions")
        or stripped.startswith("<environment_context>")
        or stripped.startswith("<permissions instructions>")
        or stripped.startswith("<app-context>")
    )


def extract_paths(text: str) -> list[str]:
    pattern = r"(?:[A-Za-z]:\\[^\s\"'<>|]+|/(?:Users|home|var|opt|tmp|mnt|Volumes)/[^\s\"'<>|]+)"
    candidates = []
    for match in re.findall(pattern, text):
        cleaned = match.rstrip(".,;:)]}`")
        leaf = Path(cleaned).name
        if "." not in leaf and len(Path(cleaned).parts) < 4:
            continue
        candidates.append(cleaned)
    return sorted(set(candidates))[:20]


def project_from_cwd(value: object) -> str:
    text = str(value or "").strip()
    if not text:
        return "Imported Codex sessions"
    name = Path(text).name
    return clean_text(name or text, 80)


def classify_area(text: str, areas: list[dict[str, Any]]) -> str:
    haystack = text.casefold()
    best_name = "Unsorted"
    best_score = 0
    for area in areas:
        name = str(area.get("name") or "").strip()
        keywords = [str(item).casefold() for item in area.get("keywords") or [] if str(item).strip()]
        score = sum(1 for keyword in keywords if keyword and keyword in haystack)
        if name and score > best_score:
            best_name = name
            best_score = score
    return best_name


def iter_session_files(session_roots: list[object]) -> list[Path]:
    files: list[Path] = []
    for raw_root in session_roots:
        root = Path(str(raw_root)).expanduser()
        if root.is_file() and root.suffix.lower() == ".jsonl":
            files.append(root)
        elif root.exists():
            files.extend(root.rglob("*.jsonl"))
    return sorted(set(files), key=lambda path: path.stat().st_mtime if path.exists() else 0, reverse=True)


def load_session_index() -> dict[str, dict[str, str]]:
    index_path = user_home() / ".codex" / "session_index.jsonl"
    rows: dict[str, dict[str, str]] = {}
    if not index_path.exists():
        return rows
    for line in index_path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        session_id = str(item.get("id") or "")
        if not session_id:
            continue
        rows[session_id] = {
            "thread_name": str(item.get("thread_name") or ""),
            "updated_at": str(item.get("updated_at") or ""),
        }
    return rows


def parse_codex_session(path: Path, areas: list[dict[str, Any]], session_index: dict[str, dict[str, str]]) -> dict[str, Any] | None:
    meta: dict[str, Any] = {}
    messages: list[dict[str, str]] = []
    tool_calls: list[str] = []
    all_text: list[str] = []

    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None

    for line in lines:
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        payload = event.get("payload") if isinstance(event.get("payload"), dict) else {}
        event_type = event.get("type")

        if event_type == "session_meta":
            meta.update(payload)
            continue

        if event_type == "response_item":
            kind = payload.get("type")
            role = payload.get("role")
            if kind == "message" and role in {"user", "assistant"}:
                text = content_text(payload.get("content"))
                if text and not is_session_scaffold(text):
                    text = redact_secrets(text)
                    messages.append({"role": str(role), "text": text})
                    all_text.append(text)
            elif kind == "function_call":
                name = str(payload.get("name") or "").strip()
                if name:
                    tool_calls.append(name)
            continue

        if event_type == "event_msg":
            kind = payload.get("type")
            if kind == "user_message":
                role = "user"
                text = str(payload.get("message") or "").strip()
            elif kind == "agent_message":
                role = "assistant"
                text = str(payload.get("message") or "").strip()
            else:
                continue
            if text and not is_session_scaffold(text) and (not messages or messages[-1].get("text") != text):
                text = redact_secrets(text)
                messages.append({"role": role, "text": text})
                all_text.append(text)

    user_messages = [item["text"] for item in messages if item["role"] == "user"]
    assistant_messages = [item["text"] for item in messages if item["role"] == "assistant"]
    if not user_messages and not assistant_messages:
        return None

    session_id = str(meta.get("id") or path.stem)
    index_row = session_index.get(session_id, {})
    first_user = user_messages[0] if user_messages else path.stem
    combined = "\n".join(all_text)
    updated_at = str(index_row.get("updated_at") or meta.get("timestamp") or datetime.fromtimestamp(path.stat().st_mtime).isoformat())
    title = clean_text(index_row.get("thread_name") or first_user, 90) or path.stem
    record = {
        "id": slugify(session_id)[:90],
        "title": title,
        "area": classify_area(combined, areas),
        "project": project_from_cwd(meta.get("cwd")),
        "updated_at": updated_at,
        "summary": clean_text(first_user, 220),
        "first_prompt": clean_text(first_user, 1200),
        "last_user_message": clean_text(user_messages[-1] if user_messages else "", 1200),
        "last_assistant_message": clean_text(assistant_messages[-1] if assistant_messages else "", 1600),
        "paths": extract_paths(combined),
        "tool_calls": sorted(set(tool_calls)),
        "tags": ["imported", "codex-jsonl"],
        "source_path": str(path),
        "message_count": len(messages),
        "conversation": [
            {"role": item["role"], "text": item["text"]}
            for item in messages
            if item.get("text")
        ],
    }
    return normalize_record(record)


def load_imported_sessions(config: dict[str, Any]) -> list[dict[str, Any]]:
    session_roots = config.get("session_roots") or []
    areas = config.get("areas") if isinstance(config.get("areas"), list) else []
    session_index = load_session_index()
    records = []
    for path in iter_session_files(session_roots):
        record = parse_codex_session(path, areas, session_index)
        if record:
            records.append(record)
    return records


def load_synced_sessions(config: dict[str, Any]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for raw_root in config.get("sync_roots") or []:
        root = Path(str(raw_root)).expanduser()
        if root.is_file() and root.name == "sessions.json":
            candidates = [root]
        elif root.exists():
            candidates = sorted(root.glob("devices/*/sessions.json"))
        else:
            candidates = []
        for path in candidates:
            device = path.parent.name
            raw = load_json(path, [])
            if not isinstance(raw, list):
                continue
            for item in raw:
                if not isinstance(item, dict):
                    continue
                record = dict(item)
                record.setdefault("tags", [])
                if isinstance(record["tags"], list) and "synced" not in record["tags"]:
                    record["tags"].append("synced")
                record["sync_device"] = device
                record["sync_source"] = str(path)
                records.append(normalize_record(record))
    return records


def dedupe_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    rows: list[dict[str, Any]] = []
    for record in records:
        record_id = str(record.get("id") or "")
        if record_id and record_id in seen:
            continue
        if record_id:
            seen.add(record_id)
        rows.append(record)
    return rows


def load_sessions(config: dict[str, Any], demo: bool) -> list[dict[str, Any]]:
    source = Path(config.get("demo_source") or DEMO_SESSIONS)
    if demo:
        raw = load_json(source, [])
        if not isinstance(raw, list):
            raise SystemExit(f"Session source is not a list: {source}")
        return [normalize_record(item) for item in raw if isinstance(item, dict)]
    imported = dedupe_records(load_imported_sessions(config) + load_synced_sessions(config))
    if imported:
        return imported
    if source.exists():
        raw = load_json(source, [])
    else:
        raw = []
    if not isinstance(raw, list):
        raise SystemExit(f"Session source is not a list: {source}")
    return [normalize_record(item) for item in raw if isinstance(item, dict)]


def output_root(config: dict[str, Any], override: str | None) -> Path:
    return Path(override or config.get("output_root") or DEFAULT_OUTPUT).expanduser().resolve()


def fmt_date(value: object) -> str:
    text = str(value or "")
    if not text:
        return "No date"
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).strftime("%Y-%m-%d")
    except ValueError:
        return text[:10]


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def copy_assets(target: Path) -> None:
    assets = target / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    source_icon = REPO_ROOT / "assets" / "bookshelf-icon.svg"
    if source_icon.exists():
        shutil.copy2(source_icon, assets / "bookshelf-icon.svg")


def page_shell(title: str, body: str, extra_head: str = "", lang: str = "en") -> str:
    return f"""<!doctype html>
<html lang="{html.escape(lang)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  {extra_head}
</head>
<body>
{body}
</body>
</html>
"""


STYLE = """
<style>
:root { color-scheme: light; --ink:#10231f; --muted:#5c6864; --line:#d8d8ce; --paper:#fbfaf5; --card:#ffffff; --green:#0f3f36; --teal:#0f766e; --gold:#d6b05d; }
* { box-sizing:border-box; }
body { margin:0; font-family:Inter, Segoe UI, Arial, sans-serif; background:var(--paper); color:var(--ink); }
button, input, textarea { font:inherit; }
.shell { min-height:100vh; display:grid; grid-template-columns:minmax(260px, 320px) minmax(0, 1fr); }
.sidebar { background:var(--green); color:#fff7e8; padding:24px 20px; position:sticky; top:0; height:100vh; overflow:auto; }
.brand { display:flex; gap:12px; align-items:center; font-weight:850; font-size:21px; }
.brand img { width:38px; height:38px; border-radius:8px; }
.eyebrow { margin:28px 0 10px; color:#b9cec8; text-transform:uppercase; font-size:12px; font-weight:800; letter-spacing:.08em; }
.facet { width:100%; display:flex; align-items:center; justify-content:space-between; gap:8px; color:inherit; text-decoration:none; padding:11px 12px; border-radius:8px; border:0; background:transparent; cursor:pointer; text-align:left; }
.facet:hover, .facet.active { background:rgba(255,255,255,.1); }
.count { border:1px solid rgba(255,255,255,.45); border-radius:999px; padding:2px 8px; font-size:12px; }
.main { padding:0; min-width:0; display:grid; grid-template-rows:auto 1fr auto; min-height:100vh; background:#fbfaf7; }
.codex-shell-head { padding:28px 34px 18px; border-bottom:1px solid var(--line); background:#fffdf8; display:grid; gap:14px; }
.codex-shell-title { display:flex; justify-content:space-between; gap:16px; align-items:start; }
.chat-layout { padding:24px 34px; display:grid; grid-template-columns:minmax(0, 1fr) minmax(280px, 360px); gap:18px; align-items:stretch; overflow:auto; }
.conversation { display:grid; gap:16px; width:100%; min-height:0; }
.message { background:#fff; border:1px solid var(--line); border-radius:8px; padding:16px 18px; box-shadow:0 12px 28px rgba(24,43,37,.06); }
.message.user { margin-left:8%; background:#f7f3e8; }
.message.assistant { margin-right:8%; }
.message .role { color:var(--teal); font-size:12px; text-transform:uppercase; font-weight:850; letter-spacing:.08em; margin-bottom:8px; }
.codex-terminal { min-height:62vh; background:#101512; color:#e8f3ed; border:1px solid #27362f; border-radius:8px; box-shadow:0 22px 46px rgba(16,35,31,.18); display:grid; grid-template-rows:auto 1fr auto; overflow:hidden; }
.terminal-titlebar { min-height:42px; display:flex; align-items:center; justify-content:space-between; gap:12px; padding:8px 12px; background:#f6f3eb; color:#28342f; border-bottom:1px solid #d8d8ce; }
.terminal-title { display:flex; align-items:center; gap:8px; font-weight:800; min-width:150px; }
.terminal-meta { display:flex; align-items:center; justify-content:flex-end; gap:8px; flex-wrap:wrap; color:#394843; font-size:13px; }
.terminal-actions { display:flex; gap:6px; flex-wrap:wrap; }
.terminal-actions .mini { background:#fffdf8; }
.traffic { display:flex; gap:6px; }
.traffic span { width:11px; height:11px; border-radius:50%; display:block; border:1px solid rgba(16,35,31,.18); }
.traffic span:nth-child(1) { background:#e8665f; }
.traffic span:nth-child(2) { background:#e6bc52; }
.traffic span:nth-child(3) { background:#5cbf72; }
.terminal-output { overflow:auto; padding:18px; font-family:Consolas, "Cascadia Mono", monospace; font-size:13px; line-height:1.55; display:grid; gap:12px; align-content:start; }
.terminal-line { white-space:pre-wrap; }
.terminal-line.system { color:#9bcabf; }
.terminal-line.error { color:#ffb0a8; }
.terminal-line.user { color:#f0d98c; }
.terminal-line.codex { color:#f5f5ee; }
.terminal-compose { border-top:1px solid #27362f; background:#151d19; padding:12px; display:grid; grid-template-columns:auto minmax(0, 1fr) auto; gap:10px; align-items:end; }
.terminal-prompt { color:#9bcabf; font-family:Consolas, "Cascadia Mono", monospace; padding:10px 0; }
.terminal-compose textarea { width:100%; min-height:52px; max-height:160px; resize:vertical; border:1px solid #33463e; border-radius:8px; padding:11px; background:#0c110f; color:#fff7e8; font-family:Consolas, "Cascadia Mono", monospace; }
.memory-dock { position:sticky; top:18px; display:grid; gap:12px; }
.dock-section { background:#fff; border:1px solid var(--line); border-radius:8px; padding:14px; display:grid; gap:10px; }
.composer-bar { border-top:1px solid var(--line); background:#fffdf8; padding:12px 34px 14px; }
.composer-inner { max-width:940px; margin:0 auto; display:grid; gap:10px; }
.composer-row { display:grid; grid-template-columns:1fr auto; gap:10px; align-items:end; }
.composer-row textarea { width:100%; min-height:64px; max-height:170px; resize:vertical; border:1px solid var(--line); border-radius:8px; padding:12px; background:#fff; color:var(--ink); }
.codex-panel { border-left:1px solid var(--line); background:#f3f1e8; min-width:0; height:100vh; position:sticky; top:0; display:grid; grid-template-rows:auto auto 1fr auto; }
.panel-head { padding:22px 20px 16px; border-bottom:1px solid var(--line); background:#fffdf7; }
.panel-title { margin:6px 0 6px; font-size:24px; line-height:1.1; }
.mode-tabs { padding:14px 16px; display:grid; grid-template-columns:1fr 1fr; gap:8px; border-bottom:1px solid var(--line); }
.tab { border:1px solid var(--line); border-radius:8px; background:#fff; padding:9px 10px; cursor:pointer; font-weight:750; color:var(--ink); }
.tab.active { background:var(--green); color:#fff7e8; border-color:var(--green); }
.context-list { padding:14px 16px; overflow:auto; display:grid; gap:10px; align-content:start; }
.context-empty { color:var(--muted); line-height:1.45; background:#fff; border:1px dashed var(--line); border-radius:8px; padding:14px; }
.context-item { background:#fff; border:1px solid var(--line); border-radius:8px; padding:12px; display:grid; gap:5px; }
.context-item strong { font-size:14px; }
.context-item span { color:var(--muted); font-size:12px; }
.artifacts { border-top:1px solid var(--line); padding:12px 16px; display:grid; gap:8px; background:#ede9dc; max-height:190px; overflow:auto; }
.artifact { background:#fff; border:1px solid var(--line); border-radius:8px; padding:9px 10px; display:grid; gap:3px; }
.artifact a { color:var(--teal); font-weight:800; text-decoration:none; font-size:13px; }
.artifact span { color:var(--muted); font-size:12px; }
.composer { padding:14px 16px 16px; border-top:1px solid var(--line); background:#fffdf7; display:grid; gap:10px; }
.composer textarea { width:100%; min-height:96px; max-height:180px; resize:vertical; border:1px solid var(--line); border-radius:8px; padding:11px; background:#fff; color:var(--ink); }
.composer-actions { display:flex; gap:8px; flex-wrap:wrap; }
.primary { background:var(--teal); color:#fff; border-color:var(--teal); }
.panel-note { color:var(--muted); font-size:12px; line-height:1.4; }
.top { display:grid; grid-template-columns:1fr minmax(260px, 420px); gap:20px; align-items:end; border-bottom:1px solid var(--line); padding-bottom:22px; }
.status { color:var(--teal); font-size:12px; font-weight:800; letter-spacing:.08em; text-transform:uppercase; }
h1 { margin:8px 0 8px; font-size:clamp(30px, 4vw, 54px); line-height:1; letter-spacing:0; }
.sub { color:var(--muted); line-height:1.5; max-width:760px; }
.search { width:100%; border:1px solid var(--line); border-radius:8px; padding:14px 16px; background:white; }
.toolbar { margin-top:18px; display:flex; gap:10px; flex-wrap:wrap; align-items:center; }
.pill { border:1px solid var(--line); background:#fff; border-radius:999px; padding:8px 12px; color:var(--ink); }
.lang-switch { display:flex; gap:8px; flex-wrap:wrap; align-items:center; color:var(--muted); font-size:13px; }
.lang-switch a { color:var(--teal); font-weight:800; text-decoration:none; }
.grid { margin-top:24px; display:grid; grid-template-columns:repeat(auto-fill, minmax(260px, 1fr)); gap:16px; }
.memory-list { display:grid; gap:10px; margin-top:18px; }
.card { position:relative; background:var(--card); border:1px solid var(--line); border-radius:8px; padding:18px; box-shadow:0 16px 34px rgba(24,43,37,.07); min-height:220px; display:grid; align-content:start; gap:10px; }
.memory-list .card { min-height:0; padding:12px; box-shadow:none; background:rgba(255,255,255,.06); border-color:rgba(255,255,255,.18); color:#fff7e8; }
.memory-list .card p, .memory-list .card .meta { color:#d4e1dc; }
.memory-list .card h2 { font-size:15px; }
.memory-list .card .smallbtn, .memory-list .card .iconbtn { background:rgba(255,255,255,.08); color:#fff7e8; border-color:rgba(255,255,255,.24); }
.card.selected { outline:3px solid rgba(15,118,110,.22); border-color:var(--teal); }
.card-head { display:flex; justify-content:space-between; gap:12px; align-items:start; }
.kicker { color:var(--teal); font-size:12px; font-weight:850; text-transform:uppercase; letter-spacing:.08em; }
h2 { margin:0; font-size:20px; line-height:1.2; }
p { margin:0; color:var(--muted); line-height:1.5; }
.meta { display:flex; flex-wrap:wrap; gap:8px; color:#6f7a75; font-size:13px; }
.actions { display:flex; gap:8px; flex-wrap:wrap; margin-top:4px; }
.iconbtn, .smallbtn { border:1px solid var(--line); background:#fff; border-radius:8px; cursor:pointer; color:var(--ink); }
.iconbtn { width:36px; height:36px; display:grid; place-items:center; font-weight:800; }
.smallbtn { padding:8px 10px; text-decoration:none; }
.response { margin-top:18px; display:none; background:#fff; border:1px solid var(--line); border-radius:8px; padding:18px; white-space:pre-wrap; line-height:1.5; }
.response.show { display:block; }
.response-head { display:flex; justify-content:space-between; gap:12px; align-items:center; margin-bottom:12px; }
.response-body { white-space:normal; display:grid; gap:10px; }
.response-body h1, .response-body h2, .response-body h3 { margin:8px 0 2px; line-height:1.15; }
.response-body h1 { font-size:24px; }
.response-body h2 { font-size:20px; }
.response-body h3 { font-size:17px; }
.response-body p { color:var(--ink); }
.response-body ul, .response-body ol { margin:0; padding-left:22px; color:var(--ink); }
.response-body code { font-family:Consolas, monospace; background:#f1eee4; border:1px solid var(--line); border-radius:5px; padding:1px 4px; }
.response-body pre { overflow:auto; background:#10231f; color:#fff7e8; padding:12px; border-radius:8px; }
.artifact-actions { display:flex; gap:6px; flex-wrap:wrap; margin-top:4px; }
.mini { border:1px solid var(--line); background:#fff; border-radius:7px; padding:5px 7px; cursor:pointer; color:var(--ink); font-size:12px; text-decoration:none; }
.session { max-width:980px; margin:0 auto; padding:34px 24px; }
.back { display:inline-flex; margin-bottom:22px; color:var(--teal); text-decoration:none; font-weight:800; }
.block { background:#fff; border:1px solid var(--line); border-radius:8px; padding:18px; margin-top:14px; }
.mono { font-family:Consolas, monospace; font-size:13px; }
@media (max-width:1250px) { .chat-layout { grid-template-columns:1fr; } .memory-dock { position:relative; top:auto; } }
@media (max-width:760px) { .shell { grid-template-columns:1fr; } .sidebar, .codex-panel, .memory-dock { position:relative; height:auto; } .top, .composer-row, .terminal-compose { grid-template-columns:1fr; } .codex-shell-head, .chat-layout, .composer-bar { padding-left:20px; padding-right:20px; } }
</style>
"""

UI = {
    "en": {
        "all": "All",
        "areas": "Areas",
        "projects": "Projects",
        "open": "Open",
        "related": "Related",
        "ask_card": "Ask Codex",
        "status": "Local-first memory workbench",
        "title": "Your Codex work, findable.",
        "subtitle": "Browse session cards, select prior work as context, and ask Codex to continue from what already happened.",
        "search": "Search sessions, projects, decisions, files...",
        "sessions_label": "demo sessions",
        "bridge_ready": "Local bridge ready",
        "read_only": "Read-only actions first",
        "cockpit_status": "Codex cockpit",
        "cockpit_title": "Work with selected memory",
        "cockpit_note": "Start from the Codex plugin, then use Bookshelf when you need deeper context.",
        "full": "Full cockpit",
        "holder": "Codex holder",
        "selected": "selected",
        "question": "Ask Codex about the selected sessions...",
        "ask": "Ask in Bookshelf",
        "copy_context": "Copy context",
        "clear": "Clear",
        "mode_note": "Full cockpit: Bookshelf calls the local bridge and returns a Codex answer here.",
        "lang_links": "Language",
        "terminal_title": "Codex terminal",
        "terminal_save": "Save transcript",
        "terminal_clear": "Clear",
        "terminal_hint": "select memory cards on the left, then run Codex here",
    },
    "es": {
        "all": "Todas",
        "areas": "Areas",
        "projects": "Proyectos",
        "open": "Abrir",
        "related": "Relacionadas",
        "ask_card": "Preguntar a Codex",
        "status": "Cabina de memoria local",
        "title": "Tu trabajo en Codex, encontrable.",
        "subtitle": "Explora fichas de sesiones, selecciona memoria previa como contexto y pide a Codex que continue desde ahi.",
        "search": "Buscar sesiones, proyectos, decisiones, archivos...",
        "sessions_label": "sesiones demo",
        "bridge_ready": "Puente local activo",
        "read_only": "Primero acciones read-only",
        "cockpit_status": "Cabina Codex",
        "cockpit_title": "Trabaja con memoria seleccionada",
        "cockpit_note": "Empieza desde el complemento de Codex y abre Bookshelf cuando necesites contexto profundo.",
        "full": "Cabina completa",
        "holder": "Sostenedor Codex",
        "selected": "seleccionadas",
        "question": "Pregunta a Codex sobre las sesiones seleccionadas...",
        "ask": "Preguntar aqui",
        "copy_context": "Copiar contexto",
        "clear": "Limpiar",
        "mode_note": "Cabina completa: Bookshelf llama al puente local y devuelve aqui la respuesta de Codex.",
        "lang_links": "Idioma",
        "terminal_title": "Terminal Codex",
        "terminal_save": "Guardar transcript",
        "terminal_clear": "Limpiar",
        "terminal_hint": "selecciona fichas de memoria a la izquierda y ejecuta Codex aqui",
    },
    "fr": {
        "all": "Toutes",
        "areas": "Domaines",
        "projects": "Projets",
        "open": "Ouvrir",
        "related": "Liees",
        "ask_card": "Demander a Codex",
        "status": "Atelier de memoire local",
        "title": "Votre travail Codex, retrouvable.",
        "subtitle": "Parcourez les sessions, selectionnez du contexte et demandez a Codex de continuer.",
        "search": "Rechercher sessions, projets, decisions, fichiers...",
        "sessions_label": "sessions demo",
        "bridge_ready": "Pont local actif",
        "read_only": "Actions read-only d'abord",
        "cockpit_status": "Cockpit Codex",
        "cockpit_title": "Travailler avec la memoire choisie",
        "cockpit_note": "Commencez dans le plugin Codex, puis ouvrez Bookshelf pour le contexte profond.",
        "full": "Cockpit complet",
        "holder": "Support Codex",
        "selected": "selectionnees",
        "question": "Demander a Codex sur les sessions selectionnees...",
        "ask": "Demander ici",
        "copy_context": "Copier contexte",
        "clear": "Effacer",
        "mode_note": "Cockpit complet: Bookshelf appelle le pont local et affiche ici la reponse de Codex.",
        "lang_links": "Langue",
        "terminal_title": "Terminal Codex",
        "terminal_save": "Sauver transcript",
        "terminal_clear": "Effacer",
        "terminal_hint": "selectionnez des cartes memoire a gauche, puis lancez Codex ici",
    },
    "de": {
        "all": "Alle",
        "areas": "Bereiche",
        "projects": "Projekte",
        "open": "Offnen",
        "related": "Verwandt",
        "ask_card": "Codex fragen",
        "status": "Lokale Memory Workbench",
        "title": "Deine Codex-Arbeit, wiederfindbar.",
        "subtitle": "Durchsuche Sitzungen, wahle Kontext aus und lass Codex daran weiterarbeiten.",
        "search": "Sitzungen, Projekte, Entscheidungen, Dateien suchen...",
        "sessions_label": "Demo-Sitzungen",
        "bridge_ready": "Lokale Bridge aktiv",
        "read_only": "Read-only zuerst",
        "cockpit_status": "Codex-Cockpit",
        "cockpit_title": "Mit ausgewahlter Erinnerung arbeiten",
        "cockpit_note": "Starte im Codex-Plugin und offne Bookshelf fur tieferen Kontext.",
        "full": "Volles Cockpit",
        "holder": "Codex-Halter",
        "selected": "ausgewahlt",
        "question": "Codex zu den ausgewahlten Sitzungen fragen...",
        "ask": "Hier fragen",
        "copy_context": "Kontext kopieren",
        "clear": "Leeren",
        "mode_note": "Volles Cockpit: Bookshelf ruft die lokale Bridge auf und zeigt hier die Codex-Antwort.",
        "lang_links": "Sprache",
        "terminal_title": "Codex-Terminal",
        "terminal_save": "Transkript speichern",
        "terminal_clear": "Leeren",
        "terminal_hint": "Memory-Karten links auswahlen und Codex hier starten",
    },
}

LANG_FILES = {"en": "index.html", "es": "index.es.html", "fr": "index.fr.html", "de": "index.de.html"}


def counts(records: list[dict[str, Any]], key: str) -> dict[str, int]:
    result: dict[str, int] = {}
    for record in records:
        value = str(record.get(key) or "Unsorted")
        result[value] = result.get(value, 0) + 1
    return result


def render_sidebar(records: list[dict[str, Any]], ui: dict[str, str]) -> str:
    area_counts = counts(records, "area")
    project_counts = counts(records, "project")
    areas = "\n".join(f'<button class="facet" data-filter="area:{html.escape(area)}"><span>{html.escape(area)}</span><span class="count">{count}</span></button>' for area, count in sorted(area_counts.items()))
    projects = "\n".join(f'<button class="facet" data-filter="project:{html.escape(project)}"><span>{html.escape(project)}</span><span class="count">{count}</span></button>' for project, count in sorted(project_counts.items()))
    preview_cards = "\n".join(render_card(record, ui) for record in records[:8])
    return f"""
<aside class="sidebar">
  <div class="brand"><img src="assets/bookshelf-icon.svg" alt="">Codex Bookshelf</div>
  <div class="eyebrow">{html.escape(ui["areas"])}</div>
  <button class="facet active" data-filter="all"><span>{html.escape(ui["all"])}</span><span class="count">{len(records)}</span></button>
  {areas}
  <div class="eyebrow">{html.escape(ui["projects"])}</div>
  <button class="facet" data-filter="all"><span>{html.escape(ui["all"])}</span><span class="count">{len(records)}</span></button>
  {projects}
  <div class="eyebrow">Memory</div>
  <div class="memory-list">{preview_cards}</div>
</aside>
"""


def render_card(record: dict[str, Any], ui: dict[str, str]) -> str:
    text = " ".join(str(record.get(k) or "") for k in ["title", "area", "project", "summary", "first_prompt", "last_user_message", "last_assistant_message"])
    return f"""
<article class="card" data-id="{html.escape(str(record['id']))}" data-area="{html.escape(str(record['area']))}" data-project="{html.escape(str(record['project']))}" data-search="{html.escape(text.lower())}">
  <div class="card-head">
    <div class="kicker">{html.escape(str(record['area']))} / {html.escape(str(record['project']))}</div>
    <button class="iconbtn select" title="Select session">+</button>
  </div>
  <h2>{html.escape(str(record['title']))}</h2>
  <p>{html.escape(str(record['summary']))}</p>
  <div class="meta"><span>{fmt_date(record.get('updated_at'))}</span><span>{html.escape(str(record.get('computer') or 'local'))}</span></div>
  <div class="actions">
    <a class="smallbtn" href="{html.escape(str(record['href']))}">{html.escape(ui["open"])}</a>
    <button class="smallbtn related">{html.escape(ui["related"])}</button>
    <button class="smallbtn continue">{html.escape(ui["ask_card"])}</button>
  </div>
</article>
"""


INDEX_JS = """
<script>
const selected = new Set();
const cards = [...document.querySelectorAll('.card')];
const search = document.querySelector('#search');
const selectedCount = document.querySelector('#selectedCount');
const contextList = document.querySelector('#contextList');
const response = document.querySelector('#response');
const panelQuestion = document.querySelector('#panelQuestion');
const terminalOutput = document.querySelector('#terminalOutput');
const bridgeStatus = document.querySelector('#bridgeStatus');
const terminalClear = document.querySelector('#terminalClear');
const terminalSave = document.querySelector('#terminalSave');
const modeTabs = [...document.querySelectorAll('.tab')];
const artifactList = document.querySelector('#artifactList');
let panelMode = 'full';
let activeFilter = 'all';
let lastResponse = {title: '', body: ''};
let terminalHistory = [];
let threadId = localStorage.getItem('bookshelf:threadId') || `thread-${Date.now().toString(36)}`;
localStorage.setItem('bookshelf:threadId', threadId);

function persistWorkbench() {
  try {
    localStorage.setItem('bookshelf:selected', JSON.stringify([...selected]));
    localStorage.setItem('bookshelf:terminal', JSON.stringify(terminalHistory.slice(-80)));
  } catch {}
}

function appendTerminal(kind, text) {
  const entry = {kind, text: String(text || ''), at: new Date().toISOString()};
  terminalHistory.push(entry);
  if (terminalOutput) {
    const block = document.createElement('div');
    block.className = `terminal-line ${kind}`;
    block.textContent = entry.text;
    terminalOutput.appendChild(block);
    terminalOutput.scrollTop = terminalOutput.scrollHeight;
  }
  persistWorkbench();
}

function restoreWorkbench() {
  try {
    const storedSelected = JSON.parse(localStorage.getItem('bookshelf:selected') || '[]');
    storedSelected.forEach(id => selected.add(id));
    const storedTerminal = JSON.parse(localStorage.getItem('bookshelf:terminal') || '[]');
    if (storedTerminal.length && terminalOutput) {
      terminalOutput.innerHTML = '';
      storedTerminal.slice(-80).forEach(entry => appendTerminal(entry.kind || 'system', entry.text || ''));
    }
  } catch {}
}

function matches(card) {
  if (card.closest('.memory-list')) return true;
  const q = search.value.trim().toLowerCase();
  const filterOk = activeFilter === 'all' || activeFilter === `area:${card.dataset.area}` || activeFilter === `project:${card.dataset.project}`;
  const searchOk = !q || card.dataset.search.includes(q);
  return filterOk && searchOk;
}

function render() {
  cards.forEach(card => card.style.display = matches(card) ? '' : 'none');
  selectedCount.textContent = `${selected.size}`;
  const chosen = cards.filter(card => selected.has(card.dataset.id));
  contextList.innerHTML = chosen.length ? chosen.map(card => `
    <div class="context-item">
      <strong>${card.querySelector('h2').textContent}</strong>
      <span>${card.dataset.area} / ${card.dataset.project}</span>
    </div>
  `).join('') : '<div class="context-empty">Select session cards to build active context. The plugin is the front door; this panel is the memory cockpit.</div>';
}

function escapeHtml(text) {
  return String(text || '').replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
}

function inlineMarkdown(text) {
  return escapeHtml(text)
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\\*\\*([^*]+)\\*\\*/g, '<strong>$1</strong>');
}

function renderMarkdown(markdown) {
  const lines = String(markdown || '').split('\\n');
  const html = [];
  let list = null;
  let inCode = false;
  let code = [];
  function closeList() {
    if (list) {
      html.push(`</${list}>`);
      list = null;
    }
  }
  function closeCode() {
    if (inCode) {
      html.push(`<pre><code>${escapeHtml(code.join('\\n'))}</code></pre>`);
      inCode = false;
      code = [];
    }
  }
  for (const line of lines) {
    if (line.trim().startsWith('```')) {
      if (inCode) closeCode(); else { closeList(); inCode = true; code = []; }
      continue;
    }
    if (inCode) { code.push(line); continue; }
    if (!line.trim()) { closeList(); continue; }
    const heading = line.match(/^(#{1,3})\\s+(.+)$/);
    if (heading) {
      closeList();
      html.push(`<h${heading[1].length}>${inlineMarkdown(heading[2])}</h${heading[1].length}>`);
      continue;
    }
    const bullet = line.match(/^[-*]\\s+(.+)$/);
    if (bullet) {
      if (list !== 'ul') { closeList(); list = 'ul'; html.push('<ul>'); }
      html.push(`<li>${inlineMarkdown(bullet[1])}</li>`);
      continue;
    }
    const numbered = line.match(/^\\d+\\.\\s+(.+)$/);
    if (numbered) {
      if (list !== 'ol') { closeList(); list = 'ol'; html.push('<ol>'); }
      html.push(`<li>${inlineMarkdown(numbered[1])}</li>`);
      continue;
    }
    closeList();
    html.push(`<p>${inlineMarkdown(line)}</p>`);
  }
  closeCode();
  closeList();
  return html.join('');
}

function showResponse(title, body) {
  response.classList.add('show');
  const label = panelMode === 'full' ? 'Full cockpit' : 'Codex holder';
  lastResponse = {title: `${title} · ${label}`, body: body || ''};
  appendTerminal('codex', `codex < ${lastResponse.title}\n\n${lastResponse.body || ''}`);
  response.innerHTML = `
    <div class="message assistant">
      <div class="role">Codex</div>
      <div class="response-body">${renderMarkdown(lastResponse.body)}</div>
    </div>
    <div class="response-head">
      <strong>${escapeHtml(lastResponse.title)}</strong>
      <div class="artifact-actions">
        <button class="mini" id="copyResponse">Copy</button>
        <button class="mini" id="saveDecision">Save decision</button>
        <button class="mini" id="saveTask">Save task</button>
        <button class="mini" id="savePrompt">Save prompt</button>
      </div>
    </div>
  `;
  bindResponseActions();
  response.scrollIntoView({behavior: 'smooth', block: 'nearest'});
}

function bindResponseActions() {
  document.querySelector('#copyResponse')?.addEventListener('click', async () => {
    await copyText(lastResponse.body);
  });
  document.querySelector('#saveDecision')?.addEventListener('click', async () => {
    await saveQuickArtifact('decision', 'Decision from Bookshelf', lastResponse.body);
  });
  document.querySelector('#saveTask')?.addEventListener('click', async () => {
    await saveQuickArtifact('task', 'Task from Bookshelf', lastResponse.body);
  });
  document.querySelector('#savePrompt')?.addEventListener('click', async () => {
    const content = `Question:\\n${panelQuestion.value || ''}\\n\\nContext/response:\\n${lastResponse.body}`;
    await saveQuickArtifact('prompt', 'Prompt from Bookshelf', content);
  });
}

async function postJson(path, payload) {
  const res = await fetch(path, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload)});
  return await res.json();
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text || '');
    return true;
  } catch {
    return false;
  }
}

async function refreshArtifacts() {
  try {
    const data = await fetch('/api/artifacts?limit=6').then(r => r.json());
    const rows = data.rows || [];
    artifactList.innerHTML = rows.length ? rows.map(row => `
      <div class="artifact">
        <a href="${row.markdown || '#'}">${row.title || 'Artifact'}</a>
        <span>${row.kind || 'artifact'} · ${(row.created_at || '').slice(0, 19)}</span>
        <div class="artifact-actions">
          <a class="mini" href="${row.markdown || '#'}">Open</a>
          <button class="mini artifact-copy" type="button" data-path="${row.markdown || ''}">Copy</button>
          <button class="mini artifact-use" type="button" data-path="${row.markdown || ''}">Reuse</button>
        </div>
      </div>
    `).join('') : '<div class="context-empty">Saved context packs and Codex responses will appear here.</div>';
    bindArtifactActions();
  } catch {
    artifactList.innerHTML = '<div class="context-empty">Artifacts need the local bridge.</div>';
  }
}

async function refreshStatus() {
  if (!bridgeStatus) return;
  try {
    const data = await fetch('/api/status').then(r => r.json());
    const turns = (data.threads || []).find(item => item.id === threadId)?.turn_count || 0;
    bridgeStatus.textContent = data.codex_found
      ? `Codex online - ${data.mode} - ${turns} turns`
      : `Bridge online - ${data.mode || 'copy-prompt'} - Codex CLI missing`;
  } catch {
    bridgeStatus.textContent = 'Bridge offline';
  }
}

async function saveTerminalTranscript() {
  let content = terminalHistory.map(entry => `[${entry.at}] ${entry.kind}\\n${entry.text}`).join('\\n\\n');
  if (!content.trim() && terminalOutput) content = terminalOutput.innerText || '';
  if (!content.trim()) {
    appendTerminal('system', 'bookshelf > no terminal transcript to save yet');
    return;
  }
  const data = await postJson('/api/save-artifact', {
    kind: 'terminal-transcript',
    title: 'Bookshelf terminal transcript',
    content,
    metadata: {source: 'embedded-terminal', selected_session_ids: [...selected]}
  });
  appendTerminal(data.ok ? 'system' : 'error', data.ok ? 'bookshelf > transcript saved as artifact' : 'bookshelf > transcript save failed');
  await refreshArtifacts();
}

async function fetchArtifactText(path) {
  if (!path) return '';
  const res = await fetch(path);
  return await res.text();
}

function bindArtifactActions() {
  document.querySelectorAll('.artifact-copy').forEach(button => {
    button.addEventListener('click', async () => {
      const text = await fetchArtifactText(button.dataset.path);
      await copyText(text);
      showResponse('Artifact copied', text);
    });
  });
  document.querySelectorAll('.artifact-use').forEach(button => {
    button.addEventListener('click', async () => {
      let text = '';
      try {
        text = await fetchArtifactText(button.dataset.path);
      } catch {
        text = '';
      }
      if (!text) text = `Saved artifact: ${button.closest('.artifact')?.querySelector('a')?.textContent || 'Artifact'}`;
      panelQuestion.value = `Use this saved artifact as context:\\n\\n${text}\\n\\n`;
      panelQuestion.focus();
    });
  });
}

async function saveQuickArtifact(kind, title, content) {
  const data = await postJson('/api/save-artifact', {
    kind,
    title,
    content,
    metadata: {source: 'response-panel', selected_session_ids: [...selected]}
  });
  await refreshArtifacts();
  showResponse(data.ok ? `${kind} saved` : 'Save failed', content || 'No content.');
}

document.querySelectorAll('.facet').forEach(button => {
  button.addEventListener('click', () => {
    document.querySelectorAll('.facet').forEach(item => item.classList.remove('active'));
    button.classList.add('active');
    activeFilter = button.dataset.filter;
    render();
  });
});

search.addEventListener('input', render);

cards.forEach(card => {
  const id = card.dataset.id;
  card.querySelector('.select').addEventListener('click', () => {
    selected.has(id) ? selected.delete(id) : selected.add(id);
    card.classList.toggle('selected', selected.has(id));
    card.querySelector('.select').textContent = selected.has(id) ? '✓' : '+';
    persistWorkbench();
    render();
  });
  card.querySelector('.related').addEventListener('click', async () => {
    try {
      const data = await fetch(`/api/related?session_id=${encodeURIComponent(id)}&limit=5`).then(r => r.json());
      const lines = (data.rows || []).map((row, index) => `${index + 1}. ${row.title} (${row.area} / ${row.project})`).join('\\n');
      showResponse('Related sessions', lines || 'No related sessions found.');
    } catch {
      showResponse('Bridge not active', 'Run: python tools/bookshelf_bridge.py --build --open');
    }
  });
  card.querySelector('.continue').addEventListener('click', async () => {
    try {
      const data = await postJson('/api/continue', {session_id: id, save: true});
      showResponse(data.ok ? 'Codex response' : 'Codex action unavailable', data.output || data.prompt || data.error || 'No output.');
      await refreshArtifacts();
    } catch {
      showResponse('Bridge not active', 'Run: python tools/bookshelf_bridge.py --build --open');
    }
  });
});

document.querySelector('#clearSelection').addEventListener('click', () => {
  selected.clear();
  cards.forEach(card => { card.classList.remove('selected'); card.querySelector('.select').textContent = '+'; });
  persistWorkbench();
  render();
});

terminalClear?.addEventListener('click', () => {
  terminalHistory = [];
  if (terminalOutput) terminalOutput.innerHTML = '';
  appendTerminal('system', 'bookshelf > terminal cleared');
});

terminalSave?.addEventListener('click', saveTerminalTranscript);

panelQuestion?.addEventListener('keydown', event => {
  if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {
    event.preventDefault();
    document.querySelector('#sendMain')?.click();
  }
});

document.querySelector('#copyContext').addEventListener('click', async () => {
  const data = await postJson('/api/context', {session_ids: [...selected], save: true, title: 'Selected Bookshelf context'});
  const copied = await copyText(data.markdown || '');
  showResponse(copied ? 'Context copied for Codex' : 'Context ready for Codex', data.markdown || 'No context created.');
  await refreshArtifacts();
});

document.querySelector('#askContext').addEventListener('click', async () => {
  const question = panelQuestion.value;
  const endpoint = panelMode === 'full' ? '/api/ask-context' : '/api/context';
  const data = await postJson(endpoint, {session_ids: [...selected], question, save: true, title: question || 'Selected Bookshelf context', thread_id: threadId});
  if (panelMode === 'full') {
    showResponse(data.ok ? 'Codex response' : 'Context prompt', data.output || data.prompt || data.error || 'No output.');
  } else {
    const holderPrompt = `Use this Codex Bookshelf context pack to answer:\\n\\n${question || 'Summarize and continue from this context.'}\\n\\n${data.markdown || ''}`;
    const copied = await copyText(holderPrompt);
    showResponse(copied ? 'Codex holder prompt copied' : 'Codex holder prompt ready', holderPrompt);
  }
  await refreshArtifacts();
});

document.querySelector('#sendMain')?.addEventListener('click', async () => {
  const question = panelQuestion.value;
  appendTerminal('user', `you > ${question || 'Continue with selected Bookshelf memory'}`);
  appendTerminal('system', 'codex exec is running through the local bridge...');
  const data = await postJson('/api/ask-context', {session_ids: [...selected], question, save: true, title: question || 'Codex shell response', thread_id: threadId});
  showResponse(data.ok ? 'Codex response' : 'Context prompt', data.output || data.prompt || data.error || 'No output.');
  await refreshStatus();
  await refreshArtifacts();
});

modeTabs.forEach(tab => {
  tab.addEventListener('click', () => {
    modeTabs.forEach(item => item.classList.remove('active'));
    tab.classList.add('active');
    panelMode = tab.dataset.mode;
    document.querySelector('#askContext').textContent = panelMode === 'full' ? 'Ask in Bookshelf' : 'Copy Codex prompt';
    document.querySelector('#modeNote').textContent = panelMode === 'full'
      ? 'Full cockpit: Bookshelf calls the local bridge and returns a Codex answer here.'
      : 'Codex holder: Bookshelf prepares a clean prompt/context handoff for Codex.';
  });
});

restoreWorkbench();
cards.forEach(card => {
  const isSelected = selected.has(card.dataset.id);
  card.classList.toggle('selected', isSelected);
  card.querySelector('.select').textContent = isSelected ? '✓' : '+';
});
render();
refreshStatus();
refreshArtifacts();
</script>
"""

JS_TRANSLATIONS = {
    "es": {
        "Select session cards to build active context. The plugin is the front door; this panel is the memory cockpit.": "Selecciona fichas para crear contexto activo. El complemento es la puerta de entrada; este panel es la cabina de memoria.",
        "Full cockpit": "Cabina completa",
        "Codex holder": "Sostenedor Codex",
        "Copy": "Copiar",
        "Save decision": "Guardar decision",
        "Save task": "Guardar tarea",
        "Save prompt": "Guardar prompt",
        "Saved context packs and Codex responses will appear here.": "Aqui apareceran los paquetes de contexto y respuestas guardadas.",
        "Artifacts need the local bridge.": "Los artefactos necesitan el puente local.",
        "Open": "Abrir",
        "Reuse": "Reusar",
        "Artifact copied": "Artefacto copiado",
        "Decision from Bookshelf": "Decision desde Bookshelf",
        "Task from Bookshelf": "Tarea desde Bookshelf",
        "Prompt from Bookshelf": "Prompt desde Bookshelf",
        "Save failed": "No se pudo guardar",
        "No content.": "Sin contenido.",
        "Related sessions": "Sesiones relacionadas",
        "No related sessions found.": "No se encontraron sesiones relacionadas.",
        "Bridge not active": "Puente no activo",
        "Run: python tools/bookshelf_bridge.py --build --open": "Ejecuta: python tools/bookshelf_bridge.py --build --open",
        "Codex response": "Respuesta de Codex",
        "Codex action unavailable": "Accion Codex no disponible",
        "No output.": "Sin salida.",
        "Selected Bookshelf context": "Contexto seleccionado de Bookshelf",
        "Context copied for Codex": "Contexto copiado para Codex",
        "Context ready for Codex": "Contexto listo para Codex",
        "No context created.": "No se creo contexto.",
        "Context prompt": "Prompt de contexto",
        "Summarize and continue from this context.": "Resume y continua desde este contexto.",
        "Codex holder prompt copied": "Prompt del sostenedor copiado",
        "Codex holder prompt ready": "Prompt del sostenedor listo",
        "Ask in Bookshelf": "Preguntar aqui",
        "Copy Codex prompt": "Copiar prompt Codex",
        "Full cockpit: Bookshelf calls the local bridge and returns a Codex answer here.": "Cabina completa: Bookshelf llama al puente local y devuelve aqui la respuesta de Codex.",
        "Codex holder: Bookshelf prepares a clean prompt/context handoff for Codex.": "Sostenedor Codex: Bookshelf prepara un traspaso limpio de prompt/contexto para Codex.",
        "Use this saved artifact as context:": "Usa este artefacto guardado como contexto:",
        "Saved artifact:": "Artefacto guardado:",
        "Codex online -": "Codex activo -",
        "turns": "turnos",
        "Bridge online - Codex CLI missing": "Puente activo - no se encontro Codex CLI",
        "Bridge offline": "Puente desconectado",
        "bookshelf > no terminal transcript to save yet": "bookshelf > aun no hay transcript del terminal que guardar",
        "bookshelf > transcript saved as artifact": "bookshelf > transcript guardado como artefacto",
        "bookshelf > transcript save failed": "bookshelf > no se pudo guardar el transcript",
        "bookshelf > terminal cleared": "bookshelf > terminal limpiado",
        "codex exec is running through the local bridge...": "codex exec se esta ejecutando a traves del puente local...",
        "Continue with selected Bookshelf memory": "Continuar con la memoria seleccionada de Bookshelf",
        "workbench thread persists locally": "el hilo de workbench persiste localmente",
    }
}


def localized_index_js(lang: str) -> str:
    script = INDEX_JS
    for source, target in JS_TRANSLATIONS.get(lang, {}).items():
        script = script.replace(source, target)
    return script


def render_index(records: list[dict[str, Any]], lang: str = "en") -> str:
    ui = UI.get(lang, UI["en"])
    lang_links = " / ".join(
        f'<a href="{html.escape(file)}">{code.upper()}</a>'
        for code, file in LANG_FILES.items()
    )
    body = f"""
<div class="shell">
  {render_sidebar(records, ui)}
  <main class="main">
    <section class="codex-shell-head">
      <div class="codex-shell-title">
        <div>
          <div class="status">{html.escape(ui["status"])}</div>
          <h1>{html.escape(ui["title"])}</h1>
          <p class="sub">{html.escape(ui["subtitle"])}</p>
        </div>
        <span class="lang-switch">{html.escape(ui["lang_links"])}: {lang_links}</span>
      </div>
      <input id="search" class="search" placeholder="{html.escape(ui["search"])}" autocomplete="off">
    </section>
    <section class="chat-layout">
      <div class="conversation">
        <div class="codex-terminal" aria-label="Embedded Codex terminal">
          <div class="terminal-titlebar">
            <div class="terminal-title">
              <div class="traffic"><span></span><span></span><span></span></div>
              <span>{html.escape(ui["terminal_title"])}</span>
            </div>
            <div class="terminal-meta">
              <span id="bridgeStatus">{html.escape(ui["bridge_ready"])} / {html.escape(ui["read_only"])}</span>
              <span class="terminal-actions">
                <button id="terminalSave" class="mini" type="button">{html.escape(ui["terminal_save"])}</button>
                <button id="terminalClear" class="mini" type="button">{html.escape(ui["terminal_clear"])}</button>
              </span>
            </div>
          </div>
          <div id="terminalOutput" class="terminal-output">
            <div class="terminal-line system">bookshelf > {len(records)} {html.escape(ui["sessions_label"])} loaded</div>
            <div class="terminal-line system">bookshelf > {html.escape(ui["terminal_hint"])}</div>
            <div class="terminal-line system">bookshelf > workbench thread persists locally</div>
          </div>
          <div class="terminal-compose">
            <span class="terminal-prompt">codex&gt;</span>
            <textarea id="panelQuestion" placeholder="{html.escape(ui["question"])}"></textarea>
            <button id="sendMain" class="smallbtn primary">{html.escape(ui["ask"])}</button>
          </div>
        </div>
        <section id="response" class="response"></section>
      </div>
      <aside class="memory-dock" aria-label="Selected memory and artifacts">
        <div class="dock-section">
          <div class="status">{html.escape(ui["cockpit_status"])}</div>
          <h2 class="panel-title">{html.escape(ui["cockpit_title"])}</h2>
          <div class="mode-tabs">
            <button class="tab active" data-mode="full">{html.escape(ui["full"])}</button>
            <button class="tab" data-mode="holder">{html.escape(ui["holder"])}</button>
          </div>
          <div id="contextList" class="context-list"></div>
        </div>
        <div id="artifactList" class="artifacts"></div>
      </aside>
    </section>
    <section class="composer-bar">
      <div class="composer-inner">
        <div><strong><span id="selectedCount">0</span> {html.escape(ui["selected"])}</strong></div>
        <div class="composer-actions">
          <button id="askContext" class="smallbtn">{html.escape(ui["ask"])}</button>
          <button id="copyContext" class="smallbtn">{html.escape(ui["copy_context"])}</button>
          <button id="clearSelection" class="smallbtn">{html.escape(ui["clear"])}</button>
        </div>
        <div id="modeNote" class="panel-note">{html.escape(ui["mode_note"])}</div>
      </div>
    </section>
  </main>
    </div>
{localized_index_js(lang)}
"""
    return page_shell("Codex Bookshelf", body, STYLE, lang)


def render_session(record: dict[str, Any]) -> str:
    paths = "".join(f"<li class='mono'>{html.escape(str(path))}</li>" for path in record.get("paths", []))
    tools = ", ".join(html.escape(str(item)) for item in record.get("tool_calls", [])) or "No tools recorded"
    source = html.escape(str(record.get("source_path") or "Demo/generated record"))
    message_count = html.escape(str(record.get("message_count") or len(record.get("conversation") or [])))
    transcript = "".join(
        f"<div class='block'><div class='kicker'>{html.escape(str(item.get('role') or 'message'))}</div><p>{html.escape(str(item.get('text') or ''))}</p></div>"
        for item in record.get("conversation", [])
        if isinstance(item, dict)
    )
    body = f"""
<main class="session">
  <a class="back" href="../../../index.html">← Back to Bookshelf</a>
  <div class="kicker">{html.escape(str(record['area']))} / {html.escape(str(record['project']))}</div>
  <h1>{html.escape(str(record['title']))}</h1>
  <p class="sub">{html.escape(str(record['summary']))}</p>
  <div class="block"><div class="kicker">Import source</div><p class="mono">{source}</p><p>{message_count} conversation messages indexed.</p></div>
  <div class="block"><div class="kicker">First prompt</div><p>{html.escape(str(record['first_prompt']))}</p></div>
  <div class="block"><div class="kicker">Last user message</div><p>{html.escape(str(record['last_user_message']))}</p></div>
  <div class="block"><div class="kicker">Last assistant message</div><p>{html.escape(str(record['last_assistant_message']))}</p></div>
  <div class="block"><div class="kicker">Paths</div><ul>{paths or '<li>No paths recorded</li>'}</ul></div>
  <div class="block"><div class="kicker">Tools</div><p>{tools}</p></div>
  <div class="block"><div class="kicker">Conversation transcript</div><p>Imported user and assistant messages from the original Codex session.</p></div>
  {transcript or "<div class='block'><p>No transcript messages recorded.</p></div>"}
</main>
"""
    return page_shell(str(record["title"]), body, STYLE)


def build(output: Path, records: list[dict[str, Any]]) -> None:
    output.mkdir(parents=True, exist_ok=True)
    copy_assets(output)
    write_json(output / "data" / "sessions.json", records)
    for lang, filename in LANG_FILES.items():
        (output / filename).write_text(render_index(records, lang), encoding="utf-8")
    for record in records:
        target = output / str(record["href"])
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_session(record), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a local Codex Bookshelf HTML library.")
    parser.add_argument("--output", help="Output directory")
    parser.add_argument("--demo", action="store_true", help="Use bundled demo sessions")
    args = parser.parse_args()

    config = load_config()
    records = load_sessions(config, args.demo)
    target = output_root(config, args.output)
    build(target, records)
    print(f"Codex Bookshelf built: {target}")
    print(f"Sessions: {len(records)}")
    print(f"Open: {target / 'index.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
