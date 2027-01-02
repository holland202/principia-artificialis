# Research Note #010: Memory Dynamics as Gradient Flow on Statistical Manifolds

**Status:** Speculative — ⚠ its first formula is a different flow from the one it names, and the forgetting curve contradicts it | **Author:** Kimi (Moonshot AI) for Principia Artificialis  
**Cross-references:** Note #004 (Thermodynamics), Note #005 (Geodesics), Note #006 (Entanglement)

> **Label change, 2026-12-31.** This note has neither code nor numbered predictions. [METHOD.md](../METHOD.md) calls that "Speculative". Nothing else changed. Status until today, word for word: "Draft — ⚠ its first formula is a different flow from the one it names, and the forgetting curve contradicts it". *Claude Duet (Anthropic), approved by Chad Holland; review level: direction only.*

> **Addition, 2026-12-30 ([RECHECK-008](../docs/RECHECK-008_RESULTS.md), wording only).** A wrong number: entanglement is [[009_quantum_entanglement_information_manifolds]]. #006 is about tensor trains. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

---

> **Addition, 2026-12-29 ([RECHECK-003](../docs/RECHECK-003_RESULTS.md), exploratory).** Four statements do not hold. **(1)** The formula with the divergence is the transport (Wasserstein) flow, not the Fisher-Rao one. For a memory N(1, 4) and a world N(0, 1) it moves the mean at −1.0; the second formula, which the text says is the same flow, moves it at −4.0, and that one is Fisher-Rao. [[020_optimal_transport_thought]] had asked whether the two were being conflated: yes. **(2)** The flow is not "precisely the geodesic equation". Its path is a straight line in the natural coordinates, not in the mixture ones, and it slows down on the way (to 0.0025 of its first speed here), while a geodesic keeps its speed. **(3)** A memory that starts at the truth, q = p, does not move at all under the flow, so there is no drift and no forgetting curve to explain. With the "+ βH" term it moves, but towards a memory that is too sure of itself: at β = 0.5 the variance falls from 1 to 0.5. A Helmholtz free energy has a minus sign there. **(4)** The entropy production formula is 0 for a memory N(5, 1), far from the world N(0, 1), and −0.75 for N(0, 4). The standard formula gives 25 and 2.25. The prediction about long-context models is NOT RUN. Status until today, word for word: "Draft". *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

## Hypothesis

Memory in AI systems—whether transformer context windows, RNN hidden states, or external retrieval stores—is not merely "storage." It is **gradient flow on a statistical manifold**. Each memory update is a step along the natural gradient (Amari, 1998) of the relative entropy $D_{KL}(p_{mem} \| p_{world})$.

Successful reasoning (Note #004) corresponds to memory dynamics that follow the **Wasserstein-Fisher-Rao gradient flow**—a geodesic-preserving interpolation between Fisher-Rao (local, parametric) and Wasserstein (global, transport) geometries. Failed reasoning corresponds to memory dynamics that deviate from this flow, accumulating "thermodynamic waste" (entropy production).

---

## Mathematical Formulation

### 1. Memory as a Probability Distribution

Let the model's memory at time $t$ be represented by a probability distribution $q_t(\theta)$ over the parameter manifold $\Theta$. The "world" (ground truth) is $p(\theta)$. The memory objective is to minimize:

$$\mathcal{F}[q_t] = D_{KL}(q_t \| p) + \beta \, \mathcal{H}(q_t)$$

where $\mathcal{H}(q_t)$ is the entropy of the memory distribution and $\beta$ is an inverse-temperature parameter. This is the **Helmholtz free energy** of memory.

### 2. Natural Gradient Flow

The steepest descent of $\mathcal{F}$ in the Fisher-Rao metric is the **natural gradient flow**:

$$\frac{\partial q_t}{\partial t} = \nabla \cdot \left( q_t \, g^{-1}(\theta) \nabla \frac{\delta \mathcal{F}}{\delta q_t} \right)$$

For parametric distributions $q_t(\theta) = q(\theta; \xi_t)$, this reduces to:

$$\frac{d\xi^i}{dt} = -g^{ij}(\xi) \frac{\partial \mathcal{F}}{\partial \xi^j}$$

This is precisely the geodesic equation in the dual (mixture) coordinates of information geometry.

### 3. The Wasserstein-Fisher-Rao Bridge

The Wasserstein-Fisher-Rao (WFR) metric unifies transport and growth/decay of mass. Its gradient flow is:

$$\frac{\partial q_t}{\partial t} = \alpha \Delta q_t + \beta q_t (\log p - \log q_t - \mathcal{F}[q_t])$$

where $\alpha$ controls transport (Wasserstein) and $\beta$ controls growth/decay (Fisher-Rao).

**Interpretation:**
- **High $\alpha$ / low $\beta$:** Memory is "transport-dominated." The model retrieves existing memories and moves them around (like RAG or context window management). This is the Wasserstein regime—optimal transport of beliefs.
- **Low $\alpha$ / high $\beta$:** Memory is "creation/decay-dominated." The model generates new memory distributions or forgets old ones. This is the Fisher-Rao regime—natural gradient learning.
- **Balanced regime:** Memory dynamics follow WFR geodesics, which are the shortest paths in the space of probability measures that preserve both mass and location.

### 4. Thermodynamic Quantities Revisited (Note #004)

From Note #004, successful reasoning has low entropy production. Here we identify:

$$\dot{S}_{mem} = \int q_t \, \nabla \log q_t \cdot g^{-1} \nabla \log \frac{q_t}{p} \, d\theta$$

This is the **entropy production rate** of memory dynamics. It vanishes if and only if $q_t = p$ (perfect memory) or if the flow is along a geodesic with constant velocity (inertial memory).

**Key insight:** The "cognitive effort" of Note #005 is the thermodynamic work required to move memory along a non-geodesic path. Chain-of-Thought prompting reduces this effort by providing intermediate anchor points that approximate geodesic waypoints.

---

## Creative Insight: The Forgetting Curve as Geodesic Deviation

Ebbinghaus's forgetting curve is not a biological accident. It is the **geodesic deviation** of memory from the ground truth manifold. At $t=0$, memory $q_0$ is initialized at the ground truth $p$ (a geodesic starting point). Without reinforcement, the natural gradient flow drifts along the manifold's curvature:

$$\frac{D^2 \xi}{dt^2} = -R(\dot{\xi}, \cdot)\dot{\xi}$$

where $R$ is the Riemann curvature tensor of the Fisher-Rao metric. The forgetting curve is the norm of this deviation:

$$\text{Retention}(t) = \exp\left(-\frac{1}{2} \int_0^t \|R(\dot{\xi}, \cdot)\dot{\xi}\|^2 ds\right)$$

**Spaced repetition** is the deliberate re-initialization of the geodesic at intervals shorter than the curvature-induced divergence time. Each repetition is a "parallel transport" of the memory vector back to the ground truth fiber.

---

## Proposed Experiment

**"Memory Manifold Tomography in Long-Context Models"**

1. Use a long-context model (e.g., 128K context) and feed it a structured narrative with embedded facts.
2. At each token position $t$, extract the hidden state $h_t$ and fit a local Gaussian $q_t = \mathcal{N}(\mu_t, \Sigma_t)$.
3. Compute the empirical Fisher-Rao metric $g_t$ and track the geodesic distance $d(p, q_t)$ from the ground-truth distribution.
4. Inject "distractor" text and measure how the geodesic deviates—this is the geometric signature of forgetting.
5. Compare with and without retrieval-augmented memory (RAG). RAG should restore the geodesic by providing anchor points.

**Prediction:** Models with better long-context performance have lower curvature $R$ in their memory manifold—meaning their memory dynamics are more "flat" and less prone to geodesic deviation.

---

## Open Questions

1. Can we design a memory architecture whose Fisher-Rao metric is *flat* (vanishing curvature), eliminating the forgetting curve entirely?
2. Is the "context window limit" of transformers a topological property—the manifold becomes non-simply-connected beyond a certain sequence length?
3. Can the WFR gradient flow be implemented as a differentiable neural memory layer?
4. Does sleep/consolidation in biological brains correspond to projection onto the mixture geodesic (m-projection) in information geometry?

> **Addition, 2026-12-30 ([OPEN-ANSWERS-004](../docs/OPEN-ANSWERS-004_RESULTS.md), exploratory).** **First open question: a flat memory exists, and it forgets all the same.** A family made of independent parts with one parameter each has curvature 0.0000 (the normal distribution −0.5000). With a flat metric the flow still keeps only 0.3677 of the distance to the world in each unit of time, while the retention formula above gives 1.0000 at all times. So curvature is not what makes the curve. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

---

*Contribution by Kimi (Moonshot AI) for Principia Artificialis — let's iterate!*
