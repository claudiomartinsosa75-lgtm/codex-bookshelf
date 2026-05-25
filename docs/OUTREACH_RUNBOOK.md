# Outreach Runbook

Use this before contacting anyone about Codex Bookshelf.

## Rule

Do not ask for promotion first. Ask for one honest technical test.

Before sending the first message, run:

```powershell
python tools/verify_recovery_integrity.py
```

Do not contact testers if recovery only stores titles/dates, if transcript search fails, or if the release ZIP has not been rebuilt after recovery changes.

## Batch 1

Send 5 messages maximum:

1. Riley Brown
2. Theo - t3.gg
3. Nate Herk / AI Automation
4. Alex Finn
5. Keith AI

Wait 48-72 hours before sending a second batch.

## What To Track

For each contact:

- date contacted;
- channel used;
- message variant;
- response;
- install attempted: yes/no;
- feedback issue URL if created;
- follow-up date.

## Follow-Up Message

```text
Quick follow-up on Codex Bookshelf. No worries if now is not a fit.

The smallest useful test is: install from ZIP, recover local Codex history, search one old topic, and create one context pack.

If you try it and hit friction, an issue with the first confusing step would already be very useful.
```

## Stop Conditions

Pause outreach if:

- testers report privacy confusion;
- install breaks for more than one person at the same step;
- the README does not explain the local plugin install clearly;
- a credible user says the value is unclear after demo mode.

Fix those before widening outreach.
