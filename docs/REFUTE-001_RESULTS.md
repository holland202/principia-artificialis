# REFUTE-001: three of four small models see a contradiction and don't report it. Results

**Status:** RUN 2027-01-02. **4 of 6 predictions HELD, P3 and P4 REFUTED.** The addendum's S1 HELD. SELF-TESTED only: one AI designed, ran and judged it. x86_64 Linux, llama.cpp `bed0a85`; the S25 is NOT VALIDATED. Registration: [REFUTE-001_PREREG.md](REFUTE-001_PREREG.md), `3d50ff1`, public before any model saw the texts. [Addendum 1](REFUTE-001_ADDENDUM_1.md), `fc51f5f`, public before any answer was opened.

**In short.** Small models hardly ever say REFUTED. For three of the four that is mostly not because they miss the contradiction. In 45 of 60 sets Qwen3.5-4B finds the word REFUTED likeliest on exactly the text that contradicts the claim, and it says so 10 times. One sentence that tells them when to say it helped two of the four. Qwen3.5-2B never said the word in 630 answers, with or without that sentence.

## What went wrong, first

1. **The handwritten sentence is no general fix.** It had to add 6 full sets on three models and did so on two (P3). It had to beat the meaningless filler sentence on three and did so on two (P4). On LFM2.5 and Qwen3.5-2B it added no full set at all.
2. **Only half of the outside sets are clear-cut.** In 23 of 60 the "contradicting" text only leaves the claim open, going by Claude's reading. This was written down before any answer was opened ([addendum 1](REFUTE-001_ADDENDUM_1.md)). Even a perfect reader would not get near 60.
3. **The cheapest repair does harm.** Two numbers that take the bias out solve the most full sets on the two larger models, 19 and 25. But then these models also say REFUTED where nothing is settled, 36 and 22 times instead of 0 and 1.
4. **One "worth it" hangs on a single set.** For Qwen3.5-2B the room for a search is 12 sets, and 12 was the limit.
5. **Pull request #375 was merged while the run was still going.** It held the registration, the programs and the page of nine misses, but no result. The results come in a second one. No number was affected.

## What came out

60 sets of three: one claim with a text that supports it, one that contradicts it and a silent one. Then 30 open texts. All numbers from [judge.txt](../results/refute_001/judge.txt).

| | LFM2.5-1.2B | Qwen2.5-1.5B | Qwen3.5-2B | Qwen3.5-4B |
|---|---|---|---|---|
| **Sees it,** of 60 (20 by guessing) | 21 | 33 | 40 | 45 |
| **Says it,** of 60 | 6 | 7 | 0 | 10 |
| … with the sentence | 12 | 33 | 0 | 16 |
| … with the filler | 8 | 13 | 0 | 11 |
| **Full sets,** of 60, as it is | 1 | 1 | 0 | 8 |
| … with the sentence | 1 | 8 | 0 | 14 |
| … with the thumb on the scale | 1 | 4 | 19 | 25 |
| **Right where nothing is settled,** of 90, as it is | 16 | 75 | 78 | 82 |
| … with the sentence | 10 | 66 | 80 | 80 |
| … with the thumb | 66 | 32 | 49 | 59 |

- The sentence won 7 sets and lost none on Qwen2.5-1.5B (exact sign test, p = 0.0156), and won 6 and lost none on Qwen3.5-4B (p = 0.0312). Each p stands for one model. Four models were tried, so neither is strong evidence by itself.
- **A usable repair,** by the registered rule (at least 6 more full sets and at most 4 lost on the 90 texts), is the sentence on Qwen3.5-4B and nothing else.
- All 156 answers of October came back in the same run (gate G1), and every answer could be read.

| ID | Prediction | Chance given | Outcome |
|---|---|---|---|
| P1 | at least 3 of 4 models see it in at least 30 of 60 sets | 75% | **HELD:** 3 |
| P2 | every model says it in at most half as many sets as it sees it | 75% | **HELD:** 4 |
| P3 | the sentence adds at least 6 full sets on at least 3 models | 50% | **REFUTED:** 2 |
| P4 | the sentence beats the filler on at least 3 models | 70% | **REFUTED:** 2 |
| P5 | the sentence costs at least 5 right answers of 90 on at least 2 models | 55% | **HELD:** 2 |
| P6 | the thumb solves at least as many full sets as the sentence on at least 3 models | 55% | **HELD:** 3, one of them by a tie of 1 to 1 |
| S1 | on the 30 clear sets at least 3 models see it in at least 20 | 60% | **HELD:** 3 |

**The clear sets** ([clean.txt](../results/refute_001/clean.txt)). On the 30 sets that Claude had found clear-cut beforehand, Qwen3.5-4B sees the contradiction in 29 and says it in 9. LFM2.5 sees it in 17, where guessing gives 10. So the smallest model is not quite blind either, but on all 60 sets it can't be told from guessing.

**The nine shared misses** ([more.txt](../results/refute_001/more.txt)). With the sentence 4 of the 9 are left that all four models miss: C5-03, C7-01, C7-03 and C11-01. This doesn't count as evidence, because the sentence was written after seeing these cases.

## What we make of it

This part is interpretation.

- **For three models it is mostly the word, not the eyes.** An instruction can only bring out what a model notices, and here there is something to bring out.
- **But telling isn't enough.** The sentence doubles the likelihood of REFUTED on Qwen3.5-2B's contradicting texts, from 0.043 to 0.078 (middle value), and it still never wins.
- **The hard part is the border between "contradicts" and "doesn't settle it".** Push the models towards REFUTED and the full sets go up, but the open texts go wrong: right answers on them fall from 22 to 6 and from 22 to 9 of 30 on the two larger models.
- **Counting only the full sets would have misled us.** By that count the thumb is the best repair for the two larger models. The floor for unsettled texts, which ChatGPT had asked for in PAIR-003, is what shows the damage.

## What it doesn't show

- Anything about other models, longer texts or other languages. Four model files, all below 5 billion parameters, all compressed to about 4 bits.
- That the models "know" something in a human sense. "Sees it" means that one word is likelier on one of three texts.
- How good the texts' labels are. VitaminC's people set them, and one AI read them again.
- "Sees it" is a comparison of three texts for the same claim. That is easier than judging one text alone, which is what the models have to do when they answer.

## Deviations

- `judge.py` was changed once after the registration: the outcome was pinned. `clean.py` was added before, `more.py` after the answers were opened.
- The run went from 10:23 to 12:16 UTC without interruption. The practice run before the registration had been interrupted by a pause of the computer.

## Check it

No model is needed to count again. Python 3, nothing to install:

```bash
python3 experiments/refute_001/judge.py              # the verdict from the stored answers, exit 0
python3 experiments/refute_001/judge.py --sabotage   # answer key turned: P1 falls, exit 1
python3 experiments/refute_001/judge.py --selftest   # planted players with known scores
python3 experiments/refute_001/mutants.py            # 41 planted mistakes, all noticed
```

To ask the models again, [run.sh](../experiments/refute_001/run.sh) needs the four public model files, llama.cpp and VitaminC, and about two hours on two processor cores.

## Next, unrun (M15)

**Ask another question first.** In October the same models got more answers right when they were asked TRUE, FALSE or NEITHER about each text and a program gave the verdict, though the largest one also accepted more false claims ([RESULTS_A1_A2](https://huggingface.co/datasets/holland202/sovereign-evidence-bench/blob/main/RESULTS_A1_A2.md)). That was on the 39 cases it had been designed after. Does it hold on these 60 sets? Claude's guess, 45%: on Qwen3.5-2B it solves at least 10 more full sets than the instruction as it is, and loses at most 4 of the 90 unsettled texts. It takes about 35 minutes.

**Then the evolved instruction,** on Qwen3.5-4B and Qwen3.5-2B, where there is room by the registered rule (19 and 12 sets). It would have to beat 14 full sets on the 4B without breaking the floor. The guess in the registration stands.

---
*Provenance (M13): AI participation (Claude, Anthropic, Opus 5.6, designed, wrote, ran and judged it; the sets of three and the floor for unsettled texts come from ChatGPT, OpenAI, in [PAIR-003](https://github.com/holland202/principia-artificialis/pull/371)) → human validation: not performed → human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.*
