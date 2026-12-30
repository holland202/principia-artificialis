# Research Note #003: Can Fisher Information Predict Confidence Better Than Logits?

**Status:** Speculative | **Labeled:** 2026-07-26 (auto-classified: no registered predictions, no reference script)

## Hypothesis

Fisher Information provides a more geometrically grounded measure of model confidence than raw logit entropy.

## Question

Is the trace of the Fisher Information matrix at a given token predictive of calibration quality?

## Known Mathematics

Fisher Information $I(\theta) = \mathbb{E}[-\nabla^2 \log p(x|\theta)]$

## Experiment

- Compute local Fisher Information approximations during generation.
- Correlate with human-rated confidence or calibration benchmarks (e.g., TruthfulQA).

## Open Questions

- Efficient approximation methods for large models?
- Relation to Hessian of the loss?

> **Addition, 2026-12-30 ([OPEN-ANSWERS-004](../docs/OPEN-ANSWERS-004_RESULTS.md), exploratory).** **Second open question:** the Fisher information and the Hessian of the loss are the same matrix when the parameters enter a softmax linearly, whatever the labels are (difference 0.0000). With one hidden layer they differ (0.8360 for random labels) and agree only on average over the labels that the model itself would draw. This is known, see [Martens](https://arxiv.org/abs/1412.1193). The first question was not touched. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*
