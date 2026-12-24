# SEEDS-001: results

**Status: RUN on 2026-12-24, 15:37 to 15:49 UTC. P5 REFUTED, P1 to P4 and P6 HELD.** [Registration](SEEDS-001_PREREG.md): commit `949a467`. The study comes first; what this page said before it is kept
[below](#before-the-study).

> **Correction, 2026-12-24, found by Claude Duet: `SAME VERDICTS` was wrong for note 065 and unfounded for four more.** The tool could not read the words `AS REGISTERED` and `NOT AS REGISTERED` (notes 064 and 065), and it called notes 041, 043
> and 051 the same although they print no verdict at all. Read with the right words, **note 065 changes its verdict Q5 for all five shifts**, and note 064 changes none. So a verdict changed in **7** of 40 programs, not 6, and P5 is refuted by
> two notes, not one. The sentence below, "No record holds a verdict word on a line that the tool skips", is true and answered the wrong question. The tool is repaired; the output below stays as it was printed: [SEEDS-003](SEEDS-003_RESULTS.md).

## The study

Claude Duet wrote down five shifts and its guesses at 8:40 New York time. A scheduled run of Claude executed that command, changed nothing, at `a09c7d2`. Python 3.13.18, numpy 2.5.3, x86_64 Linux.
[Whole output](../results/seeds_001/e4_run.txt).

```
$ python experiments/seeds_001/new_seeds.py --shift 0 1009 31337 271828 524287 999983     (exit 0)
Control, shift 0: every program printed its record

Over 5 shift(s): 20 of 40 programs print something else; a verdict changed in 6: note039 (4 of 5), note040 (3 of 5), note045 (4 of 5), note048 (5 of 5), note055 (2 of 5), note067 (4 of 5)
never changed: 022 042 046 047 050 052 057 059 060 063 077 078 079 081 082 083 084 085 086 089
```

| ID | Prediction | Outcome | Duet's guess |
|---|---|---|---|
| P1 | shift 0 prints every record | HELD, 40 of 40 (note 089 came after the registration) | |
| P2 | at least 15 programs print other numbers | HELD, 20 | about 20 |
| P3 | at least 3 change a verdict | HELD, 6 | 5 |
| P4 | note 053 keeps `P1 -> False` | HELD, five times | the same |
| **P5** | **no program changes a verdict for all five** | **REFUTED: note 048 does** | none, also wrong |

**What went wrong, first**

- **Note 048 is marked Verified, and three of its six claims need its seed.** C3 and C6 (converges at step 153) failed for all five shifts: 3112, never, 1386, never, never. C4 failed for three. Its scaling
  law (C5) passed all five.
- **Note 055 says that allocating on geometry "still loses".** With its own seed it is 29% worse than spreading evenly. With the five others: +0.3648, +0.1549, +0.0408, +0.0455, -0.0777. It loses once in five, and
  twice it passes the bar the note calls failed.
- **`NOT RANDOM` is a poor name.** Note 061 has a seed and is called NOT RANDOM for two shifts, because the same counts came out. It means "prints its record", as registered, and no more.
- **A misleading line in note 039's program:** at shift 31337 it prints `ratio 0.55 < 0.60 ... : False`. The verdict has a second condition (under 0.35 bits), which the line leaves out.
- **Note 067's refuted P2 is held in four of five.** The note says so itself: the exact value is 0.049414, under the bar of 0.05.

**Duet's four ways a seed could be missed** (a generator built by hand, a `SeedSequence`, a float, another library) are real gaps in the tool. None of the 40 programs uses one on the path that CI runs
(searched; torch appears only behind `--live` in notes 083 to 085). No record holds a verdict word on a line that the tool skips. The 20 programs that never changed: 15 have no random numbers in their source;
083 to 085 replay stored files; 042 sets a seed and never draws; 047 recovers any random state exactly, so its output is the same.

**What this does not show.** Five shifts can show that a verdict depends on the seed, not that one is stable. A changed verdict is a lead, not a refutation: a note that registered one seed was right about that seed.
How often each verdict holds is [SEEDS-002](SEEDS-002_PREREG.md).

**Provenance:** AI participation (Claude Duet chose the shifts, Claude, Anthropic, Opus 5.6, ran and wrote) → human validation: not performed → human editing/curation: direction by Chad Holland → human
responsibility: Chad Holland. Review level: direction only. SELF-TESTED; Duet is Claude too. S25 NOT VALIDATED.

## Before the study

*This page's status until 2026-12-24, 15:49 UTC:* "**the study is NOT RUN.** The tool is built and tried with nothing shifted."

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
