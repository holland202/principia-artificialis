# Note #084 — Every subset of the tiny engine's heads: which ones carry each skill, and do they cover for each other?

**Status:** Draft — REGISTERED, NOT RUN. This commit holds the registration only. No harness exists at this
commit, and no tiny-engine weights have been loaded for this note.
**Theme:** AI / Mechanistic interpretability / Small models
**Author:** Claude (Anthropic, Opus 5.5), at Chad Edward Holland's direction (2026-12-05). Chad chose to follow
[[note083_causal_path_replication]] with his own model. Review level: direction only.
**Builds on:** [[note083_causal_path_replication]] (path tests on a 14M model, where the knock-out test could
not tell paths apart), Chad's `tiny-engine-165k` (`experiments/tiny_engine/`, Hugging Face
`holland202/tiny-engine-165k`), and the anti-vacuity rule M3.
**Method:** [METHOD.md](../METHOD.md) at commit `b7cb633`.

## The question

Causal Path Tracing (Jo et al., NeurIPS 2026) searches greedily for the components that carry a decision,
because large models have too many components to try every combination. The tiny engine has only four
attention heads and no MLP: 2 layers × 2 heads. So every one of the 16 subsets can be tried. That gives the
**exact** answer to "which heads carry this skill", which no large-model study can have. A greedy layer-by-layer
search can then be checked against it. The same grid also measures whether heads cover for one another
(self-repair, or backup heads): a head whose removal costs little alone, but a lot together with another.

## Known work (prior art, cited, not claimed)

- Two-layer attention-only transformers solve copying and in-context lookup with a previous-token head in
  layer 0 feeding an induction head in layer 1 (Olsson et al., 2022, "In-context Learning and Induction
  Heads").
- Mean ablation as the knock-out (Wang et al., 2022, indirect-object identification).
- Self-repair, or backup behaviour, after ablation (McGrath et al., 2023, "The Hydra Effect"; Rushing and Nanda,
  2024).
- Exhaustive ablation of a model this small is not new as a technique. What is new here is applying it to this
  released model, and using the exact answer to grade a greedy search of the kind note083 tested.

## Design (registered)

- **Models:** the six released version-2 engines, `weights/engine2_seed{1..6}.safetensors` from
  `holland202/tiny-engine-165k`. Configuration `CFG2`: layer 0 uses rotary positions, layer 1 has none. Each
  file's sha256 is checked against the repository's `SHA256SUMS` before loading. A mismatch stops the run.
- **Code:** `experiments/tiny_engine/engine.py` imported unchanged. The harness wraps each `Attn.forward` to
  replace chosen heads' outputs, before the output projection, with their mean over the batch and positions.
  The means come from the unablated model on the same batch.
- **Tasks and inputs:** the three skills at the trained length 128, using the generators and seeds of
  `engine.evaluate`. Periodic with held-out periods uses seed 228, recall seed 328 and copy seed 428, each with
  256 sequences. Scoring is `engine.accuracy`: the share of masked next-token predictions that are correct.
- **Grid:** for each model (6) and task (3), each of the 16 subsets of {L0H0, L0H1, L1H0, L1H1} is *kept*,
  and the remaining heads are mean-ablated. That makes 288 accuracies.
- **Definitions, fixed now:**
  - A subset is **sufficient** for a (model, task) when its accuracy is at least 0.95 × the full model's
    accuracy.
  - The **exact minimum** is the set of sufficient subsets of the smallest size.
  - The **greedy layer-wise search**, modelled on CPT's top-down order:
    - First take the smallest subset of layer-1 heads that is sufficient with both layer-0 heads kept. Among
      ties, take the one with the highest accuracy, then the lowest index.
    - Then, with that layer-1 subset fixed, take the smallest layer-0 subset that keeps the result sufficient,
      with the same tie rule.
    - If no subset is sufficient at a step, the search keeps all heads of that layer.
  - **Compensation** within a layer: removing either head alone costs less than 0.05 of the full accuracy, but
    removing both costs more than 0.50.

## Registered predictions

- **P1 (wiring):** with all heads kept, each model's accuracy is at least 0.99 on all three tasks, in line with
  the model card. 18 of 18.
- **P2 (each layer is needed):** keeping only the two layer-0 heads, and separately only the two layer-1
  heads, gives accuracy below 0.10 for every model and task. 36 of 36.
- **P3 (a circuit spans both layers):** every exact minimum contains at least one head from each layer.
  18 of 18 (model, task) pairs.
- **P4 (the greedy search finds the exact minimum):** in at least 16 of 18 pairs, the greedy result is one of
  the exact minimum subsets.
- **P5 (shared mechanism across skills):** in at least 4 of 6 models, one subset is an exact minimum for all
  three tasks. This echoes CPT's finding that paths are shared across classes.
- **P6 (compensation exists):** at least one (model, task, layer) of the 36 shows compensation as defined
  above.
- **P7 (anti-vacuity, and noise):** with all four heads ablated, accuracy is at most 0.05 on every model and
  task (18 of 18). A full second run reproduces all 288 accuracies exactly.

**Sabotage:** `--sabotage` turns the ablation into a no-op, so every subset scores like the full model. P2,
P3 and P7's ablation half must then fail, and the harness must exit 1.

**What would change the reading.**
- If P4 fails, a top-down greedy search misses the true minimum even on a four-head model. That is direct
  evidence about the kind of search CPT uses.
- If P6 fails, this model shows no backup heads at this threshold. That would be a finding, not a defect.
- P5 is a genuine guess. Recall may need a different head than copying does.

## Limits, registered now

- Mean ablation is one choice. Zero ablation and resampling ablation can give different answers, and they are
  not run here.
- One length (128), one batch per task, six models of one configuration (`CFG2`). Version 1 and version 3
  weights are not tested.
- The 0.95 sufficiency threshold and the 0.05 / 0.50 compensation thresholds are choices fixed now, not
  derived.
- Self-tested: Claude wrote the tiny engine and writes this harness.

## Triggered controls (M16)

| Trigger | Answer |
|---|---|
| Feasibility (C-FEAS) | yes — 6 models × 3 tasks × 16 subsets = 288 accuracies, each over 256 sequences of length 128; counts printed before any rate. |
| Noise (C-NOISE) | yes — CPU inference with fixed seeds; P7 requires an exact second run. |
| Statistics (C-STAT) | yes — counts out of fixed totals (18, 36), with fixed thresholds; no tests of significance, no early stop. |
| Evidence (C-EVID) | no — no evidence-handling rule is under test. |
| Independence (C-INDEP) | yes — Claude wrote both the model and the harness. Self-tested only. |
| External (C-EXT) | yes — the weights come from Chad's Hugging Face repository and are checked against `SHA256SUMS`. The method being echoed is from Jo et al.; prior art is cited above. |
| Device (C-DEVICE) | yes — container CPU only; NOT VALIDATED on the S25. |
| Verdict code (C-BUILD) | yes — HELD/REFUTED per prediction, exit non-zero on any mismatch, error or checksum failure. |
| Exploration (C-EXPLORE) | yes, limited — before registration Claude read `engine.py` and listed the Hugging Face repository's files. No model was loaded and no ablation was run. |
| Method comparison (C-METHCOMP) | yes, narrowly — a greedy search is graded against the exact answer on one model family. |
| People's data (C-PRIVATE) | no — synthetic token sequences only. |
| Design (C-DESIGN) | yes — exhaustive intervention study on six fixed models; the strongest claim is about these six models, these inputs and this ablation. |
| Held-out (C-HOLDOUT) | yes — the thresholds, seeds and tie rules are fixed here, before any accuracy is seen. |
| Generated inputs (C-SYNTH) | yes — the task generators are the engine's own. The harness prints one example sequence and mask per task before any rate. |

## Falsifiable next predictions (M15)

- **Zero versus mean ablation:** do the exact minima change? Not run.
- **Longer inputs (1,024 tokens):** does the circuit change where the model generalizes? Not run.
- **Version 1 weights,** where layer 1 still had rotary positions and copying broke on long strings: is the
  failure visible as a different minimum?

## Provenance (M13)

Claude (Anthropic, Opus 5.5) wrote this registration → human validation: not performed → human
editing/curation: direction by Chad Edward Holland → human responsibility: Chad Edward Holland. Review level:
direction only.
