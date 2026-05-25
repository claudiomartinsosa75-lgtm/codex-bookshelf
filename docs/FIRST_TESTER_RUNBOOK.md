# First Tester Runbook

Use this with the first external tester. The tester should complete it without live help.

## Target

The tester completes install and the core workflow in under 10 minutes.

## Before The Test

Give the tester:

- repository or local marketplace access;
- the one-sentence promise;
- the privacy note;
- no extra manual fixes.

One-sentence promise:

```text
Recover your Codex memory: find prior sessions, turn them into context, and continue work without uploading your private archive.
```

Privacy note:

```text
CB reads local Codex session files and writes a local searchable library. Generated data may contain private conversation text, so keep it out of public folders and Git.
```

## Tester Tasks

1. Install CB from Codex Desktop.
2. Run the phase-1 skill flow inside Codex:

```text
Use CB to recover my Codex history.
```

3. Confirm the recovered session count.
4. Search for one project or topic they remember:

```text
Search my Codex session library for "<their topic>".
```

5. Create a context pack from one useful result.
6. Ask Codex to continue from that context.
7. Optional: open the Bookshelf workbench preview.
8. Optional: choose one-computer or multi-computer setup path.

## Maintainer Verification Commands

Before giving the build to a tester, run the same phase-1 flow from the repository root:

```powershell
python tools/bookshelf_skill.py recover --json
python tools/bookshelf_skill.py search "<topic>" --build --limit 3 --json
python tools/bookshelf_skill.py context --query "<topic>" --limit 1 --question "What should I do next?"
```

Expected result:

- `recover` reports at least one session when local Codex history exists;
- `search` returns compact records only, not full transcripts;
- `context` returns a reusable prompt/context pack for the current Codex thread.

## Observer Notes

Record:

- time to install;
- time to first recovered session count;
- time to first useful search result;
- time to first context handoff;
- any privacy confusion;
- any step where the tester asks for help.

## Pass Criteria

- Install plus core workflow takes under 10 minutes.
- Tester understands what stayed local.
- Tester finds at least one relevant session or demo session.
- Tester creates or copies one context pack.
- Tester can explain when they would use CB again.

## Fail Criteria

- Install requires live help.
- CB cannot find local history and the fallback is unclear.
- Search results are confusing or empty without explanation.
- Context pack creation is unclear.
- Tester thinks CB uploaded their archive.
