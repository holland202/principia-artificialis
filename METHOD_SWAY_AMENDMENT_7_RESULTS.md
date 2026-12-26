# SWAY Amendment 7 — results

Registration: [METHOD_SWAY_AMENDMENT_7.md](METHOD_SWAY_AMENDMENT_7.md) at `8fa8da5`, pushed before anything was built.
Build: `60b0537` and `314631c`. Held-out table: `b7c0dfd`, committed before the comparison ran. **Self-tested and
self-scored** by Claude (Anthropic, Opus 5.6), the author of the amendment (M10). Human review: direction only.

## What could have gone wrong, first

- **Added 2026-12-26: something did go wrong, twice.** ChatGPT's two audits exposed two rules that the build had narrowed
  by mistake, C-EXPLORE and C-DEVICE. Claude's comparison could see neither. Both are fixed, and the first weakens P3 and
  P4. See the two audit sections at the end.
- **Added 2026-12-26, final review: four more things were wrong.** The documented way back to SWAY 1 deleted the record it
  promised to keep. The gate opened too late, so a guard shipped only to check records needed no failing control. The lint
  missed 42 of 168 ways to move a rule. The new headroom text let one run serve twice. All four are fixed. P6 is weaker than
  it looks, and stays as registered. See "Final review" at the end.
- **One AI did all of it.** It found the failures, wrote the rules, chose the floors, assigned every failure to a floor
  and scored the result. Nobody else has checked any of it.
- **The result depends on those assignments.** Three are contestable: J-1, J-5 and A4-F2 could be said to have happened
  while exploring. Put there, NEW no longer answers them, P3 would score 36 of 37, and **P4 would be REFUTED**. See
  "The trade" below. That check was written after the registered run and changes no verdict.
- **The replay set is in-sample.** The 37 failures were in view while the floors were chosen. The held-out set is small:
  15 deviations, 2 of them known beforehand (H-D4, L-D1).
- **NEW's margin over the one-sentence fix is narrow.** On known failures it is one: the headroom line. The other
  difference is that the founding six still hold while exploring. The registered rule would have recommended the
  one-sentence fix if it had tied on P2 as well. It did not tie.
- **An audit of texts is not a test of research.** Nothing here shows that work done under NEW is better. That
  comparison is UNRUN (C-METHCOMP), and P6 is open.

**Deviations from the registration:**
1. The archived copies are named `METHOD.md.txt`, `WORKFLOW.md.txt` and `CONTROLS.md.txt`. The repository's link checker
   failed on their root-relative links when they ended in `.md`. The bytes are unchanged, and a README in that folder
   says how to put them back.
2. Inventory rows were added for D2–D7. D1, D8 and D9 introduce no rule text, so they have none.
3. *Added 2026-12-26.* D3's set grew by C-EXPLORE and C-DEVICE. D7's gate now also opens when confirming work begins and
   when a build is put into use. D6's bullet gained one sentence. Reasons: the two audits and the final review below.

## Raw output (`results/sway_a7/`)

Linux x86_64 container, Python 3.13.18. NOT VALIDATED on the S25.

```
$ python experiments/sway_a7/compare.py      # harness as committed at 314631c, tables at b7c0dfd
P1 texts identical 40 of 42; trigger rows identical 13 of 14; problems: none
P2 OLD   while exploring: founding invariants held 6 of 6, other M rules held 12 of 12
P2 RIVAL while exploring: founding invariants held 0 of 6, other M rules held 0 of 12
P2 NEW   while exploring: founding invariants held 6 of 6, other M rules held 1 of 12
P3 OLD   answers 36 of 37; not answered: A7-F4
P3 RIVAL answers 36 of 37; not answered: A7-F4
P3 NEW   answers 37 of 37; not answered: none
P3 registered counts NEW 37, OLD 36, RIVAL 36; got NEW 37, OLD 36, RIVAL 36
P4 OLD   answers 14 of 15; not answered: H-END
P4 RIVAL answers 14 of 15; not answered: H-END
P4 NEW   answers 14 of 15; not answered: H-END
P4 held-out deviations 15, of which known before: H-D4, L-D1; answered by OLD and not by NEW: none
RIVAL matches NEW on P2, P3 and P4: no
P1 HELD
P2 HELD
P3 HELD
P4 HELD
VERDICT 4 of 4 as registered
DIGEST 98d59684b4a56690f3831fb30e1acab5017854aba166a8015461e7f9dea0208f
exit 0
```

The sabotage control, which breaks NEW in memory, refutes all four predictions and exits 1:

```
$ python experiments/sway_a7/compare.py --sabotage
SABOTAGE: M8 removed, M7 moved out of the base, C-EXT made to hold only when claiming
P1 texts identical 39 of 42; trigger rows identical 13 of 14; problems: ['M8: missing']
P2 OLD   while exploring: founding invariants held 6 of 6, other M rules held 12 of 12
P2 RIVAL while exploring: founding invariants held 0 of 6, other M rules held 0 of 12
P2 NEW   while exploring: founding invariants held 4 of 6, other M rules held 1 of 12
P3 OLD   answers 36 of 37; not answered: A7-F4
P3 RIVAL answers 36 of 37; not answered: A7-F4
P3 NEW   answers 33 of 37; not answered: A2-3, A2-5, A4-F4, A6-F3
P3 registered counts NEW 37, OLD 36, RIVAL 36; got NEW 33, OLD 36, RIVAL 36
P4 OLD   answers 14 of 15; not answered: H-END
P4 RIVAL answers 14 of 15; not answered: H-END
P4 NEW   answers 13 of 15; not answered: H-END, J-3
P4 held-out deviations 15, of which known before: H-D4, L-D1; answered by OLD and not by NEW: J-3
RIVAL matches NEW on P2, P3 and P4: no
P1 REFUTED
P2 REFUTED
P3 REFUTED
P4 REFUTED
VERDICT 0 of 4 as registered
DIGEST 626ad89b3d8a34785aa0d97930a1189450b01bf6355c42586b45652c94ce310c
exit 1
```

`mutants killed 10 of 10` (hand-written mutants of the lint's new floor check, `lint_mutants.txt`).

## Predictions

| ID | Prediction | Outcome |
|---|---|---|
| P1 | Nothing is lost: 42 rules kept, 40 texts identical, 2 only gain text | **HELD** |
| P2 | While exploring: all 6 founding invariants hold, and at most 1 other M rule | **HELD** (6 and 1; the old text 6 and 12) |
| P3 | Replay: NEW 37 of 37, OLD 36, RIVAL 36 | **HELD** |
| P4 | Held-out: NEW answers every deviation that OLD answers | **HELD** (14 of 15 each) |
| P5 | Lint clean in all four modes, new floor defects detected, no new CI failure | OPEN until CI has run on the pull request. The lint part passes here: `method_lint.txt` |
| P6 | In use: no failure gets through that the old text would have caught | OPEN, closes 2027-03-31, scorer other than Claude |

P1–P4 are self-scored. "HELD" means the texts came out as predicted. It does not mean that SWAY 2 is validated.

## What this shows, and what it does not

- **Implementation:** the new text keeps every rule of the old one. 40 of the 42 are word for word the same.
- **Descriptive:** the old text held 18 M rules over exploring. The new one holds the founding 6, plus M13 when AI-made
  material is handled. Everything else waits at the gate.
- **Empirical:** NOT RUN.

## The trade

```
$ python experiments/sway_a7/posthoc_floors.py      # post hoc
failures_replay.json with A4-F2 on the exploring floor: OLD   answers 36 of 37; not answered: A7-F4
failures_replay.json with A4-F2 on the exploring floor: RIVAL answers 36 of 37; not answered: A7-F4
failures_replay.json with A4-F2 on the exploring floor: NEW   answers 36 of 37; not answered: A4-F2
failures_heldout.json with J-1, J-5 on the exploring floor: OLD   answers 14 of 15; not answered: H-END
failures_heldout.json with J-1, J-5 on the exploring floor: RIVAL answers 13 of 15; not answered: H-END, J-1
failures_heldout.json with J-1, J-5 on the exploring floor: NEW   answers 12 of 15; not answered: H-END, J-1, J-5
The rules concerned (M2, C-SYNTH, C-DESIGN) hold in NEW at the gate: M2 yes, C-SYNTH yes, C-DESIGN yes
M7 (exploratory output is never cited as a finding) holds in NEW while exploring: yes
exit 0
```

Under the old text, an unregistered exploratory run broke M2 the moment it happened. Under the new one it is allowed. It
is stopped later, if someone offers it as evidence, because M2, C-SYNTH and C-DESIGN all hold at the gate. Until then M7
keeps it labelled `EXPLORATORY`. That is what "everything else may bend" costs. If the gate is skipped, the new text
catches less than the old one did. P6 watches for exactly that.

## Found on the way

**H-END: no rule in either version answers it.** PA-HONEY-001 kept the only copy of its logs on a paid machine and lost
them when the credit ran out. W4 asks for raw output to be committed after a run. Nothing asks for data to be copied off
while it is being collected. It is recorded as MC-019, a door for the next amendment, because this one was already
registered.

## Next unrun test (M15)

The floors assigned blind, by ChatGPT or a person, from
[experiments/sway_a7/BLIND_LIST.md](experiments/sway_a7/BLIND_LIST.md), and the harness run on that table.

## P5 scored (appended 2026-12-25)

**P5: HELD** (self-scored, Claude, Anthropic, Opus 5.6). On pull request #290 at `ba1217d`, all 3 CI checks completed
with success: `documentation-check`, and `run-reference-code` twice (push and pull request). No check failed that passes
on `main`. The raw logs of both `run-reference-code` jobs were opened. Each shows `method_lint: 0 violation(s)`,
`SELFTEST: PASS` with the new floor defects DETECTED, `COVERAGE: PASS`, and the sabotage run with `1 violation(s)`.
The self-test line for `NO_FLOORS` was read in the local run (`results/sway_a7/method_lint.txt`).

By the registered decision rule, P1–P5 held, so this pull request recommends SWAY 2. The weak points at the top of this
file stand, and P6 stays open.

## ChatGPT's audit, and a defect it exposed (appended 2026-12-26)

ChatGPT (OpenAI; model version not stated in the note) audited this result on pull request #290, in
[pa-sway/chatgpt/001](https://github.com/holland202/principia-artificialis/pull/290#issuecomment-8080564381). Its text is
kept in `docs/external/chatgpt_2026-12-26_sway-a7-audit.txt` (sha256 `ca50650124d1c617…`). It gave each of the 52 failures
a stage and one rule before opening Claude's tables. It had seen the headline result, so by its own account this is
label-blind and **not independent validation**. Claude reran its numbers, and every one reproduces.

**What went wrong.** The build gave C-EXPLORE the floor `exploring`. Two of its three points bind a claim: a promoted
claim states how many forks preceded it, and a prediction made after seeing outputs is labelled a retrodiction. The
trigger table also switches C-EXPLORE on in every registration. So the restructured text contradicted itself, which is
the kind of defect this amendment was written to remove. ChatGPT's placement of J-2 at the claiming stage is what
exposed it.

**Claude's own comparison could not see it.** Claude had put J-2 on the exploring floor, the same mistake as in the text.
P1 to P4 come out the same before and after the fix, with the same digest.

**Fixed at `f3b6579`.** C-EXPLORE now holds `by material`, wherever earlier exploratory results are used. No rule text
changed: 40 of 42 are still identical to SWAY 1. The lint now compares the floors with the trigger table. On the text as
built it reported:

```
FLOOR C-EXPLORE: the trigger table switches it on in a registration, but the index says it holds only for exploring
method_lint: 1 violation(s)
```

On the fixed text it reports 0. Two planted defects and three mutants were added for it (13 of 13 mutants killed,
`results/sway_a7/lint_mutants_2026-12-26.txt`).

**Both tables, before and after** (exploratory; it replaces no registered verdict):

```
$ python experiments/sway_a7/audit_chatgpt_001.py
=== SWAY 2 as built (314631c) ===
failures_replay.json: 37 rows; same stage 34, same rule 34, both 32
failures_replay.json | Claude's table: SWAY 1 36, SWAY 2 37 of 37; lost by SWAY 2: none
failures_replay.json | ChatGPT's stage, Claude's rule: SWAY 1 36, SWAY 2 35 of 37; lost by SWAY 2: A3-F3, A3-F8 (SWAY 1 has A3-F3, A3-F8 only by the registered benefit of the doubt)
failures_replay.json | ChatGPT's stage and rule: SWAY 1 37, SWAY 2 36 of 37; lost by SWAY 2: A3-F3 (SWAY 1 has A3-F3 only by the registered benefit of the doubt)
failures_heldout.json: 15 rows; same stage 11, same rule 10, both 9
failures_heldout.json | Claude's table: SWAY 1 14, SWAY 2 14 of 15; lost by SWAY 2: none
failures_heldout.json | ChatGPT's stage, Claude's rule: SWAY 1 14, SWAY 2 13 of 15; lost by SWAY 2: J-2
failures_heldout.json | ChatGPT's stage and rule: SWAY 1 14, SWAY 2 14 of 15; lost by SWAY 2: none
=== SWAY 2 fixed (f3b6579) ===
failures_replay.json | Claude's table: SWAY 1 36, SWAY 2 37 of 37; lost by SWAY 2: none
failures_replay.json | ChatGPT's stage, Claude's rule: SWAY 1 36, SWAY 2 35 of 37; lost by SWAY 2: A3-F3, A3-F8 (SWAY 1 has A3-F3, A3-F8 only by the registered benefit of the doubt)
failures_replay.json | ChatGPT's stage and rule: SWAY 1 37, SWAY 2 36 of 37; lost by SWAY 2: A3-F3 (SWAY 1 has A3-F3 only by the registered benefit of the doubt)
failures_heldout.json | Claude's table: SWAY 1 14, SWAY 2 14 of 15; lost by SWAY 2: none
failures_heldout.json | ChatGPT's stage, Claude's rule: SWAY 1 14, SWAY 2 14 of 15; lost by SWAY 2: none
failures_heldout.json | ChatGPT's stage and rule: SWAY 1 14, SWAY 2 14 of 15; lost by SWAY 2: none
the calls Claude had flagged as contestable, as ChatGPT made them: J-1 claim M2; J-5 claim C-SYNTH; A4-F2 claim C-DESIGN
exit 0
```

**What this means for the predictions.** P1 to P4 stand as registered, on Claude's assignments. They are weaker than they
looked:
- **P4** depended on where J-2 was put. After the fix no held-out failure is lost under any of the three views.
- **P3** would be REFUTED on ChatGPT's own table, by one row, A3-F3. SWAY 1 has that row only through the registered
  benefit of the doubt: its own text switches controls on in registrations only.
- The three calls Claude had flagged as contestable (J-1, J-5, A4-F2), ChatGPT made the same way.

**Accepted, not built:** ChatGPT recommends recording two stages for each failure, where it started and where its remedy
applies, and saying which one is tested. The registered harness recorded only the first. That is a door for the next
comparison. The fix was made after the results were seen, so nothing here is fresh confirmation (M11).

## ChatGPT's second audit, and a sweep of every rule (appended 2026-12-26)

[pa-sway/chatgpt/002](https://github.com/holland202/principia-artificialis/pull/290#issuecomment-8081732940), kept in
`docs/external/chatgpt_2026-12-26_sway-a7-audit-2.txt` (sha256 `ea0a05d22147bf1d…`), reproduced the first fix and found a
second mismatch. C-DEVICE says that file identity is checked "after every transfer between machines", and its trigger
row includes files that move between machines. The build had it hold only when claiming. A transfer can happen while
exploring or in a record edit, where nothing would then have required the check. Claude confirmed it from the text.

**Two of a kind meant the method of finding them was wrong,** so the next step was not a third single fix. Claude read
all 14 trigger conditions and all 42 rule texts against their floors:

| Rule | Mismatch | Where it comes from | Done |
|---|---|---|---|
| C-EXPLORE | two of its three points bind a claim | the restructure | fixed at `f3b6579` |
| C-DEVICE | the transfer check applies outside a claim | the restructure | fixed at `2441cd1`: it now holds `by material` |
| W5 | its review paragraph covers any pull request, claims or not | SWAY 1, unchanged | recorded as MC-022, a door |
| W7 | its commit lines apply to any commit. The failure behind them (Amendment 4, F8) was on two dashboards and an issue form | SWAY 1, unchanged | recorded as MC-022, a door |

W5 and W7 are not widened here. SWAY 1 also keeps them off the record-edit path ("W9 only"), so SWAY 2 neither narrows nor
widens them, and widening a rule needs its own reason (M18). No other mismatch was found. One reader did the sweep, the
same one who made the mistakes (M10).

**The guard.** The lint now pins the set of rules that follow the material, so narrowing or widening one is a visible
decision. On the text before the fix it reported:

```
FLOOR by material: the index has C-EXPLORE, C-EXT, C-PRIVATE, M13; the recorded set is C-DEVICE, C-EXPLORE, C-EXT, C-PRIVATE, M13
method_lint: 1 violation(s)
```

After it, 0 violations, and 16 of 16 mutants are killed (`results/sway_a7/lint_mutants_2026-12-26b.txt`). It cannot read
prose, so it would not have found either mismatch by itself.

**Scored again on the text at `2441cd1`** (`results/sway_a7/audit_chatgpt_001_at_2441cd1.txt`): no held-out failure is lost
under any view. One past failure still is on ChatGPT's stages, A3-F3, which SWAY 1 has only by the registered benefit of
the doubt. A3-F8 is no longer lost. No registered verdict changes.

## Final review before a decision (appended 2026-12-26)

The owner asked for one bounded review before he decides. Claude did it, and Claude wrote SWAY 2, so all of it is
self-tested (M10). Its inputs from outside:
- [pa-sway/chatgpt/003](https://github.com/holland202/principia-artificialis/pull/290#issuecomment-8082822911), kept in
  `docs/external/chatgpt_2026-12-26_sway-a7-audit-3.txt` (sha256 `46e9758094f65b72…`);
- a source-only review of `5ca144f` by ChatGPT, and a proposal by Grok. The owner relayed both as messages, so they are
  paraphrased here and not reproduced (C-EXT). Their sha256 begin `191d9de447e81fe8` and `8ae217486e0f67bd`.

### What it found wrong

| # | Finding | Found by | Now |
|---|---|---|---|
| R1 | The documented way back to SWAY 1 restored the rules and deleted the record: the registration, the results and the archive | the rehearsal | one command, `restore.py` (`f3ca6f9`), tested in ten cases |
| R2 | The gate opened too late: when "a result is stated as true, or a build is called working". A guard shipped only to check records needed no failing control, and confirming work could be read as starting at the write-up | ChatGPT: note 003 for the guard, the source-only review for the timing | the gate also opens when confirming work begins and when a build is put into use (`4d53505`) |
| R3 | The lint missed 42 of 168 consistent moves of a rule to another floor. 17 gate rules, M2 and M3 among them, could have left the gate unseen | `reassign_mutants.py`, asked for by the owner | 0 of 168 missed |
| R4 | The new headroom text let the run that sizes a target double as the baseline that confirms it | ChatGPT's source-only review | one sentence in C-FEAS |
| R5 | P6 can hold because nobody looks, and could close about three days after a merge | `p6_review.py` | P6 is unchanged. A [separate plan](METHOD_SWAY_AMENDMENT_7_EVALUATION.md) is registered |
| R6 | Two of this review's own checks were broken at first. A planted defect in the lint's self-test stopped matching when the gate was reworded, and the mutant runner would then have counted every mutant as killed. The first restore test deleted its own working directory, and three refusals passed for the wrong reason | their own output | both fixed before anything relied on them (`4d53505`, `2e422c0`) |

### 1. The scores, as registered and as they stand

| Who chose the stage and the rule | Failures | SWAY 1 | SWAY 2 as registered (`314631c`) | SWAY 2 now (`4d53505`) | Lost by SWAY 2 now |
|---|---|---|---|---|---|
| Claude (the registered comparison) | 37 past | 36 | 37 | 37 | none |
| Claude (the registered comparison) | 15 held out | 14 | 14 | 14 | none |
| ChatGPT's stage, Claude's rule | 37 past | 36 | 35 | 36 | A3-F3 |
| ChatGPT's stage and rule | 37 past | 37 | 36 | 36 | A3-F3 |
| ChatGPT's stage, Claude's rule | 15 held out | 14 | 13 | 14 | none |
| ChatGPT's stage and rule | 15 held out | 14 | 14 | 14 | none |

Raw output: `results/sway_a7/run.txt` (registered) and `results/sway_a7/audit_chatgpt_001_final.txt`. No registered verdict
changes. On the current text `compare.py` gives the registered outcome with the same digest, so Claude's own table could
not see any of the defects above. Neither table puts SWAY 2 ahead by more than one, and ChatGPT's never puts it ahead.

### 2. The way back

`sh experiments/sway_a7/restore_tests.sh`, in throwaway clones; `main` was not touched. Each line cut to its outcome (whole
in `results/sway_a7/restore_tests.txt`):

```
A before any merge, rehearsal: exit 0 (ok) | RESTORABLE
B after a merge, rehearsal: exit 0 (ok) | RESTORABLE
C after a merge, --apply: exit 0 (ok) | RESTORED
D sabotage: the plain revert: exit 1 (ok) | NOT RESTORED
E later edits elsewhere: exit 0 (ok) | RESTORED
F a later amendment: must refuse: exit 2 (ok) | COULD NOT RUN
G an overlapping edit: must refuse: exit 2 (ok) | COULD NOT RUN
H uncommitted changes: must refuse: exit 2 (ok) | COULD NOT RUN
I main moved before the merge: exit 0 (ok) | RESTORED
J squashed instead of merged: exit 0 (ok) | RESTORED
ALL AS NAMED
```

On a restored copy, SWAY 1's lint passes in all four modes with the record still there. The dashboard, file-graph and
document checks pass, and `compare.py` gives its recorded digest. `lint_mutants.py` and `reassign_mutants.py` stop running
there, because they test SWAY 2's lint. NOT RUN: a real rollback, and anything on the S25.

### 3. P6, judged and left alone

- **Rejection and rollback are precise enough:** one failure that SWAY 1's text would have caught and SWAY 2's does not, and
  the archived files go back.
- **Acceptance is not.** P6 counts registrations. Since 2026-12-01, ten in a row took a median of 78.3 hours, so its window
  could close before most of those studies have results. Nobody is asked to look. Ten clean cases rule out only a slip rate
  above 0.26 at 95% (`results/sway_a7/p6_review.txt`).

P6 stays open as registered. The [evaluation plan](METHOD_SWAY_AMENDMENT_7_EVALUATION.md) was registered beside it at
`cdf42f6`, before any use: 30 finished studies, a scorer who first has to find planted slips, one slip to reject, and
`NOT EVALUATED` instead of a pass when too little was scored.

### 4. What the lint can see

It now holds the recorded floor of every rule, so any of the 168 consistent moves is reported. It also reports it if the
sentence "None is required, and none needs approval first" disappears from CONTROLS.md. Its own mutants: 17 of 17 killed
(`results/sway_a7/lint_mutants_final.txt`). It cannot read prose. A rule whose words reach beyond its floor is still found
only by reading: M3 was (now covered by the wider gate), and W5 and W7 still are (MC-022, inherited).

### 5. Three questions that SWAY had not kept apart

What may be **tried**: anything. What may be **claimed**: what passes the gate. What may be **done** (run, spent, sent,
deployed, deleted): what the owner and each system's own authorization allow, on every floor. METHOD.md now says so.

| Raised by ChatGPT | SWAY 1 | SWAY 2 as built | Kind | Now |
|---|---|---|---|---|
| M3: a guard shipped only for upkeep | held | did not hold | **introduced** by the restructure | holds: the gate opens when a build is put into use |
| M2: when does claiming begin? | M2 held always | unclear; could mean the write-up | **introduced** | before the confirming work starts |
| C-FEAS: the sizing run reused as evidence | no headroom text | the reuse was not excluded | **introduced** by D6 | excluded |
| C-BUILD: an experimental gate that acts on something real | only in a registration | only at the gate | inherited | holds once the gate is put into use; what it may do is an authorization question |
| C-HOLDOUT: confirming data touched before it is sealed | M11 blocks its use as confirmation | the same | already blocked | unchanged: fresh data are needed |
| C-STAT: choosing the statistics afterwards | M2 and M11 block it | the same | already blocked | unchanged; the clearer start of the gate helps |

The wider gate reaches no further than SWAY 1, where the M rules always applied. It reaches further than the remedy ChatGPT
suggested, a shipping duty for M3 alone. It was chosen because it needs no new rule and no exception.

One thing SWAY 1 asked and SWAY 2 does not: a line of exploring that never becomes a claim no longer has to end with a named
next test (M15). That follows from D7 and is deliberate.

### 6. Who has reviewed this, and what they had seen

| Reviewer | What it did | What it had already seen | Independent? |
|---|---|---|---|
| Claude (Anthropic, Opus 5.6) | wrote SWAY 2, its tables, the fixes and this review | everything | no: the author |
| ChatGPT (OpenAI; version not stated), note 001 | gave 52 failures a stage and a rule before opening Claude's tables | the headline result; it had also suggested parts of the design earlier | no: label-blind only |
| ChatGPT, notes 002 and 003, and the source-only review | read the texts and reran parts; found C-DEVICE and M3 | the results, the tables and the earlier notes | no, and not blind |
| Grok (xAI; version not stated) | proposed the boundary experiment; reports no test of its own | its text cites this pull request's scores and fixes; what it opened is not stated | no, and not blind |
| Chad Holland | direction; the decision is his | headlines and summaries | direction only |
| GitHub Actions | reran the lint, its self-test, coverage and sabotage on clean machines | - | a re-run, not a review |

Nobody independent has reviewed SWAY 2.

### 7. A3-F3 stays open

On ChatGPT's stages, SWAY 1 answers A3-F3 (an e-value was required of deterministic claims and silently skipped) and SWAY 2
does not. SWAY 1 has it only through the benefit of the doubt registered for it. That explains the difference; it does not
remove it. It is an **unresolved weakness of SWAY 2** until someone other than Claude settles the stage, or live use does.

### Grok's proposals

| Proposal (paraphrased) | Answer |
|---|---|
| A content-addressed record whenever something moves from exploring to claiming | to be tested before it is adopted: SWAY-BOUNDARY-001, proposed in draft pull request #291 (MC-025) |
| A permanent rule for what counts as a claim | the same. No failure stands behind a new rule yet (M18) |
| Notes, readable by machine, on which clauses hold where | the same |
| Process failures scored apart from outcomes | in the evaluation plan, as separate counts |
| A second scorer forced on every amendment | the evaluation plan needs a scorer other than Claude. It cannot be forced: nobody independent is available |
| One command that restores SWAY 1 | built and tested (MC-026) |
| A headroom line on every exploring branch, as a flag | not adopted. The one failure behind it happened at a gate, which C-FEAS now covers. Headroom never blocks exploring |
| An ID for "any technique is allowed, none is required" | its aim, that the sentence cannot vanish again, is met by the lint check. No new ID |
| Provenance (M13) at all times | already so: M13 holds wherever AI-made material is handled, exploring included |

### The three decisions, and the evidence for each

Scores are SWAY 2 against SWAY 1, on the 37 past failures.

| Decision | For it | Against it |
|---|---|---|
| **Keep SWAY 1** | Nothing is lost, A3-F3 included. It needs no trial | It contradicts itself on exploring (F2), lacks the founding sentence on what may bend (F1), and has no headroom check (F4) |
| **Adopt SWAY 2 provisionally** | It is about level: 36 to 36 and 36 to 37 on ChatGPT's stages, 37 to 36 on Claude's. Exploring is free in the text. The way back is tested. The trial, its rejection and its limits are registered | One author wrote, scored and reviewed it. A3-F3 is open. If the gate is skipped, it catches less than SWAY 1. The trial needs a scorer who is not Claude |
| **Adopt SWAY 2 fully** | Nothing beyond the row above | No comparison of research outcomes exists (C-METHCOMP, UNRUN), there is no independent review, and P6 and E1 are open |

By the registered decision rule, P1 to P5 held and the pull request recommends SWAY 2. The evidence supports no more than the
**provisional** form. The decision is Chad Holland's, and nothing is merged before it.

## The decision (appended 2026-12-26)

**SWAY 2 is adopted provisionally, until 2027-03-31.** Chad Holland decided it after the final review above. It is a trial,
not a permanent adoption. The trial starts at the merge commit of pull request #290.

His conditions:
- SWAY 1, the whole record, the registered criteria and the way back stay as they are.
- A3-F3 stays open.
- Too little evidence is never read as a pass.
- Neither AI certifies its own work. ChatGPT may score if it first qualifies under the
  [evaluation plan](METHOD_SWAY_AMENDMENT_7_EVALUATION.md). It has seen these results, so it is not blind, and its record says so.
- No paid services, no work on devices and no further automated jobs without his approval.

The question of the trial is whether SWAY 2 deserves to replace SWAY 1. It is not to show that SWAY 2 is better.

ChatGPT (OpenAI; version not stated) read the pull request, the review and the plan, recommended the same choice, and drafted
the wording that the owner sent. It reported no test of its own for that recommendation. Human review level: direction only.

**The merge.** Chad Holland merged pull request #290 himself at 2026-12-26T04:24:51Z, as merge commit `9d2dcbf`, with `main` at
`7201267` and the branch at `1deb99d`. The trial runs from there. Two of GitHub's three checks on `1deb99d` were still running at
that moment. All three finished with success. The checks that Claude had meant to finish first were run again on the merged
`main` (`dc01e7b`): the lint in its four modes, the comparison with its recorded digest, the 168 moves, and the way back, which
reports `RESTORABLE` with 38 of 38 record files and 5 of 5 ledgers kept. The registration and the evaluation plan are identical
to their registered commits. The log of the trial is [experiments/sway_a7/TRIAL_LOG.md](experiments/sway_a7/TRIAL_LOG.md).
