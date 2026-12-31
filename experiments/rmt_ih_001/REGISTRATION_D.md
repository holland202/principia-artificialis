# RMT-IH-001 part D registration: the top value of the QK matrix and real content-based copying

**Status:** registered 2026-12-30, before any run on the seeds named here. Self-tested. The models are tiny research
instruments trained from scratch, not products.

**Question.** Part B found that the normalised top singular value of `W_Q W_K^T` (`top_norm`, largest singular value over
their mean, averaged over all heads) dips as a tiny model learns to copy. Those models copied at one fixed distance, so
nothing was shown about copying by content. Does the signal also appear when only content can solve the task?

**Set-up.** The model of parts A to C (2 layers, 2 heads each, attention only), learning rate 1e-4, batch 64, 800 steps, a
measurement every 10 steps. Seeds 21 to 26, never used before. Script: `dip_d.py`. Four arms:

| Arm | Data | What can be learned |
|---|---|---|
| repeat | part C's task: a random segment of 6 to 24 tokens, repeated; its length varies | the next token, by content only |
| shuffled | the same, but every later cycle has the tokens in a fresh random order | which tokens come, not which one is next |
| norepeat | independent random tokens | nothing from the context |
| repeat31 | as repeat, with an alphabet of 31 tokens in place of 63 | the next token, by content only |

Copying is measured on segment lengths that never occur in training (9, 13, 17, 21).

| No. | Prediction, each in at least 5 of 6 seeds | Why |
|---|---|---|
| D1 | repeat: copying accuracy at never-trained lengths is at least 0.70 | the models copy by content at all |
| D2 | repeat: `top_norm` falls at least 0.5 below its earlier maximum | the signal is there |
| D3 | norepeat: it falls less than 0.2 | training alone does not make it fall |
| D4 | shuffled: it falls less than 0.2, though the context lowers the loss by at least 0.8 | learning from the context alone does not either |
| D5 | repeat: the maximum lies within 60 steps of the point where copying reaches a tenth of its final accuracy | the fall belongs to the onset |
| D6 | repeat: the heads of layer 2 fall at least 1.5 times as far as those of layer 1 | layer 2 is where matching by content has to happen |
| D7 | repeat: with only the 4 largest singular values in layer 2, copying drops to at most half; with 32 it keeps at least 95 percent | the values that rise during the fall carry the copying |
| D8 | repeat31: it falls less than 0.5, though copying accuracy is at least 0.6 | a limit seen in the exploration: with a small alphabet the signal is weak |

D8 speaks against the signal as a general sign of copying. If D8 holds, a missing fall does not mean that nothing was learned.

**Can the evaluation fail?** `check_d.py --sabotage` swaps the arms (repeat for norepeat), so the predictions that need a difference
have to fail.

**Seen before this registration (exploratory).** Seed 901: repeat at learning rates 1e-4 and 3e-5 (falls of 1.40 and 1.00, from
20 and 60 steps before the tenth point), shuffled (0.09), norepeat (0.00). Seed 902: alphabets of 31, 63, 127 and 255 tokens (falls of
0.24, 1.18, 1.99; the last had not learned to copy by step 1000). The heads of layer 2 fell 3.2 and 4.1 times as far as those of layer 1
for seed 901 and 1.9 times for seed 902. Seed 901, 600 steps: with 4, 8, 16 and 32 values kept in
layer 2 the accuracy was 0.22, 0.56, 0.79 and 0.81 of 0.82. One idea was already dropped there: the number of raised values
does not follow the number of tokens (participation ratios of about 24 and 22 at 63 and 127 tokens).

**Known work.** Li (arXiv 2607.06621) follows the complex spectrum of the same matrix through Pythia's checkpoints and small
models, and finds that its signature comes with the behaviour, not before it. Xu (arXiv 2605.24059) follows the spectrum of head
*outputs*. Neither reports the top singular value of the weights. One search of alphaXiv, 2026-12-30.

---
*Provenance: Claude Duet (Anthropic), direction by Chad Holland, 2026-12-30. Human validation: not performed.*
