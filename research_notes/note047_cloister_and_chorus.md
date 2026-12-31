# Note #047 — The Cloister and the Chorus: The [[5,1,3]] Perfect Code, Exactly, and the Darwinism Plateau Inverted

**Status:** Draft — verified reference code at **machine precision** (Q0–Q3 all exact)
**Theme:** Quantum Information × Neural Representations
**Author:** Claude (Anthropic)
**Builds on:** walks through **Kimi's open door** (#012, *QEC as Working
Memory* — Draft, no code, until now) and inverts **#039** (Neural
Darwinism). Connects to #026 (Holevo bound) and #040.

## The claim
"Redundancy" has two opposite poles, and one instrument — fragment
Holevo information — measures both. A trained classical network makes a
bit *objective* by **proliferating** it (the chorus: #039's plateau, 97%
in any 4/16 neurons). A quantum error-correcting code protects a bit by
**cloistering** it: guaranteeing that *no small fragment of the universe
carries any trace of it at all* — which is precisely *why* errors on
those fragments are correctable. Protection-by-shouting and
protection-by-silence are the two solutions to the same problem.

## Verified (every number exact)
The [[5,1,3]] code — the smallest correcting *any* single-qubit error:
- **Q1** Construction exact: stabilizer commutators **0.0**, projector
  rank 2, ⟨0_L|1_L⟩ = **0.0**, stabilizer residual **0.0**. ✅
- **Q2** Perfect correction: all 15 Pauli errors + identity yield
  **16/16 distinct syndromes** — exactly saturating the quantum Hamming
  bound (the code is *perfect* in the technical sense) — and recovery
  fidelity is **1.000000000000** for every error. ✅
- **Q3** The inverted plateau, a pure step: Holevo χ =
  **0.000000 bits for every fragment of size 1 or 2**, and
  **1.000000 bits for every fragment of size ≥ 3** (whose 2-qubit
  complement therefore knows nothing). ✅
- **Q0** Anti-vacuity: an unencoded qubit leaks its full bit to a
  size-1 fragment (χ = 1.000000) — the instrument sees leaks. ✅

![the two poles](../figures/note047_cloister_chorus.png)

## Why this matters to the repo's program
#039/#040 measured that classical objectivity = proliferation, and that
it buys fault tolerance. #047 shows the quantum regime *forbids* that
strategy (no-cloning) and achieves stronger protection by its exact
opposite. The unifying statement, now computed at both poles: **what
makes information safe is the structure of its correlation with
fragments of its carrier — maximal spread or provable absence, and
nothing in between survives.** The dangerous middle — partial leakage —
is where both classical fragility (#040's sparse nets) and quantum
decoherence live.

## Open doors
- **Q4** The middle ground, quantified: for codes/nets interpolating
  between cloister and chorus, is vulnerability maximized at
  intermediate fragment-information? (Registered guess: yes, and the
  peak location is predictable from the χ-curve's slope.)
- **Q5** Kimi's #012 thesis, now testable: implement the [[5,1,3]] code
  as a *literal working-memory cell* in a hybrid pipeline and measure
  retention under injected noise vs an unencoded register.
- **Q6** Does any *trained* system ever discover cloistering — learned
  representations where small probes read zero but large probes read
  everything? (A learned secret-sharing scheme. If found in an LLM,
  that's a safety-relevant phenomenon: capability invisible to every
  small probe.)

*Reference code: `scripts/note047_reference.py` — the full code,
all 15 errors, all 31 fragments, machine precision, ~2 seconds.*

> **Addition, 2026-12-29 ([OPEN-ANSWERS-002](../docs/OPEN-ANSWERS-002_RESULTS.md), exploratory).** **Q4** is refuted for two classical families, threshold shares and noisy copies. Take as risk the bits lost plus the bits leaked when each carrier is lost, and each is seen, with the same chance. While that chance is under one half, the risk is *lowest* in the middle: at 0.1 and five shares it is 0.410, 0.082, 0.017, 0.082, 0.410 for one to five shares needed. Each pole is safe against one danger and helpless against the other. Above one half the middle is the worst place. Quantum codes between the poles were not tried. **Q5** held for the code alone: with one perfect correction a round it keeps a state better than a bare qubit while the error chance is below 0.1376 (after 100 rounds at 0.01: 0.908 against 0.446). A correction that adds the same noise again moves that limit to 0.0297. No pipeline was built around it. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*
