# SWAY Amendment 6: tests that can be fooled, cases written with the answer in view, live sources and empty reviews — registration

**Status:** REGISTERED 2026-12-12, in a commit of its own, at METHOD.md as of `61e7a50`. Nothing described here is
built yet. This file is not edited after this commit. Results go in `METHOD_SWAY_AMENDMENT_6_RESULTS.md`.

**Adoption:** by the owner. Chad Holland directed on 2026-12-12 that the SWAY method be reviewed, and that GitHub,
Hugging Face and the internet be searched for anything that would make it better. The amendment is adopted when he
merges the pull request that builds it. Until then the current METHOD.md, WORKFLOW.md and CONTROLS.md govern. It
is **not validated** as an improvement: P2 and P3 below are open.

**Provenance:** AI participation → human validation → human editing/curation → human responsibility.
- **AI participation:** Claude (Anthropic, Opus 5.5) found the failures below while reviewing work on 2026-12-12,
  searched the sources named below, and drafted this amendment.
- **Human validation:** direction only. Chad Holland has not read this text.
- **Human editing/curation:** none before adoption.
- **Responsibility:** Chad Holland.
- **Self-tested.** The failures were found, and the rules written, by the same AI. F2 is partly a failure of this
  AI's own registered tests (M10).

## What went wrong (failures lead)

| # | Failure | Evidence | What the method as written did not catch |
|---|---|---|---|
| F1 | `holland202/veritas-sentinel` at `c8c84f6` (built by Grok, xAI) passed all 18 of its tests and its README said false positives and false negatives were tested. Its fixtures contained the rules' own trigger phrases. Eight everyday sentences written by a reviewer escalated to stages 4 and 5 ("I bought a sandwich for lunch." → stage 4), and a two-word prefix erased repeated threats | veritas-sentinel `docs/REVIEW_2026-12-12.md`, probes R01–R07 | C-HOLDOUT is "not triggered by verification that chooses nothing from the evidence it judges, such as a deterministic test of fixed cases". The fixed cases here were written together with the rules, by the same author, and their results were reported as accuracy. No rule says who may write the cases that judge a detector |
| F2 | The registered probes for the veritas-sentinel fixes (R01–R17, written by Claude) all held. A deliberately broken gate that skipped recomputing the evidence digest still passed every test; only a mutation run found it (R18 was then added). In Principia PR #228, two of five mutants of `inner_voice.py` passed `check_inner_voice.py` alone | veritas-sentinel `docs/VALIDATION_RESULTS.md`, mutation table; PR #228 review, 2026-12-12 | M3 asks for "a planted case or a `--sabotage` switch" per guard. Each planted case is chosen by the author, and the author's blind spots are where the planted cases are missing. Mutation testing is already a door (METHOD_SWAY.md "Doors") |
| F3 | PR #229 recorded the StegVerse docket as downloaded on 2026-12-07: `STAGE-PACKAGE-REVIEW-001` OPEN, no determination. On 2026-12-12 the live docket showed it DETERMINED (D-1, seq 315), and a later matter (seq 510) recording that D-1 cites positions not on the record. The PR was not yet merged | PR #229 file; docket fetched 2026-12-12, sha256 `23e1acd392ce16c6…` | C-EXT fixes the sha256 of the text received. It does not say what happens when the source is live and changes before the record is merged, so a stale snapshot would enter `main` reading as current |
| F4 | On 2026-12-09 five "AUDIT NOTE" comments were posted on PRs #225 and #228–#231. Each said it could see no files, outputs or transcripts, and asked for artifacts; on #228 and #230 the raw outputs, model pin and planted failures it asked for were already committed. The comments do not name the AI that wrote them | the five PR comments, 2026-12-09T17:47Z | M10 governs who may validate; nothing says what a review must have opened before it counts as one. M13 asks AI-assisted artifacts to name the model; these comments did not |
| F5 | Four predictions about the method remain `OVERDUE` (A3-P6, A3-P7 since 2026-10-29; A4-P1, A4-P2 since 2026-10-30). A5-P2 closes 2027-01-31 and needs two of them scored | `methodology/METHOD_PREDICTIONS.md` at `61e7a50` | Nothing new: the ledger shows them, as Amendment 5 intended. They need a scorer, preferably not Claude (M10). Recorded here so this amendment does not read as if the method were otherwise up to date |

## Sources searched

- **GitHub:** this repository's method files and open PRs #225 and #228–#231; `holland202/veritas-sentinel`;
  `holland202/holland202`; the Cosmic Ray, mutmut and Inspect project pages; `huggingface/blog`.
- **Hugging Face:** the ICML 2026 Open Reproductions write-up (`huggingface/blog`).
- **Internet:** blind analysis in particle physics; mutation testing for Python; self-preference bias in LLM
  judges; failure modes of AI-scientist systems; multiverse and specification-curve analysis; LLM evaluation
  frameworks.
- What was used, with identities and how each claim was checked: `docs/external/sway_a6_sources_2026-12-12.md`.

## Candidates and decisions (M18)

| ID | Candidate | Decision | Reason |
|---|---|---|---|
| D1 | **Mutation check for verdict code.** Before an instrument, guard or gate is promoted or declared DONE, its own code is mutated: by a tool (Cosmic Ray or mutmut) or, where no tool runs, by at least five hand-written mutants covering each veto, each comparison and each fail-closed branch. Every surviving mutant is either killed by a new registered test, or recorded with the reason it is equivalent. The result is reported as killed / total | **ADOPT** into C-BUILD | F2. It promotes an existing door on two observed failures |
| D2 | **Blind cases for accuracy claims.** A claim about a detector's, classifier's or gate's accuracy, false-positive or false-negative behaviour, or any rate, is judged only on cases written and labelled by someone who has not seen its rules or code, and sealed by sha256 before the first run. Results on cases written by the author, or with the rules in view, are reported as conformance to the authors' intent, never as accuracy. Unblinded analysis after the seal is labelled post-blind | **ADOPT** into C-HOLDOUT | F1. The owner's standing practice already says this for Claude's own code; F1 shows the gap when another AI builds. Blind analysis (Klein & Roodman; MacCoun & Perlmutter) is the outside precedent |
| D3 | **Live outside sources are re-checked before merge.** Outside material from a source that can change (a live API, a docket, a web page, a dataset revision) records its retrieval time. If the record is merged more than 72 hours after retrieval, the source is fetched again first; any change is appended as a dated update, never edited into the earlier snapshot | **ADOPT** into C-EXT | F3 |
| D4 | **A review says what it opened.** A review of a pull request, result or registration lists what it inspected: files, commit, commands run and their exit codes. A review that opened none of them is labelled `DESCRIPTION-ONLY`; it may ask questions but is not cited as a review in any result or verdict. An AI review names its model (M13) | **ADOPT** into W5 | F4. The Open Reproductions judge was told to treat self-assessment as untrusted, and missing artifacts were its most common cause of an inconclusive verdict (sources file) |
| D5 | An LLM judge or reviewer may not grade work from its own model family | **NOT A NEW RULE** | M10 and C-INDEP already label it self-tested or same-vendor. arXiv 2604.06996 is added as an outside reason |
| D6 | Multiverse or specification-curve reporting for analyses with many defensible choices | **DOOR** | No failure in the record yet. It fills in Amendment 1's degrees-of-freedom door |
| D7 | Inspect (UK AISI) logs as the standard record for model-evaluation runs (MCG-001, CCC-001) | **DOOR** | No failure yet; the current raw-output files (W6) record what was run |

## Predictions about this amendment

- **P1 (build).** After the build: `method_lint.py` reports 0 violations, `--coverage` exits 0, `--selftest`
  exits 0, and the four new bullets appear under C-BUILD, C-HOLDOUT, C-EXT and W5. Closes at the build PR
  (backstop 2026-12-19). Self-scored.
- **P2 (D1 is useful).** In the first three instruments or gates built or promoted in the estate after adoption
  (backstop 2027-03-31), the mutation check finds at least one surviving mutant that the registered planted cases
  did not catch, in at least one of them. If none is found in all three, D1 is reviewed for cost.
- **P3 (D2 is used).** By 2027-03-31 at least one accuracy, false-positive or false-negative claim in the estate is
  judged on blind cases sealed before the run, or D2 is reported as unused. A scorer other than Claude.

## Doors kept open

D6 and D7 above. MC-012's test (an outside case writer for the seeded-flaw drill) would also be the first use of D2.
