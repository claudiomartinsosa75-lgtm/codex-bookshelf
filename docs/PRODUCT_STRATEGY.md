# Product Strategy

Codex Bookshelf has two phases, two entry points, and one product line.

Commercial launch strategy is tracked separately in [COMMERCIAL_STRATEGY.md](COMMERCIAL_STRATEGY.md).

## Phase 1: Codex-Native Skill/Plugin

The first phase is not a separate console.

It is the Codex-native skill/plugin experience: the user stays inside Codex Desktop, like this conversation, and asks CB to recover, search, organize, and package prior work.

This phase should be useful even if the standalone workbench is still rough.

Core phase-1 jobs:

- recover local Codex history, including archived/historical `.jsonl` sessions;
- search previous Codex sessions;
- organize recent sessions;
- prepare reusable context packs;
- hand selected memory back into the current Codex thread.

This is the low-friction surface. People should be able to discover Bookshelf where they already work: inside Codex.

## Phase 2: Bookshelf Workbench / Own Console

The second phase is the standalone Bookshelf workbench: the power path and eventual own console.

It should become the memory cockpit for Codex:

- left pane: areas, projects, and search;
- center pane: sessions, evidence, and selected context;
- right pane: Codex actions or chat;
- local bridge first, using `codex exec`;
- later, richer integration through Codex app-server if the protocol stabilizes.

This is not an immediate replacement for Codex Desktop. It is a workbench around memory: find the work, select the context, then ask Codex to continue from there. Later it can mature into the Codex-like console with CB as the memory sidebar.

## Product Rule

Build the skill/plugin and the workbench together, but keep their jobs distinct:

- Skill/plugin: discovery, installation, quick commands, context handoff inside Codex.
- Workbench: deeper memory navigation and Codex-with-context workflows.

Do not block phase 1 on the own-console polish. The skill/plugin can be the first beta surface as long as it delivers real recovery/search/context value inside Codex.

Do not present the public release as only a small plugin. The plugin should announce the larger Bookshelf workbench, but the public release should wait until both parts feel coherent and have been tested together.

## Release Rule

No rushed GitHub release.

Launch the product only when:

- the skill/plugin flow works reliably inside Codex;
- the standalone workbench is useful enough as a memory cockpit;
- the bridge actions are tested locally;
- the README explains both levels clearly;
- the demo shows the simple entry and the advanced path in one story.

The launch story should be: start inside Codex, then move into Bookshelf when you need the full memory cockpit.

The final advanced shape is a Codex-like workbench with CB as the left memory sidebar. See [WORKBENCH_TARGET.md](WORKBENCH_TARGET.md).

## Commercial Rule

Launch the beta for trust and proof before revenue.

Do not sell Codex Bookshelf as a generic AI productivity app. Sell the specific recovered-work moment: a Codex user can find prior sessions, select useful context, and continue work without uploading a private archive.

Paid plans should wait until external users can install the plugin, open the workbench, and recover useful context without manual help.

## Workbench Modes

The workbench should expose both ways of working:

- Full cockpit: Codex answers inside Bookshelf through the local bridge.
- Codex holder: Bookshelf prepares a context package for Codex and stays out of the way.

The holder mode matters because it makes the product useful even before richer embedded Codex behavior is perfect.

Both modes should save valuable results as local artifacts so the workbench becomes cumulative memory rather than a one-off prompt generator.

Artifact actions are part of the core workflow: every useful response should be easy to copy, save as a decision, save as a task, or reuse as future context.

## Immediate Build Priority

Before publishing, make the phase-1 skill/plugin experience boringly reliable and continue building the workbench:

- local marketplace metadata works from the repository root;
- the skill commands recover, search, organize, and package context inside Codex;
- the plugin script opens Bookshelf without blocking Codex when the user asks for the workbench;
- the three default prompts are clear;
- install docs are short enough to follow;
- the standalone workbench is one click/command away after plugin install;
- the workbench clearly advertises the advanced Codex-with-context path.
