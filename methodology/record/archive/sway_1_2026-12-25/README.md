# SWAY 1: the method as it stood until Amendment 7

These are byte-for-byte copies of the three canonical files at `7201267` (2026-12-25), the last version before
[Amendment 7](../../../../METHOD_SWAY_AMENDMENT_7.md). They are a record and are never edited. Their checksums are in the
[manifest](../../MANIFEST.md), and `python scripts/method_lint.py` fails if one changes.

| Kept here | Easier to read on GitHub, at the same commit |
|---|---|
| [METHOD.md.txt](METHOD.md.txt) | [METHOD.md](https://github.com/holland202/principia-artificialis/blob/7201267efcd1d3b38bd524c350d7cd38a28bd211/METHOD.md) |
| [WORKFLOW.md.txt](WORKFLOW.md.txt) | [WORKFLOW.md](https://github.com/holland202/principia-artificialis/blob/7201267efcd1d3b38bd524c350d7cd38a28bd211/WORKFLOW.md) |
| [CONTROLS.md.txt](CONTROLS.md.txt) | [CONTROLS.md](https://github.com/holland202/principia-artificialis/blob/7201267efcd1d3b38bd524c350d7cd38a28bd211/CONTROLS.md) |

They end in `.txt` because their relative links only work from the repository root, and the link checker reads `.md`
files.

## Putting SWAY 1 back in force

From the repository root:

```bash
python methodology/record/archive/sway_1_2026-12-25/restore.py --apply
```

It reverses what Amendment 7 changed in the seven files in force: the three canonical files, the lint, and the excerpts in
CLAUDE.md, NOTE_TEMPLATE.md and README.md. Then it checks them against these copies and runs SWAY 1's own lint. It commits
nothing. The registration, the results, the ledgers and this folder stay (M8, M12).

- Without `--apply` it only rehearses, in a throwaway copy.
- It refuses, and changes nothing, if a later amendment has changed the canonical files. Restoring would undo that too.
- It needs a full checkout, and refuses one with files missing. If a check fails afterwards, it puts everything back.
- The lint comes back as SWAY 1's own file. Later work on SWAY 2's lint stays in the history only.
- Afterwards, by hand: mark Amendment 7 REFUTED in its results file and in `methodology/METHOD_PREDICTIONS.md`, with the
  reason, and commit. `lint_mutants.py` and `reassign_mutants.py` in `experiments/sway_a7/` test SWAY 2's lint, so they
  stop running.
- Work registered under SWAY 2 keeps the METHOD.md commit it names.

**Corrected 2026-12-26 (W9).** The way back that this page first gave did not do what it said. Rehearsed in an isolated
copy, it restored the rules and deleted every file that Amendment 7 had added, its registration, its results and this folder
among them. Superseded, verbatim: "**To put SWAY 1 back in force,** revert the merge commit of Amendment 7. That restores
these three files together with what changed alongside them: the excerpts in CLAUDE.md and NOTE_TEMPLATE.md, and the lint.
Amendment 7 then stays in the record, marked REFUTED (M8)."

**Changed later the same day (MC-030).** ChatGPT ran the command in a sparse checkout. It reported a deleted file that had only
never been there, and left seven changed files behind. While fixing that, Claude found that any later edit to the lint would
have blocked the way back. Both are fixed, and `sh experiments/sway_a7/restore_tests.sh` covers them (cases K, L and M).
