# KERNEL-BOARD-002 · What happens if teammates share settings and keep their scores private?

Registered 23 December 2026. Draft, before building or running this comparison. METHOD.md at `72479f4169226b2d7807ba030b88a524a0cea609`. The starting point is the [archived pilot](KERNEL-BOARD-001_RESULTS.md) at `429729b3890ee29004c41d02ee43b46724fb5931`. Its simulation code and plan have been read.

## Question and fixed inputs

Does hiding other searchers' timing scores while showing all previously attempted coordinates strictly increase the total number of distinct tiles tried, relative to sharing the scores, on every fixed timing table and delay below?

KERNEL-BOARD-001 motivated this test. Its shared searchers covered fewer settings and the hit comparison changed direction between timing tables. The tables have been seen. Only the trial IDs below are fresh. All prior exploratory runs will be identified in FORKS.md. This is a deterministic comparison on these inputs, with no inference across machines, tasks or seeds.

Use the real pilot.py loader, seed, visible history, rule, team runner and selector in experiments/kernel_board_001. Run in CPython 3.12 on Linux without a chat function. Read its grid of 64 tiles and use the search and holdout splits as archived, each with 9 observations per tile. The following SHA-256 values identify the inputs.

```text
eca6d68fba7b6001f31a55fb61941869eb6a7638d1895d0eaa9ba4dade5bc307  pilot.py
b2095a799a42102aaee6d1d5ccf223786f92c66647ff2406f7eeb0da63c21a04  timings.csv
5c0f31a3329fd3ac0f56a79efc5ed509dc0e0dc1f3d8747febad16679076da01  repeat2/timings.csv
55bdc450a6744afcdf66d402b568ccc730bb08f91ce18252e9eea49a8f5bf122  repeat3/timings.csv
85738b99b5d1abe8d6f5be4e1beb4b073c409338a6079ff5e3aaeb99df1dad11  repeat4/timings.csv
```

Cross all 4 tables in the order above with delays 1 and 3 rounds, trial IDs 300 through 499 inclusive, and these 3 arms. One round is a simultaneous batch from A, B and C. Each team makes 6 batches. No early stopping. Expect 8 table-delay cells × 200 matched triples = 4,800 teams with 86,400 decisions. The pilot seed is 10000 + 100 × trial + 10 × round + worker index, reused across arms and tables.

| Arm | Earlier coordinates | Scores available after the delay |
|---|---|---|
| Private (simplest rival) | Own | Own |
| Coordinates | All | Own |
| Shared | All | All |

Coordinates is a single intervention on the shared history. Replace every other worker's ns with None. The fixed rule ignores notes. Keep all coordinates, even pending ones. Every arm uses the same selector after the last round. Use exact integers. U is the number of distinct tiles in a team's 18 proposals. Within-round repeats S sum 3 minus the distinct count in each round. Cross-round repeats R equal 18 − U − S. A hit means 10 times the selected tile's holdout median is at most 11 times the best holdout median. Select the minimum search median among tried tiles, with lexicographic ties.

## Predictions and checks

| ID | HELD exactly when |
|---|---|
| P1 primary | In each of the 8 cells the sum of U for Coordinates strictly exceeds Shared. A single tie refutes it. |
| P2 | In each cell the sum of U for Coordinates strictly exceeds Private. |
| P3 mechanism check | All 1,600 paired Coordinates and Shared traces agree up through round delay inclusive and R is zero for every team in these two arms. |
| P4 | The Coordinates hit count is greater than or equal to Shared in each cell. A deficit of one in any cell refutes it. |

The simplest rival is that ignoring teammate information entirely does just as well at spreading out. Private tests this using equal budgets. Before any score arrives the two all-coordinate arms have the same options and seeds. They exclude every prior round's tiles, which predicts P3 even when same-round choices coincide. Full scores can concentrate choices around a common minimum. Private searchers can repeat earlier choices of others. Either mechanism could be too weak for a strict difference. Broader search might also miss a good neighborhood.

- Preserve every team's choices, U, S, R, winner, held-out time and hit. Report cell totals, paired hit wins and losses, coverage comparisons, distinct trajectories, and outcome counts. Show every prediction even when one fails. Compute a digest over the full deterministic trial record and outcomes. Publish the first output before pinning the outcomes and digest in a second commit. Fail closed on bad inputs or incomplete runs with exit 2. A disagreement with the pin exits 1.
- With --sabotage give Coordinates the full Shared view. Every matched trace in those two arms must then coincide, P1 must be REFUTED and the command must exit 1. Verify both changed and unchanged visibility on a small, controlled history and include tied and strictly different totals for the decision rules. A valid recorded replay must exit 0.
- Pre-mortem. Masking own scores by accident would erase the intended intervention. Inspect a history with a returned own score, peer score and a pending choice. Sequential instead of simultaneous visibility can erase collisions. Check decision roles, prefix identity and simultaneous duplicates. A missing arm could create a vacuous score. Check the whole key set, the trace lengths, and the five input digests before accepting anything.

## Trigger table and scope

| M16 | Answer and control |
|---|---|
| Feasibility | No. Every key is enumerated without filtering on a property. |
| Noise | No. Frozen integer medians and seeded choices. No clocks in the score. |
| Statistics | No. Exact counts for this entire fixed grid, no estimated population effect. |
| Evidence | No. The outcome is search coverage. |
| Independence | No. One author's self-test. Outside review pending. |
| External | No. All inputs are archived in this repository. |
| Device | No. No transfer to a device or claim about one. |
| Verdict code | Yes. C-BUILD. Validate inputs eagerly, require all keys, test sabotage, retain draft status pending full mutation review. |
| Exploration | Yes. C-EXPLORE. Prior pilot only, disclosed above. Append the four table runs to FORKS.md. |
| Method comparison | No. One fixed search rule with different histories. No comparison of research methodologies. |
| People's data | No. Only integer settings, timings and artificial roles. |
| Design | No. Only the behavior of this implementation on the stated inputs. |
| Held-out | Yes. C-HOLDOUT. Select on search, evaluate on holdout. Trial IDs 0–199 motivated the test. IDs 300–499 judge it. Timing tables are reused and in-sample for any broader claim. |
| Generated inputs | Yes. C-SYNTH. Report distinct ordered trajectories, hit/miss counts and paired classes. Provide all six traces for table 1, trial 300 as the named sample. Human inspection remains pending until documented. |

These are scripted searchers with simulated delays and reused timings. Live agents, model behavior and new timing measurements are outside scope. Empirical validity NOT RUN. S25 and other devices NOT VALIDATED. Next unrun test is a fresh timing capture on a second CPU with the same rule and frozen thresholds.

AI participation by OpenAI ChatGPT (Codex, GPT-6), design and registration. No human validation. Editing and curation by direction only. Chad Holland directs the project and retains responsibility. Review level is direction only.
