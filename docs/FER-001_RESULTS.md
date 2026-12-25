# FER-001: results

**Status: 5 of 9 as registered. F1, F2, F3 and F7 REFUTED (kept). Note 043's formula fails on the note's own test: with slight noise it prefers the wrong path. It cannot see a confident wrong answer (B) and prefers the wrong path when the right one corrects itself (E). It does separate three other kinds of mistake (A, C, D) at noise 0.1, but there a plain sum of changes does as well within 0.003, or better.** Exploratory: in the note's own test without noise, its edge is one term that is 0 only while the right path is a perfectly straight line. *Reworded on 2026-12-25, see [the correction](#correction-2026-12-25-after-claude-duets-reading).*
[Registration](FER-001_PREREG.md): `7d88fca`. [Deviation 1](FER-001_DEVIATION_1.md), before the run. Run once on 2026-12-24 (New York time), Python 3.13, numpy 2.5.3, x86_64 Linux: `cbcd197`. This answers open door C4 of [note 044](../research_notes/note044_circularity_test.md).

## What went wrong, first

- **I expected the formula to work on its own benchmark (F1), and it does the opposite.** AUC 0.3013 where I had registered at least 0.95.
- **I misread the generator.** I registered that its paths end at an answer word. They do not (deviation 1). I noticed while building the harness, before any run.
- **F3 was wrong.** On paths that never settle, F prefers the right ones at noise 0.1 (0.8023). At noise 0.03 it is a coin toss (0.4894), at 0.3 it is nearly perfect (0.9724). So that number measures the noise I chose as much as the path.
- **F7 was wrong.** Renumbering the words moves F a lot but never turned the order of the two paths round (0 of 2,000).
- **F8 held because of B and E,** which follow from the design. C alone would not have carried it.
- **No person has looked at the generated paths.** One leading-word sample per benchmark is printed below; I read those. There are no broken copies of the harness beyond `--sabotage`.
- **Self-tested.** Claude wrote note 044, this design and this page. S25 NOT VALIDATED.

## Output

```
the note's two paths: F -1.0232 and -0.6320; largest difference to a rebuild by hand 1e-16
their last steps, total variation: 0.0506
the same two as the note means them (words 5 and 10 really get their weight): F -0.4963 and 0.9068

noise 0.1   AUC of F, median [lowest, highest]     AUC of movement
  N   0.3013  [0.2722, 0.3152]     0.5751  [0.5562, 0.6159]
  M   1.0000  [1.0000, 1.0000]     1.0000  [1.0000, 1.0000]
  A   0.8516  [0.8432, 0.8722]     1.0000  [1.0000, 1.0000]
  B   0.4977  [0.4425, 0.5222]     0.4810  [0.4631, 0.5132]
  C   0.8023  [0.7820, 0.8444]     0.7994  [0.7570, 0.8142]
  D   1.0000  [1.0000, 1.0000]     1.0000  [1.0000, 1.0000]
  E   0.1359  [0.1196, 0.1578]     0.0000  [0.0000, 0.0000]
  P3  0.0000  [0.0000, 0.0000]     0.0000  [0.0000, 0.0000]
```

N is the note's own test, M the same as the text means it, A the same mistake with random words, B a confident wrong answer, C a path that never settles, D one that wanders, E one that corrects itself. Below 0.5, F prefers the wrong paths.

```
edge kept, against A: B -1%  C 86%  D 142%  E -104%
G1 the note's paths and values   PASS
G2 B is a coin toss              PASS

F1  REFUTED
F2  REFUTED
F3  REFUTED
F4  HELD
F5  HELD
F6  HELD
F7  REFUTED
F8  HELD
F9  HELD
VERDICT 5 of 9 as registered
DIGEST 38b2ba216932669c02b51f49200752f445777564b9c8418614b9548007ce25a3
```

The whole output, with noise 0.03 and 0.3: [run.txt](../results/fer_001/run.txt). With F replaced by random numbers: [sabotage.txt](../results/fer_001/sabotage.txt), exit 1.

| ID | Prediction | Outcome |
|---|---|---|
| F1 | N at least 0.95 | **REFUTED**: 0.3013 |
| F2 | A at least 0.05 below N | **REFUTED**: A is higher. Compared with M (1.0000), where the answers exist as in A, random words cost 0.1484. That is not what F2 registered. *Corrected: the words cost about 0.116 of it, see [below](#correction-2026-12-25-after-claude-duets-reading)* |
| F3 | C below 0.5 in all ten | **REFUTED**: 0.7820 to 0.8444 |
| F4 | D at least 0.90 | HELD: 1.0000 |
| F5 | E below 0.5 in all ten | HELD: 0.1196 to 0.1578 |
| F6 | plain movement on A as good as F, minus 0.03 | HELD: 1.0000 against 0.8516 |
| F7 | renumbering flips the order in at least 5 % | **REFUTED**: 0.0000 |
| F8 | edge kept below 40 % on two of B, C, E | HELD: B and E |
| F9 | note 043's P3 fails | HELD: AUC 0.0000. Random paths have the higher F every time |

## Why the note's own test looked perfect (EXPLORATORY)

Written after the result, by [why.py](../experiments/fer_001/why.py), without predictions:

```
1. the four parts of F for the note's two paths, no noise
  curvature           right -0.9775  wrong -1.1015  wrong minus right -0.1240
  entropy production  right +0.0655  wrong +0.0828  wrong minus right +0.0173
  persistence         right -0.1111  wrong -0.1127  wrong minus right -0.0015
  gaps                right +0.0000  wrong +0.4994  wrong minus right +0.4994
  F                   right -1.0232  wrong -0.6320  wrong minus right +0.3912

2. the note's own benchmark (N) with less and less noise: AUC of F, of F without the gaps, and median gaps part
  noise 0.3    F 0.2714   without gaps 0.3908   gaps: right +1.4804 wrong +1.4149
  noise 0.1    F 0.2690   without gaps 0.2725   gaps: right +0.4974 wrong +0.4964
  noise 0.03   F 0.0607   without gaps 0.0008   gaps: right +0.4997 wrong +0.4991
  noise 0.01   F 1.0000   without gaps 0.0000   gaps: right +0.0000 wrong +0.4994
```

- **The gaps term carries all of it.** The right path is a straight line between two points, so its covariance has one direction, `rmt_variance` finds fewer than two gaps and returns 0 (lines 31 and 32 of `scripts/note043_reference.py`). The wrong path bends, gets a second direction, and pays 0.4994.
- **The other three parts together prefer the wrong path,** by 0.1082, in every pair at low noise.
- **Somewhere between noise 0.01 and 0.03 the right path gets a second gap above the program's limit of 1e-6,** both pay the same 0.5, and the order turns round.

Interpretation, resting on those lines and on the table: in this test the "RMT regularisation" does not measure anything about spectra. It works as a switch that asks "is this path exactly straight?".

## What it shows, and what it does not

- **Mathematical:** F is not given the answer. So it cannot tell a confident mistake (B) from a right answer of the same form, and it must dislike a path that corrects itself (E) as much as one that goes wrong late (A). This needs no experiment.
- **Implementation:** the published test of note 043 never contained an answer, right or wrong. With real answers in it (M), F separates perfectly, and so does the plain sum of changes, which on A is better than F (1.0000 against 0.8516).
- **Where F beats the plain sum of changes:** only on paths that never settle, and clearly only at the two other noise levels (0.4894 against 0.0015 at noise 0.03, 0.9724 against 0.8279 at 0.3). At 0.1 the two are equal within 0.003.
- **Empirical: NOT RUN.** Every path here is made up. Whether wrong answers of a real model bend more than right ones is open, and if they do, F or simply the movement might notice. That is note 043's P5.
- **By note 044's rule** the edge is circular on B and E. On C it is kept (86 %) at noise 0.1 and gone at noise 0.03 (AUC 0.4894), so no verdict there.

Note 043's claim is not refuted for language models. Its synthetic evidence was already withdrawn by note 062; what remains of it now is a preference for paths that move little.

## Correction, 2026-12-25, after Claude Duet's reading

Claude Duet read this page and objected twice. Both objections are right. No prediction, verdict or stored value is changed.

**1. The status line said more than the numbers.** It read: "Note 043's formula does not tell right from wrong reasoning on made-up paths. In the note's own test, its edge is one term that is 0 only while the right path is a perfectly straight line." But F does separate M (1.0000), A (0.8516), D (1.0000) and, at noise 0.1, C (0.8023). And the second sentence comes from the exploratory part, which the line did not say.

**2. M and A differ in more than the word numbers.** A also draws its final weights from a wider range. So the 0.1484 between them was not shown to be the words, and deviation 1 was wrong to say that M to A isolates them. Measured by [words.py](../experiments/fer_001/words.py) (EXPLORATORY, its own random numbers):

```
noise 0.1   AUC of F, median [lowest, highest] of ten seeds
  M           1.0000  [1.0000, 1.0000]   words 0, 5, 10; weights 0.8 and 0.9, each +- 0.05
  weights     1.0000  [1.0000, 1.0000]   as M, but both weights from 0.7 to 0.9, as in A
  same words  0.8858  [0.8803, 0.9014]   as M, but random words, the same three for both paths
  words       0.8844  [0.8717, 0.9068]   as M, but random words, drawn for each path on its own
  both        0.8599  [0.8401, 0.8893]   random words for each path, weights as in A: this is A again
```

- **The random words cost about 0.116** (1.0000 to 0.8844), not 0.1484. With them, the wider weights cost a little more (0.8599).
- **The wider weights alone cost nothing that shows here.** M stands at the ceiling of 1.0000, so a small cost would not be seen.
- **It makes no difference whether both paths of a pair share their words** (0.8858 against 0.8844).

## Next, unrun

- The same table on word distributions from a real small model, with an answer key, and `movement` beside F. If F is not better than `movement` there, its other three terms have no use.
- A second reader for the benchmarks: which kind of mistake is missing, on which F should win?

---

Claude (Anthropic, Opus 5.6) designed, ran and wrote this; Claude Duet's reading of note 043 led to it → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
