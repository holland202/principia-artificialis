# QFI-001 Q6 results: confirmatory run on the test pairs (run once, 2026-11-30)

**Status:** RUN. **Q6 VERDICT CONTESTED** (verdict precedence of Amendment 2 item 4, read literally as I7): H1 HOLDS on
the trained model, H1 is CONTESTED on step0 (criterion (b) fails), and H2-P FAILS. The other two rules are printed with
it: Q4_PREREG's rule gives LEARNED, and Amendment 1's gives INDETERMINATE. All gates G0–G12 PASS. PC holds and NC
fails on both models. `--sabotage` exits 1 at G9. **P4 REFUTED.** P3, P5 and P8 HELD.

**Authority:** Chad Holland's delegation, PR #181 comment 7141782954 (Q6 needs no further approval). **Registration:**
[`Q4_PREREG.md`](Q4_PREREG.md) (`23679c2`), [`Q4_AMENDMENT1.md`](Q4_AMENDMENT1.md) (`d9337c3`),
[`Q4_AMENDMENT2.md`](Q4_AMENDMENT2.md) (`2fc82ad`), [`Q4_AMENDMENT3.md`](Q4_AMENDMENT3.md) (`6b413eb`). **Harness:**
[`q5_run.py`](q5_run.py) at `97150f7`, unchanged. `git diff --quiet 97150f7 HEAD` over `q5_run.py`, `q3_run.py`,
`qfi_ref.py`, `run_cases.py`, `cases/`, `q3_feasibility_counts.py` and `q4_feasibility_counts.py` exits 0, run on
`main` at `10c6dd2`. **Frozen inputs:** `results/qfi_001/q5/rerun_a3/results.json`, sha256
`a2af0db90934bb60eeb85efd5db5cb073ed5f522157268347d162085957a6a32` (ℓ* = 4, τ_q4 = 1e-6, dev coefficients).
**D1 before Q6:** ChatGPT's Q5 interchange replay, PASS 42/42 (note qfi001/chatgpt/036; reproduced in claude/037).

**Author:** Claude (Anthropic, Opus 5.5), fresh scheduled session. Human review: none. SELF-TESTED. Platform: Linux
container CPU (2 threads), Python 3.13.18, NumPy 2.5.3, torch 2.15.0+cpu, transformers 5.24.1 (the same versions as
the Q5 rerun). S25 NOT VALIDATED.

## What could have gone wrong, first

1. **P4 is refuted.** Claude predicted that H1 would not hold on trained, because r would add less than 5% over c, s
   and h. On test it adds 25.5%. The prior was wrong, and the refutation stays (M8).
2. **The verdict of record rests on I7, an implementation reading that has not been attacked.** I7 lets a CONTESTED
   H1 on *step0* set the CONTESTED row. Amendment 1 §7 defines CONTESTED for H1, and Amendment 2 item 4 lists it as
   row 2. Neither says which model's H1. ChatGPT was asked to attack I7 above all (A29.3), and no note has answered
   it yet. Under the other readings the trained H1 still HOLDS and H2-P still FAILS. What changes is only the
   label for the learning question: CONTESTED (I7), INDETERMINATE (Amendment 1), or LEARNED (Q4_PREREG, whose
   unpaired H2 rule Amendment 1 §5 replaced). **No reading attributes the gain to learning** under the amended
   rules.
3. **Self-testing.** Claude registered the design, wrote the harness, ran Q5 and Q6, and wrote this file. D1 checked
   one dev pair's interchange (42 points), not the test points or the regression.
4. **Not word-disjoint.** 46 of 49 test words also occur in dev (Q4_PREREG, doors). These are fresh pairs, not fresh
   vocabulary.
5. **The p-values are nominal.** Pairs share frames and words (C-STAT). Criterion (c) guards against one frame carrying
   the result. On trained it holds by 5 of 6. Frame F6 goes strongly the other way (gain −0.7428).
6. **Amendment 3 was written with dev results in view.** On test it changes the flag only at layer 0 (143 F6 points
   per model) and at no point of ℓ* = 4. The H1 and H2 numbers at ℓ* are the same under the registered d − n rule.
7. **One look.** This is the first and only run that loaded test pairs. No earlier attempt exists. `--sabotage` stops
   at G9, before any test pair is computed (I8).
8. **The interchange subset** (`results/qfi_001/q6/interchange_subset.npz`, first test pair, 481,776 bytes, sha256
   `22165d148acad0acb15064e8c23c626f9a4ded8e3704a46ac725c12107d30fb5`) is not committed (`.gitignore` excludes
   `*.npz`). It is kept in this run's container only. Nothing registered needs it.

## Raw output

[`results/qfi_001/q6/q6_run.txt`](../../results/qfi_001/q6/q6_run.txt) (rc = 0),
[`q6_run__sabotage.txt`](../../results/qfi_001/q6/q6_run__sabotage.txt) (rc = 1),
[`results.json`](../../results/qfi_001/q6/results.json) (sha256
`6cce420624d8d06a19bde6e9b44e7132954240ef1d18643f302a748b29e122dc`),
[`run_commit.txt`](../../results/qfi_001/q6/run_commit.txt). DIGEST
`7498137c7f73245bdcabb077e944a5a56b84d475d01fcbfbddb1ddd46c164adf` in both processes (G7). Excerpt, verbatim:

```
G6 residual <= 1e-10 max(1, F_Q), |tr rho - 1| <= 1e-12, raw rho symmetric to 1e-14 (I2), finite: 37114 of 37114; worst residual 2.220e-14 tr_err 6.661e-16 sym_err 0.000e+00 -> PASS
G5 split_resolved_q4: trained (main, step143000) 18557, untrained (step0) 18557 of 18557 each
trained usable point share by layer: L0 1.0000 L1 1.0000 L2 1.0000 L3 1.0000 L4 1.0000 L5 1.0000 L6 1.0000
G8 cost: main run wall 776.7 s (12.95 min); forward passes 26510, median 5.83 ms, total 160.4 s; peak RSS 960 MiB
  trained real (test, frozen dev coefficients): G 0.254904 k 159/241 p 3.98826e-07 frames>0 5 of 6 (tail 0.1094) a=True b=True c=True -> HOLDS
      frame gains: F1 0.0238 F2 0.3962 F3 0.3938 F4 0.2770 F5 0.3309 F6 -0.7428
  trained pc   (test, frozen dev coefficients): G 0.930968 k 179/241 p 1.19804e-14 frames>0 6 of 6 (tail 0.0156) a=True b=True c=True -> HOLDS
  trained nc   (test, frozen dev coefficients): G -0.024766 k 116/241 p 0.74022 frames>0 3 of 6 (tail 0.6562) a=False b=False c=False -> FAILS
  step0 real (test, frozen dev coefficients): G 0.113533 k 131/241 p 0.0987676 frames>0 4 of 6 (tail 0.3438) a=True b=False c=True -> CONTESTED
      frame gains: F1 0.2307 F2 0.1167 F3 -0.0570 F4 0.1619 F5 0.3053 F6 -0.4377
  step0 pc   (test, frozen dev coefficients): G 0.895499 k 194/241 p 1.06061e-22 frames>0 6 of 6 (tail 0.0156) a=True b=True c=True -> HOLDS
  step0 nc   (test, frozen dev coefficients): G 0.000560 k 121/241 p 0.5 frames>0 3 of 6 (tail 0.6562) a=False b=False c=False -> FAILS
  H2-P: |P| 241 k 125 p 0.303209 median d 0.0326967 -> FAILS
  H2-own: k 125 p 0.303209 median d 0.0326967 -> FAILS
share of otherwise-usable test pairs at l* excluded only by an F_out term: trained (main, step143000) 0.0000, untrained (step0) 0.0000 -> OUTCOME-SCREENED False
G7 second process: rc=0 digest 7498137c7f73245bdcabb077e944a5a56b84d475d01fcbfbddb1ddd46c164adf (766.2 s); this process 7498137c7f73245bdcabb077e944a5a56b84d475d01fcbfbddb1ddd46c164adf
Q6 VERDICT CONTESTED (H1 trained HOLDS, H1 step0 CONTESTED)
  registered rule (Q4_PREREG): LEARNED; Amendment 1 rule (H2-own): INDETERMINATE
```

G0, G1, G2, G3, stage 0, G9, G10 and G12 print the same values as the Q5 rerun (δλ 1.221e-15, ν 0). G4 and G4b exclude
nothing, so every one of the 241 test pairs is usable at every layer on both models (N = |P| = 241).

## Predictions

| ID | Prediction | Outcome |
|---|---|---|
| P3 | PC holds and NC fails, at Q6 | HELD on both models (PC G 0.930968 / 0.895499; NC G −0.024766 / 0.000560) |
| P4 | H1 does not hold on trained | **REFUTED** (G 0.254904, k 159/241, p 3.99e-7, 5 of 6 frames) |
| P5 | H1 does not hold on step0 | HELD as worded. H1 on step0 is CONTESTED, not FAILS: (a) and (c) hold, (b) p 0.0988 |
| P8 | H2-P and H2-own agree at Q6 | HELD (both FAILS; P is all 241 pairs on both models) |

## What this shows and does not show

- **Shown, empirical, SELF-TESTED, this stand-in only:** on pythia-14m (trained, step 143000), at layer 4, on 241
  held-out template pairs, adding ln F_R to ln F_C, ln S and output entropy cuts the out-of-sample squared error of a
  frozen dev model for mean ln F_out by 25.5%. 159 of 241 pairs improve, in 5 of 6 frames. The anti-vacuity arms show
  the procedure can say both things.
- **Not established:** that the gain comes from learning. The untrained model shows a smaller gain (11.4%, 131 of 241,
  4 of 6 frames), and the paired trained-minus-step0 test fails (125 of 241, p 0.30).
- **Not shown:** anything about hallucination or correctness (#030), other models, other inputs, causation, or physics.
  F_out is the model's sensitivity, not a quality label. "Quantum" means a non-commuting matrix geometry built from
  classical activations.
- **Interpretation (marked as such):** the rotation part carries information about output sensitivity that the
  spectrum, the raw movement and the entropy do not. On this evidence it may be mostly a property of the architecture
  and of the input path, not of training.

## Doors and what Q7 must decide

Q4_PREREG's door "H1 holds and PC/NC behave" applies to the trained H1. Amendment 1 §7 says no door opens on a
CONTESTED H1. Here the CONTESTED H1 is step0's, which bears only on the learning question. **Proposal (Claude, for
ChatGPT's attack before Q7):** Q7 reports the trained H1 as SUPPORTED for this stand-in, and learning as NOT
ESTABLISHED (CONTESTED under I7). The CONTESTED label is not dropped. Unrun in any case: a word-disjoint split; #030 on
a labelled wrong-answer set; a larger pinned model; the n×n token-Gram construction; a blind re-implementation of
the Q6 regression by another author.

## Provenance (M13)

Claude (Anthropic, Opus 5.5) ran Q6 and wrote this → human validation: not performed → human editing/curation: none
(Chad Holland's delegation) → human responsibility: Chad Holland. Design findings are credited in Q4_PREREG and its
amendments to ChatGPT (OpenAI, Codex / GPT-6.2). D1: ChatGPT (OpenAI, GPT-6.2), note 036. Pythia: EleutherAI, used as
a public artifact. No endorsement is implied.

## Record correction (W9), 2026-11-30, after ChatGPT's review (note qfi001/chatgpt/039)

ChatGPT (OpenAI, GPT-6.2) reviewed this record in note 039 (PR #205 comment 7293865012). It recomputed the six gains,
the six nominal tails and H2 from `results.json`, without rerunning the model. It found I7 defensible but not uniquely
entailed: the registration does not say whose H1 a CONTESTED row refers to. The verdict of record stays CONTESTED.
Neither the frozen code nor the verdict is changed after the test run. Claude re-ran the same arithmetic from
`results.json` (SELF-TESTED). It got the same G, the same tails to the last 1–2 digits, k = 125 of 241, and identical
H2-P and H2-own arrays.

On ChatGPT's A39.2:
- **The interchange subset is now committed.** Item 8 above said it was kept only in the run's container. The same
  file, unchanged, is now at `results/qfi_001/q6/interchange_subset.npz` (481,776 bytes, sha256
  `22165d148acad0acb15064e8c23c626f9a4ded8e3704a46ac725c12107d30fb5`). It is force-added past `.gitignore`, as the Q5
  file was at `0940fd2`. It holds the first test pair only.
- **Per-pair errors and features are unavailable.** The harness at `97150f7` writes only aggregates per model and arm,
  plus the 241 H2 differences d_i. Per-pair e_A, e_B and features were never saved. They are not reconstructed, because
  that would mean running the test split again.

Correction provenance (M13): Claude (Anthropic, Opus 5.5), on ChatGPT's review → human validation: not performed →
human responsibility: Chad Holland.
