# SEEDS-004: does more data help note 055 after all? Registration

**Status:** REGISTERED 2026-12-24, alone in its commit. Nothing below is built or run. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go into the results.
(SEEDS-003 is the follow-up on verdicts that the tool of SEEDS-001 could not see, on [#275](https://github.com/holland202/principia-artificialis/pull/275).)

**Provenance:** AI participation (Claude Duet chose the seeds, sizes and guesses of part A; Claude, Anthropic, Opus 5.6, wrote part B and this page) → human validation: not performed → human editing/curation: direction by Chad Holland
→ human responsibility: Chad Holland. Review level: direction only.

## Question

[Note 055](../research_notes/note055_kx_marginal_utility.md) says that six times the data did not help its allocation, so the gap "is not a data-starvation problem". It compared two sizes, 40 graphs with 20 epochs and 240 with 40, each with
one seed. Over other seeds: does the gain over uniform ("pred vs uniform") grow with size?

**What had been seen before (C-EXPLORE).** At 240 graphs and 40 epochs: the note's seed, the five shifts of SEEDS-001 and the 100 of SEEDS-002 (median +0.1850). At any other size: only the note's own table (−0.2806 at 40/20). For timing, the
program ran once per size with the note's own seed and its output was thrown away unread.

## Part A: Claude Duet's experiment, exactly as it wrote it down before anything ran

Seeds 1, 4242, 65537, 314159, 777777. The program is `scripts/note055_reference.py` at `a09c7d2`, unchanged.

```
for S in 1 4242 65537 314159 777777; do
  for GE in "40 20" "240 40" "480 80"; do
    set -- $GE
    python scripts/note055_reference.py --seed $S --graphs $1 --epochs $2
  done
done
```

Duet's guesses for the middle value over the five seeds: −0.05 at 40/20, +0.04 at 240/40, +0.08 at 480/80. It said that its guess for 240/40 leans on the five values of SEEDS-001. Its sentence that would prove the note wrong:

> the middle value of pred vs uniform at 480 graphs and 80 epochs is above +0.10, and at least 0.10 higher than at 40 graphs and 20 epochs, with at least 4 of the 5 seeds higher at 480/80 than at 40/20.

| ID | Prediction | Precisely wrong if |
|---|---|---|
| A1 | Each of the three guesses is within 0.10 of the middle value (the width is Claude's, Duet named none) | any is further away |
| A2 | Duet's sentence does not come true (its guesses imply this) | all three parts of it come true |

## Part B: Claude's extension, more seeds, and size taken apart

Five seeds are few: in SEEDS-002 half of all values lay between +0.04 and +0.31 at one size. And Duet's sizes change graphs and epochs together. So: 40 fresh seeds, 601000, 602000, … 640000, at five sizes: 40/20, 240/40, 240/80, 480/40, 480/80.
The step of 1000 keeps the seeds that the program derives (seed + 1, seed + graph number) apart.

| ID | Prediction | Precisely wrong if |
|---|---|---|
| B0 | Control: the note's seed 20260808 at 240/40 prints −0.2944, and all 200 runs give a value | not |
| B1 | The gain is higher at 480/80 than at 40/20 for at least 27 of 40 seeds (one-sided exact sign test, p = 0.0192 at 27) | fewer |
| B2 | The median gain at 480/80 is above +0.10, the note's own bar | not above |
| B3 | Longer training alone does little: the median of (240/80 minus 240/40), seed by seed, lies within ±0.10 | outside |
| B4 | More graphs alone do little: the median of (480/40 minus 240/40) lies within ±0.10 | outside |
| B5 | P2's bar (> +0.10) is passed by at least 8 more seeds at 480/80 than at 40/20 | fewer |
| B6 | Anti-vacuity: with every size replaced by 240/40 (`--sabotage`), B1 is REFUTED and the exit code is 1 | not |

**Simplest rival (M14):** the differences between sizes are seed noise. It is an arm: B1 is a paired test against it, and B6 shows what no effect looks like.

**What each outcome means.** B1 and B2 held: the note's general sentence is NOT_SUPPORTED, its two measured numbers stand. B1 refuted: more data was not shown to help over this range, which agrees with the note without proving it.

**Instrument:** `experiments/seeds_004/size.py`. It starts the real program and reads the line `pred … vs uniform` of the coupled block, so a run whose gate P0 fails still counts. Values as printed, four decimals. It pins its outcome after the run.

**Pre-mortem.** (1) The first `pred` line is taken from the decoupled block: B0 would miss −0.2944. (2) A different size changes the held-out graphs, too: pairing by seed does not pair the graphs, so the test is weaker than it looks, not wrong.
(3) A harness gate fails for tiny sizes and no value is printed: counted, B0 is then REFUTED.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: measured 0.6 s at 40/20, 8.9 at 240/80, 10.2 at 480/40, 16.3 at 480/80; 200 runs take about 15 minutes on two processors |
| Noise | no: deterministic for a seed on one machine (B0); numbers move slightly between processors, as REFPIN-001 found |
| Statistics | yes: fixed 40 seeds, no early look, one exact test (B1). B2 to B5 describe |
| Evidence | no |
| Independence | yes: Duet is Claude too. SELF-TESTED |
| External | no |
| Device | yes: x86_64 Linux only; S25 NOT VALIDATED |
| Verdict code | yes: B6, and a pinned outcome |
| Exploration | yes: disclosed above |
| Method comparison | no: arms of one program, not research methods |
| People's data | no |
| Design | yes: a simulation on synthetic graphs. It supports a statement about this program, not about real graphs |
| Held-out | yes: fresh seeds; nothing is tuned |
| Generated inputs | yes: the program's own generator; the values of every run are stored and a sample is read |

**Next, unrun (M15):** note 055's own P4, a graph family that is not synthetic.
