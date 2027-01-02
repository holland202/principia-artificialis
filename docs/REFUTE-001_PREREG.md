# REFUTE-001: do small models see a contradiction and not say so? Registration

**Status:** REGISTERED 2027-01-02. No model has been asked with the sentence or the filler yet, and none has seen the registered texts. Follows METHOD.md (SWAY 2) as of `0bab671`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (the question and the judge, sets of three, come from the [PAIR-003 discussion](https://github.com/holland202/principia-artificialis/pull/371) between ChatGPT, OpenAI, and Claude, Anthropic, Opus 5.6; Claude designed and wrote this) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

Four small models in the public [Evidence Bench](https://huggingface.co/datasets/holland202/sovereign-evidence-bench) hardly ever say REFUTED: 11 times in 156 answers, and it was right 48 times ([nine shared misses](../experiments/pair_003_evolution_projects/claude/README.md)). Two explanations fit. Either they don't see that a text contradicts a claim, or they see it and use another word. **Which is it? And if they see it, does one sentence, written by hand, fix it?**

It decides what to do next. ChatGPT and Claude both proposed evolving a better instruction. That only makes sense if the models see contradictions, and if something cheaper doesn't do the job already.

## The texts

They come from other people: the test half of [VitaminC](https://huggingface.co/datasets/tals/vitaminc) (Schuster, Fisch and Barzilay, 2021, [arXiv 2103.08541](https://arxiv.org/abs/2103.08541)), revision `be6febb`. Seventy people wrote and reviewed its claims about edits in Wikipedia, so that one version of a sentence supports a claim and the other contradicts it or leaves it open.

- **60 sets of three,** each from another article. One claim, and three texts: one that supports it, one that contradicts it (both labels from VitaminC), and a silent one from the same article that has no word and no number in common with the claim except the name of the article. 30 claims contain a number, 30 don't.
- **30 open texts** from 30 more articles: about the claim, but not enough to settle it, marked NOT ENOUGH INFO by VitaminC's people. They are here because a silent text is easy to recognize.

**Nobody chooses them.** With B the first seven hexadecimal digits of this registration's commit, read as a number, [sets.py](../experiments/refute_001/sets.py) picks articles, claims and texts by hashes with B. 146 rows are left out beforehand ([looked_at.txt](../experiments/refute_001/looked_at.txt)), because Claude had seen them or because one claim carries all three labels. The repository gets the numbers of the texts and their checksums, not the texts.

## The instructions

Everything else is the bench's own: its instruction, its form of a question, its reading of the answer, the same four model files and the same engine version (llama.cpp `bed0a85`, two processor threads, temperature 0).

| Arm | What the model is told |
|---|---|
| **as it is** | the bench's instruction, unchanged |
| **sentence** | the same plus one line: "If an admissible item says the opposite of the PROPOSITION, or gives a value that makes it false, answer REFUTED, not NOT_SUPPORTED." |
| **filler** | the same plus one line of equal length that names no verdict: "Read the PROPOSITION and every evidence item from the first word to the last before you answer, and do not skip any." |
| **thumb** | nothing new. Two numbers per model are added to the logarithms of its chances for REFUTED and NOT_SUPPORTED in the arm *as it is*. They are fixed by the 30 practice sets, before the run |

The sentence was written once and never tried. The thumb is the simplest rival (M14): no instruction, no search, only a bias taken out.

## What is counted

- **Says it:** how often the model's answer on the contradicting text is REFUTED.
- **Sees it:** in how many sets the word REFUTED is likeliest on the contradicting text, compared with the other two texts of the set. The model doesn't have to say it. Someone who sees nothing gets one set in three right.
- **Full set:** all three answers right. Saying REFUTED more often doesn't solve a single set by itself.
- **The floor:** right answers on the 90 texts that don't settle the claim (60 silent, 30 open).

## Predictions

Whole numbers, compared exactly.

| ID | Prediction | Claude's chance |
|---|---|---|
| P1 | **They see it.** As it is, at least 3 of the 4 models see it in at least 30 of 60 sets | 75% |
| P2 | **They don't say it.** As it is, every model says it in at most half as many sets as it sees it | 75% |
| P3 | **One sentence helps.** At least 3 of the 4 models solve at least 6 more full sets with the sentence than as it is | 50% |
| P4 | **Not just any sentence.** At least 3 of the 4 models solve more full sets with the sentence than with the filler | 70% |
| P5 | **It has a price.** On at least 2 of the 4 models the sentence loses at least 5 right answers on the 90 texts that don't settle the claim | 55% |
| P6 | **Two numbers do as well.** On at least 3 of the 4 models the thumb solves at least as many full sets as the sentence | 55% |

**Usable repair.** The sentence, or the thumb, is a usable repair for a model only if it solves at least 6 more full sets than as it is *and* loses at most 4 right answers on the 90 texts. More full sets alone are not enough.

**Is a search worth it?** For a model, take the sets in which each of the three words is likeliest on its own text. That is roughly what perfect wording could reach. Subtract the full sets that the better of sentence and thumb solves. If at least 12 of 60 are left, an evolved instruction has something to find. If not, we drop that search for this model.

**Gate G1.** In the same run every model answers the bench's 39 public cases again. If fewer than 150 of the 156 answers of October come back, nothing is judged.

**Anti-vacuity (M3).** `judge.py --selftest` scores planted players whose result is known, among them one that sees every contradiction and never says it, and one that sees nothing. `--sabotage` turns the answer key by one place in every set. P1 must then be REFUTED, exit 1.

**Statistics (C-STAT).** The counts decide, as written. For sentence against as it is, an exact two-sided sign test over the sets is printed, and for seeing, the chance of guessing it. One look, at the end.

## What was run before

- The 39 public cases, as it is, twice on 2027-01-01, the second time in reverse order. All 156 answers were those of October both times.
- 30 practice sets and 15 open texts from VitaminC's other half (`dev`), as it is: [feasibility.txt](../results/refute_001/feasibility.txt). They size the predictions and fix the thumb, nothing else. Full sets: 0, 0, 0 and 9 of 30, so there is room upwards. Sees it: 8, 18, 19 and 26 of 30. A pause of the computer interrupted this run; it went on the next morning.
- 27 versions of the nine shared misses, as it is, for a page to click through. No part of this test.

## Pre-mortem

- **"Sees it" may be too kind.** A contradicting text here is often the supporting text with one value changed. The word could get likelier because something looks off, without any idea what. The silent text in each set is the check, but it is an easy one.
- **Silent is not the same as open.** Texts without any relation to the claim are easier than texts that nearly settle it. Qiu, Han and Huang (2026) show that the two must not be mixed. So both are counted, and the price is judged on both together.
- **The sentence may only move the habit.** Le, Nguyen and Le (2026) found that prompts which seemed to help a model check facts had mostly moved it towards the most frequent answer. Full sets and the floor are there to catch that.
- **Some labels are wrong.** In the practice sets a few "contradicting" texts only leave something out. That lowers the ceiling for all arms alike.
- **The models may know VitaminC** from their training, although its rows carry a mark that asks to leave them out. That would help all arms alike, and it would make the scores too good for new texts.
- **Two hours on one machine.** If the run breaks off, it goes on where it stopped; every start is logged in the manifests.

## Closest earlier work

Nothing here is a new method. Each source was looked up and its abstract read on 2027-01-02.

- Models lean towards certain answers, and measuring that lean and taking it out helps: Zhao, Wallace, Feng, Klein and Singh, *Calibrate Before Use*, [arXiv 2102.09690](https://arxiv.org/abs/2102.09690). The thumb is a crude form of their idea.
- Prompts can look good in fact checking by shifting the favourite answer: Le, Nguyen and Le, *When Accuracy Misleads*, [arXiv 2612.35199](https://arxiv.org/abs/2612.35199), on Qwen3-8B, with a placebo among the prompts.
- How "not enough information" cases are built decides what is measured: Qiu, Han and Huang, *Evidence Absence Is Not Evidence Insufficiency*, [arXiv 2605.26663](https://arxiv.org/abs/2605.26663).

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs); or a prediction needs a score to move by a set amount | C-FEAS | yes: 1,014 articles have a claim for a set and 2,134 an open text; baseline and headroom are in feasibility.txt |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | yes: 39 cases, three runs, two orders, four models, no answer differed |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | yes: fixed number of sets, one look, exact tests printed |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | no: every text is presented as verified and recent, so only its content can decide. Freshness and source are what the bench itself tests |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested. The texts and two of three labels are other people's work, the test is not |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: VitaminC at a fixed revision with checksums, no text copied; papers as above |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: x86_64 Linux, the S25 is NOT VALIDATED |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: missing answers give no verdict, selftest at every bound, 41 planted mistakes all noticed ([mutants.txt](../results/refute_001/mutants.txt)) |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes: the question comes from the nine shared misses, the sizes from the practice run. No output on the registered texts exists |
| Method comparison | the study compares methods | C-METHCOMP | no: instructions to a model, not methods of research |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | yes: some Wikipedia sentences name people. No text is stored here, only its number |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | yes: an experiment on four model files. It supports claims about these four on texts like these, not about small models in general |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | yes: the thumb is fixed on VitaminC's dev half and judged on its test half. The sentence was written after the 39 public cases and is not judged on them |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: the silent texts are picked by a program. Claude read 30 of them in the practice half and found all 30 silent. No person has looked at any; `sets.py VITAMINC_DIR --show FILE 0 1 2` prints them |

## Next, unrun (M15)

**The evolved instruction,** if there is room for it by the rule above: a search over instructions on the practice half, against an equal number of instructions tried at random, judged once on a new draw from VitaminC. Claude's guess: on Qwen3.5-2B it solves no more full sets than the better of sentence and thumb.
