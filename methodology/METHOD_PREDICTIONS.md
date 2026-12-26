# Predictions about the method (Amendment 5, D2)

Every prediction that SWAY or one of its amendments makes about the method itself has one row here. M18 says
these are scored when their window closes. Before this ledger, nothing checked that rule, and three amendments'
predictions lapsed unscored (Amendment 5, F1 and F2).

**How it is checked:** `python scripts/method_lint.py` reads the table below.
- **Closes by** is a date (`YYYY-MM-DD`), optionally followed by a note. An event window ("the next 5
  registrations") also carries a date backstop. When none was registered, the date is a review date set here
  and marked as one.
- **Outcome** is a prediction-outcome value (METHOD.md §4), `OPEN`, `DOOR` (never closes), or
  `OVERDUE since YYYY-MM-DD`.
- A row past its date that is still `OPEN` is a violation (`OVERDUE`). It clears when the prediction is scored,
  or when it is marked `OVERDUE since …` and its last column names the next step.
- A scored row names its scorer (`SCORER`). A scorer from the AI family that wrote the method work is labelled
  self-scored (M10).

This file is a record. Scoring is appended to the amendment's results; the row is then updated to point there.
Earlier values of a row are kept in the history (M12).

<!-- ledger:predictions -->
| ID | Source | Prediction (short) | Closes by | Outcome | Scorer | Where scored / next step |
|---|---|---|---|---|---|---|
| SWAY-P1 | METHOD_SWAY.md | At least 3 of the next 10 promoted claims originate in the canopy | 2027-03-31 (review date set by Amendment 5; none registered) | OPEN | - | C-DISCOVER: use of the loop not re-measured since 2026-10-03 |
| SWAY-P2 | METHOD_SWAY.md | Median fork count per promoted claim exceeds 5 | 2027-03-31 (review date set by Amendment 5; none registered) | OPEN | - | count from FORKS.md once claims are promoted |
| SWAY-P3 | METHOD_SWAY.md | The elevator's refutation rate is higher than the earlier method's | 2027-03-31 (review date set by Amendment 5; none registered) | OPEN | - | needs the earlier method's rate; see C-METHCOMP |
| SWAY-P4 | METHOD_SWAY.md | Canopy-origin claims survive replication at the same rate as up-front ones | - | DOOR | - | registered as left unrun |
| A1-P5 | METHOD_SWAY_AMENDMENT_1.md | At most 1 failure in the five checklist classes over the next 5 registrations | 2026-10-02 (the fifth registration, note065) | REFUTED | Claude (Anthropic, Sonnet 5.5); self-scored | METHOD_SWAY_AMENDMENT_3_RESULTS.md, "P5 scored" |
| A3-P6 | METHOD_SWAY_AMENDMENT_3.md | Over the next 5 registrations, 0 independence claims without provenance, and 0 evidence rules tested without stale, derived or replayed cases and without a reason | 2026-10-29 (upper bound; Amendment 5 F1) | OVERDUE since 2026-10-29 | - | find the first five qualifying registrations after the 2026-10-03 merge across the estate, then score; a scorer other than Claude if one is available |
| A3-P7 | METHOD_SWAY_AMENDMENT_3.md | Over the next 5 registrations, no defect is found that only removed or merged text would have caught | 2026-10-29 (upper bound; Amendment 5 F1) | OVERDUE since 2026-10-29 | - | same five registrations as A3-P6 |
| A3-P8a | METHOD_SWAY_AMENDMENT_3.md | The extractor reproduces the registered counts, one inventory row per item | 2026-10-03 | HELD | Claude (Anthropic, Opus 5.5); self-scored | METHOD_SWAY_AMENDMENT_3_RESULTS.md, Predictions |
| A3-P8b | METHOD_SWAY_AMENDMENT_3.md | method_lint.py exits 0 on the migrated tree | 2026-10-03 | HELD | Claude (Anthropic, Opus 5.5); self-scored | METHOD_SWAY_AMENDMENT_3_RESULTS.md, Predictions |
| A3-P8c | METHOD_SWAY_AMENDMENT_3.md | --selftest detects every planted class; --sabotage exits 1 | 2026-10-03 | HELD | Claude (Anthropic, Opus 5.5); self-scored | METHOD_SWAY_AMENDMENT_3_RESULTS.md, Predictions |
| A3-P8d | METHOD_SWAY_AMENDMENT_3.md | Governance suite 33 passed; make synthetic exits 0; index changes only its date; CI green | 2026-10-03 | HELD | Claude (Anthropic, Opus 5.5); self-scored | METHOD_SWAY_AMENDMENT_3_RESULTS.md, Predictions |
| A4-P1 | METHOD_SWAY_AMENDMENT_4.md | Each of the next 5 registrations answers every new trigger row; none left blank | 2026-10-30 (upper bound; registered backstop 2026-12-31; Amendment 5 F2) | OVERDUE since 2026-10-30 | - | find the first five qualifying registrations after the 2026-10-24 merge across the estate, then read their trigger tables (three- and four-column forms both occur) |
| A4-P2 | METHOD_SWAY_AMENDMENT_4.md | At least 1 of those 5 answers a new trigger yes and records a design change because of it | 2026-10-30 (upper bound; registered backstop 2026-12-31; Amendment 5 F2) | OVERDUE since 2026-10-30 | - | same five registrations as A4-P1 |
| A4-P3 | METHOD_SWAY_AMENDMENT_4.md | After the build, method_lint.py 0 violations, --coverage PASS, --selftest exit 0 | 2026-10-24 (the build PR, #95) | HELD | Claude (Anthropic, Opus 5.5); self-scored, late (2026-12-03), by re-running at the merge commit 78726b8 | METHOD_SWAY_AMENDMENT_5_RESULTS.md |
| A5-P1 | METHOD_SWAY_AMENDMENT_5.md | The build lints clean, every new planted class is detected, sabotage exits 1, coverage PASS | 2026-12-10 (the build PR; backstop) | HELD | Claude (Anthropic, Opus 5.5); self-scored | METHOD_SWAY_AMENDMENT_5_RESULTS.md |
| A5-P2 | METHOD_SWAY_AMENDMENT_5.md | At least 2 of A3-P6, A3-P7, A4-P1, A4-P2 get a scored outcome with a named scorer (A4-P3, scored in the build, does not count) | 2027-01-31 | OPEN | - | - |
| A5-P3 | METHOD_SWAY_AMENDMENT_5.md | At least one challenge row with source class OUTSIDE besides MC-011 | 2027-03-31 | OPEN | - | - |
| A6-P1 | METHOD_SWAY_AMENDMENT_6.md | The build lints clean, coverage and selftest exit 0, and the four new bullets are in place | 2026-12-19 (the build PR; backstop) | HELD | Claude (Anthropic, Opus 5.5); self-scored | METHOD_SWAY_AMENDMENT_6_RESULTS.md, P1 |
| A6-P2 | METHOD_SWAY_AMENDMENT_6.md | In the first 3 instruments or gates built or promoted after adoption, the mutation check finds a surviving mutant the planted cases missed, in at least 1 | 2027-03-31 (backstop) | OPEN | - | - |
| A6-P3 | METHOD_SWAY_AMENDMENT_6.md | At least one accuracy or false-positive/negative claim in the estate is judged on blind cases sealed before the run | 2027-03-31 | OPEN | - | scorer other than Claude |
| A7-P1 | METHOD_SWAY_AMENDMENT_7.md | All 42 rules are kept with the same ID, force and title; 40 texts identical, 2 only gain text | 2027-01-08 (the build PR; backstop) | HELD | Claude (Anthropic, Opus 5.6); self-scored | METHOD_SWAY_AMENDMENT_7_RESULTS.md |
| A7-P2 | METHOD_SWAY_AMENDMENT_7.md | While exploring, the new text holds all 6 founding invariants and at most 1 other M rule | 2027-01-08 (the build PR; backstop) | HELD | Claude (Anthropic, Opus 5.6); self-scored | METHOD_SWAY_AMENDMENT_7_RESULTS.md |
| A7-P3 | METHOD_SWAY_AMENDMENT_7.md | On 37 recorded failures the new text answers 37, the old one 36, the one-sentence fix 36 | 2027-01-08 (the build PR; backstop) | HELD | Claude (Anthropic, Opus 5.6); self-scored | METHOD_SWAY_AMENDMENT_7_RESULTS.md; weakened by ChatGPT's audit of 2026-12-26, same file |
| A7-P4 | METHOD_SWAY_AMENDMENT_7.md | On failures not used in the design, the new text answers every one that the old text answers | 2027-01-08 (the build PR; backstop) | HELD | Claude (Anthropic, Opus 5.6); self-scored | METHOD_SWAY_AMENDMENT_7_RESULTS.md; weakened by ChatGPT's audit of 2026-12-26, same file |
| A7-P5 | METHOD_SWAY_AMENDMENT_7.md | Lint 0 violations, coverage and selftest pass with the new floor defects detected, sabotage exits 1, no new CI failure | 2027-01-08 (the build PR; backstop) | HELD | Claude (Anthropic, Opus 5.6); self-scored | METHOD_SWAY_AMENDMENT_7_RESULTS.md, "P5 scored" |
| A7-P6 | METHOD_SWAY_AMENDMENT_7.md | Over the next 10 registrations, no failure gets through that the archived text would have caught and this one does not | 2027-03-31 (backstop) | OPEN | - | scorer other than Claude; if refuted, the archived files go back in force |
| A7-E1 | METHOD_SWAY_AMENDMENT_7_EVALUATION.md | On trial: no slip in the first 30 finished studies, scored by someone who first found planted slips | 2027-03-31 (too few scored = NOT EVALUATED, never a pass) | OPEN | - | in effect since the merge commit 9d2dcbf (2026-12-26); scorer other than Claude; next: planted cases written and sealed; log in experiments/sway_a7/TRIAL_LOG.md |
<!-- /ledger:predictions -->
