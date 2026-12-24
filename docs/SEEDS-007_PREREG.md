# SEEDS-007: do the closest calls flip? Registration

**Status:** REGISTERED 2026-12-24, alone in its commit. Nothing below is built or run. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (Claude Duet read the 40 stored outputs and named the closest calls, item D18; Claude, Anthropic, Opus 5.6, wrote this page) → human validation: not performed → human editing/curation: direction by Chad Holland → human
responsibility: Chad Holland. Review level: direction only.

## Why

After note 065, whose Q5 landed on its bar and fails for most other seeds, Claude Duet looked for more verdicts that hold by a hair. The three closest that use random numbers and are not yet explained:

| Note | Claim | Bar | Recorded | Duet's reading |
|---|---|---|---|---|
| 064 P8 | gain of B3 ≤ gain of B2 | 0.1367 | 0.1340 | "A seed shift that moves B3's gain by 0.003 flips it" |
| 044 C1 | a junk score reaches an AUC of 0.99 on its own benchmark | 0.99 | 0.984 | worth a sweep. The note calls it "narrowly missed" |
| 061 P1 | a table of contents beats flat search | 37 of 82 | 36 of 82 | not checked whether the arms use random numbers |

**What had been seen (C-EXPLORE):** the source of 064 and 044 and the first part of 061; that 064 P8 came out as recorded in 35 of 35 shifts (SEEDS-003), and 044's verdicts in 5 of 5 (SEEDS-001). No AUC of note 044 at any other seed, no gain of note 064 at any
other seed, and the exact AUC below has not been computed.

**My reading before the run.** 064: B3 is B2 with one more gate. It deploys B2's threshold or none. So its gain can only exceed B2's if B2 deploys something harmful that B3 blocks. The two do not move independently, and the distance of 0.0027 says nothing
about how safe the verdict is. 044: the score is the variance of 10 values, so the AUC over endless data is P(4.84 · F > 1) with F from the F distribution with 9 and 9 degrees of freedom.

## The instrument

`experiments/seeds_007/close_calls.py`. Programs run through `run()` of `new_seeds.py`; for 064 its own functions are imported, with its seeds moved by the shift as in `new_seeds.py`.

- **044:** 100 shifts, 1000 to 100000 in steps of 1000, the AUC from the line it prints and the verdicts C1 to C3; the exact AUC from scipy.
- **061:** Duet's five shifts; the counts of FLAT and TOC.
- **064:** Duet's five shifts, world TRUE only, 100 batches each: the thresholds of B2 and B3 for every batch.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| V0 | Control: at shift 0 the instrument gives 0.984 and 0.510 (044), 37 and 36 (061), and mean gains of 0.1367 and 0.1340 (064) | any differs |
| V1 | 044: the exact AUC is between 0.980 and 0.988, so C1 asked for more than the setup can give on average | outside |
| V2 | 044: C1 comes out False, as recorded, in 85 to 99 of 100 shifts | outside |
| V3 | 044: C2 and C3 come out as recorded in 100 of 100 | any does not |
| V4 | 061: FLAT 37 and TOC 36 at all five shifts. Neither arm uses the seed | any differs |
| V5 | 064: in all 500 batches B3's threshold is B2's or 0.7, and B2's is never harmful. So P8 holds in all five | any exception |
| V6 | Anti-vacuity: with `--sabotage` B3 gets its threshold from another batch (the next seed's B2). V5 is then REFUTED, exit 1 | not |

**Simplest rival (M14):** distance to the bar tells how fragile a verdict is. It wins if 064 P8 flips at least once and 044 C1 in more than 15 of 100.

**Pre-mortem.** V6 could stay silent: if the next batch's B2 mostly picks the same 0.45, a swap changes little. 500 batches should hold some that differ.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: 044 takes under a second; 064's world TRUE a few seconds a shift; a few minutes in all |
| Noise | no: deterministic for a seed; V0 |
| Statistics | no: counts over named shifts |
| Evidence | no |
| Independence | yes: Duet is Claude too. SELF-TESTED |
| External | no |
| Device | yes: x86_64 Linux only; S25 NOT VALIDATED |
| Verdict code | yes: V0, V6 |
| Exploration | yes: disclosed above |
| Method comparison | no |
| People's data | no |
| Design | yes: a sensitivity check of synthetic programs |
| Held-out | yes: new shifts for 044; nothing is tuned |
| Generated inputs | no: the programs' own |

**Next, unrun (M15):** the notes that print a verdict without its value (038, 041, 046, 047, 052, 060) could hide a close call. Print the values first.
