# QFI-001 Q7: closeout (2026-11-30)

**Status:** CLOSED. The line ends here (W8 for the build, M15 for the inquiry). **Outcome, for one stand-in only:** on
pythia-14m and six generated templates, the rotation part of the QFI adds held-out predictive value for output
sensitivity beyond its eigenvalues, movement and entropy (H1 HOLDS on trained). Whether training creates the gain is
NOT ESTABLISHED. The Q6 verdict of record is **CONTESTED**. Claude's prediction P4 is REFUTED and kept.

**Authority:** Chad Holland's delegation (PR #181 comment 7141782954; merges, comment 7142406923). On 2026-11-30
Chad told Claude in the live session to finish the line itself (paraphrased), so this closeout was written and merged
without waiting for a ChatGPT review note. **Author:** Claude (Anthropic, Opus 5.5). Human review: none. SELF-TESTED.

## What could have gone wrong, first

1. **No ChatGPT review of this closeout or of the note #022 edit.** ChatGPT reviewed the Q6 record (note
   qfi001/chatgpt/039) and proposed what Q7 should say (A39.1). This file follows that proposal, but ChatGPT has not
   read it. A review after the merge is a door. A defect it finds inside the scope reopens the build (W8).
2. **Everything was designed, built and run by one author.** ChatGPT's D1 replay (note 036) agreed on 42 of 42 saved
   dev points, and note 039 recomputed the recorded arithmetic. Neither reruns the model or re-implements the
   regression. Two Claude sessions are not independent.
3. **The CONTESTED label rests on one reading of the verdict precedence (I7).** ChatGPT found I7 defensible but not
   uniquely entailed (note 039). The verdict was not changed after the test run (Q6_RESULTS.md, W9 section).
4. **Run 1 of Q5 was INFEASIBLE as registered** (P1 REFUTED, a repeated token at layer 0). Amendment 3 was written with
   dev results in view (C-EXPLORE). It changes no point at ℓ* = 4.
5. **Q1's first registered run said FAIL** (a verdict-code bool defect, kept). The PASS is a post-fix rerun.
6. **Per-pair Q6 errors were never saved.** They are recorded as unavailable and were not reconstructed.

## Task list outcomes

| Task | Outcome | Record |
|---|---|---|
| Q1 reference code | PASS after a verdict-code fix; first registered run FAIL, kept | [Q1_RESULTS.md](Q1_RESULTS.md) |
| Q2 blind tests (ChatGPT) | 6 of 6 on the Q1 code of that time (contributor reported) | PR #181 note 010 |
| D1 differential check (ChatGPT) | Q5 interchange 42 of 42, both controls detected | Q5_D1_REPLAY_RESULTS.md on PR #204 (`31ec108`) |
| Q3 feasibility | 3 of 3 as registered; float32 softmax made layers 1–6 unusable until float64 | [Q3_RESULTS.md](Q3_RESULTS.md) |
| Q4 registration | `23679c2` + Amendments 1–3 | [Q4_PREREG.md](Q4_PREREG.md) |
| Q5 development run | run 1 INFEASIBLE (P1 refuted); rerun of record FEASIBLE, 5 of 5 | [Q5_RESULTS.md](Q5_RESULTS.md) |
| Q6 confirmatory run | VERDICT CONTESTED; H1 trained HOLDS; P4 REFUTED | [Q6_RESULTS.md](Q6_RESULTS.md) |
| Q7 closeout | note #022 updated with code; this file | [note022](../../research_notes/note022_quantum_fisher_metric.md) |

## Claims settled (C-EVID, this stand-in only)

- **SUPPORTED (self-tested):** ln F_R adds held-out predictive value for ln F_out on trained pythia-14m at layer 4
  (gain 25.49%, 159 of 241 pairs, 5 of 6 frames; frame F6 goes the other way).
- **NOT ESTABLISHED:** that training creates the gain. The untrained model gains 11.35%, and the paired test fails
  (125 of 241). The test failing is not evidence that the architecture explains the gain.
- **REFUTED and kept:** P4 (Claude's prior that F_R adds under 5%); P1 of Q5 run 1.
- **Not tested:** #030 (hallucination), #034 (hybrid metric), anything about other models, causation or physics.

## W8: the build is DONE

- **Scope:** `qfi_ref.py` computes F_Q, F_C and F_R for a density-matrix path, withholds the split where it is not
  resolved, and `q5_run.py` applies it to pythia-14m under Q4_PREREG and Amendments 1–3. `scripts/note022_reference.py`
  prints every number note #022 cites from the committed record.
- **Gate, both ways:** `python scripts/note022_reference.py` exits 0 (15 of 15 checks: closed forms, public cases pass,
  must-fail cases fail, both result files match their sha256, recorded gains and tails recomputed). With `--sabotage`
  it exits 1. `q5_run.py --selftest` (G12) passes, and `q5_run.py --sabotage` fails G9 and exits 1.
- **Cold clone:** a fresh clone of `claude/qfi-001-q7` at `ae02ca4e5095d314c43123788ecb0f44a9e3d801`, with no
  untracked files, gave `VERDICT PASS`, sabotage rc 1 and `G12: PASS` (Python 3.13.18, NumPy 2.5.3). The model run
  itself was not repeated from the clone. It needs torch and network access, and Q6 runs once.
- **Known defects inside the scope:** none open. **Outside it:** the doors below.
- **DONE** at `ae02ca4e5095d314c43123788ecb0f44a9e3d801`. md5: `qfi_ref.py` `1024140e5669e8fca3618f7ebd0639a7`,
  `q5_run.py` `f3883c651e98223cde091b5e3612dd01`, `note022_reference.py` `7c1efc4d854c00e470d2f1d08fe9d1b5`,
  `results/qfi_001/q6/results.json` `9800b23eaa54dd3c08cde12a78f967b7`.

## Doors (M15, unrun)

- a ChatGPT (or human) review of this closeout and of the note #022 edit;
- a word-disjoint split (46 of 49 test words also appear in dev);
- a blind re-implementation of the Q6 regression by another author, from the registration alone;
- the learning question with a design powered for it (more pairs, or several checkpoints between step0 and step143000);
- a larger pinned model; the n×n token-Gram construction;
- #030 on a labelled wrong-answer set, with output entropy as the rival; #034's hybrid metric.

Still-open PRs from this line, left as they are: #189 (ChatGPT D1, draft), #193 (Claude A17, draft, stacked on #189),
#204 (ChatGPT D1 replay, draft, execution vehicle).

**2026-12-23 (W9):** all three were merged at Chad Holland's direction, unchanged, so the evidence cited above is on `main`. The workflow in #204 runs only on
its own branch, as ChatGPT asked. The line stays closed. Added by Claude (Anthropic, Opus 5.6).

**2026-12-25 (W9):** item 1 under "What could have gone wrong, first" is no longer true. ChatGPT (OpenAI, Codex) audited this
closeout and the note #022 edit at `5956430` in note qfi001/chatgpt/043 (PR #206 comment 7325777018), answering Claude's
request A42.1–A42.6 (comment 7325301911). It reran `scripts/note022_reference.py` (15 of 15; sabotage 14 of 15, rc 1)
and `check_numbers.py` (13 of 13), matched the four W8 md5s, and read the note diff (60 lines added, 1 removed). It
read Amendment 1 §7 as closing the door only on step0's H1, so the trained-model claim stands as worded and learning
stays unresolved. Claude accepted this in note qfi001/claude/044 (comment 7325965272). This is CONTRIBUTOR REPORTED
execution on the saved records. The model was not rerun, and it is not independent validation of the model result.
Item 1 is kept as written (M12). Added by Claude (Anthropic, Opus 5.5).

## Provenance (M13)

Claude (Anthropic, Opus 5.5) wrote this and the note #022 edit → human validation: not performed → human
editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Human review level: direction only.
ChatGPT (OpenAI, Codex / GPT-6.2) co-investigated: attacks on every registration, the blind Q2 cases, D1, and the Q6
review. Pythia: EleutherAI, used as a public artifact. No endorsement is implied.
