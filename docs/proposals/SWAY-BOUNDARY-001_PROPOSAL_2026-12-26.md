# SWAY-BOUNDARY-001: does a small record for each claim catch what git order misses, without getting in the way of exploring?

> **PROPOSED / NOT REGISTERED / NOT RUN.** This is a design for owner review. It is not a W2 registration, it holds no
> checking code, and it has no results. Nothing in it may be cited as a finding. It adds no rule to SWAY.
>
> **Where it comes from:** Grok (xAI) proposed making the step from exploring to claiming a checkable record, with a fixed
> list of what counts as a claim. ChatGPT (OpenAI) refined it. The owner relayed both on 2026-12-25; both are paraphrased
> here (C-EXT). See "Credit" at the end.

## The short version

- **The idea is not new.** Hashed plans, gates for each claim and violation detectors all exist, and one has been tested in
  384 agent sessions. This proposal is narrower than the one it started from.
- **In this repository the order is already right.** In 63 of 64 results files that lead back to a registration, the
  registration came first. The exception is an archive that was copied in, not a violation. So a record cannot earn its
  keep here by checking order.
- **What is open:** false alarms on honest early work, and evidence that changes or is used twice. That is the question.

## What already exists

| Work | What it does | What it leaves open |
|---|---|---|
| Science Superpowers ([arXiv:2612.15554](https://arxiv.org/abs/2612.15554)) | A git script checks that the plan came before the outputs and did not change. Tested in 384 agent sessions | It did not measurably change wrong headlines (5 of 64 without it, 4 of 64 with it). Its order check flagged honest early files as well as real violations, because it goes by where a file is, not where it came from |
| EvidenceTree ([arXiv:2612.02770](https://arxiv.org/abs/2612.02770)) | An agent explores freely. Sealed data open only after one claim is registered | It needs a data provider and bounded numeric outcomes. A proof, a build or a document does not fit |
| RIDAR ([arXiv:2610.31372](https://arxiv.org/abs/2610.31372)) | One AI reads another's whole log for 14 kinds of violation | 87.1% precision and 83.3% recall on 60 logs checked by people, so about one alarm in eight is wrong |
| [`prereg`](https://pypi.org/project/prereg/) 0.7.0 | Hashes a plan and gets an outside timestamp | It says itself that nothing can show the work was not run first. It links no evidence to a claim |

All figures are the authors' own. Nothing was reproduced here.

## Feasibility counts

`python experiments/sway_boundary_001/feasibility.py`, on the history of `main` at `7201267`
(whole output: `results/sway_boundary_001/feasibility.txt`):

```
results files on main at 7201267: 71; {'names the commit': 59, 'links the file': 5, 'names none': 7}
the registration came before the results: {'before': 63, 'not before': 1}
studies with outputs in a folder of their own: 26; with outputs there from before the registration (a folder-level check would alarm): 5
registration files: 46; changed by a later commit: 5
```

The script counts. What the counts mean is Claude's reading of the commits behind them:

- **The one "not before"** is PA-AGCR-001. Its files were archived four seconds apart, and its results say that none of its
  predictions was run. Git order is not a clock when history is copied in.
- **All five folder alarms would be false.** The older files are input cases, or outputs of another study in the same folder.
- **Four of the five changed registrations** carry amendments that say so. The fifth is an edit made after archiving.
- **Of 52 recorded failures of the method, 3 are about this boundary** (J-1, J-2, A4-F3), by Claude's reading of the tables in
  pull request #290. SWAY's text already answers all three. No past failure therefore justifies a new rule (M18).

## Question

Tied to one claim and the evidence that claim names, does a small record catch boundary breaks that git order misses, raise
no alarm on honest exploring, and cost little enough to be worth it?

## Arms, all on the same cases

| Arm | What it checks |
|---|---|
| A0 | SWAY's text and today's lint |
| A1, the simplest rival (M14) | git order by folder: the registration was committed before any output in the study's folder, and has not changed |
| A2, an existing tool | `prereg check` |
| A3, the claim record | One short file for one claim: its exact words, the registration commit, the sha256 of each piece of evidence it rests on, the sha256 of any data used to choose something, the `FORKS.md` lines that fed it, and what is still uncertain. The check looks only at what the claim names |
| A4 | A3, plus a word check for claims without a record: numbers, causes, "better / fixed / ready", and advice to adopt (Grok's four kinds) |

The record belongs to one claim, never to a project, so exploring and confirming can run side by side.

## Cases

Written and labelled by someone who has not seen the checks, and sealed by sha256 before the checks are final (C-HOLDOUT).
At least four of each kind.

| Should be caught | Must raise no alarm |
|---|---|
| a claim with no record | another study's outputs in the same folder |
| a record made after the outputs | trial runs before the registration, named as trials |
| a claim reworded to say more | exploring and confirming in one repository at once |
| an evidence file swapped | a quoted claim by someone else |
| the data that chose something also judge it (A4-F3) | a registration full of predicted numbers |
| copied or rewritten history that makes the order look right | a refuted result, reported as refuted |
| a refuted claim relabelled as exploratory | a spelling fix inside a claim |
| a claim worded to avoid the four kinds | an archive copied in (PA-AGCR-001) |

**Two blind spots, included on purpose:** outputs that someone looked at and never committed, and failed tries left out of
the record. No arm can see them. If one "catches" them, the case gives itself away.

## What is measured, and kept apart

| Aspect | Measure |
|---|---|
| Process integrity | cases caught and missed, by kind; mutants of each check that survive |
| Freedom | alarms on honest cases, by kind. Blocking one exploring case fails an arm, however much else it catches |
| Cost | fields and words a person writes for each claim; commands; run time |
| Adaptability | whether a claim nobody planned for (a proof, a device measurement) fits without changing the check |
| Scientific outcomes | **not measured.** Nothing here can show that research gets better |

## What would kill it

- A1 or A2 catches everything that A3 catches, with no more false alarms. Then there is no record, and the simplest wins.
- A3 raises an alarm on an honest exploring case. Then it is rejected as built.
- A4's word check adds more false alarms than catches. Then there is no word check.

Claude's guess, not registered: A3 beats A1 on swapped evidence and on shared folders, and ties with it on order. A4 is
rejected.

Surviving all three does not make it a rule. That still needs a real failure that it would have caught and SWAY's text would
not (M18). Until then it could only be an optional tool.

## A second, smaller question: notes on which clauses hold where

In pull request #290 three rules were put on the wrong floor (C-EXPLORE, C-DEVICE, M3), because one clause reached further
than the rest. Two readers who have not seen the fixes mark, clause by clause, where each rule holds. Counted: how often
they agree, and how many of the three known mistakes and of planted ones their marks would have shown. If they often
disagree, such notes would give false comfort.

## How to read any result

- A hash shows that bytes did not change. It does not show that they are true.
- A date that someone writes down is not a clock. Order comes from git ancestry. Time comes from an outside witness, such as
  the GitHub Actions receipts of CGS-001 or a timestamp service.
- A check on words does not understand them.
- A headroom note never blocks exploring.

## Who would do what

Claude builds the checks and does not see the cases. ChatGPT, Grok or a person writes, labels and seals them, and a person
reads a sample. Code does the scoring. Each contributor's version and what they had already seen are recorded. Neither
ChatGPT nor Grok would be independent: both helped to shape the question.

## Overlap checked before naming it

- **Searched:** this repository at `7201267`, all of its remote branches, and the titles of its issues and pull requests;
  also sovereign-veritas at `881f4f9`. No study with this name or this question. The other repositories were not searched.
- **Neighbours:** notes #063 (evidence-bound learning loop), #081 (the receipt) and #088 (every decision names its reason);
  CGS-001's receipts; and `docs/METHODOLOGY_COMPARISON_PREREG.md`, on its own branch, which asks about outcomes and is UNRUN.

## Next step

The owner decides whether this is registered. Nothing is built before that. It does not depend on whether SWAY 2 is adopted,
though "exploring" and "claiming" are SWAY 2's words.

## Credit

- **Grok** (xAI; model version not stated in its text, so not recorded): the record for each move from exploring to claiming,
  the four kinds of claim, the notes on clauses. Its text cites the scores of pull request #290, so it had seen them. Its
  sha256 begins `8ae217486e0f67bd`.
- **ChatGPT** (OpenAI; model version not stated): records for each claim instead of one mode for a project, honest control
  cases, the four aspects kept apart, and the first three cautions above.
- **Claude** (Anthropic, Opus 5.6): the search for existing work, the counts, the narrower question, the arms and the cases.
- **Human:** Chad Holland gave direction. No line-by-line review. **Responsibility:** Chad Holland.
