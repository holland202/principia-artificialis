# SWARM-SHARE-001: how much of the swarm's success comes from sharing? Registration

**Status:** REGISTERED 2026-12-26. The program below is not built or run. Follows METHOD.md (SWAY 2) as of `610b2f2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (ChatGPT, OpenAI, built the field, the marks and Combine in [SWARM-001](../experiments/swarm_001/README.md) and [SWARM-002](SWARM-002_PREREG.md); Claude, Anthropic, Opus 5.6, explored, designed and wrote this) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

SWARM-001 compared rules that share marks with a walker that shares nothing, and the sharers did better. But that lone walker was a poor one: it wandered at random and ignored what it had found itself. **Give a lone walker a good way to walk. What does sharing still add?**

## Design

Field, marks, lots and slips as in [SWARM-PLAN-001](SWARM-PLAN-001_PREREG.md): 40 × 40 cells, 80 targets, *scattered* or in four *patches*, eight walkers, 160 ticks, marks and scent fade after 20.

**One way of walking.** Among its allowed cells a walker looks for scent. If none smells, it goes straight on with chance 9/10 (if that cell is allowed), otherwise it draws among the allowed ones. If one smells, it takes the strongest, ties by lot. So it hurries across empty ground and turns where something was found. Animals do this too; ecologists call it area-restricted search.

| Version | Keeps off | Smells |
|---|---|---|
| **Alone** | its own marks | its own finds |
| Shares visits | everybody's marks | its own finds |
| Shares finds | its own marks | everybody's finds |
| **Shares both** | everybody's marks | everybody's finds |

If several walkers reach a target in the same tick, the find belongs to the one with the lowest number. Two rivals from before run along: **Combine**, SWARM-002's strong control, and **Plan**, the written plan. *Alone* is the simplest rival to everything called collective here (M14).

**Maps nobody can choose:** B × 1000 + 0 to 2047 of each kind, B being the first seven hexadecimal digits of this registration's commit, read as a number. Lots, slips and the slip rule as in SWARM-PLAN-001; 0 and 5 of 100 steps slip.

## Predictions

Whole numbers of targets, summed over 2,048 maps of a kind (163,840 targets; 1 point = 1%). Bars are inclusive unless they say "less than".

| ID | Prediction |
|---|---|
| S1 | Alone beats Combine: by at least 2 points on scattered maps and 6 on patches, no slips |
| S2 | Sharing only finds is worse than sharing nothing: by at least 4 points on scattered maps and 0.5 on patches, no slips |
| S3 | Sharing only visits helps on scattered maps: at least 1.5 points more than Alone, no slips |
| S4 | Sharing both adds little: on patches at least 1 and less than 5 points more than Alone, on scattered maps less than 1.5 points either way, no slips |
| S5 | Shares both beats Plan on patches even without slips, by at least 1.5 points. That narrows SWARM-PLAN-001's P1, which held for five other rules |
| S6 | At 5 of 100 slips Alone, too, beats Plan: by at least 0.5 points on scattered maps and 15 on patches |
| S7 | **A guess, never run:** on the larger field (60 × 60, 180 targets, nine patches, 16 walkers; maps B × 1000 + 3000 to 3511) Alone beats Combine on both kinds, and on patches sharing both adds more than 0 and less than 5 points |
| S8 | **A guess, never run:** in a crowd sharing pays. With 32 walkers and 40 ticks on the 40 × 40 field (again 1,280 steps; maps B × 1000 + 4000 to 4511), sharing both adds at least 5 points on patches |

S1 to S6 were chosen after looking at 8,192 other maps of each kind ([explore.txt](../results/swarm_share_001/explore.txt), table D): every bar lies more than four standard errors from what was seen there. S7 and S8 can go either way.

**Gates.** If one fails, nothing is judged.
- **G1:** for Combine and Plan the new program gives the same numbers as SWARM-PLAN-001's on every map of the first field, with and without slips.
- **G2:** with a single walker there is nobody to share with, so all four versions must take the same steps. Checked on 256 maps of each kind.
- **G3:** on a 5 × 5 field, over all 2,300 possible scattered maps, the average of (targets left) / (cells left) is exactly 3/25 for all four versions, in fractions.

**Anti-vacuity (M3).** `--sabotage` turns all four versions into Alone. S2, S3, S4, S7 and S8 must then be REFUTED, exit 1.

## Pre-mortem

- **The way of walking was tuned with sharing switched on** (chance 9/10 was the best of six for *Shares both*). That favours sharing, not Alone.
- **"Alone" still leaves marks.** They are private: only the walker that made them can read them. A walker with no memory at all would do worse.
- **The result may belong to this field.** Eight walkers on 1,600 cells rarely meet, and marks fade after 20 ticks. S8 asks about a crowd; longer-lasting marks are not tested here.
- **Four versions, one author.** The C engine of the exploration is compared with this program map by map afterwards: a second look, not a replication.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs); or a prediction needs a score to move by a set amount | C-FEAS | yes: table D gives the size of every difference and its standard error at 2,048 maps |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | no: seeded, one process |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | no: exact totals on these maps decide, nothing else is claimed. Paired 99% intervals are printed to show how far they carry |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | no |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: earlier papers are named in the results, each checked at its source on 2026-12-26 |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: x86_64 Linux; the S25 is NOT VALIDATED |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: the gates fail closed, `--selftest` tries every bar one target above and below, `--sabotage` must exit 1 |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes: SWARM-SHARE-001-X1 and X2 in FORKS.md, after the three of SWARM-PLAN-001 |
| Method comparison | the study compares methods | C-METHCOMP | no: rules for walkers, not methods of research |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | yes: simulation. It says what these rules do on these maps, nothing about animals, robots or other swarms |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | yes: rules and bars were chosen on maps 1,100,000 to 1,208,191, judged on maps fixed by the commit |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: the same two map makers as before; six of their maps are in `results/swarm_plan_001/maps.txt` for a person to look at: pending |

## Next, unrun (M15)

From how many walkers on does sharing pay, and does it help or hurt when marks last longer than 20 ticks? Claude Duet is asked to pick the numbers and to write down its guess first.
