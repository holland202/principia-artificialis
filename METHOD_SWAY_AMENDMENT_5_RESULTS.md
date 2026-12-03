# SWAY Amendment 5: results (appended 2026-12-03)

The registration is [METHOD_SWAY_AMENDMENT_5.md](METHOD_SWAY_AMENDMENT_5.md), committed alone at `8e8302c` and
pushed before anything was built. It is not edited.

## What could have gone wrong, first

1. **Self-tested throughout.** The ledgers, the lint checks, their planted defects and the scoring below were all
   written by the same AI (Claude, Opus 5.5). Human review: direction only. Nothing here is independent
   validation.
2. **The near miss is recorded in the registration.** A first trigger-row reader misread three-column tables.
   It was caught by opening the raw rows, and nothing was scored from it.
3. **A deviation that makes P2 stricter.** Amendment 4's P3 is scored in this build (below). The ledger states
   that it does not count toward P2. P2 now needs 2 of the remaining 4 overdue predictions, not 2 of 5.
4. **Not run here:** the dashboard drift check (`make_dashboard.py --check`) cannot build in this shallow clone
   (a pinned commit, `02ef6d1`, is missing). It fails the same way on `main` in this clone. CI has the full
   history and runs it.
5. **The overdue check depends on the date.** On 2026-12-11, A5-P1's backstop would have passed. A5-P1 is scored
   HELD in this build, so it will not fire. The run below shows the check on later dates.

## Predictions

| ID | Prediction | Outcome |
|---|---|---|
| P1 | build lints clean; every new planted class `DETECTED`; `--sabotage` exits 1; `--coverage` PASS | **HELD** |
| P2 | at least 2 of the overdue predictions scored, with scorers named, by 2027-01-31 | **NOT RUN** (window open) |
| P3 | at least one `OUTSIDE` challenge besides MC-011 by 2027-03-31 | **NOT RUN** (window open) |

**VERDICT 1 of 1 scored predictions as registered; 2 open.** P1 is about the instrument. It says nothing about
whether the amendment makes the method better.

**P1 in detail.** The registration named these new planted classes: an overdue prediction (`P_OVERDUE`), a
prediction with no date (`P_NODATE`), a scored prediction with no scorer (`P_NOSCORER`), an overdue challenge
(`C_OVERDUE`), a challenge with an unknown source class (`C_CLASS`), and each new ledger missing
(`NO_PREDICTIONS`, `NO_CHALLENGES`). All are `DETECTED`. Three classes were added beyond the registered list and
are also `DETECTED`: an unknown outcome (`P_UNKNOWN`), a declined challenge with no reason (`C_DECLINED`), and an
empty prediction ledger (`EMPTY_LEDGER`).

## Amendment 4's P3, scored late

Amendment 4 registered: "After the build, `method_lint.py` reports 0 violations, `--coverage` PASS and
`--selftest` exit 0", with the build pull request as its window. PR #95 merged on 2026-10-24 at `78726b8`.
Nobody scored it then. Re-run on 2026-12-03 in a worktree at `78726b8`:

```
lint rc=0
selftest rc=0
coverage rc=0
method_lint: 0 violation(s)
SELFTEST: PASS
TOTAL items 232  (registered 232)
COVERAGE: PASS
```

The checks on the pull request's head commit were `run-reference-code=success` and `documentation-check=success`.
**Outcome: HELD**, self-scored by Claude, 40 days after the window closed. It is a deterministic re-run, so the
delay changes when it was recorded, not what it shows.

## Raw output (pasted; container, Python 3.13.18; NOT VALIDATED on the S25)

`python scripts/method_lint.py --selftest` (exit 0):

```
DETECTED DUP        as DUP        (1 violation(s))
DETECTED PLACE      as PLACE      (3 violation(s))
DETECTED INDEX      as INDEX      (2 violation(s))
DETECTED TRIGGER    as TRIGGER    (2 violation(s))
DETECTED EXCERPT    as EXCERPT    (1 violation(s))
DETECTED HOME       as HOME       (1 violation(s))
DETECTED NO_SOURCE  as NO_SOURCE  (1 violation(s))
DETECTED DEPRECATED as DEPRECATED (1 violation(s))
DETECTED RECORD     as RECORD     (1 violation(s))
DETECTED MISSING    as MISSING    (1 violation(s))
DETECTED EMPTY      as MISSING    (87 violation(s))
DETECTED P_OVERDUE  as OVERDUE    (1 violation(s))
DETECTED P_NODATE   as WINDOW     (1 violation(s))
DETECTED P_NOSCORER as SCORER     (1 violation(s))
DETECTED P_UNKNOWN  as LEDGER     (1 violation(s))
DETECTED C_OVERDUE  as OVERDUE    (1 violation(s))
DETECTED C_CLASS    as CHALLENGE  (1 violation(s))
DETECTED C_DECLINED as CHALLENGE  (1 violation(s))
DETECTED NO_PREDICTIONS as MISSING    (1 violation(s))
DETECTED NO_CHALLENGES as MISSING    (1 violation(s))
DETECTED EMPTY_LEDGER as MISSING    (1 violation(s))
SELFTEST: PASS
```

`python scripts/method_lint.py --sabotage` (exit 1):

```
DUP W1 defined in WORKFLOW.md and WORKFLOW.md
method challenges by source class: AI 8, OUTSIDE 1, OWNER 2
method_lint: 1 violation(s)
```

`python scripts/method_lint.py --coverage` (exit 0), last lines:

```
TOTAL items 232  (registered 232)
inventory rows by disposition: DOOR 14, OPS 6, RECORD 41, REPO 25, RULE 183, SUPERSEDED 4, VOCAB 11
COVERAGE: PASS
```

The overdue check on the real ledgers at three dates (`check(text, raw, date)`). This run was made before A5-P1
was scored, so A5-P1 still appears:

```
2026-12-10 0 []
2026-12-11 1 ['OVERDUE A5-P1']
2027-04-01 6 ['OVERDUE SWAY-P1', 'OVERDUE SWAY-P2', 'OVERDUE SWAY-P3', 'OVERDUE A5-P1', 'OVERDUE A5-P2', 'OVERDUE A5-P3']
```

## What this shows, and does not show

- **Implementation:** PASS on the planted cases above. The lint now fails when a prediction about the method
  passes its date unscored, or a challenge passes its answer-by date unanswered.
- **Mathematical:** not applicable.
- **Empirical:** NOT RUN. Whether the ledgers get predictions scored (P2), or bring in outside challenges (P3), is
  open. The simplest rival, a dated list plus a reminder, was not run. A P2 that holds cannot tell the two apart.
- The challenge ledger's count today is **AI 8, OWNER 2, OUTSIDE 1**. That count is a description of the method
  record, not a measure of how good the method is.
- Outside material used and how it was checked: see the registration's "Sources searched" and "Outside material".
  arXiv 2608.14905's finding (agents lack a loop that checks output against findings) is the reason for the
  pointer in D6. W5 and M9 already ask for that check here, and this amendment adds nothing to them.

## Next unrun test (M15)

Score Amendment 3's P6 and P7 and Amendment 4's P1 and P2. First find the first five qualifying registrations
after each merge, across every repository in the estate, not only this one. A scorer other than Claude is
preferred. That is also what P2 counts.

**Provenance:** Claude (Anthropic, Opus 5.5) built, ran and wrote this → human validation: not performed →
human editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction
only.

## Appended 2026-12-03 (after the merge): MC-012 and P3

The outside reviewer behind MC-011 replied in the same LinkedIn thread after the build merged (`0ff325f`), with a
further challenge. It is recorded as MC-012: transcribed from screenshots, kept verbatim at
`docs/external/linkedin_method_challenge_2026-12-03_reply.txt`, sha256 `98594e2500682aff70a93b74da99954db8e9be5bb2cd862609e625cdbe0f730f`.

**P3 and MC-012.** The registration's P3 counts an `OUTSIDE` row that "is not the 2026-12-03 comment". MC-012 is a
different comment from the same day, the same person and the same thread. P3 was registered to ask whether the
ledger brings in outside challenges beyond the one that prompted it. A follow-up in the same conversation does
not answer that, so **MC-012 is not counted toward P3**. The ambiguity is resolved in the direction that makes P3
harder to hold, and P3 stays `OPEN`.

**What MC-012 asks, and the current answer, stated plainly** (the challenge itself stays `OPEN` until answered
in the ledger):
- *Who decides which findings are admissible?* The owner. M18's test decides whether a change is adopted, and an
  amendment is adopted when Chad Holland merges it. The AI that drafts an amendment does not adopt it.
- *How are disagreements adjudicated?* A challenger can contest an answer as a new row. Nobody outside the
  project adjudicates; the owner decides again.
- *Can independently justified findings change the method's standards?* Yes, through M18, but only through that
  same owner decision.

Provenance: Claude (Anthropic, Opus 5.5) transcribed and recorded → human validation: not performed → human
editing/curation: direction by Chad Holland → human responsibility: Chad Holland. Review level: direction only.
