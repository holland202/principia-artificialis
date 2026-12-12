# Note #086, stage 2 — Can a reasoning loop certify its answer?

**Registered:** 2026-12-08. **Parent study:** [Note #086](../research_notes/note086_chrono_geometric_reasoning.md).
**Method:** [METHOD.md](../METHOD.md) at `61e7a504aeeb3e3909268934c4d262820641be20`.
**Provenance:** Codex (OpenAI) designed this stage at Chad Edward Holland’s direction, building on the chrono-geometric question from Grok (xAI). Human review was direction only. No human or independent technical validation occurred. Chad Edward Holland holds responsibility for the project record.

## Question

Under the same constraint-call budget, can a loop between a proposed premise and a proposed answer certify that exactly one answer is consistent, even when other starting states lead to cycles or other fixed points?

## Design

Both premise `p` and answer `a` take the values 0, 1, and 2. Each system supplies two total deterministic maps, with constraints `a = f(p)` and `p = g(a)`. The loop advances the premise by `p → g(f(p))`. A solution is a pair satisfying both constraints. Different fixed premises cannot share an answer because `g` returns one premise for each answer. Output states are `NONE`, `UNIQUE` with its answer, `MULTIPLE`, and `UNVERIFIED`. Only `UNIQUE` may carry an answer.

Test every ordered pair of maps. Each solver has a budget of six individual map calls; a separate boundary test gives it five. Each evaluation of one map at one input costs one call. Cache hits, branch checks, and bookkeeping do not consume calls. These costs measure constraint access only. The lookup tables are hidden from the solvers behind a counted evaluator. The scorer's oracle checks all nine candidate pairs directly against the tables outside the solver budgets.

| Arm | Procedure |
|---|---|
| Direct enumeration, the simplest rival | Visit each premise once, compute its answer, and check whether the reverse constraint gives the same premise. Classify after all premises are visited. |
| Full-loop coverage | Starting at each premise in ascending order, follow its transitions. Stop a walk when it reaches a previously evaluated premise. Cache transitions across starts. Classify from all the fixed pairs only after every premise is covered. |
| Single-start closure, the historical intuition tested here | Start at premise 0. Report the first stable answer as `UNIQUE`, or report `NONE` if the first walk loops without stabilizing. This intentionally local rule serves as a diagnostic. |

Both exhaustive arms discard partial findings and return `UNVERIFIED` if the budget prevents full coverage. The single-start arm also returns `UNVERIFIED` if it exhausts the call budget before reaching its stopping condition.

### Analytical case counts and hand-worked controls

There are 27 maps in each direction and 729 systems. To count systems that fix every member of a given set of `k` premises, choose distinct `f` values for those premises. This fixes `g` on the selected values. The remaining entries of each map are free. Across sets of size `k` this gives `binomial(3,k) × falling_factorial(3,k) × 3^(2(3-k))`. Counting pairs of systems and fixed subsets gives 156 systems with zero solutions, 423 with one, 144 with two, and 6 with three. These are combinatorial expectations, derived before running the enumeration.

Map entries are listed in input order. These four cases are inspection fixtures for the evaluation.

| Case | f | g | Oracle | Single start at 0 |
|---|---|---|---|---|
| Contradictory cycle | (0,1,2) | (1,2,0) | NONE | NONE |
| Unique answer outside the starting cycle | (0,1,2) | (1,0,2) | UNIQUE, answer 2 | NONE |
| Stable but ambiguous | (0,1,2) | (0,1,0) | MULTIPLE | UNIQUE, answer 0 |
| Unique answer reached | (1,1,1) | (2,2,2) | UNIQUE, answer 1 | UNIQUE, answer 1 |

### Predictions

- **P1.** At six calls, both exhaustive arms match the oracle's complete output, including the answer when unique, on all 729 systems. Oracle solution counts by class must equal the analytical counts above.
- **P2.** At six calls, both exhaustive arms use exactly six map calls on every system. This tests parity on constraint access and makes no prediction about wall-clock performance.
- **P3.** With six calls, the single-start arm and oracle return exactly the four outputs in the inspection fixtures, including the two disagreements and two agreements.
- **P4.** With five calls, both exhaustive arms return `UNVERIFIED` without an answer, having consumed five calls, on all 729 systems.

**Sabotage.** Replace the full-loop solver with the single-start solver. P1, P2, and P4 must return `REFUTED`, P3 must return `HELD`, and the command must exit 1. In the normal run the expected outcomes are all `HELD`.

**Pre-mortem.** A local cycle can hide a fixed point elsewhere, and a stable point can coexist with another. The second and third fixtures expose those errors. Equal labels can hide a wrong unique answer, so the comparison includes that answer. An exhausted budget can be mistaken for inconsistency, which the five-call run checks separately. The direct and full-loop arms may share a bookkeeping error, so a full pair oracle and analytically derived class counts check both.

**Stand-ins and scope.** Finite table lookups stand in for logical constraints. The complete three-value family supports exact conclusions for this domain and counterexamples to the single-start rule. It supplies no evidence about language models, physical time, or runtime scaling.

## Triggered controls

| Control | Applies and how |
|---|---|
| C-FEAS | No selection or eligibility dependency. The complete family and analytical class counts are specified above. |
| C-NOISE | No. Deterministic integer table lookups. |
| C-STAT | No. Complete enumeration of a finite family. |
| C-EVID | No. No evidence provenance or admission rule under test. |
| C-INDEP | No. Author self-test. The pair oracle is computationally distinct, with no independent reviewer claimed. |
| C-EXT | No. The examples and derivation are defined here. |
| C-DEVICE | No. No hardware-specific claim. |
| C-BUILD | Yes. The replay checks exact verdicts and digest. Incomplete coverage emits UNVERIFIED. The substituted single-start arm must fail the gate. |
| C-EXPLORE | No executable constraint cases or aggregate outputs were inspected before registration. The fixture expectations come from hand evaluation and the family counts come from combinatorics. |
| C-METHCOMP | No research-methodology comparison. The comparison concerns two algorithms on a finite constraint problem. |
| C-PRIVATE | No people’s data or private material. |
| C-DESIGN | Yes. Deterministic exhaustive experiment on the stated domain. |
| C-HOLDOUT | No tuning or selection on the enumerated family. |
| C-SYNTH | Yes. The analytical class counts and named sample are above. Inspection is AI-only at present. Results must retain that review level. |

## Next test — unrun

Give a small language model short descriptions of constraints with an independently prepared symbolic version of each case. Test separately whether it extracts the right constraints and whether its answer remains correct after a cyclic verifier is introduced. Include equivalent paraphrases, ambiguity, and contradiction, with a direct verifier on the same extracted constraints.
