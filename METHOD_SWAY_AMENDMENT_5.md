# SWAY Amendment 5: overdue outcomes are shown, and the method itself can be challenged — registration

**Status:** REGISTERED 2026-12-03, in a commit of its own, at METHOD.md as of `37da2c7`. Nothing described here
is built yet. This file is not edited after this commit. Results go in `METHOD_SWAY_AMENDMENT_5_RESULTS.md`.

**Adoption:** by the owner. Chad Holland directed on 2026-12-03 that SWAY be updated with whatever useful
material could be found on GitHub, LinkedIn and Hugging Face, and with anything else it needs. The amendment is
adopted when he merges the pull request that builds it. Until then the current METHOD.md, WORKFLOW.md and
CONTROLS.md govern. It is **not validated** as an improvement: P2 and P3 below are open.

**Provenance:** AI participation → human validation → human editing/curation → human responsibility.
- **AI participation:** Claude (Anthropic, Opus 5.5) audited the method's own predictions, searched the sources
  named below, and drafted this amendment.
- **Human validation:** direction only. Chad Holland gave the direction; he has not read this text line by line.
- **Human editing/curation:** none before adoption.
- **Responsibility:** Chad Holland.
- **Self-tested.** The audit, the candidates and the rules were found and written by the same AI. Most of the
  method's earlier amendments were drafted by the same AI family, so this amendment partly audits its own author's
  work (M10).

## What went wrong (failures lead)

| # | Failure | Evidence | What the method as written did not catch |
|---|---|---|---|
| F1 | Amendment 3's P6 and P7 ("over the next 5 registrations") are still `NOT RUN`. Amendment 3 merged on 2026-10-03. Five registration files had been added to this repository after that by 2026-10-29 (the fifth is `experiments/pa_sigma_001/PREREG.md`, `1b0b9c4`, counting a 2026-10-12 draft, or `experiments/pa_sigma_002/PREREG.md`, `ea348e0`, without it). That is an upper bound on when the window closed: the files have not been audited against the qualifying definition, and other repositories were not searched | `git log --diff-filter=A` over `*PREREG*` and `*REGISTRATION*` paths; `METHOD_SWAY_AMENDMENT_3_RESULTS.md` lines 41–42 | M18 says predictions about the method are scored when their window closes. This is the failure M18's third bullet was written after (Amendment 1's P5 expired unscored). The rule is text; nothing checks it |
| F2 | Amendment 4 has no results file. Its P3 window was the build pull request (#95, merged 2026-10-24). Its P1 and P2 windows ("the next 5 registrations, or 2026-12-31") have five registration files in this repository by 2026-10-30 (same upper-bound caveat). None is scored | `METHOD_SWAY_AMENDMENT_4.md` lines 119–123; `METHOD_SWAY_AMENDMENT_4_RESULTS.md` does not exist at `37da2c7` | as F1 |
| F3 | Sovereign Veritas SEC-004: a run that printed `GATE=SECURITY_FAIL` was recorded only as "CI failed", and its verdict was written down 21.9 days later. The record proposing a fix (Proposal A) has itself waited 30 days without a disposition | `methodology/record/2026-11-03_SV_SEC004_LATE_RECORDING.md` | W6 sets no time limit, and a red check does not say whether the instrument failed or found a failure. M18 sets no time limit on a proposal |
| F4 | An outside reviewer challenged the method, not a finding: openness to refuting findings is not the same as openness to correcting the method that judges them. The repository had no place to record such a challenge or its answer | the comment, kept verbatim with the build (see "Outside material") | Nothing records who proposes changes to the method. Today that can be answered only by reading every amendment. Read that way, the proposals recorded in this repository's method record came from AIs (ChatGPT, Grok, Claude) or from the owner; none came from an outside person. The build makes this a ledger that code counts |

**A near miss during this audit, recorded because it is the kind of error Amendment 4 D7 targets.** A first
script read the four new trigger rows (C-PRIVATE, C-DESIGN, C-HOLDOUT, C-SYNTH) in the registrations after
Amendment 4 and reported most of them blank. They were not: those registrations use a three-column trigger table
and the script assumed four. The raw rows were opened before anything was written down, and nothing was scored
from that output. Amendment 4's P1 stays unscored here.

## Sources searched

- **GitHub:** this repository's method files, `FORKS.md`, `methodology/record/`, and open pull requests #190 and
  #191. Other repositories were not searched.
- **LinkedIn:** one public comment, received 2026-12-03 as screenshots and transcribed (see "Outside material").
  LinkedIn itself was not browsed.
- **Hugging Face:** a paper search. Three papers bear on the method. Each claim used below was checked against
  the paper's own abstract on its Hugging Face page:
  - arXiv 2404.13076 (Panickssery, Bowman, Feng): LLM evaluators give their own outputs higher scores than
    human annotators would, and self-recognition is linked to that bias.
  - arXiv 2509.08713 (Luo, Kasirzadeh, Shah): four failure modes of AI-scientist systems (benchmark selection,
    data leakage, metric misuse, post-hoc selection bias), and trace logs and code expose them better than the
    final paper does.
  - arXiv 2608.14905 (Fei et al.): research agents' failures converge on a missing metacognitive loop, meaning
    checking output against findings and questioning whether the path taken was sound.

## Candidates and decisions (M18)

| ID | Candidate | Decision | Reason |
|---|---|---|---|
| D1 | A verdict-bearing run's verdict is written into the results within 7 days, or a dated `VERDICT NOT RECORDED` line linking the raw run is added. A red check from a verdict-bearing workflow is recorded with the verdict line it printed, not as "failed" (SEC-004 Proposal A) | **ADOPT** into W6 | F3. The 7 days were left for Chad Holland to set; he delegated the content of this amendment, so 7 is set here and he can change it in a later amendment |
| D2 | Every prediction about the method gets a row in `methodology/METHOD_PREDICTIONS.md` with a calendar date by which it closes. An event window ("the next 5 registrations") also carries a date backstop. A row past its date with outcome `OPEN` is a lint violation (`OVERDUE`) until it is scored or marked `OVERDUE since <date>` with its next step | **ADOPT** into M18, checked by `method_lint.py` | F1, F2. Each would have turned CI red on its closing date instead of being found weeks later by hand |
| D3 | Anyone may challenge a rule by its ID, outside people included. Each challenge gets a row in `METHOD_CHALLENGES.md`: date, source class (`OWNER`, `AI` or `OUTSIDE`), the rule, the challenge, and an answer-by date 14 days after filing. The answer is `ADOPTED` (naming the amendment), `ADOPTED IN PART`, `DOOR`, `DECLINED` (with the reason) or `WITHDRAWN`. A declined challenge stays in the ledger. An `OPEN` row past its answer-by date is `OVERDUE`. The lint prints the count by source class | **ADOPT** into M18, checked by `method_lint.py`; the earlier method proposals are backfilled from the record | F4. The record's earlier proposals become the first rows, so the count starts from the history, not from zero |
| D4 | A rule against an AI scoring predictions about its own family's method work | **NOT A NEW RULE** | M10 already labels such scoring self-tested. The predictions ledger gets a `Scorer` column, and a scored row with no scorer is a lint violation (`SCORER`). 2404.13076 is the outside reason this matters |
| D5 | Trace logs alongside results (2509.08713) | **NO CHANGE** | `FORKS.md` (C-EXPLORE), raw output (W6) and append-only history (M12) already cover it |
| D6 | A metacognitive check: does the output still match what was found, and was the path sound? (2608.14905) | **NO CHANGE** | W5 (attack) and M9 cover it. Kept as a pointer in the results |
| D7 | Record corrections (W9): C-EXPLORE says the ledger had 2 entries "since adoption", and C-DISCOVER says the loop was not used. Both were written on 2026-10-03 and are stale | **RECORD EDIT** | the old text is kept verbatim beside a dated recount by code |

**Doors (not adopted):**
- SEC-004 Proposal B (confirm a fix with a new instrument that re-arms the old probe). One case so far.
- A rule-usage review: a rule with no recorded use over a set period is reviewed for retirement. The e-value gate
  was found unused (F-002) only by an ad hoc audit.
- Requiring a scorer outside the method's authors for predictions about the method. None is available, as with
  C-METHCOMP.
- PR #191's `FORMALLY VERIFIED` evidence level stays its own pull request and is not decided here.

## Simplest rival (M14)

No mechanism: list the overdue predictions in the results and set a calendar reminder. It is not run, a recorded
deviation as in Amendments 1 and 3. P2 therefore cannot tell the ledger apart from a reminder, so a P2 that holds
is weak evidence.

## Pre-mortem (W2)

1. **The lint's check never fires.** For example, a date that does not parse skips the row, or the ledger block is
   missing and the check passes empty. Shows up as: `--selftest` reports a planted overdue row as `MISSED`.
2. **The ledger is filled in, and nothing is scored anyway.** Every overdue row is marked `OVERDUE since …` and
   left there. Shows up as: P2 refuted.
3. **The challenge ledger only ever holds the authors.** Shows up as: P3 refuted. That would show the gap F4 names
   is still open; it would not show the ledger is wrong.

## Predictions

| ID | Prediction | Credence | Window | Precisely wrong if |
|---|---|---|---|---|
| P1 | On the build: `method_lint.py` reports 0 violations; `--selftest` reports `DETECTED` for the new planted classes (an overdue prediction, a prediction with no date, a scored prediction with no scorer, an overdue challenge, a challenge with an unknown source class, and each new ledger missing); `--sabotage` exits 1; `--coverage` PASS | 0.9 | the build PR | any of these fails |
| P2 | Of the five predictions about the method that are overdue at registration (Amendment 3 P6 and P7; Amendment 4 P1, P2 and P3), at least 2 get a scored outcome (a prediction-outcome value, not `OVERDUE`), each with its scorer named | 0.6 | from the build merge to 2027-01-31 | fewer than 2 are scored by then |
| P3 | At least one row in `METHOD_CHALLENGES.md` has source class `OUTSIDE` and is not the 2026-12-03 comment | 0.3 | from the build merge to 2027-03-31 | there is none by then |

**Next unrun test (M15):** do challenges from outside people get adopted at a different rate from AI-originated
ones? This needs P3 to hold several times over before it can be asked.

## Outside material (C-EXT)

- The 2026-12-03 LinkedIn comment is transcribed from screenshots by Claude and kept verbatim with the build at
  `docs/external/linkedin_method_challenge_2026-12-03.txt`, sha256
  `ee2583f784d9be19099b298c66755842dbc62f2274840c8c1f7f45159aa7140e`. A transcription may differ from the
  original in characters such as dashes.
- **Deviation from C-EXT (author named):** the commenter's name is withheld until she says she wants to be
  credited. C-PRIVATE takes precedence, and an append-only record cannot easily remove a name afterwards. She is
  described as an outside reviewer (AI ethics and governance).
- The papers are cited by arXiv ID. No text from them is kept.

## Trigger table (M16)

| Trigger | Control | Answer |
|---|---|---|
| Feasibility | C-FEAS | no: no design depends on counts of real data |
| Noise | C-NOISE | no: the lint is deterministic for a given date; the self-test fixes the date |
| Statistics | C-STAT | no: P2 and P3 are counts, with no rate claimed |
| Evidence | C-EVID | no: this concerns records of the method, not a system's handling of evidence |
| Independence | C-INDEP | yes: the challenge ledger states who proposed each change. Everything here is self-tested; nothing is claimed independent |
| External | C-EXT | yes: the LinkedIn comment and three papers; see above |
| Device | C-DEVICE | no: container only; the S25 is `NOT VALIDATED` |
| Verdict code | C-BUILD | yes: the lint gains checks. A missing ledger is a violation (missing means deny); each check has a planted case |
| Exploration | C-EXPLORE | yes: the audit and its counts were made before this commit. Logged as fork F-004 with the build |
| Method comparison | C-METHCOMP | no: no claim that one method beats another |
| People's data | C-PRIVATE | yes: an outside person's public comment. The text is kept and the name withheld until she consents |
| Design | C-DESIGN | yes: an audit of the repository's records. It carries existence and descriptive claims only |
| Held-out | C-HOLDOUT | no: nothing is chosen from the evidence that judges P2 or P3 |
| Generated inputs | C-SYNTH | no: the self-test's planted cases are hand-written, one per class |

## Limits

- The window counts in F1 and F2 cover this repository only, and the files were not audited against the
  qualifying definition. Even so, more than five registration files were added after each merge.
- The overdue check depends on the calendar. CI can turn red on a day when nothing was committed. That is the
  point of the check, and it is stated here so that it is not mistaken for a broken build.
- The lint checks that rows exist and have dates. It cannot check that a score is right.
