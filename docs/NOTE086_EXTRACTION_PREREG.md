# Note #086, stage 3 — Can a correct verifier certify the wrong problem?

**Registered:** 2026-12-08. **Parent:** [Note #086](../research_notes/note086_chrono_geometric_reasoning.md) and [stage 2](NOTE086_CONSTRAINTS_RESULTS.md).
**Method:** [METHOD.md](../METHOD.md) at `61e7a504aeeb3e3909268934c4d262820641be20`.
**Provenance:** Codex (OpenAI) designed the simulation at Chad Edward Holland’s direction. Human review was direction only, with no independent or human technical validation. Chad Edward Holland holds responsibility for the project record.

## Question

If constraint extraction drops or changes entries, when can an exact verifier retain a correct verdict, and when can it confidently report a unique answer for the wrong problem?

## Design

Reuse stage 2's complete family of 729 systems, their pair oracle, and their exact decision labels. The original six entries, in order, are `f(0), f(1), f(2), g(0), g(1), g(2)`, each in {0,1,2}. A simulator of extraction either preserves an entry, erases it (an explicit unknown), or substitutes one of the two other values. Every corrupted record retains its slot, so a check of row count or position would miss the substitutions. No language-model variability, natural-language parsing, or adversarial access is simulated.

Run two complete sweeps:

- **Erasure sweep:** For each source system, evaluate all 64 erasure masks. At depths 0–6 the expected counts are 729, 4,374, 10,935, 14,580, 10,935, 4,374, and 729 cases. The original source always remains one of the legal completions. Each immediate one-slot extension of an erasure mask also supplies an information-monotonicity check, for 139,968 checks.
- **Substitution sweep:** For each source, change one slot to either other value while preserving the other five. This yields 8,748 cases. Each extraction is complete and different from its original.

| Arm | Rule |
|---|---|
| Zero-fill, the cheapest rival | Replace each unknown entry with 0, then solve the resulting complete system exactly. |
| Completion consensus | Solve every complete system compatible with the extracted entries. Return a verdict only if every completion has the same exact verdict, including the answer for UNIQUE. Otherwise return UNVERIFIED. |
| Source match | Compare the entire extracted record with the separately supplied trusted source. Run the exact verifier only if all entries match. Withhold the verdict if any entry changes, is missing, or the trusted source is unavailable. |

All reported errors are scored against the **original** source. A wrong definite verdict is a mismatch with the original verdict including a wrong value when both are UNIQUE. A false unique is a wrong definite verdict whose reported status is UNIQUE. UNVERIFIED is counted separately and carries no answer. Report the number of correct definitive verdicts and false unique verdicts by erasure depth and for the substitutions. Coverage of consensus and source match addresses different assumptions. Compare their error counts without treating the trusted original as an input available from the extractor.

### Inspection fixtures

- **Erasure can create false uniqueness through imputation.** `f=(0,1,2)`, `g=(0,1,0)` has multiple solutions. Erase `g(1)`. Zero-fill reports UNIQUE(0), while completion consensus must return UNVERIFIED.
- **An erased entry can be irrelevant.** `f=(0,0,0)`, `g=(1,0,0)` has UNIQUE(0). Erase `g(2)`. Completion consensus must still return UNIQUE(0).
- **One substituted value can make every completion agree on the wrong answer.** In the first source, change `g(1)` from 1 to 0. Both unchecked exact solvers report UNIQUE(0). Source match must return UNVERIFIED for that record, and must also return UNVERIFIED when given the clean extracted record with no trusted source.

## Predictions

- **P1 — Soundness under erasure.** Completion consensus emits zero wrong definite verdicts over all erasure depths, accepts all clean cases, and returns the exact registered verdict in both erasure inspection fixtures.
- **P2 — Information monotonicity.** On every immediate mask extension, if the more-erased consensus verdict is definite, the less-erased verdict is exactly the same. The sweep must count exactly 139,968 edges. The zero-fill arm must emit at least one false unique verdict in the erasure sweep.
- **P3 — Exposure to substitutions.** For every substitution, the zero-fill and completion consensus verdicts are identical because the extraction has no unknown. Each emits at least one false unique verdict across the sweep, including the planted case.
- **P4 — Source guard.** Source match agrees with the oracle for every clean case and returns UNVERIFIED for every erased or substituted case. It returns UNVERIFIED with a missing trusted record in the named fixture.

**Sabotage.** With `--sabotage consensus`, replace completion consensus with zero-fill. P1 and P2 must be refuted, P3 and P4 must hold, and exit status must be 1. With `--sabotage source`, replace the source comparison with a check that the extracted record is complete, even if the source is unavailable. Only P4 must be refuted, and exit status must be 1. The normal replay is expected to hold all predictions.

**Pre-mortem.** Computing the oracle from the extracted entries would mark corrupted outputs correct. Capture the original oracle before mutating a record and score against it. Dropping the slot instead of its value would accidentally model detectable structural corruption. Keep the position stable. Treating UNVERIFIED as an incorrect answer hides the difference between error and abstention. Count them separately. Treating a checksum or row ID supplied by the extractor as source proof would let substitutions pass. The source guard uses the original trusted record out of band, and the completeness-only sabotage explicitly tests the weaker guarantee.

## Triggered controls

| Control | Applies and how |
|---|---|
| C-FEAS | No selection dependency. The finite case and edge counts are specified by construction above. |
| C-NOISE | No. Deterministic enumeration. |
| C-STAT | No. Entire fixed domain; report exact counts. |
| C-EVID | Yes. Clean, unavailable, and contradictory evidence are tested. A same-source substitute is modeled by the completeness-only sabotage. Staleness and replay require timestamps or versioning and are outside this static simulation. |
| C-INDEP | No independent review is claimed. The reused stage 2 oracle and the named fixtures are cross-checks. |
| C-EXT | No. All inputs are defined here. |
| C-DEVICE | No platform-specific result is claimed. |
| C-BUILD | Yes. Replay binds verdicts and digest. Both planted regressions must exit 1. |
| C-EXPLORE | No executable results from the stage 3 sweeps were seen before registration. Case counts and inspection fixtures were worked out from the design. |
| C-METHCOMP | No research-methodology comparison. The comparison is between decision rules on a finite domain. |
| C-PRIVATE | No people’s data or restricted material. |
| C-DESIGN | Yes. Deterministic exhaustive simulation of fixed omission and substitution families. |
| C-HOLDOUT | No tuning, training, or threshold selection. |
| C-SYNTH | Yes. Full domain counts and named inspection fixtures above. Inspection is by Codex only. |

## Next test — unrun

Provide independently annotated natural-language descriptions of constraints, with multiple paraphrases for each case. Collect a local small model’s extractions and measure omitted entries, changed entries, and unsupported uniqueness separately. Preserve the original symbolic oracle so an exact verifier cannot grade a model’s mistranslation as a win.
