# Phase 1 Beta Readiness

Phase 1 is the Codex-native skill/plugin experience. It must be useful before the standalone workbench is polished.

## Promise

Recover your Codex memory: find prior sessions, turn them into context, and continue work without uploading your private archive.

## Required User Flow

The user should be able to stay inside Codex and run:

1. `Recover my Codex history`
2. `Search my Codex session library`
3. `Create a context pack`
4. Continue the current Codex thread using recovered context.

Opening the standalone Bookshelf workbench is optional in phase 1.

## Maintainer Smoke Test

From the repository root:

```powershell
python tools/bookshelf_skill.py recover --json
python tools/bookshelf_skill.py search "pricing" --build --limit 3 --json
python tools/bookshelf_skill.py context --query "pricing" --limit 1 --question "What should we do next?"
```

Pass criteria:

- `recover` returns a session count.
- `search` returns compact records, not full transcripts.
- `context` returns a reusable prompt with selected context.
- No private data appears in public docs or demo assets.

## Beta Boundary

Phase 1 may ship while these remain beta/preview:

- standalone workbench launcher polish;
- embedded Codex-like own console;
- automated multi-computer freshness/conflict indicators;
- hosted sync or team accounts.

Phase 1 must not ship if:

- first-start recovery fails silently;
- local history import defaults to demo data;
- the user cannot tell what stays local;
- context packs expose more transcript than the user selected;
- the plugin prompts still lead with the workbench instead of recovery/search/context.

## Next Gate

Invite one external Codex-heavy tester only after the local marketplace install shows the three phase-1 prompts:

- `Recover my Codex history`
- `Search my Codex session library`
- `Create a context pack`
