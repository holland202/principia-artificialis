# LOOP-001: does a looped model get surer of its wrong answers?

**Status: PLAN, version 1. NOT APPROVED, NOT RUN.** Nothing has been downloaded or scored.

## The question in plain words

NVIDIA's Dory2.0 4B works over every word one to four times. You choose how often. More loops make it more often right. Do they also make it surer of the answers it gets wrong?

## What is known already

| Source | What it found | What it leaves open |
|---|---|---|
| [arXiv 2612.36998](https://arxiv.org/abs/2612.36998), Ni and others, 22 December 2026 | On another looped model, more loops made it less sure of wrong answers and about as sure of right ones. The model stated its confidence itself. | One model with 26.4 billion parameters. No Dory2.0, no compressed copy, no phone. |
| [arXiv 2612.47240](https://arxiv.org/abs/2612.47240), NVIDIA, 29 December 2026 | Dory2.0's average score rises from 43.3 at one loop to 58.6 at four, mostly with the second loop. | The pages I read hold nothing about confidence. |

So the idea is not new. This is an independent repeat on a second model, with confidence read from the word probabilities instead of asked for.

## Setup

- **Model:** NVIDIA's own 4-bit file, `NVIDIA-Nemotron-Labs-Dory2.0-4B-NVFP4.gguf`, SHA-256 `aaead52ec3c5552a924b49994b89ed8b94c36cdec750f08582c03bc1a4551715`.
- **Program:** NVIDIA's branch of llama.cpp at commit `98738892f86939ae07284cf42bee617f5e3fa748`, processor only. The phone's graphics chip gave wrong text in the VK-1 test of 6 October, so it stays off.
- **Questions:** multiple choice with four answers from MMLU (`cais/mmlu`, MIT license). Order fixed by the SHA-256 of each question's text, so nobody can choose.
- **Each question** is asked once at 1, 2, 3 and 4 loops, thinking switched off. The answer is the letter A, B, C or D with the highest probability. The confidence is that probability divided by the sum of the four.

## How many questions

20 practice questions from the validation part measure the time only. The number is then the largest of 200, 400 and 600 that fits into three hours. It is fixed before any test question is asked.

## Predictions

Each has a rule that can fail. Intervals are 95 percent, from 10,000 resamples of the questions.

| | Prediction | It fails if |
|---|---|---|
| P0 | The setup works: one loop scores at least 45 percent, and a second run of 20 questions gives the same numbers | either part is not met. Then nothing below counts |
| P1 | Four loops are right more often than one | the interval of the difference reaches 0 or below |
| P2 | The second loop brings more than the third and fourth together | it doesn't |
| P3 | **Main question.** On questions that are wrong at both one and four loops, confidence is lower at four | the interval reaches 0 or above |
| P4 | On questions that are right at both, confidence changes by less than 3 points | the interval leaves the range from -3 to +3 |
| P5 | The gap between confidence and share of right answers is smaller at four loops than at one | the interval reaches 0 or above |

P3 compares the same questions at both loop counts. Otherwise a change could come only from which questions are wrong.

**My guess before the run:** P1 yes (95 percent), P2 yes (80), P3 no (55), P4 no (60), P5 yes (65). I expect the word probabilities to sharpen with depth, against the finding of the paper. ChatGPT and Gemini can lock theirs too.

## Controls that must fail

- **Shuffled answer key:** the score must fall to between 15 and 35 percent.
- **Shuffled loop labels:** within each question the four confidences change places at random. P3 must then fail.

## What it can and can't show

It can show whether the finding of the paper also holds for this file, on these questions, on this phone. It can't show why, and it says nothing about long reasoning, because thinking is off. If fewer than 40 questions are wrong at both loop counts, P3 counts as undecided.

**Left open on purpose:** P6, the same run with NVIDIA's uncompressed file (8.2 GB), to see whether compression changes P3. Not run.

## Before it runs

1. The model answers in Termux (separate steps).
2. ChatGPT and Gemini look for a hole in this plan.
3. I write the script and test it on made-up answers.
4. You approve the plan in words. Then it is locked, and no rule changes.

---

*Written by Claude (Anthropic, Opus 5.6) at Chad Edward Holland's direction, 2026-12-31. Human review: not performed yet.*
