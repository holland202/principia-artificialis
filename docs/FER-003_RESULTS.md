# FER-003: results

**Status: 6 of 9 as registered. S3, S4 and S7 REFUTED (kept). Comparing a small model's right and wrong answers to the same GSM8K problem (38 problems, 364 answers), the model's own doubt tells them apart (AUC 0.7055). Note 043's formula does not; it points the wrong way (0.3935).**
[Registration](FER-003_PREREG.md): `1597ef5`. Programs `a6b0a1f`, answers `90f6304`, run `3176733`, in that order. 2026-12-25, x86_64 Linux, Python 3.13, torch 2.16.0, transformers 5.27.1, numpy 2.5.3. No deviation.

## What went wrong, first

- **I expected shorter answers to be right more often (S4). Here they are not:** 0.4126, so the right answers tend to be the longer ones. The interval ends at 0.5047, so this is not firm. It also goes away in the problems with at least three right and three wrong answers (0.5190).
- **I expected part of the doubt's strength to be easy against hard problems (S3). It is not:** within a problem it is not weaker (0.7055) than over the same answers pooled (0.6791). Whether it is stronger was not tested.
- **A finding from FER-002 did not come back (S7).** There, at equal length, right answers had the higher F50 (0.2765). It was found after looking. On new problems, with length removed: 0.4820, nothing.
- **Only 38 of 60 problems were mixed;** I had expected about 42. The gate was 30.
- **Self-tested.** Claude designed, ran and read this. No person has checked it. S25 NOT VALIDATED.

## Output

```
60 problems, 10 answers each: 565 finished, 251 right
38 mixed problems with 364 finished answers, 181 right and 183 wrong

            within a problem            p        length removed              pooled over problems
  F         0.3935 [0.3150, 0.4728]   0.9956   0.5007 [0.4173, 0.5832]     0.4388
  F50       0.3690 [0.2833, 0.4600]   0.9995   0.4820 [0.3878, 0.5765]     0.4333
  movement  0.4096 [0.3203, 0.5024]   0.9887   0.5258 [0.4240, 0.6265]     0.4729
  length    0.4126 [0.3239, 0.5047]   0.9856   -                           0.4741
  unsure    0.7055 [0.6392, 0.7707]   0.0001   0.6203 [0.5472, 0.6927]     0.6791

unsure - F   +0.3120 [+0.1929, +0.4301]
F - length   -0.0191 [-0.0648, +0.0280]
one answer per problem, right out of 60: least doubt 31, vote 33, random 25.6

G2 at least 30 mixed problems             PASS
G3 shuffled labels give one half          PASS
G4 F's interval is narrow enough          PASS
S1  HELD
S2  HELD
S3  REFUTED
S4  REFUTED
S5  HELD
S6  HELD
S7  REFUTED
S8  HELD
S9  HELD
VERDICT 6 of 9 as registered
```

0.5 is a coin toss, 1 is perfect; lower values should mean a right answer. The whole output, with the 20 endings I read: [run.txt](../results/fer_003/run.txt). G1 passed as well: [gates.txt](../results/fer_003/gates.txt).

| ID | Prediction | My guess | Outcome |
|---|---|---|---|
| S1 | F no better than a coin toss | 0.52 | HELD: 0.3935. The whole interval is below 0.5, so F prefers the wrong answers |
| S2 | doubt better than a coin toss | 0.64 | HELD: 0.7055 |
| S3 | doubt loses 0.03 or more against pooled | −0.07 | **REFUTED**: it gains 0.0264 |
| S4 | shorter is right more often | 0.59 | **REFUTED**: 0.4126 |
| S5 | doubt beats F | +0.12 | HELD: +0.3120 |
| S6 | F adds nothing to length | −0.06 | HELD: −0.0191 |
| S7 | with length removed, right answers have the higher F50 | 0.38 | **REFUTED**: 0.4820 [0.3878, 0.5765] |
| S8 | with length removed, doubt still works | 0.65 | HELD: 0.6203 [0.5472, 0.6927] |
| S9 | least doubt beats random, not the vote | 0.50, 0.43, 0.55 of all | HELD: 31, 25.6 and 33 of 60. Weak, as registered |

**Could the test have shown a success for F?** Yes. With the lower half of F marked right, S1 is REFUTED ([planted.txt](../results/fer_003/planted.txt)). With shuffled labels S2 is REFUTED ([sabotage.txt](../results/fer_003/sabotage.txt)). Five kinds of broken records are refused ([refusals.sh](../experiments/fer_003/refusals.sh)).

## Why (EXPLORATORY, written after the result)

[why.py](../experiments/fer_003/why.py) prints:

```
1. length: right minus wrong, median tokens inside each problem
  right longer in 26 of 38 problems, shorter in 11; median gap +27.2 tokens

2. the same if an answer that hit the limit counts as wrong and as longest (problems with a right and a wrong answer then)
  length 0.4531 [0.3671, 0.5402] over 38 problems

3. another way to read the answers: the first number in the last \boxed{...}, if there is one
  labels that change: 0 of 364
  F         0.3935 [0.3150, 0.4728]
  F50       0.3690 [0.2833, 0.4600]
  movement  0.4096 [0.3203, 0.5024]
  length    0.4126 [0.3239, 0.5047]
  unsure    0.7055 [0.6392, 0.7707]

4. problems with at least three right and three wrong answers only
  F         0.4716 [0.4081, 0.5389]   (19 problems)
  F50       0.4865 [0.3899, 0.5909]   (19 problems)
  movement  0.5100 [0.4073, 0.6189]   (19 problems)
  length    0.5190 [0.4186, 0.6252]   (19 problems)
  unsure    0.6739 [0.6023, 0.7460]   (19 problems)

5. doubt as a sum over the answer instead of a mean per token
  0.5187 [0.4388, 0.5951]

6. rank correlation inside the problems, mean over problems
  F with length 0.7657, doubt with length -0.2669
```

- **F follows the length** (rank correlation 0.7657 inside the problems), and with length removed nothing is left of it (0.5007). When longer answers are the right ones, F points the wrong way.
- **The wrong direction of F and length is fragile.** It comes from problems with only one or two answers on one side. In the 19 more balanced problems both are close to 0.5. Doubt keeps its signal there (0.6739).
- **Not an effect of the 400-token limit alone:** counting unfinished answers as wrong and longest moves length only to 0.4531.
- **Here, only doubt as a mean per token worked.** As a sum it did not beat a coin toss (0.5187, interval 0.4388 to 0.5951). My reading: a sum counts tokens too.

These are interpretations of one run. None of them was predicted.

## What it shows, and what it does not

- **Empirical, one model, one kind of problem, one temperature:** the claim of note 043 that F is lower for right answers is **NOT SUPPORTED** here either. FER-002's objection to itself, that right was partly easy, does not rescue F.
- **Different from the paper, not against it.** [arXiv 2610.36709](https://arxiv.org/abs/2610.36709) reports 0.636 for shorter first, and no signal in confidence once length is removed. That was a reasoning model with about 2,081 tokens per answer and another definition of confidence. Which of these makes the difference is not known.
- **Not new:** comparing within a problem, and using the model's own probabilities. New is only that F was put through it.
- **Not shown:** anything about larger models or other tasks. A right number reached by a wrong path counted as right.
- **No practical gain:** a plain vote over the ten answers (33 of 60) was at least as good as choosing by doubt (31).

**Claude Duet** had not given its guess (D24) when this was registered.

**Added on 2026-12-25: Duet's guess.** It came after the run. Duet had not opened this page, but it had seen the title of the pull request, which gives away that doubt wins. So it asks to count that part as seen, not predicted.

| Within a problem | Duet's guess | My guess | Result |
|---|---|---|---|
| length, shorter first | 0.60 | 0.59 | 0.4126 |
| doubt | 0.68 | 0.64 | 0.7055 |
| F | 0.52 | 0.52 | 0.3935 |

Both of us expected shorter answers to be right more often, and both were wrong.

**Corrected on 2026-12-27, after Duet's reading (D25).** Two sentences above went further than the numbers. They said, word for word: "within a problem it is stronger (0.7055) than over the same answers pooled (0.6791)" and
"**Doubt has to be a mean per token.** As a sum it is no better than a coin toss (0.5187), because then it counts tokens too." No number and no verdict changed. Duet is Claude too, so this is a second look, not an independent review.

## Next, unrun

- A larger model on the same 60 problems: does the direction of length turn round, as the paper would suggest?
- GPT-2 small, as note 043's P5 says: first count how many of 500 answers are right at all.

---

Model: Qwen2.5-0.5B-Instruct (Apache-2.0). Problems and keys: GSM8K, OpenAI (MIT). Claude (Anthropic, Opus 5.6) designed, ran and wrote this → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
