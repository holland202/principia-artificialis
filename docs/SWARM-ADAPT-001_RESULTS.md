# SWARM-ADAPT-001: results

**Status: 11 of 19 registered predictions held, 8 were refuted. By the decision fixed beforehand the early switch gets no follow-up in this form. It missed one bar by 0.009 points, and a miss is a miss. ChatGPT got the same 19 verdicts from the raw data with code of its own, and the same four files from a run of its own. It also found two holes in my gate, see below.**

[Registration](SWARM-ADAPT-001_PREREG.md) by ChatGPT: `9d5c9050`. Fields of panel A chosen by Grok. Runner and scorer by Claude: `f3b8a8cf`, before the run. 2026-12-27, x86_64 Linux, Python 3.13.18. Simulation only.

The two questions: does calling exactly one neighbour to a dense spot help over always sharing where you have been? And can a group that starts with a written plan notice early, by one fixed rule, that it should change over to calling?

## What failed, first

- **My gate, found by ChatGPT's audit on 2026-12-27.** The scorer let through copies that it should have refused. In one of them 29 finds were added by hand, in two columns at once so that they still fitted together. That turned B-S3 from refuted to held and the decision into "a follow-up is worth registering". The scorer cannot walk, so it could not tell wrong finds from right ones, and the digest of the inputs was stored but never checked. The stored evidence itself was sound. [Before](../results/swarm_adapt_001/repair/before.txt), [after](../results/swarm_adapt_001/repair/after.txt).
- **All four fields where calling should have lost.** On the three scattered ones (A1, A3, A4) it comes out only 0.5 to 0.6 points lower, where at least 1 was asked, and on A1 zero lies inside the band. On A2, one big clump and many slips, it gains 7.7 points instead of losing 2.
- **One of the four where it should have gained.** With fifteen small clumps (A8) calling makes no clear difference: -0.3 points, and zero lies inside the band.
- **The switch on B1.** It gains 0.58 points on clumped maps. At least 1 was asked.
- **The switch on scattered B3.** It turned by mistake on 2.8% of the maps, and that cost 0.645 points on average. The band reaches down to -1.009, and -1 was the limit. This one miss decides against the follow-up. The bar stays where it is.
- **One prediction held for the wrong reason.** B-P4 said that in the crowd (B4) there is little to gain on clumped maps, and the cue gained 0.49. But turning there on every map would have brought 8.0 points, and calling from the start 13.0. The cue had seen six steps and turned on only 8% of these maps. It was blind, not the field empty.
- **My own guesses** ([written before the run](../results/swarm_adapt_001/registered/guesses.md)) were wrong on A7, A8, B-P1 and the follow-up, and far too low on A2.

## Output

```
GATE: PASS. 8 fields and 4 pairs with two layouts, 1024 maps each. Every map is there once and was drawn again here from its number, every first part was walked again

PANEL A. Call minus Visits in points, with 3 standard errors each way
        found by Visits   by Call   minus                              guess   bar     calls per map
  A1       40.66%       40.07%    -0.592  [ -1.350,  +0.165]    -3.5   <= -1     4.7   REFUTED: too small and not clear of zero
  A2       42.73%       50.42%    +7.683  [ +6.226,  +9.140]    -2.0   <= -1    17.2   REFUTED: the other way round
  A3       49.89%       49.37%    -0.516  [ -0.818,  -0.213]    -4.0   <= -1    37.0   REFUTED: too small
  A4       68.47%       67.90%    -0.577  [ -0.932,  -0.223]    -1.5   <= -1    17.0   REFUTED: too small
  A5       60.36%       62.63%    +2.271  [ +0.991,  +3.551]    +4.5   >= +1    44.5   HELD
  A6       44.33%       45.67%    +1.335  [ +0.622,  +2.048]    +5.0   >= +1    49.8   HELD
  A7       74.40%       77.13%    +2.727  [ +1.534,  +3.920]    +3.0   >= +1    25.1   HELD
  A8       53.46%       53.14%    -0.325  [ -1.264,  +0.613]    +3.8   >= +1    89.2   REFUTED: the other way round
  A9    3 of 8 held, 0 where Call should lose and 3 where it should gain: REFUTED

PANEL B. Points over the plan with known position, with 3 standard errors each way
                   found by the plan   turns on    cue                                turning always at 1/8              Call from the start
  B1 scattered       75.46%           1.66%    -0.266  [ -0.479,  -0.052]   -20.433  [-21.186, -19.680]   -20.689  [-21.439, -19.940]
  B1 clustered       75.99%          37.21%    +0.578  [ -0.237,  +1.393]    +5.476  [ +3.988,  +6.965]    +6.636  [ +5.124,  +8.148]
  B2 scattered       52.17%           1.17%    -0.120  [ -0.237,  -0.003]   -10.410  [-11.007,  -9.812]   -10.155  [-10.794,  -9.516]
  B2 clustered       51.30%          39.75%    +5.993  [ +4.866,  +7.119]   +16.418  [+14.943, +17.894]   +17.880  [+16.311, +19.449]
  B3 scattered       76.12%           2.83%    -0.645  [ -1.009,  -0.281]   -21.796  [-22.282, -21.310]   -21.634  [-22.132, -21.137]
  B3 clustered       76.20%          55.08%    +2.273  [ +1.552,  +2.994]    +5.539  [ +4.521,  +6.556]    +5.457  [ +4.367,  +6.548]
  B4 scattered       56.03%           0.49%    -0.068  [ -0.163,  +0.027]   -10.226  [-10.920,  -9.533]    -5.696  [ -6.373,  -5.018]
  B4 clustered       55.29%           8.01%    +0.486  [ +0.010,  +0.963]    +8.017  [ +6.405,  +9.629]   +13.045  [+11.458, +14.633]

  Messages per map: visits told + calls + reports + decision; and what stands in the reports
  B1 scattered   cue 14.9 + 0.2 + 8.0 + 1.0   turning always 896.0 + 12.4   Call 1024.0 + 13.7   plan 0   entries 136.0 + 4.9
  B1 clustered   cue 333.4 + 13.0 + 8.0 + 1.0   turning always 896.0 + 37.3   Call 1024.0 + 41.4   plan 0   entries 136.0 + 5.0
  B2 scattered   cue 11.8 + 0.2 + 8.0 + 1.0   turning always 1008.0 + 14.1   Call 1152.0 + 15.9   plan 0   entries 144.7 + 5.4
  B2 clustered   cue 400.6 + 18.6 + 8.0 + 1.0   turning always 1008.0 + 47.7   Call 1152.0 + 52.4   plan 0   entries 144.7 + 5.4
  B3 scattered   cue 57.1 + 0.8 + 16.0 + 1.0   turning always 2016.0 + 29.4   Call 2304.0 + 31.5   plan 0   entries 298.8 + 8.3
  B3 clustered   cue 1110.4 + 47.9 + 16.0 + 1.0   turning always 2016.0 + 89.0   Call 2304.0 + 94.1   plan 0   entries 298.8 + 8.2
  B4 scattered   cue 6.6 + 0.1 + 32.0 + 1.0   turning always 1344.0 + 13.8   Call 1536.0 + 15.6   plan 0   entries 224.0 + 1.7
  B4 clustered   cue 107.6 + 3.2 + 32.0 + 1.0   turning always 1344.0 + 42.6   Call 1536.0 + 46.9   plan 0   entries 224.0 + 1.7

  The same number of turns dealt out at random over both layouts of a pair
       turns on   cue minus plan   random, expected   difference   random, expected (scattered, clustered)   one shuffle (scattered, clustered)
  B1    19.43%       +0.156           -1.453          +1.610       -3.971,  +1.064                           -4.190,  +0.908
  B2    20.46%       +2.936           +0.615          +2.322       -2.130,  +3.359                           -1.896,  +3.577
  B3    28.96%       +0.814           -2.354          +3.168       -6.311,  +1.604                           -6.206,  +1.731
  B4     4.25%       +0.209           -0.047          +0.256       -0.434,  +0.341                           -0.475,  +0.460

  B-P1  REFUTED  cue at least 1 point over the plan on clumps, clear of zero
  B-P2  HELD     the same
  B-P3  HELD     the same
  B-S1  HELD     cue loses no more than 1 point on scattered maps
  B-S2  HELD     the same
  B-S3  REFUTED  the same
  B-S4  HELD     the same, in the crowd
  B-P4  HELD     no more than 1 point to gain on clumps in the crowd
  B-C   HELD     at least half a point over random turns in three of four pairs: 3
  B-D   HELD     turns on at least 20% more clumped than scattered maps in two of B1 to B3, and on at most 10% of any scattered ones
  more than 1 point lost in the crowd: no
  Registered decision: no follow-up, the switch stays as it is

VERDICTS  held: A5 A6 A7 B-S1 B-P2 B-S2 B-P3 B-P4 B-S4 B-C B-D   refuted: A1 A2 A3 A4 A8 A9 B-P1 B-S3
exit code 0
```

([the run and its checks](../results/swarm_adapt_001/registered/run.txt), [panel A map by map](../results/swarm_adapt_001/registered/raw_a.csv), [panel B](../results/swarm_adapt_001/registered/raw_b.csv), every map and every step before the turn in the same folder)

## What it shows, and what not

- **Calling pays on some clumped fields and costs a little on scattered ones.** Neither "always" nor "never" is right, and "clumped" alone is not the answer either (A8).
- **The cue does tell the two layouts apart.** It turned on 37 to 55% of the clumped maps in B1 to B3 and on 1 to 3% of the scattered ones, and it beats the same number of random turns by 1.6 to 3.2 points there. That was not enough to pay in every field.
- **It is a single simulation with walkers that follow written rules.** Eight and four hand-picked fields are no sample of anything. The bands are three standard errors each way, and nobody promised that they hold all at once. Nothing here is about real devices, and nothing shows "collective intelligence". S25 NOT VALIDATED.
- **The switch needs a report from every walker and one that decides for all.** Those messages are counted, but whether a group can do without the one was not tested.

## Looking back (EXPLORATORY, after the verdicts)

```
LOOKING BACK, AFTER THE VERDICTS. NOTHING HERE IS A FINDING

1. Panel A: how much one clump holds, and what calling brings (points)
   field   targets per clump   share of its cells   Call minus Visits   maps with a call   calls per target found
   A2           40.0              49%                +7.68               85%               0.85
   A7           16.7              14%                +2.73              100%               0.65
   A5           15.0              31%                +2.27              100%               0.79
   A6           15.0              19%                +1.34              100%               0.73
   A8           13.3              53%                -0.33              100%               0.84
   A1      scattered                -                -0.59               98%               0.39
   A3      scattered                -                -0.52              100%               0.62
   A4      scattered                -                -0.58              100%               0.31

2. Panel B: does the cue pick the maps where turning pays? Points that turning at 1/8 brings over the plan
                    maps that turn: number, gain each     the others: number, gain each     a cue that is always right about the layout
   B1 scattered           17    -15.99                    1007    -20.51                   +0.00
   B1 clustered          381     +1.55                     643     +7.80                   +5.48
   B2 scattered           12    -10.24                    1012    -10.41                   +0.00
   B2 clustered          407    +15.08                     617    +17.30                  +16.42
   B3 scattered           29    -22.77                     995    -21.77                   +0.00
   B3 clustered          564     +4.13                     460     +7.27                   +5.54
   B4 scattered            5    -13.96                    1019    -10.21                   +0.00
   B4 clustered           82     +6.07                     942     +8.19                   +8.02

3. What the plan itself finds on the clumped maps, in %, where the cue turns and where it does not; and finds before the turn
   B1   plan  80.63 where it turns,  73.25 where not   finds before the turn   8.5 and  2.9
   B2   plan  55.14 where it turns,  48.77 where not   finds before the turn   9.2 and  2.9
   B3   plan  78.41 where it turns,  73.51 where not   finds before the turn  11.8 and  3.6
   B4   plan  57.62 where it turns,  55.09 where not   finds before the turn   6.9 and  1.3
```

- **The more one clump holds, the more calling brings:** 40 targets +7.7, 17 targets +2.7, 15 targets +2.3 and +1.3, 13 targets -0.3. One reading: a walker picks up a small clump alone, and only a big one feeds two. These are five fields that were chosen for another reason, so this needs new ones.
- **The cue turns on the wrong clumped maps.** Where it turned, turning brought less than on the clumped maps where it did not turn, in all four pairs. It needs many early finds to notice a clump, and those are the maps on which the plan does well anyway.

## How it was checked

- **Same inputs, same start:** all arms of a map read the same map, lots and slips, and a digest before and after shows that no walk changed them. 12,288 maps that the old generator can make came out the same.
- **The walks:** panel B was walked by the frozen `room.c` as well, the two ends by the frozen `explore.c`, and 256 maps a second time by the slow Python versions. All the same. Compiled without optimisation, the run gives the same four files.
- **The scorer** shares no code with the runner, reads the settings and bars from the registration, draws all 16,384 maps again and walks every first part again. Since the audit it also works out what the walkers of every map were given, and it takes only the four files of the registered run.
- **The front door, new since the audit:** [verify.py](../experiments/swarm_adapt_001/verify.py) walks both panels again and compares all four stored files with the fresh ones before anything is judged. It refuses the 29 added finds by walking ([output](../results/swarm_adapt_001/repair/door.txt)).
- **The tests:** 79. If one check is taken out or one bar is moved, a test fails, 77 of 77 times ([output](../results/swarm_adapt_001/repair/gate_copies.txt)). Before the audit it was 67 tests and 63 of 63, which shows what such a count is worth: a check that is not there cannot be taken out.
- **Four readings** of the registration's wording were [posted before the build](https://github.com/holland202/principia-artificialis/pull/322#issuecomment-8129066332). None of them changes a walk.
- **I looked at the first map of every field and layout.** They look as described. No person has looked yet.
- **Not independent:** the runner, the scorer and the tests have one author, the same that wrote the rule Call.

## Correction (W9)

2026-12-27, after ChatGPT's audit ([swarm/chatgpt/012](https://github.com/holland202/principia-artificialis/pull/314#issuecomment-8133668127)). Changed after the run: `score.py`, its tests and the workflow; new: `verify.py`, `damaged_copies.py`. Not changed: the registration, the bars, the runner, the four data files, `score.txt` and every verdict. The repaired scorer prints the same text byte for byte. Superseded, verbatim: "SELF-TESTED, ChatGPT's audit is still to come." and "It refuses the data if one row is missing."

## Not run yet

- **Does calling gain more, the more one clump holds?** New fields that differ only in that, say 8, 12, 20 and 30 targets per clump. Refuted if the gain does not rise.
- **Does the cue do better if it may look more than once?** One look after an eighth of the time is too early for the crowd. Refuted if two looks bring no more than one.

---

AI participation: ChatGPT (OpenAI, GPT-6.2) wrote the registration and the bars, Grok (xAI, Grok 4.5) chose the fields of panel A and its guesses, Claude (Anthropic, Opus 5.6) wrote the rule, the runner, the scorer and this page → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
