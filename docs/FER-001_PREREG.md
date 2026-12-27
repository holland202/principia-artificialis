# FER-001: does note 043's formula recognise wrong reasoning, or one kind of path? Registration

**Status:** REGISTERED 2026-12-24 (New York time). Nothing is built or run. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6, chose the design and wrote this page; Claude Duet's reading of note 043 on 2026-12-24 led to it) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

[Note 043](../research_notes/note043_free_energy_of_reasoning.md) says that a number F, computed from a path of word distributions, is lower for correct reasoning. Its own test compared one fixed path with another, 200 times each, so its AUC could only be 0 or 1; the note says so since note 062.
[Note 044](../research_notes/note044_circularity_test.md) then asked, as open door C4: **how much of F's edge is left when the mistakes are of another kind?** That has never been run.

## What the code can express

`free_energy` in `scripts/note043_reference.py` gets the path and nothing else. Two consequences can be read off before anything runs:

- **It is not told which word is the answer.** If a right and a wrong path have the same form and only the word at the end differs, and the words are drawn at random, F cannot tell them apart on average. For benchmark B below that makes the result a check of the harness, not a finding.
- **It depends on how the words are numbered.** `wasserstein_1` sums over the word numbers, so moving from word 0 to word 5 is "nearer" than to word 40. Vocabulary numbers mean nothing.

## Benchmarks

15 steps, 50 words, as in the note. The start holds 0.9 on one word. Every step is multiplied by exp(0.1 z), z standard normal, and normalised again, so no two paths are equal. 400 right and 400 wrong paths, seeds 0 to 9 (`default_rng([43, 44, benchmark, seed])`).

| | Right path | Wrong path |
|---|---|---|
| **N** the note's own | smooth from word 0 to word 5, final weight 0.8 ± 0.05 | the same until step 7, then turns to word 10, 0.9 ± 0.05 |
| **A** the note's mistake, fair | smooth from a random word to a random answer, final weight 0.7 to 0.9 | the same, then turns to another random word, same range of weights |
| **B** confidently wrong | as A | smooth to a random word that is not the answer |
| **C** never settles | as A | smooth towards the answer, but its final weight is only 0.2 to 0.4 |
| **D** wanders | as A | every third step it heads for a new random word |
| **E** corrects itself | turns away from a wrong word at step 7 and ends at the answer | smooth to a wrong word |

AUC = share of pairs in which the right path has the lower F, ties count one half. 0.5 is a coin toss; below 0.5, F prefers the wrong paths. **Edge kept** = (AUC − 0.5) / (AUC on A − 0.5), with note 044's bars: at least 80 % is not circular, below 40 % is circular.

**The simplest rival (M14):** `movement`, the summed change `Σ|p(t+1) − p(t)|`. It has no thermodynamics, no topology, no weights, and does not depend on the word numbers.

**Renaming test, no noise:** the note's two fixed paths, with the 50 words renumbered at random, the same way for both, 2,000 times.

**Stand-ins (M4):** all paths are made up. "Right" and "wrong" are labels of ours. No language model is involved.

## Predictions

Medians over the ten seeds unless "in all ten" is said.

| ID | Prediction | Precisely wrong if |
|---|---|---|
| F1 | On N, F separates: AUC at least 0.95 | lower |
| F2 | Part of that is the word numbers: AUC on A is at least 0.05 lower than on N | less |
| F3 | On C, F prefers the wrong paths: AUC below 0.5 in all ten | 0.5 or more in one |
| F4 | On D, F works: AUC at least 0.90 | lower |
| F5 | On E, F prefers the wrong paths: AUC below 0.5 in all ten | 0.5 or more in one |
| F6 | The rival does as well as F on its home ground: AUC of `movement` on A is at least that of F minus 0.03 | lower |
| F7 | Renaming alone flips the note's own comparison (right path has the higher F) in at least 5 % of the 2,000 | fewer |
| F8 | By note 044's bars F is circular on at least two of B, C and E (edge kept below 40 %) | fewer |
| F9 | Note 043's P3 fails here: random paths (weight 0.8 on a new random word at each step) are told apart from the wrong paths of A, AUC outside 0.05 to 0.95 | inside |

F5 follows from A and the first consequence above: E is A with the labels exchanged, up to the random draw. F8 needs only C besides B and E. So F3, F4, F6, F7 and F9 are the ones that can surprise.

**Gates, not predictions.** G1: with no noise and the note's words and weights, the harness's paths are the note's, element by element, and F prints −1.0232 and −0.6320. G2: AUC on B within 0.05 of 0.5 in the median.

**Anti-vacuity (M3).** `--sabotage` replaces F by a number drawn at random. Then F1, F4 and G1 must fail and the exit code must be 1. The path by which each prediction can fail is the number itself.

## Pre-mortem

- **The noise decides everything.** F contains the variance of eigenvalue gaps, which is 0 for the note's noiseless right path and can jump with any noise. Shown by: the four terms of F are printed separately for each benchmark. The same run with noise 0.03 and 0.3 is reported without predictions.
- **My paths are not the note's.** Shown by G1.
- **A coding slip gives the labels away,** for example if right and wrong share random draws. Shown by B, which must be a coin toss.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs) | C-FEAS | no: every count is set by the design |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | no: seeded, one process |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | yes: ten seeds per benchmark; a prediction about a direction needs all ten (exact sign test, two-sided p = 0.00195) |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | no |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | no: only files of this repository |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: x86_64 Linux only; the S25 is NOT VALIDATED |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: `--sabotage` replaces F by a function that sees nothing; an exception is an exit 2, never a pass |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes: nothing was run on these benchmarks. Known beforehand: the two values -1.0232 and -0.6320, and the code |
| Method comparison | the study compares methods | C-METHCOMP | no: this studies one functional, not methods of research |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | yes: simulation. It can show that F fails on a kind of mistake. It cannot show how real models fail |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | no: nothing is fitted; the weights are the note's |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: distinct values are counted and one sample per benchmark is printed; no person has looked at them |

## What it cannot show

Nothing about language models. Whether real wrong answers bend, dither or go straight is a question for real outputs (note 043's P1 and P5, NOT RUN).

## Next, unrun (M15)

The same table on the word distributions of a real small model, with right and wrong answers marked by an answer key.
