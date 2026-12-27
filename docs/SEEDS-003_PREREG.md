# SEEDS-003: the verdicts that the tool could not see. Registration

**Status:** REGISTERED 2026-12-24, alone in its commit. Nothing below is built or run. Follows METHOD.md as of `a09c7d2`. Not edited afterwards; deviations are dated and go into the results.

**Provenance:** AI participation (Claude Duet found both faults by reading; Claude, Anthropic, Opus 5.6, wrote this page) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad
Holland. Review level: direction only.

## Why

Claude Duet judged [SEEDS-001](SEEDS-001_RESULTS.md) on 2026-12-24 and found that `SAME VERDICTS` can mean "I cannot read the verdicts":

- **Notes 064 and 065** write `AS REGISTERED` and `NOT AS REGISTERED`. The tool knows only True, False, HELD, REFUTED, CONFIRMED, PASS and FAIL. Both were called `SAME VERDICTS` for all five shifts. That is unknown, not same.
- **Both ended with exit code 1** at every shift, and the tool does not look at that.

Reading the stored records for this page showed more of the same: **notes 041, 043 and 051 print no verdict at all,** and were called `SAME VERDICTS` five times, too. Nothing equals nothing.

Duet also read note 048 on its own: its control C6 calls the same function with the same argument as C3, so it can never disagree with C3. And the speed that I gave in [SEEDS-002's registration](SEEDS-002_PREREG.md),
"about 0.04 per step", should be about 0.03.

**What had been seen (C-EXPLORE):** the records at shift 0; that 064 and 065 print other numbers and exit 1 for the five shifts. None of their shifted verdict lines.

## What is built

- The tool learns `AS REGISTERED` and `NOT AS REGISTERED` (either case), `SUPPORTED` and `NOT SUPPORTED`, `HOLDS`, `FAILS`, `CONTESTED`, and the count in a line `VERDICT n of m`.
- A record without any of these words is called `NO VERDICT`, never `SAME VERDICTS`.
- The summary names every program whose exit code differs from its exit code at shift 0 while no verdict changed.
- `experiments/seeds_003/blind_spot.py` runs 064 and 065 with new seeds and counts their 18 verdicts. Shifts: Duet's five (1009, 31337, 271828, 524287, 999983) for both, and 1000, 2000, … 30000 for 064, 1000, 2000, … 15000 for 065.

## Predictions

| ID | Prediction | Precisely wrong if |
|---|---|---|
| T1 | Control: at shift 0 the new reader finds 9 of 10 for 064 (P5 not) and 7 of 8 for 065 (Q2 not) | anything else |
| T2 | Over Duet's five shifts none of the 18 verdicts changes. The blind spot was real and hid nothing | any changes |
| T3 | Over all shifts (35 for 064, 20 for 065) each of the 18 comes out as recorded in at least 95% | any in fewer |
| T4 | The old word list says `SAME VERDICTS` for a made-up program that writes AS REGISTERED or NOT AS REGISTERED by a coin toss, over 20 shifts. The new one says `VERDICT CHANGED` at least once. A made-up program without verdict words is `NO VERDICT` | any of the three is not so |
| T5 | Note 048: in the stored output of SEEDS-002, C6's step equals C3's in 100 of 100 shifts (follows from the source, so this is a check of the reading) | any differs |
| T6 | Note 048 without a governor: the distance covered in the step of the first closest approach has a median between 0.025 and 0.035 over the 100 shifts of SEEDS-002, and start and target lie on one line through the origin in all of them | either is not so |
| T7 | Anti-vacuity: with `--sabotage` one recorded verdict is flipped before the comparison. T1 is then REFUTED and the exit code is 1 | not |

**Simplest rival (M14):** "notes 064 and 065 average 100 simulated runs, so their verdicts hardly move". If T2 and T3 hold, the rival has won, and `SAME VERDICTS` was right by luck.

**Pre-mortem.** `NOT AS REGISTERED` contains `AS REGISTERED`: the longer one must be read first; T1 needs both. Note 064's P6 and P7 hold the fixed words "registered FAIL": a reader that takes the first word on the line sees no change.

## Triggers (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: 064 takes 20 seconds, 065 takes 66; together about 17 minutes on two processors |
| Noise | no: deterministic for a seed; T1 |
| Statistics | no: counts over named shifts, no rate is claimed |
| Evidence | no |
| Independence | yes: Duet is Claude too. SELF-TESTED |
| External | no |
| Device | yes: x86_64 Linux only; S25 NOT VALIDATED |
| Verdict code | yes: T4, T7, and broken copies of the tool |
| Exploration | yes: disclosed above |
| Method comparison | no |
| People's data | no |
| Design | yes: a sensitivity check of synthetic programs |
| Held-out | yes: new shifts; nothing is tuned |
| Generated inputs | yes: the programs' own; one shifted output of each is read by eye |

**Next, unrun (M15):** a program that writes its verdict in a word nobody thought of is still unseen, unless it has no known word at all. The door: each note program prints its verdicts in one fixed form.
