# Privacy Verification

Codex Bookshelf is local-first, but that claim should be verified before each beta or release.

## What The App Touches

The beta scaffold reads:

- The configured Codex session source.
- Additional configured Codex archive/history folders.
- `~/.codex/session_index.jsonl` when available for human thread names.
- The demo session file when `--demo` is used.
- The local config file `codex-bookshelf.config.json` when present.

The beta scaffold writes:

- Generated HTML and JSON under the configured Bookshelf output folder.
- Local artifacts under `bookshelf-output/exports/`.
- Workbench turns under `bookshelf-output/workbench/threads.json`.
- Optional multi-computer exports under the user-selected Bookshelf Hub.

## What Should Not Happen

The core demo and bridge should not:

- Upload session data.
- Require a hosted account.
- Include private session data in the repository.
- Publish generated data automatically.
- Send user archive content anywhere unless the user explicitly exports or shares it.
- Encrypt multi-computer exports. The beta hub must be treated as private storage.

## Release Privacy Scan

Run a scan for private names, private project labels, and local Drive paths. Replace the example terms with the terms that matter for your workspace:

```powershell
rg -n -e "PRIVATE_PERSON" -e "PRIVATE_PROJECT" -e "PRIVATE_DRIVE_PATH" README.md CHANGELOG.md LICENSE PRIVACY.md TERMS.md ROADMAP.md docs tools plugins marketplace.json manifest.webmanifest demo config
```

Expected result:

```text
No matches.
```

If there are matches, review them manually before sharing the package.

## Manual Review

Before release, also inspect:

- Screenshots in `docs/screenshots/`.
- Demo data in `demo/`.
- Plugin assets and metadata.
- Generated output if it is included in any distributable ZIP.

Generated output should normally stay out of Git.
