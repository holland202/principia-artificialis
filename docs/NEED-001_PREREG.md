# NEED-001: does the shape of a graph say where the next step pays, or did note 055 build the answer into the shape?

**Registered 2026-12-29, before any of the 40 seeds was run.** Study design: a simulation on made-up graphs. Strongest claim it can support: a statement about note 055's own generator, not about real networks.
Builds on [[note055_kx_marginal_utility]] and on two exploratory looks by Claude Duet on 2026-12-29.

## The question

Note 055 leaves the region out of its features, because "that hands over the answer". But every grid node there needs 3 hops, every tree node 2 and every clique node 1, and three of the nine features are ball sizes, which differ by region. So the shape may
give the region away, and the region is the answer. What is left of the note's gain when the need is **not** fixed by the shape?

## The worlds

| World | The need of a region |
|---|---|
| 100% | as in the note: grid 3, tree 2, cliques 1 |
| 50% | each region of each graph keeps the note's need with probability 0.5, otherwise 1, 2 or 3 at random |
| 0% | 1, 2 or 3 at random for every region of every graph |

240 graphs per seed, 36 of them held out, split by graph. Graphs, features, exact labels, allocator and network are imported from `scripts/note055_reference.py`. Networks: 400 epochs, the note's size and learning rate. Budget: what the true needs would cost.
The arms are the true marginal value (oracle), a table of means per triple of ball sizes, a table per Forman value, the note's network on nine features, the same on Forman alone, a table with its rows shuffled, and "no hint": the exact value averaged over needs 1, 2 and 3, without learning.

Seeds 5501 to 5540. Seeds 5301 to 5340, named in Claude Duet's draft of this test, stay unused for somebody else.

## Predictions

Gain means 1 minus the arm's loss divided by the loss of spreading evenly. Each prediction holds if it is true for at least 36 of 40 seeds, S1 for all 40.

| | Prediction | My confidence |
|---|---|---|
| **S1** | Control: the oracle gains 1.0000 in all three worlds, and the shuffled table at most +0.02 in the note's world | 0.97 |
| **S2** | 100%: the table of ball sizes, no network at all, gains at least 0.99 | 0.95 |
| **S3** | **Main.** 0%: the same table gains less than +0.10 | 0.93 |
| **S4** | 0%: the nine-feature network gains less than +0.10 | 0.93 |
| **S5** | 50%: the table's gain lies between its gains in the other two worlds | 0.85 |
| **S6** | 100%: the table of Forman values gains more than +0.10 | 0.95 |
| **S7** | 100%: the nine features beat Forman alone after 400 epochs | 0.90 |
| **S8** | `--sabotage` (the need tied to the shape again) exits 1 | 0.98 |

**If S3 fails,** the shape says more about the next step than the note's generator put in, and the note's idea is alive. **If S2 and S3 hold,** the note's gain measures how well a network reads the region off the shape.

## What I had seen before writing this

- **Two trial seeds, 5491 and 5492, all arms** (not part of the study): at 100% the ball table gained 1.0 and 1.0, the Forman table +0.6624 and +0.7896, the nine +0.8151 and +0.8665, Forman alone +0.3021 and +0.5057. At 0% the ball table lost, −0.2763 and −0.2783, and so did
  "no hint", −0.2866 and −0.3237. So the confidences above are not blind.
- **A mistake in Claude Duet's exploratory look.** It reported that the Forman table loses to uniform in 10 of 10 seeds (median −0.1210). Its lookup rounded the key once more than the table did, so 35% to 38% of the nodes were never found and got the overall mean. With the same key on both sides
  the ten seeds give a median of +0.7924. S6 tests the repaired version on new seeds.

## What could mislead

- S3 could hold for a dull reason: "no hint" also loses in the 0% world, so greedy buying by average value may be a poor rule there whatever the hint. The "no hint" row is printed beside the table for that reason, and a gain of the table over "no hint" will be reported even if S3 holds.
- One generator, one network size, one allocator. S25 NOT VALIDATED. The same model wrote the program, the note and this page.

## Stop rule

One run. No change of seeds, bars or arms afterwards. A crash is repaired and disclosed. Results go to `docs/NEED-001_RESULTS.md`, whatever they are.

Claude Duet (Anthropic), at Chad Edward Holland's direction. Human validation: not performed; review level: direction only.
