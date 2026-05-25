#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
import socket
import subprocess
import sys
import time
import webbrowser
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse
from urllib.request import urlopen

import bookshelf_build
import bookshelf_search


HOST = "127.0.0.1"
PORT = 8765
MAX_CONTEXT_TRANSCRIPT_CHARS = 50000


def load_records(root: Path) -> list[dict]:
    return bookshelf_search.load_sessions(root)


def compact(value: object, limit: int = 1400) -> str:
    if isinstance(value, list):
        text = "\n".join(str(item) for item in value)
    else:
        text = str(value or "")
    text = " ".join(text.split())
    return text[:limit].rstrip()


def find_record(root: Path, session_id: str) -> dict | None:
    for record in load_records(root):
        if str(record.get("id")) == session_id:
            return record
    return None


def record_context(record: dict) -> dict:
    transcript = []
    for item in record.get("conversation") or []:
        if isinstance(item, dict) and item.get("text"):
            transcript.append(f"{item.get('role', 'message')}: {item.get('text')}")
    return {
        "id": record.get("id"),
        "title": record.get("title"),
        "area": record.get("area"),
        "project": record.get("project"),
        "date": record.get("updated_at"),
        "summary": compact(record.get("summary"), 1200),
        "first_prompt": compact(record.get("first_prompt"), 1200),
        "last_user_message": compact(record.get("last_user_message"), 1200),
        "last_assistant_message": compact(record.get("last_assistant_message"), 1600),
        "transcript_excerpt": compact(transcript, MAX_CONTEXT_TRANSCRIPT_CHARS),
        "paths": (record.get("paths") or [])[:12],
        "href": record.get("href"),
    }


def build_context_pack(root: Path, session_ids: list[str]) -> dict:
    seen = set()
    records = []
    for session_id in session_ids:
        if session_id in seen:
            continue
        seen.add(session_id)
        record = find_record(root, session_id)
        if record:
            records.append(record_context(record))
        if len(records) >= 12:
            break

    lines = ["# Codex Bookshelf context pack", "", f"Selected sessions: {len(records)}", ""]
    for index, record in enumerate(records, 1):
        lines.extend([
            f"## {index}. {record['title']}",
            f"- ID: {record['id']}",
            f"- Area/project: {record['area']} / {record['project']}",
            f"- Date: {record['date']}",
            f"- Page: {record['href']}",
            "",
            "Summary:",
            record["summary"] or "No summary.",
            "",
            "First prompt:",
            record["first_prompt"] or "No first prompt.",
            "",
            "Last user message:",
            record["last_user_message"] or "No last user message.",
            "",
            "Last assistant message:",
            record["last_assistant_message"] or "No last assistant message.",
            "",
            "Transcript excerpt:",
            record["transcript_excerpt"] or "No transcript excerpt.",
            "",
        ])
        if record["paths"]:
            lines.append("Paths:")
            lines.extend(f"- {path}" for path in record["paths"])
            lines.append("")

    return {"ok": True, "count": len(records), "records": records, "markdown": "\n".join(lines).strip()}


def build_prompt(context_pack: dict, question: str) -> str:
    question = compact(question, 1800) or "Summarize this selected context and suggest the next steps."
    return f"""You are Codex working inside Codex Bookshelf, a local memory workbench.

Use only the selected context below. Do not modify files or run actions. If information is missing, say so.

Question:
{question}

Answer with:
1. facts recovered from the selected sessions;
2. decisions or likely direction;
3. concrete next steps.

Selected context:
{context_pack.get("markdown") or ""}
"""


def resolve_codex() -> str | None:
    candidates = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "OpenAI" / "Codex" / "bin" / "codex.exe",
        Path(sys.executable).with_name("codex.exe"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return shutil_which("codex")


def shutil_which(name: str) -> str | None:
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        candidate = Path(folder) / name
        if candidate.exists():
            return str(candidate)
        if os.name == "nt":
            exe = Path(folder) / f"{name}.exe"
            if exe.exists():
                return str(exe)
    return None


def run_codex(root: Path, prompt: str, timeout: int) -> dict:
    codex = resolve_codex()
    if not codex:
        return {
            "ok": False,
            "prompt": prompt,
            "error": "Codex CLI not found.",
            "hint": "Copy the prepared prompt into Codex, or install/sign in to Codex CLI/Desktop so the bridge can run read-only actions.",
            "mode": "copy-prompt",
        }
    started = time.time()
    try:
        completed = subprocess.run(
            [codex, "exec", "-C", str(root), "--skip-git-repo-check", "--ephemeral", "-s", "read-only", prompt],
            text=True,
            capture_output=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"Codex timed out after {timeout} seconds.", "prompt": prompt}
    output = clean_codex_output(completed.stdout.strip()) or clean_codex_output(completed.stderr.strip())
    return {"ok": completed.returncode == 0, "returncode": completed.returncode, "output": output, "elapsed_seconds": round(time.time() - started, 1), "prompt": prompt}


def codex_status_payload(codex: str | None) -> dict:
    return {
        "codex_found": bool(codex),
        "codex_path": codex,
        "mode": "read-only" if codex else "copy-prompt",
        "codex_status": "ready" if codex else "missing",
        "codex_hint": (
            "Codex CLI is available. Bookshelf will run selected context through read-only Codex actions."
            if codex
            else "Codex CLI was not found. Bookshelf can still prepare context packs and prompts for manual handoff."
        ),
    }


def clean_codex_output(text: str) -> str:
    lines = []
    skip_next = False
    for line in text.splitlines():
        stripped = line.strip()
        if skip_next:
            skip_next = False
            continue
        if stripped.startswith("CORRECTO: el proceso con PID"):
            skip_next = True
            continue
        if stripped.startswith("SUCCESS: The process with PID"):
            skip_next = True
            continue
        lines.append(line)
    return "\n".join(lines).strip()


def related_rows(root: Path, session_id: str, limit: int) -> list[dict]:
    source = find_record(root, session_id)
    if not source:
        return []
    query = " ".join(str(source.get(key) or "") for key in ["title", "project", "summary"])
    rows = [row for row in bookshelf_search.search(root, query, limit + 1) if row.get("id") != session_id]
    return rows[:limit]


def artifact_slug(value: object) -> str:
    text = str(value or "artifact").lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text[:60] or "artifact"


def exports_root(root: Path) -> Path:
    target = root / "exports"
    target.mkdir(parents=True, exist_ok=True)
    return target


def workbench_root(root: Path) -> Path:
    target = root / "workbench"
    target.mkdir(parents=True, exist_ok=True)
    return target


def threads_path(root: Path) -> Path:
    return workbench_root(root) / "threads.json"


def load_threads(root: Path) -> dict:
    path = threads_path(root)
    if not path.exists():
        return {"threads": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"threads": []}
    if not isinstance(data, dict) or not isinstance(data.get("threads"), list):
        return {"threads": []}
    return data


def save_threads(root: Path, data: dict) -> None:
    threads_path(root).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def append_thread_turn(root: Path, thread_id: str, role: str, content: str, metadata: dict | None = None) -> dict:
    now = datetime.now(timezone.utc).isoformat()
    safe_id = artifact_slug(thread_id or f"thread-{now}")[:80]
    data = load_threads(root)
    thread = next((item for item in data["threads"] if item.get("id") == safe_id), None)
    if not thread:
        thread = {"id": safe_id, "title": "Bookshelf workbench thread", "created_at": now, "updated_at": now, "turns": []}
        data["threads"].insert(0, thread)
    thread["updated_at"] = now
    if metadata and metadata.get("title"):
        thread["title"] = str(metadata["title"])[:120]
    thread.setdefault("turns", []).append({
        "role": role,
        "content": content or "",
        "created_at": now,
        "metadata": metadata or {},
    })
    thread["turns"] = thread["turns"][-80:]
    save_threads(root, data)
    return thread


def list_threads(root: Path, limit: int = 20) -> list[dict]:
    data = load_threads(root)
    rows = []
    for thread in data.get("threads", [])[:limit]:
        rows.append({
            "id": thread.get("id"),
            "title": thread.get("title"),
            "created_at": thread.get("created_at"),
            "updated_at": thread.get("updated_at"),
            "turn_count": len(thread.get("turns") or []),
        })
    return rows


def save_artifact(root: Path, kind: str, title: str, content: str, metadata: dict | None = None) -> dict:
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%d-%H%M%S")
    safe_kind = artifact_slug(kind)
    safe_title = artifact_slug(title)
    base = f"{stamp}-{safe_kind}-{safe_title}"
    folder = exports_root(root)
    md_path = folder / f"{base}.md"
    json_path = folder / f"{base}.json"
    payload = {
        "kind": kind,
        "title": title,
        "created_at": now.isoformat(),
        "content": content,
        "metadata": metadata or {},
        "markdown": str(md_path.relative_to(root)).replace("\\", "/"),
        "json": str(json_path.relative_to(root)).replace("\\", "/"),
    }
    heading = f"# {title}\n\n"
    md_path.write_text(heading + (content or ""), encoding="utf-8")
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def list_artifacts(root: Path, limit: int = 20) -> list[dict]:
    folder = exports_root(root)
    rows = []
    for path in sorted(folder.glob("*.json"), key=lambda item: item.stat().st_mtime, reverse=True)[:limit]:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        rows.append({
            "kind": payload.get("kind"),
            "title": payload.get("title"),
            "created_at": payload.get("created_at"),
            "markdown": payload.get("markdown"),
            "json": payload.get("json"),
        })
    return rows


class Handler(BaseHTTPRequestHandler):
    root: Path
    timeout: int

    def log_message(self, format: str, *args: object) -> None:
        return

    def send_json(self, payload: object, status: HTTPStatus = HTTPStatus.OK) -> None:
        data = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            codex = resolve_codex()
            self.send_json({
                "ok": True,
                "name": "Codex Bookshelf Bridge",
                "root": str(self.root),
                "timeout_seconds": self.timeout,
                **codex_status_payload(codex),
            })
            return
        if parsed.path == "/api/status":
            codex = resolve_codex()
            self.send_json({
                "ok": True,
                "bridge": "online",
                "root": str(self.root),
                "timeout_seconds": self.timeout,
                "artifacts": list_artifacts(self.root, 6),
                "threads": list_threads(self.root, 6),
                **codex_status_payload(codex),
            })
            return
        if parsed.path == "/api/related":
            params = parse_qs(parsed.query)
            rows = related_rows(self.root, params.get("session_id", [""])[0], int(params.get("limit", ["5"])[0]))
            self.send_json({"ok": True, "rows": rows})
            return
        if parsed.path == "/api/artifacts":
            params = parse_qs(parsed.query)
            limit = int(params.get("limit", ["20"])[0])
            self.send_json({"ok": True, "rows": list_artifacts(self.root, limit)})
            return
        if parsed.path == "/api/threads":
            params = parse_qs(parsed.query)
            limit = int(params.get("limit", ["20"])[0])
            self.send_json({"ok": True, "rows": list_threads(self.root, limit)})
            return
        self.serve_static(parsed.path)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length") or "0")
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        except json.JSONDecodeError:
            self.send_json({"ok": False, "error": "Invalid JSON"}, HTTPStatus.BAD_REQUEST)
            return
        parsed = urlparse(self.path)
        if parsed.path == "/api/context":
            context_pack = build_context_pack(self.root, payload.get("session_ids") or [])
            if payload.get("save"):
                artifact = save_artifact(
                    self.root,
                    "context-pack",
                    str(payload.get("title") or "Bookshelf context pack"),
                    context_pack.get("markdown") or "",
                    {"session_ids": payload.get("session_ids") or []},
                )
                context_pack["artifact"] = artifact
            self.send_json(context_pack)
            return
        if parsed.path == "/api/ask-context":
            context_pack = build_context_pack(self.root, payload.get("session_ids") or [])
            prompt = build_prompt(context_pack, str(payload.get("question") or ""))
            thread_id = str(payload.get("thread_id") or "")
            if thread_id:
                append_thread_turn(
                    self.root,
                    thread_id,
                    "user",
                    str(payload.get("question") or ""),
                    {"session_ids": payload.get("session_ids") or [], "title": str(payload.get("title") or "Bookshelf workbench thread")},
                )
            result = run_codex(self.root, prompt, self.timeout)
            if thread_id:
                append_thread_turn(
                    self.root,
                    thread_id,
                    "assistant",
                    result.get("output") or result.get("prompt") or result.get("error") or "",
                    {"ok": result.get("ok"), "returncode": result.get("returncode")},
                )
            if payload.get("save"):
                artifact = save_artifact(
                    self.root,
                    "codex-response",
                    str(payload.get("question") or "Codex response"),
                    result.get("output") or result.get("prompt") or result.get("error") or "",
                    {
                        "session_ids": payload.get("session_ids") or [],
                        "question": payload.get("question") or "",
                        "ok": result.get("ok"),
                    },
                )
                result["artifact"] = artifact
            self.send_json(result)
            return
        if parsed.path == "/api/continue":
            record = find_record(self.root, str(payload.get("session_id") or ""))
            if not record:
                self.send_json({"ok": False, "error": "Session not found"}, HTTPStatus.NOT_FOUND)
                return
            context_pack = build_context_pack(self.root, [str(record.get("id"))])
            prompt = build_prompt(context_pack, "Continue from this session. Recover context, decisions, and next steps.")
            result = run_codex(self.root, prompt, self.timeout)
            if payload.get("save"):
                artifact = save_artifact(
                    self.root,
                    "codex-response",
                    f"Continue {record.get('title')}",
                    result.get("output") or result.get("prompt") or result.get("error") or "",
                    {"session_ids": [record.get("id")], "question": "Continue from this session", "ok": result.get("ok")},
                )
                result["artifact"] = artifact
            self.send_json(result)
            return
        if parsed.path == "/api/save-artifact":
            artifact = save_artifact(
                self.root,
                str(payload.get("kind") or "note"),
                str(payload.get("title") or "Bookshelf artifact"),
                str(payload.get("content") or ""),
                payload.get("metadata") if isinstance(payload.get("metadata"), dict) else {},
            )
            self.send_json({"ok": True, "artifact": artifact})
            return
        self.send_json({"ok": False, "error": "Unknown endpoint"}, HTTPStatus.NOT_FOUND)

    def serve_static(self, request_path: str) -> None:
        clean = unquote(request_path).lstrip("/") or "index.html"
        target = (self.root / clean).resolve()
        if not str(target).startswith(str(self.root.resolve())) or not target.exists() or target.is_dir():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        data = target.read_bytes()
        mime = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def port_open(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.25)
        return sock.connect_ex((host, port)) == 0


def bridge_healthy(host: str, port: int) -> bool:
    try:
        with urlopen(f"http://{host}:{port}/api/health", timeout=1) as response:
            data = json.loads(response.read().decode("utf-8"))
            return data.get("name") == "Codex Bookshelf Bridge"
    except Exception:
        return False


def choose_port(host: str, preferred: int) -> int:
    if not port_open(host, preferred) or bridge_healthy(host, preferred):
        return preferred
    for port in range(preferred + 1, preferred + 20):
        if not port_open(host, port):
            return port
    raise SystemExit("No local port is available for Codex Bookshelf.")


def open_app(host: str, port: int) -> None:
    webbrowser.open(f"http://{host}:{port}/index.html")


def main() -> int:
    parser = argparse.ArgumentParser(description="Serve Codex Bookshelf with a local Action Bridge.")
    parser.add_argument("--host", default=HOST)
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--root", help="Generated Bookshelf output root")
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--open", action="store_true")
    parser.add_argument("--codex-timeout", type=int, default=90)
    args = parser.parse_args()

    config = bookshelf_build.load_config()
    root = Path(args.root).resolve() if args.root else bookshelf_build.output_root(config, None)
    if args.build or not (root / "data" / "sessions.json").exists():
        records = bookshelf_build.load_sessions(config, args.demo)
        bookshelf_build.build(root, records)

    port = choose_port(args.host, args.port)
    if port_open(args.host, port) and bridge_healthy(args.host, port):
        if args.open:
            open_app(args.host, port)
        print(f"Codex Bookshelf Bridge already running: http://{args.host}:{port}/index.html")
        return 0

    Handler.root = root
    Handler.timeout = args.codex_timeout
    server = ThreadingHTTPServer((args.host, port), Handler)
    if args.open:
        open_app(args.host, port)
    print(f"Codex Bookshelf Bridge running: http://{args.host}:{port}/index.html")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
