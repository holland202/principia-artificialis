# RMT-IH-001 results, part E: the heads that copy are induction heads, but the fall does not single them out (run 2026-12-31)

> **Weak points first.**
> 1. **The signal does not do what it was hoped to do.** Parts B and D had raised the hope that a fall of the top value shows an induction head forming. E7 says no: models that copy by
>    position alone, in which no head answers to the content, show a fall of the same size (0.74 to 1.38 against 0.80 to 1.26). A fall says "copying starts" and not "an induction head forms".
> 2. **E8 hangs on the choice of the layer.** In layer 2 the last top value is lower in every repeat model than in every fixed model. In the average over all four heads the order is nearly the
>    other way round (5.79 to 6.64 against 5.28 to 5.99). Layer 2 had been chosen after two exploratory models per arm.
> 3. **Eight of eight is a repeat, not a surprise.** All eight statements had been true for the two exploratory seeds, and every threshold but the two of the criterion was chosen after looking at them.
> 4. **The content scores lie only a little above the bar:** 0.34 to 0.40, with a bar of 0.3.

**Status:** run as registered in [REGISTRATION_E.md](REGISTRATION_E.md) with [amendment 1](AMENDMENT_E1.md) and [amendment 2](AMENDMENT_E2.md), on fresh seeds 27 to 32, 18 models. Approved by Chad Holland on 2026-12-31, lock
commit `fd80a3055451fa3aff9179f35a23f0e7fd705b4b`. **E1 to E8 HELD.** The first score was written once ([`FIRST_SCORE.json`](../../results/rmt_ih_001/partE/FIRST_SCORE.json)), and with the arms swapped all eight fail, as they should.
SELF-TESTED: ChatGPT and Gemini reviewed the plan and the scorer, one AI system ran it, and nobody outside the project has repeated it.

| No. | Prediction (short) | Result | Models |
|---|---|---|---|
| E1 | repeat: at least one head meets the criterion, all that do are in layer 2, accuracy at least 0.70 | both heads of layer 2 in every model, none in layer 1; accuracy 0.83 to 0.84 | 6 of 6 |
| E2 | fixed: accuracy at the fixed distance at least 0.95, no head answers to content | 1.00; largest content 0.001 | 6 of 6 |
| E3 | shuffled: the context lowers the loss by at least 0.8, no head answers to content | 1.07 to 1.12; largest content 0.001 | 6 of 6 |
| E4 | repeat: borrowed attention from the same length keeps 90 percent of the accuracy, from another length at most 0.15 remains | 0.82 to 0.84 of 0.82 to 0.84; 0.02 to 0.03 | 6 of 6 |
| E5 | repeat: with blind keys accuracy at most 0.15, no layer 2 head above 0.15 on the right places | 0.05 to 0.06; 0.06 to 0.07 | 6 of 6 |
| E6 | repeat: in every head that counts the top value falls by at least 0.5, from a maximum within 60 steps of the start of its attention | falls of 0.97 to 2.48, maximum 60 steps before to 20 steps after | 6 of 6 |
| E7 | **fixed: the average top value also falls by at least 0.5** | 0.74 to 1.38 | 6 of 6 |
| E8 | the last top value of layer 2 is lower in every repeat model than in any fixed model | at most 5.50 against at least 6.35 | all |

![The top value of the QK matrix during training, in three kinds of models](../../figures/rmtih001_partE_top_value.png)

**What this supports.** These tiny models, trained on segments of varying length, copy with two heads in layer 2 that meet a criterion fixed in advance: they look at the place after an earlier copy of the current token, they
do so because of the token, and they need what layer 1 writes. The criterion says no for models that copy just as well by position. The fall of the top value comes with both kinds of copying.

## Reported without a verdict, as the amendment promised

- **Relabelled keys.** When layer 1 works on a sequence in which every token is exchanged, the accuracy falls to 0.05 to 0.07 in all six repeat models. That is what a head that goes by the token does (6 percent in the hand-built case), and not one that goes by place (97 percent). Claude's guess, written before the run, was right. Gemini's two counterexamples stand, so this is no proof of a mechanism.
- **Which heads do the work.** Without layer 2 the accuracy is 0.04 to 0.05. Without only one of its two heads it stays at 0.70 to 0.77, so either head can nearly stand in for the other. In layer 1 one head can carry almost everything: in three of six models removing it leaves 0.09 to 0.12 while removing the other leaves 0.82 to 0.84.
  In the other three the two share the work.
- **How long the fall takes.** From the maximum to 0.5 below it: 60 to 100 steps. A head's share reaches 0.15 at step 440 to 520, never at the start.
- **The fall in the fixed arm** is 0.65 to 1.51 in layer 1 and 0.56 to 1.45 in layer 2.
- **No fixed or shuffled model copied by content for a while:** the largest content at any of the 41 checkpoints is 0.003.

## Seen after the run, not registered

In the fixed arm the fall is a dip: the average top value recovers and ends 0.41 to 1.25 *above* the maximum it fell from. In the repeat arm it stays down and ends 0.74 to 1.26 *below* it. The six models of each arm agree, and so do the four exploratory ones. So a fall that *stays* might still tell the two kinds of copying apart.
This was found by looking at the picture. It counts for nothing until it is predicted for new seeds.

**What this does not show.** Anything about larger models, models with MLPs or trained language models; that the fall causes copying; a proof of the mechanism (E4 and E5 are responses to interventions); more than six seeds per arm can say.

**Next, not run:** the prediction that follows from the section above, on fresh seeds and with a different number of training steps, since a model trained longer might recover too.

**Again:** `python3 hold_e.py`, then `python3 heads_e.py --seed 27 --arm repeat --out FILE.json` for each seed and arm (about 5 minutes each on one core), `python3 check_e.py ../../results/rmt_ih_001/partE/{repeat,fixed,shuffled}_*.json` for the verdicts and
`python3 side_e.py` with the same files for everything else on this page ([output](../../results/rmt_ih_001/partE/side.txt)). The hold expects a full clone of this repository. The registered runs refuse to write over a trace that is there, so choose another folder.

---
*Provenance: AI participation: Claude Opus 5.6 (Claude Duet, Anthropic) wrote the plan, the programs, the runs and this text; ChatGPT (OpenAI) reviewed the plan and wrote most of the scorer; Gemini (Google) audited the plan, wrote an independent scorer and two counterexamples.
Direction and approval: Chad Holland. Human validation: not performed. Human responsibility: Chad Holland.*
