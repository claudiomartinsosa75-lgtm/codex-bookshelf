# Beta Release Checklist

Use this checklist before sharing Codex Bookshelf outside the private workspace.

## Required

- [x] Public-safe scaffold restored outside the private Drive archive.
- [x] Demo build runs without private session data.
- [x] Plugin manifest has beta version, license, and public repository URLs.
- [x] Local bridge reports clear Codex CLI status.
- [x] Generated output and user data are ignored by Git.
- [x] Troubleshooting guide covers Python, ports, plugin launch, Codex CLI, and demo mode.
- [x] Privacy verification method is documented.
- [x] Beta test plan and stop conditions are documented.
- [x] First install imports real Codex session history by default instead of demo data.
- [x] Session recovery contract is documented.
- [x] Multi-computer exchange route is documented and has export/list/scheduled-task helpers.
- [x] Create the public GitHub repository at `https://github.com/claudiomartinsosa75-lgtm/codex-bookshelf`.
- [ ] Re-run the privacy scan after the final repository name and screenshots are set.
- [ ] Install the plugin from Codex Desktop using the local marketplace flow.
- [ ] One external tester completes install + core workflow without help in under 10 minutes.
- [ ] Validate the first-start flow on a clean Windows profile.
- [ ] Validate archived/historical conversations are included in the first generated library.
- [ ] Validate recovered records include source path, message count, and transcript.
- [ ] Validate multi-computer hub export/import on two machines or two test folders.
- [x] Validate phase-1 helper can recover, search, and create a context pack from Codex.
- [ ] Validate the demo bridge on one non-Windows machine or document Windows-only beta support.
- [x] Confirm the commercial positioning in `docs/COMMERCIAL_STRATEGY.md`.
- [x] Decide beta pricing stance: free during beta, then small founder/pro plan only after validation.
- [x] Add beta offer, one-minute demo, and first tester runbook.
- [x] Add phase-1 beta readiness checklist.
- [x] Add distribution strategy: private install is not public discovery.
- [x] Add GitHub-first beta install guide and tester invite.
- [x] Add public beta tester guide.
- [x] Add GitHub issue templates for beta feedback and bugs.
- [ ] Add beta package GitHub Actions workflow after GitHub token has `workflow` scope.
- [x] Add public launch post and release notes draft.
- [x] Publish prerelease `v0.1.0-beta.1` with ZIP artifact.
- [x] Run pre-outreach recovery audit.
- [x] Verify full transcript storage, transcript search, context-pack transcript inclusion, and secret redaction.

## Nice To Have

- [x] Add a short launch post.
- [ ] Record the one-minute demo from `docs/ONE_MINUTE_DEMO.md`.
- [x] Add a local beta ZIP packaging script.
- [x] Add a small troubleshooting table for Codex CLI discovery, busy ports, and browser launch failures.

## Commercial Gate

- [x] One-sentence promise is clear.
- [x] First target user is defined.
- [x] Beta success metrics are defined.
- [x] Paid-plan language is excluded from the first public README unless pricing has been validated.
