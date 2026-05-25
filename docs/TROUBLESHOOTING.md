# Troubleshooting

## Bookshelf Does Not Open

Run the bridge directly from the repository root:

```powershell
python tools/bookshelf_bridge.py --build --open
```

If Python is missing, install Python 3.11 or newer and retry.

## Port Is Busy

Bookshelf defaults to `127.0.0.1:8765`. If that port is busy, choose another:

```powershell
python tools/bookshelf_bridge.py --build --open --port 8770
```

The bridge also scans nearby ports when the default is unavailable.

## Codex CLI Missing

Bookshelf can still prepare context packs when Codex CLI is missing.

The bridge reports this as:

```text
codex_status: missing
mode: copy-prompt
```

In this mode, copy the prepared prompt into Codex manually, or install/sign in to Codex Desktop/CLI and restart the bridge.

## Plugin Prompt Does Nothing

Run the plugin script directly:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "plugins\codex-bookshelf\scripts\update_open_bookshelf.ps1"
```

If that fails, the error usually points to one of three causes:

- Python is not on `PATH`.
- The plugin folder was moved without the repository root.
- The local marketplace points to the wrong folder.

## Older Or Archived Sessions Are Missing

Bookshelf imports every `.jsonl` file under the configured `session_roots`.

Create or update the local config first:

```powershell
python tools/first_start.py
```

Add every Codex session/archive/history folder when prompted. Then launch:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "plugins\codex-bookshelf\scripts\update_open_bookshelf.ps1"
```

Use demo mode only when you explicitly want bundled public-safe data:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "plugins\codex-bookshelf\scripts\update_open_bookshelf.ps1" -Demo
```

## Generated Files Should Not Be Committed

Generated data should stay local:

- `bookshelf-output/`
- `data/`
- `library/`
- `exports/`
- `logs/`
- `codex-bookshelf.config.json`

These paths are ignored by Git in the beta scaffold.
