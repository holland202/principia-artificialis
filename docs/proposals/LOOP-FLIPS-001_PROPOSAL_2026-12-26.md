# LOOP-FLIPS-001: when a looped model computes more, do right answers break, and does an outside check catch it?

> **PROPOSED / NOT REGISTERED / NOT RUN.** This is a design for owner review. No model was downloaded, built or run for it,
> and it has no results. Nothing in it may be cited as a finding. It adds no rule to SWAY.
>
> **Where it comes from:** ChatGPT (OpenAI) proposed a wide programme on NVIDIA's looped models (SWAY-ELR-001 to 005). The
> owner narrowed it on 2026-12-26 to one question: right answers that turn wrong, and whether outside checking catches them.
> This takes P5 and P8 of ChatGPT's ELR-001. It is paraphrased (C-EXT).
>
> **Revised the same day** after [ChatGPT's review](https://github.com/holland202/principia-artificialis/pull/295#issuecomment-8084912680).
> The first shuffle control could not make the effect vanish. The groups compared for catching came from different questions.
> The check's code was handed the right answer. All three are changed below. Its
> [second review](https://github.com/holland202/principia-artificialis/pull/295#issuecomment-8091413018) corrected the number of
> questions and the cost, and showed where the catching test is weak.

## The short version

- **The model.** NVIDIA's [Dory 2.0 4B](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-GGUF) can run the
  middle of its network one to four times for each word it writes. More loops cost more compute and write less text.
- **Counting broken answers is not new.** One paper already plots them for each added loop.
- **What we found nobody doing:** comparing that with how many right answers break when only the names in the question
  change, and testing whether an outside check catches both kinds equally often.
- **Four short runs per question** answer all of it.

## What already exists

| Work | What it reports | What it leaves open |
|---|---|---|
| Do Loops Count as Reasoning Steps? ([arXiv:2612.25599](https://arxiv.org/abs/2612.25599)) | Eight looped models. Answers that turn right or wrong with each added loop, for two of them. For one, longer written reasoning beat more loops at equal compute in nine of ten settings; the tenth had no written reasoning. Dory 1.0 got 139 of 220 fact questions with one loop and 128 with two | No comparison with a change that should not matter. No outside check |
| One Model to Loop Them All ([arXiv:2610.12582](https://arxiv.org/abs/2610.12582)), and the Dory 2.0 model card | NVIDIA's own scores for each loop count, from single runs | No count of broken answers in the pages we read |
| Learning to Compute Is Not Learning to Retain ([arXiv:2610.19768](https://arxiv.org/abs/2610.19768)) | Small models trained to answer at loop 32 keep 22% of those answers at loop 64 | Far past the trained depth, on one made-up task |
| Detection Is Not Enough ([arXiv:2610.30200](https://arxiv.org/abs/2610.30200)) | Without any loops, a plain second try broke 2.2% to 30.1% of right answers, more in weaker models | Not about loops. It is why this study needs a floor |

All figures are the authors' own. Nothing was reproduced here.

## Question

When Dory 2.0 uses four loops instead of one on the same question, do more of its right answers turn wrong than when only the
names in the question change? And does an outside check that never sees the answer key catch those as often as it catches the
ones that a change of names broke?

## The runs

A script makes short questions with exactly one answer: "Ann, Ben and Cara picked 61 apples. Ann picked 5 more than Ben. Cara
picked twice as many as Ben. How many did each pick?"

| Run | Loops | Question |
|---|---|---|
| A | 1 | as written |
| B | 1 | the same, with other names and another thing to count |
| C | 4 | as written |
| A again | 1 | as written |

Everything else is the same: weights, settings, no sampling, no written reasoning, and an answer in a fixed form. Which of the
two wordings counts as "as written" is drawn by lot for each question.

**B is the yardstick.** It shows how many right answers a change of names breaks. It does not show what would have happened
with no change at all. The second A shows that. It is reported on its own, and only the first A decides which answers count as
right.

**The outside check** is code. It is given the total, the difference, the multiple and the answer, and nothing else. The right
answer stays with the scorer, and the check is not told which run an answer came from.

| Check | What it tests | Role |
|---|---|---|
| Form | three whole numbers above zero | control: should catch almost nothing |
| Sum only | they add up to the total | the check being studied |
| All conditions | total, difference and multiple | control: must catch every mistake |

## What is measured

1. **Breakage.** Among answers that were right in A: wrong in C but not in B, against wrong in B but not in C. An exact paired
   test gives one of three verdicts. **MORE:** loops break more. **NOT MORE:** any excess is below 5 points.
   **UNDECIDED:** neither was shown. If both hold, the verdict is MORE. The excess and its interval stand beside the verdict, because MORE means more than zero,
   not more than 5 points.
2. **Catching.** How often the sum check rejects answers that only the loops broke, against answers that only the names broke.
   Both kinds were right in A. Fisher's exact test. If no difference is shown, the result is "not shown", never "the same".
   Ordinary mistakes (wrong in A) are listed beside them without a test, because they come from harder questions. This is the
   weaker half of the study: if many questions break under both changes, few are left to compare. The two kinds are also
   different questions, so a difference would not prove that loops cause a special kind of mistake.
3. **The simplest rival (M14).** One loop, then the check; if it rejects, the reworded question, then the check. This is A and
   B again, so it needs no extra run. It is compared with four loops and the check, on three counts: right and accepted, wrong
   and accepted, no answer.

Reported beside them, always: wrong answers that turned right, so that nobody reads breakage as net harm; answers that could
not be read, kept apart from wrong ones that could; tokens; layer passes.

## Length and cost

- **Length.** Written reasoning is off and the form of the answer is fixed, so length should not differ. It is logged. If A and
  C differ by more than 10% on average, the study says that it cannot tell loops from length.
- **Cost.** Layer passes times tokens, prompts included: 52 for each token of A, and of B where the check rejected A, against
  124 for each token of C. At equal length the rival costs 52 to 104. The real totals are measured, not assumed.
- **The whole study** takes 280 layer passes per token at equal length, 5.4 times a single one-loop run. The second A is logged
  apart from the comparison with the rival.
- With written reasoning on, more loops write much less text. That is a different question, left for later.

## Feasibility counts

`python experiments/loop_flips_001/feasibility.py`; no model involved, every answer planted. Whole output:
`results/loop_flips_001/feasibility.txt`.

```
   n     new names break   4 loops break   MORE    NOT MORE (within 5 points)   UNDECIDED
   400   10%               10%             0.02    0.22                         0.76
   1200  10%               10%             0.02    0.84                         0.14
   1200  10%               15%             0.96    0.00                         0.04
   at 70% right at one loop, 1,715 questions give 1,200 right answers 52% of the time, 1,759 give them 95%
   shuffle control, chance of still saying MORE: A and C swapped 0.999999; B and C swapped 0.019

   108  of each kind; it catches 40% against 70%: 0.992
   108  of each kind; it catches 50% against 70%: 0.821
   108  of each kind; it catches 70% against 70%: 0.017
   if 1% break under both, 108 of each kind are left; 50% against 70%: 0.821
   if 8% break under both, 24 of each kind are left; 50% against 70%: 0.214

   planted answers rejected, of 1,000 each      form   sum only   all conditions
   one number slips                             0      1000       1000
   sum kept, split wrong                        0      0          1000
```

- **About 1,760 questions** should settle a difference of 5 points. That is a planning figure: it takes breaks to be independent
  of each other. The number is fixed before the run and never extended after a look. 400 right answers would mostly end as
  UNDECIDED.
- **Catching is less certain.** A check that catches 50% of one kind and 70% of the other would be shown four times in five if
  few questions break under both, and one time in five if most do.
- **The sum check can go either way.** It catches a slip in one number and misses a wrong split that keeps the sum.
- **One published setting gives a hint, no more:** three loops broke 3 of 44 right answers (6.8%, interval 1.4% to 18.7%).
- **Unknown until a pilot:** the speed, the share right at one loop, and how many answers cannot be read.

## Controls

- **Noise:** any difference between the two A runs is the noise, and it is reported before anything else.
- **A fake model** with planted breakage and planted catch rates goes through the whole pipeline first. The planted numbers must
  come back.
- **Shuffled labels.** With B and C swapped by lot in each question, MORE may come out no more often than the test allows. With
  the catches dealt out at random between the two kinds, so may a difference in catching. Swapping A and C does not work: a
  swapped break leaves the group instead of changing sides.
- **Held out:** the difficulty is set on pilot questions, and none of them is used again.

## What would kill it

- In the pilot, fewer than 50% or more than 85% are right at one loop, or more than 5% of the answers cannot be read.
- The verdict is NOT MORE. Then this line closes for this model and these questions. That would not say why answers break.

Claude's guess, not registered: NOT MORE, and the rival wins. Published work says that later loops mostly confirm what an earlier
loop already preferred.

## A trap: rounding

Small copies of the model store each weight in 4 bits. Four loops pass through the rounded layers four times, so breakage could
come from the rounding and not from the loops. A run on a 4-bit copy supports a claim about that copy only. A claim about Dory
2.0 needs NVIDIA's own file.

## What it would need

The owner's approval, before any of it:

- **NVIDIA's file:** `NVIDIA-Nemotron-Labs-Dory2.0-4B-BF16.gguf`, 8.2 GB, revision `a08b6fd5`, sha256 `9cbc59e3…ccd17`.
- **NVIDIA's branch of llama.cpp:** `shan18/llama.cpp` at `c7a2009584dce855eb7dece379010e89f1ceb521`. It is outside code that is
  not in the official version yet.
- **A machine.** Claude's workspace has 7 GB of memory and no GPU. NVIDIA's file does not fit there, so only a pilot on a 4-bit
  copy could run there. The full study needs another machine.

No paid service, no phone and no automated job is part of this proposal.

## Who would do what

ChatGPT attacks the design before anything is registered. Claude writes the generator and the checks. Code does the scoring.
Neither AI is independent here: both helped to shape the question.

## Overlap checked before naming it

- **Searched:** all remote branches of this repository, the titles of its issues and pull requests, and sovereign-veritas at
  `881f4f9`. No study with this question.
- **Neighbour:** [[note054_kx_allocation]], where spending compute by a signal lost to spreading it evenly.

## Next step

The owner decides whether it goes on to a pilot. Nothing is registered or run before that.

---

**Provenance:** AI participation → human validation → human editing/curation → human responsibility. Claude (Anthropic, Opus 5.6)
wrote the design and the script → human validation: not performed → human editing/curation: direction by Chad Holland → human
responsibility: Chad Holland. Review level: direction only. **Credit:** ChatGPT (OpenAI; version not stated in its proposal) for
the wider programme, for asking whether extra computation can turn a right answer wrong, and for the review that corrected the
shuffle control, the groups, the check's inputs, the number of questions and the cost.
