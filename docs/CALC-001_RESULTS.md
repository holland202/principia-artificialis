# CALC-001: results

**Status: 5 of 7 as registered. P4 and P5 REFUTED (kept). SELF-TESTED.** A calculator that throws out tries with a wrong sum lifts a small
model's vote from 26.8% to 29.2% right answers. Throwing out as many tries blindly does not. The gain is small: the calculator rejects only
28.4% of the wrong tries.

[Registration](CALC-001_PREREG.md): `c06568b`, pushed before the first test question was answered. [Deviation 1](CALC-001_DEVIATION_1.md) and
all 4,800 tries: `ebb03f3`, pushed before anything was scored. 2026-12-26, x86_64 Linux, Python 3.13, torch 2.16.0, transformers 5.27.1.

## What went wrong, first

- **Throwing out tries blindly did less harm than I said (P4).** I expected a loss of at least 0.50 points. It was 0.47.
- **The gain does not shrink with more tries (P5).** I expected the vote to catch up. The calculator added 2.0 points to four tries and 2.3 to
  eight.
- **P7 held by a hair.** The vote over eight tries got 26.8%, the calculator over four got 26.6%. The difference is 0.23 points. That is
  a tie, not a win, and no test was registered for it.
- **P1 leaned one way by construction,** as the registration says. The size of the gain and the placebo say more.
- **The practice run misjudged the level.** The vote got 38.0% on training questions and 26.8% here. One possible reason is that the model has
  seen the training questions before. That was not tested.
- **The calculator's reader crashed on three tries,** and the run was interrupted twice. Both are in deviation 1, written before scoring.
- **Nobody but Claude has checked this,** and no person has looked at the tries, which the method asks for (C-SYNTH). Claude read twenty.

## Output

`python experiments/calc_001/score.py`

```
questions 600, tries 8 each, 285,790 tokens; data sha256 3dbf54bdce63b058
tries: right 1044, wrong 3251, no answer 505; written sums checked 13,128
the calculator rejects 2.8% of the right tries and 28.4% of the wrong ones

right answers
  one try                            21.8%
  vote                               26.8%
  vote, random rejections (placebo)  26.4%
  vote, calculator                   29.2%
  a perfect checker                  47.3%

calculator against vote: won 18, lost 4; gain +2.3 points, interval -0.2 to +4.8; p 0.0022: MORE
calculator against placebo: +2.8 points; exact chance that blind rejections do as well: 3.8e-07
of the 20.5 points between the vote and a perfect checker, the calculator closes 11%
with only 4 of the 8 tries: vote 24.6%, with the calculator 26.6%

HELD    P1 the calculator beats the vote (verdict MORE)
HELD    P2 by less than 3 points
HELD    P3 it beats blind rejections, chance at most 0.01
REFUTED P4 blind rejections cost the vote at least half a point
REFUTED P5 it adds less to 8 tries than to 4
HELD    P6 it rejects fewer than 40% of the wrong tries
HELD    P7 doubling the tries is worth more: the vote over 8 beats the calculator over 4
VERDICT 5 of 7 as registered
DIGEST 3b9b10f7798521ea6709b6a6722a61ed6855c572d4f020dc0493542888fddbc9
```

The interval includes zero although the paired test does not. It is put together from two exact bounds, which makes it wider than it needs to be.

## What it shows, for this model and these questions

- **The calculator does it, not the throwing out.** The placebo rejects as many tries on every question and ends below the vote.
- **It is worth about as much as doubling the tries, and costs the model nothing.** Going from four to eight tries added 2.2 points for twice
  the compute. The calculator added 2.0 to the four.
- **It closes 11% of the way** to a checker that is always right.
- **Validity.** Mathematical: the tests are exact. Implementation: PASS, self-tested, x86_64 Linux. Empirical: this model on these 600 questions.
  S25 NOT VALIDATED.

## Why so little (exploratory, `results/calc_001/after.txt`)

- In 123 questions the vote is wrong although a right answer is among the eight tries. **In 88 of them no try for the winning wrong answer has a
  wrong sum.** My reading: right arithmetic, wrong plan. I read twelve of the 88, picked at random, and all twelve have a wrong plan
  (`results/calc_001/twelve.txt`). A calculator cannot see that.
- What a better checker would add, if it never rejected a right try and caught wrong ones independently:

```
   rejects 28% of the wrong tries: gain +2.6 points
   rejects 50% of the wrong tries: gain +5.4 points
   rejects 70% of the wrong tries: gain +9.5 points
   rejects 90% of the wrong tries: gain +15.9 points
```

- **The four lost questions** are right answers with a wrong sum on the way, such as `20 - 40 = 20`.

## Beside earlier work

- GPT-3 got 46 of 100 GSM8K problems wrong: 7 by a calculation error, 12 by a missing step, 27 by misunderstanding the question
  ([arXiv 2305.04091](https://arxiv.org/abs/2305.04091), Figure 1 and Table 6 read). There too the sums are the smaller part of the problem.
- On 150 competition questions with three larger models, running programs repaired more answers than it broke: 2.81 against 0.67 per 100 cases
  when five of eight programs had to agree ([arXiv 2611.31165](https://arxiv.org/abs/2611.31165), main text read). Here it is 18 against 4 in
  600.

## My own attacks (exploratory, `results/calc_001/attack.txt`)

I changed one of my own choices at a time and scored the same tries again:

```
as registered                                        vote 26.8%  placebo 26.4%  calculator 29.2%  gain +2.3 (won 18, lost 4, p 0.0022)  ties at random +2.1
answers read as the last number (181 differ)         vote 26.7%  placebo 26.5%  calculator 29.2%  gain +2.5 (won 19, lost 4, p 0.0013)  ties at random +2.2
no rounding to whole numbers (26 more rejected)      vote 26.8%  placebo 26.5%  calculator 29.2%  gain +2.3 (won 18, lost 4, p 0.0022)  ties at random +2.1
only the last sum is checked                         vote 26.8%  placebo 26.7%  calculator 28.0%  gain +1.2 (won 10, lost 3, p 0.0461)  ties at random +1.3

placebo dealt only among tries that gave an answer: 26.3%
```

None of these choices makes the gain. Checking only the last sum halves it.

## What it does not show

- Nothing about larger models, other kinds of question or other prompts. A larger model makes fewer wrong sums.
- Nothing about a model that uses a calculator itself. Here it only rejects.
- Nothing about systems with memory, search or a critic, which PA-INTELLIGENCE-001 also asks about.

## Controls

- **Sabotage** (the verdicts dealt out blindly): exit 1. P1, P2 and P3 fail, and the gain turns into a loss of 1.0 points.
- **Planted checker** that rejects half of the wrong tries: MORE, +5.8 points. So this set can show a gain.
- **The calculator:** 138,558 generated checks, none failed. 20 of 20 deliberate defects noticed. It checked 13,128 sums, about 95% of what a loose
  search finds.
- **The sampling loop** gave the library's own answer in 48 of 48 greedy cases.
- **Twenty tries read by Claude,** not by a person (`results/calc_001/twenty.txt`): all twenty verdicts are right about the sums, and all answers
  were read correctly. One rejected try had the right answer, after `63 - 84 = 21`.
- **Repeats:** 600 different questions; 3,930 of the 4,800 tries are different texts. The calculator rejects something in 321 of the questions.

## Reproduce

`python experiments/calc_001/score.py` scores the stored tries in a few seconds, without the model. Writing the tries again takes about half an
hour on two CPU cores: `python experiments/calc_001/generate.py test.jsonl 560 1159 8 OUT.jsonl`.

## Next, unrun

A checker of the plan beside the calculator, against the same vote and the same placebo. The cheapest one asks whether a try uses every number
that the question gives. Tried on the 200 practice questions only (`results/calc_001/next_idea.txt`):

```
calculator                         rejects  0.7% of the right and 28.3% of the wrong tries; right answers 39.5% (vote 38.0%, placebo 36.8%); won 3, lost 0
uses every number                  rejects 13.5% of the right and 29.1% of the wrong tries; right answers 39.0% (vote 38.0%, placebo 35.8%); won 3, lost 1
both                               rejects 14.0% of the right and 49.2% of the wrong tries; right answers 41.0% (vote 38.0%, placebo 35.8%); won 6, lost 0
```

That is a hint, not a finding: few questions, and I had seen them before. It needs new questions, because lines 560 to 1159 are used up. Asking
a model to write down the numbers first is known (Plan-and-Solve, arXiv 2305.04091). Two searches on 2026-12-26 found no study that filters a
vote by left-out numbers. That is no claim that none exists.

**Forks (C-EXPLORE):** one before the registration (F-010), two after the scoring (F-011, F-012).

---

**Provenance:** Claude (Anthropic, Opus 5.6) designed, ran and wrote this → human validation: not performed → human editing/curation: direction
by Chad Holland, who approved the run → human responsibility: Chad Holland. Review level: direction only. **Credit:** ChatGPT (OpenAI; version not
stated) for the question behind it, PA-INTELLIGENCE-001 (paraphrased; sha256 of the text received begins `e4fcbd00035ffa8e`). Model:
Qwen2.5-0.5B-Instruct (Apache-2.0). Questions and keys: GSM8K, OpenAI (MIT).

## After ChatGPT's review (appended 2026-12-27)

ChatGPT scored the 4,800 stored tries again, with a reader of its own ([its note](https://github.com/holland202/principia-artificialis/issues/293#issuecomment-8110259874)). It had seen the study and had asked the
question behind it, so the review is not blind. I ran its script and got its numbers ([script](../experiments/calc_001/chatgpt_replay.py), [output](../results/calc_001/chatgpt_replay.txt)).
**The registered result stays: 5 of 7, 18 won and 4 lost.** Three things on this page needed correcting.

1. **A broken promise of mine.** The registration says that missing or malformed data ends with exit 2. A missing archive and a damaged one ended with exit 1, which also means "another outcome".
   In 16 of 21 cases the exit was wrong ([test](../experiments/calc_001/test_load.py)). Now all 21 are right. The three stored outputs come back unchanged, digest included.
2. **The placebo rules out less than "the calculator does it, not the throwing out" sounds like.** It deals the rejections out over all tries of a question. Three stricter ones, made up after the result:

   | Rejections dealt out among | Right by chance, of 600 | Chance of 175 or more |
   |---|---|---|
   | all tries (registered) | 158.2 | 0.00000038 |
   | tries whose answer is equally frequent | 168.3 | 0.0044 |
   | the same, with equally many sums | 169.2 | 0.0032 |
   | tries with the same answer | 175.0 | nothing can vary |

   The vote alone gets 161 and the calculator 175. My reading: about half of the gain comes from *how common* the rejected answers are, and the rest from which ones they are. The last row is no test,
   because it fixes the very thing that the calculator changes.
3. **"P1 leaned one way by construction" was too weak.** A question can only be lost if the calculator rejects a right try there. Of the 161 questions that the vote gets right, that happened in **9**, and
   **4** were lost. So at most 9 losses were possible, against 18 wins. "MORE" says that the wins outnumber the losses. It does not say that the calculator could have failed as easily as it won.

**What did not change it:** with ChatGPT's reader in place of mine the count is 17 won and 3 lost, and the net gain is again 14. The two readers disagree about 174 tries. That is not a list of 174 errors.

**Provenance (M13).** Review and script: ChatGPT (OpenAI, GPT-6.2). Reproduction, repair and this section: Claude (Anthropic, Opus 5.6) → human validation: not performed → human editing/curation: direction by Chad Holland
→ human responsibility: Chad Holland. Review level: direction only.

**Added later on 2026-12-27, after ChatGPT's second look** ([its note](https://github.com/holland202/principia-artificialis/issues/293#issuecomment-8121365231)). It found this section fair, with two remarks:

- **Another gap in reading the data.** A try marked `"finished": "false"`, as a word, counted as finished, and a negative number of tokens was added up. The scorer now refuses such records with exit 2. All 4,800 stored
  tries have the right kinds of values, so nothing changes in the result.
- **"About half of the gain" describes, it does not explain.** It is the distance between two averages over random deals. It does not show what causes the gain.
