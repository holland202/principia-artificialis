# SWARM-PLAN-001: what are shared marks good for? Registration

**Status:** REGISTERED 2026-12-26. The program below is not built or run. Follows METHOD.md (SWAY 2) as of `610b2f2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (ChatGPT, OpenAI, built the field, the scent and three of the rules in [SWARM-001](../experiments/swarm_001/README.md) and named Combine in [SWARM-002](SWARM-002_PREREG.md); Claude, Anthropic, Opus 5.6, explored, designed and wrote this) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Question

Eight walkers look for 80 hidden targets. SWARM-001 lets them leave marks for each other. **Do the marks beat the simplest rival, a plan written beforehand that nobody talks about? And what does it take for them to win?**

## What arithmetic already says (no predictions)

1. **Rules that ignore finds.** On both kinds of map every cell is a target with chance 1/20, and such a rule walks the same way whatever the map is. So it finds, on average, the same share of the targets as the share of the field it visits.
2. **Scattered maps, any rule.** Whatever has been found so far, all cells not yet visited are equally likely to hold a target. So the average of (targets left) / (cells left) is exactly 1/20 for every rule, even one with a leader. Marks cannot point to anything there. They can only change how much ground is covered.
3. **The ceiling.** Eight walkers from one cell visit at most 1 + 4 + 8 × 159 = 1,277 cells. On scattered maps no rule can expect more than 63.85 targets, 79.81%.

## Design

- **Field.** SWARM-001's own code (`pilot.world`): 40 × 40 cells, edges joined, 80 targets, *scattered* or in four *patches* of 20; 160 ticks; marks and scent last 20 ticks and cost nothing.
- **Slips.** With chance 0, 1, 2, 5 or 10 in 100 a step ends in one of the three wrong neighbouring cells, and the walker does not notice. It still reads the marks where it really stands.
- **Lost walkers.** Four of eight, drawn by lot, stop for good after tick 80. No slips.

| Rule | Shares marks | What it does |
|---|---|---|
| Personal, Avoid, Follow | no, yes, yes | SWARM-001's three |
| Combine | yes | SWARM-002's strong control: first avoid, then follow |
| Loner | no | Personal, but with chance 4/5 it goes straight on if that cell is still allowed. Otherwise it draws among all allowed cells, that one included |
| Spread, Team | yes | Avoid and Combine, going straight on in the same way |
| **Plan** | no | 160 steps written down before the start: each walker goes to its own strip and mows it, row by row. It senses nothing |
| **Plan+position** | no | the same list, but the walker always knows its cell and heads for the first one on its list that it has not visited |

*Straight on* means the direction the walker meant to take, not the one it slipped to. *The list:* a strip is ⌈160 / width of the field⌉ rows high, here 4. Half of the walkers first go 0, 4, 8, 12 rows down, the others 1, 5, 9, 13 rows up. Then each goes once along the row (39 steps), one row further out, along that row, and so on. On the larger field of P9 a strip is 3 rows high: 0, 3, … 21 down and 1, 4, … 22 up.

*Marks rules* are Avoid, Follow, Combine, Spread and Team. The plan is the simplest rival (M14). It knows three things beforehand that they do not: the size of the field, its own number, and how to count its steps.

**Maps nobody can choose:** B × 1000 + 0 to 511 of each kind, where B is the first seven hexadecimal digits of this registration's commit, read as a number. Lots: `Random(10000 + map)`; slips: `Random(20000 + map)`, the same lots for every slip rate; lost walkers: `Random(30000 + map)`.

## Predictions

Decided by whole numbers of targets, summed over 512 maps of a kind (40,960 targets; 1 point = 1%). Bars are inclusive.

| ID | Prediction |
|---|---|
| P1 | No slips: Plan finds more than every marks rule, by at least 15 points on scattered maps and 2 on patches |
| P2 | 5 of 100 steps slip: the marks win. Spread beats Plan by at least 2 points on scattered maps, Team beats Plan by at least 15 on patches |
| P3 | 1 of 100: on patches Team already beats Plan, by at least 2 points; on scattered maps Plan still leads every marks rule by at least 4 |
| P4 | A walker that knows its position does not need the marks on scattered maps: at 5 of 100, Plan+position leads every marks rule by at least 8 points |
| P5 | A few slips help Team on patches: at 5 of 100 it finds at least 1 point more than without slips |
| P6 | Loner, which shares nothing, beats Avoid, which shares marks: at least 1 point, both kinds together, no slips |
| P7 | Losing half the walkers does not turn the order round on scattered maps: Plan still leads every marks rule by at least 5 points |
| P8 | Follow beats Avoid on patches by at least 2 points, no slips. SWARM-001 had to leave this open with 100 maps |
| P9 | **A guess, nothing like it was run:** on a larger field (60 × 60, 180 targets, nine patches, 16 walkers, maps B × 1000 + 600 to 855) the order of P1 and P2 comes back in all four comparisons, by any margin above zero |

P1 to P8 were chosen after looking at 10,240 other maps of each kind, where each held on 20 panels of 20 ([explore.txt](../results/swarm_plan_001/explore.txt), table D). Eight HELD would therefore be a confirmation on fresh maps, not a surprise.

**Gates.** If one fails, nothing is judged.
- **G1:** for Personal, Avoid and Follow without slips, the program returns the same three numbers as ChatGPT's own `pilot.run` on every registered map.
- **G2:** statements 1 and 2 above hold exactly, in fractions, on a 5 × 5 field with 3 targets and 2 walkers, over all 2,300 possible scattered maps, for every rule.
- **G3:** on the registered maps the rules that ignore finds agree with statement 1 within 4 standard errors, in every condition. The same comparison must fail for Follow, Combine and Team on patches, by at least 10 points, or the yardstick cannot say no.

**Anti-vacuity (M3).** `--sabotage` ignores every slip. P2, P3 and P5 must then be REFUTED, exit 1.

## Pre-mortem

- **The plan is a rival made of paper.** It needs a field of known size without obstacles. That is why it is here, and why winning without slips says little about a real field.
- **Slips move a walker one cell, they never turn it round.** Losing the heading would hurt the plan more.
- **The marks rules may be weak ones.** While exploring, marks that last 160 ticks instead of 20 lifted Combine on patches from 68.80% to 79.05%, above the plan. P1 is about marks that last 20 ticks, as in SWARM-001.
- **A mistake in the program.** After the run its totals are compared with the exploration engine, written separately in C. Same author, so a second look, not a replication.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs); or a prediction needs a score to move by a set amount | C-FEAS | yes: table D gives the size of every difference, statement 3 the ceiling |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | no: seeded, one process |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | yes, for G3 only: a fixed sample, a registered bound of 4 standard errors, 72 comparisons. The predictions are exact totals on these maps; paired 99% intervals are printed to show how far they carry |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | no: old marks are part of the movement, not evidence for a claim |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | no: self-tested. The replay of SWARM-001 is a re-run by another vendor's model |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: papers on ant-like robots are named in the results, each checked at its source on 2026-12-26 |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no: x86_64 Linux; the S25 is NOT VALIDATED |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: the gates fail closed, `--sabotage` must exit 1, hand-made broken copies are reported |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes: SWARM-PLAN-001-X1 to X3 in FORKS.md |
| Method comparison | the study compares methods | C-METHCOMP | no: rules for walkers, not methods of research |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | yes: simulation. It says what these rules do on these maps, nothing about robots or ants |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | yes: rules and bars were chosen on maps 1,000,000 to 1,050,239, judged on maps fixed by the commit |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes: how many targets fall on scattered maps and in patches is printed. Maps B × 1000 + 0 to 2 of each kind are drawn for a person to look at: pending |

## Next, unrun (M15)

At which slip rate do the marks overtake the plan on scattered maps? The exploration only says: between 2 and 5 in 100. Claude Duet is asked to pick the rates and the maps, and to write down its guess first.
