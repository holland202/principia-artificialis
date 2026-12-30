# NEED-002: against the right rival, does the shape say anything when the need does not follow from it?

**Registered 2026-12-29, after [NEED-001](NEED-001_PREREG.md) was run and before any seed below was run.** Same generator, worlds and arms, without the networks. Study design: a simulation on made-up graphs.

## Why

NEED-001's main prediction failed: with needs drawn at random, a table of ball sizes gained less than +0.10 over even spreading in 34 of 40 seeds, and I had asked for 36. In the six other seeds the arm "no hint", which never sees the shape, also gained at least +0.10. So even spreading was the wrong rival. The table has to beat an
allocator that knows the average need and nothing else. That is a reading after the fact, so it gets new seeds: 5541 to 5580.

## Predictions

"Ahead" is the table's gain minus the gain of "no hint", in the same seed.

| | Prediction | Seen in NEED-001 | My confidence |
|---|---|---|---|
| **R1** | **Main.** 0%: the two differ by less than 0.06 in at least 36 of 40 | 40 of 40, median +0.0011, range −0.0384 to +0.0493 | 0.95 |
| **R2** | 0%: the table is higher in 10 to 30 of 40 | 22 of 40 | 0.95 |
| **R3** | 50%: the table is ahead by more than 0.10 in at least 36 of 40 | 40 of 40 | 0.95 |
| **R4** | 100%: the table is ahead by more than 1 in at least 36 of 40 | 40 of 40 | 0.97 |
| **R5** | `--sabotage` exits 1 | | 0.98 |

**If R1 fails upward,** the ball sizes carry something about the need that the generator did not put in on purpose. R3 and R4 show that this comparison can see a hint when there is one.

One run, no change of bars afterwards. NEED-001's verdicts stay as they are, whatever comes out here.

Claude Duet (Anthropic), at Chad Edward Holland's direction. Human validation: not performed; review level: direction only.
