# Codex Bookshelf

Current beta: `0.1.0-beta.1`

Codex Bookshelf is a local-first memory library for Codex session history. It turns past sessions into searchable, browsable cards and context packs, so useful work from old Codex threads can be found and reused in the current thread.

The goal is simple: recover useful Codex work without uploading your private session archive anywhere.

## Ownership And Project Boundary

Codex Bookshelf is published as an early public technical beta by Claudio Martin Sosa and Codex Bookshelf contributors.

The repository contains the local-first CB Base beta: recovery, search, demo data, local plugin entry, and context-pack workflows.

The following are intentionally not part of this public beta unless they are later released here:

- CB Pro commercial features;
- hosted/cloud sync services;
- advanced multi-conversation intelligence;
- direct OpenAI API product modules;
- private roadmap experiments, prompts, tester notes, and unpublished UX systems.

The code in this repository is available under the MIT License. The `Codex Bookshelf`, `CB`, and `CB Pro` names, positioning, visual identity, roadmap language, and product narrative are project identifiers. See [NOTICE.md](NOTICE.md), [TRADEMARKS.md](TRADEMARKS.md), and [CONTRIBUTING.md](CONTRIBUTING.md).

## Who This Beta Is For

This beta is for people already using Codex Desktop or Codex CLI heavily enough to have useful local session history.

It is especially useful if you have ever thought:

- "We already solved this in another Codex thread."
- "Where did Codex write that file or plan?"
- "I want to continue from an old session without pasting everything manually."
- "I need a local memory layer before trusting any cloud sync."

If you do not have local Codex history yet, you can still run the public-safe demo mode to understand the workflow.

## What You Can Do Today

- Recover local Codex sessions into a private Bookshelf.
- Search old sessions by topic, project, or phrase.
- Create context packs from prior work.
- Use the local Codex plugin prompts as the entry point.
- Preview the standalone Bookshelf workbench with demo or local data.

## Beta Call For Testers

Codex Bookshelf is not in the public Codex Complementos catalog yet. The first public beta is GitHub/ZIP-first.

Wanted: 3-5 technical testers who can install a local Codex plugin, run a short workflow, and report where the setup gets confusing.

The success test is deliberately small:

1. Install CB from the repo or release ZIP.
2. Recover local Codex history.
3. Search for one real old topic.
4. Create one context pack.
5. Tell us whether it helped you continue work.

Start with [docs/PUBLIC_BETA_TESTER_GUIDE.md](docs/PUBLIC_BETA_TESTER_GUIDE.md).

The product line is plugin-entry, workbench-complete:

- The Codex plugin is the easy entry point inside Codex Desktop.
- The Bookshelf app is the advanced memory cockpit where Codex can work with selected session context.
- The public release should wait until both parts are tested together.

See [docs/PRODUCT_STRATEGY.md](docs/PRODUCT_STRATEGY.md).

Commercial positioning and launch gates are in [docs/COMMERCIAL_STRATEGY.md](docs/COMMERCIAL_STRATEGY.md).

Distribution strategy is in [docs/DISTRIBUTION_STRATEGY.md](docs/DISTRIBUTION_STRATEGY.md).

The beta offer is in [docs/BETA_OFFER.md](docs/BETA_OFFER.md), with a first demo outline in [docs/ONE_MINUTE_DEMO.md](docs/ONE_MINUTE_DEMO.md) and tester runbook in [docs/FIRST_TESTER_RUNBOOK.md](docs/FIRST_TESTER_RUNBOOK.md).

Phase-1 beta readiness is tracked in [docs/PHASE1_BETA_READINESS.md](docs/PHASE1_BETA_READINESS.md).

Private GitHub beta installation is in [docs/GITHUB_BETA_INSTALL.md](docs/GITHUB_BETA_INSTALL.md), with a copy/paste tester invite in [docs/FIRST_TESTER_INVITE.md](docs/FIRST_TESTER_INVITE.md).

Public technical beta preparation is tracked in [docs/PUBLIC_BETA_LAUNCH.md](docs/PUBLIC_BETA_LAUNCH.md).

First-run recovery requirements are in [docs/SESSION_RECOVERY.md](docs/SESSION_RECOVERY.md).

Multi-computer setup is in [docs/MULTI_COMPUTER_SETUP.md](docs/MULTI_COMPUTER_SETUP.md).

Spanish, French, and German entry pages are generated alongside English. See [docs/I18N.md](docs/I18N.md).

## Current Status

- Private beta scaffold ready for local validation.
- Static HTML app scaffold.
- Codex plugin marketplace scaffold.
- First-run config helper.
- First-run recovery of local Codex session history.
- Multi-computer sync/export helper for shared Bookshelf hubs.
- Area template for user-defined organization.
- Local bridge architecture documented for "Codex inside Bookshelf" workflows.
- Runnable demo data, generic builder, search helper, and local Action Bridge.
- Three-pane workbench prototype with library, selected memory, and Codex cockpit modes.
- Local artifact saving for context packs and Codex responses.
- Privacy-first project layout: generated data is ignored by Git.

## Local Preview

1. Clone this repository.
2. Import local Codex history and open Bookshelf:

```powershell
python tools/first_start.py --yes
python tools/bookshelf_bridge.py --build --open
```

For a public-safe demo preview, add `--demo` to the bridge command.

3. For plugin testing, add this folder as a marketplace in Codex Desktop:

```text
<repo path>
```

4. Install the `Codex Bookshelf` plugin.

See [docs/PLUGIN_FIRST.md](docs/PLUGIN_FIRST.md) for the plugin-entry flow, [docs/INSTALL.md](docs/INSTALL.md) for the full local setup, and [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) if the beta install does not open cleanly.

Before sharing outside a trusted beta group, run through [docs/BETA_RELEASE_CHECKLIST.md](docs/BETA_RELEASE_CHECKLIST.md).

Private beta testing is guided by [docs/BETA_TEST_PLAN.md](docs/BETA_TEST_PLAN.md), and privacy verification by [docs/PRIVACY_VERIFICATION.md](docs/PRIVACY_VERIFICATION.md).

## Private GitHub Beta

Codex Bookshelf is not yet discoverable from the public Codex Complementos catalog. Private beta users should install it from GitHub or a release ZIP:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\install_codex_bookshelf.ps1
```

After restarting Codex Desktop, use the three beta prompts:

- `Recover my Codex history`
- `Search my Codex session library`
- `Create a context pack`

Do not describe this beta as "available in the Codex marketplace" until there is a visible official/community listing. The current beta is installable as a local Codex plugin/skill.

## Preview

![Codex Bookshelf demo](docs/screenshots/codex-bookshelf-demo.png)

## Codex Prompts

- `Recover my Codex history`
- `Search my Codex session library`
- `Create context pack`

`Open my Bookshelf` remains the workbench entry when the user wants the standalone preview.

`Prepare Bookshelf for publishing` stays as a documented maintainer workflow rather than a default composer prompt, because current Codex plugin metadata surfaces up to three default prompts cleanly.

## Plugin Script

The plugin launch script starts the local Bookshelf app in a separate process:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "plugins\codex-bookshelf\scripts\update_open_bookshelf.ps1"
```

## Product Direction

Bookshelf should be useful in two ways:

- As a Codex plugin that opens, searches, and organizes session memory.
- As a standalone workbench where selected sessions become active context for Codex actions.

The intended technical path is a local Action Bridge first, then a richer app-server client if Codex exposes a stable protocol. See [docs/CODEX_INSIDE_BOOKSHELF.md](docs/CODEX_INSIDE_BOOKSHELF.md).

Optional OpenAI Platform features should stay separate from the local-first core. See [docs/OPENAI_DEVELOPERS_INTEGRATION.md](docs/OPENAI_DEVELOPERS_INTEGRATION.md).

The current workbench prototype has two cockpit modes:

- `Full cockpit`: Bookshelf calls the local bridge and returns a Codex answer in the app.
- `Codex holder`: Bookshelf prepares a clean prompt/context handoff for Codex.

Context packs and Codex responses can be saved as local artifacts under the generated `bookshelf-output/exports` folder.

The response panel also supports quick artifact actions:

- copy the rendered response;
- save as decision;
- save as task;
- save as prompt;
- open/copy/reuse saved artifacts from the cockpit sidebar.

The current prototype now uses that direction: CB appears as the left memory sidebar, while the main area behaves like a Codex-style conversation with a bottom composer. See [docs/WORKBENCH_TARGET.md](docs/WORKBENCH_TARGET.md).

## Release Position

This is not meant to ship as a tiny plugin first. The plugin should be the simple door; the complete release should include the tested Bookshelf workbench and its local memory-cockpit flow.

## Developer Commands

```powershell
python tools/bookshelf_build.py --demo
python tools/bookshelf_search.py "example query" --root bookshelf-output
python tools/bookshelf_bridge.py --build --open
```

## Privacy

Generated library data belongs to the user and should stay local by default. See [PRIVACY.md](PRIVACY.md).

## License

MIT. See [LICENSE](LICENSE).
