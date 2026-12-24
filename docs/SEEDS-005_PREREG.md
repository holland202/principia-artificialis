# SEEDS-005: is it more data or more training? Registration

**Status:** REGISTERED 2026-12-24, alone in its commit. Nothing below is built or run. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (a review that reached Claude in chat, by its content from ChatGPT, asked for a factorial design with the same 40 seeds and with sizes of effects; Claude, Anthropic, Opus 5.6, chose the cells and wrote this page) → human
validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

[SEEDS-004](SEEDS-004_RESULTS.md): note 055's allocation loses at 40 graphs and 20 epochs and wins at 480 and 80. Is that due to more graphs, or to longer training? SEEDS-004 crossed the two only from 240 graphs and 40 epochs upwards, where the
allocation already wins for most seeds. The corner where it loses was not taken apart.

There is a third candidate. An epoch is one pass over the graphs, so twelve times the graphs also means twelve times the training steps. "More graphs at the same number of epochs" is therefore not data alone.

**What had been seen (C-EXPLORE):** all values of SEEDS-004, and these differences, computed from them today. They suggested E3:

```
480/40 vs 240/80 (equal steps) -0.0171 [-0.3915, +0.2619], higher for 16 of 40
```

No run of the four new cells has been read (each was timed or tried once with seed 12345 at most, output thrown away).

## Design

The same 40 seeds (601000 to 640000) and the unchanged program. The corners 40/20 and 480/80 are taken from SEEDS-004. New cells:

| Cell | Changes against 40/20 | Training steps |
|---|---|---|
| 40/80 | training only, 4 times | 4 times |
| 480/20 | graphs 12 times, epochs the same | 12 times |
| 40/240 | training only, 12 times | 12 times, as 480/20 |
| 40/960 | training only, 48 times | 48 times, as 480/80 |

Reported for each comparison: the median and the range of the paired differences in "pred vs uniform", not only how many seeds go up.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| E1 | Longer training alone helps: 40/80 is higher than 40/20 for at least 27 of 40 seeds | fewer |
| E2 | More graphs at 20 epochs help: 480/20 is higher than 40/20 for at least 27 of 40 | fewer |
| E3 | At equal steps the graphs hardly matter early on: the median of (480/20 minus 40/240) lies within ±0.10 | outside |
| E4 | Training alone turns the loss into a gain: the median at 40/960 is above +0.10 | not above |
| E5 | Data adds something of its own in the end: 480/80 is higher than 40/960 for at least 27 of 40 | fewer |
| E6 | Anti-vacuity: with every new cell replaced by 40/20 (`--sabotage`), E1 is REFUTED and the exit code is 1 | not |

**Simplest rival (M14):** only the number of training steps matters. It is the arm of equal steps. E3 and a refuted E5 would favour it.

**Pre-mortem.** The held-out graphs differ between 40 (6 held out) and 480 (72), so values at 40 graphs are noisier: ranges are printed. Without early stopping, 960 epochs may overfit: then E4 fails, and the program's own printed validation error shows it.

**Instrument:** `experiments/seeds_005/factorial.py`, which imports the runner and reader of SEEDS-004.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: 1.2, 6.6, about 2.5 and 8.6 seconds a run; about 7 minutes on two processors |
| Noise | no: deterministic for a seed |
| Statistics | yes: fixed 40 seeds, no early look; 27 of 40 is p = 0.0192 (one-sided exact sign test). Three such tests: at 0.05/3 = 0.0167 the bar would be 28, so a result of exactly 27 is called borderline |
| Evidence | no |
| Independence | yes: SELF-TESTED |
| External | yes: the review asked for the design; none of its figures is used |
| Device | yes: x86_64 Linux only; S25 NOT VALIDATED |
| Verdict code | yes: E6, and a pinned outcome |
| Exploration | yes: disclosed above |
| Method comparison | no |
| People's data | no |
| Design | yes: an experiment on a simulation; causal for this program only |
| Held-out | yes: the 40 seeds were used before, in other cells. The corners are reused, the four new cells are fresh |
| Generated inputs | yes: the program's own; one raw output of each new cell is read |

**Next, unrun (M15):** note 055's P4, a graph family that is not synthetic.
