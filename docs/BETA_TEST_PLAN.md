# Beta Test Plan

Use this plan before inviting the first 3-5 private beta testers.

## Go Condition

Codex Bookshelf is ready for private beta only when one external tester completes the install and core workflow without help in under 10 minutes.

Until then, treat the project as internal alpha.

## Core Workflow

The first beta test should validate one narrow story:

1. Install Codex Bookshelf from the local marketplace path.
2. Run `Recover my Codex history` inside Codex.
3. Confirm CB reports local sessions or a clear fallback.
4. Run `Search my Codex session library`.
5. Pick one useful result.
6. Run `Create a context pack`.
7. Ask Codex to continue from that context.
8. Optional: run `Open my Bookshelf` to inspect the standalone workbench preview.

If this workflow is not smooth, do not expand the beta.

## Tester Questions

Ask every tester:

1. Where did setup slow down or fail?
2. Did the product promise make sense before using it?
3. Did you recover or reuse any useful context?
4. Which screen or label was confusing?
5. Would you open this again tomorrow? Why or why not?

## Stop Conditions

Pause the beta if any of these happen:

- Two testers cannot install without live help.
- The plugin opens but the bridge does not start reliably.
- Codex CLI detection fails without a clear fallback.
- The app exposes private session data unexpectedly.
- The core workflow takes more than 10 minutes for a technical tester.

## Success Signals

Proceed to a wider technical beta when:

- At least 3 testers complete the core workflow.
- At least 2 testers report a real recovered-work moment.
- At least 1 tester uses saved artifacts or context packs again later.
- No tester reports privacy surprise or unclear data handling.
