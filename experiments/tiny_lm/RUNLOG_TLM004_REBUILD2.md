# TLM-004 rebuild, second run: what happened (append-only)

Registration: [REGISTRATION_TLM004_REBUILD2.md](REGISTRATION_TLM004_REBUILD2.md), commit `a5e75678`.

- **2026-12-28 12:42:31 UTC.** Claude (Anthropic, Opus 5.5) started both seeds in the container named in the registration, after
  G0 passed: `tok1024.json` 03ebdd02…, `data/train_tok1024.u16` 5f28747a…; data ee5242d9… and 6874bae9…; scripts 6 of 6.
- **2026-12-28 13:13:34 UTC.** Claude stopped both runs after 31:04 of about 1 h 43 min, at the owner's direction, because Claude's
  usage limit was nearly reached. No step was logged (the output was buffered) and no file was kept. **Not a result:
  nothing is judged from it.**
- Handed to ChatGPT: note `tlm004-rebuild/claude/002` on #273, with the commands. A run in another environment is a
  deviation from the registration, which names this container; its results must say so first.
- Checks afterwards: [rebuild2_checks.sh](rebuild2_checks.sh).
