# Install Codex Bookshelf

## 1. First Start

Run:

```powershell
python tools/first_start.py
```

The script asks for:

- Codex session folder.
- Additional Codex archive/history folders.
- Bookshelf output folder.
- User-defined areas.
- Optional keywords per area.

It writes:

```text
codex-bookshelf.config.json
```

For a non-interactive local setup, run:

```powershell
python tools/first_start.py --yes
python tools/bookshelf_bridge.py --build --open
```

The default install imports every `.jsonl` Codex conversation found under the configured session roots, including archived and historical conversations that still exist in the local Codex archive. Use demo mode only for a public-safe preview:

```powershell
python tools/bookshelf_bridge.py --build --demo --open
```

See [SESSION_RECOVERY.md](SESSION_RECOVERY.md) for the recovery contract.

For several computers, see [MULTI_COMPUTER_SETUP.md](MULTI_COMPUTER_SETUP.md).

## 2. Add Marketplace In Codex Desktop

Open:

```text
Complementos > Agregar mas
```

Use this repository folder as the marketplace origin.

Leave `Referencia de Git` as `main`.

Leave `Rutas dispersas` empty.

## 3. Install Plugin

Search for:

```text
Codex Bookshelf
```

Click `+`.

The composer should offer:

- `Open my Bookshelf`
- `Search my Codex session library`
- `Organize recent sessions`

See [PLUGIN_FIRST.md](PLUGIN_FIRST.md) for the product rationale and first-run flow.

If something does not open or Codex CLI is missing, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

## 4. Generated Data

Generated data should stay out of Git:

- `data/`
- `library/`
- `exports/`
- `logs/`
- `*.local.json`

## 5. Local Bridge

The local bridge serves the generated app and enables explicit context actions:

```powershell
python tools/bookshelf_bridge.py --build --demo --open
```

It opens a local URL such as:

```text
http://127.0.0.1:8765/index.html
```

If that port is already busy, Bookshelf picks the next available local port.

## 6. Artifacts

When the local bridge is running, Bookshelf can save context packs and Codex responses as local files:

```text
bookshelf-output/exports/
```

Generated artifacts are ignored by Git.

Artifact types currently supported:

- `context-pack`
- `codex-response`
- `decision`
- `task`
- `prompt`
