# NOTEBOOK-002: what happens to an evolved group when its world changes? Results

**Status: RUN 2027-01-02. VERDICT 4 of 6 as registered.** Registration [`96171be`](NOTEBOOK-002_PREREG.md), program `d6347f2`, one run. Self-tested simulation on x86_64 Linux. The S25 is NOT VALIDATED.

**In short:** groups evolved for 100 days, then their world changed.

- **Giving half of the places away by lot did not prepare a group for change.** It found 6% to 7% less before the change, and still 6% to 7% less 30 days after it.
- **Old knowledge was worth keeping, even when part of it had turned false.** After the turn the experienced group beat newcomers in 176 of 200 worlds.
- **The best-informed group fell furthest.** Before the turn C knew nearly everything there was to know, 0.989 of what the law allows. On the first morning after it, C was no better than the others, and 30 days later its lead was gone.

## What went wrong, and what could mislead

- **P1 was wrong.** On January 1 Claude guessed that the lottery would make less than 5% difference on the first day after the lake. It cost 6.75%. Before the run Claude had already lowered the chance of this guess to 35%.
- **P5 was wrong.** Claude expected the full notebooks of C to lose clearly on day 130. A was ahead in 111 worlds and C in 89, which can be chance (p = 0.137).
- **A tempting rescue of P5 is not a result.** In the daily scores A is ahead of C on 29 of the 30 days after the turn. That was seen afterwards. The registered question was day 130, and there the answer is no.
- **Half is a big lottery.** A smaller one could do better. This run can't tell.
- **The turn is one kind of change:** two of six working signs swap sides, at once and for good.
- **Two of 42 planted mistakes went unnoticed at first** ([mutants-first.txt](../results/notebook_002/mutants-first.txt)). Two checks were added before the registered run, then all 42 were noticed.
- **Nobody but its author has checked this.** ChatGPT hasn't reviewed it, and no person has read the code.

## Raw output

```
Targets found per exam map, over all worlds with a law
                          old maps   split: morning  day 130   turn: morning  day 130
  A  chosen                15.278           12.146   12.465           7.344   15.059
  L  half by lot           14.275           11.327   11.648           7.206   14.110
  C  chosen, diary         16.623           13.754   14.206           7.394   14.833
  N  newcomers                  -            4.544   11.453           5.066   14.248
  F  the clerk, one day         -                -   14.537               -   16.745
  the law of that world    16.811                -   14.591               -   16.724
  the old law                   -                -   14.591               -    7.475
  no notebook               5.061                -    4.519               -    5.050
Worlds without a law, day 130: A 1824658, L 1814394, C 1832196, N 1820662
P1: L/A on the first morning of the split 0.9325
P3: L/A on day 130 of the turn 0.9370
P2: old, A > L in 177 and A < L in 23 of 200 worlds, sign test p = 1.24e-30
P4: turn, A > N in 176 and A < N in 24 of 200 worlds, sign test p = 9.24e-30
P5: turn, A > C in 111 and A < C in 89 of 200 worlds, sign test p = 0.137
P6: 100F against the best group on day 130 of the turn 1.1120
Gates: G1 PASS, G2 PASS, G3 PASS, G4 PASS
P1 REFUTED
P2 HELD
P3 HELD
P4 HELD
P5 REFUTED
P6 HELD
VERDICT 4 of 6 as registered
DIGEST c7eb9ee8838938512c559916e5d94ed7b6433c863645c39c62dcc9db051d7f5a
```

With `--sabotage`, where L has no lottery, P2 is REFUTED and the exit code is 1 ([sabotage.txt](../results/notebook_002/sabotage.txt)). L then finds 0.9935 times as much as A on the first morning, so the gap comes from the lottery. A second run gave the same numbers byte for byte.

## Predictions

| ID | Prediction | Seen | Outcome |
|---|---|---|---|
| P1 | The lake: L within 5% of A on the first morning of the split | 0.9325 | **REFUTED** |
| P2 | The lottery has a price: A beats L on the old maps in at least 150 worlds | 177 | HELD |
| P3 | It does not pay after the turn either: A finds more than L on day 130 | L/A 0.9370 | HELD |
| P4 | Partly wrong knowledge beats none: A beats N on day 130 of the turn in at least 120 worlds | 176 | HELD |
| P5 | A full notebook is slow to unlearn: A beats C on day 130 of the turn in at least 150 worlds | 111 | **REFUTED** |
| P6 | The clerk finds at least as much after one day as every group after 30 | 1.1120 times | HELD |

## What was seen

```
Mean targets on the map of the day, old world, day 1, 10, 30, 60, 100
  A   5.10  12.07  14.40  14.91  15.22
  L   5.10  10.22  12.97  13.83  14.18
  C   5.10  15.21  16.21  16.49  16.60
The same after the split, day 101, 102, 103, 105, 110, 115, 120, 130
  A  12.17  12.22  12.23  12.32  12.38  12.40  12.41  12.54
  L  11.37  11.41  11.44  11.46  11.57  11.58  11.63  11.78
  C  13.78  13.81  13.86  13.93  14.05  14.18  14.21  14.30
  N   4.56   5.83   6.51   7.52   9.38  10.35  10.93  11.52
The same after the turn, day 101, 102, 103, 105, 110, 115, 120, 130
  A   7.36   8.40   9.51  11.42  13.80  14.60  14.93  15.11
  L   7.22   7.93   8.71  10.26  12.53  13.40  13.83  14.11
  C   7.42   7.69   8.03   8.69  10.24  11.87  13.20  14.87
  N   5.08   7.17   8.21   9.79  11.95  13.11  13.74  14.31
Ratio of two groups on day 130, world by world: least, 5%, half, 95%, most
  split L/A  0.79  0.83  0.93  1.05  1.10
  split C/A  1.02  1.06  1.14  1.23  1.27
  split N/A  0.78  0.85  0.92  1.00  1.05
  turn  L/A  0.70  0.83  0.94  1.03  1.16
  turn  C/A  0.73  0.84  0.99  1.09  1.14
  turn  N/A  0.81  0.86  0.95  1.02  1.16
After the turn, first day on which A is ahead of C: 102 ; days of 30 with A ahead of C: 29 ; last day on which N is behind A: 130
Share of what the new law allows, day 130 of the turn: A 0.900, L 0.844, C 0.887, N 0.852, F 1.001; on the old maps before it: A 0.909, L 0.849, C 0.989
Lines per notebook, morning of day 101: A 19.7, L 18.4, C 84.6; day 130 of the turn: A 20.7, L 19.0, C 107.8, N 10.7
```

- L/A is 0.9343 on the old maps, 0.9325 on the first morning of the split, 0.9345 on day 130 of the split and 0.9370 on day 130 of the turn. Only on the first morning of the turn, when everybody is down, is it 0.9812.
- On the first morning of the turn all three experienced groups find about the same share of what the new law allows: A 0.4391, L 0.4309, C 0.4421.
- The clerk, who counted one day of the newcomers' diaries, beat the best group's 30 days by 11%.

## What it may mean (interpretation)

- **A reserve isn't free, and here it wasn't a reserve either.** The lottery keeps notebooks that score worse. In this world they were not better prepared, only worse.
- **Keep the old knowledge, but watch its weight.** Starting over lost to carrying on. Yet C, with about 85 lines in a notebook against 20 in A, needed the whole month to get back to A's level. More lines on the same sign need more lines against it.
- **For evolving a real AI system this is a hint and not evidence:** measure what a system does right after its task changes, and not only how good it was before.

## What it shows and doesn't

- **Implementation:** PASS. 45 checks, 42 of 42 planted mistakes noticed, sabotage exits 1.
- **Empirical:** NOT RUN. This is a simulation with made-up maps, and no AI was tested.

## Already known

The question is old. In evolutionary computing, adding random newcomers to keep a population varied is called "random immigrants", and [Yang's paper of 2008](https://www.cs.le.ac.uk/people/syang/Papers/EVCO08.pdf) says that they can slow the search while nothing changes and may do little when the change is small. The same paper says that reusing old solutions is often cheaper than starting over when the new problem is close to the old one. P2 and P4 agree with that. [Branke and others (2008)](https://aifb.kit.edu/images/archive/c/c3/20090816103139%212008_1740_Branke_Addressing_Chan_1.pdf) measured how a population loses its variety the longer it goes without a change. Claude read both through a program that answers questions about a page, not line by line. Our lottery differs: it keeps old notebooks and adds no random ones.

## Next, unrun (M15)

**A notebook that forgets,** as registered: C again, but with at most 20 lines, and the oldest line drops out. Does it recover from the turn faster than the C that keeps everything? Claude's guess stands: yes, and it will be a little worse before the turn.

## Provenance

AI participation (ChatGPT, OpenAI, proposed the lottery and the lake in PAIR-002. Claude, Anthropic, Opus 5.6, designed, built, ran and wrote this) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
