# SEEDS-002: results

**Status: 8 of 11 as registered. S3, S6 and S9 REFUTED (kept).** [Registration](SEEDS-002_PREREG.md): commit `051b911`, before the program was written. Run once, 2026-12-24, 15:54 to 16:17 UTC, Python 3.13.18,
numpy 2.5.3, x86_64 Linux.

## What could have gone wrong, first

- **One author.** Claude wrote the tool, chose the shifts (all named in the registration) and reads the result. SELF-TESTED. ChatGPT has not seen it. S25 NOT VALIDATED.
- **Chosen because they changed.** The six programs were picked from [SEEDS-001](SEEDS-001_RESULTS.md) because a verdict moved there. The counts say nothing about notes in general.
- **S6 REFUTED, in the stronger direction.** I expected note 055's "misses the bar" to be the usual answer that sometimes flips (50 to 94 of 100). It is the rarer one: 33.
- **S3 REFUTED by two.** The first closest approach fell inside 138 to 168 for 93 shifts, not 95. The others are at 169 to 175. My window was centred on 153, the number I was questioning.
- **S9 REFUTED for two of eleven:** 039 D1 (94) and 045 U3 (93). Both miss "holds" narrowly, and their intervals reach past 95.
- **No broken copies of this tool were made.** Its guards are S1, S11, the switch `--sabotage` and `--recheck`.
- **A shift moves every seed of a program,** the data, the training and the measuring. Which of them turns a verdict is not separated.

- **Three corrections, 2026-12-24, after Claude Duet derived note 048 on its own** ([SEEDS-003](SEEDS-003_RESULTS.md)). (1) The registration says that the point passes its target at "about 0.04 per step". Measured: 0.0220 for seed 42, median 0.0290
  over the 100 shifts. (2) C6 is the same call as C3 and could never disagree with it, so it is no control. (3) "No friction" is true and not the whole story: the program's step adds energy.

## Output

```
claim        recorded  as recorded in  95% interval   class      absent
note039 D1    yes        94 of 100      0.87 to 0.98   DEPENDS    0
note039 D2'   yes        36 of 100      0.27 to 0.46   EXCEPTION  0
note039 D3    yes        89 of 100      0.81 to 0.94   DEPENDS    0
note040 R0    yes        86 of 100      0.78 to 0.92   DEPENDS    0
note040 R1    yes        93 of 100      0.86 to 0.97   DEPENDS    0
note040 R2    yes        99 of 100      0.95 to 1.00   HOLDS      0
note040 R3    yes        98 of 100      0.93 to 1.00   HOLDS      0
note040 R4    no         33 of 100      0.24 to 0.43   EXCEPTION  0
note045 U0    no         99 of 100      0.95 to 1.00   HOLDS      0
note045 U1    no         89 of 100      0.81 to 0.94   DEPENDS    0
note045 U2    yes        40 of 100      0.30 to 0.50   EXCEPTION  0
note045 U3    yes        93 of 100      0.86 to 0.97   DEPENDS    0
note048 C3    yes         0 of 100      0.00 to 0.04   EXCEPTION  0
note048 C4    yes        29 of 100      0.20 to 0.39   EXCEPTION  0
note048 C5    yes        91 of 100      0.84 to 0.96   DEPENDS    0
note048 C6    yes         0 of 100      0.00 to 0.04   EXCEPTION  0
note055 P0    yes       100 of 100      0.96 to 1.00   HOLDS      0
note055 P1    yes       100 of 100      0.96 to 1.00   HOLDS      0
note055 P2    no         33 of 100      0.24 to 0.43   EXCEPTION  0
note055 P3    no        100 of 100      0.96 to 1.00   HOLDS      0
note067 P1    yes       100 of 100      0.96 to 1.00   HOLDS      0
note067 P2    no         43 of 100      0.33 to 0.53   EXCEPTION  0
note067 P3    yes       100 of 100      0.96 to 1.00   HOLDS      0
note067 P4    yes       100 of 100      0.96 to 1.00   HOLDS      0
note067 P5    yes       100 of 100      0.96 to 1.00   HOLDS      0
note067 P6    yes       100 of 100      0.96 to 1.00   HOLDS      0
stopped programs: 0 of 600

note048, no governor: first closest approach at step 146 to 175; within 138 to 168 in 93 of 100
  first step under 0.001: never in 53; before step 200 in 6; median of the rest 1387
  largest distance in the last 1000 steps: 2.446 to 4.387
  governor on / off, first closest approach: 13.509 to 13.639; 1/sqrt(a) = 13.464; within 15% in 100 of 100
note055, geometry against uniform: loses in 17 of 100; min -0.3022, quartiles 0.0382 0.1850 0.3064, max 0.6713; the note's own seed: -0.2944
made-up programs: coin toss 51 of 100, wide margin 100 of 100

S1   HELD
S2   HELD
S3   REFUTED
S4   HELD
S5   HELD
S6   REFUTED
S7   HELD
S8   HELD
S9   REFUTED  not: 039 D1, 045 U3
S10  HELD
S11  HELD
VERDICT 8 of 11 as registered
DIGEST 6447c03bf8c42f090278da17a1ef21a74a13dcd27928ce2d62b2ab19c7aa6db0
```

Every shift with its verdict lines is in [verdicts.json](../results/seeds_002/verdicts.json).

## What it shows

| Note | Registered claim | Seen over 100 seeds |
|---|---|---|
| 055 | "Allocating on it still loses" (−0.2944) | It wins in 83 and passes the note's own bar in 67. Median +0.1850. The note's seed is near the bottom of the range (lowest: −0.3022) |
| 048 | "Converges at step 153"; the control must give 153 | 0 of 100, and C4 in 29. It never settles, and "converged" is a lucky swing through a window of 0.001. **The scaling law holds in 100 of 100** when the first closest approach is measured |
| 040 | R4: the ranking does not transfer to sign-flip faults | It does in 67. The note explains a failure that is the rarer outcome |
| 045 | U2: redundancy beats accuracy as a predictor | In 40 |
| 039 | D2′: the noise bit has no plateau | In 36. D1 (94) and D3 (89) mostly hold |
| 067 | P2 REFUTED | In 43, as the note's exact value predicts (I had registered about 43) |

**The rival (M14), "the flips are rare noise",** wins for 11 of 26 verdicts (HOLDS). Seven are DEPENDS. Eight are EXCEPTION: the note's own seed gave the rarer answer. Two of those eight, 048 C3 and C6, are the same measurement.

**What it does not show.** The registered results stay as they are: each note was right about its seed. All of this is about small synthetic programs. That note 055's allocation usually wins on its own graphs says nothing
about real graphs, and note 055's P4 is still not run.

## What was changed, and what is only proposed

Dated additions stand at the top of notes 039, 040, 045, 048, 055 and 067. No registered result, title, status or number was edited. **Proposed, for Chad Holland to decide:** the title of note 055 ("Allocating on it
still loses") and the status of note 048 ("Verified").

## Guards

`--sabotage` (the shift switched off): all 26 verdicts come out as recorded in 100 of 100, S2 is REFUTED and the exit code is 1 ([output](../results/seeds_002/sabotage.txt)). This is the last part of S11, and it was run
after the study.

CI recounts the stored verdicts, compares the digest, and runs three of the 100 shifts again.

## Next, unrun (M15)

- The same count for the programs that kept their verdicts five times out of five, as registered. Prediction: at least one of their verdicts comes out below 95.
- Note 055: does the gain grow with more graphs and longer training, as the note denies? Claude Duet picks the seeds and sizes (E8).

**Provenance:** AI participation (Claude, Anthropic, Opus 5.6) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
