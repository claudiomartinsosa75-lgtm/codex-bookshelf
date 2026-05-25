# Beta Tester 01 Status

Date: 2026-05-22

## Package

- Version: `0.1.0-beta.1`
- Local ZIP: `dist/codex-bookshelf-0.1.0-beta.1.zip`
- Private archive copy: maintained outside the public repository.

## Simulated Tester Flow

Tested from a clean extracted ZIP folder outside the source tree:

```text
<clean-test-folder>/codex-bookshelf-0.1.0-beta.1
```

Verified:

- ZIP extracts cleanly.
- Installer runs from extracted ZIP.
- Plugin is copied to Codex local marketplace.
- `Recover my Codex history` helper path works.
- `Search my Codex session library` helper path works.
- `Create a context pack` helper path works.
- Package scan found no generated private data folders/files:
  - `bookshelf-output`
  - `data`
  - `library`
  - `logs`
  - `.env`
  - SQLite files
  - local config file

## Fixes Made During This Station

- Added a build lock to `tools/bookshelf_skill.py` so parallel `recover/search/context --build` calls do not collide while copying assets.
- Tightened path extraction in `tools/bookshelf_build.py` so context packs do not include false paths like date fragments.
- Changed imported-session project labels from full local paths to readable folder names.

## Current Result

The private ZIP is ready for a first trusted tester, with one caveat:

```text
CB is installed from ZIP/GitHub as a local Codex plugin during beta. It is not discoverable from the public Codex Complementos catalog yet.
```

## Next Human Decision

Choose first tester and delivery mode:

- ZIP private link for maximum control.
- GitHub private repo for issue/release workflow.

Recommended first send:

- ZIP private link.
- Include `docs/GITHUB_BETA_INSTALL.md`.
- Include the message from `docs/FIRST_TESTER_INVITE.md`.
