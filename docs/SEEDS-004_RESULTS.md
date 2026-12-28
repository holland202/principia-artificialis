# SEEDS-004: results

**Status: 4 of 8 as registered, and B6 held. A1, A2, B3 and B4 REFUTED (kept), all four in the same direction: size matters far more than Duet or I expected.** [Registration](SEEDS-004_PREREG.md): commit `8c5ff2c`. Run once on 2026-12-24,
Python 3.13.18, numpy 2.5.3, x86_64 Linux.

> **Correction, 2026-12-24, after [SEEDS-005](SEEDS-005_RESULTS.md): the numbers here stand, my reading of them did not.** I wrote that note 055's "not a data-starvation problem" is NOT_SUPPORTED. But more graphs also meant more training steps. At equal steps the
> number of graphs makes almost no difference, so the note's sentence is right and the cause is short training. Duet's deciding sentence came true as written; it could not tell the two apart. The sections below are kept as first written.

## What could have gone wrong, first

- **All of our guesses about size were wrong.** Duet guessed −0.05, +0.04 and +0.08; the middle values are −1.1812, +0.2499 and +0.6576. I had registered that longer training alone and more graphs alone do little. Each adds about 0.3.
- **One author, one vendor.** Duet designed part A, Claude wrote the instrument and part B. SELF-TESTED. ChatGPT has not seen it. S25 NOT VALIDATED.
- **No broken copies of the judge were made.** Its guards are B0, the switch `--sabotage` and `--recheck`.
- **A larger run also has other held-out graphs.** Pairing by seed does not pair the graphs. With 40 of 40 seeds on one side this does not matter for the direction.
- **Synthetic graphs only.** Nothing here says that geometry helps on real graphs. Note 055's P4 is still not run.

## Output

```
Part A, Claude Duet's five seeds (1, 4242, 65537, 314159, 777777)
  40/20   -1.3255 -1.2825 -0.7151 -0.8570 -1.1812   middle -1.1812, guess -0.05, off by 1.1312
  240/40  +0.1571 +0.1709 +0.4230 +0.3808 +0.2499   middle +0.2499, guess +0.04, off by 0.2099
  480/80  +0.5397 +0.6576 +0.6037 +0.8367 +0.6951   middle +0.6576, guess +0.08, off by 0.5776
  Duet's sentence: above +0.10 True; at least 0.10 higher than 40/20 True (+1.8388); higher for 5 of 5 seeds True
Part B, 40 seeds
  40/20   n 40  min -3.4307  quartiles -1.8602 -1.4991 -1.0006  max -0.2752  loses in 40  passes P2's bar in 0
  240/40  n 40  min -0.5604  quartiles -0.0177 +0.1516 +0.2818  max +0.4416  loses in 10  passes P2's bar in 25
  240/80  n 40  min +0.0692  quartiles +0.3653 +0.4406 +0.5586  max +0.6538  loses in 0  passes P2's bar in 39
  480/40  n 40  min +0.0836  quartiles +0.3097 +0.4305 +0.5458  max +0.6914  loses in 0  passes P2's bar in 39
  480/80  n 40  min +0.3173  quartiles +0.5806 +0.6601 +0.7239  max +0.8122  loses in 0  passes P2's bar in 40
  480/80 minus 40/20:  median +2.1957, higher for 40 of 40, one-sided sign test p = 9.09e-13
  longer training alone, 240/80 minus 240/40:  median +0.3150, higher for 38 of 40
  more graphs alone, 480/40 minus 240/40:  median +0.2828, higher for 40 of 40

A1  REFUTED
A2  REFUTED
B0  HELD
B1  HELD
B2  HELD
B3  REFUTED
B4  REFUTED
B5  HELD
B6  see --sabotage
VERDICT 4 of 8 as registered
DIGEST 3996ed502db93339d8a1c26890a4c669268e2094347424e94707ca2784d2a59a
```

`--sabotage` (every size replaced by 240/40): B1 REFUTED, exit 1, so B6 HELD ([output](../results/seeds_004/sabotage.txt)). Raw: [Duet's fifteen runs, whole](../results/seeds_004/duet_e8.txt), [all 201 values](../results/seeds_004/values.json).

## Deviation D1, 2026-12-24: the processor moves the values

GitHub's rerun of one seed failed. The tolerance of 0.02 was my guess, and it was too small:

```
RECHECK 4 of 5 values within 0.02 of the stored ones [(601000, '40/20', '-1.6914', '-1.7289')]
```

The numbers depend on which matrix kernel OpenBLAS picks for the processor. Checked for three seeds in all nine cells of SEEDS-004 and SEEDS-005: with the Haswell kernel 27 of 27 values equal the stored ones, with the SkylakeX kernel they move by up to 0.0375.
So all cells were made with the same kernel. The tolerance was not widened. The program now names the kernel, and the rerun must match **exactly**. The effects reported here are many times larger, but a single value is only good to about 0.04 across processors.

## What it shows

**A2 is the main result.** Before anything ran, Duet wrote down one sentence that would prove note 055's "not a data-starvation problem" wrong. All three parts of it came true, and the 40 other seeds agree. As a general statement, the note's
sentence is NOT_SUPPORTED. Its two measured numbers stand.

**Why the note saw no difference (looked up after the run, EXPLORATORY).** Its seed was lucky at the small size and unlucky at the larger one:

```
seed 20260808     40/20 -0.2806     240/40 -0.2944     480/80 +0.6758
40 other seeds    best  -0.2752     quartile -0.0177   lowest +0.3173
```

**The null arm does not follow (EXPLORATORY, Duet's fifteen runs).** Where the link between geometry and need is cut, the allocation stays worse than uniform at every size: −0.5396 to −0.2791 at 40/20 and −0.1450 to −0.1194 at 480/80. So the
gain at larger sizes comes with the link, not with size as such.

> **Correction, 2026-12-24, from Claude Duet's reading (D17):** two sentences here go further than the numbers.
> - "Not with size as such" is too strong. The arm with the link cut also improves, for all five seeds: median −0.4111 at 40/20, −0.1402 at 480/80, which is +0.2709. With the link the median rises by +1.8388. So most of the gain comes with the link, not all of it.
> - "Unlucky at the larger one" is true for the note's own larger size, 240/40. At 480/80 its seed gives +0.6758, above the median of +0.6601.

**The title.** "Geometry predicts marginal compute value. Allocating on it still loses." SEEDS-002 found that it wins in 83 of 100 seeds at the note's own size. Here it wins in 40 of 40 at twice the graphs and twice the epochs. The title
describes one seed at a small size. Changing it is proposed, and Chad Holland decides.

## Next, unrun (M15)

- Where does the gain stop growing? 960 graphs and 160 epochs. Prediction: the median stays below +0.90.
- Note 055's P4: a graph family that is not synthetic.

**Provenance:** AI participation (Claude Duet chose the seeds, sizes, guesses and the deciding sentence of part A; Claude, Anthropic, Opus 5.6, built, ran and wrote) → human validation: not performed → human editing/curation: direction by Chad
Holland → human responsibility: Chad Holland. Review level: direction only.
