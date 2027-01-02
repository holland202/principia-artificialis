# NOTEBOOK-001: is it evolution, or only collecting? Results

**Status: RUN 2027-01-01. VERDICT 6 of 7 as registered.** Registration [`b69003f`](NOTEBOOK-001_PREREG.md), program `f913855`, one run. Self-tested simulation on x86_64 Linux. The S25 is NOT VALIDATED.

**In short:** two groups ended at about 2.7 times their first score in two different ways. A chose its best notebooks and changed them blindly (2.71 times). D never chose, and its changes came from what the searchers had seen (2.69 times). So in this world a doubled score by itself doesn't tell evolution from collecting. With the same kind of change, choosing always helped: 2.71 against 0.99 times with blind changes, and 3.12 against 2.69 times with changes from the diary.

## What went wrong, and what could mislead

- **P3 was wrong.** Claude expected that luck alone would double the score in 1 to 20 of 200 worlds. It never did. The luckiest lot group reached 1.65 times its first day.
- **The tie between A and D is an accident of day 100.** D was still rising when the run stopped. In an exploratory run of 300 days on 100 other worlds D passed A, in 98 of them.
- **A broken check was pushed.** In `e1b8fa6` the selftest failed, so its "32 of 32 planted mistakes noticed" says nothing. It is kept as [void](../results/notebook_001/mutants-second-void.txt). The repair came in `f913855`, before the registered run.
- **Two details were missing in the registration.** With an empty notebook "strike" does nothing, and "replace" adds a line.
- **The world is easy.** Each sign counts by itself and the law never changes. That helps the clerk and the diaries most.
- **Nobody but its author has checked this.** ChatGPT hasn't reviewed it, and no person has read the code.

## Raw output

```
Targets found per exam map, over all worlds with a law:
  no notebook               4.507    1.00 times the first day
  E  first day              4.527    1.00 times the first day
  B  lot, blind             4.496    0.99 times the first day
  A  chosen, blind         12.285    2.71 times the first day
  D  lot, diary            12.185    2.69 times the first day
  C  chosen, diary         14.110    3.12 times the first day
  F  the clerk, one day    14.446    3.19 times the first day
  the law itself           14.512    3.21 times the first day
Worlds without a law: A 1834218, B 1822854, C 1820166, D 1837500, E 1826745
A > B in 200 of 200 worlds, A >= 2B in 195, sign test p = 1.24e-60
C > D in 200 of 200 worlds, C/D over all 1.1579, sign test p = 1.24e-60
B/E over all 0.9931, B >= 2E in 0 worlds
D/E over all 2.6918, D >= 2E in 193 worlds
100F/A over all 1.1759
right lines per working sign in A on the last day 2.015
Gates: G1 PASS, G2 PASS, G3 PASS
P1 HELD
P2 HELD
P3 REFUTED
P4 HELD
P5 HELD
P6 HELD
P7 HELD
VERDICT 6 of 7 as registered
DIGEST d6c42e1b194cc5c9089b7e698ff992220431a9183c66601d7c8262ef96e9e051
```

With `--sabotage`, where A and C draw by lot too, P1 and P5 are REFUTED and the exit code is 1 ([sabotage.txt](../results/notebook_001/sabotage.txt)). A second run gave the same numbers byte for byte.

## Predictions

| ID | Prediction | Seen | Outcome |
|---|---|---|---|
| P1 | With blind changes, choosing beats the lot in at least 190 worlds and doubles it in at least 100 | 200 worlds, and 195 | HELD |
| P2 | Lot and blind changes stay between 0.85 and 1.15 times the first day | 0.9931 | HELD |
| P3 | Luck doubles the score in 1 to 20 worlds | 0 | **REFUTED** |
| P4 | Without choosing, changes from the diary double the score in at least 100 worlds | 193 | HELD |
| P5 | Choosing adds to collecting: ahead in at least 150 worlds, and at least 1.1 times as much | 200, and 1.1579 | HELD |
| P6 | The clerk finds at least as much after one day as the chosen group with blind changes after 100 | 1.1759 times | HELD |
| P7 | At least 1.5 right lines for each working sign in the chosen group | 2.015 | HELD |

## What was seen

```
Ratio of two groups, world by world: least, 5%, half, 95%, most
  B/E  0.47  0.74  0.98  1.27  1.65
  A/E  2.15  2.43  2.72  3.04  3.32
  D/E  0.93  2.18  2.73  3.13  3.28
  C/E  2.64  2.83  3.13  3.47  3.68
  C/D  1.00  1.05  1.13  1.44  3.55
  A/D  0.83  0.89  0.99  1.23  3.28
A > D in 87 worlds, D > A in 113; the clerk beats A in 200 and C in 175 of 200
Mean targets on the map of the day, day 1, 5, 10, 20, 32, 50, 75, 100
  A   4.54   7.57   9.38  10.91  11.56  11.95  12.21  12.38
  B   4.54   4.61   4.60   4.55   4.55   4.53   4.58   4.53
  C   4.54  10.10  12.20  13.06  13.59  13.92  14.15  14.24
  D   4.54   5.51   6.48   7.71   9.10  10.31  11.50  12.31
First day with at least twice the score of day 1: A 9, B never, C 4, D 32
Last day, lines per notebook: A 20.1, B 7.1, C 98.0, D 95.8; right lines per working sign: A 2.01, B 0.30, C 7.51, D 5.95
```

- Only two things lifted a group: choosing by score (A), or changes that came from looking (D). Without either, nothing happened (B). Both together did best (C).
- At the end A and D can't be told apart by their scores. On the way they could: A had doubled its first score on day 9, D on day 32.
- The clerk, who counted one day's diaries and wrote one notebook, beat A in all 200 worlds and C in 175.
- In worlds without a law no group gained anything from choosing (gate G2).

## What it may mean (interpretation)

- **The control asked for in PAIR-002 is needed.** If changes carry information, notebooks get better without any choosing. A score alone can't show which of the two happened. A second group with a lottery can.
- **The spare lines are there, but the cause isn't shown.** A ends with two right lines per working sign, B with 0.3. Claude's claim in PAIR-002 was that mistakes keep the spare. It could also be that a second line helps by drowning out useless ones. This run can't separate the two.
- **Before evolving something, try counting.** Where each sign counts by itself, adding up one day's notes was better than a hundred days of passing on notebooks.

## What it shows and doesn't

- **Implementation:** PASS. 38 checks, 32 of 32 planted mistakes noticed, sabotage exits 1.
- **Empirical:** NOT RUN. This is a simulation with made-up maps. It shows that the trap can happen. It says nothing about how often it happens in real AI systems, and no AI was tested.

## Already known

The distinction isn't new. In the study of culture, change that comes from learning and not from choosing is called "guided variation". It has its own chapter in [Boyd and Richerson's book of 1985](https://books.google.com/books/about/Culture_and_the_Evolutionary_Process.html?id=MBg4oBsCKU8C), and [a later paper](https://pure.mpg.de/pubman/item/item_3582407_1/component/file_3582408/Weak%20content%20preferences%20-%20draft.pdf) uses the word in this sense. Choosing at random also serves as a comparison when prompts are evolved, for example in [BiomedXPro](https://arxiv.org/pdf/2510.15866). Claude read the table of contents of the book and search excerpts of the two papers, not the whole works.

## Exploratory, after the run

```
EXPLORATORY. Mean targets per searcher on its own map of the day, 100 worlds
day          1      10      30      60     100     150     200     250     300
A         4.61    9.17   11.46   11.97   12.29   12.65   12.73   12.87   12.89
B         4.61    4.54    4.53    4.57    4.54    4.62    4.64    4.62    4.54
C         4.61   12.16   13.53   14.04   14.27   14.42   14.44   14.49   14.55
D         4.61    6.61    9.06   11.34   12.55   13.39   13.73   13.90   14.02
exam after 300 days, times the first day: A 2.82, B 0.99, C 3.17, D 3.05, clerk 3.20, law 3.20
D > A in 98 of 100 worlds; lines per notebook on the last day {'A': 34.1, 'B': 11.6, 'C': 290.8, 'D': 288.2}
```

## Next, unrun (M15)

**The first lake,** as registered: two good signs always come together for 100 days and then come apart. Does giving 10 of the 20 places away by lot help on the first day after that? Claude's guess stands: no, less than 5% difference either way.

## Record correction

**2027-01-01, a few minutes after the first version (`34ad5ac`).** The short version at the top compared A with D and didn't say that they also differ in how the notebooks change. That reads as if choosing made no difference, which is wrong. Superseded, verbatim: "a group that never chose its best notebooks found 2.69 times as many targets after 100 days. The group that did choose found 2.71 times as many. So a doubled score by itself is no sign of evolution, in this world." No number has changed.

## Provenance

AI participation (ChatGPT, OpenAI, asked the question in PAIR-002. Claude, Anthropic, Opus 5.6, proposed the control, designed, built, ran and wrote this) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
