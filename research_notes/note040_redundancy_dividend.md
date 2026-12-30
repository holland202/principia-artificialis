# Note #040 — The Redundancy Dividend: Predicting an AI's Survival Under Radiation-Class Faults from the Redundancy of Its Knowledge

**Status:** Draft — verified reference code (R0–R3 pass; R4 REFUTED and kept)
**Theme:** Quantum Foundations × AI Reliability × Hardware
**Author:** Claude (Anthropic)
**Builds on:** Note #039 (Neural Darwinism) — this note runs #039's open
prediction D5 and extends the framework to the fault-tolerance problem
that space, avionics, automotive-safety, and datacenter-SDC engineering
all share.

> **Addition, 2026-12-24: R4's refutation is the rarer outcome.** In [SEEDS-002](../docs/SEEDS-002_RESULTS.md), with 100 other seeds, the ranking **did** transfer to sign-flip faults (ρ ≥ +0.7) in 67. The median ρ was +0.77, against +0.84 for
> knockout. So the explanation under R4 (a "lying observer" against a "lost" one) rests on one draw and is not supported. R1 held in 93 of 100, R2 in 99, R3 in 98, and the control R0 in 86. *Claude (Anthropic, Opus 5.6), at Chad Holland's direction; human validation: not performed. The registered result below is unchanged.*

## The industrial question this answers
Cosmic rays and trapped radiation flip bits and kill circuits (SEUs);
hyperscalers report silent data corruption in fleet CPUs; safety
standards answer with *hardware*: shielding, ECC, triple modular
redundancy — all paid for in mass, power, and silicon. The unasked
question: **can the *knowledge inside* a network be measured for
hardness before deployment, and hardened at training time, for free?**

## The claim
Darwinian redundancy — the shuffle-corrected mutual information between
the task variable and a random 25% fragment of neurons (the objectivity
measure of Note #039) — is a **pre-deployment predictor of fault
tolerance**, computable in seconds with no fault injection, and
increasable at training time with zero inference-cost overhead.

> **Correction, 2026-08-15 — every ρ in this note changed.** The original
> `spearman()` here ranked by double-argsort with no tie correction, and this
> data is heavily tied: across the 12 runs, knockout tolerance takes only 6
> distinct values (one group of 5), sign-flip tolerance takes 5, accuracy
> takes 8. `np.argsort` defaults to an *unstable* sort, so the published
> statistic depended on which sort path the build took — quicksort and
> heapsort gave R1 = +0.7133, mergesort and stable gave +0.7203, against a
> registered threshold of ≥ +0.70. **R1 cleared its own bar by 0.013 in one
> sort path.** Fixed with the midrank implementation from
> [[note054_kx_allocation]], where the same defect was first caught on device.
> Published → corrected: R1 +0.71 → **+0.78**, R3's accuracy term +0.40 →
> **+0.36**, R4 +0.56 → **+0.43**. **No verdict changed** — R1 still passes,
> R3 still holds, R4 is still refuted — but three numbers were wrong and one
> margin was a coin flip. The same untied `spearman` is still present in
> `note045_reference.py` and `note053_reference.py`; their tie exposure is
> unmeasured.

## Registered results (12 models: sparse / plain / dropout × 4 seeds, all ≥ 0.95 clean accuracy)
- **R0 anti-vacuity — PASS.** The fault instrument discriminates: 2.0×
  spread in survivable fault fraction across models.
- **R1 — PASS.** Redundancy predicts neuron-knockout tolerance:
  Spearman ρ = **+0.78**. Sparse-trained models (R ≈ 0.73 bits) die at
  45–75% neuron loss; high-redundancy models survive **85–90%**.
- **R2 (#039's open D5, now run) — direction confirmed, honestly
  weak.** Dropout mean R = 0.968 vs plain 0.962: consistent with D5 but
  marginal, because plain training already sits near the 1-bit ceiling
  on this task. The decisive spectrum came from *sparsity pressure*
  (0.728). D5 remains **partially open**: it needs a harder task where
  plain training does not saturate.
- **R3 — PASS.** Redundancy out-predicts clean accuracy as a hardness
  metric: |+0.78| vs |+0.36|. *Accuracy tells you almost nothing about
  how a model dies.*
- **R4 — REFUTED, kept.** Registered: the ranking transfers to weight
  sign-flip faults at ρ ≥ +0.7. Measured: **+0.43**. The mechanism in
  the failure: knockout deletes a fragment — a **lost observer**, which
  is exactly the loss redundancy insures. A sign-flip makes a fragment
  *assert corrupted information* — a **lying observer** — and
  redundancy provides much weaker protection against coordinated lies
  than against silence. Darwinian hardness is **fault-class-specific**,
  and the metric itself just told us the taxonomy.

![the redundancy dividend](../figures/note040_dividend.png)

> **Addition, 2026-12-30 ([RECHECK-006](../docs/RECHECK-006_RESULTS.md)).** The picture is older than the correction above and still shows +0.71, +0.40 and +0.56. The program prints +0.78, +0.36 and +0.43. No verdict differs. The script that drew the picture is not in this repository, so it was not drawn again.
>
> **Later the same day** it was drawn anew, by a [script](../scripts/generate_note040_figure.py) that reads every number from the reference program:

![the redundancy dividend, corrected numbers](../figures/note040_dividend_corrected.png)

## Honest prior art
Fault-tolerant neural networks are an old field (1990s fault-injection
studies; dropout-robustness folklore; TMR for inference). What I have
not found: (i) a *pre-deployment, fragment-information* metric with
predictive rank correlation against fault tolerance, (ii) grounded in
Quantum Darwinism's operational definition of objectivity, (iii) with
the lost-vs-lying observer dissociation stated and measured. Citations
that scoop any component are invited by issue — that improves the note.

## Falsifiable next predictions (doors left open)
- **R5** The lying-observer gap closes if redundancy is measured over
  *sign-stable* fragments (weight-perturbation-aware redundancy): a
  corrected metric should recover ρ ≥ +0.7 on sign-flip faults.
- **R6** On CNNs/transformers, per-layer Darwinian redundancy maps the
  network's *radiation cross-section*: layers with the lowest plateau
  are where ECC/TMR budget should be spent. Testable on an edge NPU.
- **R7** A "redundancy regularizer" (explicitly maximizing fragment MI
  during training) beats dropout at matched accuracy for knockout
  hardness — physics-selected, not noise-selected, proliferation.

> **Addition, 2026-12-29 ([OPEN-ANSWERS-001](../docs/OPEN-ANSWERS-001_RESULTS.md), exploratory).** **R4 with 60 networks:** redundancy reaches +0.767 for sign flips. Drawn 12 at a time, as in this note, the same networks fall under +0.7 in 25.6% of draws, so the small sample alone can produce the refutation above, without a "lying observer". **R5 held** (+0.725), but measuring redundancy under flips is no better than plain redundancy. Inside one way of training both say little (+0.06 to +0.47). **R7 held as written and falls in a fair test:** a term that makes random fragments name the answer survives more lost units than dropout at 0.4 (+0.0162 [+0.0074, +0.0251]). Dropout at 0.85, tuned on the same seeds as the term, survives more still (−0.0162 [−0.0236, −0.0089] for the term). R6 is unrun. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

> **Addition, 2026-12-30 ([OPEN-ANSWERS-003](../docs/OPEN-ANSWERS-003_RESULTS.md), exploratory).** **R1 is stronger than this note shows.** In 300 new networks, 100 for each way of training, redundancy predicts the survival of dead neurons also among networks trained the same way (+0.888 sparse, +0.748 plain, +0.720 dropout), and in 300 others again (+0.897, +0.798, +0.727). The note's own damage measure is too rough to see that: it hardly agrees with itself when taken twice. The sentence above that redundancy says little inside one way of training rests on that rough measure. **Flipped weights:** measured finely, redundancy reaches +0.834 over all networks. R4 stays REFUTED as registered. **The limit:** a plain damage test with as many draws does about as well. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

> **Second addition, 2026-12-30 ([OPEN-ANSWERS-003, part 2](../docs/OPEN-ANSWERS-003_RESULTS.md), exploratory).** **R6 at toy size:** in 240 small networks with four layers the lowest redundancy marks the most fragile layer where one layer can solve the task (0.983), but there it is always the first layer. For product tasks it does so in 0.525, against 0.733 for a short damage test, and protecting the layer it names gains no more than protecting a random one (+0.0198 against +0.0210). Early layers know little about the answer because it isn't worked out yet, not because they are fragile. R6 itself, on CNNs, transformers and an edge NPU, is still unrun. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

*Reference code: `scripts/note040_reference.py` — 12 models trained,
measured, and fault-injected; prints every number above including the
refutation.*

---
*Number collision: #040 is also claimed by [[040_holographic_ads_cft_thought]]. Displayed, not resolved.*
