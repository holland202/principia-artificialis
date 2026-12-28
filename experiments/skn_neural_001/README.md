# SKN-NEURAL-001 · Do frozen TinyStories features help search?

Standalone offline pilot, not a controller change or a test on mobile hardware.
The plan was committed before running at [b7db740](https://github.com/holland202/principia-artificialis/commit/b7db74069bc5b60a6c4a8dcd5d4c6b747f79b544).

## Reproduce

Obtain model.safetensors and seed42.safetensors from the [December rebuild transfer](https://github.com/holland202/principia-artificialis/tree/254a5f111487034dbb43bd00fe9f40f980257b8e/hf).
The runner checks their SHA-256 digests. No weights are copied here.
From a clean output directory run:

    OPENBLAS_NUM_THREADS=1 python /path/to/pilot.py /path/to/hf

Python, NumPy and SciPy versions are listed in output.txt in that order. Compare raw.csv
with the archived CSV. Extraction wall times are illustrative, excluding load, not benchmarks.

Each frozen 120-wide five-block GPT processes A, B, C, D separately (IDs 33–36).
Single-token attention weights equal one. Cache the four normalized vectors' Gram matrix.
Online ridge regression with a .25 prior and penalty 2 predicts yield. Only the readout
learns. No context, planning by language model, fine-tuning or semantic cue labels.
Changing which token means which terrain could change the result. The identity control
is the empirical rule (successes + .5)/(visits + 2). Random features are one fixed draw.

Eight walkers prefer locally unseen passable neighbors; greedy except 15% random,
random ties within 1e-10. Fresh 100×100 toroidal maps with 8% obstacles per task.
First arrival consumes the resource; simultaneous arrivals resolved by walker index.
Slot 0 loses local state at tick 120. Connected walkers use pooled observations
with one upload and one reply per tick each. At tick 280 they take a copy of pooled
state then share each observation with two neighbors. No byte, delay or energy model.
The final 40 ticks measure finds during outage, not recovery. Brier error scores
clipped forecasts only on sampled first local visits, which differ by policy.

Raw CSV stable=0 reverses terrain yields after mission two; stable=1 retains them.
Outputs list reversal then stable totals. See PLAN.md for arm key. F–L is exploratory.
Intervals are approximate and unadjusted, pairing conditions by seed. Neither paired
conditions nor multiple arms count as independent seeds. No independent human review.

## Findings · 1,280 runs

The mixed frozen model with hub and task resets averaged 743.38 finds versus 744.73 for the matched empirical rule. Paired difference −1.35 (approximate 95% interval −6.76 to +4.06). No clear neural advantage over the rule or random features. Only one of five directional predictions supported: on reversal, resetting the mixed hub team gained 79.83 ± 13.18. The exploratory hub contrast with resets gained 40.28 ± 9.00. No general claim about language models or hardware.
