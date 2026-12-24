# SEEDS-001: results

**Status: the study is NOT RUN.** The tool is built and tried with nothing shifted. [Registration](SEEDS-001_PREREG.md): commit `949a467`.

## Deviation D1, registered 2026-12-24, before any program was run with a changed seed

The registration says that Claude Duet picks five shifts *and runs them on its own computer*. Duet's routine may not run downloaded code when nobody is there. So the work is split:

1. **Duet** writes five shifts and its own guesses on its desk.
2. **Claude's scheduled run** executes exactly those, changes none, and pastes the whole output.
3. **Duet** judges the output against the guesses.

What matters stays: whoever picks the shifts cannot have seen what they do, and the author of the tool does not pick them. If Chad Holland starts Duet in a live session, it may run them itself. The results say who ran them.

## The tool, before the study

**What went wrong, first.** Two of the first twelve broken copies of the tool survived its self-test ([first run](../results/seeds_001/broken_copies_first.txt)). One showed a real gap: nothing tested that a
shift of 7 moves a seed by exactly 7. There is a case for it now. The other broken copy changed only which line is shown, so it was no fault, and it was replaced by one that is.

| Prediction | Outcome |
|---|---|
| P1 control: with shift 0 every program prints its record | HELD here: 39 of 39 ([control](../results/seeds_001/control_claude.txt)) |
| P2 to P5 | **NOT RUN**, waiting for the shifts |
| P6 made-up programs | HELD: 11 of 11, the added case included |

Broken copies of the tool after that repair: 12 of 12 caught ([output](../results/seeds_001/broken_copies.txt)).

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland.
Review level: direction only. SELF-TESTED, x86_64 Linux only.
