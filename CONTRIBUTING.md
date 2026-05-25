# Contributing

Thanks for helping test Codex Bookshelf.

This repository is currently an early public technical beta. The best contributions are:

- install reports;
- privacy and packaging checks;
- bug reports with sanitized logs;
- documentation improvements;
- small fixes that make the local-first beta easier to try.

## Project Boundary

The public repository is CB Base. It covers local recovery, search, context packs, plugin entry, demo data, and documentation.

CB Pro is not open for contribution yet. That includes:

- direct OpenAI API product modules;
- hosted/cloud sync;
- commercial workflows;
- private memory intelligence experiments;
- unreleased UX systems;
- private prompts, tester notes, or roadmap material.

Please open an issue before proposing major product or architecture changes.

## Privacy Rules

Do not include:

- private Codex session text;
- local `codex-bookshelf.config.json`;
- `.env` files;
- tokens, cookies, certificates, or API keys;
- generated `bookshelf-output`, `data`, `library`, `logs`, or SQLite files;
- client names or private paths unless they are sanitized.

## Pull Requests

Before opening a pull request:

```powershell
python tools/bookshelf_build.py --demo
powershell -NoProfile -ExecutionPolicy Bypass -File tools/package_beta.ps1
```

Also review [docs/PRIVACY_VERIFICATION.md](docs/PRIVACY_VERIFICATION.md).
