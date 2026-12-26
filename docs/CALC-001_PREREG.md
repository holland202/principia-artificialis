# CALC-001: does a calculator beside a small model add anything that more tries don't? Registration

**Status:** REGISTERED 2026-12-26. No test question has been answered yet. The scripts already exist: they were written on
practice questions, and their hashes are below. Follows METHOD.md as of `6bd79d4` (SWAY 2, on trial). Not edited afterwards;
deviations are dated and go into the results.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6, chose the design and wrote the scripts and this page) → human
validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level:
direction only.

## Question

A small model answers the same question eight times. **Does a calculator that throws out every try with a wrong sum pick the right
answer more often than a plain vote over the same eight tries? And does the calculator do that, or would throwing out as many tries
at random do it too?**

This is a narrow piece of PA-INTELLIGENCE-001, ChatGPT's proposal (OpenAI; version not stated) to measure how far a model with fixed
weights gets through what is built around it. That proposal has eight arms and no placebo.

## What is already known

Read in part on 2026-12-26. The numbers are the authors' own and were not checked here.

- **Voting has a cost.** With this same model on GSM8K and five tries, the vote turned 3 to 10.5% of right first answers wrong
  ([arXiv 2611.11201](https://arxiv.org/abs/2611.11201), over all its settings).
- **A checker can beat a vote.** A stronger model as checker added 3.5 to 5.9 points to a vote of four. The model checking itself lost
  2.2 to 3.3 points ([arXiv 2611.38395](https://arxiv.org/abs/2611.38395)).
- **A calculator sees little.** In two larger Qwen models, 65 to 76% of the wrong first tries contain no wrong equation
  ([arXiv 2610.30200](https://arxiv.org/abs/2610.30200)).
- **A tool needs a placebo.** With tools that return random results, a study of small coding models could show that the gain comes from
  what the tools say ([arXiv 2610.33958](https://arxiv.org/abs/2610.33958)).

I found no study that sets a calculator against blind rejections on the same tries. One search, so this is no claim that none exists.

## Design

- **Model:** `Qwen/Qwen2.5-0.5B-Instruct`, revision `7ae557604adf67be50417f59c2c2f167def9a775`, Apache-2.0, in bfloat16 on a CPU.
- **Questions:** GSM8K from `openai/grade-school-math`, `test.jsonl` (sha256
  `3730d312f6e3440559ace48831e51066acaca737f6eabec99bccb9e4b3c39d14`), **lines 560 to 1159, 600 questions.** FER-002 to FER-005 used
  lines 0 to 559.
- **Tries:** eight for each question, at most 128 tokens, with the sampling settings the model ships with, but without its repetition
  penalty, which would punish repeating a number. The prompt asks for calculations only and shows two solved training questions.
- **An answer** is the number after "answer is", else the result of the last written sum. A try that runs into the limit has none.
- **The calculator** reads every line of the form "sum = result" and works it out. A try with one wrong sum is rejected. It never sees
  the question, the key or the other tries. A result that is right when rounded as shown counts as right. A try without a readable sum
  is accepted.

| Arm | How it picks one answer from the same eight tries |
|---|---|
| Vote (the simplest rival, M14) | the most frequent answer; a tie goes to the one that came first |
| Calculator | the same vote among the tries that it accepts; among all, if it accepts none |
| Placebo | the same vote among as many tries, but picked blindly. Worked out exactly, over every way to pick them |

All arms use the same tries, so they cost the model exactly the same. **Also shown:** one try alone, and a perfect checker (the share of
questions with a right answer among the eight), which is the most that any checker could reach.

## The decision

Won = questions that only the calculator gets right. Lost = questions that only the vote gets right. Exact and paired, one look:

- **MORE:** won against lost, sign test, p at most 0.025.
- **NOT MORE:** otherwise, if the upper end of the interval for the gain is below 3 points (97.5%, from two exact bounds).
- **UNDECIDED:** neither.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| P1 | The calculator beats the vote: MORE | NOT MORE or UNDECIDED |
| P2 | But by little: a gain above 0 and below 3 points | otherwise |
| P3 | It is the calculator, not the throwing out: the exact chance that blind rejections do as well is at most 0.01 | above 0.01 |
| P4 | Throwing out tries blindly does harm: the placebo is at least 0.5 points below the vote | less |
| P5 | It adds less when there are more tries: the gain over 8 tries is below the gain over 4 (mean over all 70 ways to take 4 of 8) | otherwise |
| P6 | It misses most mistakes: it rejects fewer than 40% of the wrong tries | 40% or more |
| P7 | Doubling the tries is worth more than the calculator: the vote over 8 beats the calculator over 4 | otherwise |

**P1 leans one way by construction.** On practice questions the calculator rejected only 0.7% of the right tries. A checker that never
rejects a right try cannot lose a question to the vote, except through ties. So the size of the gain (P2) and the comparisons with the
placebo and with more tries (P3, P7) say more than P1 does.

**Gates.** If one fails, nothing is judged (INSUFFICIENT_EVIDENCE, exit 2): at least 85% of the tries have an answer; one try is right 15% to
60% of the time; the calculator rejects at most 5% of the right tries; the sampling loop gives the library's own answers in at least 95% of
48 greedy cases (`check_loop.py`).

**Anti-vacuity (M3).** `score.py --sabotage` deals the calculator's verdicts out blindly before scoring. Then P1 or P3 must fail and the exit
code must be 1. `score.py --planted` replaces the calculator by a made-up checker that rejects half of the wrong tries and no right one. Then
the verdict must be MORE: it shows that this set can show a gain.

## Feasibility and noise

From 200 practice questions, GSM8K training lines 3000 to 3199 (`results/calc_001/feasibility.txt`):

```
  one try                            27.3%
  vote                               38.0%
  vote, random rejections (placebo)  36.8%
  vote, calculator                   39.5%
  a perfect checker                  56.0%
calculator against vote: won 3, lost 0; gain +1.5 points, interval -1.9 to +4.8; p 0.1250: UNDECIDED
```

- **Headroom:** 18.0 points between the vote and a perfect checker, so a gain of 3 is possible.
- **Noise:** other draws of the same tries move the gain by 0.9 points (one standard deviation) at 200 questions, about 0.5 at 600. That is
  below the margin of 3.
- **Size:** if the test looks like the practice, 600 questions give MORE with a chance of 0.89. If the calculator changes nothing, they give
  NOT MORE with a chance of 1.00.

## Pre-mortem

- **The calculator misreads sums.** Shown by: 138,556 generated checks with known outcomes (`test_arms.py`), 20 deliberate defects that must all
  be noticed (`mutants.py`), and 20 tries printed with their verdicts and read by eye: the first ten rejected, the first ten accepted.
- **The model's answers are misread.** Shown by the same twenty.
- **The model knows the test questions from its training.** Possible, and not measured. It lifts all arms, because they share the tries.

## Limits

One small model, one kind of question, one prompt, eight tries. A larger model makes fewer wrong sums, so a calculator would have less to
catch. x86_64 Linux only; the S25 is NOT VALIDATED. SELF-TESTED: Claude wrote the calculator, the tests and the predictions.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs); or a prediction needs a score to move by a set amount | C-FEAS | yes: above, with the headroom |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | yes: eight tries for each question; their spread is above |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | yes: fixed size, one look, exact paired test. Seven predictions, no correction; each is reported on its own |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | no |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: model and data by revision and sha256; papers named with what was read; ChatGPT's proposal is paraphrased |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: the claim is about the selection rules. No device was used |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: missing or malformed data is exit 2; mutants, `--sabotage`, `--planted` |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes: the prompt, the engine, the limit and the calculator's reading rules were chosen on training lines 2000 to 2015 and 3000 to 3199, and the predictions come from there (FORKS.md F-010). Nothing was run on a test question |
| Method comparison | the study compares methods | C-METHCOMP | no: ways to pick an answer, not methods of research |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no: invented word problems |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | yes: a paired comparison within each question. The arms differ only in the rule, so a difference is caused by the rule, for this model and this kind of question |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | yes: everything was chosen on training lines; test lines 560 to 1159 only judge |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: the model writes the tries; twenty are read as above |

## Pinned before the run

```
f5f4f22b8584c79b9b5439585b2e99fa2a0f54533099f4a34d90ca2e2ee7ab0e  experiments/calc_001/generate.py
2479c3de5984f71831cd379fca68425b0e863f2270f12b9db4595b8c80f94119  experiments/calc_001/arms.py
5fece22d6cd6bd915d5a41cf81619b207657236a83b382b76140a02d82f4fcca  experiments/calc_001/score.py
```

After the run only one line of `score.py` changes: `RECORDED`, which pins the outcome.

## Next, unrun (M15)

A checker that looks at the plan and not at the sums, for example one that asks whether every number in the question was used, against the
same vote and the same placebo.
