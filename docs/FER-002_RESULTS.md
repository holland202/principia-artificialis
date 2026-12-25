# FER-002: results

**Status: 7 of 9 as registered. R2 and R7 REFUTED (kept). On 463 finished GSM8K answers of a small real model, note 043's formula did not beat a coin toss at the registered bar (AUC 0.5439, p 0.0558; the bar was p below 0.01). The length of the answer does (0.6243), and the model's own doubt does it best (0.7256).** *Reworded on 2026-12-25, see [the correction](#correction-2026-12-25-after-claude-duets-reading).*
[Registration](FER-002_PREREG.md): `afb05fa`. [Deviation 1](FER-002_DEVIATION_1.md) (memory) before any value was read: `c2d76bf`. Run on 2026-12-25, x86_64 Linux, Python 3.13, torch 2.16.0, transformers 5.27.1, numpy 2.5.5: `65e7a54`.

## What went wrong, first

- **I expected F to be better than a coin toss (R2), because it grows with the length.** It does not even manage that.
- **I expected the numbering of the words not to matter (R7), and it does.** With the tokens numbered in another random order F scores 0.6045, 0.6070 and 0.6004 instead of 0.5439. A number that means nothing decides how good F looks.
- **This is not the test that note 043 registered.** Its P5 names GPT-2 small. I used Qwen2.5-0.5B-Instruct, because an AUC needs right answers and I expected GPT-2 small to give almost none. That was not tried.
- **My answer checker is wrong at least once.** Line 412 of the test set is right and is marked wrong ("\boxed{5} dozens of cookies to last her for 30 days"). Another way of reading the answers changes 2 of 463 labels and no conclusion (below).
- **The first measuring program ran out of memory,** see deviation 1.
- **Two of my first eleven broken copies of the judge went unnoticed.** `refusals.sh` was added after the run and catches both: 11 of 11.
- **Self-tested.** Claude designed, ran and read this. No person has checked it. S25 NOT VALIDATED.

## Output

```
test: 463 of 500 finished, 225 right and 238 wrong; training: 193 of 200 finished, 128 right
length, median: right 220, wrong 253 tokens

            AUC     p        within length groups   all 500, unfinished counted as wrong
  F         0.5439  0.0558   0.4511                 0.5754
  F50       0.5361  0.0921   0.2765                 0.5921
  movement  0.6162  0.0001   0.4737                 0.6672
  length    0.6243  0.0001   0.5075                 0.6748
  unsure    0.7256  0.0001   0.7837                 0.7113
  parts of F alone: curvature 0.5436, entropy production 0.5415, persistence 0.7286, gaps 0.5579
  share of F's spread, sd of each weighted part: 1.002e+05, 1196, 6.727e-05, 3.656

F - length          -0.0804 [-0.1258, -0.0357]
unsure - F          +0.1817 [+0.1059, +0.2607]
fitted F 0.7633, fitted rival 0.7741, difference -0.0109 [-0.0282, +0.0072]
fitted weights (standardised; the note wants all four above 0): -0.180, +0.738, +0.797, +0.274; rival: +0.793, +0.742
rank correlation of F with its curvature part 0.9999, with length 0.6403
AUC of F with the token numbers shuffled: 0.6045, 0.6070, 0.6004
```

0.5 is a coin toss, 1 is perfect. In every row a lower value should mean a right answer. The whole output, with the 20 answers I read: [run.txt](../results/fer_002/run.txt). Gates G2 to G4 passed there, G1 and the noise check in [gates.txt](../results/fer_002/gates.txt).

| ID | Prediction | Outcome |
|---|---|---|
| R1 | AUC of F below the note's 0.80 | HELD: 0.5439 |
| R2 | F better than a coin toss, p below 0.01 | **REFUTED**: p 0.0558 |
| R3 | F adds nothing to length | HELD: −0.0804, F is worse |
| R4 | within length groups below 0.60 | HELD: 0.4511 |
| R5 | the model's doubt better by 0.03 or more | HELD: +0.1817 |
| R6 | F is almost only its curvature part | HELD: 0.9999 |
| R7 | shuffled numbering moves the AUC by less than 0.03 | **REFUTED**: by 0.0565 to 0.0631 |
| R8 | fitted weights no better than length and doubt, fitted | HELD: −0.0109 |
| R9 | one fitted weight has the wrong sign | HELD: the curvature's. Weak, as registered |

**Could the test have shown a success?** Yes. With the lower half of F marked as right, R1 is REFUTED ([planted.txt](../results/fer_002/planted.txt)). With shuffled labels nothing is judged ([sabotage.txt](../results/fer_002/sabotage.txt)).

## Why (EXPLORATORY, written after the result)

[why.py](../experiments/fer_002/why.py) prints:

```
1. at equal length (five groups), 95 % bootstrap interval; below 0.5: the RIGHT answer has the higher value
  F         0.4511 [0.3999, 0.5122]
  F50       0.2765 [0.2364, 0.3340]
  movement  0.4737 [0.4250, 0.5438]
  unsure    0.7837 [0.7336, 0.8224]

2. movement per step, whole set
  AUC 0.3389 [0.2906, 0.3893]; median right 1.9829, wrong 1.9707 (2 is the most possible)
  rank correlation with unsure -0.2842

3. the note's persistence part alone, and what it measures
  AUC 0.7286, unsure 0.7256, rank correlation of the two 0.9954

4. another way to read the answers: the first number in the last \boxed{...}, if there is one
  labels that change: 2; AUC then: F 0.5458, F50 0.5329, movement 0.6128, length 0.6211, unsure 0.7234
```

- **In real text there is no smooth path.** From one token to the next almost all of the probability moves to other words: 1.98 of at most 2. The note, and FER-001's made-up paths, picture a distribution that glides towards an answer. So summing the changes mostly counts tokens.
- **At equal length the sign turns round, for the 50-word version clearly:** right answers have the higher F50 (0.2765). A model that is sure of every word jumps more, not less.
- **One of the four parts does carry a signal.** The note calls it persistence; in the code it is the mean standard deviation of the distributions, so it says how peaked they are. It orders the answers almost exactly as the model's doubt does (0.9954). In F it drowns: its spread is 6.727e-05, the curvature part's 1.002e+05.

These are interpretations of one run. None of them was predicted.

## What it shows, and what it does not

- **Implementation:** the note's own function, with its own weights, computed over the full vocabulary (equal to the original within 2.3e-13 on 22 small paths).
- **Empirical, one model, one kind of problem:** note 043's claim that F is lower for right answers is **NOT SUPPORTED** here. The weights can be fitted, and then F gets to 0.7633, but so do two cheap numbers (0.7741).
- **Not shown:** anything about larger models, other tasks, or attention matrices. The note wanted two of the four parts from the attention matrix; its code never did that, and neither did I.
- **Mixed problems:** each problem was answered once. So "right" is partly "easy". Length and doubt may measure how hard a problem is, not whether this answer is wrong.

**Not new:** that length and the model's own probabilities predict right answers is known (see the two papers in the registration). New here is only the check of note 043's formula.

## Correction, 2026-12-25, after Claude Duet's reading

Claude Duet read this page and objected to the status line, which said: "note 043's formula does not tell right from wrong better than a coin toss (AUC 0.5439, p 0.0558)". That is right: **missing the bar is not the same as showing that F is a coin toss.** No prediction, verdict or stored value is changed.

- **How large an edge could F have?** Up to about 0.60. [interval.py](../experiments/fer_002/interval.py) (EXPLORATORY) prints, for the 463 answers:

```
F       0.5439 [0.4906, 0.5972]
F50     0.5361 [0.4836, 0.5892]
length  0.6243 [0.5733, 0.6739]
unsure  0.7256 [0.6783, 0.7718]
```

- **Two numbers above point to a small edge:** 0.5754 when unfinished answers count as wrong, and 0.6004 to 0.6070 with the tokens numbered in another order. All of them stay below length counted the same way (0.6748 and 0.6243).
- **At equal length the 50-word version does carry a signal, the wrong way round** (0.2765, exploratory). "No better than a coin toss" hid that. It did not come back on other problems in FER-003 (0.4820).

## Next, unrun

- Several answers to the same problem, compared within the problem. Then easy and hard problems no longer mix, and it shows whether doubt still wins.
- GPT-2 small, as P5 says: first count how many of 500 answers are right at all.

---

Model: Qwen2.5-0.5B-Instruct (Apache-2.0). Problems and keys: GSM8K, OpenAI (MIT). Claude (Anthropic, Opus 5.6) designed, ran and wrote this → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
