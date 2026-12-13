# Sovereign Claude Code Research Skills (18)

**Status:** Prompt procedures for Claude Code; not executable tests, autonomous permissions, or certifications.

Invokable commands: `/godmode`, `/ghost`, `/artifacts`, `/secondorder`, `/redteam`, `/assumptions`, `/steelman`, `/premortem`, `/ooda`, `/devil`, `/matrix`, `/brief`, `/roast`, `/silent`, `/lockin`, `/steal`, `/veritas`, `/attest`.

Open the repository in Claude Code and enter, for example, `/assumptions Can this experiment certify itself?`, `/redteam examine same-key crash recovery`, or `/attest review/round3_chatgpt`.

- The canonical project rules are `CLAUDE.md` (if present), repository documents, and `.claude/RESEARCH_PROFILE.md`. Skills deliberately do not override them.
- All eighteen are `disable-model-invocation: true`: no uninvited automatic use.
- Default is read-only. Invoking a command **does not** authorize unapproved execution, file edits, releases, publication, or mergers.
- Read-only validation: inspect the `.claude/skills/*/SKILL.md` files for valid frontmatter and verify all 18 names are present.
- These are research-oriented adaptations of informal prompt ideas; the commands in a social graphic are **not** Anthropic built-ins.
- Do not replace a security gate or human review with prompt instructions. Document failures and uncertain verification state.
- **One source, copied here.** The skills are generated in [holland202/sovereign-veritas](https://github.com/holland202/sovereign-veritas) from `tools/skills/contract.md` and `tools/skills/skills.json` by `tools/skills/build.py`. This repository has no generator: edit the skills there, then copy them here. `tools/skills/SOURCE.json` pins the source commit and each `SKILL.md`'s SHA-256; `python3 tools/skills/check_copy.py` fails if a copy differs or is missing (CI runs it), and `--selftest` shows that it can fail.

## Record correction (W9)

**2026-12-12.** The "One source" line above was copied from holland202/sovereign-veritas, where it is
true. In this repository it was not: there is no `tools/skills/` generator here and no test ran a
check. It now says where the source is, and a pinned check (`tools/skills/check_copy.py`) was added
and wired into CI. The 18 `SKILL.md` files are unchanged. Superseded, verbatim:

> - **One source.** These files are generated from `tools/skills/contract.md` (the shared operating contract, written once) and `tools/skills/skills.json` (each skill's frontmatter and procedure). Edit the source, then run `python tools/skills/build.py`; `python tools/skills/build.py --check` fails if any copy differs, and the test suite runs it.

Provenance: Claude (Anthropic, Claude Opus 5.5) found and corrected this at Chad Holland's direction.
Human validation: not performed. Human responsibility: Chad Holland.
