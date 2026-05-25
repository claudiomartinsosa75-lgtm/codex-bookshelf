# GitHub Beta Install

Codex Bookshelf is a private technical beta. It is installed from GitHub or a release ZIP, not from public discovery inside the Codex Complementos catalog.

## What To Tell Testers

Use this wording:

```text
Codex Bookshelf is a local-first Codex memory helper. It reads your local Codex session history, builds a searchable library on your machine, and helps you bring old work back into the current thread. It does not upload your archive.
```

Do not say:

```text
Find it in the Codex marketplace.
```

Say instead:

```text
Install it as a local Codex plugin from GitHub during the beta.
```

## Requirements

- Windows for the first private beta.
- Codex Desktop installed.
- Python 3.11 or newer on PATH.
- PowerShell.
- A local Codex history folder with session `.jsonl` files, or willingness to test with demo data.

## Install From GitHub

1. Download or clone the repository.
2. Open PowerShell in the repository root.
3. Run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\install_codex_bookshelf.ps1
```

4. Restart Codex Desktop.
5. Open a new Codex conversation.
6. Try these prompts:

```text
Recover my Codex history
Search my Codex session library
Create a context pack
```

## Install From ZIP

1. Download the beta ZIP.
2. Extract it to a normal local folder, for example:

```text
C:\Users\<you>\Documents\codex-bookshelf
```

3. Open PowerShell in that extracted folder.
4. Run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\install_codex_bookshelf.ps1
```

5. Restart Codex Desktop and run the beta prompts.

## Core Test

The first useful moment should happen in under 10 minutes:

1. Recover local history.
2. Search for a remembered project or topic.
3. Pick one result.
4. Create a context pack.
5. Ask Codex to continue from that context.

## Privacy Note

Generated Bookshelf data can contain private Codex conversation text. Keep `bookshelf-output`, exported hubs, and generated libraries out of public folders and Git.

## Known Beta Limits

- Public Complementos discovery is not solved yet.
- The first beta install is local marketplace based.
- Multi-computer exchange is file based and not encrypted yet.
- Non-Windows support is not the first private beta target.

## Success Criteria

The beta is working if a tester can say:

```text
I installed CB, recovered my Codex history, found an old session, and used it as context in a new thread.
```
