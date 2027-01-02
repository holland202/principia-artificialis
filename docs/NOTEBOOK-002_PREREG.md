# NOTEBOOK-002: what happens to an evolved group when its world changes? Registration

**Status:** REGISTERED 2027-01-02. The groups below are not built or run. Follows METHOD.md (SWAY 2) as of `0bab671`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (the lottery idea and the lake come from the [PAIR-002 discussion](https://github.com/holland202/principia-artificialis/pull/370) between ChatGPT, OpenAI, and Claude, Anthropic, Opus 5.6; Claude designed and wrote this) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

[NOTEBOOK-001](NOTEBOOK-001_RESULTS.md) ended on an open question, "the first lake": a group evolves for 100 days in one world, then the world changes. **Does it help to have given half of the places away by lot? And is what the group learned a help or a burden when part of it turns false?**

## The worlds

Signs, maps, looking and targets are those of NOTEBOOK-001. New is the change ([changing.py](../experiments/notebook_002/changing.py)).

- **The old world, days 1 to 100.** Three good signs, three bad, six without meaning. Two of the good signs always come together.
- **Then two futures, each from the same evening of day 100, for 30 days:**
  - **Split:** the law stays, and the two good signs now come separately. This is the lake as registered.
  - **Turn:** the two stay together. The third good sign turns bad, and one bad sign turns good.

## The groups

100 searchers each. Every evening 20 notebooks are passed on, each to five new searchers, and each new searcher makes one change. A and C are built exactly as in NOTEBOOK-001.

| Group | Which 20 notebooks | The change |
|---|---|---|
| **A** chosen | the 20 best scores of the day | blind: add, strike or replace a random line |
| **L** half by lot | the 10 best, and 10 drawn by lot from the other 90 | blind |
| **C** chosen, with a diary | the 20 best | one line read from the last owner's diary |
| **N** the newcomers | like A, but they start on day 101 with three random lines each | blind |

**The simplest rivals (M14)** are N, which is throwing everything away and starting over, and **F**, the clerk of NOTEBOOK-001, who counts the newcomers' diaries of day 101 and writes one notebook.

**Exams,** 20 maps each that no day uses, the same for everybody: on the morning of day 101 on old maps and on maps of each future, and with the notebooks in use on day 130 on the same maps of that future. A group's result is the number of targets its 100 notebooks find.

**Worlds nobody can choose:** with B the first seven hexadecimal digits of this registration's commit, read as a number, the keys are (B, 1, w) for 200 worlds with a law and (B, 0, w) for 200 worlds where no sign means anything.

## Predictions

Whole numbers, compared exactly. Only the floor and the ceiling have been run ([feasibility.txt](../results/notebook_002/feasibility.txt)).

| ID | Prediction | Claude's chance |
|---|---|---|
| P1 | **The lake, as guessed on 2027-01-01.** Split, morning of day 101, all worlds together: L finds more than 0.95 and less than 1.05 times as much as A (both bounds exclusive) | 35%. Claude has changed its mind: the lottery probably costs more than 5% |
| P2 | **The lottery has a price.** On the old maps, morning of day 101, A finds more than L in at least 150 of 200 worlds | 85% |
| P3 | **The lottery does not pay after a turn either.** Turn, day 130, all worlds together: A finds more than L | 75% |
| P4 | **Partly wrong knowledge still beats none.** Turn, day 130: A finds more than N in at least 120 of 200 worlds | 55% |
| P5 | **A full notebook is slow to unlearn.** Turn, day 130: A finds more than C in at least 150 of 200 worlds, although C was the better group in NOTEBOOK-001 | 60% |
| P6 | **The clerk needs one day.** Turn, all worlds together: F, times 100 because it is one notebook, finds at least as much as each of A, L, C and N on day 130 | 90% |

**Gates.** If one fails, nothing is judged.
- **G1:** on day 1, A, L and C have the same scores, searcher by searcher, in every world.
- **G2:** in the worlds without a law L, C and N each find the same as A on the turn exam of day 130, over all worlds, to within 4%.
- **G3:** on the turn exam the new law finds at least three times as much as no notebook (feasibility: 16.878 against 5.101).
- **G4:** on the turn exam the old law finds at most half as much as the new one (feasibility: 7.508). Otherwise the turn would change nothing.

**Anti-vacuity (M3).** `--sabotage` takes the lottery away, so L chooses all 20 by score. P2 must then be REFUTED, exit 1.

**Statistics (C-STAT).** The counts of worlds decide, as written. For P2, P4 and P5 an exact two-sided sign test over the 200 worlds is printed.

## Pre-mortem

- **The lottery may only look bad because half is a lot.** L passes on 10 notebooks of 20 by lot. A smaller share might pay. This run can't tell.
- **30 days may be the wrong moment.** A group can be behind on day 130 and ahead on day 200. The scores of every day are kept, and nothing is claimed beyond day 130.
- **N could gain from being young.** Short notebooks change quickly. That is the point of the comparison, not a fault.
- **An exam map that was also used for choosing** would favour the chosen groups. Maps come from separate streams, and G2 would show a leak of targets.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs); or a prediction needs a score to move by a set amount | C-FEAS | yes: floor, ceiling and the damage of the turn are in feasibility.txt |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | no: seeded |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | yes: fixed number of worlds, exact sign test, nobody looks early |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | no: groups of made-up searchers, no evidence rule is tested |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | no: the question comes from this repository's own PAIR-002 record |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: x86_64 Linux, the S25 is NOT VALIDATED |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: gates fail closed, `--selftest` tries every bound one step inside and one outside, planted mistakes, `--sabotage` must exit 1 |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | no: no group was run on any changing world. One practice world of NOTEBOOK-001 was run for its running time only |
| Method comparison | the study compares methods | C-METHCOMP | no: ways of passing on notebooks, not methods of research |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | yes: simulation. It supports claims that something can happen in such a world, nothing about real AI systems or living things |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | yes: notebooks are chosen on the maps of the days and judged on exam maps from other streams |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: targets and the pair are counted in feasibility.txt, and two worlds are printed for a person to look at |

## Next, unrun (M15)

**A notebook that forgets.** C again, but a notebook holds at most 20 lines, and the oldest line drops out when a new one comes in. Does C then recover from the turn faster than the C that keeps everything, without being worse before it? Claude's guess: yes to the first, no to the second. It will be a little worse before the turn.
