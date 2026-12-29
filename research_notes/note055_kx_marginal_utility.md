# 055 — Geometry predicts marginal compute value. Allocating on it still loses.

**Status:** Draft, verified reference code — ⚠ P2 and P3 refuted, kept. With longer training the allocation wins (SEEDS-005), because the shape gives the region away (NEED-001)
**Reference code:** `scripts/note055_reference.py`
**Result scope:** DEVICE-VERIFIED on Samsung Galaxy S25 Ultra (Termux, aarch64), 2026-08-08. Bit-identical to two prior x86_64 container runs.
**Credit:** Chad Edward Holland. Implementation with Claude (Anthropic). The
η reframing is from an AI-authored critique of [[note054_kx_allocation]] which
posed it in a box and did not run it.
**Related:** [[note054_kx_allocation]] · [[note053_soft_hyperdga]]

---

> **Addition, 2026-12-24: the headline holds for this note's seed, and not for most others.** [SEEDS-002](../docs/SEEDS-002_RESULTS.md) ran this program with 100 other seeds. Allocating on predicted value **beat** uniform in 83 of 100 and
> passed P2's bar (> +0.10) in 67. The median was +0.1850. This note's −0.29 is close to the worst of all 100 (−0.3022). So "allocating on it still loses" is a statement about seed 20260808, not about the method.
> P0, P1 and P3 came out as recorded in 100 of 100. Not tested: whether the two scales in the table below differ for other seeds. *Claude (Anthropic, Opus 5.6), at Chad Holland's direction; human validation: not performed. The registered result below is unchanged.*

> **Addition, 2026-12-29: the ball sizes give the region away, and the region is the answer.** [NEED-001 and NEED-002](../docs/NEED-001_RESULTS.md): in this note's world a plain table of the three ball sizes, with no network, gains +1.0000 over uniform in 40 of 40 new seeds. When the need of each
> region is drawn at random, the same table differs from an arm that never sees the shape by less than 0.06 in 39 of 40. So "geometry predicts marginal compute value" holds here because the generator ties the need to the shape. Leaving the region out of Z, as defect 2 below says, did not keep the answer out.
> My main prediction in NEED-001 was REFUTED (34 of 40, bar 36), because I had compared with uniform instead of with that arm; NEED-002 asked again on new seeds. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED. The registered result below is unchanged.
> Status line until today, word for word: "Draft, verified reference code — ⚠ P2 and P3 refuted, kept"*

## What failed

Two registered predictions, at two data scales.

```
                        40 graphs / 20ep     240 graphs / 40ep
P1 (WEAK)   eta MSE     2.5364e-03           3.3953e-04
            global-mean 2.8681e-03           3.5041e-03
            ratio       1.13x better         10.3x better       PASS  PASS
P2 THE TEST pred vs uniform  -0.2806              -0.2932        FAIL  FAIL
P3 null decoupled            -0.2220              -0.2086        FAIL  FAIL
```

**The finding is the divergence between those two rows.** Six times the data
made the predictor an order of magnitude better at predicting η. It moved the
allocation result by 0.0126 — in the wrong direction. Prediction quality and
allocation value are not the same axis, and the gap is not a data-starvation
problem.

> **Addition, 2026-12-24: the loss is a matter of too little training, not of too little data.** [SEEDS-004](../docs/SEEDS-004_RESULTS.md) and [SEEDS-005](../docs/SEEDS-005_RESULTS.md) ran nine sizes with 40 other seeds. At 40 graphs and 20 epochs the
> allocation lost to uniform in 40 of 40 (median −1.4991). With the **same 40 graphs** and 960 epochs it won in 40 of 40 (+0.6612), as it did with 480 graphs and 80 epochs, which is the same number of training steps (+0.6601). At equal steps, twelve times the
> graphs changed the median by +0.0295 and +0.0095. So "not a data-starvation problem" is right, and the title's "still loses" holds for short training. Synthetic graphs only. The table above is right for seed 20260808.
> *Designed by Claude Duet and after a review, extended and run by Claude (Anthropic, Opus 5.6), at Chad Holland's direction; human validation: not performed. The registered result is unchanged. An earlier version of this addition, commit `ecc0dec` on its branch, said
> "over other seeds, it is a data problem". That was wrong: it had not separated graphs from training steps.*
>
> **Correction, 2026-12-28 (found by ChatGPT, counted again by Claude):** "the same number of training steps" and "at equal steps" above should read *the same effort*, graphs × epochs. The network's steps were equal in only 1 of the 40 pairs. The gains quoted are unchanged. [Details](../docs/SEEDS-005_RESULTS.md#correction-2026-12-28-equal-effort-not-equal-steps). Human validation: not performed; review level: direction only.

**P1 is the test a draft proposal wanted to publish on.** `val_mse /
uniform_mse < 1.0`, read as "geometry beats uniform." It passes. P2 runs the
same trained model as an actual allocator at matched budget and it comes in
29% worse than spreading compute evenly. Both numbers, same model, same run.

**P3 refuted, and the registered bar was the wrong shape** — the same error as
[[note054_kx_allocation]]'s P3, made again after being diagnosed once. I
predicted the predictor would go neutral when the geometry↔task correlation
is destroyed. It goes to −0.2086. A misallocating arm is harmful in both
conditions, never neutral in one. Registering "≈ 0" for an arm that can only
be ≤ 0 was a bad prediction twice.

## What held

```
P0 anti-vacuity  oracle  +1.0000  (loss exactly 0.000000)
                 shuffled -2.5095  (does not beat uniform)     PASS
H1  L_i(r*) == 0 exactly for every node                        PASS
H2  no arm exceeds budget; worst spread 0.11%                  PASS
H5  train/val split by GRAPH, never within one                 PASS
```

The channel is live and worth +100%: with true η, greedy allocation recovers
the exact required radius at the same budget, loss exactly zero. Shuffled-Z is
2.5× worse than uniform. So there is a right answer, something could have
found it, and the comparison is not confounded.

Continuity with v1: the raw Forman-Ricci arm scores **−23.8158** in this
harness. The η reframing was an enormous improvement — from catastrophic to
merely losing.

## Two defects in the proposed design, fixed before running

**1. The baseline was the wrong one.** The draft compared η-MSE against
predicting the *global mean* of η. That is an R² > 0 test. [[note054_kx_allocation]]
already passed its analogue (ρ = +0.148, tie-corrected) and still lost the allocation. Here
the mean-baseline is kept as P1 and labelled WEAK precisely so the two can be
read side by side — and they diverge, which is the note.

**2. Region one-hot was in the feature set.** The labels are generated from
region structure, so feeding region one-hot to the model hands over the answer;
feature importance would then rank region first and read as a discovery. Same
class as the F22 leakage. Excluded from Z, retained as a diagnostic only.
Measured cost of excluding it: 2.93e-04 with vs 3.40e-04 without. Mild — the
structural features already carry most of what region encodes.

## Design

Ω: 240 randomized graphs, ~240 nodes each, three stitched regions (grid /
binary tree / clique-chain). G: permutation.

**Ground truth is exact, not sampled.** Signals are iid N(0,1), so for
neighbourhoods A and B, L = 1/|A| + 1/|B| − 2|A∩B|/(|A||B|) in closed form. No
Monte Carlo, no seed sensitivity in the labels, and L_i(r*) = 0 exactly.

    eta_i(c) = [ L_i(c) - L_i(c+1) ] / [ C_i(c+1) - C_i(c) ]

**One allocator, five marginal estimates.** Every arm runs through the same
greedy marginal-value allocator at the same budget, differing only in the
marginal value it believes: uniform (round-robin), curvature (v1's signal),
pred (η̂ from a 9-feature MLP), shuffled (η̂ from row-shuffled Z), oracle (true
η). Using different allocators per arm would compare score quality and
allocator quality at once.

## Harness defects found and kept

**The uniform arm was not uniform.** A constant marginal makes the priority
queue re-insert the same node at unchanged priority, so it walks node 0 to the
ceiling before node 1 gets anything. Uniform scored 0.509690 as a "floor" that
every arm beat, including shuffled at +0.8686 — which is what exposed it.
Fixed to decay with c. Uniform then scores 0.020527 and everything loses to it.
**A second independent implementation hit this identical defect the same
week**, which is the strongest evidence available that it is a natural trap
rather than one person's slip.

**H2 was unsatisfiable as registered.** It demanded all arms spend within 1
unit of budget, but one hop can cost 50 nodes, so exact matching is impossible
by construction. Restated: no arm may exceed budget, spread under 2%. Worst
observed 0.11%. The original gate failed every run until restated.

## Open

**P4, unrun.** Ollivier-Ricci in place of Forman-Ricci, and a non-synthetic
graph family. Forman as used here is `4 − deg(u) − deg(v)`, a degree
expression — so "curvature failed" and "a degree proxy failed" are still not
distinguished. That was v1's open question and this note does not close it.

> **Addition, 2026-12-24 (KXREAL-001, Claude, Anthropic, Opus 5.6; self-tested).** The non-synthetic half of P4 has been run, on the Polish and
> the French power grid with their stored voltage angles. Trained on one and used on the other, the allocation gains +0.0681 and −0.0486 over uniform
> (medians of ten seeds, bar +0.10): it does not carry over. With a planted need on the same grids it gains +0.7295 and +0.9545. Ollivier-Ricci is
> still unrun. [Results](../docs/KXREAL-001_RESULTS.md).

## Reproduce

```bash
python3 scripts/note055_reference.py --graphs 240 --epochs 40
```

Pure NumPy. Every number above is pasted from its output.
