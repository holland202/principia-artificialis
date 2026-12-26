# CONTROLS: what a triggered control requires

This file is canonical for the C- controls. A control is switched on by its row in METHOD.md's trigger
table (§3). The row is answered in every registration, and a blank row counts as yes (M16). Only the
controls whose triggers fire apply. Which rules hold while exploring, and which hold only for a claim, is set
by the floors in [METHOD.md](METHOD.md).

## While exploring

- **C-DISCOVER** · MAY · **The discovery loop.**
  - **What exploration allows:** anything except stating a result as true and touching sealed data.
    Peek freely; change the metric or the question; import mathematics from any field; generate
    hypotheses in bulk with several models, credited by name; run crude, fast experiments; follow
    anomalies.
  - **Any technique.** Any technique, from any field, may be used here. None is required, and none needs
    approval first. A page that describes a technique is a reference, never a rule.
  - **The loop:**
    1. Sprout 10–50 candidates, at least 20% of them from a deliberately foreign domain.
    2. Have a critic name the cheapest experiment that could kill each one, and run the cheapest first.
    3. Evolve the survivors that can be scored as programs, FunSearch-style, after first giving the
       evaluator its own anti-vacuity control.
    4. Crystallize a survivor into a registered claim (M2).

  **AVAILABLE — NOT USED SINCE ADOPTION:** no recorded use between 2026-09-22 and 2026-10-03. SWAY's
  P1–P4, which concern this loop, stay open, and cannot be measured until it is used. *Not re-measured since
  2026-10-03 (Amendment 5 D7); SWAY's P1–P3 now carry a review date in
  [methodology/METHOD_PREDICTIONS.md](methodology/METHOD_PREDICTIONS.md).*
  *Source: SWAY "Canopy" and "The AI discovery loop"; Amendment 7 D5 (the founding sentence "Everything else
  may bend", dropped in the consolidation).*

## By material: wherever it is handled, registration or not

- **C-EXT** · MUST · **Outside material.**
  - Outside text is kept verbatim, in `docs/external/` or the repository's record, with its author
    named and the sha256 of the exact text received.
  - Its factual claims are checked one by one, and disagreements are written separately from it.
  - A quote is never reconstructed from memory. A private message is paraphrased, and labelled as a
    paraphrase, unless quoting is confirmed.
  - An outside question is credited as a question, with no implied endorsement or validation.
  - Influence claims go in `LINEAGE.md` with their evidence and a lineage status. Unknown authorship
    stays `INDETERMINATE`.
  - Each specific claim taken from outside material is checked against the source cited for that claim,
    not only against the material that repeats it. AI-generated summaries are outside material. A claim
    not found at its cited source is recorded as not found there, and is not used.
  - **Live sources.** Material from a source that can change (a live API, a docket, a web page, a dataset
    revision) records its retrieval time. If the record is merged more than 72 hours after retrieval, the
    source is fetched again first, and any change is appended as a dated update, never edited into the
    earlier snapshot.

  *Source: prereg skill §6 (the Perplexity record; Amos Tipton's question; the "Dependent Evidence"
  drafter); Amendment 4 D4 (two AI summaries citing pages that do not contain their claims); Amendment 6 D3
  (PR #229: a docket matter recorded as open had been determined before merge).*
- **C-PRIVATE** · MUST · **People's data and restricted material.**
  - Say what data about identifiable people is collected and why, and collect no more.
  - Say who can see the raw data, where it is kept and when it is deleted.
  - Say what is published, and in what reduced form.
  - Record the owner's or the contributor's permission for anything marked private or restricted.
  - Private-repository and restricted material never enters a public repository, or a repository that
    may become public.

  *Source: Amendment 4 D1 (EGRR evidence paths; the honeypot's IP addresses; private handoff notes found
  in another private repository).*
- **C-EXPLORE** · MUST · **Exploration is disclosed.**
  - Exploratory moves that feed a claim are logged, one line each, in the repository's append-only
    `FORKS.md`: date, fork id, what was tried, code identity, data identity, environment, observation,
    `EXPLORATORY`, and the outcome.
  - A promoted claim states how many forks preceded it. That is provenance, not a statistical
    correction.
  - If outputs on the registered cases were seen before registration, the prediction is a
    retrodiction and is labelled so. Confirmation then comes from fresh evidence (M11).

  **Ledger use:** 27 lines marked `EXPLORATORY` in `FORKS.md` at `ad69c66` (counted 2026-12-03 by
  `grep -c "| EXPLORATORY |" FORKS.md`), most of them for research claims (PA-SIGMA, PA-JSON, CST-001).
  Superseded by that recount, verbatim (2026-10-03): "**Ledger use since adoption:** 2 entries (F-001 and
  F-002), both for method amendments, none for a research claim." (Amendment 5 D7.)
  *Source: SWAY "Damper"; invariants 4 and 5.*
- **C-DEVICE** · MUST · **Device claims.**
  - A claim about a device or platform needs a run on it, with the output pasted verbatim.
  - File identity is checked by md5 after every transfer between machines.
  - On the S25 under Termux, `/tmp` is not writable (use `$HOME`), and `set +H` comes before pasting
    text that contains `!`.

  *Source: SWAY build elevator; CLAUDE.md environment note; Amendment 3 D4.*

## At the gate: when claiming

- **C-FEAS** · MUST · **Feasibility counts.**
  - Before the registration is committed, a script prints the counts the design depends on: how many
    units qualify, and how guessable each answer is without the mechanism.
  - The counts are committed with the registration.
  - It prints counts only: no content and no truth values.
  - **Headroom.** When a prediction needs a score to move by a set amount, the baseline arm is run first, and its
    score and the largest change still possible are committed with the registration. A target larger than that
    change is registered as unreachable, not as a test. That run only sizes the target: the comparison uses a
    baseline run after registration (M11).

  Example: veritas-companion `experiments/C006b_feasibility/feasibility.py`.
  *Source: Amendment 1 item 1 (C006: 0 of 2,200 HDFS blocks had ≥ 3 lines); Amendment 7 D6 (CCC-001: a gain of
  0.10 was required where at most 0.0529 was possible).*
- **C-NOISE** · MUST · **Measure same-input noise first.** Run the same input at least 3 times before
  choosing any bound. A bound smaller than the observed spread is registered as unresolvable at that n.
  *Source: Amendment 1 item 4 (C006b: one prompt, run 3 times at temperature 0, scored 13–15 of 20).*
- **C-STAT** · MUST · **Error control that matches the stopping rule.** A claim estimated from samples
  is decided by a test whose guarantee holds under the stopping rule actually used:
  - a registered fixed-horizon test (exact where possible) when the sample size and the analysis are
    fixed in advance and nobody looks early;
  - an anytime-valid e-process with E ≥ 20 (α = 0.05) when the data are inspected as they arrive, or
    stopping depends on them.

  Further requirements:
  - Report the e-value or the exact p-value, never just "significant".
  - Combine e-values only by a rule whose validity conditions are stated. Independent e-values may be
    multiplied. A different day, device or dataset does not by itself make a stream independent.
  - A deterministic claim (same input → same output) is not a sample and gets no e-value. Its
    promotion evidence is M2, M3, W4's pinned outcome and M11's fresh run.

  **Reference implementation:** `scripts/eprocess.py` (md5 `63cb70b866e1b95faa150316b12dd76a`), a
  betting e-process for H0: success rate ≤ p0. Its validity proof and sabotage control are in
  METHOD_SWAY.md. **The e-process is AVAILABLE — NOT USED SINCE ADOPTION**: 0 uses in the estate as of
  2026-10-03.
  *Source: SWAY "anytime-valid evidence"; Amendment 3 D3 (F3).*
- **C-EVID** · MUST · **Evidence ladder.** Cover each of these, or state why it is skipped: fresh →
  stale → unavailable → contradictory → derived from the same source → replayed.
  *Source: Amendment 2 item 11. sovereign-veritas V12 and V13 tested only fresh and absent evidence;
  the A/B experiment and V15 then found stale, derived and replayed evidence accepted.*
- **C-INDEP** · MUST · **Independence and replication.**
  - Label the highest replication level actually reached, and who reached it (vocabulary: replication
    level).
  - Two implementations by one author are a re-run of the specification, not a replication.
  - Separate sessions of one AI show nothing about independence.
  - A reviewer from the same vendor is labelled same-vendor.

  *Source: Amendment 1 item 8 (sovereign-veritas issue #4 B10); Amendment 2 item 12; M10.*
- **C-BUILD** · MUST · **Fail-closed verdict code.**
  - **Missing means deny.** Absent, empty, None or malformed input returns DENY or UNVERIFIED, never a
    skip. Validation runs eagerly: a check inside a generator does not run until the first iteration,
    and never runs on empty input.
  - **Vetoes never vote.** A veto is a separate fail-closed condition, never a value inside an
    aggregate. When it fires, the verdict is DENY or UNVERIFIED, whatever the other signals say.
  - M3, M5 and M10 apply to all verdict code.
  - **Mutation check.** Before verdict code is promoted or declared DONE (W8), its own code is mutated: with
    a tool (Cosmic Ray or mutmut) or, where no tool runs, with at least five hand-written mutants that cover
    each veto, each comparison and each fail-closed branch. Every surviving mutant is killed by a new
    registered test or recorded with the reason it is equivalent. Report killed / total.

  *Source: SWAY build rules 1–2 (`eprocess.py`'s generator guard; FIX-6, where 69.2 °C CRITICAL was
  outvoted to ALLOW); Amendment 6 D1 (veritas-sentinel's gate passed every registered probe while skipping
  its digest recompute; PR #228's two mutants that one checker missed).*
- **C-METHCOMP** · MUST · **Methodology comparison protocol.**
  - A study that compares methods follows its own registered protocol:
    `docs/METHODOLOGY_COMPARISON_PREREG.md` (Stage 1, `aef769e`, on branch
    `methodology-comparison-registration`) and its Stage 2 specification, which is parked at revision 4.
  - It is specific to that experiment and never becomes general procedure.
  - **Status: UNRUN — independent task construction and scoring not available.**

  *Source: Stage 1; Amendment 3 D13.*
- **C-DESIGN** · MUST · **Design type and the claim it can carry.**
  - Name the design: experiment, observational study, correlational study, case study, simulation,
    audit or literature review.
  - Name the strongest kind of claim it supports: causal, associational, descriptive or existence.
  - State any stronger claim as out of scope.
  - A deterministic test supports existence claims ("this input breaks it", "these inputs are handled") and
    conformance on the inputs tested. It never supports a rate, a reliability figure or a population claim.

  *Source: Amendment 4 D2 (PA-QM-OBS-001: an arm no measurement could decide); revision R2.*
- **C-HOLDOUT** · MUST · **Decide on one set, judge on another.**
  - Data used to select, tune, train or set a threshold is separated, before running, from the data used
    to judge.
  - The split is recorded with its identities (hashes or seeds).
  - A result judged on the deciding data is labelled in-sample and does not count toward the claim.
  - Not triggered by verification that chooses nothing from the evidence it judges, such as a deterministic
    test of fixed cases.
  - **Blind cases for accuracy.** A claim about a detector's, classifier's or gate's accuracy, false-positive
    or false-negative behaviour, or any rate, is judged only on cases written and labelled by someone who has
    not seen its rules or code, sealed by sha256 before the first run. Cases written by the author, or with
    the rules in view, support conformance to the authors' intent, never accuracy. Analysis changed after the
    seal is opened is labelled post-blind.

  *Source: Amendment 4 D3 (EGRR: the same calibration inputs used for selection and evaluation); revision R1;
  Amendment 6 D2 (veritas-sentinel: fixtures holding the rules' own phrases reported as false-positive tests).*
- **C-SYNTH** · MUST · **Generated inputs are looked at.**
  - Before a result from generated or synthetic inputs counts, report how the cases fall across the
    outcome classes they are meant to reach.
  - Report how many distinct kinds of case there are, as opposed to repeats.
  - A person looks at a small, named sample.

  *Source: Amendment 4 D5 (DIFF-001's first generator: 1,990 of 2,000 cases REFUSE; a red-team run whose
  96 scenarios were 2 classes repeated).*

## Doors (not adopted)

These are kept as doors and are not rules. Each becomes one only through M18.
- METHOD_SWAY.md "Doors": property-based testing, mutation testing, coverage-guided fuzzing, symbolic
  contract checking, signed provenance, hash-pinned dependencies.
- Amendment 1 "DOORS": a degrees-of-freedom ledger, expected information gain, an artifact ladder, a
  claim ledger per repository, and the discovery-versus-confirmation question.
- The Amendment 2 draft's "DOORS": a fixed output shape, and interactive artifacts as instruments.
- Amendment 3 D12: a high-consequence trigger, and a fuller methodology lint.
- Amendment 4 "Doors": a conflict-of-interest line, the AI's role per study, agreement statistics,
  question-selection bias, measured rather than estimated runtimes, early outside experts, and where
  safety limits are enforced before an agent actuates hardware.
- Amendment 5 "Doors": confirming a fix with an instrument that re-arms the old probe (SEC-004 Proposal B), a
  usage review for rules with no recorded use, and a scorer outside the method's authors for predictions about
  the method.
- Amendment 7: a lighter registration for small claims.
