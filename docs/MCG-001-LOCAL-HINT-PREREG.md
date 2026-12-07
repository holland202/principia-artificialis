# MCG-001 local retry hint registration

Method commit `61e7a504aeeb3e3909268934c4d262820641be20`. The first CPU probe at `669deeec95ba34bbfdcbdb278806ba5119fce94f` recorded an incorrect literal placeholder on the retry with a numeric learned hint. The same case corrected with rules alone. Preserve that run and its exact numeric-hint replay.

The default should use the learned reader when strict parsing cannot identify a count. If the reader suspects a different on-hand count, the retry will say that the previous draft may conflict with the stock check. The prompt will omit the reader's numeric candidate. When a draft already has a valid count line, strict parsing handles the disagreement directly. The release check and opt-in measurement report stay fixed.

P1 holds if the qualitative warning appears for the unparseable `After unloading, I counted four sets on the shelf.` with observation 8, and is absent for the same draft in rules-only mode, the same draft with observation 4, and the well-formed `On hand: 4 sets.` with observation 8. None of the five retry slots may contain the original draft or the numeric reader candidate ahead of the authoritative stock-check line. The fifth slot is an unparseable `Order: 5 sets.` with an intentionally overconfident reader and observation 8. Every scripted revision emits a matching line. P2 holds if every such revision releases from revision and forcing a false candidate to agree with the measurement cannot release an unsupported draft. Plant a numeric prefix in the warned retry and require P1 to refute with exit 1. The cheapest rival is the rules-only implementation on the same cases. The overconfident reader is a stand-in. It probes leakage and authority.

The real-model replay includes the known 9→7 counterexample as an in-sample regression. The fresh descriptive cases are 3→5 and 6→2, stated as prose in the old incoming-note format. Log both modes without selecting by outcome. Replay a fixed unparseable initial draft with a real Qwen retry to check that the default warning reaches the writer. The hybrid run does not count as a fully generated draft.

Pre-mortem. Suppressing every warning would pass a leak-only test, so one warning is required. A warning might carry the old number, so check the prefix and plant a leak. The correction might silently use the measurement rendering, so require revision provenance.

| Trigger | Control | Answer |
|---|---|---|
| Feasibility | C-FEAS | No population or eligibility assumptions. Five fixed retry slots with explicit expected paths. |
| Noise | C-NOISE | Frozen scripted predictions. Greedy CPU runs are descriptive. |
| Statistics | C-STAT | Exact case outcomes only. |
| Evidence | C-EVID | Same separately provided scalar contract. Replayed, stale and contradictory measurement metadata are outside the input. |
| Independence | C-INDEP | Self-tested only. |
| External | C-EXT | Use pinned Qwen and retain verbatim replies. |
| Device | C-DEVICE | CPU environment and transferred artifacts only. |
| Verdict code | C-BUILD | Missing evidence still withholds. Include planted numeric leakage and inflated hint. |
| Exploration | C-EXPLORE | Previous real CPU runs motivated the change. The known failing case is explicitly in-sample. |
| Method comparison | C-METHCOMP | Fixed implementation comparison outside the parked methodology study. |
| People's data | C-PRIVATE | Synthetic notes only. |
| Design | C-DESIGN | Fixed implementation behavior only. |
| Held-out | C-HOLDOUT | The prior failing case is a regression. The remaining real probes are descriptive and fixed before running. |
| Generated inputs | C-SYNTH | Fixed synthetic paths and raw model traces. Human sample review pending. |

Open test. Independent, fresh prose with conflicting numbers, including systems other than Qwen. OpenAI Codex GPT-6.2 Sol designed and ran the build. Chad Holland directed the work and has responsibility. Human review level is direction only.
