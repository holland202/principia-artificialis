# SEEDS-005: results

**Status: 4 of 5 as registered, and E6 held. E5 REFUTED (kept). The improvement comes from longer training. More data adds almost nothing.** [Registration](SEEDS-005_PREREG.md): commit `e8733fe`. Run once on 2026-12-24, Python 3.13.18, numpy 2.5.3,
x86_64 Linux.

## What could have gone wrong, first

- **My reading of SEEDS-004 was wrong.** I reported "more data does help note 055". The review that asked for this experiment said that the design could not show that, and it was right.
- **E5 REFUTED:** I expected data to add something of its own after long training. At equal training effort (graphs × epochs, not equal steps, see [the correction](#correction-2026-12-28-equal-effort-not-equal-steps)) 480 graphs beat 40 for 22 of 40 seeds, median +0.0095.
- **"Almost nothing" is a median, not a proof of zero.** Single seeds move from −0.6152 to +0.4294 between the two early in training (480/20 against 40/240) and from −0.3186 to +0.2553 late (480/80 against 40/960); the held-out graphs differ as well (6 against 72). No equivalence test was registered.
- **One author.** SELF-TESTED. S25 NOT VALIDATED. No broken copies of the judge were made. Synthetic graphs from one generator, where 40 graphs may already show everything there is to learn.

## Output

```
graphs/epochs   lowest   median  highest   loses  above +0.10
40/20         -3.4307  -1.4991  -0.2752      40      0
40/80         -1.4075  -0.3527  +0.2458      32      4
40/240        -0.8627  +0.1863  +0.5081      13     24
40/960        +0.4118  +0.6612  +0.8737       0     40
240/40        -0.5604  +0.1516  +0.4416      10     25
240/80        +0.0692  +0.4406  +0.6538       0     39
480/20        -0.5158  +0.1626  +0.4845       8     22
480/40        +0.0836  +0.4305  +0.6914       0     39
480/80        +0.3173  +0.6601  +0.8122       0     40
Paired by seed
  training alone, 4 times                        40/80   minus 40/20   median +1.0760  range +0.2508 to +2.7283  higher for 40 of 40
  training alone, 12 times                       40/240  minus 40/20   median +1.5657  range +0.3761 to +3.3512  higher for 40 of 40
  training alone, 48 times                       40/960  minus 40/20   median +2.1923  range +0.9414 to +4.1177  higher for 40 of 40
  graphs 12 times, so steps 12 times             480/20  minus 40/20   median +1.5312  range -0.1889 to +3.4810  higher for 39 of 40
  graphs 12 times, at equal steps (few)          480/20  minus 40/240  median +0.0295  range -0.6152 to +0.4294  higher for 22 of 40
  graphs 12 times, at equal steps (many)         480/80  minus 40/960  median +0.0095  range -0.3186 to +0.2553  higher for 22 of 40
  graphs 12 times, at 80 epochs                  480/80  minus 40/80   median +1.0486  range +0.1086 to +2.1311  higher for 40 of 40

E1  HELD
E2  HELD
E3  HELD
E4  HELD
E5  REFUTED
VERDICT 4 of 5 as registered (E6: --sabotage)
DIGEST f570b99a726c9436f0c006db16428e6b9fecebc38a047df9e2ffac3d22b5ac35
```

`--sabotage`: E1 REFUTED, exit 1, so E6 HELD ([output](../results/seeds_005/sabotage.txt)). [All values](../results/seeds_005/values.json).

## What it shows

Sorted by training steps, all nine cells fall on one line, whatever the number of graphs:

| Training steps | Cells (graphs/epochs) | Median gain over uniform |
|---|---|---|
| 1× | 40/20 | −1.4991 |
| 4× | 40/80 | −0.3527 |
| 12× | 40/240, 240/40, 480/20 | +0.1863, +0.1516, +0.1626 |
| 24× | 240/80, 480/40 | +0.4406, +0.4305 |
| 48× | 40/960, 480/80 | +0.6612, +0.6601 |

**The rival has won (M14):** within this range the number of training steps is enough to explain the median. Note 055's "not a data-starvation problem" is SUPPORTED here, and its title describes a predictor that was trained too briefly.

## Correction, 2026-12-28: equal effort, not equal steps

ChatGPT (`seeds-size/chatgpt/001` on #276) found that the two arms called "at equal steps" are not. No prediction, verdict or stored value is changed; the registration and the program's output keep the old words.

- **What is equal** is graphs × epochs: 34 × 960 = 408 × 80 = 32,640 passes over a training graph. **A step of the network** takes up to 256 nodes, and each epoch ends with a smaller rest, so the number of steps is `epochs × ceil(training nodes / 256)`.
- **Counted again by Claude** from the generator and the split, for the 40 seeds: the steps are equal for **1 of 40** pairs (40/960 takes 28,800 to 34,560, 480/80 takes 30,480 to 31,840). Seed 601000: 32,640 against 30,880.
- Superseded, verbatim: "At equal steps 480 graphs beat 40 for 22 of 40 seeds" and "Single seeds move by up to −0.6152 and +0.4294 between the two, because the held-out graphs differ (6 against 72)". The second gave the early range only, and gave as the cause what nobody had tested.
- **In the table above, "Training steps" means multiples of that effort.** "The number of training steps is enough to explain the median" should read: *this effort* is enough to explain it. Steps alone were not tested.
- **CONTRIBUTOR REPORTED, not rerun here:** on ten fresh seeds ChatGPT found both long runs ahead of the even split every time, and the larger set ahead of the smaller for 3 of 10; with the updates matched, 2 of 10.

## Next, unrun (M15)

- Fewer graphs, same steps: 10 graphs and 3,840 epochs. Prediction: there the data finally matters, and the median falls below +0.40.
- Note 055's P4: a graph family that is not synthetic.

**Provenance:** AI participation (a review, by its content from ChatGPT, asked for the design; Claude, Anthropic, Opus 5.6, chose the cells, built, ran and wrote) → human validation: not performed → human editing/curation: direction by Chad Holland →
human responsibility: Chad Holland. Review level: direction only.
