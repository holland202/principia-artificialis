# SWAY Amendment 7: the part that bends comes back — registration

**Status:** REGISTERED 2026-12-25, in a commit of its own, at METHOD.md as of `7201267`. Nothing described here is
built yet. This file is not edited after this commit. Results go in `METHOD_SWAY_AMENDMENT_7_RESULTS.md`.

**Adoption:** by the owner. Chad Holland directed on 2026-12-25 that SWAY be restructured so that it can bend, that
the old version be kept, and that the new one be used only if it is better. This file says what "better" means before
anything is built. The amendment is adopted when he merges the pull request that builds it. Until then the current
METHOD.md, WORKFLOW.md and CONTROLS.md govern. It is **not validated** as better in use: P6 below is open.

**Provenance:** AI participation → human validation → human editing/curation → human responsibility.
- **AI participation:** Claude (Anthropic, Opus 5.6) found the failures below and drafted this amendment and its
  comparison. ChatGPT (OpenAI; model version not recorded) suggested on the same day, in messages the owner relayed,
  that scientific techniques be optional instruments. That is a paraphrase of private messages; their sha256 begin
  `043fe83c44173677`, `bc91451d7fde82c6` and `6ca2e46370ea9812`, and the texts are not in this repository.
- **Human validation:** direction only. Chad Holland has not read this text line by line.
- **Human editing/curation:** none before adoption.
- **Responsibility:** Chad Holland.
- **Self-tested.** The failures, the rules and the comparison come from the same AI. An AI of the same family wrote the
  consolidation that F1 criticises (M10).

## What went wrong (failures lead)

| # | Failure | Evidence | What the method as written did not catch |
|---|---|---|---|
| F1 | **The part that bends was dropped, and nothing said so.** SWAY's founding text names six invariants and then says: "That is the whole rigid part. Everything else may bend." Amendment 3's consolidation did not carry that sentence. It has no inventory row and appears in no canonical file. The rows for Foundation, Canopy, Damper and Elevator were filed as RECORD, meaning history | `METHOD_SWAY.md` line 61; `methodology/RULE_INVENTORY.md`: 0 matches for "rigid part" or "may bend", and rows SWAY-005 to SWAY-008. The inventory's own header says the consolidation "silently dropped nothing" | Amendment 3 registered this limit: a missed prose rule would not be detected. This is one |
| F2 | **The canonical text contradicts itself about exploring.** CONTROLS.md says "the M rules always apply". Its own C-DISCOVER allows, while exploring, "anything except stating a result as true and touching sealed data". M2 (register before observing) cannot hold where peeking is allowed. WORKFLOW.md says "There are two paths", and exploring is neither | `CONTROLS.md` lines 5 and 106; `WORKFLOW.md` line 7 | Nothing says on which path a rule holds |
| F3 | **The optional part has no recorded use.** C-DISCOVER is the only MAY among 42 rules. Outside the method's own files, no file cites it | `git grep -lw C-DISCOVER` at `7201267`: CLAUDE.md and five method files | Observational. It does not show that F1 or F2 caused it |
| F4 | **A gate that could not pass.** CCC-001's stage Q needed the score to rise by at least 0.10. For Qwen2.5-7B the most it could rise was 0.0529. That was found after the run. The registration had answered its trigger table and written a pre-mortem, and neither covered it | `experiments/ccc_001/CLOSEOUT.md`, "The ceiling found afterwards"; `QUAL2_PREREG.md` line 21; `QUALIFICATION_PREREG.md` | M3 asks for a planted case that must fail. Nothing asks whether the real target can be reached. QUAL2's rule H fixed it for that study only |

## Decisions (M18)

| ID | Decision | Reason |
|---|---|---|
| D1 | **Floors.** Every rule says where it holds, in one new index column: `always`, `by material`, `exploring`, `claiming` or `upkeep`. METHOD.md opens with the floors, and its rules are grouped by them. IDs, force and rule texts stay as they are, apart from D5 and D6 | F1, F2. This is the founding structure, not a new one |
| D2 | **The base.** `always` holds the founding six and nothing else: M6, M7, M8, M10, M11, M12 | F1 |
| D3 | **By material.** M13, C-EXT and C-PRIVATE hold wherever AI-made artifacts, outside text or people's data are handled, registration or not | The failures behind them happened outside any registered claim: a misattributed text (Amendment 2), a contributor's private path and misplaced private notes (Amendment 4 F1), summaries that misquoted their sources (Amendment 4 F4) |
| D4 | **Exploring becomes a path.** WORKFLOW.md gets a third path with no steps and no registration. The base holds, C-DISCOVER says what is free, and C-EXPLORE logs moves that feed a claim | F2 |
| D5 | **Techniques.** C-DISCOVER gains one bullet: *"**Any technique.** Any technique, from any field, may be used here. None is required, and none needs approval first. A page that describes a technique is a reference, never a rule."* | F1. It covers every technique without listing any |
| D6 | **Headroom.** C-FEAS gains one bullet: *"**Headroom.** When a prediction needs a score to move by a set amount, the baseline arm is run first, and its score and the largest change still possible are committed with the registration. A target larger than that change is registered as unreachable, not as a test."* The Feasibility trigger row gains: *"; or a prediction needs a score to move by a set amount"* | F4 |
| D7 | **The gate.** The other M rules, W1–W8 and the remaining C- controls hold when `claiming`: a result is stated as true, or a build is called working. M17, M18 and W9 are `upkeep` | F2 |
| D8 | **The lint checks the floors.** Every rule has exactly one floor, the floors table and the index agree, and the founding six are `always`. It also checks the homes of Amendment 6 and 7 inventory rows; it has skipped Amendment 6's until now | F1: a check, so the base cannot be dropped silently again |
| D9 | **The old version is kept.** Byte-for-byte copies of METHOD.md, WORKFLOW.md and CONTROLS.md at `7201267` go to `methodology/record/archive/sway_1_2026-12-25/`, with md5s in the manifest, which the lint checks | the owner's direction; M12 |

**Considered, not adopted:**
- Eight named working modes, and a formula that picks the method by expected information gain (both ChatGPT's;
  paraphrased). No failure stands behind the modes. Expected information gain is already a door from Amendment 1.
- A general principle that methods adapt when justified. Amendment 3 declined the same idea (D12, C3), and its reason
  still holds: judgment before the failure modes are known is the least reliable input.
- A lighter registration for small claims. No recorded failure asks for it. It is a door.

**Not part of this amendment:** any list or description of particular techniques.

## What "better" means here

Three versions are compared by code that reads their actual texts:
- **OLD:** the three files at `7201267`. Its triggered controls are counted as holding on every floor, which gives it the
  benefit of the doubt.
- **RIVAL (M14), the one-sentence fix:** OLD, with "the M rules always apply" replaced by "the M rules apply everywhere
  except while exploring". Nothing else changes.
- **NEW:** the files this amendment builds.

**Design (C-DESIGN):** an audit of texts. The strongest claim it supports is descriptive: what each version requires,
where, and which recorded failures its text answers. It cannot show that research done under NEW is better. That is a
methodology comparison (C-METHCOMP), which is UNRUN, because nobody independent is available to build and score the
tasks.

**The replay set, 37 recorded failures.** They are every row of the failure tables in Amendment 1 (7), the Amendment 2
draft (5), Amendment 3 (7), Amendment 4 (8), Amendment 5 (4) and Amendment 6 (5) that a rule answers, plus F4 above. Each gets the floor where it happened, the rule that answers it and a phrase
that must be in that rule's text. The table is committed with the build, before the comparison runs. It was in view
while the floors were chosen, so it is in-sample (C-HOLDOUT). It can show that nothing known is lost, and no more.
Left out, because no rule answers them: Amendment 3's F6 (unused machinery), F7 (vocabulary) and F10 (cost).

**The held-out set, not opened before this registration:**

| File at `7201267` | sha256 begins |
|---|---|
| `experiments/pa_honey_001/DEVIATIONS.md` | `f8a2ed6a027aa215` |
| `experiments/pa_json_001/DEVIATIONS.md` | `6c37e16d6cd10f79` |
| `experiments/ccc_001/LONGCTX_DEVIATIONS.md` | `757e004e31f78757` |

Every deviation in them gets a floor and an answering rule, or "no rule answers it". That table is committed before the
comparison runs on it. Two of these deviations were already known from other files: the honeypot's D4 (Amendment 4, F6)
and LONGCTX's D1 (named in the CCC-001 closeout). They are marked, and reported separately.

## Predictions

| ID | Prediction | Refuted if |
|---|---|---|
| P1 | **Nothing is lost.** All 42 rules are in NEW with the same ID, force and title. 40 of the 42 texts are identical to OLD's, ignoring whitespace. C-FEAS and C-DISCOVER keep every old bullet and only gain text. The vocabulary block is identical, and 13 of the 14 trigger rows are | any rule is missing or changed in another way |
| P2 | **It matches the founding text.** While exploring, NEW holds all 6 founding invariants and at most 1 of the other 12 M rules. OLD holds 6 and 12. RIVAL holds 0 and 0 | NEW holds fewer than 6 invariants or more than 1 other M rule |
| P3 | **It answers what the old one answered, and one more.** On the replay set: NEW 37 of 37, OLD 36, RIVAL 36 | NEW misses any failure that OLD answers, or misses F4 |
| P4 | **It holds on failures it was not shaped by.** On the held-out set, NEW answers every deviation that OLD answers | one deviation is answered by OLD and not by NEW |
| P5 | **The checks pass.** `method_lint.py` reports 0 violations, `--coverage` PASS, `--selftest` PASS with the new planted floor defects detected, and `--sabotage` exits 1. CI on the pull request has no new failure | any of these fails |
| P6 | **In use, OPEN.** Over the next 10 registrations in the estate after the merge, or by 2027-03-31, whichever comes first, no failure gets through that OLD's text would have caught and NEW's does not. Scored by someone other than Claude | one such failure |

P1–P5 are scored in the build, by the AI that wrote it: self-scored (backstop 2027-01-08).

**Decision rule, fixed now:**
- P1–P5 all held: the pull request recommends NEW.
- Any of P1–P4 refuted: the pull request says so first and recommends keeping OLD.
- RIVAL matches NEW on P2, P3 and P4: the pull request recommends RIVAL, because it is simpler.
- P6 refuted after adoption: the archived files go back in force, and this amendment is marked REFUTED and kept.

## Anti-vacuity (M3) and pre-mortem (W2)

The harness has `--sabotage`, which changes NEW in memory: it removes M8, moves M7 out of the base, and makes C-EXT hold
only when claiming. P1, P2 and P3 must then be REFUTED, and it must exit 1.

1. **The floors were fitted to the failures I already knew.** P4 is there for that. If the held-out files hold few
   deviations, P4 is weak, and the results say how many there were.
2. **A failure counts as answered because a rule's ID exists, though its text was hollowed out.** Each failure names a
   phrase that must be in the rule's text, and P1 compares the texts.
3. **The parser finds nothing and every comparison passes on empty input.** The harness stops unless it finds 42 rules in
   each version.
4. **I choose the floors, so I can choose the answer.** That is not solved here. The tables are committed so that ChatGPT
   or a person can assign the floors again without seeing mine.

## Trigger table (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: 42 rules, 18 of them M rules, 37 replay failures. The held-out files were counted without being read: 13 headings and 6 distinct D-numbers. Headroom (D6 applied to itself): OLD is expected to answer 36 of 37, so the most NEW can gain is 1, and P3 asks for exactly that |
| Noise | no: nothing is sampled |
| Statistics | no: counts over fixed lists, no rate or population |
| Evidence | no: the question is not how a rule handles its evidence |
| Independence | no: nothing here is called independent. Everything is self-tested |
| External | yes, narrowly: one idea paraphrased from private messages, labelled above with its hashes. Nothing rests on it |
| Device | no: NOT VALIDATED on the S25 |
| Verdict code | yes: the lint's new check and the harness. Missing input is a failure, planted defects must be caught, and the lint's new check gets hand-written mutants (C-BUILD) |
| Exploration | yes: the review and gap search of 2026-12-25 came first. They are logged in `FORKS.md` with the build |
| Method comparison | yes, bounded: this compares texts, not outcomes. The outcome comparison stays UNRUN under C-METHCOMP |
| People's data | no |
| Design | yes: an audit; descriptive claims only |
| Held-out | yes: the replay set is in-sample, and the three files above are held out |
| Generated inputs | no |

## Limits

- One AI found the failures, wrote the rules, assigned the floors and scores P1–P5.
- "Answers a failure" means that the text requires something that would have caught it. It does not mean that anyone
  would have followed the text.
- Other repositories in the estate were not searched for failures.

## Next unrun test (M15)

ChatGPT or a person assigns the floor and the answering rule for every failure in both tables, without seeing Claude's
assignments, and the harness is run on theirs.
