# Workbench Target

The final advanced product is not only "ask Codex about selected conversations."

The target is a Codex-like workbench where Bookshelf becomes the memory sidebar.

## Target Layout

- Left sidebar: Codex Bookshelf memory.
  - Areas.
  - Projects.
  - Search.
  - Recent sessions.
  - Selected context.
- Main area: Codex conversation.
  - Composer.
  - Assistant responses.
  - Tool/activity stream.
  - Saved outputs.
- Right or lower panel, optional: artifacts and evidence.

In other words:

> Codex runs in the main workspace, while CB stays attached as the left memory rail.

## Current Prototype

The public scaffold now has a first version of this shell:

- CB memory rail on the left;
- embedded Codex terminal in the center;
- selected memory and artifacts available below or beside the terminal;
- local bridge status visible in the terminal title bar;
- transcript persistence in local storage;
- transcript export to artifacts;
- local workbench thread storage in `workbench/threads.json`;
- Ctrl+Enter execution from the terminal composer;
- read-only `codex exec` calls through the local bridge.

This is now a usable prototype, not only a static shell. It can run Codex from inside Bookshelf against selected session memory. The current safety boundary is read-only execution.

## Phases

1. Plugin entry: open/search/organize from Codex Desktop.
2. Local workbench: Bookshelf app with Codex actions through `codex exec`.
3. Codex-like shell: main conversation area plus CB memory sidebar.
4. App-server client, if stable: richer threads, streaming, and tool events.

## Next Build Steps

1. Turn the current local thread store into a visible thread switcher.
2. Add explicit permission modes: read-only, suggest patch, apply patch after confirmation.
3. Stream command activity into the terminal instead of waiting for the final response.
4. Attach saved artifacts back into new prompts as first-class context.
5. Package the workbench as a desktop app wrapper once the web prototype is stable.

## Product Promise

The simple product says:

> Start inside Codex and recover your memory.

The advanced product says:

> Work in a Codex cockpit that always has your memory at the side.
