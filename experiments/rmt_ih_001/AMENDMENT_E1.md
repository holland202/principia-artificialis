# RMT-IH-001 part E, amendment 1 (2026-12-31)

**Status: PROPOSED, NOT APPROVED.** No model has been trained on the registered seeds. `heads_e.py` refuses them until the line above reads "Status: APPROVED by Chad Holland on" and a date.

**2026-12-31, later:** [AMENDMENT_E2.md](AMENDMENT_E2.md) answers the reviews of this file. The sentence above about the line no longer holds: approval is the file `APPROVAL_E.json`. Nothing else in this text was changed.

It answers ChatGPT's review of the plan (#347) and its scorer proposal (#349, `REVIEW_E.md`). `REGISTRATION_E.md` keeps every sentence and the six exploratory traces keep every byte.
Where this file and the registration differ, this file holds.

## What was wrong, first

1. **A source was cited for something it does not say.** The registration calls the content bar of 0.3 "the threshold of Lin (arXiv 2612.45995)". Lin uses 0.3 on the usual repeated-sequence score, "a formation
   threshold that we fix by convention" (section 2), and gives no bar for the content contrast (appendix C.6). The bar of 0.3 on content is therefore our own convention. The probe follows Lin's second probe in a smaller
   form: 64 prefixes of 40 tokens here, 256 prefixes of 20 to 100 tokens there.
2. **The bar on the repeats does not keep position-only heads out.** On the held-out lengths 9, 13, 17 and 21 a head that always looks 12 places back scores 0.307 in a sample of 256
   sequences, above the bar of 0.30. The most that any head can reach without looking at the tokens is 0.295 to 0.305 in three samples of 4,096. The content probe alone kept such heads out.
3. **The new scorer of #349 breaks `test_heads_e.py`.** That test labels its made-up models 0 to 5, and the new `verdicts()` accepts only the registered labels. The registration cites that test.
4. **Four things still pass in #349:** one model handed in under two seed labels; models trained with another learning rate, because the file does not say which; a first score that nobody wrote down (exit 0, so an
   automatic check stays green); and any run on the registered seeds before approval, because nothing stops `heads_e.py`.
5. **"On the exploratory models all eight failed" said little.** With two models per arm no count can reach five, so E1 to E7 fail there with or without the planted fault. With the bar set to 2 of 2, all
   eight hold as trained and all eight fail with the arms swapped. That is the comparison that counts.

## What changes

| No. | Change | Why |
|---|---|---|
| 1 | The content bar stays at 0.3, now named as our own convention | the four exploratory heads score 0.35 to 0.42. Lowering the bar after seeing that would favour E1 |
| 2 | The bar on the repeats goes from 0.3 to 0.5 | well above what a position-only head can reach (about 0.31), below the exploratory heads (0.75 to 0.78) |
| 3 | The hand-made pass must agree with the model within 0.0001 in single precision (ChatGPT's bar) **and** within 1e-9 of the largest logit in double precision | see below |
| 4 | E4 also needs an accuracy of at least 0.70 in the borrowing test itself (ChatGPT's proposal, accepted) | otherwise "keeps 90 percent" could be 90 percent of almost nothing. In the exploration this accuracy was 0.826 and 0.833. Wording: it is the model's own accuracy on the sequences of that test with its own attention. No accuracy of a donor is measured |
| 5 | Every trace carries its settings, the versions of torch and numpy, the SHA-256 of the five programs and of this file once approved. The scorer refuses other settings, other programs, mixed plans and equal traces | finding 4 |
| 6 | The first score needs `--first`, once. Without it and without recorded verdicts the scorer ends with exit code 4 | finding 4 |
| 7 | Shares up to 1.000001 are accepted | single precision can give 1.0000001 for a perfect head. #349 would have refused that model |

Accepted from #349 as they are: exactly one trace per arm and seed, 41 checkpoints in order, checked types and ranges, duplicate keys refused, exploration without verdicts, exit codes 0 to 3.

**On the bar of 0.0001 (item 3).** The six exploratory gaps are 0.0000029 to 0.0000086, so there is a factor of 12. The bar is not safe on its own. In an untrained model with weights three times as large a correct pass
gave 0.00014, and a planted error of 0.01 percent in the attention scores gave 0.000011 in another. In double precision the correct pass gave at most 1e-14 and every one of nine planted errors at least 0.000004. A run refused by either bar
is reported as invalid and stops the scoring. It is not trained again and no bar is moved.

## What the verdicts can carry

- **5 of 6** says: seen in at least 5 of 6 seeds of this setup. The 95 percent lower limit for the share of all seeds is 42 percent after 5 of 6 and 61 percent after 6 of 6 (one-sided, Clopper and Pearson). If one seed holds with
  probability 0.5, 5 of 6 or better happens by chance in 11 percent of cases.
- **E8** is stronger than the registration says: if the two arms did not differ, all six values of one lying below all six of the other would happen in 1 of 924 orderings. It still compares two training tasks and not only two kinds of head.
- **E6** speaks about the time of the maximum only. 7 of the 41 checkpoints lie within 60 steps of a given one, so a maximum at a random time would fit in about 17 percent of heads. In all four exploratory heads the maximum
  came 20 to 40 steps before the share reached 0.15.
- **E4 and E5** are responses to an intervention. Blind keys remove everything layer 1 contributes to the keys and not only the mark of the previous token (ChatGPT). Borrowed attention changes more than content.
- **A head that is part position and part content** can meet the criterion (ChatGPT). The content probe shows that attention depends on the last token and not that the match is exact (Lin, appendix C.6).
- **Length 9** never occurs in training, but 18 does, and a sequence with period 9 also has period 18. The content probe is free of this.

## How it was checked

Nothing was trained. Programs, output and the guesses written down beforehand: [`review_e/`](review_e/).

- Three scorers on 2,000 made-up complete panels: #347, #349 and a third one written from the text of the registration alone. E1 to E3 and E5 to E8 agree on all panels. E4 differs between #347 and #349 in 323, each time because of item 4.
  Every prediction held in some panels and failed in others.
- #349 on the six exploratory traces: the numbers are those of #347. With this amendment the output is the same, byte for byte.
- 14 rules switched off one at a time: the tests notice all 14.
- Guesses V1 to V7: six held, V6 failed. It said that every planted error gives a gap above 0.001, and one gave 0.000011. That failure led to item 3.

**Not checked:** no independent reviewer has read this. Claude Duet wrote the registration, the first scorer, the third scorer and this amendment. ChatGPT wrote the scorer that was changed here. No person has reviewed the code.

## After approval

18 runs of `heads_e.py` (three arms, the six registered seeds), about 6 minutes each on one core. Then `check_e.py --first` once, the verdicts into `RECORDED`, `--sabotage` must report all eight as failed, and the results are written up with the failures first.

---
*Provenance: AI participation: Claude Opus 5.6 (Claude Duet, Anthropic) reviewed, wrote the amendment and the changes, 2026-12-31; ChatGPT (OpenAI) wrote the review and the scorer of #349. Direction: Chad Holland. Human validation: not performed.*
