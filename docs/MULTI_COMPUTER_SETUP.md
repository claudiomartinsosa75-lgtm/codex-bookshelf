# Multi-Computer Setup

Codex Bookshelf should support users who work across several computers.

The goal is simple: each computer imports its own local Codex history, then exports a Bookshelf session index into a shared hub folder. Other computers can read that hub and show the combined memory library.

This is an install mode, not a separate product. The skill/plugin should ask whether the user is setting up one computer or several computers and guide the right path from the start.

## Recommended Model

Use one shared folder as the Bookshelf hub:

```text
Bookshelf Hub/
  devices/
    laptop/
      sessions.json
      manifest.json
    desktop/
      sessions.json
      manifest.json
    tablet/
      sessions.json
      manifest.json
```

The hub can live in Google Drive, OneDrive, Dropbox, Syncthing, a NAS, or any other folder-sync tool.

Important: synced `sessions.json` files contain private conversation data. Treat the hub as private.

## Choosing The Cloud/Storage Layer

Codex Bookshelf should not depend on one cloud vendor.

Recommended beta options:

- **Google Drive / OneDrive / Dropbox**: easiest for most users; good enough for one-person multi-computer sync.
- **Syncthing**: best local-first option for users who do not want cloud storage.
- **NAS/shared folder**: good for office or home network setups.

Avoid putting the hub in a public/shared folder. The beta export is not encrypted yet.

## On Each Computer

1. Install Codex Bookshelf.
2. Run first start:

```powershell
python tools/first_start.py
```

3. Add the local Codex session archive and any extra archive/history folders.
4. Build the local library:

```powershell
python tools/bookshelf_build.py
```

5. Export this computer into the shared hub:

```powershell
python tools/bookshelf_sync.py export --hub "D:\Bookshelf Hub" --device laptop
```

Use a different `--device` name on each computer.

## Reading Other Computers

Add the shared hub to `codex-bookshelf.config.json`:

```json
{
  "sync_roots": [
    "D:\\Bookshelf Hub"
  ]
}
```

Then rebuild:

```powershell
python tools/bookshelf_build.py
```

Bookshelf will merge:

- local `.jsonl` Codex conversations from `session_roots`;
- exported `sessions.json` files from every device under the shared hub.

Local records win when the same session ID appears more than once.

## Listing Hub Devices

```powershell
python tools/bookshelf_sync.py list --hub "D:\Bookshelf Hub"
```

## Update Routine

When finishing work on a computer:

```powershell
python tools/bookshelf_build.py
python tools/bookshelf_sync.py export --hub "D:\Bookshelf Hub" --device laptop
```

When starting work on another computer:

```powershell
python tools/bookshelf_build.py
python tools/bookshelf_bridge.py --build --open
```

## Automatic Export On Windows

Generate a scheduled-task installer:

```powershell
python tools/bookshelf_sync.py install-task --hub "D:\Bookshelf Hub" --device laptop --task-name CodexBookshelfExport
```

This writes two files in the repository:

- `CodexBookshelfExport.export.cmd`
- `CodexBookshelfExport.install.ps1`

Review the files, then run the installer script in PowerShell:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File ".\CodexBookshelfExport.install.ps1"
```

The default task exports once per day at 18:00. The beta keeps this explicit so users can inspect what will run before registering it.

## Future Upgrade Path

This beta uses file-based exchange. Later versions can add:

- one-click hub setup;
- automatic scheduled export;
- startup/login export;
- conflict reports;
- device freshness badges;
- encrypted hub exports;
- per-project sync filters.
