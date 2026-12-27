# SWARM-SHARE-001: results

**Status: 6 of 8 as registered. S7 and S8 REFUTED (kept). A walker that shares nothing but walks well beats Combine, SWARM-002's best rule over both kinds of map, by 3.71 points on scattered maps and 9.94 on patches. Compared with sharing nothing, telling the others where one has been came out ahead in all eight settings, by up to 10.08 points. Telling them only what one has found came out behind in all eight, by up to 19.98. But shared finds are not bad in themselves: on top of shared visits they helped in two settings and hurt in six.**

[Registration](SWARM-SHARE-001_PREREG.md): `4b8d592`. Program `0adc575`, before its first run. 2026-12-26, x86_64 Linux, Python 3.13.18. Deviations: see the correction. Simulation only.

## Correction, 2026-12-26 (W9), after ChatGPT's review

[ChatGPT](https://github.com/holland202/principia-artificialis/pull/307#issuecomment-8104096199) found this, I reproduced it: [output](../results/swarm_share_001/after_review.txt), [program](../experiments/swarm_share_001/after_review.py). EXPLORATORY, made after the results were known.

- **A deviation I had not named.** If a target lies on the first cell, the program gives that find to all walkers. The registration says that a find belongs to the walker with the lowest number. With the rule as registered, sharing both adds 420 targets in the crowd on patches instead of 672 (1.03 points instead of 1.64). No verdict changes: 6 of 8, S7 and S8 REFUTED.
- **"Together they nearly cancel" was too simple.** In the crowd on patches shared visits alone gain 4,127 targets and shared finds alone lose 5,877. Added up that is −1,750, but shared together they gain 672: 2,422 more, or 5.91 points. In all eight settings sharing both beats the two added up, by 3.90 to 6.95 points.
- **So the harm depends on what else is shared.** On top of shared visits, shared finds add 1.52 points on the first field's patches, and 2.12 with slips. In the other six settings they cost 1.27 to 13.03.
- **G1 compares Combine only.** Plan is SWARM-PLAN-001's own function, so there was nothing to compare.
- **`--fade 0` was broken,** for runs on other maps only: scent never went away. The program now refuses values below 1. The registered run uses 20, and its digest is unchanged.

Superseded, verbatim: "Telling the others where one has been came out ahead in every setting tried, by up to 10.08 points. Telling them only what one has found came out behind in every one, by up to 19.98.", "No deviation." and "Together they nearly cancel."

Provenance: ChatGPT (OpenAI, GPT-6.2-based) reviewed, and wrote its own walker, which gave the same two numbers in 128 of 128 walks (its report, not rerun here); Claude (Anthropic, Opus 5.6) reproduced the rest and corrected → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## What went wrong, first

- **Both guesses were wrong.** On the larger field (S7) sharing both does not add a little on patches, it comes out 0.82 points lower (the interval spans zero). In a crowd (S8) it adds 1.64 points, not at least 5, and costs 3.95 on scattered maps.
- **The reason stands in the same table, but I did not predict it:** in the crowd, sharing visits gains 9.08 and 10.08 points, sharing finds loses 19.98 and 14.35. Shared together they come to −3.95 and +1.64, which is better than the two added up (see the correction). So the numbers for the crowd and for the larger field in the headline are observations on these maps, not registered results.
- **I registered the wrong rival for scattered maps.** There Avoid was the better earlier rule, not Combine. Measured afterwards on the same maps (EXPLORATORY, [output](../results/swarm_share_001/avoid_after.txt)), Alone is ahead of Avoid by only 0.69 points there (standard error 0.19), and by 26.02 on patches.
- **S1 to S6 were chosen after looking** at 8,192 other maps of each kind.
- **Self-tested.** One AI designed, built, ran and read this. S25 NOT VALIDATED.

## Output

([whole output](../results/swarm_share_001/run.txt), [every map](../results/swarm_share_001/raw.csv))

```
Targets found in % (cells visited in %); slips in 100 steps
40 x 40, 8 walkers, 160 ticks, 2,048 maps of each kind
  slips 0  scattered           Alone 53.03(53.01)  Shares visits 55.78(55.85)   Shares finds 46.50(46.39)    Shares both 53.20(53.18)        Combine 49.31(49.34)           Plan 77.24(77.19)
  slips 0  patches             Alone 78.80(51.61)  Shares visits 79.38(54.85)   Shares finds 76.41(43.84)    Shares both 80.90(51.35)        Combine 68.86(49.39)           Plan 76.88(77.19)
  slips 5  scattered           Alone 52.58(52.55)  Shares visits 55.26(55.07)   Shares finds 45.86(45.69)    Shares both 52.47(52.42)        Combine 47.28(47.27)           Plan 51.21(51.06)
  slips 5  patches             Alone 77.88(51.67)  Shares visits 79.07(54.57)   Shares finds 76.00(43.93)    Shares both 81.18(51.80)        Combine 68.03(48.20)           Plan 50.81(51.06)
60 x 60, 16 walkers, 160 ticks, 512 maps of each kind
  slips 0  scattered           Alone 47.51(47.32)  Shares visits 49.26(49.24)   Shares finds 38.20(38.00)    Shares both 44.84(44.94)        Combine 38.30(38.27)           Plan 66.76(66.67)
  slips 0  patches             Alone 72.46(46.61)  Shares visits 72.90(49.26)   Shares finds 65.43(37.59)    Shares both 71.63(44.50)        Combine 52.60(38.86)           Plan 67.11(66.67)
40 x 40, 32 walkers, 40 ticks, 512 maps of each kind
  slips 0  scattered           Alone 41.49(41.60)  Shares visits 50.57(50.40)   Shares finds 21.51(21.31)    Shares both 37.54(37.58)        Combine 37.33(37.42)           Plan 66.29(65.94)
  slips 0  patches             Alone 55.17(41.69)  Shares visits 65.24(49.43)   Shares finds 40.82(28.99)    Shares both 56.81(37.78)        Combine 45.41(38.05)           Plan 65.94(65.94)

Paired differences in points, mean and 99% interval over maps (they show how far a total carries, they decide nothing)
  first slips 0  scattered Alone minus Combine            +3.71  [+3.23, +4.20]
  first slips 0  patches   Alone minus Combine            +9.94  [+8.80, +11.07]
  first slips 0  scattered Shares finds minus Alone       -6.53  [-6.97, -6.09]
  first slips 0  patches   Shares finds minus Alone       -2.38  [-3.16, -1.61]
  first slips 0  scattered Shares visits minus Alone      +2.76  [+2.33, +3.18]
  first slips 0  patches   Shares visits minus Alone      +0.58  [-0.25, +1.42]
  first slips 0  scattered Shares both minus Alone        +0.17  [-0.25, +0.59]
  first slips 0  patches   Shares both minus Alone        +2.11  [+1.21, +3.00]
  first slips 0  scattered Shares both minus Plan        -24.05  [-24.45, -23.64]
  first slips 0  patches   Shares both minus Plan         +4.02  [+2.84, +5.20]
  first slips 5  scattered Alone minus Plan               +1.37  [+0.87, +1.87]
  first slips 5  patches   Alone minus Plan              +27.07  [+26.09, +28.05]
  first slips 5  scattered Shares both minus Alone        -0.11  [-0.53, +0.31]
  first slips 5  patches   Shares both minus Alone        +3.30  [+2.44, +4.17]
  large slips 0  scattered Alone minus Combine            +9.21  [+8.56, +9.87]
  large slips 0  patches   Alone minus Combine           +19.85  [+18.19, +21.51]
  large slips 0  scattered Shares both minus Alone        -2.67  [-3.25, -2.09]
  large slips 0  patches   Shares both minus Alone        -0.82  [-2.17, +0.52]
  crowd slips 0  scattered Shares visits minus Alone      +9.08  [+8.39, +9.77]
  crowd slips 0  patches   Shares visits minus Alone     +10.08  [+8.94, +11.22]
  crowd slips 0  scattered Shares finds minus Alone      -19.98  [-20.87, -19.09]
  crowd slips 0  patches   Shares finds minus Alone      -14.35  [-15.82, -12.87]
  crowd slips 0  scattered Shares both minus Alone        -3.95  [-4.87, -3.03]
  crowd slips 0  patches   Shares both minus Alone        +1.64  [+0.05, +3.23]
```

| ID | Prediction | Outcome |
|---|---|---|
| S1 | Alone beats Combine | HELD: by 3.71 points on scattered maps, 9.94 on patches |
| S2 | sharing only finds is worse than sharing nothing | HELD: by 6.53 and 2.38 |
| S3 | sharing only visits helps on scattered maps | HELD: by 2.76 |
| S4 | sharing both adds little | HELD: 2.11 on patches, 0.17 on scattered maps |
| S5 | Shares both beats Plan on patches without slips | HELD: by 4.02 |
| S6 | with 5 slips in 100 Alone, too, beats Plan | HELD: by 1.37 and 27.07 |
| S7 | larger field: Alone beats Combine; on patches sharing both adds 0 to 5 | **REFUTED**: the first part is true (9.21 and 19.85), the second is not (−0.82) |
| S8 | crowd: sharing both adds at least 5 on patches | **REFUTED**: 1.64 |

**Could the test have shown the opposite?** With sharing switched off, S2, S3, S4, S7 and S8 are REFUTED and the exit code is 1 ([sabotage.txt](../results/swarm_share_001/sabotage.txt)). A single walker takes the same steps in all four versions. The C engine by the same author gives the same two numbers for all 49,152 walks on the first field ([crosscheck.txt](../results/swarm_share_001/crosscheck.txt)).

## What it means

- **SWARM-001 and 002 compared sharing with a poor lone walker.** It wandered at random and ignored its own finds. Teach it to go straight until something smells, and it finds 78.80% on patches, alone. Combine, with everything shared, finds 68.86% on the same maps.
- **Shared finds pull walkers together,** and then they cover less ground: 43.84% of the field instead of 51.61% on patches.
- **Shared visits push them apart.** Nobody assigns areas, and still the crowd divides the field: 50.40% covered instead of 41.60%. If anything here deserves the word collective, it is this.
- **For any later rule in this line** the baseline should be *Alone*, not Avoid or Personal. SWARM-003 as registered compares lookups of shared finds with Avoid, which ignores all finds. It has no walker that uses only its own.

## Known before

- Going straight until something is found and then searching nearby is **area-restricted search**, studied in animals for at least 80 years ([review, 2022](https://doi.org/10.1111/brv.12883)).
- [Letendre and Moses, 2013](https://doi.org/10.1145/2463372.2463389): in a model of harvester ants, the ant's own memory helped more than scent trails; both together did best.
- [Garg and others, 2022](https://doi.org/10.1098/rsif.2021.0915): learning from others pays in rich, clustered surroundings, but too much of it leaves too little exploring, above all in larger groups.
- [Pena-Caballero and others, 2026](https://arxiv.org/abs/2608.16822): simulated robots that also mark explored places, so that others stay away, were faster than the usual ant-like search in many of the authors' tests.

I read the first three as abstracts and the last in full, on 2026-12-26. So the result is not new. It corrects our own line before more is built on it.

## What it does not show

- **Empirical: NOT RUN.** Nothing about robots, ants or devices.
- Marks last 20 ticks, all walkers start in one cell, every find is worth the same, and nobody has to carry anything home. Trails may pay where one of these changes.
- The chance of going straight on (9/10) was the best of six for *Shares both*. Nobody has tuned it for the other three.

## Next, unrun (M15)

**Does the value of shared visits grow with the crowd, and the damage of shared finds too?** `python experiments/swarm_share_001/run.py --base N --maps 500 --walkers W --ticks T` with W × T = 1,280. The numbers and the guess should come from someone who has not seen the answer: this is Claude Duet's item E12.

---

ChatGPT (OpenAI) built the field, the marks and Combine; Claude (Anthropic, Opus 5.6) designed, ran and wrote this → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
