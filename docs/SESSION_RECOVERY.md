# Session Recovery Contract

Codex Bookshelf exists to recover previous Codex work. Importing prior conversations is not an optional later task; it is part of installation.

## Installation Requirement

On first start, Bookshelf must:

- Create a local config if one does not exist.
- Detect the default Codex session archive at `~/.codex/sessions`.
- Allow the user to add extra archive/history folders.
- Import every readable `.jsonl` conversation under the configured roots.
- Include active, archived, renamed, and historical local conversations when their source files exist.
- Use `~/.codex/session_index.jsonl` when available to recover human thread names.
- Build searchable cards and per-session HTML pages from the imported conversations.

Demo data is only for public preview. It must not be the default user install path.

## Install Mode

The first-run flow must support two cases:

- One computer: recover this machine's local Codex history and keep the library local.
- Several computers: recover each machine locally, then exchange generated session indexes through a private Bookshelf Hub folder.

The multi-computer mode must not replace local recovery. Each computer still imports its own local archive first; the hub only adds indexes exported by the other devices.

## What Counts As Recovered

A conversation is recovered when Bookshelf stores:

- Session ID.
- Human title when available.
- Updated date.
- Source file path.
- First prompt.
- Last user message.
- Last assistant message.
- Searchable summary text.
- Referenced file paths where detected.
- Tool names where detected.
- Imported user/assistant transcript.
- Full imported user/assistant message text in `conversation`, with common API-key/token patterns redacted.

## Verification

After first start:

```powershell
python tools/first_start.py --yes
python tools/bookshelf_build.py
```

The terminal should report a session count greater than zero when local Codex history exists.

Then inspect:

```text
bookshelf-output/data/sessions.json
```

Every imported record should include `source_path` and `message_count`.

Run the integrity check before outreach or release:

```powershell
python tools/verify_recovery_integrity.py
```

Expected result:

```text
Recovery integrity check passed: full transcript stored, searched, context-packed, and secrets redacted.
```

## Known Boundaries

- Bookshelf imports local session files. If a conversation is only in a remote account and no local `.jsonl` exists, it cannot be recovered by the local beta.
- Generated output can contain private conversation data and must remain out of Git.
- The public demo must use bundled synthetic data instead of a user's real archive.
- Multi-computer exchange is file-based in the beta. See `MULTI_COMPUTER_SETUP.md`.
