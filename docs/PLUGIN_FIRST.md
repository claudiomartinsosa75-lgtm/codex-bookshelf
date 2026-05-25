# Skill/Plugin First

Codex Bookshelf should be tried from Codex first, inside the same console where the user already works.

This is phase 1: a Codex-native skill/plugin that recovers, searches, organizes, and packages prior work without forcing the user into a separate console.

Phase 2 is the standalone Bookshelf workbench / own console.

The plugin is intentionally small:

- `Open my Bookshelf` starts the local Bookshelf app.
- `Search my Codex session library` helps recover prior work.
- `Organize recent sessions` helps clean up areas and projects.

The skill/plugin does not try to embed a full custom sidebar inside Codex Desktop. Its job is entry and handoff: make Bookshelf useful where the user already is.

The phase-1 experience should work even when the phase-2 workbench launcher still needs polish:

- import all local Codex session history;
- search and summarize prior work;
- produce context packs for the current Codex thread;
- open the workbench only when deeper browsing is needed.

The public release should present the plugin as the simple entrance to the larger Bookshelf workbench.

## Local Marketplace Install

In Codex Desktop:

1. Open `Complementos`.
2. Choose `Agregar mas`.
3. Set `Origen` to this repository folder.
4. Leave `Referencia de Git` as `main`.
5. Leave `Rutas dispersas` empty.
6. Install `Codex Bookshelf`.

The repository includes both marketplace metadata locations:

- `marketplace.json`
- `.agents/plugins/marketplace.json`

This makes the local path install forgiving across Codex Desktop marketplace variants.

## First Run

From Codex, choose the `Open my Bookshelf` prompt when you want the workbench.

Equivalent command:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "plugins\codex-bookshelf\scripts\update_open_bookshelf.ps1"
```

The script starts the local Bookshelf bridge in a separate process and opens the app. It should not block the Codex conversation.

For phase 1, the more important test is that CB remains useful inside Codex even before the separate app is opened.

Useful options:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "plugins\codex-bookshelf\scripts\update_open_bookshelf.ps1" -Port 8765
powershell -NoProfile -ExecutionPolicy Bypass -File "plugins\codex-bookshelf\scripts\update_open_bookshelf.ps1" -Demo
```

By default the script creates a local config if needed and imports real Codex history from the configured session roots. `-Demo` is for public preview with bundled data.

## Phase 2 Advanced Path

Once the user has tried Bookshelf through the plugin, the standalone app becomes the advanced workbench:

- select sessions;
- copy or create context packs;
- ask Codex about selected context;
- later, run a richer Codex panel inside Bookshelf.

## Release Position

Do not rush this as a plugin-only launch.

The complete product should be tested privately first, then released as one coherent package:

- plugin entry inside Codex;
- standalone memory cockpit;
- local bridge;
- demo data;
- clear privacy model.
