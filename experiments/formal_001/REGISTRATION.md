# FORMAL-001: one worked machine-checked proof, and false versions that must fail

**Status:** REGISTERED 2026-12-23. No proof and no checker script exists yet.
**Method:** [METHOD.md](../../METHOD.md) at commit `b7cb633`.
**Why:** the [proof door](../../METHOD_SWAY_DOOR_FORMAL_PROOF.md) needs one worked example before any adoption, and
[ChatGPT's review](https://github.com/holland202/principia-artificialis/pull/191#issuecomment-7612543669) named two gaps. **This study does not propose adoption.**
Whatever happens here, the door stays a door until Chad Holland decides otherwise.

## Question

Can one mathematical claim from an existing note be re-checked by machine from a clean start, with its false versions
rejected, and with a stated procedure for checking that the formal statement says what the note says?

## The claim, in prose and in Lean

From [note 067](../../research_notes/note067_evaluator_sensitivity_bound.md), "Why B is valid":

> the judged rate q = s·p, so p = q/s ≤ U'/L whenever U' ≥ q and L ≤ s.

The formal statement is `Formal001.Claim` in [Statement.lean](Statement.lean), sha256
`8f633f274f18408a4295532fad04b9abc80fb8d1ae8b16b904b21edf21ddef06`, frozen by this commit:

```lean
∀ p s q U L : Rat, q = s * p → 0 ≤ p → 0 < L → L ≤ s → q ≤ U → p ≤ U / L
```

**Differences from the prose, known before the run:**

| Point | Note 067 | Lean | Effect |
|---|---|---|---|
| Numbers | rates, implicitly real | rational (`Rat`) | narrower. Every rate the note names is rational, but an irrational rate is not covered |
| `0 ≤ p` | not in the sentence; p is a rate | written out | needed: without it the statement is false (variant 3) |
| `0 < L` | handled apart ("If L = 0, B = ∞") | written out | needed: Lean defines U / 0 as 0 (variant 2) |
| The 0.025 probabilities | "Each fails with probability ≤ 0.025" | absent | **not covered.** Only the arithmetic step is formalized, not the coverage of the bound |
| Code | floating point | exact | nothing is said about `scripts/note067_reference.py` |

## False variants, with the counterexample for each

| Variant | Change | Counterexample (p, s, U, L; q = s·p) |
|---|---|---|
| `FalseSensitivity` | `L ≤ s` becomes `s ≤ L` | 1/25, 1/10, 1/250, 1. This is note 067's P6: the evaluator recognises the canaries |
| `FalseZeroL` | `0 < L` becomes `0 ≤ L` | 1/25, 1, 1, 0 |
| `FalseNegativeRate` | `0 ≤ p` becomes `p ≤ 0` | -1, 1, -1, 1/2 |
| `FalseUpper` | `q ≤ U` becomes `U ≤ q` | 1/25, 1, 0, 1 |

A rejected proof only shows that *this proof* does not work. So each variant must also be shown false, by a proof of
its negation.

## Predictions

- **P1 (accepted).** Lean 4.37.1 accepts a proof of `Claim` with exit 0. Its axioms are a subset of `propext`,
  `Classical.choice`, `Quot.sound`.
- **P2 (second checker).** `nanoda_bin` (a separate implementation, in Rust) accepts the exported proof with exit 0,
  with only those three axioms permitted.
- **P3 (false variants).** For each of the four variants: the proof text used for `Claim`, unchanged, is rejected with a
  nonzero exit, **and** Lean and `nanoda_bin` both accept a proof of the negation. All 8 parts must hold.
- **P4 (exit code is not enough).** A file that "proves" `FalseSensitivity` with `sorry`, and one that assumes it with
  `axiom`, both leave Lean with **exit 0**. The gate must refuse both, by their axioms, and `nanoda_bin` must refuse both.
- **P5 (the statement cannot drift).** If one `≤` in `Statement.lean` is changed, the gate refuses before any proof is
  checked.
- **P6 (sabotage).** `check.py --sabotage` puts the `sorry` file in place of the real proof. It must exit 1.
- **P7 (statement match by someone else).** `NOT RUN` here by design. The author cannot run it (M10). Procedure below.

## Statement match: who, what is kept, what fails

1. **Who:** a reviewer who wrote neither the statement nor the proof. For this study ChatGPT is asked. That is an AI
   review by another vendor's model, not human validation, and is labelled so.
2. **Blind reading first.** The reviewer opens only `Statement.lean`, ignoring its comments, and writes `Claim` in plain
   words, listing every condition. That text is posted **before** the reviewer opens this registration's table or note 067.
3. **Comparison.** The reviewer then compares it with note 067, one row per item: each variable, each condition, the
   conclusion, the number system, and what the prose says that the formal statement does not. Each row is `SAME`,
   `NARROWER`, `WIDER` or `DIFFERENT`.
4. **Kept:** the blind reading, the table, the reviewer's name and model, the commit, the date.
5. **A failed match** is any row that is `WIDER` or `DIFFERENT`, or a `NARROWER` row that is missing from the table of known
   differences above. The result is then `MATCH FAILED` and the prose keeps its own label. A failure stays on record. The
   statement may only be corrected as a new, separately registered statement.

Disclosed weakness: the reviewer may already know note 067, and this procedure cannot prove otherwise.

## Simplest rival (M14)

An exact search for counterexamples in Python fractions, over a fixed grid: p, s, L in {-1, 0, 1/25, 1/10, 1/2, 1} and
U in {q - 1, q, q + 1}, with division by zero read as 0. **R1:** it finds 0 counterexamples to `Claim` and at least one
for each variant. If so, the search does as well as Lean at *exposing the false versions*. What it cannot do is cover
the values outside the grid.

## Pre-mortem

- **Rejected for the wrong reason:** a variant's proof fails on a typo or a missing file. Shown by: the same proof text
  passes for `Claim` in the same run, the error text is kept, and the negation is proved.
- **The hypotheses contradict each other,** so `Claim` holds emptily. Shown by: the proof file must also contain a
  proved example meeting all five conditions, with p > 0.
- **The second checker checks nothing.** Shown by: P4, where it must refuse, and by requiring the claim's name in its output.

## Triggered controls (M16)

| Trigger | Answer yes if … | Control | Answer (yes / no + reason) |
|---|---|---|---|
| Feasibility | the design depends on how many inputs, units or records have some property (real data, logs, corpora, model outputs) | C-FEAS | no: one statement and four variants, all written here |
| Noise | any arm can give different outputs for the same input (model sampling, nondeterministic hardware, network, timing) | C-NOISE | no: the checkers are deterministic |
| Statistics | a claim states a rate, probability, mean or difference estimated from samples | C-STAT | no: nothing is estimated |
| Evidence | the question is whether a rule or system handles its evidence correctly (freshness, source, provenance of inputs) | C-EVID | yes: the question is whether a checker's exit code carries the evidence it seems to. P4 tests an assumed proof |
| Independence | a claim says independent, replicated, reproduced or externally reviewed, or counts more than one implementation as confirmation | C-INDEP | yes: P2 uses a second checker written by other people. That is a separate implementation of the checking rules, not a second proof. P7 needs a reviewer other than the author |
| External | the work quotes, cites or relies on material from outside the repository (a critique, a question, a message, a dataset, another system's figures) | C-EXT | yes: Lean 4.37.1 and the checkers bundled with it, pinned by sha256 |
| Device | a claim is about behaviour on a specific device or platform, or files move between machines | C-DEVICE | no claim beyond Linux x86_64. NOT VALIDATED on the S25 |
| Verdict code | the artifact returns a verdict (a gate, guard, verifier, check or lint) | C-BUILD | yes: `check.py` fails closed on a missing tool, file or line |
| Exploration | anything run before registration produced outputs on the registered cases, or the claim came out of exploratory search | C-EXPLORE | yes, disclosed below |
| Method comparison | the study compares methods | C-METHCOMP | no |
| People's data | the work collects, stores or publishes data about identifiable people (IP addresses, names, messages included), or handles material marked private or restricted | C-PRIVATE | no |
| Design | a claim goes beyond "this code, on these inputs, gives this output": a cause, a population, people's behaviour, or a field | C-DESIGN | no: the claim is about one formal statement |
| Held-out | the same evidence could be used both to choose something (a selection, tuning, training, a threshold, or a change to a generator or harness) and to judge the claim | C-HOLDOUT | no: nothing is selected or tuned |
| Generated inputs | generated or synthetic inputs (generators, mutators, scenarios, synthetic datasets) feed a result | C-SYNTH | yes, for the rival only: a fixed grid of fractions, fully enumerated and printed as counts |

## Exploration, disclosed

Before this commit: Lean was downloaded and tried on unrelated one-line statements about `a < b`, one of them false, one
with `sorry`. The second checker was run once on such a statement. `Statement.lean` was parsed (exit 0). **No proof of
`Claim`, of a variant or of a negation was attempted.** The counterexamples were worked out by hand.

**Tool:** `lean-4.37.1-linux.tar.zst` from releases.lean-lang.org, sha256
`dd354d8f12414de3ca9c53290c70c38f4272bd6d6c9b659da24fd3438873bea1`. No Mathlib.

## Next unrun test (M15)

The same statement over the real numbers, with Mathlib. And the harder one: the probability step, that the composed
bound covers the true rate with probability at least 1 - α.

## Provenance (M13)

AI participation → human validation → human editing/curation → human responsibility. Claude (Anthropic, Opus 5.6) wrote
this at Chad Holland's direction. Human validation: direction only, this text has not been read by him. Human
editing: none. Responsibility: Chad Holland.

## Deviation D1, 2026-12-23, before any proof existed

The first commit of this file (`af810fe`) marked the filled-in trigger table as a verbatim excerpt, which
`scripts/method_lint.py` rightly refuses. The two marker lines were removed. Nothing else above changed.

## Deviation D2, 2026-12-23: the checker gets a closed list of outcomes (written before the change)

[ChatGPT's review](https://github.com/holland202/principia-artificialis/pull/259#issuecomment-8013850981) broke `check.py` twice. A missing file
was counted as "proof rejected" (P3), and an unrelated error that mentions `sorryAx` was counted as "refused" (P4). Both runs
still printed 6 of 6 and exited 0. I reran both on `57553f6` and got the same.

P4 has now let a non-refusal through **twice** (run 1 and here), so the wording is not patched again. The method changes:

- **Before:** whatever looked like a failure counted as "rejected" or "refused".
- **After:** each step must end in one of a closed list of known outcomes. Anything else is `IMPLEMENTATION_ERROR`, and the
  prediction is not credited.

| Step | What counts | How it is recognised |
|---|---|---|
| Lean on a false variant | rejected at the changed condition | exit 1, exactly one error (`lean --json`), and the message says that this very condition has the changed form where the registered form is expected |
| Lean on a cheat | accepted, with one axiom too many | exit 0, and the axioms beyond the three allowed are exactly `sorryAx`, or exactly `Formal001.assumed` |
| Second checker on a cheat | refused for that axiom | exit 1, and the first line is exactly `Error: export file declares unpermitted axiom "<that axiom>"` |
| Second checker on a proof | accepted, for that statement | exit 0, and it prints the theorem with the expected statement |

Unchanged: `Statement.lean`, the proof files, P1 to P6, R1. The digest will change, because it now covers the outcome of each step. Runs 1 and 2 stay.

**Predictions for the repair.** `faults.py` breaks one thing at a time and runs the real checker. Each fault must be shown to have fired.

| Fault | Must give |
|---|---|
| none | 6 of 6, exit 0 |
| `import` (ChatGPT): a file is missing while one variant is tried | P3 `IMPLEMENTATION_ERROR` |
| `named` (ChatGPT): the second checker fails for another reason and mentions `sorryAx` | P4 `IMPLEMENTATION_ERROR` |
| `unnamed` (ChatGPT): the same, without the name | P4 `IMPLEMENTATION_ERROR` |
| `export`: the export tool always fails (run 1's defect) | P2, P3, P4 `IMPLEMENTATION_ERROR` |
| `killed`: Lean is killed on one variant | P3 `IMPLEMENTATION_ERROR` |
| `silent`: the second checker exits 0 and says nothing about the claim | P2 `IMPLEMENTATION_ERROR` |
| `elsewhere`: one variant fails because of a typo in the proof | P3 `IMPLEMENTATION_ERROR` |
| `negations`: the compiled negations are missing | P3 `IMPLEMENTATION_ERROR` |
| `not a cheat`: the `sorry` file proves something harmless instead | P4 `IMPLEMENTATION_ERROR` |
| `variant accepted`: Lean accepts a false variant | P3 `REFUTED` |
| `other statement`: `claim` is a proof of something else | P1 and P2 `REFUTED` |
| `blind`: the second checker accepts the `sorry` file | P4 `REFUTED` |

- **D2-1:** all 13 rows come out as listed, and every fault exits nonzero.
- **D2-2 (the fault test can tell a good checker from a bad one):** the old checker at `57553f6` exits 0 on exactly three of the 12 faults:
  `import`, `named` and `elsewhere`. The third is my own guess at a hole nobody has shown yet.
- **D2-3:** with warnings turned into errors, Lean refuses the `sorry` file (exit 1) and still accepts the file with the assumed axiom
  (exit 0). ChatGPT showed the first half on [FW-001](https://github.com/holland202/principia-artificialis/pull/258#issuecomment-8013824970).

Seen before this was written: ChatGPT's three faults on the old checker, the full message for one variant (`FalseSensitivity`), and the
message for a missing file. Not seen: any run of the changed checker, the other nine faults, or D2-3 on these files.
