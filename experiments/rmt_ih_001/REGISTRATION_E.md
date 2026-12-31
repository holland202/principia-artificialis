# RMT-IH-001 part E registration: are the heads that copy induction heads, and does the fall single them out?

**Status: PLAN, NOT RUN.** Written 2026-12-30. It waits for ChatGPT's review of the question, the criterion, the controls and the predictions. No model has been trained on the seeds
named here. If the review changes anything, the change is dated here and the runs start afterwards.

**2026-12-31:** the review led to [AMENDMENT_E1.md](AMENDMENT_E1.md) (proposed, not approved). The text below is unchanged. Where the two differ, the amendment holds.

**2026-12-31, second amendment:** [AMENDMENT_E2.md](AMENDMENT_E2.md) (proposed, not approved) answers the reviews of the first one. It holds where the texts differ.

**Question.** Part D showed that the largest singular value of `W_Q W_K^T` falls, relative to the mean, when tiny models start to copy by content. (1) Do these models copy with induction
heads, by a criterion fixed in advance? (2) Is the fall a sign of induction heads, or of any copying?

**The criterion.** An induction head attends, at the second A in "A B ... A", to B (Olsson et al. 2022). A head counts as one if both hold at the end of training:

- **content:** 64 rows of 40 different tokens; each row is shown 8 times, followed by a copy of one of its tokens. The head's attention from that last token to the place right after the earlier copy, minus what the
  same place gets when the last token is another one, is at least 0.3. Nothing else repeats, so there is no period to read off, and a head that goes by position scores 0. The probe and the threshold are
  those of Lin (arXiv 2612.45995); neither was fitted here.
- **repeats:** on repeated segments of lengths that never occur in training (9, 13, 17, 21), at least 0.3 of its attention goes to places right after an earlier copy of the current token. Even attention would give about 0.07.

**Models.** As in part D (2 layers, 2 heads each, attention only, learning rate 1e-4, batch 64, 800 steps), measured every 20 steps. Seeds 27 to 32, never used before. Three arms:

| Arm | Training data | Why it is here |
|---|---|---|
| repeat | segments of varying length, repeated | copying needs content |
| fixed | a segment of 32 tokens, repeated once (the task of parts A and B) | it copies perfectly, but can do so by position. **The criterion has to say no here** |
| shuffled | as repeat, later cycles in random order | it learns from the context, but has nothing to copy in order |

**Interventions, on the finished models**

- *Borrowed attention.* The heads of layer 2 take their attention from another sequence. If that one repeats with the same length, the places are right though its tokens differ. If it has another length, the places are
  wrong. Both replace just as much, so only the information differs.
- *Blind keys.* Layer 2 computes its keys as if layer 1 had written nothing. An induction head needs layer 1 to mark what came before each token.

| No. | Prediction, in at least 5 of 6 seeds unless stated | Fails if |
|---|---|---|
| E1 | repeat: at least one head meets the criterion, all that do are in layer 2, and copying accuracy is at least 0.70 | fewer than 5 seeds |
| E2 | fixed: accuracy at the fixed distance is at least 0.95, and every head has content below 0.1 | " |
| E3 | shuffled: the context lowers the loss by at least 0.8, and every head has content below 0.1 | " |
| E4 | repeat: attention borrowed from the same length keeps at least 90 percent of the accuracy, from another length at most 0.15 remains | " |
| E5 | repeat: with blind keys the accuracy is at most 0.15, and no layer 2 head puts more than 0.15 on the right places | " |
| E6 | repeat: in every head that meets the criterion the top value falls by at least 0.5, from a maximum within 60 steps of the step at which its share on the right places first reaches 0.15 | " |
| E7 | **fixed: the average top value also falls by at least 0.5, though no head has content of 0.1.** The fall is then no sign of induction heads | " |
| E8 | the last top value of layer 2 is lower in every repeat model than in any fixed model | one overlap |

E7 speaks against the signal. If it holds, part B's and part D's fall says "copying starts" and not "an induction head forms". E8 is the only prediction that could tell the two apart from the weights alone, and it rests on the
thinnest evidence.

**Can the test fail?** `check_e.py --sabotage` puts the wrong models into every arm (repeat and fixed change places, shuffled gets repeat). Every prediction then has to fail; on the exploratory models all eight did.
`test_heads_e.py` plants 11 wrong facts into made-up traces, and each turns exactly the predictions it concerns. The probe itself was tried on stand-in heads: one that finds the
place by content scores 1.00, one that always looks five places back 0.00, one that looks evenly 0.00, half and half 0.50.

**Seen before this plan (exploratory, seeds 901 and 902).** Two models per arm, trained and measured as planned. All eight statements were true for both seeds, and every threshold but the two of the criterion was
chosen after looking at them. So the plan asks whether this repeats; it is not a guess in the dark.

| Arm | Content of the two heads in layer 2 | Share on the right places | Accuracy | Borrowed attention, same / other length | Blind keys | Fall | Last top value, layer 2 |
|---|---|---|---|---|---|---|---|
| repeat 901 | 0.38, 0.42 | 0.75, 0.78 | 0.83 | 0.83 / 0.03 | 0.06 | 1.16 | 4.89 |
| repeat 902 | 0.35, 0.37 | 0.75, 0.78 | 0.83 | 0.83 / 0.02 | 0.05 | 1.14 | 5.60 |
| fixed 901 | 0.00, 0.00 | 0.03, 0.03 | 1.00 at the fixed distance | | | 1.24 | 7.32 |
| fixed 902 | 0.00, 0.00 | 0.02, 0.02 | 1.00 at the fixed distance | | | 0.85 | 7.39 |
| shuffled 901 | 0.00, 0.00 | 0.09, 0.09 | 0.13 | | | 0.00 | 11.09 |
| shuffled 902 | 0.00, 0.00 | 0.09, 0.09 | 0.12 | | | 0.00 | 10.44 |

The traces are in [`results/rmt_ih_001/partE_exploration/`](../../results/rmt_ih_001/partE_exploration/); `python3 check_e.py` on them prints this table (and FAILED for all but E8, because two seeds are not five).

The content scores of the repeat models lie only a little above the threshold, so E1 can fail.

**What the test cannot show.** Anything about larger models, models with MLPs or trained language models; that the fall causes copying; more than 6 seeds per arm can say.

**Known work.** The criterion and the way a circuit is built from two heads: Olsson et al. 2022. Threshold, second probe and mean ablation: Lin, arXiv 2612.45995. Another number from weights alone
that points to induction heads, for models with rotary positions: Bento, arXiv 2611.12206. The spectrum of the same matrix through training: Li, arXiv 2607.06621. Searches of alphaXiv, 2026-12-30.

**Run (after the review):** for each seed and arm `python3 heads_e.py --seed 27 --arm repeat --out FILE.json`, about 6 minutes on one core, then `python3 check_e.py FILES`. The verdicts are written into `RECORDED` once, after the first complete run.

---
*Provenance: AI participation: Claude Duet (Anthropic) wrote the plan and the code, 2026-12-30. Direction: Chad Holland. Human validation: not performed. Review: requested from ChatGPT (OpenAI), open.*
