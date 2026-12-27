# FER-003: right against wrong answers to the same problem. Registration

**Status:** REGISTERED 2026-12-25. Nothing below is built or run, except what "Exploration" names. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6, chose the design and wrote this page) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

In [FER-002](FER-002_RESULTS.md) every problem was answered once. So "right" was partly "easy": a short, confident answer may only show that the problem was simple.

**When a small model answers the same problem ten times, which number tells its right answers from its wrong ones: note 043's F, the length, or the model's doubt?**

## What is already known

- [arXiv 2610.36709](https://arxiv.org/abs/2610.36709) has done this comparison for length and confidence: DeepSeek-R1-Distill-Qwen-1.5B, 16 answers to each of 300 GSM8K problems, compared within the problem. Shortest first: AUROC 0.636. Mean confidence: 0.595, and at chance once length is removed. Read in full on 2026-12-25 as extracted text; its numbers are not checked here.
- **So only two things here may be new:** F in that comparison, and an ordinary instruct model with short answers instead of a reasoning model with long ones. My way of removing length is theirs.
- From FER-002, exploratory: at equal length, right answers had the *higher* F50 (AUC 0.2765). That was found after the result. Here it is a prediction, on other problems (S7).

## Design

- **Model, prompt, reading of the answer, limit of 400 tokens:** as in [FER-002](FER-002_PREREG.md). Model revision `7ae557604adf67be50417f59c2c2f167def9a775`.
- **Problems:** GSM8K `test.jsonl` (sha256 `3730d312f6e3440559ace48831e51066acaca737f6eabec99bccb9e4b3c39d14`), lines 500 to 559. FER-002 used 0 to 499. Ten answers each, sampled at temperature 0.7, no top-k, no top-p, no repetition penalty. Four problems at a time; the random seed is the first line of the four.
- **Compared:** finished answers only. A problem is **mixed** if it has at least one right and one wrong finished answer. Only mixed problems can say anything here, and only their finished answers are measured.
- **Measures:** F, F50, movement, length, unsure, exactly as in FER-002, by its own `measure.py`, unchanged, at temperature 1. Lower should mean right.
- **Within-problem AUC:** for each mixed problem the share of (right, wrong) pairs in which the right answer is lower, ties one half; then the plain mean over problems. Intervals: 10,000 bootstrap draws over problems, 2.5 to 97.5 %. p: 10,000 shuffles of the labels inside each problem, one-sided.
- **Length removed:** inside each problem subtract the mean from the measure and from log length, fit one slope over all problems, take the AUC of what is left.
- **Pooled AUC:** the same answers, all pairs, across problems.
- **Choosing one answer:** over all 60 problems. *Least doubt:* the finished answer with the lowest unsure. *Vote:* the most frequent final number among the finished answers, ties to the one that came first. *Random:* the mean share of right ones among the finished. No finished answer counts as wrong. In a problem that is not mixed, every choice gives the same result, so nothing has to be measured there.

## Predictions

| ID | Prediction | My guess | Precisely wrong if |
|---|---|---|---|
| S1 | F is no better than a coin toss within a problem: lower end of its interval at or below 0.5 | 0.52 | above 0.5 |
| S2 | The model's doubt is better than a coin toss: above 0.5, p below 0.01 | 0.64 | otherwise |
| S3 | But part of its strength was easy against hard: its within-problem AUC is at least 0.03 below its pooled AUC | 0.64 against 0.71 | less |
| S4 | Shorter is right more often, also within a problem: above 0.5, p below 0.01 | 0.59 | otherwise |
| S5 | Doubt beats F: difference above 0, lower end of the interval above 0 | +0.12 | otherwise |
| S6 | F adds nothing to length: AUC(F) − AUC(length) below +0.03, lower end at or below 0 | −0.06 | either fails |
| S7 | With length removed, right answers have the higher F50: AUC below 0.5, upper end of the interval below 0.5 | 0.38 | otherwise |
| S8 | With length removed, doubt still works here, unlike in the paper: lower end of the interval above 0.5 | 0.65 | otherwise |
| S9 | Choosing by least doubt is right more often than a random answer, and not more often than the vote | 0.50, 0.43, 0.55 | either fails |

S1 and S6 say "no gain"; the interval says how large a gain could have been missed. S9 compares counts of 60 problems without a test and is weak.

**Claude Duet** was asked on its desk (item D24) for its own guess on length, doubt and F, before this run was planned. It had not answered at registration time. If it answers without having opened the results, its numbers are set beside mine.

**Gates.** If one fails, no prediction is judged (INSUFFICIENT_EVIDENCE).

- **G1:** `measure.py --gate` passes on this machine (F equals the note's own function within 1e-9).
- **G2:** at least 30 mixed problems.
- **G3:** with labels shuffled inside the problems the mean AUC of F lies between 0.49 and 0.51.
- **G4, could a working formula have been seen?** Half the width of F's interval is at most 0.10.

**Anti-vacuity (M3).** `--planted` marks, inside each mixed problem, the half with the lower F as right: S1 must be REFUTED. `--sabotage` shuffles the labels inside the problems once: S2 must be REFUTED. Both exit 1. A missing, doubled or malformed record is exit 2.

## Feasibility and noise

- **Counts (C-FEAS), on training lines 1300 to 1307, outside every registered set:** 6 of 8 problems were mixed, 4 of 80 answers unfinished. Expected here: about 42 mixed problems. Four problems take 101 and 147 seconds.
- **Noise (C-NOISE):** answers are sampled once and stored. The measuring pass gave the values that FER-002 had stored, bit for bit, on its first eight training answers (largest relative difference 0.0).

## Pre-mortem

- **The answer checker is wrong.** In a mixed problem a misread answer weighs more. Shown by: for the first ten mixed problems, one right and one wrong ending are printed with the key, and I read them.
- **A right number by a wrong path** counts as right. Not checked.
- **"Within the problem" is not "why".** A lower doubt can go with a right answer without causing it.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs) | C-FEAS | yes: above, and G2 |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | yes: above. Sampling itself is the subject; other seeds are not tried |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | yes: fixed size, one look, the problem is the unit. Nine predictions, no correction; each is reported on its own |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | no |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: model and data by revision and sha256; the questions are not copied here; the paper is named with what was read |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: x86_64 Linux only; the S25 is NOT VALIDATED |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: exit 2 for bad records; `--sabotage`, `--planted` |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes: S7 comes out of FER-002's exploratory part. 80 answers to training problems were made to measure speed, and only right, wrong or unfinished was printed. Nothing was run on lines 500 to 559 |
| Method comparison | the study compares methods | C-METHCOMP | no: measures of an answer, not methods of research |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no: invented word problems |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | yes: observational. One model, one kind of problem, one temperature |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | yes: S7 was found on lines 0 to 499 and is judged on 500 to 559. Nothing is fitted except the slope for length, which sees no labels |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: the model writes the answers; 20 endings are read as above |

## Next, unrun (M15)

A larger model on the same 60 problems. And GPT-2 small, as note 043's P5 says: first count how many answers are right at all.
