---
name: codex-bookshelf
description: Use when the user asks to open, update, inspect, search, improve, publish, or troubleshoot Codex Bookshelf, a local HTML library of Codex sessions.
---

# Codex Bookshelf

Codex Bookshelf is a local-first visual library for Codex session history. It should be privacy-preserving by default and must not publish or transmit session data unless the user explicitly chooses to export something.

Product line:

- Phase 1, skill/plugin inside Codex: use Codex Bookshelf from the current Codex Desktop conversation for discovery, recovery, search, quick organization, and context packaging.
- Phase 2, workbench / own console: use the standalone Bookshelf app as the memory cockpit where selected sessions become context for Codex actions.
- Do not present this as ready for public release until plugin, workbench, bridge, demo, and docs are tested together.

## Expected Workflows

- `Open my Bookshelf`: update the local session index and open the generated HTML library.
- `Search my Codex session library`: search past Codex sessions by text, area, project, or metadata.
- `Organize recent sessions`: review recent sessions and suggest area/project cleanup.
- `Recover my Codex history`: import every configured local Codex session/archive/history folder and report what was found.
- `Set up Bookshelf on this computer`: configure a one-computer install that imports local Codex history and keeps all data local.
- `Set up Bookshelf across my computers`: configure a multi-computer install with one private Bookshelf Hub folder and one device name per computer.
- `Create context pack`: package selected prior work so the current Codex thread can continue from it.
- `Prepare Bookshelf for publishing`: maintainer workflow for improving the product scaffold without including private data. Keep this documented, not necessarily exposed as a default composer prompt.
- `Codex inside Bookshelf`: use a local-only Action Bridge to turn selected sessions into context packs and run explicit read-only Codex actions.

## Install Modes

Always distinguish the user's install mode before giving setup advice:

- One computer: import local Codex history from this machine, optionally add extra archive/history folders, build local output, and keep everything on this device.
- Several computers: do the one-computer setup on each machine, then add a private Bookshelf Hub folder in the user's chosen storage layer and export each device into `devices/<device-name>/sessions.json`.

Do not assume the storage layer. The hub can be Google Drive, OneDrive, Dropbox, Syncthing, NAS, or any private synced folder.

For multi-computer setup:

- ask for or infer a stable device name such as `laptop`, `desktop`, or `studio-pc`;
- keep each computer's raw Codex `.jsonl` archive local;
- export only the generated Bookshelf session index to the hub;
- warn that beta hub exports are private conversation data and are not encrypted yet;
- use `tools/bookshelf_sync.py export`, `list`, and `install-task` for guided setup.

## Local Commands

From the repository root:

```powershell
python tools/bookshelf_bridge.py --build --open
```

Phase-1 in-Codex helper:

```powershell
python tools/bookshelf_skill.py recover
python tools/bookshelf_skill.py search "pricing" --build
python tools/bookshelf_skill.py context --query "pricing" --question "What should we do next?"
```

The plugin script wraps the same command:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "plugins\codex-bookshelf\scripts\update_open_bookshelf.ps1"
```

When invoked from Codex Desktop, prefer the plugin script. It starts Bookshelf in a separate local process so the Codex turn can finish normally.

Options:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "plugins\codex-bookshelf\scripts\update_open_bookshelf.ps1" -Port 8765
powershell -NoProfile -ExecutionPolicy Bypass -File "plugins\codex-bookshelf\scripts\update_open_bookshelf.ps1" -Demo
```

By default, import the user's configured Codex history, including archived and historical local `.jsonl` sessions. Use `-Demo` only for public preview.

Multi-computer helper commands:

```powershell
python tools/bookshelf_sync.py export --hub "D:\Bookshelf Hub" --device laptop
python tools/bookshelf_sync.py list --hub "D:\Bookshelf Hub"
python tools/bookshelf_sync.py install-task --hub "D:\Bookshelf Hub" --device laptop --task-name CodexBookshelfExport
```

## Public-Safe Rules

- Never assume any private Drive paths exist.
- Never include private session data in the public package.
- Prefer a first-run config file for session roots, output roots, and area definitions.
- Keep raw Markdown as a technical view; user-facing links should open readable HTML pages.
- Keep skill/plugin and workbench responsibilities distinct: skill/plugin for in-Codex recovery, search, organization, and handoff; workbench for deep memory/Codex workflows.
