# Public Technical Beta Launch

This note replaces the blocked "find a known Codex 2.0 tester" step. The beta should be discoverable by GitHub and a short public post, then tested by whoever already has the right workflow.

## Current Position

- Internal simulated tester passed from a clean ZIP.
- ZIP beta exists as `codex-bookshelf-0.1.0-beta.1.zip`.
- Plugin is installable locally, but not visible in the public Codex Complementos catalog.
- Casa and Portatil have daily Bookshelf sync configured at 18:00.
- No external tester is identified yet.

## Launch Objective

Find 3-5 technical Codex users who can test the local plugin workflow and report setup friction.

The beta is not trying to prove mass demand yet. It is trying to prove:

- the promise is understandable;
- install works from GitHub/ZIP;
- recovery finds useful local history;
- context packs are useful enough to reuse;
- privacy expectations are clear.

## Public Surface To Prepare

- GitHub repository with clean scaffold only.
- README with a direct tester call to action.
- Screenshot or short GIF showing search and context pack flow.
- One-minute demo script or recording.
- Issue templates for bug reports and beta feedback.
- Release notes for `0.1.0-beta.1`.
- Privacy scan after final repo name and screenshots are set.

## Suggested Short Launch Post

```text
I am testing Codex Bookshelf, a local-first memory layer for Codex users.

It indexes your local Codex session history, lets you search old work, and creates context packs you can reuse in a current Codex thread. No cloud sync is required for the beta.

Looking for 3-5 technical Codex users to try the GitHub/ZIP install and tell me where it breaks or gets confusing.

Best fit: you use Codex Desktop or CLI often enough to have useful local history.
```

## GitHub Release Notes Draft

Title:

```text
Codex Bookshelf 0.1.0-beta.1
```

Body:

```text
First public technical beta.

Includes:
- local Codex history recovery;
- searchable Bookshelf output;
- local Codex plugin prompts;
- context pack creation;
- demo data mode;
- private-by-default generated output;
- ZIP packaging for local install.

Known limits:
- not listed in public Codex Complementos yet;
- Windows-first beta path;
- advanced OpenAI API features are planned but not required;
- testers should sanitize logs/screenshots before sharing issues.
```

## Next Station

1. Create the GitHub repo.
2. Push only the clean scaffold.
3. Attach the beta ZIP as a release artifact.
4. Publish the short post.
5. Route feedback into GitHub issues.
