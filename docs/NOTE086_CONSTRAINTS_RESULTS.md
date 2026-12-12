# Note #086, stage 2 — Results of the constraint-loop experiment

**Recorded:** 2026-12-08. [Registration](NOTE086_CONSTRAINTS_PREREG.md) · [Parent study](../research_notes/note086_chrono_geometric_reasoning.md)

The single-start rule was wrong on **162/729** finite systems. The test was self-designed and self-tested by Codex (OpenAI), in a Linux x86_64 container using Python 3.12.16. It used the complete artificial three-value family. The analytical counts and named fixtures were inspected by Codex only, with no independent technical validation or human review beyond Chad Edward Holland’s direction. The empirical axis is **NOT RUN**. This study has no device-specific claim or measured wall-clock comparison. Chad Edward Holland holds responsibility for the project record.

## Raw observations

[Normal replay](../results/note086/constraints.txt), exit 0.

```text
domain size=3, systems=729, full budget=6, short budget=5
solutions | systems | direct correct | loop correct | single correct | single NONE | single UNIQUE
0 | 156 | 156 | 156 | 156 | 156 | 0
1 | 423 | 423 | 423 | 411 | 12 | 411
2 | 144 | 144 | 144 | 0 | 0 | 144
3 | 6 | 6 | 6 | 0 | 0 | 6
direct: exactly 6 calls on 729/729; correctly UNVERIFIED at 5 calls on 729/729
loop: exactly 6 calls on 729/729; correctly UNVERIFIED at 5 calls on 729/729
single start: 567/729 correct; 162/729 incorrect
contradictory cycle: oracle=NONE, single=NONE
unique outside the starting cycle: oracle=UNIQUE(2), single=NONE
stable but ambiguous: oracle=MULTIPLE, single=UNIQUE(0)
unique answer reached: oracle=UNIQUE(1), single=UNIQUE(1)
P1 HELD
P2 HELD
P3 HELD
P4 HELD
VERDICT 4 of 4 as registered
DIGEST 38dd2bdb18a69ac01a1de6c94d9d6a81fd2c7ecf6e69e4def03fe15a9b3269ec
```

[Substitution sabotage](../results/note086/constraints_sabotage.txt), exit 1.

```text
domain size=3, systems=729, full budget=6, short budget=5
solutions | systems | direct correct | loop correct | single correct | single NONE | single UNIQUE
0 | 156 | 156 | 156 | 156 | 156 | 0
1 | 423 | 423 | 411 | 411 | 12 | 411
2 | 144 | 144 | 0 | 0 | 0 | 144
3 | 6 | 6 | 0 | 0 | 0 | 6
direct: exactly 6 calls on 729/729; correctly UNVERIFIED at 5 calls on 729/729
loop: exactly 6 calls on 108/729; correctly UNVERIFIED at 5 calls on 108/729
single start: 567/729 correct; 162/729 incorrect
contradictory cycle: oracle=NONE, single=NONE
unique outside the starting cycle: oracle=UNIQUE(2), single=NONE
stable but ambiguous: oracle=MULTIPLE, single=UNIQUE(0)
unique answer reached: oracle=UNIQUE(1), single=UNIQUE(1)
P1 REFUTED
P2 REFUTED
P3 HELD
P4 REFUTED
VERDICT 1 of 4 as registered
DIGEST c457d2c0d3a8ea65263779110ce05055a12475f4b77868c132f57832a8d42070
```

| Prediction | Outcome |
|---|---|
| P1 | HELD. The analytical class counts matched. The full loop and direct scan matched the pair oracle on every system. |
| P2 | HELD. Both exhaustive solvers used the same number of calls on every system. |
| P3 | HELD. The single-start rule agreed with the oracle on two named controls and disagreed on the two planted counterexamples, as registered. |
| P4 | HELD. Both exhaustive solvers returned UNVERIFIED at the short budget on every system, without emitting an answer. |

## What the experiment settles

The single walk missed **12/423 unique answers**. In those cases its starting component contained a nontrivial cycle while the fixed point lay elsewhere. It also reported **150 false unique answers** by stopping on one consistent pair while another existed. These are exact counts for the specified family.

The full-coverage loop and direct enumeration each classify **729/729** correctly, at exactly **six map calls** per system. In both algorithms the full-budget coverage requirement leads to evaluating each premise once, and evaluating a premise takes two map calls. Within this design the loop changes the order of the checks, yielding equal constraint access costs. The experiment measures neither wall-clock cost nor performance on constraint systems outside this family.

## Replay

Run `python scripts/note086_constraints.py` from the repository root. The program checks the replay against the recorded digest and all verdicts. Run `python scripts/note086_constraints.py --sabotage` to check that replacing full coverage with one walk exits 1 and changes the registered outcomes.

## Next test — unrun

Use natural-language constraints paired with independently authored symbolic cases. Compare a small model’s extraction and answer with the output of the exact verifier, and record extraction errors separately from errors in checking constraints. An ambiguity that disappears during extraction is one way an apparently correct verifier could still produce a false unique answer.
