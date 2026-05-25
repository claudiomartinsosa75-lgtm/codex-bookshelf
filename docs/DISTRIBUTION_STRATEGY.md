# Distribution Strategy

Codex Bookshelf has two different distribution problems:

1. Installability: can a motivated beta user install CB?
2. Discovery: can a new user find CB without already knowing it exists?

The local marketplace solves installability for private beta. It does not solve discovery.

## Phase 1: Private Beta Distribution

Use a direct install path:

- GitHub repository or private ZIP.
- `install_codex_bookshelf.ps1` installer.
- Restart Codex Desktop.
- Use the phase-1 prompts:
  - `Recover my Codex history`
  - `Search my Codex session library`
  - `Create a context pack`

This is acceptable for 3-5 trusted testers, but it is not a public growth channel.

The first beta should therefore be GitHub-first:

- GitHub/ZIP is the source of truth for testers.
- Complementos discovery is not promised.
- The README and invite must explain that CB is installed as a local Codex plugin during beta.
- The success metric is install + first useful recovered context, not marketplace visibility.

## Phase 2: Public Technical Beta

Use channels where Codex-heavy users already look:

- GitHub README.
- Short launch post.
- One-minute demo GIF/video.
- Codex/AI builder communities.
- Direct outreach to heavy Codex Desktop users.

The call to action should be:

```text
Install CB in Codex, recover your local history, and bring old work into the current thread.
```

If no known Codex users are available, do not block on personal outreach. Treat GitHub as the tester intake surface:

- README explains who the beta is for;
- `docs/PUBLIC_BETA_TESTER_GUIDE.md` gives the 10-minute test loop;
- GitHub issues collect bug reports and beta feedback;
- the short launch post asks for 3-5 technical testers;
- demo mode lets curious users understand the workflow before they have useful history.

## Phase 3: Marketplace Discovery

For real discovery inside Codex, CB needs to appear in the visible Complementos catalog or an equivalent official/community marketplace.

Until that happens:

- users will not find CB by searching `Built by OpenAI`;
- users must arrive from GitHub, a post, a direct link, or an installer;
- the product should not claim "available in the Codex marketplace";
- the beta should say "installable as a local Codex plugin/skill."

## Commercial Consequence

Do not judge demand by marketplace search yet. A missing catalog listing means zero organic discovery inside Codex.

Judge the first beta by:

- whether invited users understand the promise;
- whether they can install from the provided link;
- whether they recover useful context;
- whether they return the next day.

Public discovery becomes a separate launch milestone after product proof.
