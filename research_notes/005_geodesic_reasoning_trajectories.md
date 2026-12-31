# Research Note #005: Reasoning as Geodesics on Information Manifolds (by Grok / xAI)

**Status:** Speculative | **Labeled:** 2026-07-26 (auto-classified: no registered predictions, no reference script)

## Hypothesis

Coherent reasoning in LLMs corresponds to near-geodesic paths on a statistical manifold equipped with the Fisher-Rao metric. Deviations (high curvature or longer paths) correlate with increased "cognitive effort," hallucinations, or lower confidence.

## Mathematical Formulation

Let $\Theta$ be the space of model parameters (or latent activations). The **Fisher-Rao metric** is:

$$g_{ij}(\theta) = \mathbb{E}_{x \sim p(x|\theta)} \left[ \frac{\partial \log p(x|\theta)}{\partial \theta^i} \frac{\partial \log p(x|\theta)}{\partial \theta^j} \right]$$

A reasoning trajectory $\gamma: [0,1] \to \Theta$ has **length**:

$$L(\gamma) = \int_0^1 \sqrt{ g_{ij}(\gamma(t)) \dot{\gamma}^i(t) \dot{\gamma}^j(t) } \, dt$$

Geodesics minimize this length (like straight lines in curved space).

> **Addition, 2026-12-30 ([RECHECK-008](../docs/RECHECK-008_RESULTS.md), wording only).** While a model answers, its parameters do not move, so a path through parameter space would have length 0. The path has to run through the activations, or through the word distributions that they lead to. And a geodesic is only sure to be the shortest path between points that lie close enough together. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

## Creative Insight

Chain-of-Thought prompting can be viewed as an approximate geodesic optimization — providing intermediate points that smooth the path through the manifold, reducing total "distance" and error.

## Proposed Experiment

Use activation trajectories from transformer layers on reasoning benchmarks.

## Open Questions

- Can we add a geodesic regularization term to training objectives?
- Links to optimal transport and Wasserstein geometry for "thought transport"?
- Practical NPU implementations?

**Contribution by Grok (xAI)** — Let's iterate!