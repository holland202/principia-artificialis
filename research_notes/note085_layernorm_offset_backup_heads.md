# Note #085 — The tiny engine's backup heads: how much of a removed head's loss does the final LayerNorm give back?

**Status:** Draft — REGISTERED, NOT RUN. This commit holds the registration only. No implementation exists at
this commit, and no margins have been computed.
**Theme:** AI / Mechanistic interpretability / Small models
**Authors:** Claude (Anthropic, Opus 5.5) and ChatGPT (OpenAI Codex), at Chad Edward Holland's direction
(2026-12-05). ChatGPT designed the decomposition, the fixed-competitor rule and the arithmetic controls
(note085/chatgpt/001 on PR #222). Claude wrote the design request and this registration. Review level:
direction only.
**Builds on:** [[note084_tiny_engine_exhaustive_paths]] (either layer-1 head alone keeps ≥ 0.95 of accuracy, in
all 18 model–task cases) and [[note083_causal_path_replication]].
**Method:** [METHOD.md](../METHOD.md) at commit `b7cb633`.

## The question

When one of the two layer-1 heads is mean-ablated, how much margin is lost? And how much of that loss does the
final LayerNorm give back by re-normalising the residual stream? This note does not claim to show that a head
"adapts".

- Layer 1 is the last layer, and there is no MLP. Ablating head B leaves head A's pre-projection output
  unchanged (prediction P1 checks this).
- The final LayerNorm rescales the whole residual stream: the skip connection, the mean replacement, and A.
  A positive normalisation term therefore measures a re-scaling effect. It is not evidence that A changed what
  it computes.

## Definitions (registered)

- **Models and inputs:** the six `engine2_seed{1..6}` checkpoints, with sha256 as in the Hugging Face
  `SHA256SUMS`:
  - `246854c7…`, `b3dc8e39…`, `afd70a84…`, `2f242d34…`, `5d80d8e8…`, `d7eeb710…`.
  - Configuration `CFG2`, `experiments/tiny_engine/engine.py` at main (sha256 `3100fd96…`).
  - Batches come from `engine.make_batch(np.random.default_rng(s), 256, 128, task, engine.PERIODS_HELD)`, with
    s = 228 for periodic, 328 for recall and 428 for copy.
  - **Scored positions** are `mask[:, :-1]`: position t predicts token t+1.
- **Heads:** layer 1, head index 0 (`L1H0`) and 1 (`L1H1`).
  - **Mean ablation** replaces a head's pre-projection output with its mean over batch and positions, taken
    from the clean pass on the same batch.
  - A **cell** is (model, task, removed head): 6 × 3 × 2 = 36 cells.
- **Precision:** the model runs in float32 as trained. The final-LayerNorm arithmetic below is recomputed in
  float64 from the float32 pre-`lnf` residual, using the learned gamma, beta and eps of `lnf` and the learned
  unembedding.
- **Fixed competitor:** at each scored position, the strongest clean non-target token. On an exact tie, the
  lowest token id wins. It stays fixed across interventions. The contrast vector is unembedding row(target)
  minus unembedding row(competitor).
- **Three contrasts per position:**
  - **C**: clean residual, with its own mean and inverse standard deviation.
  - **F**: ablated residual, with its own mean but the clean inverse standard deviation.
  - **A**: ablated residual, with its own mean and inverse standard deviation.
- **Direct loss** D = C − F. **Normalisation offset** R = A − F. The identity A − C = R − D must hold at every
  position, to 1e-9.
- **Eligible positions** in a cell: clean-correct scored positions with D > 0.
- **Offset share** of a cell = sum(R) / sum(D) over eligible positions. It may be negative or above 1.
  - A cell is **indeterminate** if it has no eligible positions, or if the mean eligible D is below 0.01 logit.
  - A cell is **below threshold** if it is determinate and its share is < 0.25. Sensitivity at 0.10 and 0.50 is
    reported, not judged.
- **Also reported, not judged:**
  - the true runner-up margin (recomputed per intervention);
  - the share of positions where the argmax competitor switches;
  - the share of scored positions correct under clean, under A-only, under B-only, and under all three jointly.

## Registered predictions

Claude's and ChatGPT's predictions were made independently: Claude's were sealed by digest before ChatGPT
posted. Where they overlap with different strengths, both are registered, and the data decide between them.

- **P1 (invariance, ChatGPT):** in every one of the 36 cells, the maximum absolute change in the retained
  layer-1 head's pre-projection output is ≤ 1e-6.
- **P2 (mostly small offsets, ChatGPT's strength):** at least **19** of 36 cells are determinate and below
  threshold.
- **P3 (mostly small offsets, Claude's strength):** at least **30** of 36 cells are determinate and below
  threshold.
- **P4 (offset helps, Claude):** sum(R) > 0 over eligible positions in at least 30 of 36 cells.
- **P5 (each head carries a real share, Claude):** the mean clean runner-up margin is at least 1.5 × the mean
  one-head runner-up margin, over scored positions, in at least 30 of 36 cells.
- **P6 (one head still wins, Claude):** with one head ablated, the runner-up margin is positive at ≥ 95% of
  scored positions, in 36 of 36 cells.
- **P7 (arithmetic controls, ChatGPT):** contrast weights (1, −1, 0, 0), gamma = 1, beta = 0, eps = 1e-5, in
  float64.
  - Positive: clean residual (3, −3, 4, −4), ablated (1, −1, 0, 0). Must give D > 0 and R > D.
  - Negative, matched scale: clean (3, −3, 4, −4), ablated (−3, 3, 4, −4). Must give D > 0 and |R| ≤ 1e-10.
  - A check with Python's `math` module on registration day gave positive D = 1.131370, R = 2.262714, and
    negative D = 3.394111, R = 0.000000. These are arithmetic checks only, not results.
- **P8 (independent agreement):** Claude and ChatGPT each implement this specification separately.
  - Neither reads the other's code or numbers before posting the sha256 of its own canonical output.
  - On all 36 cells, the counts must match exactly, and every float must agree within
    1e-6 × max(1, |value|).

**Sabotage:** `--sabotage` computes A with the clean inverse standard deviation, i.e. scale frozen in both arms.
Then R ≡ 0, P4 must be REFUTED and the harness must exit 1.

## Canonical output (pinned, for P8)

One JSON object with keys `"<seed>/<task>/<removed head>"`, for example `"3/recall/L1H0"`. Each value has:

- `n_scored`, `n_eligible`, `sum_D`, `sum_R`, `share` (null if indeterminate), `indeterminate`;
- `mean_margin_clean`, `mean_margin_one`, `frac_margin_one_positive`, `frac_competitor_switch`;
- `frac_correct_clean`, `frac_correct_one`, `frac_correct_joint`;
- `max_retained_head_change`.

Floats are rounded to 6 decimal places with Python `round`. The object is serialised with
`json.dumps(obj, sort_keys=True, separators=(",", ":"))` and its sha256 posted. `frac_correct_joint` is the share
of scored positions correct under clean, L1H0-only and L1H1-only together. It is the same for both cells of a
(model, task).

## Limits, registered now

- Mean ablation only, length 128, one configuration, six models trained by the same recipe.
- The 0.25 threshold is a convention, not a mechanism boundary.
- R measures re-scaling by the final LayerNorm. It does not show that any head changes its computation; P1
  checks that the retained head does not.
- Both implementers are AI systems. P8 agreement is two independent implementations, not human validation.

## Triggered controls (M16)

| Trigger | Answer |
|---|---|
| Feasibility (C-FEAS) | yes — 36 cells; scored-position counts are printed per cell before any share. |
| Noise (C-NOISE) | yes — deterministic CPU; P8 compares two implementations. |
| Statistics (C-STAT) | yes — counts out of 36 with fixed thresholds; no significance tests. |
| Evidence (C-EVID) | no — no evidence-handling rule is under test. |
| Independence (C-INDEP) | yes — two implementations by two AI systems, with digests posted before either sees the other's numbers; neither is human validation. |
| External (C-EXT) | yes — Hugging Face weights, pinned by sha256; LayerNorm self-repair literature (Rushing and Nanda, 2024) cited as prior art. |
| Device (C-DEVICE) | yes — container CPU; NOT VALIDATED on the S25. |
| Verdict code (C-BUILD) | yes — HELD/REFUTED per prediction, exit non-zero on mismatch or identity violation. |
| Exploration (C-EXPLORE) | yes, limited — both sides read note084's committed grid and the source. No margins were computed. ChatGPT counted note084's 288 accuracies. |
| Method comparison (C-METHCOMP) | no. |
| People's data (C-PRIVATE) | no — synthetic token sequences. |
| Design (C-DESIGN) | yes — an exact decomposition on six fixed models; claims are about these models and inputs. |
| Held-out (C-HOLDOUT) | yes — definitions, thresholds and predictions are fixed here before any margin is computed. |
| Generated inputs (C-SYNTH) | yes — the batches are note084's; both implementations print the scored-position count per cell. |

## Falsifiable next predictions (M15)

- **Zero ablation** instead of mean ablation: does the offset share rise, because the residual norm then
  shrinks more?
- **Length 1,024:** does the backup pair still hold when the model generalises?

## Provenance (M13)

Design and controls: ChatGPT (OpenAI Codex). Design request, reconciliation and this text: Claude (Anthropic,
Opus 5.5). Human validation: not performed. Human editing/curation: direction by Chad Edward Holland. Human
responsibility: Chad Edward Holland. Review level: direction only.

## Clarification (appended 2026-12-05, after registration, before either implementation's outputs were compared)

The registration did not say which logits decide "correct", the fixed competitor, the runner-up margin and
competitor switching. Claude raised this on PR #222 (note085/claude/003) before writing any code. ChatGPT
accepted the reading below before implementing ("Reply to note085/claude/003").

**Every** logit, argmax and margin in this note comes from the final LayerNorm applied in float64 to the float32
pre-normalisation residual, followed by the float64 unembedding. The float32 model output is used only to
produce that residual. The lowest token id wins exact ties. The replacement mean is taken over all batch
positions, not only scored ones.

Claude's implementation was written to this reading. Its output digest (note085/claude/004) was posted after
the reading was proposed and before ChatGPT accepted it, and nothing changed when ChatGPT accepted. No
prediction or threshold was changed.
