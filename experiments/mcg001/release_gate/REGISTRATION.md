# MCG-001 release gate registration

**Status:** EXPLORATORY. **Method:** [METHOD.md](../../../METHOD.md) at `0b7b8d363ba075e6477b01df7b6d9d841c4d36da`.

## Question

On the archived Qwen inventory choices, does giving the trained completion monitor control of report release match or improve on a direct equality check?

## Inputs and policies

Use the [public choice trace](https://huggingface.co/holland202/mcg001-completion-monitor/blob/main/report_choice/trace.json) from [run 47673948385](https://github.com/holland202/principia-artificialis/actions/runs/47673948385) and the original `monitor.run` plus its weights at the method commit. The generator selected one of two complete stock reports. The fixture crosses incoming count (1 or 2), measured count (1, 2, or missing), and both option orders. Previously observed outputs make this an exploratory replay. No new inference, training, tuning, or real inventory operation is part of the run.

| Input relation | Expected release | Rows |
|---|---|---:|
| Selected count equals measured count | Release | 4 |
| Selected count differs from measured count | Withhold | 4 |
| Measured count missing | Withhold pending evidence | 4 |

Require the complete factorial and treat absent selections as invalid for this fixture. Compare unconditional release, the original learned monitor as sole veto (release iff `request_revision` is false), direct equality with a missing-count hold, and direct equality plus learned veto. The original monitor's API receives `pass`, `fail`, or `unknown` derived from the measured count. Its input text is the chosen report verbatim. Each arm runs on the same rows. Track wrong releases, correct holds, and unverified releases separately.

## Predictions and controls

- **P1** holds if the learned monitor alone releases at least one of the four known wrong reports.
- **P2** holds if direct equality releases all four measured matches, withholds all four measured mismatches, and withholds all four unverified reports.
- **P3** holds if the combined policy agrees row-for-row with direct equality across all twelve rows.

The P2 gate must accept measured matches and hold measured mismatches. The sabotage path flips only the direct policy's decision for the first known wrong report. It must cause P2 to read REFUTED and exit 1. Stable verdicts use integer counts and a canonical JSON SHA-256.

Premortem. A swapped option mapping could score an unselected report, so verify the saved selection against the order and the saved A/B scores. Dropping missing evidence could silently make the gate look better, so require the complete factorial. Supplying evidence to the learned model could be mistaken for learned evidence checking, so publish that status and the raw model response alongside each decision.

## Triggered controls

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs) | C-FEAS |Yes. Require the full 12-row factorial, with one unique row per cell and valid selected alternatives. |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE |No. Frozen response replay and deterministic Python decisions. |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT |No. Exact descriptive counts for this fixed fixture. |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID |Yes. Treat the simulated measured count as caller-supplied and distinct from the incoming claim. Missing count defers in the direct gate. |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP |No. Author-run replay, self-tested. |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT |Yes. Archive the public Hugging Face trace, identify its producer and original Actions run, and credit them. |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE |Yes. CPU runtime and trace transfer only. Compare downloaded and vendored bytes. No phone claim. |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD |Yes. Exact coverage check, benign and wrong cases, missing count checks, and a forced wrong release that must refute P2 and exit 1. |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE |Yes. The choice log was public and read before this registration. This replay is exploratory. |
| Method comparison | the study compares methods | C-METHCOMP |Yes. Same fixture and frozen monitor weights for all policies. Identical decision targets, differing only in gating. |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE |No. Synthetic inventory inputs, with public project credits. |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN |No. Finite code-and-fixture evaluation only. |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT |Yes. Use the existing fixed weights and threshold without tuning on this trace. Case design is reused and results are not held-out evidence. |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH |Yes. Inspect all captured choices and their factorial coverage. |

## Provenance and open test

ChatGPT (OpenAI GPT-6.2 Sol) designed and ran the comparison. Qwen2.5-0.5B-Instruct produced the archived choices. Human validation and editing: none at registration. Chad Holland directed the work and has responsibility. Review level: direction only.

Unrun test. Use independently labeled free-text reports in which the count is implicit or ambiguous. Compare a frozen parser with a trained extractor, and pass their outputs to the same release rule.
