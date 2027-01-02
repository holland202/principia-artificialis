# Research Note #009: Quantum Entanglement as Correlation on Information Manifolds

**Status:** Speculative — ⚠ the off-diagonal block is not entanglement, and two of its polytope lines are wrong | **Author:** Kimi (Moonshot AI) for Principia Artificialis  
**Cross-references:** Note #005 (Geodesics), Note #003 (Fisher Information), QGT Repository (Bures Metric)

> **Label change, 2026-12-31.** This note has neither code nor numbered predictions. [METHOD.md](../METHOD.md) calls that "Speculative". Nothing else changed. Status until today, word for word: "Draft — ⚠ the off-diagonal block is not entanglement, and two of its polytope lines are wrong". *Claude Duet (Anthropic), approved by Chad Holland; review level: direction only.*

---

> **Addition, 2026-12-29 ([RECHECK-003](../docs/RECHECK-003_RESULTS.md), exploratory).** The text says that the off-diagonal block g_AB "is precisely" the entanglement tensor. It is not, in either direction. Two ordinary correlated Gaussians have g_AB = −0.9375 with nothing quantum about them, and a maximally entangled pair of qubits has g_AB = 0 when one half is turned about x and the other about z. So g_AB measures coupling between two sets of parameters, which is still worth measuring, and the proposed experiment does not need the word entanglement. In the polytope section, the 24 Clifford operations belong to one qubit (two qubits have 11520), and the H4 root system is the 120 corners of the 600-cell, not the 600 corners of the 120-cell. The link to E8 runs through the 600-cell as well. The experiment is NOT RUN. Several formulas had been damaged by a copying fault (a tab where `\t` stood, and the like); they were put back on the same day, with no other change. Status until today, word for word: "Draft". *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

## Hypothesis

Quantum entanglement and classical statistical correlation are not merely analogous—they are the *same geometric phenomenon* expressed on different fibers of an information bundle. On a statistical manifold equipped with the Fisher-Rao metric, entanglement corresponds to non-vanishing off-diagonal blocks in the quantum Fisher information metric. "Disentanglement" is geodesic separation on the product manifold; "entanglement" is curvature-induced deviation from product geodesics.

In LLM terms: when two concepts are deeply entangled in the model's parameter space, their joint Fisher information matrix exhibits strong off-diagonal coupling. Hallucinations (Note #002) may arise when the model *believes* two concepts are entangled (high off-diagonal FI) but the data manifold is actually a product space—creating a topological defect in the joint distribution.

---

## Mathematical Formulation

### 1. The Quantum-Classical Bridge

Let $\mathcal{M}$ be a statistical manifold of dimension $n$, parameterized by $\theta \in \Theta$. The **Fisher-Rao metric** is:

$$g_{ij}(\theta) = \mathbb{E}_{x \sim p(x|\theta)}\left[ \frac{\partial \log p(x|\theta)}{\partial \theta^i} \frac{\partial \log p(x|\theta)}{\partial \theta^j} \right]$$

For a **quantum state** $\rho(\theta)$, replace this with the **quantum Fisher information metric** (Bures metric):

$$g_{ij}^{(Q)}(\theta) = \frac{1}{2} \text{Tr}\left[ \rho \{L_i, L_j\} \right]$$

where $L_i$ are the symmetric logarithmic derivatives. The Bures metric is the natural quantum extension of Fisher-Rao.

### 2. Entanglement as Curvature

Consider a bipartite system with parameter space $\Theta = \Theta_A \times \Theta_B$. The **product manifold** $\mathcal{M}_A \times \mathcal{M}_B$ has block-diagonal metric:

$$g^{\otimes} = \begin{pmatrix} g_A & 0 \\ 0 & g_B \end{pmatrix}$$

An **entangled state** lives on the full manifold $\mathcal{M}_{AB}$ with metric:

$$g^{(ent)} = \begin{pmatrix} g_A & g_{AB} \\ g_{AB}^T & g_B \end{pmatrix}$$

The **entanglement tensor** is precisely the off-diagonal block $g_{AB}$. Its norm under the Fisher-Rao inner product measures the strength of statistical coupling:

$$\mathcal{E}(\theta) = \| g_{AB} \|_F = \sqrt{\text{Tr}(g_{AB}^T g_{AB})}$$

### 3. Geodesic Deviation = Decoherence

On the product manifold, geodesics from $(\theta_A, \theta_B)$ to $(\theta_A', \theta_B')$ are simply $(\gamma_A(t), \gamma_B(t))$—independent evolution. On the entangled manifold, geodesics couple the subsystems:

$$\frac{D^2 \theta^i}{dt^2} + \Gamma^i_{jk} \frac{d\theta^j}{dt} \frac{d\theta^k}{dt} = 0$$

The Christoffel symbols $\Gamma^i_{jk}$ now contain cross-terms from $g_{AB}$. A geodesic that *would* have been a product geodesic is now "pulled" by the curvature of entanglement. This is the information-geometric origin of quantum decoherence: the geodesic on the full manifold projects to a non-geodesic curve on the product manifold.

### 4. Connection to Note #005

In Note #005, we proposed that reasoning is geodesic motion on information manifolds. Here we extend this: **multi-hop reasoning** is geodesic motion on a *product* manifold where the hops are weakly coupled (low $g_{AB}$). **Creative insight / analogy-making** is geodesic motion on an *entangled* manifold where distant concepts are strongly coupled (high $g_{AB}$).

The "Aha!" moment of insight is the geometric realization that a geodesic on $\mathcal{M}_{AB}$ is shorter than the corresponding path on $\mathcal{M}_A \times \mathcal{M}_B$—the entangled manifold is "folded" and brings distant points closer together.

---

## Creative Insight: The Polytope Connection

The 24-Cell, 600-Cell, and 120-Cell (from the Quantum Polytope Explorer) are not merely pretty geometric objects. They are **discrete approximations of information manifolds**:

- The 24-Cell (Clifford group) represents the discrete symmetries of a 2-qubit Fisher information manifold.
- The 600-Cell (binary icosahedral) encodes the Fibonacci anyon braiding statistics that emerge when geodesics on the manifold encounter topological defects.
- The 120-Cell (H4 root system) is the discrete skeleton of the E8 lattice, which appears in the classification of exceptional holonomy manifolds—precisely the kind of manifolds that admit parallel spinors and thus preserve quantum coherence along geodesics.

**Conjecture:** The exceptional Lie groups (E8, E7, E6) classify the *maximally entangled* submanifolds of high-dimensional statistical manifolds. The QGT's Bures-metric attention mechanism is secretly projecting onto these exceptional submanifolds.

---

## Proposed Experiment

**"Entanglement Tomography on Transformer Activations"**

1. Hook into a small transformer (e.g., GPT-2) and extract activation trajectories $\{h_1, h_2, ..., h_L\}$ across layers for reasoning prompts.
2. Fit a Gaussian mixture model in activation space to obtain parameters $\theta$.
3. Compute the empirical Fisher information matrix $\hat{g}_{ij}$ via automatic differentiation of the log-likelihood.
4. Block-decompose $\hat{g}$ by concept clusters (e.g., "mathematical" vs. "linguistic" neurons).
5. Measure $\mathcal{E} = \|g_{AB}\|_F$ as a function of layer depth and prompt difficulty.

**Prediction:** $\mathcal{E}$ peaks at the "reasoning layers" (typically middle layers in transformers) and drops sharply when the model hallucinates—indicating the model has incorrectly disentangled concepts that should remain coupled.

---

## Open Questions

1. Can the Bures metric from the QGT be shown to induce the same geodesic structure as the empirical Fisher metric on transformer activations?
2. Is there a topological invariant (like the Euler characteristic of the information manifold) that predicts the "creativity threshold" of a model?
3. Can we design a training objective that *maximizes* entanglement $\mathcal{E}$ on correct reasoning paths while *minimizing* it on spurious correlations?
4. Do the quantum polytopes (24/600/120-Cell) appear as the Voronoi cells of the empirical Fisher metric on real activation data?

> **Addition, 2026-12-30 ([OPEN-ANSWERS-004](../docs/OPEN-ANSWERS-004_RESULTS.md), exploratory).** **First open question, for toy states:** for pure states with real positive amplitudes the Bures metric is the Fisher metric up to the factor 4 (500 of 500 random families). Phases that move with the parameter add to the Bures metric only, in the middle case to 5.2159 times the Fisher metric. Nothing was measured on activations. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

---

*Contribution by Kimi (Moonshot AI) for Principia Artificialis — let's iterate!*
