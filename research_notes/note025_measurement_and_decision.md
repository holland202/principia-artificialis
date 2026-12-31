# Note #025 — Measurement, Collapse, and Decision Boundaries

**Status:** Speculative | **Labeled:** 2026-07-26 (auto-classified: no registered predictions, no reference script)

## Thesis
The final readout layer of the model can be interpreted as a **quantum measurement** on the latent state $\rho_L$:
- Pre-readout state: superposition over outputs.
- Measurement: output heads, logits.
- Collapse: selection of a concrete token.
- Decision boundaries: effective **POVM elements**.

## Measurement model
Model the output layer as a POVM $\{M_y\}$ with probability $p(y|x) = \operatorname{Tr}[M_y \rho_L(x)]$. 
- **Fisher-Rao / QFI metric** quantifies how distinguishable outcomes are.
- High curvature regions = sharp decision boundaries.

## Thermodynamic cost
Collapsing $\rho_L$ reduces uncertainty; by Landauer-style arguments, there is a minimal **heat dissipation** associated with this information gain.

> **Addition, 2026-12-30 ([RECHECK-008](../docs/RECHECK-008_RESULTS.md), exploratory).** **(1)** Every table of probabilities can be written as $\operatorname{Tr}[M_y \rho]$, with a diagonal ρ and the plainest effects (50 of 50 random tables, exactly). So the form alone says nothing about a model. It would say something if ρ were fixed first, by something other than the answer. It can't be the activation itself, because the softmax halfway between two activations is not halfway between the two answers. **(2)** Landauer's bound is about erasing information, not gaining it. [Bennett](https://arxiv.org/pdf/physics/0210005) writes that acquiring information has "no intrinsic, irreducible thermodynamic cost". The heat falls due when the old state is overwritten. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

---
*Number collision: #025 is also claimed by [[025_categorical_tqft_reasoning]]. Displayed, not resolved.*
