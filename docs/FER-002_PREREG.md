# FER-002: note 043's formula on a real language model. Registration

**Status:** REGISTERED 2026-12-25. Nothing below is built or run, except what "Exploration" names. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6, chose the design and wrote this page) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

[Note 043](../research_notes/note043_free_energy_of_reasoning.md) says that a number F, computed from the word distributions along a chain of thought, is lower when the answer is right. Its P5: 500 GSM8K answers of GPT-2 small, AUC above 0.80. That was never run. [FER-001](FER-001_RESULTS.md) showed that the note's made-up test does not support it, and left this as its next step.

**Does F tell right from wrong answers of a real model, and does it do so better than three cheap numbers: how long the answer is, how much the distributions move, how unsure the model was of its own words?**

## What is already known

- F is a sum over steps. So it grows with the length of the answer, whatever happens in it.
- Shorter answers are more often right. [arXiv 2610.36709](https://arxiv.org/abs/2610.36709) (1.5B reasoning model, GSM8K, 16 answers per problem) reports AUROC 0.636 for length alone, and a well-known confidence score falls to chance once length is removed. [arXiv 2612.40886](https://arxiv.org/abs/2612.40886) reports that geometric features of the sentences keep a signal beyond length. Neither tests F. Both were read in part, on 2026-12-25; their numbers are theirs, not checked here.
- F depends on the token numbers (`wasserstein_1` sums over them). A vocabulary's numbering means nothing.

## Design

- **Model:** `Qwen/Qwen2.5-0.5B-Instruct`, revision `7ae557604adf67be50417f59c2c2f167def9a775`, Apache-2.0. **Not GPT-2 small,** which P5 names: I expect it to solve almost no GSM8K problem, and an AUC needs right answers. So this tests the claim of note 043, not P5 to the letter.
- **Problems:** GSM8K from `openai/grade-school-math`. Judged on `test.jsonl` (sha256 `3730d312f6e3440559ace48831e51066acaca737f6eabec99bccb9e4b3c39d14`), lines 0 to 499. Weights are fitted on `train.jsonl` (sha256 `17f347dc51477c50d4efb83959dbb7c56297aba886e5544ee2aaed3024813465`), lines 1000 to 1199, and only there.
- **Answer:** chat template, the question, then "Think step by step. End with one line: The answer is \<number\>." Greedy, at most 400 tokens. Right = the last number in the text, without commas, equals the key.
- **Primary set:** answers that the model finished. One that ran into the limit has no answer, is wrong by definition and is longest by definition; counting it would hand length and F a free win. All 500 are reported beside it, without predictions.
- **Path:** one more pass over the finished text, one answer at a time, in float32. Path = the distribution before each written token, over all 151,936 token numbers, without the end mark.
- **F** = `free_energy` with the note's weights (0.1, 1, 1, 0.5). The covariance matrix of 151,936 words does not fit into memory. Its non-zero eigenvalues are those of the small steps-by-steps matrix, so I compute them there (gate G1).

| Measure | What it is |
|---|---|
| F | the note's formula, all token numbers |
| F50 | the same on 50 entries: the 49 words with the highest mean probability on that path, highest first, and the rest as one. 50 words as in the note |
| movement | FER-001's rival: sum of all changes, `Σ|p(t+1) − p(t)|` |
| length | number of tokens |
| unsure | mean of −log p of the written tokens |

For each, lower should mean right. AUC = share of (right, wrong) pairs in which the right answer has the lower value, ties one half.

**Also:** AUC within length groups (five equal groups by length, only pairs from the same group). F with the token numbers shuffled, three fixed shuffles. **Fitted F:** logistic regression on the note's four parts (standardised, ridge 1.0), learned on the 200 training problems. **Fitted rival:** the same on length and unsure.

## Predictions

Primary set. Intervals: 10,000 bootstrap draws over problems, 2.5 to 97.5 %, seed fixed. p-values: 10,000 label shuffles, one-sided.

| ID | Prediction | Precisely wrong if |
|---|---|---|
| R1 | F misses the note's bar: AUC of F below 0.80 | 0.80 or more |
| R2 | F is better than a coin toss: AUC above 0.5, p below 0.01 | otherwise |
| R3 | F adds nothing to length: AUC(F) − AUC(length) below +0.03, and the interval's lower end at or below 0 | either fails |
| R4 | Among answers of similar length little is left of F: AUC within length groups below 0.60 | 0.60 or more |
| R5 | The model's own doubt is better: AUC(unsure) − AUC(F) at least +0.03 | less |
| R6 | At full vocabulary F is almost only the token numbering: rank correlation of F with its curvature part at least 0.99 | less |
| R7 | And yet the numbering hardly matters for the AUC: with each of three shuffles it moves by less than 0.03 | 0.03 or more in one |
| R8 | Fitted weights do not rescue it: AUC(fitted F) − AUC(fitted rival) below +0.03, and the interval's lower end at or below 0 | either fails |
| R9 | Note 043's P4 fails: at least one of the four fitted weights has the wrong sign | all four as the note says |

R9 is weak: the parts move together, so a sign can turn by chance. R3, R4 and R8 are predictions of "no gain"; the interval says how large a gain could have been missed.

**Gates.** If one fails, no prediction about F is judged (INSUFFICIENT_EVIDENCE).

- **G1:** my fast F equals the note's own function within 1e-9, on the note's two paths and on 20 random paths with 300 words.
- **G2, can this set show a win at all?** At least one of the three rivals has AUC above 0.5 with p below 0.01.
- **G3:** with shuffled labels the mean AUC of F lies between 0.49 and 0.51.
- **G4:** at least 100 right and 100 wrong answers in the primary set.

**Anti-vacuity (M3).** `--sabotage` shuffles the labels once. Then G2 must fail and the exit code must be 1. `--planted` marks the half of the answers with the lower F as right; then R1 must be REFUTED, which shows that a formula that works would be seen.

## Feasibility and noise

- **Counts (C-FEAS), on training problems 0 to 31, outside every registered set:** all paths can be made on this machine. 16 of 32 right by my own reading of the ends, 4 not finished within 400 tokens. Expected primary set: about 430, with 200 or more on each side. With 200 and 230 the standard error of an AUC near 0.6 is about 0.027.
- **Noise (C-NOISE):** the texts are written once and stored. The measuring pass runs three times on the first 10 answers; the largest relative difference of F is printed.

## Pre-mortem

- **The answer checker is wrong.** Shown by: 20 answers, the first 10 marked right and the first 10 marked wrong, are printed with the key, and I read them.
- **F is only length.** That is R3 and R4.
- **0.5B is too small a model.** Then the result holds for that model only. It says so.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs) | C-FEAS | yes: above, and G4 |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | yes: above |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | yes: fixed size, one look, shuffles and bootstrap. Nine predictions, no correction; each is reported on its own |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | no |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: model and data by revision and sha256; the questions are not copied here; the two papers are named with what was read |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: x86_64 Linux only; the S25 is NOT VALIDATED |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: missing or malformed records are an exit 2, never a pass; `--sabotage` and `--planted` |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes: 32 training answers were generated to measure speed, and their ends were read. F was not computed on anything |
| Method comparison | the study compares methods | C-METHCOMP | no: measures of an answer, not methods of research |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no: invented word problems |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | yes: observational and associational. One model, one kind of problem. It cannot say why an answer is wrong, nor anything about larger models |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | yes: weights come from training lines 1000 to 1199, the judging uses test lines 0 to 499. The answer key is GSM8K's, written by others |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: the model writes the answers; 20 are read as above |

## Next, unrun (M15)

A larger model, and several answers to the same problem, so that hard and easy problems are not mixed.
