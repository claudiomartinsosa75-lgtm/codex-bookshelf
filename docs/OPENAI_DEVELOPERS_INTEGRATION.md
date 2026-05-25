# OpenAI Developers Integration Plan

This note defines how Codex Bookshelf Pro should use OpenAI Platform capabilities without weakening the current local-first privacy model.

## Position

CB Pro should not require an OpenAI API key for its basic value:

- importing local Codex sessions;
- browsing/searching the local library;
- creating context packs;
- opening the workbench;
- using `codex exec` through the local bridge.

OpenAI Developers becomes relevant for optional advanced features:

- asking questions across selected sessions through a direct API call;
- generating structured summaries, decisions, and tasks from context packs;
- experimenting with Responses/Agents patterns separate from Codex Desktop;
- future plugin/app workflows that need explicit OpenAI Platform credentials.

## Privacy Rule

Default mode stays local-first. Do not upload private session history unless the user explicitly chooses an OpenAI-powered action and understands what context will be sent.

Any OpenAI-powered action should show:

- selected sessions or excerpts included;
- estimated content scope;
- model/action being used;
- where the output will be saved;
- whether the action uses a local Codex bridge or direct OpenAI API.

## Credential Rule

Never commit raw API keys. Never write a real key into this repository.

If a direct OpenAI API feature is implemented:

1. Use an environment variable such as `OPENAI_API_KEY`.
2. Provide `.env.example` only with placeholders.
3. Keep generated secrets in user-local config or OS credential storage.
4. Prefer the Codex/OpenAI Developers secure key creation flow when available.
5. Add startup checks that explain missing credentials without failing the whole app.

## Suggested Architecture

Keep three execution paths:

1. `holder` mode: CB prepares a clean prompt/context handoff for Codex.
2. `local-bridge` mode: CB calls local `codex exec` for read-only style actions.
3. `openai-api` mode: CB calls OpenAI API directly for explicit advanced actions.

The UI should make the active mode visible.

## Candidate Features

### Ask Selected Context

Input:
- selected sessions;
- optional user question;
- max excerpts/tokens;
- output type: answer, decision, task, prompt, handoff.

Output:
- concise answer with source session references;
- local artifact saved under `bookshelf-output/exports`;
- optional "reuse in Codex" prompt.

### Structured Memory Extraction

Input:
- selected session or folder.

Output:
- decisions;
- tasks;
- files touched;
- open questions;
- reusable project facts.

### Handoff Builder

Input:
- selected sessions and current objective.

Output:
- restart prompt for Codex;
- compact state summary;
- exact files/commands to inspect next.

## Implementation Checklist

- Add config flag for direct OpenAI API features, default disabled.
- Add `.env.example` with placeholder only if code starts reading `OPENAI_API_KEY`.
- Add clear UI labels for `holder`, `local-bridge`, and `openai-api`.
- Add a preflight check that reports missing API key gently.
- Add tests/demo fixtures that do not require a real API key.
- Document what content leaves the machine.

## Non-Goals For Now

- Do not replace Codex Desktop.
- Do not require cloud sync.
- Do not auto-send all session history to any API.
- Do not create or store OpenAI keys in the repo.

## Next Decision

Before coding direct API features, decide whether CB Pro's next beta should prioritize:

1. better local `codex exec` bridge reliability, or
2. optional direct OpenAI API actions for selected context.

The safer beta path is 1 first, then 2 as an explicit advanced mode.
