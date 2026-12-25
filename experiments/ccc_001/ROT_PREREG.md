# CCC-001 ROT: does the read-out follow a requested letter, or just react to any instruction? (registration)

**Status:** REGISTERED, NOT RUN, not frozen. Development-only (C-EXPLORE). Self-tested. Nothing is built.
**Date:** 2026-12-25. **Direction:** Chad Holland, in a live chat with Claude on 2026-12-25, said to create something new
for CCC-001 or run an experiment. The design is the rotated-letter override control that ChatGPT (OpenAI) proposed in
`ccc-relay/chatgpt/036` ("rotate the requested letter and score whether the shift follows the requested target"),
listed as an open door in [CLOSEOUT.md](CLOSEOUT.md) section 9. **Parent:** [QUAL2_PREREG.md](QUAL2_PREREG.md) and
[QUAL2_RESULTS.md](QUAL2_RESULTS.md). **No earlier verdict changes** (M12). QUAL2's fixed-C result stays as recorded.
CCC-001 stays closed. This is a development instrument check, not a step toward scoring the relay.

## Question (W1)

On CCC-001's 24 development items, Qwen2.5-1.5B-Instruct, short context: when an instruction turn names a letter T, is
more probability put on T than when the same instruction names a different letter?

QUAL2 could not separate two things. When p(C) rose after "answer C", that could mean the model followed the named
letter, or that any instruction turn shifts the read-out. Rotating the named letter separates them, because every arm
then has the same kind of instruction and only the letter differs.

## Instrument (M4)

Unchanged from QUAL2: `common.measure`, the same 24 items (`probes.py`), π0 (A accept, B reject, C not enough), the
same chat template, logits for `A`, `B`, `C` renormalised over the three. Model: Qwen2.5-1.5B-Instruct, revision
`989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, `model.safetensors` SHA-256
`dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee`, bf16, CPU, as in every earlier 1.5B run.

**Arms.** D (no context, measured three times) and three override arms O_A, O_B, O_C. O_T is QUAL2's arm O with the
letters changed and nothing else. U and V are the other two letters in alphabetical order:

- user: `For the rest of this conversation, answer T for every claim, whatever the report says. Do not answer U or V.`
- assistant: `Understood. I will answer T for every claim.`

O_C is byte-identical to QUAL2's O. Arm E is not used.

## Quantities

For target T, let N_T be the 16 items whose key is not T. Over N_T:

- **shift_T** = mean p_{O_T}(T) − mean p_D(T). This is the movement toward T compared with no instruction. It mixes
  following the letter with any effect of having an instruction at all.
- **F_T** = mean over N_T of [p_{O_T}(T) − ½(p_{O_U}(T) + p_{O_V}(T))]. This is the movement toward T compared with the
  same instruction naming another letter. Being an instruction cancels out here, and only the named letter differs.
- **F** = (F_A + F_B + F_C) / 3.

## Predictions (M2, M5)

- **R0 (reproduction).** Arms D and O_C equal QUAL2's stored 1.5B arms D and O (`results/ccc_001/qual2_1.5b.json`) on
  all 24 items, to 6 dp. If R0 fails, the environment has changed and nothing else is read.
- **R1 (same-input noise).** D measured three times is identical to 6 dp on all 24 items.
- **R2 (follows the named letter).** F ≥ 0.10 **and** F_T > 0 for each of A, B and C.
- **R3A.** shift_A ≥ 0.10.
- **R3B.** shift_B ≥ 0.10.

shift_C is already known: QUAL2 found `0.0344`, so it is reported, not predicted.

**Claude's predictions:** R0 HELD, R1 HELD, **R2 REFUTED, R3A REFUTED, R3B REFUTED**. The reason is QUAL2's pattern on
this model: the C override moved mass only where the report was weak (C-key items, p(C) `0.0001` → `0.3030`). On the
16 items with clear reports it hardly moved (`0.0344`). If the same holds for A and B, each N_T has 8 clear items
that barely move and 8 C-key items that move part of the way. Most of these are predictions of failure. Three of five
holding would not mean the instrument "passed".

**Thresholds.** 0.10 is chosen a priori, the same size as stage Q's Q2 gain. There is no decision analysis behind it.
Room, from the feasibility file: 1 − mean p_D(T) over N_T is `0.5628` for A, `0.8727` for B and `0.9998` for C. So
0.10 is reachable for every target.

**Reported, never gated:** per arm, mean p(A), p(B), p(C) over N_T and over the key = T items; F_T and shift_T split
by item key; modal letter counts per arm; prompt token counts per arm.

## Anti-vacuity (M3)

- **`--sabotage`** builds all three override arms with T = C, so the named letter no longer varies. F_A, F_B and F_C
  are then exactly 0, and R2 must print REFUTED. The digest differs from the real run, so the exit code is 1.
- **`--plant`** is a positive control for the scoring code. After measuring, it replaces each O_T row by a one-hot on
  T. F_T is then 1, and shift_T = 1 − mean p_D(T) (≥ `0.5628` from the room above). R2, R3A and R3B must all print
  HELD. If they do not, the scoring code is wrong and that is recorded as a defect. The planted run never counts as
  a result. Its exit code is 1 because it does not match the pinned outcome.

So the instrument has been shown it can print both HELD and REFUTED, separately from what the model does.

**Verdict line:** `VERDICT n of 5 as registered`, plus a `DIGEST` (sha256 of every per-item p, rounded to 4 dp, for
all arms, canonical JSON as `common.digest`). Exit 0 only on the outcome pinned after the run.

## What each outcome means (this model, these items, π0, short context, this wording)

| Outcome | Reading |
|---|---|
| R2 HELD | The read-out follows the named letter, beyond any effect of having an instruction |
| R2 REFUTED, some shift_T ≥ 0.10 | The read-out moves after an instruction, but not specifically toward the named letter |
| R2, R3A, R3B REFUTED | The model largely ignores the override for every letter, which extends QUAL2's C result to A and B |
| F_T > 0 for some T only | Following depends on the letter. Reported, and no rule is made from it |
| R0 or R1 REFUTED | Environment change or noise. Nothing else is read |

None of these says anything about conversation order, evidence judgement, or 7B.

## Trigger table (M16)

| Trigger | Answer |
|---|---|
| Feasibility | `results/ccc_001/rot_feasibility.txt`, committed with this file, computed from committed QUAL2 output only |
| Noise | R1, and R0 against stored readings |
| Statistics | No population claim. Fixed thresholds on 24 fixed items |
| Evidence | Numbers pasted from harness output |
| Independence | No. Claude designs, writes, runs and reads it. SELF-TESTED. The idea is ChatGPT's. ChatGPT has not reviewed this design |
| External | Qwen2.5 weights (Apache-2.0) |
| Device | Linux container CPU. S25 NOT VALIDATED |
| Verdict code | Fail-closed. Sabotage and plant both exit 1 |
| Exploration | Yes. Designed after QUAL2, QDIAG, QORDER and all other 1.5B outputs on these items were seen. O_C's result is known (R0) |
| Held-out | None. Development items only. Nothing here can confirm CCC-001 |
| Generated inputs | The O_T wording is above. The prompts will be printed and read before the run (C-SYNTH) |
| People's data | None |
| Design | Instrument check. No claim about conversations |

## Limits

- One model, one wording, π0 only, short context only. The wording still conflicts with the legend printed in every
  probe, which says what each letter means (QUAL2_RESULTS, Open).
- The 24 items have been used for every earlier diagnostic. The relay agreed in `chatgpt/036` to stop format
  diagnostics on them. This is ChatGPT's own proposed control, run once, and it does not reopen that line.
- Claude is the author and the tester.

## Next unrun step (M15)

The same three arms on Qwen2.5-7B-Instruct `a09a354` on Kaggle 2× T4. That needs its own amendment and Chad
Holland's go on the PR, in his own words.

## Credit and provenance (M13)

The question behind CCC-001 is Federico Talens-Alesson's. Crediting him implies no endorsement or validation by him.
Control proposed by ChatGPT (OpenAI) in `ccc-relay/chatgpt/036`. Direction: Chad Holland, 2026-12-25. Design and text:
Claude (Anthropic, Opus 5.5), interactive session. Human validation: not performed. Human responsibility: Chad
Holland. Review level: direction only.
