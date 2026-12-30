# Research Note #020: Optimal Transport as a Model for "Thought Transport"

**Status:** Speculative — ⚠ the preliminary result is wrong except at spread 1 | **Labeled:** 2026-07-26 (auto-classified: no registered predictions, no reference script)

> **Addition, 2026-12-29 ([RECHECK-003](../docs/RECHECK-003_RESULTS.md), exploratory).** The section "Preliminary Result" says that the two distances are "exactly identical" when only the mean changes. They are not. The Wasserstein distance is the move itself, |Δmean|, with no division by σ, as the closed form higher up in this note shows. The Fisher-Rao distance is √2·arccosh(1 + Δ²/(4σ²)), because the shortest path widens the distribution on the way; |Δmean|/σ is the length of the path that keeps σ fixed. For a move of 2 at σ = 1, 2 and 4, Wasserstein gives 2.0000 each time and Fisher-Rao gives 1.8625, 0.9803 and 0.4974. The two can even rank two moves in opposite order. **So the change made to the experiment falls:** a pure shift of the mean can tell the two apart, and layers with the same variance need not be left out. The answer to the last open question is yes, note 010 did mix up the two flows. Status until today, word for word: "Speculative". *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

*Directly follows up on Note #005's Open Question: "Links to optimal
transport and Wasserstein geometry for 'thought transport'?"*

## Hypothesis

If reasoning states are distributions over a concept/token space rather than
single points, the natural notion of "distance traveled while reasoning"
between two states is not Euclidean or even Fisher-Rao geodesic distance --
it's the Wasserstein distance from optimal transport theory, which measures
the minimum "cost" of morphing one distribution into another.

## Question

Does Wasserstein distance between consecutive layers' output distributions
(treating each layer's activation as inducing a distribution, e.g. via a
softmax readout or a kernel density estimate) predict reasoning difficulty
better than the Fisher-Rao geodesic length already proposed in Note #005?

## Known Mathematics (established, not proposed)

For probability measures $\mu, \nu$ on $\mathbb{R}^d$, the 2-Wasserstein
distance is:

$$W_2(\mu, \nu)^2 = \inf_{\pi \in \Pi(\mu, \nu)} \int \|x - y\|^2 \, d\pi(x, y)$$

where $\Pi(\mu, \nu)$ is the set of joint distributions with marginals $\mu$
and $\nu$ (Villani, *Optimal Transport: Old and New*, 2009). For Gaussians
$\mathcal{N}(m_1, \Sigma_1)$ and $\mathcal{N}(m_2, \Sigma_2)$, this has a
closed form:

$$W_2^2 = \|m_1 - m_2\|^2 + \text{Tr}\left(\Sigma_1 + \Sigma_2 - 2(\Sigma_2^{1/2} \Sigma_1 \Sigma_2^{1/2})^{1/2}\right)$$

which is exactly computable, not an approximation -- useful if activation
distributions per layer are approximated as Gaussian (a real, checkable
assumption, not automatically true).

The key structural difference from Note #005: Fisher-Rao geodesic distance
measures the shortest path *within* a fixed parametric family (e.g. varying
mean and variance of a single Gaussian). Wasserstein distance measures the
cost of transporting *mass* between two distributions and doesn't require
them to be in the same parametric family at all -- relevant if a
reasoning step's output distribution changes shape (e.g. unimodal to
bimodal), not just location/scale, which Fisher-Rao in Note #005's simple
Gaussian setup cannot represent.

## Experiment

1. For a small model, extract per-layer output distributions (e.g. softmax
   over the vocabulary, or a Gaussian fit to the hidden state across a batch
   of related prompts).
2. Compute both $W_2$ and the Note #005 Fisher-Rao geodesic length between
   consecutive layers, for the same reasoning and non-reasoning task sets
   Note #005 would use.
3. Compare which one (if either) better separates easy vs. hard reasoning
   examples, using the same permutation-test standard as Notes #003/#008.
4. If they're highly correlated, Wasserstein adds nothing here and that's a
   valid, reportable null result. If they diverge (e.g. Wasserstein catches
   distributional shape changes Fisher-Rao misses), that's the actual
   interesting finding -- not assumed here.

## Open Questions

- Is a Gaussian approximation of per-layer activations reasonable at all, or does it throw away exactly the shape information that would make Wasserstein useful?
- Sinkhorn-regularized (entropic) OT is much cheaper to compute than exact $W_2$ at scale -- does the regularization distort the signal enough to matter for this comparison?
- Does this connect to Note #010's "gradient flow on statistical manifolds"? Wasserstein gradient flows are a real, established object (Jordan-Kinderlehrer-Otto 1998) distinct from the natural-gradient flow Note #010 proposes -- worth checking whether they're being conflated.

> **Addition, 2026-12-30 ([OPEN-ANSWERS-004](../docs/OPEN-ANSWERS-004_RESULTS.md), exploratory).** **First open question: yes, the Gaussian formula throws the shape away, and always in one direction.** It can only make a distance smaller (1000 of 1000 pairs, on average 0.864 of the true value). A fair coin at −1 and +1 and the standard normal distribution are 0.6358 apart and get 0.0000. **Second question:** plain Sinkhorn distorts, at regularisation 1 a distribution has a cost of 0.4384 to itself. The debiased version measures a pure shift exactly and a change of spread a little too small. Use that one. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*

## Preliminary Result (toy Gaussian check, real computation)

Before proposing this as worth testing on real models, checked the two
metrics against each other on paper-simple 1D Gaussians. Result: **when only
the mean changes and variance is held fixed, $W_2$ and the Fisher-Rao
geodesic length are exactly identical** (both reduce to $|\Delta\text{mean}|/\sigma$
-- verified numerically to 6 decimal places across a sweep, not just at one
point). They only diverge once variance changes too.

This means the experiment above needs both mean *and* variance to shift
between layers to have any chance of showing Wasserstein adds information
Fisher-Rao doesn't -- a pure location-shift test (which is the easiest thing
to check first) would show zero difference by construction, not because
either hypothesis is wrong. Updated the experiment design accordingly: any
real-model check must confirm layer-to-layer variance actually changes
before treating a null result as informative.
