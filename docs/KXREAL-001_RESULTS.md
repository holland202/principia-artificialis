# KXREAL-001: results

**Status: 2 of 7 as registered; K6 and K9 held. K1, K2, K4, K5 and K8 REFUTED (kept). On two real power grids note 055's allocation does not reliably beat an even split.** [Registration](KXREAL-001_PREREG.md): `caa8d3d`. [Deviation 1](KXREAL-001_DEVIATION_1.md),
before the run: `82c4ad7`. Run once on 2026-12-24, Python 3.13, numpy 2.5.3, x86_64 Linux: `2b782a0`.

## What could have gone wrong, first

- **The registration missed a rival.** A try on a made-up signal showed that beating the even split need not involve the graph. I added the arm `hop` before the run.
- **K7 held, and it says less than it sounds.** Its bar, `hop`, turned out equal to the even split in one direction and worse in the other. From FR to PL the predictor "beats" it while losing to the even split, and it is hardly better than the same network with shuffled features (−0.0486 against −0.0595).
- **The training seed decides much.** From PL to FR the ten seeds run from −0.2203 to +0.3109. A single run could have told either story.
- **A few buses carry the loss** (EXPLORATORY): the worst 1% have 37.4% of it in PL and 23.6% in FR. So these gains rest on a few places in each grid. *Corrected on 2026-12-24: the second sentence did not follow from the first, and it is half wrong. See [the correction](#correction-2026-12-24-where-the-gain-sits).*
- **Two grids, many states of each.** 15 files are not 15 independent networks. The noise and the task are ours.
- **Self-tested.** One author, no broken copies of the judge, S25 NOT VALIDATED.

## Output

Gain over the even split, median of ten seeds and the range:

```
0.1 PL->FR   gain over uniform: median [lowest, highest]
    oracle    +0.8209
    hop       +0.0000
    size      -0.5118
    pred      +0.0681  [-0.2203, +0.3109]
    clipped   +0.0140  [-0.2986, +0.2898]
    synthetic -0.0906  [-0.4288, +0.0781]
    shuffled  -0.0846  [-0.1144, -0.0747]

0.1 FR->PL   gain over uniform: median [lowest, highest]
    oracle    +0.8065
    hop       -0.3780
    size      +0.1113
    pred      -0.0486  [-0.2197, +0.0191]
    clipped   -0.0003  [-0.1414, +0.1838]
    synthetic +0.0902  [-0.0523, +0.1580]
    shuffled  -0.0595  [-0.1527, +0.0043]

planted PL->FR   gain over uniform: median [lowest, highest]
    oracle    +1.0000
    hop       +0.0000
    pred      +0.7295  [+0.6455, +0.8042]
    shuffled  -0.4982  [-0.5554, -0.4574]

planted FR->PL   gain over uniform: median [lowest, highest]
    oracle    +1.0000
    hop       +0.0000
    pred      +0.9545  [+0.9356, +0.9743]
    shuffled  -0.1660  [-0.1906, -0.1330]

G0 oracle wins, shuffled does not   PASS
G1 a planted need is found          PASS

pred, median per grid
    case1888rte -0.0461
    case1951rte +0.0861
    case2848rte +0.1213
    case2868rte +0.1317
    case6468rte +0.0739
    case6470rte +0.0481
    case6495rte +0.0272
    case6515rte -0.0372
    case2383wp  -0.2992
    case2736sp  -0.0627
    case2737sop -0.0953
    case2746wop -0.1958
    case2746wp  -0.0207
    case3012wp  -0.2444
    case3375wp  +0.2103

K1  REFUTED
K2  REFUTED
K3  HELD
K4  REFUTED
K5  REFUTED
K7  HELD
K8  REFUTED
VERDICT 2 of 7 as registered (K6 and K9: --sabotage)
```

Reported without predictions, at two other noise levels:

```
0.03 PL->FR   gain over uniform: median [lowest, highest]
    oracle    +0.9482
    hop       -0.0477
    size      -0.8884
    pred      +0.3064  [-0.0928, +0.6032]
    clipped   +0.2657  [-0.2068, +0.6702]
    synthetic -0.2509  [-0.7832, -0.0118]
    shuffled  -0.0192  [-0.0535, +0.1213]

0.03 FR->PL   gain over uniform: median [lowest, highest]
    oracle    +0.9322
    hop       -0.7504
    size      +0.0648
    pred      -0.0432  [-0.2822, +0.1542]
    clipped   -0.0488  [-0.1206, +0.3187]
    synthetic +0.0595  [-0.2480, +0.1816]
    shuffled  -0.0030  [-0.0346, +0.0683]

0.3 PL->FR   gain over uniform: median [lowest, highest]
    oracle    +0.5407
    hop       +0.0000
    size      -0.4470
    pred      -0.3400  [-0.4957, -0.1147]
    clipped   -0.3798  [-0.4720, -0.1929]
    synthetic -0.2628  [-0.4351, -0.0225]
    shuffled  -0.2256  [-0.3038, -0.1933]

0.3 FR->PL   gain over uniform: median [lowest, highest]
    oracle    +0.5417
    hop       -0.1872
    size      +0.1257
    pred      -0.0969  [-0.2245, +0.0049]
    clipped   -0.0751  [-0.1513, -0.0153]
    synthetic -0.0251  [-0.1205, +0.0356]
    shuffled  -0.0432  [-0.0908, -0.0239]
```

[Whole output](../results/kxreal_001/run.txt), [all values](../results/kxreal_001/values.json), [sabotage](../results/kxreal_001/sabotage.txt): with constant features K1 and K7 are REFUTED, exit 1, so K6 and K9 HELD. One direction and seed run again: largest relative difference 1.04e-11.

## The predictions

| ID | Outcome | What it was |
|---|---|---|
| K1 | **REFUTED** | the method carries over (more than +0.10 in both): +0.0681 and −0.0486 |
| K2 | **REFUTED** | the plain size rule is as good: true from FR to PL (+0.1113 against −0.0486), badly false from PL to FR (−0.5118 against +0.0681) |
| K3 | HELD | less than half of the oracle's gain (+0.8209, +0.8065) |
| K4 | **REFUTED** | above 0 in at least 12 of 15 grids: it is 7 |
| K5 | **REFUTED** | the network trained on our own graphs never gains: −0.0906 and +0.0902 |
| K7 | HELD | better than a network that sees no shape; see the warning above |
| K8 | **REFUTED** | `hop` beats the even split somewhere: +0.0000 and −0.3780 |

## What it shows

**The instrument can say "wins" on these grids.** With a need planted by us, the same code on the same grids gains +0.7295 and +0.9545. With the need that comes from the stored angles it does not. So the real graphs alone do not stop the method. Interpretation: here the need follows from the shape only in part, and differently in the two countries, while note 055's generator had tied the two together. The planted need also lacks the few extreme buses of the real signal; which of the two matters more was not tested.

**Shape is not empty, but what is learned stays at home (EXPLORATORY, after the run).** Trained and judged on the same buses, which proves nothing about new ones, the network gains about +0.4 in both countries:

```
PL->PL IN-SAMPLE pred +0.3780 +0.4292 +0.4059   oracle +0.8065
FR->FR IN-SAMPLE pred +0.4041 +0.3795 +0.3494   oracle +0.8209
```

**For note 055.** SEEDS-005 found that its allocation wins on synthetic graphs after long training. That stands. It is a statement about graphs where the need follows from the shape by construction. For these two grids and this task, "geometry predicts marginal compute value" is NOT_SUPPORTED as a rule that carries from one network to another.

| Validity axis | |
|---|---|
| Mathematical | the loss is exact in closed form; nothing is proved |
| Implementation | PASS: both gates, both controls |
| Empirical | two networks, one signal; no claim about other networks, language models or running a grid |

## Correction, 2026-12-24: where the gain sits

Claude Duet read this page and objected: where the *loss* sits does not show where the *gain* comes from. That is right, so it was measured, bus by bus, with [where.py](../experiments/kxreal_001/where.py) (EXPLORATORY, after the run; the sums give the stored gains; [all seeds](../results/kxreal_001/where.txt)):

| Median of ten seeds | PL → FR | FR → PL |
|---|---|---|
| gain, as above | +0.0681 | −0.0486 |
| share of all differences that sits in 1% of the buses | 0.257 | 0.333 |
| **gain without that 1%** | **+0.0514** | **−0.2265** |
| seeds whose sign changes without them | 1 of 10 | 4 of 10 |
| buses better / worse off than with the even split | 0.311 / 0.395 | 0.231 / 0.610 |

- **PL → FR: the sentence was wrong.** The gain hardly depends on the few buses.
- **FR → PL: it holds, and it makes the result worse.** All four seeds with a gain owe it to 1% of the buses. Without them the method loses in ten of ten.
- **New here:** in the median more buses lose than win, in both directions, even where the sum is a gain.

No prediction, verdict or stored value is changed.

## Correction, 2026-12-28: "oracle" is not the best possible, and a rival was missing

After ChatGPT's audit (`realgraphs/chatgpt/001` on #279). No prediction, verdict or stored value is changed: K3 was registered against this comparator and stays.

- **`oracle` means: the greedy allocator, given the true values.** It is not the optimum. The budget is by construction the sum of the costs at which each row's loss is smallest (`losses` in [real.py](../experiments/kxreal_001/real.py)), so the optimum fits into it exactly. The table in the text of #279 called this column "Best possible"; that was wrong.
- **CONTRIBUTOR REPORTED, not rerun here:** the optimum gains +0.8489 (PL → FR) and +0.8207 (FR → PL) against +0.8209 and +0.8065 for the greedy one, which falls short in all 15 files.
- **The simplest rival was missing (CONTRIBUTOR REPORTED):** no smoothing at all, radius 0. At noise 0.1 it gains +0.5840 and +0.2115, beats the predictor for ten of ten seeds in both directions, and spends about 7.7% of the allowance. It makes the result for note 055's method worse, not better.
- **The order of the rows matters.** `allocate` breaks ties by row number (its docstring says so). With the rows reversed, ChatGPT's medians for the predictor move from +0.0681 to +0.3157 and from −0.0486 to −0.3166. So the size of both medians depends on an arbitrary choice; the statement that the method does not carry over in both directions does not.

## Next, unrun (M15)

- Train on one part of a grid, judge on another part at least nine links away. Prediction: the median gain lies above +0.10, because the network then sees the right country.
- Ollivier-Ricci curvature in place of Forman-Ricci, the other half of note 055's P4.

**Data:** MATPOWER case files. French grid: C. Josz, S. Fliscounakis, J. Maeght and P. Panciatici, "AC Power Flow Data in MATPOWER and QCQP Format: iTesla, RTE Snapshots, and PEGASE", [arXiv:1603.01533](https://arxiv.org/abs/1603.01533), CC BY 4.0. Polish grid: provided to MATPOWER by Roman Korab.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6, designed, built, ran and wrote) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
