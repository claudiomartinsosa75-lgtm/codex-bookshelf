## Summary

- 

## Verification

- [ ] Demo build works: `python tools/bookshelf_build.py --demo`
- [ ] Beta package builds: `powershell -NoProfile -ExecutionPolicy Bypass -File tools/package_beta.ps1`
- [ ] Privacy-sensitive generated folders are not included
- [ ] Docs updated if user-facing behavior changed

## Privacy Check

- [ ] No private session data committed
- [ ] No local config, `.env`, tokens, cookies, or SQLite databases committed
- [ ] Screenshots/logs are sanitized
