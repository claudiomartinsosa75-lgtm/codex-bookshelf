# Pre-Outreach Recovery Audit

Date: 2026-05-25

## Decision

Do not contact external testers until the release ZIP includes the full-recovery fix.

## Findings

- Public beta recovery stored `conversation`, but each message was truncated at 5000 characters.
- Public beta search did not index full transcript content, only metadata plus first/last messages.
- Public beta context packs did not include transcript content beyond first/last messages.
- The local first-start flow did not automatically include `~/.codex/archived_sessions`.
- Claudio's shared Drive Bookshelf had many indexed sessions, but most older/shared records did not yet include `conversation` or `source_path`.

## Fixes

- Store full imported user/assistant message text in `conversation`.
- Redact common API key/token patterns while importing.
- Search across transcript content, not only title/date/summary.
- Include a large transcript excerpt in context packs.
- Include `~/.codex/archived_sessions` during first start when that folder exists.
- Add `tools/verify_recovery_integrity.py` to assert that long transcript content is stored, searchable, context-packed, and redacted.

## Verification

Commands:

```powershell
python tools/verify_recovery_integrity.py
python -m py_compile tools/bookshelf_build.py tools/bookshelf_search.py tools/bookshelf_bridge.py tools/bookshelf_skill.py tools/first_start.py tools/verify_recovery_integrity.py
python tools/first_start.py --yes
python tools/bookshelf_skill.py --output "<audit-output>" recover --json
```

Observed local audit:

- Local recovered sessions: 17.
- Sessions with `conversation`: 17.
- Sessions with `source_path`: 17.
- Today's sessions included: yes.
- Search found content from today's CB/outreach conversation.

## Remaining Internal Caveat

The shared Drive Bookshelf is incremental across computers. After this fix, the current laptop has written full conversation content for its local sessions. Other computers need to run the updated shared builder before their older records gain `conversation` and `source_path`.

External outreach can start after:

- GitHub release ZIP is updated with this fix.
- Casa/other computers are instructed to run the updated sync, or we clearly limit external claims to the public beta installer rather than Claudio's private shared hub.
