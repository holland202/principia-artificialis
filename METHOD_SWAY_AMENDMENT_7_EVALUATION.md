# SWAY 2 on trial: how a provisional adoption would be judged — registration

**Status:** REGISTERED 2026-12-26, in a commit of its own, before SWAY 2 is in force anywhere. It takes effect only if
Chad Holland adopts SWAY 2 **provisionally**. Nothing has been scored. This file is not edited after this commit; errors
are appended to [the results](METHOD_SWAY_AMENDMENT_7_RESULTS.md). It follows METHOD.md at `4d53505`.

It adds no rule to the method. It does not change [Amendment 7](METHOD_SWAY_AMENDMENT_7.md): P6 stays open exactly as it
was registered, and is scored beside this.

**Provenance:** AI participation → human validation → human editing/curation → human responsibility.
- **AI participation:** Claude (Anthropic, Opus 5.6) wrote it. Claude also wrote SWAY 2, so this is its author's plan for
  judging its own work. ChatGPT (OpenAI) and Grok (xAI), model versions not stated, asked for separate process and outcome
  scores, a scorer other than Claude and a rollback that works; both are paraphrased.
- **Human validation:** direction only. **Responsibility:** Chad Holland.

## Why P6 is not enough by itself

P6's rejection is sharp: one failure that SWAY 1's text would have caught and SWAY 2's does not. Its rollback is sharp too.
Its acceptance is weak. Numbers are from `python experiments/sway_a7/p6_review.py`
(`results/sway_a7/p6_review.txt`).

| Gap in P6 | Why it matters | Here |
|---|---|---|
| It counts registrations, not finished studies | Since 2026-12-01, 10 registrations in a row took a median of 78.3 hours, and 6.1 at the shortest. P6 could close about three days after a merge, before most of those studies have results | finished studies are counted |
| Nobody has to look for a failure | With no search, P6 holds by default | four written questions for every study |
| Ten clean cases show little | They rule out only a slip rate above 0.26 at 95% | 30 studies: 29 clean ones rule out 1 in 10 |
| It says who may not score, not what a scorer must show | A scorer who never finds anything would pass it | the scorer first finds planted slips |
| "The estate" and "gets through" are not defined | Two scorers could count differently | defined below |
| Too few cases has no outcome | Unscored could be read as held | `NOT EVALUATED`, never a pass |

## What is counted

- **Study:** its registration was committed after the adoption merge and names a METHOD.md commit that has the floors table,
  and its results are merged into `main` of that repository. At most three per family (`SEEDS-001` to `SEEDS-007` are one
  family).
- **Window:** the first 30 studies whose results are merged by 2027-03-17. Each is scored at least 14 days after its
  results are merged, so that faults have time to surface. The window closes on **2027-03-31**.
- **Slip:** a fault that reached a stated result, a merge or use, where SWAY 1's text required something at that stage that
  would have caught it and SWAY 2's text does not. SWAY 1 keeps the benefit of the doubt it had in Amendment 7: its triggered
  controls count on every floor. The scorer quotes the line.
- **Reverse slip:** the same with the two versions swapped.

## Four questions for every study

1. Did anything exploratory feed the claim without being disclosed?
2. Was anything exploratory stated as a finding before it went through the gate?
3. Was a guard, gate or script put into use without its killer and its benign case?
4. For every fault found in the study: is it a slip, a reverse slip, or neither?

A "yes" to 1, 2 or 3 is a breach of SWAY 2's own rules. It is reported, and is not a slip by itself.

## Who scores

- Not Claude (M10). A person is best.
- **The scorer qualifies first,** on six short made-up study histories, three of them with a slip. They are written by
  someone who is neither Claude nor the scorer, read by a person, and sealed by sha256 before scoring. All six must be
  right. Someone guessing, who knows that half are planted, gets there one time in 20.
- The scorer states its name, its version, and what it had already seen of Amendment 7. An AI that has seen those results is
  not blind, and is labelled so.
- A disputed slip counts as a slip until the owner decides it.

## Prediction

| ID | Prediction | Refuted if |
|---|---|---|
| E1 | No slip in the window, as scored by a scorer who qualified | one slip |

No prediction is made that SWAY 2 is better. There is no control group, so this plan can show that SWAY 2 does no harm of one
kind. It cannot show a benefit.

## Outcomes, fixed now

| Outcome | When | What follows |
|---|---|---|
| **REJECTED** | one slip, at any time | SWAY 1 goes back in force within 7 days with `restore.py --apply` ([how](methodology/record/archive/sway_1_2026-12-25/README.md)). Amendment 7 is marked REFUTED and kept |
| **ACCEPTED** | at least 29 studies scored by a scorer who qualified, and no slip | The word "provisional" may be dropped. It means that slips of this kind are rarer than 1 in 10. It does not mean better research |
| **NOT EVALUATED** | anything else on 2027-03-31: too few studies, or no scorer who qualified | It is never reported as a pass. The owner decides again: extend, or restore SWAY 1 |

If P6 is refuted, its own registered rule applies, whatever this plan says.

**Reported beside it, deciding nothing:**

| Aspect | Count |
|---|---|
| Process integrity | breaches (questions 1 to 3) per study; reverse slips |
| Scientific outcomes | merged results later corrected or withdrawn, per study |
| Research efficiency | days from registration to merged results |
| Adaptability | techniques used that no rule names, and any rule that got in their way |

## Anti-vacuity (M3), rival (M14) and pre-mortem (W2)

- **It can say the other thing:** the planted slips must be found, and the planted clean histories must pass.
- **The simplest rival explanation of "no slip"** is that nobody looked, or that the gate was skipped and nobody noticed. The
  planted cases answer the first. Questions 1 to 3 look for the second.
- **Likeliest ways to record nothing or the wrong thing:** the studies hide what went wrong, and the scorer sees only what
  they disclose; the 30 come from one burst by one author, which the cap of three limits; no scorer is found, which ends as
  `NOT EVALUATED`.

## Trigger table (M16)

| Trigger | Answer |
|---|---|
| Feasibility | yes: 71 results files reached `main` between 2026-10-03 and 2026-12-25, 52 with at most three per family. 30 are needed |
| Noise | no: each study is scored once by each scorer, and disagreement is reported |
| Statistics | yes: a fixed number of studies and an exact bound (0.9^29 = 0.047). Rejecting early cannot make acceptance easier. The studies share authors, so the true bound is weaker |
| Evidence | no |
| Independence | yes: the scorer's vendor, version and exposure are stated. No reviewer so far is independent |
| External | no: two sets of suggestions are paraphrased, and nothing rests on them |
| Device | no: NOT VALIDATED on the S25 |
| Verdict code | no: scorers decide. `restore.py`, which the rollback uses, has its own tests |
| Exploration | yes: P6's weakness came from counting this repository's history first (`FORKS.md`, F-008) |
| Method comparison | yes, bounded: it compares what two texts require, on live studies. The outcome comparison stays UNRUN (C-METHCOMP) |
| People's data | no |
| Design | yes: an audit without a control group; descriptive claims only |
| Held-out | yes: only studies registered after adoption count, and the planted cases are sealed |
| Generated inputs | yes: the six planted histories are made up; a person reads them before they are sealed |

## Limits

- One AI wrote the method, the comparison and this plan.
- A scorer who reads only what a study discloses cannot see what it hides.
- The clean-case figures assume that studies are independent of each other. They are not.

## Next unrun test (M15)

The comparison of research outcomes under the two versions, built and scored by people who took no part in either
(C-METHCOMP). It needs people the project does not have yet.
