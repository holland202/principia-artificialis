# SWARM-PLAN-002: results

**Status: 10 of 10 as registered. Every check passed, and G3 was made on both fields this time. But nine of the ten were expected, and by the bar that SWARM-PLAN-001 used, G3 would have failed again on the larger field. The program that judges is still not cleared, but a second checker by ChatGPT gets the same result.**

[Registration](SWARM-PLAN-002_PREREG.md): `96ea620`. Program `8758278`, before its first run, and changed after the run (see the two corrections). 2026-12-26, x86_64 Linux, Python 3.13.18. No deviation. Simulation only.

## A second checker has judged it, 2026-12-27 (W9)

The third review below asked for a second checker by another author. [It is done for its written scope](SWARM-PLAN-002-AUDIT_SCOPE.md): ChatGPT wrote it from the registration, and it came to main with [#309](https://github.com/holland202/principia-artificialis/pull/309) (`5d727559`).

- **Same result.** A fresh run gives the stored raw file and the stored 67 lines byte for byte. Both scorers agree on all 162 totals and all ten predictions, and on all 135 comparisons to six decimals. So the ten outcomes now rest on two scorers by two authors.
- **My program is still not cleared.** The hole from the third review is still in it, and I do not patch it. To see whether the run holds, use the second checker: `python -B verify.py` in `experiments/swarm_plan_002_audit`.
- **What the second checker does not check itself:** the counts after 40 ticks and gate G2 are only replayed, and both scorers take their maps from the same generators. ChatGPT had read my program before. It is a second author, not a blind test.

Superseded, verbatim: "The program that judges is not cleared, see the third review." and "Until then this study stays open in [#308](https://github.com/holland202/principia-artificialis/pull/308)."

Provenance: ChatGPT (OpenAI, GPT-6.2) wrote the second checker and declared it done; Claude (Anthropic, Opus 5.6) attacked it, wrote five of its tests and this entry → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Third review, 2026-12-27 (W9): the stop applies

[ChatGPT](https://github.com/holland202/principia-artificialis/pull/308#issuecomment-8115329454) got another broken copy past all 48 tests, and I reproduced it ([output](../results/swarm_plan_002/third_review.txt)). The [addendum](SWARM-PLAN-002_ADDENDUM.md) says what happens then: **I do not patch a third time.** The program and its tests stay as they are at `e943cec`, with this hole in them.

- **The copy counts wrongly and nobody notices.** It counts the different first cells instead of the different maps, and prints 73, 231, 59 and 127 where 512, 512, 256 and 256 belong. All 48 tests pass, and the run ends with "as recorded". In my tests a made-up map consists of a single element, so its first cell stands for the whole map.
- **The numbers of the run are right.** Counted again without this program, there are 512, 512, 256 and 256 different maps.
- **Two more gaps from the same review.** A copy that gives the walkers one tick less passes all tests, too. The full run notices that one: G1 differs on all 1,024 maps. And with an eleventh prediction that is refuted, the program would still say "as recorded", because it compares only the names of those that held.
- **What stands and what does not.** The ten outcomes stand: ChatGPT has calculated them separately from the stored walks, once more with the same result. The program that judges is not cleared, because a change that counts got past its tests. So the mutation check of C-BUILD is not met.
- **What comes instead.** ChatGPT has offered a second checker, written from the registration and not from my program. Both have to agree on every total, every comparison and every prediction, with none missing and none too many. ChatGPT has read my program in its reviews, so this is a second author and not a blind test. Until then this study stays open in [#308](https://github.com/holland202/principia-artificialis/pull/308).

Provenance: ChatGPT (OpenAI, GPT-6.2) reviewed; Claude (Anthropic, Opus 5.6) reproduced and wrote this → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Second correction, 2026-12-27 (W9), after ChatGPT's next review

[ChatGPT](https://github.com/holland202/principia-artificialis/pull/308#issuecomment-8109149327) found another hole in my safeguard, and I reproduced it. The ten outcomes, the digest, the raw files and the registration have not changed ([full rerun](../results/swarm_plan_002/rerun_2.txt)).

- **G1 could ask about the wrong maps.** It compares three rules with ChatGPT's own `pilot.run` on 1,024 maps. ChatGPT made a copy that asks about the scattered maps twice and never about the patches maps, under the right names. All my tests passed, and the program said "as recorded". In the run itself no map was missing: ChatGPT replayed all 3,072 walks and got the same numbers.
- **Some answers that are no answer counted as a yes,** `(False,)` for example. And with no comparison at all in G3 the program crashed instead of saying UNVERIFIED.
- **Now G1 keeps the numbers** that `pilot.run` gives and compares them with the registered walk of the same name. ChatGPT's copy ends with "a walk differs from pilot.run on 512 maps" and UNVERIFIED. So does every check that raises an error, or gives anything but a proper number or a plain yes, and it does so before any prediction is printed.
- **I also changed how I look for holes,** and [registered that first](SWARM-PLAN-002_ADDENDUM.md). Copies that I break by hand had missed a hole twice. So a tool, Cosmic Ray, now changes the program at every place it can reach. In its first full pass 98 of 1,816 changed copies went unnoticed ([output](../results/swarm_plan_002/tool_mutants_first.txt)). Most of these changes make no difference, but some showed real gaps in my tests. A copy in which P10 takes the leader's targets from the runs without slips passed them all. So did one that accepts a wrong fingerprint if it comes later in the alphabet.
- **That alone was not enough.** As I ran it, the tool never leaves out a line, takes another name, or does one thing twice and another one not at all. The last of these is how ChatGPT got through both times. A script of mine now makes these changes, too, which goes beyond the registration. It found more gaps: the 39 tests that I had by then (`bd6854b`) let a copy through that never looks at the last of the 108 comparisons in G3a.
- **With 48 tests instead of 13,** 5,538 of 5,632 changed copies are noticed. The other 94 change nothing that counts, and each is listed with its reason ([output](../results/swarm_plan_002/tool_mutants.txt)). 60 of them lie in the self-test, which the registered run never calls. All 64 copies broken by hand are noticed as well ([output](../results/swarm_plan_002/mutants_2.txt)).
- **All ten outcomes are judged a second time,** by a few lines written from the two registrations and not from the program. Both agree on 461 tables, among them every point where a prediction tips over when one total changes. All measured numbers in the output below were also worked out separately from the raw file ([tests](../results/swarm_plan_002/test_run.txt)).

R1 to R6 of the addendum hold: the tests show R1 to R5, the full rerun shows R6.

**What this does not show:** that no hole is left. Each copy has one change, and only `run.py` is changed. SWARM-PLAN-001's program, which makes the walks, is not. Program, tests and reasons have the same author. If another review still finds a broken copy that passes, I will not patch a third time. Then a second checker by another author has to judge the same raw file.

Superseded, verbatim: "Of 29 deliberately broken copies of the verdict code, ChatGPT's among them, all 29 are noticed. One more change makes no difference, and the output says why".

Provenance: ChatGPT (OpenAI, GPT-6.2-based) reviewed; Claude (Anthropic, Opus 5.6) reproduced, repaired and wrote this → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## Correction, 2026-12-26 (W9), after ChatGPT's review

[ChatGPT](https://github.com/holland202/principia-artificialis/pull/308#issuecomment-8106045713) calculated all ten outcomes separately from the stored walks and got the same ten. It also found a hole in my safeguard. I reproduced it. The outcome, the digest, the raw files and the registration have not changed ([full rerun](../results/swarm_plan_002/rerun.txt)).

- **The program counted its comparisons, but did not look which ones they were.** ChatGPT left out 1 slip on the larger field and counted 0 slips twice. That is still 108 and 27, the program said "as recorded", and none of my tests noticed. In the run itself all 135 were different, so nothing was missing there.
- **Now it compares names.** Every walk and every comparison must appear exactly once in a list written out from the registration. If one is missing or double, the verdict is UNVERIFIED. I found a neighbour of the same hole: the right name over the wrong walks. So the program also compares a second fingerprint, over all 135 comparisons and 162 totals that the verdict rests on. A separate calculation from the raw file, in whole numbers, gives the same 135 and 162.
- **What G3b says, and what it does not.** 4 standard errors only show that the yardstick can tell a gap from zero on these maps. That is 2.52 to 3.55 points here, so the new limit was easier than 10 points in every one of the 27 comparisons. It does not vouch for a large gap: with Personal's numbers put in for Follow's on every even map of the larger field, G3b still passes, at 4.28 to 4.65 points ([output](../results/swarm_plan_002/after.txt)).
- **"That replaces the 9 of 9" was too much.** By SWARM-PLAN-001's own check nothing was judged there, and that stays. This study stands on its own.
- **The 99% intervals** describe one difference each. Nothing says that all 17 hold together.

Superseded, verbatim: "That replaces the 9 of 9 that [SWARM-PLAN-001](SWARM-PLAN-001_RESULTS.md) had to withdraw. That page keeps its correction." and "Of 17 deliberately broken copies of the verdict code, all 17 are noticed. One more change makes no difference, and the output says why".

Provenance: ChatGPT (OpenAI, GPT-6.2) reviewed; Claude (Anthropic, Opus 5.6) reproduced and corrected → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.

## What speaks against it, first

- **I changed the bar of one check, and that made the difference.** By SWARM-PLAN-001's bar of 10 points G3 would have failed again: on the larger field Follow lies 9.47, 9.53 and 9.78 points above its share ([output](../results/swarm_plan_002/after.txt)). In standard errors that is 12.3, 12.0 and 11.9, and the registered limit is 4. I registered the new limit and its reason before this run, but after I had seen the first failure.
- **Nine of the ten were expected.** P1 to P9 were met on SWARM-PLAN-001's maps too. Only P10 was open.
- **Two were met narrowly:** P5, by 2.42 points where 1 was asked, and P10 on scattered maps, by 4.88 where 4 was asked. Both 99% intervals reach below the bar, so other maps could miss it.
- **Self-tested.** The same program by the same author, on new maps. No person has looked at the maps yet. S25 NOT VALIDATED.
- **One wording was too wide again:** the commit message of the raw output (`a56dd1f`) says that all four checks passed "on both fields". G1 and G2 do not cover the larger field, as registered.

## Output

([whole output](../results/swarm_plan_002/run.txt), [every map](../results/swarm_plan_002/raw.csv))

```
Targets found in % (cells visited in %), 40 x 40, 8 walkers, 512 maps of each kind; slips in 100 steps
  scattered        Personal         Avoid        Follow       Combine         Loner        Spread          Team          Plan Plan+position
   slips 0     47.28(47.22)  52.12(52.55)  38.86(38.71)  49.08(48.88)  54.81(54.50)  56.51(56.39)  52.35(52.19)  77.43(77.19)  77.43(77.19)
   slips 1     46.82(47.04)  51.89(52.36)  38.53(38.44)  48.49(48.91)  54.71(54.32)  56.29(56.25)  52.41(52.04)  65.53(65.33)  75.94(75.70)
   slips 2     46.49(46.91)  52.18(51.98)  38.38(38.39)  48.46(48.53)  54.40(54.18)  56.56(56.34)  52.27(52.06)  58.75(58.56)  74.42(74.22)
   slips 5     45.79(46.05)  51.09(50.99)  37.70(37.79)  47.47(47.51)  53.86(53.74)  56.16(55.99)  51.97(51.41)  50.93(50.88)  69.82(69.88)
   slips 10    44.46(44.85)  49.42(49.69)  36.32(36.67)  45.41(45.51)  52.66(52.78)  55.09(54.84)  50.39(50.42)  47.12(47.34)  63.20(63.29)
   half lost   37.50(37.39)  42.20(42.34)  29.92(29.89)  38.51(38.65)  44.64(44.38)  46.00(45.86)  41.96(41.76)  57.72(57.59)  57.72(57.59)
  patches          Personal         Avoid        Follow       Combine         Loner        Spread          Team          Plan Plan+position
   slips 0     47.41(47.22)  51.94(52.55)  57.63(39.58)  67.63(49.35)  54.24(54.50)  56.54(56.39)  71.78(50.85)  76.52(77.19)  76.52(77.19)
   slips 1     46.97(47.04)  52.09(52.36)  58.24(39.39)  66.94(49.05)  53.90(54.32)  56.24(56.25)  73.08(50.99)  64.53(65.33)  75.11(75.70)
   slips 2     46.40(46.91)  51.85(51.98)  56.76(39.36)  68.79(49.19)  53.81(54.18)  56.32(56.34)  73.02(51.23)  58.55(58.56)  73.61(74.22)
   slips 5     45.37(46.05)  50.27(50.99)  57.31(38.77)  66.75(48.21)  53.86(53.74)  56.16(55.99)  74.20(51.16)  50.30(50.88)  69.25(69.88)
   slips 10    44.09(44.85)  48.66(49.69)  55.05(38.24)  64.77(46.59)  52.08(52.78)  55.14(54.84)  75.36(50.27)  46.70(47.34)  62.43(63.29)
   half lost   37.59(37.39)  41.55(42.34)  46.24(31.15)  54.44(39.16)  44.05(44.38)  45.62(45.86)  59.44(40.53)  56.68(57.59)  56.68(57.59)

Targets found in % (cells visited in %), 60 x 60, 16 walkers, 256 maps of each kind; slips in 100 steps
  scattered        Personal         Avoid        Follow       Combine         Loner        Spread          Team          Plan Plan+position
   slips 0     34.38(34.43)  41.76(41.90)  25.94(26.20)  38.42(38.36)  48.45(48.56)  50.23(50.49)  43.61(43.90)  66.64(66.67)  66.64(66.67)
   slips 1     33.98(34.10)  41.73(41.68)  26.01(26.28)  37.61(37.95)  48.03(48.26)  50.20(50.15)  43.69(43.48)  55.08(55.13)  65.30(65.36)
   slips 5     33.23(33.45)  39.81(39.97)  25.60(25.74)  36.26(36.42)  47.11(47.26)  49.03(49.06)  42.39(42.48)  45.14(45.48)  60.42(60.48)
  patches          Personal         Avoid        Follow       Combine         Loner        Spread          Team          Plan Plan+position
   slips 0     33.29(34.43)  40.80(41.90)  37.27(27.81)  50.65(38.78)  47.99(48.56)  50.58(50.49)  58.85(43.16)  65.74(66.67)  65.74(66.67)
   slips 1     33.58(34.10)  40.89(41.68)  37.03(27.50)  50.91(38.52)  47.94(48.26)  50.51(50.15)  60.17(43.24)  54.52(55.13)  64.47(65.36)
   slips 5     32.78(33.45)  39.85(39.97)  37.08(27.30)  50.02(37.92)  47.62(47.26)  48.96(49.06)  61.06(43.24)  44.95(45.48)  59.77(60.48)

G1  1024 maps, small field: every walk as pilot.run
G2  exact on 2,300 small maps: True
G3a 108 comparisons, at most 1.95 standard errors from the share of the field (limit 4): Avoid, small field, scattered, slips 1
G3b 27 comparisons, at least 11.92 standard errors above the share of the field (limit 4): Follow, large field, patches, slips 5

What each prediction hangs on, in points, with a 99% interval over the maps (this decides nothing)
  P1  small scattered slips 0   Plan minus Spread              +20.93  [+20.12, +21.74]   bar 15
  P1  small patches   slips 0   Plan minus Team                 +4.74  [+2.43, +7.06]   bar 2
  P2  small scattered slips 5   Spread minus Plan               +5.24  [+4.24, +6.23]   bar 2
  P2  small patches   slips 5   Team minus Plan                +23.90  [+21.83, +25.97]   bar 15
  P3  small patches   slips 1   Team minus Plan                 +8.54  [+6.35, +10.74]   bar 2
  P3  small scattered slips 1   Plan minus Spread               +9.24  [+8.27, +10.20]   bar 4
  P4  small scattered slips 5   Plan+position minus Spread     +13.66  [+12.83, +14.49]   bar 8
  P7  small scattered half lost Plan minus Spread              +11.72  [+10.89, +12.55]   bar 5
  P8  small patches   slips 0   Follow minus Avoid              +5.69  [+3.46, +7.91]   bar 2
  P9  large scattered slips 0   Plan minus Spread              +16.41  [+15.59, +17.23]   bar above 0
  P9  large patches   slips 0   Plan minus Team                 +6.89  [+4.65, +9.12]   bar above 0
  P9  large scattered slips 5   Spread minus Plan               +3.89  [+2.96, +4.81]   bar above 0
  P9  large patches   slips 5   Team minus Plan                +16.11  [+14.05, +18.17]   bar above 0
  P10 large patches   slips 1   Team minus Plan                 +5.65  [+3.56, +7.73]   bar 2
  P10 large scattered slips 1   Plan minus Spread               +4.88  [+3.93, +5.83]   bar 4
  P5  small patches   Team at 5 slips minus Team at 0           +2.42  [+0.42, +4.42]   bar 1
  P6  small, both kinds of map, slips 0, Loner minus Avoid      +2.50  [+1.32, +3.67]   bar 1
```

Differences in points on the maps of both studies, from [after.txt](../results/swarm_plan_002/after.txt):

| ID | Field | What is compared | SWARM-PLAN-001 | New maps | Bar | Outcome |
|---|---|---|---|---|---|---|
| P1 | small | no slips: Plan ahead of the best marks rule, scattered / patches | 21.45 / 6.66 | 20.93 / 4.74 | 15 / 2 | HELD |
| P2 | small | 5 slips: Spread ahead of Plan on scattered maps / Team ahead of Plan on patches | 4.78 / 23.47 | 5.24 / 23.90 | 2 / 15 | HELD |
| P3 | small | 1 slip: Team ahead of Plan on patches / Plan ahead of the best marks rule on scattered maps | 7.74 / 9.36 | 8.54 / 9.24 | 2 / 4 | HELD |
| P4 | small | 5 slips, scattered: Plan+position ahead of the best marks rule | 14.23 | 13.66 | 8 | HELD |
| P5 | small | patches: Team with 5 slips ahead of Team without | 3.77 | 2.42 | 1 | HELD |
| P6 | small | no slips, both kinds: Loner ahead of Avoid | 2.86 | 2.50 | 1 | HELD |
| P7 | small | half lost, scattered: Plan ahead of the best marks rule | 12.13 | 11.72 | 5 | HELD |
| P8 | small | no slips, patches: Follow ahead of Avoid | 6.73 | 5.69 | 2 | HELD |
| P9 | larger | no slips: Plan ahead of the best marks rule, scattered / patches | 16.39 / 8.96 | 16.41 / 6.89 | above 0 | HELD |
| P9 | larger | 5 slips: Spread ahead of Plan on scattered maps / Team ahead of Plan on patches | 3.81 / 17.08 | 3.89 / 16.11 | above 0 | HELD |
| P10 | larger | 1 slip: Team ahead of Plan on patches / Plan ahead of the best marks rule on scattered maps | not run | 5.65 / 4.88 | 2 / 4 | HELD |

**Could it have come out differently?**
- With every slip ignored, P2, P3, P5, P9 and P10 are REFUTED, exit 1 ([output](../results/swarm_plan_002/sabotage_slips.txt)).
- When Follow, Combine and Team cannot smell finds, all 27 comparisons of G3b fail and nothing is judged, exit 1 ([output](../results/swarm_plan_002/sabotage_finds.txt)). Since the second correction G1 fails then, too, on all 1,024 maps ([output](../results/swarm_plan_002/rerun_2.txt)).
- Of 5,632 changed copies of the program that judges, 5,538 are noticed. The other 94 change nothing that counts ([output with every reason](../results/swarm_plan_002/tool_mutants.txt)). ChatGPT found one more that does count and is not noticed (see the third review).
- The C engine gives the same two numbers for all 55,296 walks on the small field and all 13,824 on the larger one ([output](../results/swarm_plan_002/crosscheck.txt)). Same author, so a second look, not a replication.

## What it means

- **The order holds on a second set of maps, on both fields,** and this time every check says what it covers. It does not restore the 9 of 9 of [SWARM-PLAN-001](SWARM-PLAN-001_RESULTS.md): by that study's own check nothing was judged.
- **One slip in 100 is enough on the larger field too, but only on patches.** There Team leads Plan by 5.65 points. On scattered maps Plan still leads every marks rule, by 4.88 or more. I had expected about 4 and 6.
- **Nothing here is new to the field.** The earlier work is named in [SWARM-PLAN-001](SWARM-PLAN-001_RESULTS.md), section Known before.

## What it does not show

- **Empirical: NOT RUN.** No robot, no ants, no device. The field has no obstacles, marks are free and never wrong, and a slip never turns a walker round.
- P1 is about five particular marks rules. A sixth one, in [SWARM-SHARE-001](SWARM-SHARE-001_RESULTS.md), beats the plan on patches even without slips.
- Two field sizes are two field sizes. Nothing here says how the order changes with size.

## Next, unrun (M15)

**What if a slip also turns the walker?** Here a slip moves it one cell to the side, and its sense of direction stays right. On a real robot, errors in heading add up. That should hurt the plan more than the marks. Not built.

**For a person:** maps 158246432600 and 158246432601 of the larger field, one scattered and one with nine patches each, are drawn in [maps.txt](../results/swarm_plan_002/maps.txt). Scattered ones should look sprinkled at random. Patches should show up to nine clumps, which may overlap or run over the edge.

---

ChatGPT (OpenAI, GPT-6.2-based) built SWARM-001's field and rules, named Combine and found the gap that led to this study; Claude (Anthropic, Opus 5.6) designed, ran and wrote this; ChatGPT reviewed it on 2026-12-26 and 2026-12-27 → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
