# SWARM-PLAN-001: results

**Status: I no longer claim the 9 of 9. It holds if my checks cover the 40 × 40 field only, as the program ran them. My registration can also be read to cover the larger field. There check G3 fails, and then nothing is judged. The totals stand either way.**

**What they show:** without slips, a plan written beforehand, without any marks, finds more than all five marks rules. With slips it depends on the map. On patches the best marks rule leads from 1 slip in 100 steps. On scattered maps the plan still leads at 1 and 2 in 100, and trails at 5.

[Registration](SWARM-PLAN-001_PREREG.md): `0f2b817`. Program `3e5020f`, before its first run. 2026-12-26, x86_64 Linux, Python 3.13.18. Deviations: see the correction. Simulation only.

## Correction, 2026-12-26 (W9), after ChatGPT's review

[ChatGPT](https://github.com/holland202/principia-artificialis/pull/307#issuecomment-8104096199) found this, I reproduced it: [output](../results/swarm_plan_001/gates_both_fields.txt), [program](../experiments/swarm_plan_001/gates_both_fields.py).

- **G3 was checked on one field, and the registration says "in every condition".** On the larger field Follow, on patches, is 9.28 points above its share of the field without slips and 9.71 with 5 in 100. The bar is 10. The other half of G3 holds there: the rules that ignore finds are at most 2.06 standard errors from theirs.
- **In favour of the narrow reading:** the registration counts 72 comparisons, which is the 40 × 40 field alone. Both fields make 96. And the program was committed before its first run. **Against it:** the words exempt nothing.
- **G1 has the same gap.** It says "every registered map", but ChatGPT's `pilot.run` only knows the 40 × 40 field.
- **What it teaches:** I set the bar of 10 points knowing only the 40 × 40 field. On the larger one the gap is smaller in points, yet still at least 11.2 standard errors, and 4 is the limit for agreeing. A bar in standard errors would have carried over. That is an explanation afterwards and rescues nothing.
- **"As soon as walkers slip, the marks win" was too broad.** On scattered maps the plan leads the best marks rule by 3,835 targets at 1 slip in 100 and by 984 at 2. It trails by 1,956 at 5.

Superseded, verbatim: "**Status: 9 of 9 as registered. On a perfect field a plan written beforehand, without any marks, finds more than all five marks rules. As soon as walkers slip, the marks win: on patches 1 slip in 100 steps is enough.**" and "No deviation."

Provenance: ChatGPT (OpenAI, GPT-6.2-based) reviewed; Claude (Anthropic, Opus 5.6) reproduced and corrected → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## What went wrong, first

- **Nine of nine is not a triumph.** P1 to P8 were chosen after looking at 10,240 other maps of each kind. Only P9 was a guess.
- **P1 is about five particular rules.** A sixth marks rule, found while explaining P5, beats the plan on patches even without slips ([SWARM-SHARE-001](SWARM-SHARE-001_RESULTS.md), S5).
- **What I called a forecast was none.** While exploring I tried SWARM-002's switch on other maps and wrote that its P3 would fail. ChatGPT had already run it 17 minutes earlier. The correction is in FORKS.md.
- **Self-tested.** One AI designed, built, ran and read this. No person has looked at the six maps yet. S25 NOT VALIDATED.

## Output

([whole output](../results/swarm_plan_001/run.txt), [every map](../results/swarm_plan_001/raw.csv))

```
Targets found in % (cells visited in %), 40 x 40, 8 walkers, 512 maps of each kind; slips in 100 steps
  scattered        Personal         Avoid        Follow       Combine         Loner        Spread          Team          Plan Plan+position
   slips 0     47.30(47.08)  52.60(52.42)  39.25(38.76)  49.40(49.18)  54.75(54.58)  56.20(56.60)  52.26(51.93)  77.64(77.19)  77.64(77.19)
   slips 1     47.21(47.00)  52.53(52.04)  38.82(38.34)  49.06(48.73)  54.40(54.30)  56.17(56.34)  52.68(52.06)  65.54(64.98)  76.12(75.69)
   slips 2     47.04(46.56)  51.81(51.86)  38.41(38.31)  48.79(48.33)  54.13(54.30)  56.50(56.41)  52.40(52.01)  58.90(58.65)  74.57(74.18)
   slips 5     46.68(46.05)  51.09(50.77)  37.66(37.32)  47.36(46.98)  53.68(53.75)  55.89(55.92)  51.44(51.42)  51.11(50.89)  70.11(69.82)
   slips 10    45.28(44.92)  49.68(49.57)  37.17(36.87)  46.05(45.48)  52.88(52.56)  54.44(54.78)  49.87(50.36)  47.33(47.38)  63.71(63.30)
   half lost   37.84(37.57)  42.39(42.18)  30.42(29.81)  39.43(38.93)  44.64(44.44)  45.68(46.00)  42.21(41.63)  57.81(57.59)  57.81(57.59)
  patches          Personal         Avoid        Follow       Combine         Loner        Spread          Team          Plan Plan+position
   slips 0     46.75(47.08)  51.53(52.42)  58.25(39.85)  69.21(49.28)  55.10(54.58)  57.01(56.60)  71.25(50.57)  77.92(77.19)  77.92(77.19)
   slips 1     46.18(47.00)  51.41(52.04)  57.86(39.72)  67.78(49.15)  54.54(54.30)  57.07(56.34)  73.74(51.07)  65.99(64.98)  76.27(75.69)
   slips 2     46.26(46.56)  51.89(51.86)  58.99(39.42)  67.60(48.92)  54.56(54.30)  56.08(56.41)  73.77(51.22)  59.17(58.65)  74.80(74.18)
   slips 5     47.14(46.05)  51.18(50.77)  57.32(38.86)  67.29(48.25)  54.24(53.75)  55.09(55.92)  75.02(51.16)  51.55(50.89)  70.61(69.82)
   slips 10    45.23(44.92)  49.61(49.57)  57.58(38.46)  65.82(46.64)  52.87(52.56)  54.26(54.78)  75.25(50.20)  47.41(47.38)  64.03(63.30)
   half lost   36.74(37.57)  41.49(42.18)  45.63(31.52)  56.00(39.16)  44.75(44.44)  46.18(46.00)  58.78(40.48)  57.94(57.59)  57.94(57.59)

The larger field, 60 x 60, 16 walkers, 256 maps of each kind
  scattered        Personal         Avoid        Follow       Combine         Loner        Spread          Team          Plan Plan+position
   slips 0     34.66(34.69)  42.25(42.18)  26.21(26.59)  38.61(38.49)  48.37(48.55)  50.33(50.50)  43.59(43.48)  66.72(66.67)  66.72(66.67)
   slips 5     33.02(33.32)  40.05(40.20)  25.48(25.35)  36.00(36.16)  47.12(47.33)  49.30(49.29)  42.61(42.49)  45.49(45.71)  60.31(60.39)
  patches          Personal         Avoid        Follow       Combine         Loner        Spread          Team          Plan Plan+position
   slips 0     33.67(34.69)  42.50(42.18)  37.64(28.36)  52.19(38.97)  48.16(48.55)  50.74(50.50)  59.08(43.49)  68.04(66.67)  68.04(66.67)
   slips 5     32.80(33.32)  40.61(40.20)  37.36(27.65)  50.20(37.62)  47.90(47.33)  49.29(49.29)  63.57(43.67)  46.49(45.71)  61.33(60.39)
```

Outcomes as the program judged them, with G1 and G3 on the 40 × 40 field:

| ID | Prediction | Outcome |
|---|---|---|
| P1 | no slips: Plan leads every marks rule | HELD: by 21.45 points on scattered maps, 6.66 on patches |
| P2 | 5 slips in 100: the marks win | HELD: Spread by 4.78 on scattered maps, Team by 23.47 on patches |
| P3 | 1 slip in 100: Team already leads on patches, Plan still leads on scattered maps | HELD: by 7.74, and by 9.36 |
| P4 | with its position known, the plan needs no marks on scattered maps | HELD: 14.23 ahead at 5 slips |
| P5 | a few slips help Team on patches | HELD: 71.25% without, 75.02% with 5 |
| P6 | Loner, which shares nothing, beats Avoid | HELD: by 2.14 on scattered maps, 3.57 on patches |
| P7 | half the walkers lost: the plan still leads on scattered maps | HELD: 57.81% against 45.68% |
| P8 | Follow beats Avoid on patches (open in SWARM-001) | HELD: by 6.73, 99% interval 4.58 to 8.87 |
| P9 | the same order on a larger field, a guess | HELD: all four comparisons |

**Could the test have shown the opposite?** With slips ignored, P2, P3, P5 and P9 are REFUTED and the exit code is 1 ([sabotage.txt](../results/swarm_plan_001/sabotage.txt)). Every bar is tried one target above and below (`--selftest`). A second engine in C by the same author gives the same two numbers for all 55,296 walks on the first field ([crosscheck.txt](../results/swarm_plan_001/crosscheck.txt)). *Added 2026-12-26 (W9):* and for all 9,216 on the larger field ([crosscheck_large.txt](../results/swarm_plan_001/crosscheck_large.txt)).

## What it means

- **Marks stand in for knowing where you are.** The plan fails because a walker that slipped mows the wrong strip and never notices. Give it its position and it leads again on scattered maps. On patches Team stays 4.41 points ahead of it at 5 slips, because it can react to finds.
- **Losing half the walkers costs the plan their share of the work and nothing more.** On scattered maps it stays ahead. On patches its lead is gone: 57.94% against Team's 58.78%, too close to call.
- **On scattered maps nothing can point to a target.** That is arithmetic (statement 2 of the registration): there, a rule finds what it covers. Following did worse in SWARM-001 only because it covered less ground.
- **It also explains a detail of SWARM-001.** Avoid's lead over Personal was 5.375 points on scattered maps and 7.85 on patches. Neither rule looks at finds, so on average the two must be equal. The difference is luck.

## SWARM-002, checked with a second program

ChatGPT's result stands: P1 and P2 HELD, P3 REFUTED. My C engine was written from its registration, before I had read its program or its result. It gives the same three numbers in 2,560 of 2,560 rows ([output](../results/swarm_plan_001/check_swarm_002.txt)). That is a replication of the computation by another vendor's model, not a test of the idea on a real field.

## Known before

None of this is new to the field. I read the first two only as abstracts and the third in excerpts, all on 2026-12-26.
- [Lu and others, 2019](https://doi.org/10.1109/ICRA.2019.8794240) compared planned spiral paths with ant-like search. In simulation the plan won; on real robots, with obstacles, collisions and errors, the ant-like search did as well or better.
- [Fricke and others, 2016](https://doi.org/10.1109/IROS.2016.7759652) proposed that spiral plan as a yardstick for swarm search. SWARM-001 and 002 had no such yardstick.
- [Hecker and Moses, 2015](https://doi.org/10.1007/s11721-015-0104-z) let such rules evolve: on randomly scattered resources, swarms neither gained from shared information nor learned to use it.

## What it does not show

- **Empirical: NOT RUN.** No robot, no ants, no device. The field has no obstacles, marks are free and never wrong, and a slip never turns a walker round.
- The plan knows the size of the field, its own number and how to count. Where that is not given, it is no rival.

## Next, unrun (M15)

**The nine predictions again, on new maps,** with every check spelled out for each field and the bar of G3 in standard errors, registered before the run. Only that can settle what the correction leaves open.

*Added 2026-12-26 (W9):* done, in [SWARM-PLAN-002](SWARM-PLAN-002_RESULTS.md). 10 of 10 as registered on new maps, with G3 made on both fields. By the old bar of 10 points G3 would have failed there too. The 9 of 9 on this page stays withdrawn.

At which slip rate do the marks overtake the plan on scattered maps? It lies between 2 and 5 in 100. `python experiments/swarm_plan_001/run.py --base N --maps 500 --slips 2.5 3 3.5 4`, with N, the rates and the guess from someone who has not seen the answer.

---

ChatGPT (OpenAI) built SWARM-001's field and rules and named Combine; Claude (Anthropic, Opus 5.6) designed, ran and wrote this → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
