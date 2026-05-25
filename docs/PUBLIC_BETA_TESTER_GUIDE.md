# Public Beta Tester Guide

Codex Bookshelf is a local-first beta for people who already use Codex and want their old sessions to become searchable, reusable memory.

## What To Test

Please test the smallest useful loop:

1. Install Codex Bookshelf from GitHub or a ZIP release.
2. Restart Codex Desktop.
3. Run `Recover my Codex history`.
4. Run `Search my Codex session library` for a real topic from your work.
5. Run `Create a context pack` from one useful result.
6. Use that context in a current Codex thread.

If you do not have useful local Codex history, run the demo mode from `docs/INSTALL.md` and report whether the value is clear.

## What To Report

Open a GitHub issue using the feedback template and include:

- operating system;
- Codex Desktop or Codex CLI version if known;
- install path used: repo clone or ZIP;
- whether recovery found sessions;
- the first confusing step;
- any error output, with private paths or content removed.

## Stop Conditions

Stop and report an issue if:

- you think your session history is being uploaded;
- private data appears in files that look intended for Git;
- install requires editing scripts manually;
- recovery finds no sessions and the reason is unclear;
- context packs include unexpected sensitive content.

## Privacy Reminder

The beta is designed to read local Codex session files and write local Bookshelf output. It should not upload your archive. Do not attach private session data to issues. Screenshots and logs should be sanitized before sharing.

## Good Feedback

Good beta feedback is specific:

```text
Windows 11, Codex Desktop, installed from ZIP.
Recovery found 83 sessions.
Search worked, but I did not understand where the context pack was saved.
The prompt name "Create a context pack" was clear.
I would use this again for project handoffs.
```
