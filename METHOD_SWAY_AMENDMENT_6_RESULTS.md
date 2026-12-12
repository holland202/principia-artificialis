# SWAY Amendment 6 — results

Registration: [METHOD_SWAY_AMENDMENT_6.md](METHOD_SWAY_AMENDMENT_6.md) at `47c321d`. Built in the next commit
on the same branch. **Self-tested and self-scored** by Claude (Anthropic, Opus 5.5), the author of the amendment
(M10). Human review: direction only.

## What could have gone wrong

- The failures F1–F4 were found by the same AI that wrote the rules meant to catch them. A rule written to
  fit four known cases can look stronger than it is.
- F4 judges five review comments whose author is not named. They may come from a model or workflow whose
  limits (no file access) were set by the tool, not chosen. D4 asks such reviews to say so; it does not blame them.
- The coverage check first exited 2 (`COULD NOT RUN`) because the working clone was shallow and lacked the
  pinned source commit `4c7518a`. History was deepened and the check re-run; it is not a method failure.
- Nothing here measures whether the new rules improve outcomes. That is P2 and P3.

## P1 (build)

Environment: Linux x86_64 container, Python 3.13.18, at the build commit on branch `claude/sway-amendment-6`.

```
$ python scripts/method_lint.py
method challenges by source class: AI 12, OUTSIDE 2, OWNER 2
method_lint: 0 violation(s)
$ python scripts/method_lint.py --coverage
TOTAL items 232  (registered 232)
inventory rows by disposition: DOOR 14, OPS 6, RECORD 41, REPO 25, RULE 183, SUPERSEDED 4, VOCAB 11
COVERAGE: PASS
$ python scripts/method_lint.py --selftest      # exit 0
SELFTEST: PASS
$ python scripts/method_lint.py --sabotage      # exit 1, as designed
```

The four bullets are in place: C-BUILD "Mutation check", C-HOLDOUT "Blind cases for accuracy", C-EXT "Live
sources", W5 (the review paragraph). Inventory rows A6-D1 to A6-D4 point to them.

**P1: HELD** (self-scored, Claude).

## P2, P3

OPEN, closing 2027-03-31 (`methodology/METHOD_PREDICTIONS.md`).

## Not changed

- F5's four overdue predictions (A3-P6, A3-P7, A4-P1, A4-P2) were not scored here. Scoring them is the next step
  for A5-P2 (closes 2027-01-31), and the scorer should not be Claude.
