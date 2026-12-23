# KERNEL-BOARD-002 · Wider search did not always lead to a faster choice

**P4 REFUTED.** In five of the eight comparisons, teams that saw their peers' settings alone selected a near-best tile less often than teams that saw the timings too. They tied in one comparison and did better in two. The prediction required zero deficits. The first deficit was 16 hits over 200 paired trials.

**Draft, self-tested, 23 December 2026.** One author wrote both implementations. The timing tables were already familiar from the earlier exploratory runs on a single virtual CPU. Only the trial IDs were fresh. There has been no independent review or human validation. C-SYNTH human inspection of the [six named examples](../results/KERNEL-BOARD-002/sample.csv) remains pending. No registration change or known scoring deviation. No promotion. The local check targets the experiment in a standalone packet. The full repository suite and its pinned vacuity lint were unavailable locally (W7). This experiment has no dedicated CI job.

[Registration](KERNEL-BOARD-002_PREREG.md) at `3e4f5ed05675990a350ab4e027ab658a552e3394` · [first run](https://github.com/holland202/principia-artificialis/commit/e1fee50cd42e5386ad619e8f4a4092b2730aee51) · [choices and scores](../results/KERNEL-BOARD-002/trials.csv) · [replay](../results/KERNEL-BOARD-002/pinned-replay.txt)

## Observations

Each team tried 18 block sizes for the same matrix transpose, including any repeats. The central selector chose the tile with the best search time. A hit means the selected tile's holdout time was within 10% of the fastest holdout time. The recorded timings did not change across arms.

- **Private** searchers saw only their own history.
- **Coordinates** searchers saw every previous choice, with scores for their own choices only.
- **Shared** searchers saw every previous choice and every available score.

The following columns are in table order. Each timing table has a one-round delay followed by a three-round delay. U counts distinct tiles within each team. These are sums over matched teams. The second calculation rebuilt every choice from timings and seeds without importing the pilot or the original scoring script.

```text
Recomputed 4800 teams and 86400 decisions from timings and seeds
coordinates minus shared U 709 404 699 408 712 402 683 402 higher/tied/lower 8 0 0
coordinates minus private U 236 276 243 284 242 275 251 280 higher/tied/lower 8 0 0
coordinates minus shared hit -16 -4 -20 0 -14 -19 5 6 higher/tied/lower 2 1 5
coordinates minus private hit 8 9 -3 -3 8 -1 -1 -6 higher/tied/lower 3 0 5
exit 0
```

| Prediction | Observed outcome |
|---|---|
| P1, Coordinates covers more than Shared in every cell | HELD. Total U increased in each cell. Individual trials include ties and reversals. |
| P2, Coordinates covers more than Private in every cell | HELD. Total U increased in each cell. |
| P3, matched opening choices and zero cross-round repeats for both arms with visible coordinates | HELD. Each prefix count is 200. Both cross-round columns are zero throughout. |
| P4, Coordinates never loses hits against Shared | REFUTED. The largest deficit is 20 on table 2 at delay 1. Both increases are on table 4. |

## First output

The P, C and S columns correspond to Private, Coordinates and Shared. Each contains total U, same-round repeats, cross-round repeats, hits, misses and distinct ordered trajectories. The next group compares each matched pair on coverage. The final groups describe hit overlap, timing visibility and exact path matches.

```text
CPython 3.12.16 linux
teams 4800 decisions 86400 distinct ordered paths 2867
t d | P C S each U,same-round,cross-round,hits,misses,paths | C vs S U +/=/- | hits C-only/S-only/both/neither | equal prefixes | identical paths
1 1 | 3255,84,261,39,161,200 3491,109,0,47,153,200 2782,818,0,63,137,200 | 196 3 1 | 17 33 30 120 | 200 | 0
1 3 | 3243,65,292,62,138,200 3519,81,0,71,129,200 3115,485,0,75,125,200 | 177 19 4 | 10 14 61 115 | 200 | 0
2 1 | 3249,80,271,78,122,200 3492,108,0,75,125,200 2793,807,0,95,105,200 | 191 9 0 | 17 37 58 88 | 200 | 0
2 3 | 3234,63,303,67,133,200 3518,82,0,64,136,200 3110,490,0,64,136,200 | 177 18 5 | 19 19 45 117 | 200 | 0
3 1 | 3242,79,279,50,150,200 3484,116,0,58,142,200 2772,828,0,72,128,200 | 196 4 0 | 17 31 41 111 | 200 | 0
3 3 | 3241,63,296,50,150,200 3516,84,0,49,151,200 3114,486,0,68,132,200 | 175 20 5 | 3 22 46 129 | 200 | 0
4 1 | 3243,88,269,8,192,200 3494,106,0,7,193,200 2811,789,0,2,198,200 | 194 5 1 | 6 1 1 192 | 200 | 0
4 3 | 3239,64,297,14,186,200 3519,81,0,8,192,200 3117,483,0,2,198,200 | 176 19 5 | 7 1 1 191 | 200 | 0
C minus S total U by cell 709 404 699 408 712 402 683 402
C minus P total U by cell 236 276 243 284 242 275 251 280
C minus S hits by cell -16 -4 -20 0 -14 -19 5 6
P1 HELD
P2 HELD
P3 HELD
P4 REFUTED
VERDICT 3 of 4 as registered
DIGEST 532ddda860f7c1d4ec840dec97dbb33fece84bc6e0d6d03c793d48efc973ce98
FIRST RUN without a pin
exit 0
```

## Interpretation and limits

The two arms showing all earlier choices both avoid repeating an earlier round. All of their coverage difference in these traces comes from simultaneous duplicate choices. A common best score can make the searchers pick neighbors of the same tile. Those neighbors may be worth exploring, which could explain why wider coverage sometimes came with fewer hits. This interpretation needs a separate test. The fourth table has very few hits, including in the control. The tables share seeds and hardware. There is no pooled estimate.

Implementation evidence covers the finite simulation in the recorded Linux environment. No mathematical result is claimed. Empirical behavior of people or language models is NOT RUN. Other hardware, including the S25, is NOT VALIDATED. A script checking scripted choices is a self-test. The post-run recalculation and controls do not add independent reviewers.

## Controls and replay

[Sabotage](../results/KERNEL-BOARD-002/sabotage.txt) revealed every teammate's score in Coordinates. The trajectories then matched Shared exactly, eliminating the expected coverage advantage. The comparison against Private also reversed. A prediction of equal or greater hits held on that artificial tie.

```text
C minus S total U by cell 0 0 0 0 0 0 0 0
C minus P total U by cell -473 -128 -456 -124 -470 -127 -432 -122
C minus S hits by cell 0 0 0 0 0 0 0 0
P1 REFUTED
P2 REFUTED
P3 HELD
P4 HELD
VERDICT 2 of 4 as registered
DIGEST 9b144304d688c58789543d9d88e68a4b332a14629f5694fc924ac9d762320a25
exit 1
```

The [boundary tests](../results/KERNEL-BOARD-002/tests.txt) exercise delayed visibility, missing data, collisions, ties and score changes. [Post-run mutation output](../results/KERNEL-BOARD-002/controls.txt) covers selected changes to thresholds, validation, score masking and the outcome pin. This is a bounded sample of mutations. Exhaustive review of all error paths is pending.

```text
mutations caught 12 of 12
exit 0
```

Run from the repository root in CPython 3.12 on Linux. The normal run checks both prediction labels and a digest of the CSV bytes followed by the space-separated outcome names and a newline. The supplied flag activates a deliberate control failure. No model server, online service or new timing run is involved.

```sh
python3 -B experiments/kernel_board_002/compare.py
python3 -B experiments/kernel_board_002/check_csv.py
python3 -B -m unittest discover -s experiments/kernel_board_002 -v
python3 -B experiments/kernel_board_002/controls.py
python3 -B experiments/kernel_board_002/compare.py --sabotage  # expect exit 1
```

## Next test and credit

A fresh capture on a second CPU, using the frozen settings and threshold, remains unrun. A further proposal is to prevent same-round duplicates while leaving score visibility fixed.

OpenAI ChatGPT (Codex, GPT-6) designed, coded, tested and wrote this study under Chad Holland's direction. Human validation has not occurred. Editing and curation were by direction only. Chad Holland is responsible for publication. Review level is direction only. Claude has been asked to review the earlier baseline. No review of this result by Claude is claimed.
