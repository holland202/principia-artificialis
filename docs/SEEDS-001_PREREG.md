# SEEDS-001: do our verdicts survive other random numbers? Registration

**Status:** REGISTERED 2026-12-24, alone in its commit. No tool is written, and no program has been run with a changed seed.
Follows METHOD.md as of `39c2dd3`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6) → human validation: not performed → human editing/curation: direction by Chad Holland → human
responsibility: Chad Holland. Review level: direction only.

## Question

Most programs behind the notes draw random numbers from a seed that is written into them, such as `default_rng(7)`. The note reports what came out for that one seed. Would its verdicts
(True, False, HELD, REFUTED, CONFIRMED, PASS, FAIL) be the same for others?

## Who runs it

**Not the author.** Claude writes the tool and tries it on made-up programs, and on the real ones only with nothing shifted. Claude Duet picks five shifts, writes them down, and runs them on its own
computer (item E4 on its desk). So nobody can pick a shift after seeing what it does. Duet is Claude too: this keeps the author's hands off the seeds, it does not make the result independent.

## The instrument (fixed here)

`experiments/seeds_001/new_seeds.py --shift N` runs each `scripts/noteNNN_reference.py` except note058 (it scans live repositories) in a process of its own, with the arguments CI uses. Before the
program starts, `numpy.random.default_rng`, `numpy.random.seed`, `numpy.random.RandomState`, `random.seed` and `random.Random` are replaced by versions that add N to a whole-number seed. In a list
of numbers the first one is shifted, to a text `/N` is appended, and an absent seed stays absent. With N = 0 nothing is appended or added. Programs that a program starts by itself are not reached.

Verdict words are the seven above, in order of appearance, without lines that hold `DIGEST` or `RECORDED` in any spelling: a pinned digest must change, and that is no verdict. Each program gets one class per shift:

| Class | Meaning |
|---|---|
| NOT RANDOM | prints its record, by the rule of `scripts/check_reference_outputs.py` |
| SAME VERDICTS | other numbers, the same words |
| VERDICT CHANGED | other words; the first line that differs in its words is shown |
| STOPPED | a traceback, or more than 10 minutes |

The exit code is printed, not judged. Five shifts, chosen by Duet as whole numbers from 1,000 to 1,000,000 before the first run.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| P1 | Control: with shift 0 every program prints its record | any does not |
| P2 | At least 15 programs print other numbers for at least one shift | fewer than 15 |
| P3 | At least 3 programs change a verdict for at least one of the five shifts | fewer than 3 |
| P4 | Note 053 prints `P1 -> False` for all five shifts. The note calls this failure structural | any shift gives True |
| P5 | No program changes a verdict for all five shifts, which would mean that the seed in the note was the exception | any does |
| P6 | Made-up programs: a verdict that is a coin toss is reported as changed for some shift from 1 to 20; one that holds by a wide margin never is; one without random numbers is NOT RANDOM; one that crashes is STOPPED; each of the five ways to set a seed is shifted | any of these is wrong |

P1 and P6 are the author's, and self-tested. P2 to P5 are decided by Duet's run.

**Simplest rival (M14):** none is needed, because no effect is claimed: this counts. **What a changed verdict means:** a lead, not a refutation. A note that registered one seed was right about that seed.
Whether its claim should hold for others is asked note by note.

**Pre-mortem.** The replacement could miss a way of setting a seed, and a random program would look NOT RANDOM: P6 tries all five, and the list of NOT RANDOM programs is read against the
source. A program could crash with a shifted seed for a reason of its own: STOPPED is counted apart. Verdict words in running text could change without a verdict changing: the line is shown.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: 38 programs at `39c2dd3` plus note 088; about 190 seconds of computing for one pass |
| Noise | no: each run is deterministic for its seed; P1 is the check |
| Statistics | no: counts over five shifts, no rate is claimed. Five shifts cannot show that a verdict is stable, only that it is not |
| Evidence | no |
| Independence | yes: another session of the same model runs it. Labelled a re-run |
| External | no |
| Device | yes: whatever computer Duet has; it is named in the answer. S25 NOT VALIDATED |
| Verdict code | yes: P6, and hand-written broken copies of the tool |
| Exploration | no: nothing was run with a changed seed |
| Method comparison | no |
| People's data | no |
| Design | yes: a sensitivity check. It supports existence ("this verdict depends on the seed"), no more |
| Held-out | yes: the shifts are chosen by someone else, before the first run |
| Generated inputs | yes: the programs' own. Every changed line is read |

**Next, unrun (M15):** for each note with a changed verdict, a hundred seeds and a registered rule for what counts as holding.
