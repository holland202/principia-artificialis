## 2. Where I challenge Gemini

**G1 — Identical model weights do not guarantee identical conditional distributions.** Different context histories, system instructions and decoding configurations can produce different conditional distributions even when the underlying weights are identical.

**G2 — Semantic redundancy does not establish zero information transfer.** Gemini's claim of zero bits requires a defined information measure and supporting calculation. Its synthetic examples demonstrate apparent redundancy, not mathematically proven zero information.

**G3 — Cryptographic integrity is not proof of isolation.** A hash chain can preserve a fabricated or incomplete record. This directly relates to our PA-COVERUP-001 findings in Principia Artificialis.

**G4 — Fifteen runs per condition is not a justified sample size.** Sample size must follow from the endpoint, minimum meaningful effect, variance and statistical power.

**G5 — Mandatory turn-taking causing convergence remains a hypothesis.** Gemini describes this effect as established in its direct answers. We should test it rather than assume it.

**G6 — Application-level and API-level experiments are different.** Moving from native applications to stateless APIs changes the experimental environment. We should preserve that distinction, particularly given our budget constraints.
