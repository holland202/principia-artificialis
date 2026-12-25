# KXREAL-001: does note 055's allocation work on real networks? Registration

**Status:** REGISTERED 2026-12-24. Committed together with the feasibility counts only: no allocation arm is built or run. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6, chose the design and wrote this page) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

[Note 055](../research_notes/note055_kx_marginal_utility.md) predicts, from the shape of a graph around a node, where the next unit of compute pays off. All its graphs came from one generator, and the link between shape and need was planted there: grid nodes need 3 hops,
tree nodes 2, clique nodes 1. Its open prediction P4 asks for a graph family that is not synthetic. **When neither the graph nor the need comes from us, does the predictor still beat an even split?**

Only half of P4 is tested. Ollivier-Ricci curvature is not.

## Graphs and signal

Transmission grids from the MATPOWER case files (PyPI wheel `matpower` 8.1.0.2.3.0, pinned by sha256, not copied here):

- **PL:** seven states of the Polish grid. **FR:** eight states of the French grid ([Josz and others, arXiv:1603.01533](https://arxiv.org/abs/1603.01533)). The files say that they represent these networks.
- **Left out before registering:** the PEGASE cases, whose files call their data "fictitious", and `case3120sp`, which stores the angle 0 for every bus.
- **Signal x:** the voltage angle stored for each bus, scaled to mean 0 and variance 1 per grid. We did not make it.
- **Task:** every bus is measured once with noise of variance σ². Averaging over the c-hop neighbourhood A estimates x at bus i with expected squared error `L_i(c) = (mean_A x − x_i)² + σ²/|A|`, exact, no sampling. A wide neighbourhood removes noise and blurs the signal,
  so the best radius differs from bus to bus. η, costs and the hop range 0 to 4 are note 055's.
- **Budget:** the cost of every bus at its own best radius, as in the note.

**Stand-ins (M4):** the measurement noise is ours, and so is the task. The networks and the angles are the files'.

## Design

Train on one country, allocate on the other, both ways: PL→FR and FR→PL. States of one grid resemble each other, so a split inside a country would leak.

Imported unchanged from `scripts/note055_reference.py`: neighbourhoods, nine features, network, trainer, allocator. Hidden 64, learning rate 0.02, epochs so that there are about 36,000 steps (SEEDS-005: short training was why the note lost). Ten training seeds, 0 to 9.
One change: η is divided by its standard deviation over the training buses. That changes no order.

| Arm | What it believes about the next hop |
|---|---|
| uniform | the same for every bus (the note's arm) |
| **size** | noise removed per added bus, `σ²(1/|A_c| − 1/|A_c+1|)/ΔC`: no training, no signal. **The simplest rival (M14)** |
| pred | the network's estimate from the nine features |
| pred, clipped | the same, trained on η cut to its 1st and 99th percentile. Reported, no prediction |
| synthetic | the network trained on 40 of the note's own graphs with its planted need |
| shuffled | pred with the rows of the features shuffled |
| oracle | true η |

Gain = (loss of uniform − loss of the arm) / loss of uniform, pooled over all buses of the tested country. For trained arms: the median of ten seeds.

**Noise level.** σ = 0.1, chosen by a rule from the counts below, not from any arm: the level whose smaller entropy of the best radius over the two countries is largest. The same run at σ = 0.03 and 0.3 is reported, without predictions.

## Feasibility (C-FEAS), printed by `experiments/kxreal_001/grids.py`

```
grid           buses  kept  links  mean links per bus  different angles
PL case2383wp   2383  2383   2886  2.42                 2346
PL case2736sp   2736  2736   3263  2.39                 2693
PL case2737sop  2737  2737   3263  2.38                 2705
PL case2746wop  2746  2746   3299  2.40                 2720
PL case2746wp   2746  2746   3273  2.38                 2725
PL case3012wp   3012  3012   3566  2.37                 2945
PL case3375wp   3374  3374   4068  2.41                 3279
FR case1888rte  1888  1888   2308  2.44                 1804
FR case1951rte  1951  1951   2375  2.43                 1890
FR case2848rte  2848  2848   3442  2.42                 2758
FR case2868rte  2868  2868   3471  2.42                 2805
FR case6468rte  6468  6468   8065  2.49                 6269
FR case6470rte  6470  6470   8066  2.49                 6316
FR case6495rte  6495  6495   8084  2.49                 6323
FR case6515rte  6515  6515   8104  2.49                 6336

best radius, share of buses at 0..4 hops
PL noise 0.01  0.394 0.317 0.152 0.082 0.055  entropy 1.995 bits   largest |eta| 95 sd
PL noise 0.03  0.163 0.335 0.238 0.146 0.118  entropy 2.217 bits   largest |eta| 95 sd
PL noise 0.1   0.035 0.178 0.290 0.227 0.270  entropy 2.127 bits   largest |eta| 91 sd
PL noise 0.3   0.005 0.046 0.161 0.247 0.541  entropy 1.645 bits   largest |eta| 30 sd
FR noise 0.01  0.567 0.254 0.109 0.043 0.026  entropy 1.647 bits   largest |eta| 112 sd
FR noise 0.03  0.363 0.297 0.190 0.091 0.058  entropy 2.060 bits   largest |eta| 112 sd
FR noise 0.1   0.134 0.275 0.292 0.166 0.133  entropy 2.237 bits   largest |eta| 113 sd
FR noise 0.3   0.034 0.102 0.313 0.264 0.287  entropy 2.051 bits   largest |eta| 99 sd

rule: the noise whose smaller entropy over both families is largest -> 0.1
```

η has a heavy tail: single values lie about 100 standard deviations out. A network trained on squared error may follow those few. That is why the clipped arm is there.

## Predictions

All at σ = 0.1. "Both" means PL→FR and FR→PL.

| ID | Prediction | Precisely wrong if |
|---|---|---|
| K1 | The note's method carries over: pred gains more than +0.10 in both | at most +0.10 in one |
| K2 | But the shape adds little to the plain rule: pred minus size is at most +0.02 in both | more in one |
| K3 | Most of the possible gain stays out of reach: pred gets less than half of the oracle's gain in both | half or more in one |
| K4 | It is not one grid: pred's median gain is above 0 in at least 12 of the 15 grids | fewer |
| K5 | What was learned on our own graphs does not carry over: synthetic gains at most 0 in both | more than 0 in one |
| K6 | Anti-vacuity: with the features replaced by a constant (`--sabotage`), K1 is REFUTED and the exit code is 1 | not |

**Gates, checked first.** If one fails, no prediction is reported:

- **G0**, the note's own P0: oracle above +0.10 and shuffled at most +0.02, in both.
- **G1**, the instrument can say "wins" here: on the same grids with a planted need (up to 2 links: 3 hops, 3 links: 2 hops, more: 1 hop; the note's own closed-form loss), pred gains more than +0.10 in both.

**Pre-mortem.** (1) Training diverges on the tail of η: a value that is not finite stops the run as COULD NOT RUN. (2) The even split is already near the best: then G0 fails. (3) η can be negative here, and the note's allocator still spends as long as something fits: this can hurt the
oracle, too, and would show in G0.

**Instrument:** `experiments/kxreal_001/real.py`, to be written after this commit. It may be tried on a made-up signal, never on the stored angles, before the registered run.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: counts above |
| Noise | yes: training depends on its seed. Ten seeds; the range is printed. Same seed, same output |
| Statistics | no: no rate or mean is claimed for a population. Medians of ten named seeds on 15 named grids |
| Evidence | no: no evidence rule is tested |
| Independence | yes: SELF-TESTED |
| External | yes: the case files, pinned by sha256; their descriptions are quoted from the files |
| Device | yes: x86_64 Linux only; S25 NOT VALIDATED |
| Verdict code | yes: G0, G1, K6 and a pinned outcome |
| Exploration | yes: the counts above were seen, and so was all of SEEDS-001 to 005. No arm has been run on a real grid |
| Method comparison | no: allocation arms, not research methods |
| People's data | no |
| Design | yes: an experiment on stored data. Existence claims for these two grids; no claim about other networks or about running a grid |
| Held-out | yes: trained on one country, judged on the other. σ was chosen from label counts of both, disclosed above |
| Generated inputs | yes: the synthetic arm and G1 only |

**Not new in general:** choosing the neighbourhood size per node is studied for graph neural networks, for example in [Bayesian Neighborhood Adaptation](https://arxiv.org/abs/2602.05358) and [ADMP-GNN](https://arxiv.org/abs/2509.01170) (found by search, abstracts only). The question here is about our own note.

**Next, unrun (M15):** Ollivier-Ricci curvature in place of Forman-Ricci, the other half of P4.
