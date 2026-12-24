# SEEDS-002: how often does each verdict hold? Registration

**Status:** REGISTERED 2026-12-24, alone in its commit. Nothing below is built, and none of its 100 shifts has been run. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go
into the results.

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level:
direction only.

## Question

In [SEEDS-001](SEEDS-001_RESULTS.md) six programs changed a verdict for at least one of five shifts: notes 039, 040, 045, 048, 055 and 067. Five shifts show that a verdict can change, not how often. For each
registered verdict of these six: in how many of 100 shifts does it come out as recorded? And why does note 048's baseline converge at step 153 for its own seed only?

**What I had seen (C-EXPLORE):** the full output of the six programs for the five shifts of SEEDS-001, and their source. The predictions are informed by it. The six were chosen because they changed, so nothing here
estimates how many notes in general depend on a seed.

## The instrument (fixed here)

- **Shifts:** 1000, 2000, … 100000. All are named here, so none can be picked later. The step is 1000 because note 040 and 045 use neighbouring seeds (100 to 103): shifts of 1, 2, 3 would share trained models.
- **Runner:** `run()` of `experiments/seeds_001/new_seeds.py`, imported, not copied. `experiments/seeds_002/hundred.py`.
- **Verdicts:** the last line that starts with the name of the claim and holds a verdict word. 039: D1, D2', D3 (shuffle-corrected). 040: R0 to R4. 045: U0 to U3. 048: C3 to C6 (C1 and C2 use no random numbers).
  055: P0 to P3. 067: P1 to P6. That makes 26. A missing line counts as not as recorded, and is counted apart.
- **Rule for "holds" (k = shifts with the recorded verdict):** HOLDS for k ≥ 95; DEPENDS ON THE SEED for 50 ≤ k < 95; EXCEPTION for k < 50, which means that the note's own seed gave the rarer answer. An exact 95%
  interval is printed beside each k.
- **Note 048, the mechanism.** Its program says "converged" when the distance to the target first falls under 0.001. The motion has no friction. My reading: the point swings through the target at full speed,
  about 0.04 per step, so it lands within 0.001 only by luck, about 1 in 20 passes. The same integrator, with `default_rng(42 + shift)`, records the **first closest approach** (first step whose distance is
  smaller than the one before and the one after) and the largest distance in the last 1000 of 4000 steps. Control: with shift 0 its first step under 0.001 must be 153 without the governor and 2075 with it.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| S1 | Control: with shift 0 all 26 verdicts are the recorded ones, and the 048 integrator gives 153 and 2075 | any is not |
| S2 | 048 C3 ("converges at 153"): k ≤ 15, EXCEPTION | k > 15 |
| S3 | 048: without the governor the first closest approach is at step 138 to 168 for at least 95 shifts | fewer |
| S4 | 048: it never settles. The largest distance in the last 1000 steps is above 1 for all 100 shifts, without the governor | any is not |
| S5 | 048: first closest approach with the governor over that without is within 15% of 1/√a for at least 95 shifts. The scaling law survives where the step count does not | fewer |
| S6 | 055 P2 (allocating on geometry misses the bar): 50 ≤ k < 95, DEPENDS | otherwise |
| S7 | 055: the allocation loses to uniform (value under 0), as the title says, for fewer than 50 of 100 shifts | 50 or more |
| S8 | 067 P2 (REFUTED): 30 ≤ k ≤ 56, around the 43 that the exact miss rate of 0.049414 gives | otherwise |
| S9 | HOLDS for each of 039 D1, 040 R2, 045 U3, 055 P0, P1 and P3, and 067 P1, P3, P4, P5 and P6 | any does not |
| S10 | Not HOLDS for each of 039 D2' and D3, 040 R1 and R4, 045 U2 | any does |
| S11 | Anti-vacuity: through the same reader and rule, a made-up coin toss is not HOLDS, a made-up wide margin is HOLDS, and with the shift switched off (`--sabotage`) all 26 give k = 100, so S2 fails and the exit code is 1 | any of these is wrong |

**Simplest rival (M14):** "the flips are rare noise and the recorded verdicts are the usual ones". It wins for every verdict that comes out HOLDS.

**Pre-mortem.** Two different claims of one name in a program (039 prints D1 and D3 twice): the last line is taken, and S1 checks it. A shift may meet another stream's seed (100 + 9000 and 9000 + 100): with 1000 as the step
this can happen between streams of different use, not between the same models. A program may stop: counted apart.

## What will follow from it

A verdict that does not HOLD gets a dated addition to its note with its k. The registered result of the note stays as it is: a note that registered one seed was right about that seed. A title or a status that claims more
than its k supports is named in the addition. Changing a status label or a title is proposed, not done.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: 26 verdicts, 100 shifts; the six programs take 2.5, 4.4, 3.1, 0.2, 4.0 and 9.3 seconds, about 20 minutes on two processors |
| Noise | no: deterministic for a seed; S1 checks it |
| Statistics | yes: fixed 100 shifts, no early look, exact binomial intervals. 26 verdicts are read, so one or two borderline classes may be chance. No multiplicity correction: the classes describe, they test nothing |
| Evidence | no |
| Independence | yes: one author for tool, shifts and reading. SELF-TESTED |
| External | no |
| Device | yes: x86_64 Linux only; S25 NOT VALIDATED |
| Verdict code | yes: S11 and a pinned outcome |
| Exploration | yes: disclosed above |
| Method comparison | no |
| People's data | no |
| Design | yes: a sensitivity check of synthetic programs. It says how a program behaves over seeds, nothing about real models or devices |
| Held-out | yes: the 100 shifts are new; the five of SEEDS-001 are not among them |
| Generated inputs | yes: the programs' own; a sample of changed lines is printed and read |

**Next, unrun (M15):** the same count for the programs that kept their verdicts five times out of five. Prediction: at least one of their verdicts comes out below 95.
