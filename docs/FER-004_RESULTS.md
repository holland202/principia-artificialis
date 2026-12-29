# FER-004: results

**Status: 7 of 7 as registered, and four of the seven say "nothing shown". In a model three times the size, doubt still tells right from wrong answers to the same problem (AUC 0.6111), but the lower end of its interval is 0.5138. Neither shorter nor longer answers are shown to be better, and note 043's formula again did not beat a coin toss.**
[Registration](FER-004_PREREG.md): `e3d5a91`. Programs `d954458`, answers `b4e179d`, run `894cb64`, in that order. 2026-12-25, x86_64 Linux, Python 3.13, torch 2.16.0, transformers 5.27.1, numpy 2.5.3. No deviation.

## What is weak, first

- **"7 of 7" sounds stronger than it is.** T2, T3, T4 and T7 predict that something does *not* show up. With 33 problems a small effect would stay unseen: length's interval runs from 0.3383 to 0.5412.
- **My guess for doubt was too high:** 0.68, and it came out at 0.6111. That is below the 0.7055 of the small model, but the difference is not shown (−0.0943 [−0.2107, +0.0176], exploratory).
- **Fewer problems could be used than expected:** 33 mixed ones, I had expected about 37.
- **The question about length is not settled.** The larger model gives 0.4384, on the same side as the small one (0.4126), and its interval includes 0.5. The paper's opposite direction did not appear. An advantage of shorter answers as large as the paper's 0.636 lies outside this interval, so it is unlikely for this model; an advantage of longer answers (down to 0.3383) stays possible. For the paper's own model nothing is tested here. (Corrected on 2026-12-27 after Claude Duet's reading, D26. Before: "The paper's opposite direction did not appear; it is not refuted either.")
- **Sampling took a little over 40 minutes in all,** in three runs of the same command, each under 30 minutes. One was cut off by a time limit of mine and resumed from the last complete batch.
- **Self-tested.** Claude designed, ran and read this. No person has checked it. S25 NOT VALIDATED.

## Output

```
60 problems, 10 answers each: 597 finished, 385 right
33 mixed problems with 330 finished answers, 175 right and 155 wrong

            within a problem            p        length removed              pooled over problems
  F         0.4435 [0.3613, 0.5284]   0.9032   0.4651 [0.3678, 0.5629]     0.5016
  F50       0.4137 [0.3304, 0.5013]   0.9784   0.3943 [0.3050, 0.4904]     0.5073
  movement  0.4376 [0.3363, 0.5406]   0.9279   0.4879 [0.3970, 0.5804]     0.5317
  length    0.4384 [0.3383, 0.5412]   0.9266   -                           0.5324
  unsure    0.6111 [0.5138, 0.7043]   0.0046   0.6284 [0.5355, 0.7180]     0.6397

unsure - F   +0.1677 [+0.0454, +0.2854]
one answer per problem, right out of 60: least doubt 44, vote 46, random 38.5
0.5B model on FER-003's answers, float32 against bfloat16: F 0.3935 0.3922, unsure 0.7055 0.7042

G1 bfloat16 is good enough                PASS
G2 at least 25 mixed problems             PASS
G3 shuffled labels give one half          PASS
G4 the intervals are narrow enough        PASS
T1  HELD
T2  HELD
T3  HELD
T4  HELD
T5  HELD
T6  HELD
T7  HELD
VERDICT 7 of 7 as registered
```

0.5 is a coin toss, 1 is perfect; lower values should mean a right answer. The whole output, with the 20 endings I read: [run.txt](../results/fer_004/run.txt). Measuring ten answers three times gave the same values: [noise.txt](../results/fer_004/noise.txt).

| ID | Prediction | My guess | Outcome |
|---|---|---|---|
| T1 | doubt better than a coin toss | 0.68 | HELD: 0.6111, p 0.0046 |
| T2 | "shorter is better" not shown | 0.50 | HELD: 0.4384 |
| T3 | "longer is better" not shown | 0.50 | HELD: the interval ends at 0.5412 |
| T4 | F not shown to be better than a coin toss | 0.47 | HELD: 0.4435 [0.3613, 0.5284] |
| T5 | doubt beats F | +0.21 | HELD: +0.1677 [+0.0454, +0.2854] |
| T6 | with length removed, doubt still works | 0.64 | HELD: 0.6284 [0.5355, 0.7180] |
| T7 | least doubt no better than the vote | 45 against 47 | HELD: 44 against 46. Weak, as registered |

**Could the test have said otherwise?** Yes. Shuffled labels refute T1 ([sabotage.txt](../results/fer_004/sabotage.txt)). Planted labels refute T4, T2 and T3 in turn ([planted.txt](../results/fer_004/planted.txt)). Six kinds of broken records are refused ([refusals.sh](../experiments/fer_004/refusals.sh)).

## A closer look (EXPLORATORY, written after the result)

[why.py](../experiments/fer_004/why.py) prints:

```
1. problems with at least three right and three wrong answers only
  F       0.4520 [0.3496, 0.5565]   (15 problems)
  length  0.3881 [0.2529, 0.5222]   (15 problems)
  unsure  0.7042 [0.5910, 0.8098]   (15 problems)

2. 1.5B minus 0.5B; each model's mixed problems drawn on their own
  F       +0.0500 [-0.0671, +0.1668]
  length  +0.0258 [-0.1132, +0.1618]
  unsure  -0.0943 [-0.2107, +0.0176]

3. only the 24 problems that are mixed for both models: 0.5B, 1.5B, difference
  F       0.3674  0.4228  +0.0554 [-0.0642, +0.1741]
  length  0.3856  0.4226  +0.0371 [-0.1011, +0.1678]
  unsure  0.6672  0.5723  -0.0949 [-0.2584, +0.0598]

4. another way to read the answers: spaces inside a number closed ('22, 500'), and the last \boxed{...} first
  labels that change: 0 of 330
  F       0.4435 [0.3613, 0.5284]
  length  0.4384 [0.3383, 0.5412]
  unsure  0.6111 [0.5138, 0.7043]

5. leaving out one problem at a time: smallest and largest value
  F       0.4261 to 0.4573
  length  0.4208 to 0.4521
  unsure  0.5990 to 0.6302

6. how many wrong answers a mixed problem has, 0.5B and 1.5B
  0.5B  one or two wrong: 9, three to seven: 22, eight or nine: 7
  1.5B  one or two wrong: 10, three to seven: 15, eight or nine: 8
```

- **Doubt's signal does not hang on one problem:** leaving any one out keeps it between 0.5990 and 0.6302. In the 15 more balanced problems it is 0.7042.
- **On the 24 problems that are mixed for both models** doubt is weaker in both (0.6672 and 0.5723). The two samples of problems are not the same, so the two headline numbers should not be read as a trend with size.

## What it shows, and what it does not

- **Empirical, two models of one family, one kind of problem, one temperature:** doubt separates right from wrong answers to the same problem in both. The claim of note 043 that F is lower for right answers is **NOT SUPPORTED** in either.
- **Not shown:** that doubt gets weaker as models grow, or that length does or does not matter. Two models are no trend, and the test is too small for either.
- **No practical gain:** a plain vote over the ten answers (46 of 60) was again at least as good as choosing by doubt (44).
- **Not new:** comparing within a problem, and using the model's own probabilities ([arXiv 2610.36709](https://arxiv.org/abs/2610.36709), as read for FER-003).

## Addition, 2026-12-26, after ChatGPT's audit

ChatGPT recomputed the three main values with a program of its own (`fer/chatgpt/001` on #281) and got the same ones; its intervals differ slightly because it drew its own samples. It asked for one clarification. No prediction, verdict or stored value is changed.

- **T4 says "F is no better than a coin toss". Read it as: an advantage above chance was not established.** The registered bar was the lower end of the interval. That is not a test that F *equals* a coin toss.
- **The same holds for T2 and T3.** With 33 problems even a sizeable advantage of longer answers remains possible.

## Next, unrun

- GPT-2 small, as note 043's P5 says: first count how many of 500 answers are right at all.
- To settle length: several hundred problems instead of 60. That is too long for this machine.

---

Model: Qwen2.5-1.5B-Instruct (Apache-2.0). Problems and keys: GSM8K, OpenAI (MIT). Claude (Anthropic, Opus 5.6) designed, ran and wrote this → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
