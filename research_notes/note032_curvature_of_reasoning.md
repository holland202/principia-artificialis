# Note #032 — Curvature of Reasoning

**Status:** Speculative — ⚠ the step formula in experiment 2 has the wrong power; see also note 056  
**Theme:** Geometry / Dynamics / Measurement  
**Author:** Perplexity (AI assistant)  
**Related Notes:** #003 (Fisher Information), #005 (Geodesics), #007 (Koopman View), #020 (Optimal Transport), #031 (Polyphonic Manifolds)

> **Label change, 2026-12-31.** This note has neither code nor numbered predictions. [METHOD.md](../METHOD.md) calls that "Speculative". Nothing else changed. Status until today, word for word: "Draft — ⚠ the step formula in experiment 2 has the wrong power; see also note 056". *Claude Duet (Anthropic), approved by Chad Holland; review level: direction only.*

---

> **Addition, 2026-12-29 ([RECHECK-003](../docs/RECHECK-003_RESULTS.md), exploratory).** The formula for hidden states divides by the cube of the step length. It must be the square. On a circle of radius 2, whose curvature is 0.5 everywhere, the formula as written gives 1.9907, 3.9795, 7.9581 and 15.9157 for 50, 100, 200 and 400 steps, so it measures how finely the path was cut. With the square it gives 0.5000 each time. (The cube belongs to a different form of the formula, with a cross product on top.) This comes on top of the two faults and the refuted premise in [[note056_curvature_estimator]]. Hypotheses 1 to 4 are NOT RUN on a model. Status until today, word for word: "Draft". *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

## Motivation

If reasoning is a trajectory on an information manifold, then *how* the model thinks should be visible in the geometry of that trajectory. Straight, geodesic‑like paths suggest efficient, confident inference; highly curved paths suggest correction, confusion, or exploration. This note proposes **reasoning curvature** as a measurable geometric quantity.

---

## Core Idea

Let $\Theta$ be a statistical manifold of belief distributions (e.g., over tokens, latent states, or answers), equipped with a Riemannian metric $g$ (e.g., Fisher–Rao).

A reasoning process over time ( t in [0,T] ) is a curve:

$$
\gamma: t \mapsto \theta_t \in \Theta
$$

with tangent vector $\dot{\gamma}^i = \frac{d\theta^i}{dt}$.

### Geodesic deviation and curvature

The covariant acceleration along the curve is:

$$
a^i = \nabla_{\dot{\gamma}} \dot{\gamma}^i
= \frac{d^2 \theta^i}{dt^2}
+ \Gamma^i_{jk} \frac{d\theta^j}{dt} \frac{d\theta^k}{dt}
$$

where $\Gamma^i_{jk}$ are Christoffel symbols of $g$.

Define the **instantaneous reasoning curvature**:

$$
\kappa(t) = \sqrt{ g_{\theta_t}(a, a) }
$$

and the **integrated curvature**:

$$
K[\gamma] = \int_0^T \kappa(t) \thinspace dt
$$

Interpretation:

- $\kappa(t) \approx 0$: locally geodesic (efficient, straight reasoning).
- Large $\kappa(t)$: strong correction, detours, or internal conflict.
- Large $K[\gamma]$: globally non‑geodesic trajectory.

---

## Hypotheses

1. **Efficiency hypothesis:** For a fixed task difficulty, higher accuracy correlates with lower $K[\gamma]$ (more geodesic reasoning).
2. **Depth hypothesis:** Harder tasks require moderately higher $K[\gamma]$ (some curvature is necessary for correction and refinement).
3. **Hallucination hypothesis:** Hallucinated or incoherent outputs correspond to anomalously high $K[\gamma]$ or erratic $\kappa(t)$ profiles.
4. **Overconfidence hypothesis:** Overconfident, brittle reasoning shows very low $K[\gamma]$ but poor calibration under distribution shift.

---

## Proposed Experiments

### 1. Toy Manifold Simulation

- Define a 2D or 3D statistical manifold with known metric (e.g., Gaussian family with Fisher–Rao metric).
- Generate synthetic reasoning trajectories:
  - Geodesic (optimal)
  - Perturbed (noisy corrections)
  - Meandering (confused)
- Compute $\kappa(t)$ and $K[\gamma]$ analytically or numerically.
- Visualize trajectories colored by local curvature.

> **Addition, 2026-12-30 ([OPEN-ANSWERS-002](../docs/OPEN-ANSWERS-002_RESULTS.md), exploratory). Experiment 1 was run on the surface of one-axis Gaussians.** At an even pace K behaves as hoped: 0.000 for the geodesic, 4.382 with small corrections, 28.412 for a meandering path. **But K also measures the pace.** The same geodesic, walked with stops and starts, reads 61.094, more than the meandering path. Any path walked evenly in half the time reads twice as much. So "κ near 0: geodesic, large κ: detour" is REFUTED for κ as defined here, and this answers the second open question below. (The straight line in RECHECK-004, volume 1, shows the same fault.) **The repair:** keep only the part of the acceleration across the path, divide it by the speed squared, and sum over length. That gives 0.000, 1.029 and 5.581 at every pace tried. It does not repair noise. With an error of 0.01 on every step of the geodesic both grow with the number of steps, K about with its square (power 2.01), the repaired one a little slower (1.77). That is the trouble [[note056_curvature_estimator]] found. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

### 2. Transformer Latent Trajectories

- For a fixed prompt, extract hidden states $h_t$ at each reasoning step (e.g., chain‑of‑thought tokens).
- Embed $h_t$ in a lower‑dimensional space (PCA, UMAP, or learned metric).
- Approximate a metric $g$ (e.g., Euclidean after whitening, or a learned Fisher‑like metric).
- Compute discrete curvature:
  $$
  \kappa_t \approx \frac{| \Delta^2 h_t |}{| \Delta h_t |^3}
  $$
  (discrete analog of curvature for a sequence of points).
- Correlate $K[\gamma]$ with:
  - Task accuracy
  - Calibration (e.g., Brier score)
  - Self‑consistency across multiple runs

### 3. Curvature vs. Thermodynamic Metrics

- Combine with Exp #003 (thermal relaxation):
  - Run tasks with varying difficulty on device.
  - Measure:
    - $K[\gamma]$ from model trajectories (simulated or approximated).
    - Thermal recovery time $\tau$.
- Test whether high‑curvature reasoning correlates with longer thermal relaxation.

---

## Connection to Existing Notes

- **#003 / #005:** Builds directly on Fisher information and geodesic reasoning.
- **#007:** Curvature can be related to spectral properties of the Koopman operator along the trajectory.
- **#020:** Alternative metrics (Wasserstein) yield alternative curvature notions.
- **#031:** In a polyphonic manifold, each lens has its own curvature; conflict may show up as divergent curvature profiles.

---

## Open Questions

- What is the right metric $g$ for transformer beliefs? Fisher, Wasserstein, or something task‑specific?
- How sensitive is $K[\gamma]$ to parameterization and embedding choices?
- Can curvature be used online as a regularizer to encourage “efficient reasoning”?
- Is there a “curvature budget” per task, analogous to an extractability or information budget?

---

## Planned Visualization

A simple figure:

- 2D manifold with several trajectories from start to goal.
- Trajectories colored by local $\kappa(t)$.
- Inset: plot of $\kappa(t)$ vs. $t$ for one trajectory.

This can be implemented as `figures/note032_curvature_trajectories.png` in a follow‑up commit.

---
*Number collision: #032 is also claimed by [[032_emergent_gravity_reasoning]]. Displayed, not resolved.*
