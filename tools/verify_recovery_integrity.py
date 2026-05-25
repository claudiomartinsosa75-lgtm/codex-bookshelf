#!/usr/bin/env python3
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import bookshelf_bridge
import bookshelf_build
import bookshelf_search


TAIL_SENTINEL = "CB_RECOVERY_TAIL_SENTINEL_9f7c2b"
MIDDLE_SENTINEL = "CB_RECOVERY_MIDDLE_SENTINEL_41aa03"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows), encoding="utf-8")


def main() -> int:
    fake_secret = "sk-" + "proj-" + "testsecret1234567890"
    fake_env = "OPENAI" + "_API" + "_KEY=" + fake_secret
    long_user = "Start of recovered transcript. " + ("long-content " * 800) + f" {MIDDLE_SENTINEL} " + ("more-content " * 800) + f" {TAIL_SENTINEL} {fake_env}"
    assistant = "Assistant answer that should also be imported."

    with tempfile.TemporaryDirectory(prefix="cb-recovery-verify-") as tmp:
        tmp_path = Path(tmp)
        source = tmp_path / "session.jsonl"
        output = tmp_path / "bookshelf-output"
        write_jsonl(
            source,
            [
                {
                    "type": "session_meta",
                    "payload": {
                        "id": "verify-long-transcript",
                        "timestamp": "2026-05-25T08:00:00Z",
                        "cwd": str(tmp_path / "project"),
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "user",
                        "content": [{"type": "input_text", "text": long_user}],
                    },
                },
                {
                    "type": "response_item",
                    "payload": {
                        "type": "message",
                        "role": "assistant",
                        "content": [{"type": "output_text", "text": assistant}],
                    },
                },
            ],
        )

        config = {
            "session_roots": [str(source)],
            "sync_roots": [],
            "output_root": str(output),
            "areas": [{"name": "Verification", "keywords": ["recovered", "sentinel"]}],
        }
        records = bookshelf_build.load_sessions(config, demo=False)
        if len(records) != 1:
            raise SystemExit(f"Expected 1 recovered record, found {len(records)}")

        record = records[0]
        conversation = record.get("conversation") or []
        joined = "\n".join(str(item.get("text") or "") for item in conversation if isinstance(item, dict))
        if TAIL_SENTINEL not in joined or MIDDLE_SENTINEL not in joined:
            raise SystemExit("Recovered conversation did not preserve full message content.")
        if fake_secret in joined or fake_env in joined:
            raise SystemExit("Secret-like text was not redacted from recovered conversation.")
        if record.get("message_count") != 2:
            raise SystemExit(f"Expected 2 messages, found {record.get('message_count')}")

        bookshelf_build.build(output, records)
        found = bookshelf_search.search(output, TAIL_SENTINEL, 5)
        if not found:
            raise SystemExit("Search did not index transcript content.")

        pack = bookshelf_bridge.build_context_pack(output, [record["id"]])
        if TAIL_SENTINEL not in (pack.get("markdown") or ""):
            raise SystemExit("Context pack did not include transcript content.")

    print("Recovery integrity check passed: full transcript stored, searched, context-packed, and secrets redacted.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
