# Codex Inside Bookshelf

## Strategic Position

Codex Bookshelf should not start by trying to replace Codex Desktop.

The public path is:

1. Plugin first: install Bookshelf inside Codex, use it to open/search/organize session memory, and make it easy to share.
2. Workbench next: open the standalone Bookshelf app when the user wants deeper memory navigation and Codex actions over selected context.

This keeps the entry point simple and viral while still preserving the larger idea: Codex running inside a memory cockpit.

## Feasibility

This is viable in two layers.

## Layer 1: Simple Local Bridge

Bookshelf can call `codex exec` from a local backend or desktop wrapper.

Proof of concept already works on Windows:

```powershell
codex exec -C "<your workspace>" --skip-git-repo-check -s read-only "Respond only with: BOOKSHELF_CODEX_OK"
```

It returned:

```text
BOOKSHELF_CODEX_OK
```

Use cases:

- Continue from this session.
- Summarize this session.
- Find related sessions.
- Turn this session into a task.
- Start a new Codex run with selected Bookshelf context.

Limitations:

- `codex exec` is non-interactive.
- Streaming UI needs process output parsing.
- A static HTML file cannot safely spawn local processes by itself.

## Layer 2: Codex App Server

Codex also exposes an experimental app-server protocol:

```powershell
codex app-server generate-json-schema --experimental --out experiments/codex-app-server-schema
```

The generated schema includes methods and objects for:

- `ThreadStart`
- `TurnStart`
- `ThreadRead`
- `ThreadResume`
- `ThreadList`
- `TurnCompletedNotification`
- `AgentMessageDeltaNotification`
- `CommandExecOutputDeltaNotification`

This suggests a richer client is possible: Bookshelf could become a desktop/webview client that talks to a local Codex app-server and renders a chat panel beside the library.

## Recommended Product Architecture

Use two linked surfaces:

- Codex plugin for discovery, quick commands, and opening the app.
- Bookshelf workbench for memory-heavy workflows.

For the workbench, use a desktop wrapper when needed:

- Tauri, Electron, or WebView2.
- Left pane: Bookshelf library.
- Center pane: session card and evidence.
- Right pane: Codex chat/action panel.
- Local backend: starts Codex through `codex exec` first, then graduates to `app-server` when stable.

## Safety Model

- Static demo remains read-only.
- Local execution requires explicit user action.
- Dangerous runs must show the permission mode clearly.
- Public version should default to read-only actions first.

## Private Prototype Status

The private prototype now has a working local bridge shape:

- serves Bookshelf at `http://127.0.0.1:8765/index.html`;
- exposes `/api/health`, `/api/search`, `/api/related`, `/api/context`, `/api/ask-context`, and `/api/continue`;
- launches explicit Codex calls through `codex exec`;
- defaults the Codex side to read-only style actions;
- supports selecting multiple sessions and turning them into a Markdown context pack.

The public version should reimplement this generically, without private paths, private session data, or personal area names.

## Public Prototype Command

The public scaffold now includes the generic version of that shape:

```powershell
python tools/first_start.py --yes
python tools/bookshelf_bridge.py --build --demo --open
```

This builds `bookshelf-output`, serves it locally, and enables context-pack actions against synthetic demo sessions.

## Product Position

Codex Bookshelf should not merely run inside Codex. It can become a memory workbench for Codex:

- browse past work;
- select context;
- continue with Codex;
- save outputs back into the library.

## Workbench Modes

The workbench should support two complementary modes:

- `Full cockpit`: Bookshelf uses the local bridge to call Codex and render the answer inside Bookshelf.
- `Codex holder`: Bookshelf prepares a clean prompt/context package so the user can continue inside Codex.

This keeps the advanced path honest while the deeper Codex integration matures.

## Final UX Direction

The end state should feel closer to:

> Codex as the main workspace, with Codex Bookshelf as the left memory sidebar.

That is different from a small "ask about conversations" widget. The ask/context actions are stepping stones toward a full workbench where CB continuously supplies memory beside the Codex conversation.

## Local Artifacts

The workbench should preserve useful outputs locally:

- selected context packs;
- Codex responses;
- handoff prompts;
- future decisions or task summaries.

The public prototype writes these under the generated `bookshelf-output/exports` folder. That folder is ignored by Git.

The UI should expose artifacts as first-class working material:

- open the Markdown artifact;
- copy it;
- reuse it in the composer;
- save the current response as a decision, task, or prompt.
