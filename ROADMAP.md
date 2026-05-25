# Roadmap

## Guiding Strategy

Codex Bookshelf is plugin-entry and workbench-complete.

- Plugin entry: make it easy to discover, install, and open from Codex Desktop.
- Workbench complete: make Bookshelf a tested memory cockpit where Codex can act on selected context.
- Release only when both parts work together.

## Milestone 1: Public-Safe Local Prototype

- Extract generic builder code from the private prototype.
- Replace hardcoded paths with a user config file.
- Add first-run onboarding for session root, output folder, and areas.
- Keep all generated session data out of Git.

## Milestone 2: Professional App Experience

- Keep the polished dashboard layout.
- Add persistent area/project management.
- Add better empty states, import status, and error reporting.
- Add portable icon, favicon, manifest, and screenshots.

## Milestone 3: Codex Plugin

- Keep the plugin visible as Codex Bookshelf, not as a private parent plugin.
- Add default prompts for open, search, and organize workflows.
- Add a deterministic local update/open script.
- Document marketplace installation.
- Treat the plugin as the public entry surface, not the whole product.

## Milestone 4: Action Bridge

- Add a local-only bridge for explicit user actions.
- Add session-level actions: continue with Codex, find related sessions, copy context.
- Add multi-select context packs.
- Default Codex calls to read-only mode.
- Document permissions and privacy boundaries.
- Keep this as the bridge between plugin discovery and the advanced Bookshelf workbench.

## Milestone 5: Bookshelf Workbench

- Add a three-pane memory cockpit: navigation, selected context, Codex actions. Done as first usable shell.
- Add a lightweight Codex terminal powered first by `codex exec`. Done in read-only mode.
- Save context packs, Codex outputs, and terminal transcripts as local artifacts.
- Keep selected memory and terminal history in local storage.
- Show live bridge/Codex status in the terminal title bar.
- Store workbench turns in `workbench/threads.json`.
- Explore app-server only after the protocol is stable enough.
- Evolve toward a Codex-like main workspace with CB as the left memory sidebar.

Night build, 2026-05-12:

- Embedded terminal replaced the earlier mock conversation.
- Ctrl+Enter runs the terminal prompt.
- `api/status` reports bridge, Codex path, execution mode, timeout, and recent artifacts.
- Persistent thread base validated: a test prompt created a 2-turn workbench thread.
- Next hard step: visible thread switcher and permission modes for suggested patches.

## Milestone 6: Release

- Add license. Done for `0.1.0-beta.1`.
- Add privacy notes. Done.
- Add demo data. Done.
- Add GitHub release checklist. Started in `docs/BETA_RELEASE_CHECKLIST.md`.
- Add short launch post and screenshots.

Release gate:

- Do not publish only the small plugin.
- Publish when the plugin, workbench, bridge, demo, and docs tell one complete story.
