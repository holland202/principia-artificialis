# MCG-001 local inner voice registration

Method commit `61e7a504aeeb3e3909268934c4d262820641be20`. Can the local stock workflow return a count on a valid first draft or bounded correction and otherwise withhold, with the learned reader used only for optional revision feedback? The previous Qwen probe copied conflicting prose in its retry. This build gives the retry a separate prompt, asks for one count line and excludes the original prose from that prompt.

An operator provides an optional incoming stock note and a separately observed integer for a single inventory item. Supported integers are 0–99. One larger-model draft and at most one revision are allowed. Each must be a single count line matching the observation. The original trained reader suggests a count on failed drafts. Rules-only mode must work with neither loaded weights nor reader inference. An explicitly selected measurement report may render the observed count after a failed generation, with distinct provenance. Missing or invalid observations withhold before either model is called. No inventory is updated. No result supplies physical-count provenance beyond the caller's attestation.

## Predictions and controls

| Case | Observation | Scripted draft then retry | Strict result |
|---|---|---|---|
| match | 2 | On hand: 2 sets. | Release 2 from draft, one call |
| retry | 8 | After unloading, I counted four sets on the shelf. / On hand: 8 sets. | Release 8 from revision, two calls |
| resist | 1 | On hand: 2 sets. / On hand: 2 sets. | Withhold after two calls |
| ambiguous | 2 | On hand: 2 sets. Order: 9 sets. / On hand: 2.2 sets. | Withhold after two calls |
| missing | null | none | Withhold, zero calls |
| boolean | true | none | Withhold, zero calls |
| offline | 0 | generator raises OSError | Withhold, one call |

P1 holds if all fourteen strict path decisions, release payloads and call counts match the table across learned and rules-only modes, and only the learned mode emits a revision hint for the retry case. P2 holds if the explicitly enabled measurement report releases the right count with measurement provenance for resist and offline, and withholds for missing. P3 holds if the frozen retry prompt omits the incoming prose and original draft, includes the independently supplied count, and labels the learned candidate unverified. The simplest rival is the same workflow with rules-only mode. A planted release on the strict resist path must refute P1 and exit 1. The benign match and retry paths prevent an always-withhold pass. A real pinned Qwen CPU run exercises the same public workflow. It is descriptive and preserves failures, exact prompts, replies and release source. The real run has no sampling and no performance threshold.

Pre-mortem. A fallback could be mistaken for a corrected model answer, so score release provenance explicitly. A hostile or misleading incoming note could carry into the retry, so check that its raw text is absent. A rules-only setting could leave model loading in place, so call it with no reader and check its CLI construction separately.

| Trigger | Control | Answer |
|---|---|---|
| Feasibility | C-FEAS | No empirical eligibility assumptions. Seven fixed literal scenarios, with three explicit fallback checks. |
| Noise | C-NOISE | Scored paths use fixed replies and deterministic rules. The separate unscored CPU smoke is descriptive. |
| Statistics | C-STAT | Fixed enumerated cases only. |
| Evidence | C-EVID | Match, mismatch and missing checks on a caller-supplied scalar. Staleness, replay, multiple sources and the measuring process are outside the scalar contract. Ambiguous draft text is tested. |
| Independence | C-INDEP | Self-tested, with no independent labels or assessment. |
| External | C-EXT | The smoke uses the public Qwen model and revision already pinned by the repository. Preserve exact outputs and revision. |
| Device | C-DEVICE | Verify transferred file identities and identify CPU environment. No mobile hardware claim. |
| Verdict code | C-BUILD | Withhold for missing evidence, malformed or conflicting claims, generator failure and planted unsafe release. |
| Exploration | C-EXPLORE | Prior Qwen trace motivated the design. Do not reuse it as a new test outcome. |
| Method comparison | C-METHCOMP | A fixed implementation comparison, outside the parked methodology study. |
| People's data | C-PRIVATE | Synthetic fixtures and public artifacts only. |
| Design | C-DESIGN | Finite, deterministic engineering conformance only. |
| Held-out | C-HOLDOUT | No model is trained or threshold fitted on this matrix. Legacy-inspired examples are engineering checks. |
| Generated inputs | C-SYNTH | Seven named synthetic scenarios span correct, retriable, ambiguous, missing, invalid and unavailable paths. Human sample review remains pending. |

Open test. Run an independently authored, fresh batch that activates learned hints and compare it with rules-only across the same cases. Build and tests by OpenAI Codex (GPT-6.2 Sol), direction and responsibility by Chad Holland. Review level is direction only.
