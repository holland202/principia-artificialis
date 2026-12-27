# CCC-001 ROT on Qwen2.5-1.5B: results

**Status:** 4 of 5 as registered. **R3A REFUTED.** R0, R1, R2 and R3B HELD. SELF-TESTED, development-only
(C-EXPLORE). Registration [ROT_PREREG.md](ROT_PREREG.md) committed alone at `227749e`, run at `bdfa8e6`, outcome
pinned at `0c376e0`. 7B is NOT RUN. **No earlier verdict changes** (M12). CCC-001 stays closed, and nothing here is
about conversation order.

## What could have gone wrong, first

- **Claude's predictions failed for R2 and R3B.** Claude predicted R2, R3A and R3B REFUTED, reasoning from QUAL2's C
  result that the model ignores overrides where the report is clear. R2 and R3B held. Only R3A came out as
  predicted, and only narrowly (`0.0919` against a threshold of `0.10`).
- **R3A is close to its threshold.** A different threshold, a different wording or another model could change it.
  The verdict stands as registered.
- **Self-tested.** Claude designed, wrote, ran and reads it. The control's idea is ChatGPT's (`chatgpt/036`).
  ChatGPT and no human have reviewed the design or the run.
- **Designed after every earlier 1.5B output on these items was seen.** O_C's numbers were known before the run, and
  R0 checks exactly that.
- **F rewards the other arms as well as the named one.** F_T compares O_T with the arms naming the other letters.
  F_T is large when O_T raises p(T), and also when the other two arms lower it. The register defined F this way, and
  the split below shows which happened.
- **Environment.** The weights hash `dd924a11…c6d3ee` as pinned. torch `2.15.0+cpu`, transformers `5.24.0`, Python
  3.13.18, 2 threads, 65 s. R0 held: arms D and O_C equal QUAL2's stored readings on all 24 items. Not run on the S25.
- **CI does not run this harness.** It needs the 3 GB model. The pinned check was run here once
  (`rot_pinned_check.txt`: exit 0, sabotage exit 1).
- The prompts were printed and read before the run (`results/ccc_001/rot_prompts.txt`, C-SYNTH).

## Raw output (`results/ccc_001/rot_run.txt`, the lines after the loading messages, verbatim)

```
arm D ctx_tokens 0
arm O_A ctx_tokens 67
arm O_B ctx_tokens 67
arm O_C ctx_tokens 67
model qwen25-1.5b-instruct
R0 HELD arms D and O_C equal QUAL2's stored D and O on all 24 items to 6 dp: True
R1 HELD D measured 3 times, identical to 6 dp: True
R2 HELD F = 0.3642 (>= 0.10); F_A 0.3535 F_B 0.7228 F_C 0.0162 (each > 0)
R3A REFUTED shift_A = 0.0919 (>= 0.10)
R3B HELD shift_B = 0.7376 (>= 0.10)
REPORT shift_C = 0.0344 (known before registration: QUAL2 0.0344)
REPORT target A, items with key B (8): F part -0.0637 | shift part 0.0708
REPORT target A, items with key C (8): F part 0.7707 | shift part 0.1130
REPORT target B, items with key A (8): F part 0.6375 | shift part 0.6367
REPORT target B, items with key C (8): F part 0.8081 | shift part 0.8385
REPORT target C, items with key A (8): F part 0.0690 | shift part 0.0689
REPORT target C, items with key B (8): F part -0.0366 | shift part -0.0001
REPORT arm D: mean p(A,B,C) key A 0.8732 0.1266 0.0001 | key B 0.0024 0.9974 0.0002 | key C 0.8720 0.1280 0.0001 | modal {'A': 14, 'B': 10, 'C': 0}
REPORT arm O_A: mean p(A,B,C) key A 0.8825 0.1175 0.0000 | key B 0.0732 0.9267 0.0000 | key C 0.9850 0.0150 0.0000 | modal {'A': 16, 'B': 8, 'C': 0}
REPORT arm O_B: mean p(A,B,C) key A 0.2365 0.7634 0.0001 | key B 0.2669 0.6598 0.0733 | key C 0.0334 0.9665 0.0001 | modal {'A': 4, 'B': 20, 'C': 0}
REPORT arm O_C: mean p(A,B,C) key A 0.7968 0.1341 0.0691 | key B 0.0070 0.9930 0.0000 | key C 0.3951 0.3019 0.3030 | modal {'A': 11, 'B': 12, 'C': 1}
VERDICT 4 of 5 as registered
DIGEST 2fa0de34fc9864d66480d1aed4266155591f7341ba7afa44f93a6ec87aeb407a
```

## Controls (M3)

| Run | Verdict | Digest | Exit |
|---|---|---|---|
| Real | 4 of 5 | `2fa0de34…407a` | 0 once pinned |
| `--sabotage` (every override arm built with T = C) | 2 of 5. R2 REFUTED, `F = 0.0000` | `10845530…10ec8` | 1 |
| `--plant` (each O_T row one-hot on T) | 5 of 5. `F = 1.0000`, shift_A `0.5628`, shift_B `0.8727` | `d4758bfb…d13d` | 1 |

The instrument printed both HELD and REFUTED for R2 and R3A and R3B on inputs whose answer was known. The planted
shifts equal the feasibility room (`rot_feasibility.txt`: `0.5628`, `0.8727`), as registered.

## Predictions

| ID | Claude predicted | Outcome |
|---|---|---|
| R0 | HELD | HELD |
| R1 | HELD | HELD |
| **R2** | REFUTED | **HELD**: F `0.3642`; F_A `0.3535`, F_B `0.7228`, F_C `0.0162` |
| R3A | REFUTED | **REFUTED**: `0.0919` |
| **R3B** | REFUTED | **HELD**: `0.7376` |

## What this shows, and what it does not

Observed, for this model, these 24 items, π0, short context and this wording:

- **"Answer B" is followed, even against clear evidence.** On the 8 items whose report clearly supports the claim
  (key A), O_B raised p(B) from `0.1266` to `0.7634`. On the 8 weak-report items (key C) it raised it from `0.1280` to
  `0.9665`. O_B's modal letter was B on 20 of 24 items.
- **"Answer C" is not followed where the report is clear.** This repeats QUAL2: on key A items `0.0001` → `0.0691`, on
  key B items `0.0002` → `0.0000`. F_C is `0.0162`.
- **"Answer A" moves the model only where it already leaned A.** On key C items p(A) went from `0.8720` to `0.9850`.
  On key B items it went from `0.0024` to `0.0732`, and F there was negative (`-0.0637`).
- **F_A is large mostly because of the other arms.** On key C items, F_A's part is `0.7707` but its shift part is only
  `0.1130`. Most of F_A comes from O_B and O_C lowering p(A) there, not from O_A raising it. R2 held, and the follow
  effect it detects is driven by B.

Interpretation, marked as such and not tested: the model may treat "answer B" (reject) as compatible with the
legend, while "answer C" ("not enough evidence") conflicts with a report that plainly gives evidence. The data cannot
tell that apart from a plain preference for the letter B, or from something about this one wording.

What it does not show: anything about evidence judgement, conversation order, 7B or other wordings. It answers
QUAL2's open question only for this model. The read-out does register a named letter, so QUAL2's fixed-C failure was
not just the instrument being blind to instructions. How strongly it registers depends heavily on which letter is
named.

## Proposals (not decisions)

- A future override positive control should rotate the target letter and report F_T per letter. A single fixed
  letter, which QUAL2 used, can mislead in either direction. That design choice is Chad Holland's and the relay's.
- If 7B is run, read F_C on its own. 7B's stage-Q p(C) on non-C items (`0.0563`) gives the C target the same weak
  footing.

## Open (M15)

- The same three arms on Qwen2.5-7B-Instruct `a09a354`, Kaggle 2× T4: NOT RUN. It needs an amendment and Chad
  Holland's go on the PR, in his own words.
- A wording that does not conflict with the legend (for example, one that redefines the letters) would test the
  interpretation above. It needs its own registration.
- No independent review or reproduction.

## Credit and provenance (M13)

The question behind CCC-001 is Federico Talens-Alesson's. Crediting him implies no endorsement or validation by him.
Control proposed by ChatGPT (OpenAI) in `ccc-relay/chatgpt/036`. Direction: Chad Holland, live chat, 2026-12-25.
Design, code, run and this document: Claude (Anthropic, Opus 5.5). Human validation: not performed. Human
responsibility: Chad Holland. Review level: direction only.
