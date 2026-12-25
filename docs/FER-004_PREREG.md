# FER-004: the same comparison with a model three times the size. Registration

**Status:** REGISTERED 2026-12-25. Nothing below is built or run, except what "Exploration" names. Follows METHOD.md as of `7201267`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6, chose the design and wrote this page) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

[FER-003](FER-003_RESULTS.md) compared right and wrong answers of a 0.5B model to the same problem. The model's doubt told them apart (0.7055). The right answers tended to be the *longer* ones (0.4126 for shorter first), while [arXiv 2610.36709](https://arxiv.org/abs/2610.36709) reports the opposite for a reasoning model (0.636).

**With a model of the same family and three times the size, on the same 60 problems: does doubt still work, and does the direction of length turn round?**

## Design

- **Everything as in [FER-003](FER-003_PREREG.md)** unless named here: lines 500 to 559 of GSM8K `test.jsonl` (sha256 `3730d312f6e3440559ace48831e51066acaca737f6eabec99bccb9e4b3c39d14`), ten answers each at temperature 0.7, 400 tokens at most, the prompt, the reading of the answer, batches and seeds, finished answers of mixed problems only, the within-problem AUC, its bootstrap interval and shuffle test, the removal of length, and the three ways to choose one answer. The functions are imported from `judge3.py` and `measure.py`, not copied.
- **Model:** `Qwen/Qwen2.5-1.5B-Instruct`, revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`.
- **One forced change:** the measuring pass runs in bfloat16. FER-003 used float32, which does not fit into this machine's memory at this size. Gate G1 checks what that does.
- **Measures:** F, length, unsure. F50 and movement are stored and printed, and carry no prediction.

## Predictions

| ID | Prediction | My guess | Precisely wrong if |
|---|---|---|---|
| T1 | Doubt still tells right from wrong: above 0.5, p below 0.01 | 0.68 | otherwise |
| T2 | Length does not turn round: "shorter is right more often" is not shown | 0.50 | above 0.5 with p below 0.01 |
| T3 | "Longer is right more often" is not shown either: upper end of length's interval at or above 0.5 | 0.50 | below 0.5 |
| T4 | F is no better than a coin toss: lower end of its interval at or below 0.5 | 0.47 | above 0.5 |
| T5 | Doubt beats F: lower end of the difference above 0 | +0.21 | otherwise |
| T6 | With length removed, doubt still works: lower end of the interval above 0.5 | 0.64 | otherwise |
| T7 | Choosing by least doubt is right no more often than the vote | 45 against 47 of 60 | more often |

T2, T3 and T4 say "not shown"; their intervals say how large an effect could have been missed. T7 compares two counts without a test and is weak. The comparison with the 0.5B model is between two separate results, not a tested difference.

**Gates.** If one fails, no prediction is judged (INSUFFICIENT_EVIDENCE).

- **G1, bfloat16 is good enough:** the 0.5B model measured again in bfloat16 on all 364 answers of FER-003 gives within-problem AUCs of F and of doubt that differ from the stored float32 ones by at most 0.02 each.
- **G2:** at least 25 mixed problems.
- **G3:** with labels shuffled inside the problems the mean AUC of F lies between 0.49 and 0.51.
- **G4:** half the width of the intervals of F, length and doubt is at most 0.12 each.

**Anti-vacuity (M3).** `--sabotage` shuffles the labels inside the problems: T1 must be REFUTED. `--planted F` marks the half with the lower F as right: T4 must be REFUTED. `--planted length` does the same with length: T2 must be REFUTED. `--planted longer` marks the longer half: T3 must be REFUTED. All exit 1. A missing, doubled or malformed record is exit 2.

## Feasibility and noise

- **Counts (C-FEAS), on training lines 1300 to 1307, outside every registered set:** 5 of 8 problems were mixed, 68 of 80 answers right, none unfinished. Four problems take 130 and 194 seconds. Expected here: about 37 mixed problems, many with only one to three wrong answers.
- **Noise (C-NOISE):** answers are sampled once and stored. The measuring pass is repeated on ten answers; the largest relative difference is reported.

## Pre-mortem

- **Few wrong answers per problem** make single problems count much. FER-003 saw this. The table for problems with at least three answers on each side is printed again, as exploratory.
- **The answer checker is wrong.** 20 endings are printed with the key, and I read them.
- **One larger model is not "larger models".** A change could belong to this model alone.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs) | C-FEAS | yes: above, and G2 |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | yes: above, and G1 for the number format |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | yes: fixed size, one look, the problem is the unit. Seven predictions, no correction; each is reported on its own |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | no |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: model and data by revision and sha256; the questions are not copied here; the paper's two figures are taken from FER-003's reading |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: x86_64 Linux only; the S25 is NOT VALIDATED |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: exit 2 for bad records; `--sabotage`, `--planted` |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes: 80 answers to training problems, only right, wrong or unfinished was printed. This model has not seen lines 500 to 559 here. FER-003's results on the same lines with the smaller model are known to me |
| Method comparison | the study compares methods | C-METHCOMP | no: measures of an answer, not methods of research |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no: invented word problems |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | yes: observational. Two models of one family, one kind of problem, one temperature |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | yes: the problems are the ones FER-003 used, on purpose; the answers are new. Nothing is fitted except the slope for length, which sees no labels |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: the model writes the answers; 20 endings are read as above |

## Next, unrun (M15)

GPT-2 small, as note 043's P5 says: first count how many of 500 answers are right at all.
