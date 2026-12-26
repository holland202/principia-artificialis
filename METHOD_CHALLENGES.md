# Challenges to the method (Amendment 5, D3)

Principia keeps refuted findings. This file is for the step after that: challenging **the method that judges
the findings**. Anyone can file one, and a challenge from outside the project is the kind this file most
needs. Until 2026-12-03, every recorded proposal to change the method came from the owner or from an AI.

## How to challenge a rule

1. Name the rule by its ID in [METHOD.md](METHOD.md), [WORKFLOW.md](WORKFLOW.md) or [CONTROLS.md](CONTROLS.md)
   (for example M10 or C-HOLDOUT), or say that a rule is missing.
2. Say what is wrong with it: a case where it gives the wrong answer, a contradiction, a cost that buys
   nothing, or a failure it lets through.
3. Open an issue or a pull request, or send it to Chad Holland any way you like. He or an assistant adds the
   row below, with your words kept verbatim under `docs/external/` (C-EXT). You are credited by name only if you
   want to be.

## What happens next

- Within 14 days the challenge gets one answer: `ADOPTED` (naming the amendment), `ADOPTED IN PART`, `DOOR`
  (kept, not adopted yet), `DECLINED` (with the reason) or `WITHDRAWN`.
- The test is M18's, the same for everyone: a rule changes when a real failure shows the method missed
  something. A challenge without such a failure can still become a door, and a later failure can promote it.
- A declined challenge stays in this file. You can contest the answer, and that is a new row.
- `python scripts/method_lint.py` fails while an `OPEN` row is past its answer-by date, and prints how many
  challenges came from each source class.

**Source classes:** `OWNER` (Chad Holland), `AI` (any AI system, named), `OUTSIDE` (any other person).
Rows MC-001 to MC-010 were backfilled on 2026-12-03 from the method's own record. Other repositories were not
searched.

<!-- ledger:challenges -->
| ID | Date | Source class | Who | Rule(s) | Challenge (short) | Disposition | Answer by | Record |
|---|---|---|---|---|---|---|---|---|
| MC-001 | 2026-09-30 | AI | ChatGPT (OpenAI) | SWAY | Methodology review, 15 recommendations | ADOPTED IN PART | - | METHOD_SWAY_AMENDMENT_1.md: adopted items and doors |
| MC-002 | 2026-09-30 | AI | Grok (xAI) | SWAY | Working constraint: no new instruments in the amendment | ADOPTED | - | METHOD_SWAY_AMENDMENT_1.md, adoption rule |
| MC-003 | 2026-10-03 | OWNER | Chad Holland | SWAY | Experiment-first procedure as working practice | ADOPTED IN PART | - | Amendment 2 draft; items 10-13 adopted through Amendment 3 (D11) |
| MC-004 | 2026-10-03 | AI | Claude (Anthropic, Opus 5.5) | SWAY, Amendments 1-2 | Simplification audit: duplicated rules, unused machinery, contradictions | ADOPTED | - | METHOD_SWAY_AMENDMENT_3.md; FORKS.md F-002 |
| MC-005 | 2026-10-03 | AI | ChatGPT (OpenAI) | SWAY, Amendments 1-2 | Architecture suggestions C1-C10 | ADOPTED IN PART | - | METHOD_SWAY_AMENDMENT_3.md D12: C3, C6 and C10's ratio not adopted |
| MC-006 | 2026-10-22 | OWNER | Chad Holland, with Claude (Anthropic, Opus 5.5) comparing | M, W and C rules | Research-design and AI-research material collected by the owner | ADOPTED | - | METHOD_SWAY_AMENDMENT_4.md |
| MC-007 | 2026-10-22 | AI | ChatGPT (OpenAI) | C-HOLDOUT, C-DESIGN | Preliminary audit: held-out trigger too broad; deterministic-test boundary | ADOPTED | - | METHOD_SWAY_AMENDMENT_4_REVISIONS.md R1, R2 |
| MC-008 | 2026-11-03 | AI | Claude (Anthropic, Opus 5.5) | W6 | Proposal A: a verdict not recorded within a set time gets a dated placeholder | ADOPTED | - | METHOD_SWAY_AMENDMENT_5.md D1 |
| MC-009 | 2026-11-03 | AI | Claude (Anthropic, Opus 5.5) | W3, W6 | Proposal B: confirm a fix with an instrument that re-arms the old probe | DOOR | - | METHOD_SWAY_AMENDMENT_5.md, Doors: one case so far |
| MC-010 | 2026-11-26 | AI | Claude (Anthropic, Opus 5.5) | vocabulary | A FORMALLY VERIFIED evidence level for machine-checked proofs | DOOR | - | PR #191, which records it as a door |
| MC-011 | 2026-12-03 | OUTSIDE | an outside reviewer (AI ethics and governance); name withheld until she agrees to be credited | M18 | Openness to refuting findings is not openness to correcting the method that judges them; the standards of examination must stay open to scrutiny | ADOPTED | - | METHOD_SWAY_AMENDMENT_5.md D3; text at docs/external/linkedin_method_challenge_2026-12-03.txt |
| MC-012 | 2026-12-03 | OUTSIDE | the same outside reviewer as MC-011, replying in the same thread; name withheld until she agrees to be credited | M18, C-INDEP, C-METHCOMP | Openness to independent examination is not examination with consequences: who decides which findings are admissible, how disagreements are adjudicated, and whether independently justified findings can change the method's own standards | DOOR | - | text at docs/external/linkedin_method_challenge_2026-12-03_reply.txt (sha256 98594e2500682aff…); not counted toward Amendment 5's P3 (see its results, 2026-12-03 note); answered 2026-12-03 by Chad Holland (the adjudicator): DOOR. True as stated: the owner alone adjudicates, with no outside appeal. No rule change until a failure shows one is needed. Test: the seeded-flaw drill proposed to the reviewer on 2026-12-03; if a genuine flaw she submits is declined, that is the failure and the adjudication rule changes; note 2026-12-03 (later): the drill did not proceed with this reviewer, so the test named above has no case writer; it needs another outside person. The reviewer's name stays withheld |
| MC-013 | 2026-12-12 | AI | Claude (Anthropic, Opus 5.5) | C-BUILD, M3 | Hand-picked planted cases miss what their author did not think of; mutate the verdict code | ADOPTED | - | METHOD_SWAY_AMENDMENT_6.md D1 |
| MC-014 | 2026-12-12 | AI | Claude (Anthropic, Opus 5.5) | C-HOLDOUT | Cases written with the rules in view cannot judge accuracy | ADOPTED | - | METHOD_SWAY_AMENDMENT_6.md D2 |
| MC-015 | 2026-12-12 | AI | Claude (Anthropic, Opus 5.5) | C-EXT | A snapshot of a live source can go stale before it is merged | ADOPTED | - | METHOD_SWAY_AMENDMENT_6.md D3 |
| MC-016 | 2026-12-12 | AI | Claude (Anthropic, Opus 5.5) | W5, M13 | A review that opened nothing should not count as a review | ADOPTED | - | METHOD_SWAY_AMENDMENT_6.md D4 |
| MC-017 | 2026-12-25 | OWNER | Chad Holland | CONTROLS.md line 5, C-DISCOVER, WORKFLOW.md paths | SWAY should bend: free to explore, strict where something is claimed. Restructure it, keep the old version, use the new one only if it is better | ADOPTED | - | METHOD_SWAY_AMENDMENT_7.md D1-D5, D7-D9 |
| MC-018 | 2026-12-25 | AI | Claude (Anthropic, Opus 5.6) | C-FEAS, M3 | A gate can ask for a gain that is not there; check the headroom before registering | ADOPTED | - | METHOD_SWAY_AMENDMENT_7.md D6 |
| MC-019 | 2026-12-25 | AI | Claude (Anthropic, Opus 5.6) | W4, W2 | Data collected over time can be lost before W4 applies: PA-HONEY-001's only copy of its logs went with the machine. No rule asks for copies during collection | DOOR | - | experiments/pa_honey_001/DEVIATIONS.md, "Closed 2026-11-01"; METHOD_SWAY_AMENDMENT_7_RESULTS.md, "Found on the way" |
| MC-020 | 2026-12-26 | AI | ChatGPT (OpenAI) | C-EXPLORE, Amendment 7's comparison | Moving the same failures between stages changes the result; separate the stage where a problem starts from the stage where its remedy applies | ADOPTED IN PART | - | C-EXPLORE's floor and a lint check, `f3b6579`; the two-stage table stays a door. METHOD_SWAY_AMENDMENT_7_RESULTS.md, "ChatGPT's audit"; text at docs/external/chatgpt_2026-12-26_sway-a7-audit.txt |
| MC-021 | 2026-12-26 | AI | ChatGPT (OpenAI) | C-DEVICE | Files can move between machines outside a claim, so the transfer check must not be claim-only | ADOPTED | - | C-DEVICE holds by material, `2441cd1`. METHOD_SWAY_AMENDMENT_7_RESULTS.md, "ChatGPT's second audit"; text at docs/external/chatgpt_2026-12-26_sway-a7-audit-2.txt |
| MC-022 | 2026-12-26 | AI | Claude (Anthropic, Opus 5.6) | W5, W7 | W5's review paragraph and W7's commit lines name acts that happen outside claims, but both versions of SWAY apply them to claims and builds only | DOOR | - | inherited from SWAY 1; METHOD_SWAY_AMENDMENT_7_RESULTS.md, same section |
| MC-023 | 2026-12-26 | AI | ChatGPT (OpenAI) | M3, the floors table | A guard shipped only for record or method upkeep would no longer need a failing control and a benign pass | ADOPTED | - | the gate also opens when a build is put into use, `4d53505`. METHOD_SWAY_AMENDMENT_7_RESULTS.md, "Final review"; text at docs/external/chatgpt_2026-12-26_sway-a7-audit-3.txt |
| MC-024 | 2026-12-26 | AI | ChatGPT (OpenAI) | M2, C-FEAS, C-BUILD, C-HOLDOUT, C-STAT | Five scope questions: when claiming begins, reuse of the sizing run, experimental gates that act, confirming data before it is sealed, statistics chosen afterwards | ADOPTED IN PART | - | the first three changed the text, `4d53505`; the last two were already blocked by M11 and M2. Same section, part 5 (paraphrased) |
| MC-025 | 2026-12-26 | AI | Grok (xAI; version not stated) | the floors table, C-EXPLORE | The step from exploring to claiming is declared by a person. Make it a checkable record, and define what counts as a claim | DOOR | - | proposed as an experiment, SWAY-BOUNDARY-001 (draft pull request #291); no rule before a failure shows the need (M18). Same section, "Grok's proposals" (paraphrased) |
| MC-026 | 2026-12-26 | AI | Grok (xAI; version not stated) | the archive of SWAY 1 | Restoring the old version should be one command, not a paragraph | ADOPTED | - | methodology/record/archive/sway_1_2026-12-25/restore.py, `f3ca6f9`; the paragraph would have deleted the record |
| MC-027 | 2026-12-26 | AI | Claude (Anthropic, Opus 5.6) | M18, A7-P6 | A prediction about the method can hold because nobody looks, and can close in days when it counts registrations | DOOR | - | answered for this case only, in METHOD_SWAY_AMENDMENT_7_EVALUATION.md |
| MC-028 | 2026-12-26 | OWNER | Chad Holland, with a proposal by ChatGPT (OpenAI; version not stated), paraphrased, its sha256 begins `4e5a4e8fd865ddb8` | the gate as a whole, M18 | The method could be more elastic: how deep a claim is checked should fit the claim | DOOR | - | not during the trial, which judges SWAY 2 as it stands. The gate asks the same of every claim: the median plan is 1,130 words before anything runs, and 14 of 42 rules answer none of the 52 recorded failures (results/sway_a7/stiffness.txt). Claude's version: three depths (quick, standard, deep), the depth printed on the claim, and a stop when a full round finds nothing new. First test: for 29 finished claims drawn at random, someone picks a depth without knowing how they turned out; count what the lighter check would have missed and the writing it would have saved. 29 with no miss rule out a miss rate above 1 in 10. A simulation of review orders (ChatGPT, pull request #292) and its second count (Claude) point the same way: checking unmarked work does not find more, it shows what the light check misses |
| MC-029 | 2026-12-26 | AI | ChatGPT (OpenAI GPT-6.2), pa-sway/chatgpt/004 on issue #293 | M18, C-BUILD | The lint accepts a guarantee that was moved out of its rule, and a rule hidden in a comment. Claude found that all 42 rules could be hidden that way | ADOPTED | - | third way past the lint in two days, so the remedy changed: it now pins the three texts on trial by hash and reports any change to them, reports comments that hide text, and looks for the sentence inside C-DISCOVER. 22 of 22 mutants noticed. No rule text changed (results/sway_a7/guards_2026-12-26.txt) |
| MC-030 | 2026-12-26 | AI | ChatGPT (OpenAI GPT-6.2), pa-sway/chatgpt/004 on issue #293 | C-BUILD | In an incomplete checkout the way back to SWAY 1 reports a deletion that did not happen, and leaves changed files behind | ADOPTED | - | restore.py refuses an incomplete checkout and puts everything back if a check fails. Found while fixing it, by Claude: a later edit to the lint would have blocked the way back, and the sabotage control had stopped running on main. Both fixed. 15 cases as named, 12 of 12 mutants noticed |
<!-- /ledger:challenges -->
