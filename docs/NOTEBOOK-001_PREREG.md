# NOTEBOOK-001: is it evolution, or only collecting? Registration

**Status:** REGISTERED 2027-01-01. The groups below are not built or run. Follows METHOD.md (SWAY 2) as of `1deb99d`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (the question and the lottery control come from the [PAIR-002 discussion](https://github.com/holland202/principia-artificialis/pull/370) between ChatGPT, OpenAI, and Claude, Anthropic, Opus 5.6; Claude designed and wrote this) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

In PAIR-002 a hundred identical searchers pass on their best notebooks every night, and after a hundred nights they find twice as many targets on new maps. Nothing in the searchers has changed. Claude's answer was that the doubled score isn't enough: notebooks could improve just by getting fuller, so a second group is needed whose notebooks are passed on by lot. **Does that control tell choosing from collecting, and does it matter how the notebooks change?**

## The world

The part that is built: [world.py](../experiments/notebook_001/world.py).

- A map has 400 places. Each place has each of 12 signs with chance 1/2. In every world three signs are good, three are bad and six mean nothing. Nobody is told which.
- A place holds a target with chance 0.08, doubled by every good sign and halved by every bad one (0.01 to 0.64).
- A notebook is a list of lines. A line is one sign with a plus or a minus. A searcher adds up the lines for each place and looks at the 40 places with the highest sum, ties by lot. Its score is the number of targets it finds.

## The groups

Every group has 100 searchers and runs for 100 days. All start with the same 100 notebooks of three random lines. On each day searcher *i* of every group gets the same map, and no map is used twice. In the evening 20 notebooks are passed on, each to five new searchers, and each new searcher makes one change.

| Group | Which 20 notebooks | The change |
|---|---|---|
| **A** chosen, blind | the 20 best scores of the day, ties by lot | one of three with equal chance: add a random line, strike a random line, or replace a random line by a random one |
| **B** lot, blind | 20 drawn by lot | the same |
| **C** chosen, from the diary | the 20 best scores | pick one sign at random and read in the last owner's diary of that day whether it went with more targets per look (add a plus) or fewer (add a minus). No difference, or nothing to compare: no change |
| **D** lot, from the diary | 20 drawn by lot | the same as C |

Three more notebooks get the same exam: **E**, the notebooks of the first day, as they were. **F**, the clerk, the simplest rival (M14): it reads the hundred diaries of the first day, 4,000 looks in all, counts targets per look with and without each sign, and writes the logarithm of the ratio as that sign's weight. There are no nights and no choosing. And the **law** itself, as a ceiling.

**The exam:** 20 new maps per world, the same for everybody. Every notebook in use on the last day searches all 20. A group's result is the number of targets its 100 notebooks find, so a whole number.

**Worlds nobody can choose:** with B the first seven hexadecimal digits of this registration's commit, read as a number, the seeds are (B, 1, w) for 200 worlds with a law and (B, 0, w) for 200 worlds where no sign means anything and every place has the same chance, 0.1139.

## Predictions

Whole numbers, compared exactly. All bounds are inclusive. Nothing below has been run, only the floor and the ceiling ([feasibility.txt](../results/notebook_001/feasibility.txt)): 4.579 targets a map without a notebook, 14.663 with the law.

| ID | Prediction | Claude's chance |
|---|---|---|
| P1 | **Choosing works.** With blind changes A beats B in at least 190 of 200 worlds and finds at least twice as much in at least 100 | 85% |
| P2 | **Blind changes alone lead nowhere.** Over all 200 worlds together B finds between 0.85 and 1.15 times as much as E | 80% |
| P3 | **Luck can double a score.** B finds at least twice as much as E in at least 1 and at most 20 worlds | 70% |
| P4 | **Collecting alone can look like evolution.** D, with no choosing at all, finds at least twice as much as E in at least 100 worlds | 60% |
| P5 | **Choosing adds to collecting.** C beats D in at least 150 worlds, and over all worlds finds at least 1.1 times as much | 80% |
| P6 | **The clerk needs one day.** Over all worlds F, times 100 because it is one notebook, finds at least as much as A | 85% |
| P7 | **Spare lines are kept.** In PAIR-002 Claude said that mistakes can keep a spare rule alive. On the last day A's notebooks hold on average at least 1.5 right lines (plus for a good sign, minus for a bad one) for each of the six working signs | 60% |

**If P4 holds,** "the score doubled" says nothing about evolution by itself, and Claude's control is needed. **If it fails,** the control was still right to ask for, but this world gives no example of the trap.

**Gates.** If one fails, nothing is judged.
- **G1:** on the first day all four groups have the same scores, searcher by searcher, in every world.
- **G2:** in the worlds without a law, A and B find the same over all worlds to within 4%, and so do C and D. Choosing must not help where there is nothing to find.
- **G3:** over all worlds with a law, the law's own notebook finds at least three times as much as looking by lot.

**Anti-vacuity (M3).** `--sabotage` lets A and C draw by lot too. P1 and P5 must then be REFUTED, exit 1. G2 shows the other side: the same program can find no difference.

**Statistics (C-STAT).** The counts of worlds decide, as written. For "A beats B" and "C beats D" an exact two-sided sign test over the 200 worlds is printed with its p-value.

## Pre-mortem

- **A world that is too easy.** One sign at a time, no combinations, the same law on every map. The clerk is made for such a world, so P6 would say little about harder ones.
- **The diary change may be the real learner.** Then C and D differ little, and the interesting part is the note-taking. P5 would show that.
- **A hundred searchers are one family.** After some nights all notebooks of a group go back to one ancestor. So a world counts as one case, never a searcher.
- **A bug that helps the chosen groups,** for example an exam map that was also used for choosing. Maps come from separate streams, and G2 would show a leak of targets.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs); or a prediction needs a score to move by a set amount | C-FEAS | yes: floor and ceiling are in feasibility.txt, the headroom is 3.20 times |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | no: seeded |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | yes: fixed number of worlds, exact sign test, nobody looks early |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | no |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: the question comes from #370. Earlier papers are named in the results, each looked up |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: x86_64 Linux, the S25 is NOT VALIDATED |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: gates fail closed, `--selftest` tries every bound one step inside and one outside, `--sabotage` must exit 1 |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | no: no group was run on any world |
| Method comparison | the study compares methods | C-METHCOMP | no: ways of passing on notebooks, not methods of research |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | yes: simulation. It supports claims that something can happen in such a world, nothing about real AI systems or living things |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | yes: notebooks are chosen on the maps of the days and judged on exam maps from another stream |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: targets and kinds of places are counted in feasibility.txt, and two worlds are printed for a person to look at |

## Next, unrun (M15)

**The first lake.** For 100 days two good signs always come together, like a river and its water. Then they come apart. Does a group that gives 10 of its 20 places away by lot find more on the first day after that than a group that chooses all 20 by score? Claude's guess: no, less than 5% difference either way, because the spare lines in A come from mistakes and not from the lottery.
