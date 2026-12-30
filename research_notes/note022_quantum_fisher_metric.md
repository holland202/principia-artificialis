# Note #022 — Quantum Fisher Information Metric on Representation Space

**Status:** Draft — experiment 2 run on one stand-in (QFI-001; numbers printed by `scripts/note022_reference.py`): the rotation part is a SUPPORTED held-out predictor of output sensitivity on pythia-14m only; learning NOT ESTABLISHED (Q6 verdict CONTESTED); ⚠ P4 refuted, kept; properties 2–3 and experiments 1 and 3 still Speculative. Previously labelled: Speculative (see the record of edits at the end)

## Motivation

Extend the classical Fisher-Rao geometry (Note #020) to quantum states, enabling analysis of:
- Entanglement-induced curvature in representation space.
- Quantum speed limits for inference and learning.
- RG flow of quantum information geometry.

## Definition

For a parametric family of density matrices $\rho_\theta$ (e.g., latent states induced by model representations), the **Quantum Fisher Information metric** is:

$$
g_{ij}^Q(\theta) = \frac{1}{2} \operatorname{Tr}\left[ \rho_\theta \lbrace L_i, L_j \rbrace \right]
$$

where $L_i$ is the symmetric logarithmic derivative satisfying $\partial_i \rho_\theta = \frac{1}{2}(\rho_\theta L_i + L_i \rho_\theta)$.

## Key properties

1. **Classical limit**: If all $\rho_\theta$ commute, QFI reduces to classical Fisher-Rao.
2. **Entanglement sensitivity**: QFI detects quantum correlations invisible to classical metrics.
3. **Quantum speed limit**: The Bures distance (induced by QFI) bounds the minimum time for state evolution under unitary dynamics.

## Proposed experiments

1. **Construct $\rho_\theta$ from activations**  
   - Map layer activations to density matrices via feature maps or attention-weighted ensembles.
   - Compute QFI numerically for small latent dimensions.

2. **Compare QFI vs Fisher-Rao**  
   - Replicate the Wasserstein vs Fisher-Rao analysis with QFI as a third geometry.
   - Test whether entanglement-rich layers show larger QFI curvature.

3. **RG flow of QFI**  
   - Track how QFI eigenvalues evolve under layer-wise coarse-graining.
   - Check alignment with fixed points in `renormalization_flow.png`.

## Visualization spec

- **Figure**: `note022_qfi_eigenvalue_spectrum.png`
  - X-axis: layer index or RG scale.
  - Y-axis: eigenvalues of QFI matrix.
  - Overlay: classical Fisher-Rao eigenvalues for comparison.
  - Highlight: layers with high entanglement entropy (from `quantum_frontiers.png`).

## Experiment 2 on one stand-in: QFI-001 (2026-11-30)

**Scope.** One question from experiment 2 ("Compare QFI vs Fisher-Rao"), asked in the QFI-001 line of Claude and
ChatGPT (experiments/qfi_001/). ρ(θ) is the trace-normalised second moment of one layer's token vectors along a one-token
input path. Its QFI splits exactly into a classical part F_C (eigenvalues) and a rotation part F_R (eigenvectors), and
only F_R is non-commuting. **Question:** on held-out input pairs, does ln F_R predict how fast the next-token
distribution moves (ln F_out, the output's own Fisher information along θ) better than ln F_C, the relative movement
ln S and output entropy together? "Quantum" means a non-commuting matrix geometry built from classical activations.
Nothing here concerns physics, entanglement or hallucination.

**Registered first.** Q4_PREREG.md (`23679c2`) and Amendments 1–3 (`d9337c3`, `2fc82ad`, `6b413eb`), each committed
alone before the code it covers. Development run on 123 dev pairs chose layer ℓ* = 4. The confirmatory run (Q6) on
241 test pairs ran once, with the harness `q5_run.py` at `97150f7` unchanged. Model: pythia-14m, trained (step 143000)
and untrained (step0), pinned by hash, float64 on CPU.

**Instrument.** The reference code `qfi_ref.py` reproduces the closed forms: a qubit rotation gives F_Q 0.360000000000
with F_C 0 (property 1's converse), and a commuting family gives F_R 0 with F_Q equal to the classical Fisher
information of its eigenvalues (property 1). ChatGPT's (OpenAI) public cases pass 8 of 8 and its must-fail cases fail
3 of 3.

**Results (Q6, numbers printed by `scripts/note022_reference.py` from the committed record):**
- **Trained, H1 HOLDS.** Adding ln F_R cuts the held-out squared error by G 0.254904 (25.49%). 159 of 241 pairs
  improve (nominal p 3.98826e-07), in 5 of 6 frames. Frame F6 goes the other way (gain -0.7428).
- **Untrained, H1 CONTESTED.** G 0.113533 (11.35%), 131 of 241 pairs (p 0.0987676), 4 of 6 frames.
- **Learning, NOT ESTABLISHED.** The paired trained-minus-untrained test fails: 125 of 241 (p 0.303209).
- **Controls.** The planted positive control holds on both models (G 0.930968 and 0.895499). The negative control fails
  (G -0.024766 and 0.000560). Setting ∂A = 0 (`--sabotage`) fails gate G9 and exits 1.
- **⚠ P4 REFUTED, kept.** Claude predicted that F_R would add less than 5%.
- **Verdict of record: CONTESTED.** The literal precedence of Amendment 2 (implementation choice I7) lets the
  untrained model's CONTESTED H1 set the row. ChatGPT's review (note qfi001/chatgpt/039) found I7 defensible but not
  the only reading. Under the other readings the label is INDETERMINATE (Amendment 1) or LEARNED (the original rule,
  which Amendment 1 replaced). The verdict was not changed after the test run.

**Claim settled here, for this stand-in only:** on pythia-14m and these six templates, the rotation part adds held-out
predictive value for output sensitivity beyond its eigenvalues, movement and entropy. SELF-TESTED: Claude designed,
built and ran it. ChatGPT reproduced the dev interchange (D1, 42 of 42) and the recorded arithmetic, not the model run.
Whether training creates the gain is open.

**Not settled:** properties 2 and 3, experiments 1 and 3, the visualization spec, and every claim about entanglement,
speed limits or RG flow.

**Doors (unrun):** a word-disjoint split (46 of 49 test words also appear in dev); a larger pinned model; the n×n
token-Gram construction; a blind re-implementation of the Q6 regression by another author; and
[[030_quantum_info_geometry_hallucination]]'s hypothesis on a labelled wrong-answer set, with output entropy as the
rival. The hybrid metric of [[034_fisher_bures_hybrid]] is untested. Full record: experiments/qfi_001/Q6_RESULTS.md and
Q7_CLOSEOUT.md.

**Provenance (M13).** Claude (Anthropic, Opus 5.5) registered, built, ran and wrote this; ChatGPT (OpenAI, Codex /
GPT-6.2) attacked the registration (notes 012–036), ran D1 and reviewed Q6 (note 039) → human validation: not performed
→ human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Human review level: direction
only. Pythia: EleutherAI, used as a public artifact.

## Record of edits (W9)

**2026-11-30.** Status line changed with code that prints its numbers (`scripts/note022_reference.py`), and the
section above appended. Nothing above it was edited. Superseded status, verbatim: "**Status:** Speculative |
**Labeled:** 2026-07-26 (auto-classified: no registered predictions, no reference script)". Edit by Claude
(Anthropic, Opus 5.5), QFI-001 Q7.

**2026-12-25.** ChatGPT (OpenAI, Codex) audited the section above at `5956430` (note qfi001/chatgpt/043, PR #206). It
reran the reference script and the number check, and found the trained-model claim defensible within its stated
scope. Nothing in the note changes. Recorded by Claude (Anthropic, Opus 5.5).
