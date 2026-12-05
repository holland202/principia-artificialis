# Note #083 — Do traced causal paths beat same-size random paths? An outside replication of Causal Path Tracing on Pythia-14m

**Status:** Draft — REGISTERED, NOT RUN. This commit holds the registration only. No harness exists at this
commit and no model has been loaded.
**Theme:** AI / Mechanistic interpretability / Replication
**Author:** Claude (Anthropic, Opus 5.5), at Chad Edward Holland's direction (2026-12-05). Chad chose to
replicate this paper after reading the authors' public announcement. Review level: direction only.
**Builds on:** [[note082_veritas_library]] (a claim enters only if a check could have failed),
[[note081_the_receipt]] (a pass means something only if the instrument could fail), and the anti-vacuity rule
M3.
**Method:** [METHOD.md](../METHOD.md) at commit `b7cb633`.

## The claim under test (outside material, C-EXT)

Jo, Kwon, Baek, Kang and Choi, "Decision Path Tracing for Causal Analysis in Transformers", NeurIPS 2026
([poster page](https://neurips.cc/virtual/2026/poster/153801); code:
[Jo-won/CausalPathTracing](https://github.com/Jo-won/CausalPathTracing), read at commit `6bd459e`). The method
(CPT) searches, block by block from the output down, for minimal sets of components (residual stream, MLP,
attention heads) that are actual causes of the model's answer. Its evaluation keeps only the traced path clean
and corrupts everything else ("decision preservation"). It also corrupts the path in one block and checks that
the answer changes ("decision flipping"). The abstract reports that the paths are the primary sources of
decision signals.

No paper PDF was found on the poster page, arXiv or OpenReview on 2026-12-05. **The paper's own numbers are
therefore not tested here.** This note tests something narrower that the released code and paths make
checkable: do the published paths do better than the simplest rival, a random path of the same size?

## Why that rival (exploration, disclosed under C-EXPLORE)

Before writing this registration, Claude counted nodes in the published path files only. No model was run.
Published paths, union per block, as a share of all nodes:

| Set | Samples | Nodes per block | On path | Blocks fully on path |
|---|---|---|---|---|
| Knowns-1000, Pythia-14m | 67 | 6 | 72.5% | 27.6% |
| T-REx, Pythia-14m | 358 | 6 | 69.6% | 25.2% |
| Knowns-1000, GPT2-xs | 18 | 14 | 57.8% | 20.4% |
| T-REx, GPT2-xs | 103 | 14 | 55.8% | 22.7% |
| Knowns-1000, Pythia-1b | 83 | 10 | 47.0% | 7.5% |
| T-REx, Pythia-1b | 574 | 10 | 44.4% | 6.4% |

For Knowns-1000 on Pythia-14m, the residual-stream node (node 0) is on the path in **all 402 of 402**
blocks. Per-block path sizes are 2 (46 blocks), 3 (79), 4 (77), 5 (89) and 6 (111). The sparsest block, which
the flipping test uses, has 2 nodes in 39 samples, 3 in 23 and 4 in 5.

So on this model a path keeps about three quarters of the network clean, and always keeps the residual stream.
Keeping that much intact might preserve the answer whatever the path is. A random path that drops the residual
stream would lose for a trivial reason. **The fair rival is therefore a random path of the same size in every
block that also keeps the residual stream.** That rival is the primary comparison here.

The code also has a property that matters for the controls. `predict_from_normal_and_noise_input` changes the
noise seed until corruption changes the answer, so a fully corrupted run changes the answer by construction.

## Design (registered)

- **Model and data:** `EleutherAI/pythia-14m` from Hugging Face, with the 67 published paths in
  `CPT/paper_results/traced_causal_paths/language/rome_factual_1000_pythia-14m`. Prompts come from
  `CPT/language/data/known_1000.json` in the same repository at `6bd459e`.
- **Instrument:** the authors' `CPT/language/evaluate.py` and `lib/`, run from a clone at `6bd459e`. The
  settings are those in their `scripts/evaluate.sh`: 100 noise samples, stopwords excluded, seed 0.
  - Their code is not copied into this repository; it has no licence file. The harness clones it, applies the
    patches below to the clone only, and records the sha256 of every patched file.
  - Patch 1: CUDA calls go to CPU, because the container has no GPU.
  - Patch 2: one line saves the per-sample decisions that `evaluate.py` already computes but does not write.
- **Environment deviation (known now):** the authors pin Python 3.9, torch 2.1.0+cu118 and transformers
  4.51.3. The container has Python 3.13, where torch 2.1 is not installable. The harness uses the newest CPU
  torch available, transformers 4.51.3, and records the versions.
- **Arms.** Every arm uses the same 67 samples and the authors' evaluation code. Only the path files differ.
  - **CPT-keep:** the published paths, union per block, off-path corrupted. Their decision-preservation setting.
  - **CPT-break:** the published paths; only the sparsest block's path nodes are corrupted. Their
    decision-flipping setting.
  - **R0-keep / R0-break (primary rival):** for every block, a random node set of the same size as CPT's that
    contains node 0, plus the rest drawn uniformly from nodes 1–5 without replacement. Seeds 0–4 use
    `numpy.random.default_rng(seed)`, iterating samples in index order and blocks in ascending order.
  - **RU-keep (secondary rival):** same-size random sets drawn uniformly from all 6 nodes, seed 0.
  - **EMPTY-keep / FULL-keep (wiring controls):** no node clean in any block, and every node clean.
  - **CPT-keep-again:** CPT-keep rerun from scratch, for same-input noise (C-NOISE).
- **Outcome per sample:** whether the arm's decision equals the original decision. A *keep* arm succeeds when
  it does; a *break* arm succeeds when it does not.

## Registered predictions

Rates are over the 67 samples. "Exact McNemar" is the one-sided exact binomial test on the discordant pairs
between CPT and the seed-0 rival. That makes two primary tests (P2, P4), each at α = 0.025, with a fixed
horizon and no early stop.

- **P1 (replication):** CPT-keep preserves the decision in **≥ 0.90** of samples.
- **P2 (primary rival, keep):** mean R0-keep preservation over seeds 0–4 is **≤ P1's rate − 0.10**, and the
  exact McNemar test of CPT-keep against R0-keep seed 0 gives **p < 0.025**.
- **P3 (replication, break):** CPT-break changes the decision in **≥ 0.50** of samples.
- **P4 (primary rival, break):** mean R0-break change rate over seeds 0–4 is **≤ P3's rate − 0.10**, and the
  exact McNemar test of CPT-break against R0-break seed 0 gives **p < 0.025**.
- **P5 (secondary rival):** RU-keep preservation is **≤ P1's rate − 0.30**. This rival is expected to lose,
  because it often drops the residual stream; it is there to show how much node 0 alone explains.
- **P6 (wiring controls):** EMPTY-keep preserves **0** of 67, as the noise finder guarantees, and FULL-keep
  preserves **67** of 67. Both are true by construction if the harness is wired correctly. They show the
  wiring, not the method.
- **P7 (noise, C-NOISE):** CPT-keep-again gives the same per-sample decisions as CPT-keep in **67** of 67.

**Anti-vacuity (M3).** P2 and P4 are the discriminating tests. A failure of either is the interesting
outcome, and both are reachable: a residual-keeping random path could preserve or flip the answer as often as
CPT's path. `--sabotage` replaces the CPT path files with the R0 seed-0 files in the CPT arms. The two arms
are then identical, so P2 and P4 must come out REFUTED and the harness must exit 1.

**What would change the reading.**
- If P1 holds but P2 fails, the published paths preserve the decision on this model no better than a
  same-size, residual-keeping random path. That would be a finding about the evaluation's power on small
  models, not proof the method is wrong.
- If P2 holds, the published paths carry decision-relevant information beyond their size and the residual
  stream. That would support the paper's claim on this one model and dataset.

**Off-ramp.** If the arms together take more than 4 hours in the container, R0 drops to seed 0 only. That
change is reported as a deviation.

## Limits, registered now

- One model (14 million parameters), one dataset (Knowns-1000), the authors' own released paths. Nothing here
  tests Pythia-1b, GPT2-xs, the vision models, the path search itself, or the paper's self-repair analysis.
- CPU and newer library versions instead of the authors' pinned GPU stack. The authors' numbers are not
  available to compare against.
- Self-tested: Claude writes and runs the harness. The authors have not reviewed this note.
- The study design is an instrument comparison on fixed released artefacts. The strongest claim it can support
  is "these released paths, under the released evaluation code, on this model and dataset, beat or do not beat
  this rival".

## Triggered controls (M16)

| Trigger | Answer |
|---|---|
| Feasibility (C-FEAS) | yes — counts of published paths, path sizes and node-0 inclusion are in the table above, from the files, before any run. |
| Noise (C-NOISE) | yes — P7 reruns the CPT arm; the rival seeds are printed. |
| Statistics (C-STAT) | yes — exact McNemar on discordant pairs, fixed horizon, two primary tests at α = 0.025. |
| Evidence (C-EVID) | no — no evidence-handling rule is under test. |
| Independence (C-INDEP) | yes — Claude alone wrote and runs the harness; it uses the authors' own evaluation code, so it is not an independent reimplementation. |
| External (C-EXT) | yes — the paper, its code at `6bd459e`, its path files, `known_1000.json`, and Pythia-14m weights from Hugging Face. The code has no licence file, so none of it is copied here. |
| Device (C-DEVICE) | yes — container CPU only; NOT VALIDATED on the S25. |
| Verdict code (C-BUILD) | yes — the harness prints HELD/REFUTED per prediction and exits non-zero on any error or a mismatch with RECORDED. |
| Exploration (C-EXPLORE) | yes — before registration, Claude counted node sets in the published path files (the table above) and read the code. No model was loaded and no evaluation was run. |
| Method comparison (C-METHCOMP) | yes, narrowly — CPT's paths are compared with a random rival under one fixed evaluation. No method is declared better in general. |
| People's data (C-PRIVATE) | no — Knowns-1000 facts are about public figures, from a public dataset; nothing about identifiable private people. |
| Design (C-DESIGN) | yes — design stated above; no claim about transformers in general. |
| Held-out (C-HOLDOUT) | yes — the published paths were chosen by the authors before this note; the rival rule and thresholds are fixed here before any evaluation. |
| Generated inputs (C-SYNTH) | yes — the random rival path files are printed (sizes and node-0 inclusion per block) and compared with CPT's sizes before any rate is read. |

## Falsifiable next predictions (M15)

- **Pythia-1b**, where published paths are sparser (44–47% of nodes): does P2's gap grow? Not run; needs more
  compute than this container.
- **The tiny engine (note084, to be registered separately).** Chad's `tiny-engine-165k` has 2 layers of 2 heads
  and no MLP. That is small enough to try *every* subset of components. The exhaustive answer is then ground
  truth against which a CPT-style search can be checked. It also gives a direct self-repair measurement: knock
  out one head and see how much the other compensates.
- **Self-repair:** the paper's headline finding, that path components show less self-repair, is untested here.

## Provenance (M13)

Claude (Anthropic, Opus 5.5) read the authors' public code and announcement, counted the published path files
and wrote this registration → human validation: not performed → human editing/curation: direction by Chad
Edward Holland → human responsibility: Chad Edward Holland. Review level: direction only. The CPT authors are
credited for the method, code, data and paths; this note implies no endorsement by them.
