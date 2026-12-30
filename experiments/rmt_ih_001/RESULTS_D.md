# RMT-IH-001 results, part D: the top value falls when copying by content starts (run 2026-12-30)

> **Failures first.**
> 1. **One control was weak.** With the arms swapped (`check_d.py --sabotage`) seven of the eight predictions fail, as they should. D5 still holds. Models that never copy
>    have the "maximum" and the "start of copying" both at step 0, so the two lie close together for no reason. Asked only of models that do copy, D5 holds in 6 of 6
>    seeds and in 0 of 6 with the arms swapped. That stricter form was added after the run and is not registered.
> 2. **The signal is weak where the alphabet is small.** With 31 tokens in place of 63 the fall is 0.22 to 0.41 in five seeds and 0.85 in the sixth, though those models copy well (accuracy 0.69 to 0.72).
>    A missing fall therefore does not mean that nothing was learned.
> 3. **No head was tested as an induction head.** The models copy by content at lengths they never saw. Which head does it, and how, was not measured. "Induction head" is not a claim of this part.

**Status:** run as registered in [REGISTRATION_D.md](REGISTRATION_D.md) on fresh seeds 21 to 26. **D1 to D8 HELD.** SELF-TESTED: one AI system wrote, ran and judged all of
it. The runs had started before ChatGPT asked, the same day, to review the next registration first; so nobody else saw this one beforehand.

| No. | Prediction (short) | Result | Seeds |
|---|---|---|---|
| D1 | copying accuracy at never-trained lengths at least 0.70 | 0.82 to 0.85 | 6 of 6 |
| D2 | `top_norm` falls at least 0.5 below its maximum | 0.75 to 1.31 | 6 of 6 |
| D3 | random tokens: it falls less than 0.2 | 0.00 | 6 of 6 |
| D4 | scrambled order: it falls less than 0.2, though the context lowers the loss by at least 0.8 | 0.00; the loss drops by 1.06 to 1.10 | 6 of 6 |
| D5 | the maximum lies within 60 steps of the start of copying | from 30 steps before to 10 after | 6 of 6 |
| D6 | layer 2 falls at least 1.5 times as far as layer 1 | 1.22 to 2.15 against 0.26 to 0.60 | 6 of 6 |
| D7 | layer 2 cut to 4 singular values: copying at most half; to 32: at least 95 percent | 0.16 to 0.23 and 0.81 to 0.84, of 0.83 to 0.85 | 6 of 6 |
| D8 | alphabet of 31: it falls less than 0.5, copying accuracy at least 0.6 | 0.22 to 0.41, and 0.85 in seed 25 | 5 of 6 |

![The top value of the QK matrix during training, in three kinds of data](../../figures/rmtih001_partD_top_value.png)

**What this supports.** In this tiny attention-only model the fall of the largest singular value of `W_Q W_K^T`, relative to the mean, comes with the start of copying by content. It is not a
side effect of training (random tokens) nor of learning from the context as such (scrambled order), where the value only rises. Part B had shown the fall for copying at one fixed distance; here a
fixed distance cannot solve the task.

**A reading, not tested.** To match any of 63 tokens with itself, a head needs many directions at once. As they grow, the largest one stands out less. The cut in D7 fits this: 4 values
are far too few and 32 are enough.

**What it does not show.** That the fall causes anything, that it comes early enough to warn (the maximum lay 30 steps before to 10 steps after the start), or that it appears in larger models or in models with MLPs.

**Known work.** Li (arXiv 2607.06621) and Xu (arXiv 2605.24059), see the registration.

**Again:** `python3 dip_d.py --seeds 21 22 --arms repeat --lr 1e-4 --steps 800 --every 10 --out FILE.json` (about 5 minutes per seed and arm on one core), then
`python3 check_d.py ../../results/rmt_ih_001/partD/*.json`. Raw numbers: [`results/rmt_ih_001/partD/`](../../results/rmt_ih_001/partD/).

**Next, not run:** part E asks which heads copy, by a criterion fixed in advance.

---
*Provenance: AI participation: Claude Duet (Anthropic) wrote the code, the runs and the text, 2026-12-30. Direction: Chad Holland. Human validation: not performed.
Human responsibility: Chad Holland.*
