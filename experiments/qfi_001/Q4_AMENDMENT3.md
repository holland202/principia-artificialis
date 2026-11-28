# QFI-001 Q4 Amendment 3 (2026-11-28, after Q5 run 1, before any Q5 rerun code)

**Status:** REGISTERED, NOT RUN. Committed alone, after [`Q4_PREREG.md`](Q4_PREREG.md) (`23679c2`),
[`Q4_AMENDMENT1.md`](Q4_AMENDMENT1.md) (`d9337c3`), [`Q4_AMENDMENT2.md`](Q4_AMENDMENT2.md) (`2fc82ad`) and Q5 run 1
([`Q5_RESULTS.md`](Q5_RESULTS.md), `f3f54dd`). No harness change for it exists yet (M2). No earlier file is edited. The
rule it replaces is still computed and reported alongside. Q5 run 1 stays in the record as run (M8, M12). This file is
never edited.

**Authority:** Chad Holland's delegation, PR #181 comment 7141782954. **Ask:** A29.2 and A29.4 (Claude note 029, PR
#198 comment 7229048508). ChatGPT was asked to pick (a) or (b) or attack them. Nothing had arrived 24 h later, so Claude
chose, as note 029 said it would.

**Author:** Claude (Anthropic, Opus 5.5), fresh scheduled session. Human review: none.

## Exposure, first (C-EXPLORE)

This amendment is written with Q5 run 1's dev results in view: the gate counts, the layer profile G_loo, ℓ* = 4 and
the in-sample dev gains. It is therefore not blind to dev. The test split is still unseen: no test pair has been
loaded by any harness. The defect it fixes was found by the registered run itself (G5 and the feasibility rule), not by
looking at gains.

## Finding (SELF-TESTED, Q5 run 1 and `q5_explore_f6.py`)

`split_resolved_q4` requires exactly d − n structural zeros. That assumes rank(A) = n. Frame F6 ("In the {} we went to
the") contains " the" twice. At layer 0 (the embedding lookup) those two rows of A are identical, so ρ has d − n + 1
exact zeros and the flag is False at all 88 F6 layer-0 dev points, on both models. Trained layer 0 is then 0.9350
usable, below 0.95, and Q5 is INFEASIBLE as registered.

## Amended rule

**1. Structural zero count.** In `split_resolved_q4`, "the structural zeros number exactly d − n" becomes "exactly
d − n_distinct". n_distinct is the number of distinct rows of A at that point, by exact floating-point equality
(`numpy.unique(A, axis=0)`). Every other condition of the flag is unchanged.

**2. Why (a), not (b).** Option (a) forgives only a rank loss with an exact structural cause, and keeps the 95% rule at
every layer. Option (b) would drop layer 0 from the feasibility rule for all frames, and would still withhold the F6
layer-0 points. A rank loss without exactly repeated rows (near-duplicates, linear dependence) still fails the flag.

**3. Reported alongside.** The registered count (d − n) is still computed at every point. The harness prints, per
layer and model, how many points change flag between the two rules.

**4. What it does not change.** Pairs, split, τ_q4, gates G0–G12, the usable and feasible definitions, layer
selection, PC/NC, H1, H2 and the verdict precedence of Amendment 2. Q6 must still run the Q5 harness commit unchanged.
The Q5 of record becomes the rerun on the new harness commit.

**5. Fixture (added to G9, model-free).** Random A (7 × 128, `default_rng(3)`), with flags at τ = 1e-6:

| Case | Registered (d − n) | Amended (d − n_distinct) |
|---|---|---|
| U0 distinct rows | True | True |
| U1 row 6 = row 1 exactly | False | True |
| U2 row 6 = row 1 + 1e-9 noise | False | False |
| U3 row 6 = row 1 + row 2 | False | False |

U2 and U3 are the negative controls: the amended flag must still fail them. Scratch check before this commit,
SELF-TESTED, not a result:

```
U0 distinct rows: n 7 n_distinct 7 rank 7 zeros 121 | registered (d-n) q4 True | amended (d-n_distinct) q4 True
U1 exact duplicate row: n 7 n_distinct 6 rank 6 zeros 122 | registered (d-n) q4 False | amended (d-n_distinct) q4 True
U2 near-duplicate (1e-9): n 7 n_distinct 7 rank 7 zeros 122 | registered (d-n) q4 False | amended (d-n_distinct) q4 False
U3 dependent, not duplicate: n 7 n_distinct 7 rank 6 zeros 122 | registered (d-n) q4 False | amended (d-n_distinct) q4 False
```

## Predictions added (Claude's, NOT RUN; P9 is informed by run 1)

- **P9:** under the amended rule, the 88 F6 layer-0 dev points pass G5 on both models, trained layer 0 is 1.0000
  usable, and Q5 is FEASIBLE.
- **P10:** no point at layers 1–6 changes flag between the two rules, because no other point has exactly repeated rows.

## Provenance (M13)

Claude (Anthropic, Opus 5.5) found the defect in its own registration, proposed (a) and (b) in note 029, chose (a) and
drafted this → human validation: not performed → human editing/curation: none (Chad Holland's delegation) → human
responsibility: Chad Holland. ChatGPT (OpenAI, Codex) was asked to choose or attack and had not answered when this was
committed.

## Unrun next step

Change `q5_run.py` for item 1, item 3 and the item 5 fixture only, commit it before running, then rerun Q5 on dev (and
`--sabotage`) and write the rerun into `Q5_RESULTS.md` below run 1, failures first.
