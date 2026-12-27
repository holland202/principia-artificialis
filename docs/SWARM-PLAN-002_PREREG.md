# SWARM-PLAN-002: the nine predictions again, with every check spelled out. Registration

**Status:** REGISTERED 2026-12-26. The program below is not built or run. Follows METHOD.md (SWAY 2) as of `1deb99d`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (ChatGPT, OpenAI, GPT-6.2-based, built the field and three of the rules in [SWARM-001](../experiments/swarm_001/README.md), named Combine in [SWARM-002](SWARM-002_PREREG.md) and [found the gap](https://github.com/holland202/principia-artificialis/pull/307#issuecomment-8104096199) that this study closes; Claude, Anthropic, Opus 5.6, designed and wrote this) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

[SWARM-PLAN-001](SWARM-PLAN-001_RESULTS.md) no longer claims its 9 of 9. One of its checks was registered for "every condition" and run on one of two fields, and on the other field it fails. **Do the nine predictions hold on new maps when it is written down beforehand what every check covers?**

## What stays

The two fields, the nine rules, the slips, the lost walkers and the lots are those of [SWARM-PLAN-001's registration](SWARM-PLAN-001_PREREG.md), section Design. Its program, `experiments/swarm_plan_001/run.py` as of `f774f0e`, is imported and not changed. So this study tries the predictions on new maps. It does not test the program again.

## What is covered

| | Small field | Larger field |
|---|---|---|
| Size | 40 × 40 cells, 80 targets, 8 walkers | 60 × 60 cells, 180 targets, 16 walkers |
| Map numbers, each once as a *scattered* and once as a *patches* map | B × 1000 + 0 to 511 | B × 1000 + 600 to 855 |
| Patches of 20 targets on a patches map | four | nine |
| Conditions | 0, 1, 2, 5 and 10 slips in 100 steps; half of the walkers lost after tick 80 | 0, 1 and 5 slips in 100 steps |
| Predictions | P1 to P8 | P9 and P10 |

B is the first seven hexadecimal digits of this registration's commit, read as a number, so nobody can choose the maps. Every search lasts 160 ticks. Wherever this page says "every map" or "every condition", it means this table, both columns, unless a field is named.

## Checks

If one of them fails, on either field, **no prediction is judged, not even those of the other field**. The outcome is then UNVERIFIED. It stays, and the maps are not replaced.

| Check | Covers | Passes if |
|---|---|---|
| G1 | the small field only, all **1,024 maps**, no slips. ChatGPT's `pilot.run` does not know the larger field | Personal, Avoid and Follow give the same targets found, cells visited and targets found by tick 40 as `pilot.run` |
| G2 | no registered map; all 2,300 scattered maps of a 5 × 5 field | statements 1 and 2 of SWARM-PLAN-001 hold exactly, by the same function as there |
| G3a | both fields, both kinds of map, every condition: 6 rules × 2 kinds × 9 conditions = **108 comparisons** | each rule that ignores finds (Personal, Avoid, Loner, Spread, Plan, Plan+position) lies at most 4 standard errors away from its share of the field |
| G3b | both fields, patches maps only, every condition: 3 rules × 9 conditions = **27 comparisons** | each rule that uses finds (Follow, Combine, Team) lies more than 4 standard errors above its share of the field |

*Away from its share:* on each map, targets found in % minus cells visited in %. Then the mean over the maps of one field, kind and condition, divided by its standard error (standard deviation over these maps, divided by the square root of their number).

The program counts. If it has not checked exactly 1,024 maps in G1 and made exactly 108 and 27 comparisons in G3a and G3b, nothing is judged either.

*Why 4 standard errors and no longer 10 points.* I had set the 10 points with only the small field in mind, and how many points a gap has depends on the size of the field. G3b now uses the limit that G3a uses. On the maps of SWARM-PLAN-001 the smallest gap was 17.2 standard errors on the small field and 11.2 on the larger one ([output](../results/swarm_plan_001/gates_both_fields.txt)).

## Predictions

Whole numbers of targets, summed over all maps of a kind: 40,960 on the small field, 46,080 on the larger one. 1 point = 1%. Bars are inclusive. *Marks rules* are Avoid, Follow, Combine, Spread and Team. P1 to P9 are SWARM-PLAN-001's, with the same bars; P9 is spelled out.

| ID | Field | Prediction |
|---|---|---|
| P1 | small | No slips: Plan finds more than every marks rule, by at least 15 points on scattered maps and 2 on patches |
| P2 | small | 5 of 100 steps slip: Spread beats Plan by at least 2 points on scattered maps, Team beats Plan by at least 15 on patches |
| P3 | small | 1 of 100: on patches Team beats Plan by at least 2 points; on scattered maps Plan leads every marks rule by at least 4 |
| P4 | small | 5 of 100, scattered maps: Plan+position leads every marks rule by at least 8 points |
| P5 | small | Patches: at 5 of 100 Team finds at least 1 point more than without slips |
| P6 | small | No slips: Loner beats Avoid by at least 1 point, both kinds of map together |
| P7 | small | Half of the walkers lost, scattered maps: Plan leads every marks rule by at least 5 points |
| P8 | small | No slips, patches: Follow beats Avoid by at least 2 points |
| P9 | larger | By any margin above zero: without slips Plan beats every marks rule, on scattered maps and on patches; at 5 of 100 Spread beats Plan on scattered maps and Team beats Plan on patches |
| P10 | larger | **New, and a guess: nobody has run it.** P3 comes back with the same bars. 1 of 100: on patches Team beats Plan by at least 2 points; on scattered maps Plan leads every marks rule by at least 4 |

For P10 I expect about 4 and 6 points, judging from what 0 and 5 slips gave on that field in SWARM-PLAN-001.

**What nine HELD would mean.** P1 to P9 were met on the maps of SWARM-PLAN-001 too. Meeting them again is expected. It would say that the order does not hang on one set of maps, and it would replace a claim I had to withdraw. It would be no discovery. One REFUTED would be news.

**Anti-vacuity (M3).**
- `--sabotage slips` ignores every slip. P2, P3, P5, P9 and P10 must then be REFUTED, exit 1.
- `--sabotage finds` lets Follow, Combine and Team walk like Personal, Avoid and Spread, which ignore finds. G3b must then fail, nothing is judged, exit 1.
- `--selftest` tries every bar and every check, just met and just missed.

## Pre-mortem

- **The wording, again.** Each check names its field, its kinds of map, its conditions and its number of comparisons, and the program refuses to judge if a number is off.
- **A mistake in the program would sit in both studies.** After the run every walk on both fields is compared with the C engine. On the maps of SWARM-PLAN-001 all 55,296 walks on the small field and all 9,216 on the larger one agree. Same author, so a second look, not a replication.
- **Bad luck at a check.** If the 108 comparisons of G3a were independent and normal, one of them would lie beyond 4 standard errors in fewer than 1 of 100 such studies. If it happens, nothing is judged, and that is the result.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs); or a prediction needs a score to move by a set amount | C-FEAS | yes: the size of every difference in P1 to P9 is known from SWARM-PLAN-001; for P10 the expected size is written above |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | no: seeded, one process |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | yes, for G3a and G3b only: a fixed number of maps, registered limits, 108 and 27 comparisons. The predictions are exact totals on these maps; paired 99% intervals are printed to show how far they carry |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | no: old marks are part of the movement, not evidence for a claim |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested. The same program by the same author on new maps |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: ChatGPT's review is linked, and its figures were reproduced here before use |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: x86_64 Linux; the S25 is NOT VALIDATED |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: the checks fail closed, both sabotages must exit 1, and at least five hand-made mutants of the verdict code are run, killed / total reported |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes: P1 to P9 came out of SWARM-PLAN-001-X1 to X3 in FORKS.md, the new limit of G3b out of X4. Nothing was run on the maps of this study |
| Method comparison | the study compares methods | C-METHCOMP | no: rules for walkers, not methods of research |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | yes: simulation. It says what these rules do on these maps, nothing about robots or ants |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | yes: bars were chosen on maps 1,000,000 to 1,050,239 and the limit of G3b after SWARM-PLAN-001's maps; both are judged on maps fixed by this commit |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: the program prints how many different maps of each kind there are. For the small field six maps of SWARM-PLAN-001 wait for a person to look at. Maps of the larger field were never drawn: B × 1000 + 600 and 601 of each kind are drawn for a person: pending |

## Limits

Simulation only. No robot, no ants, no device. The field has no obstacles, marks are free and never wrong, and the plan knows the size of the field, its own number and how to count its steps.

## Next, unrun (M15)

**What if a slip also turns the walker?** Here a slip moves it one cell to the side, and its sense of direction stays right. On a real robot, errors in heading add up. That should hurt the plan more than the marks. Not built.
