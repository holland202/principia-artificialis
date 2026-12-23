# FORMAL-001 results

**Run 2026-12-23**, container (Linux x86_64), Lean 4.37.1. NOT VALIDATED on the S25. Registration: `af810fe`, with
deviation D1 at `4f38c48`, both before any proof existed. **6 of 6 as registered on the second run. P7, the statement
match by someone else, is NOT RUN.** The proof door stays unadopted.

## What went wrong, first

1. **My gate passed a check that never ran.** In the [first run](../../results/FORMAL-001/run1_instrument_error.txt) the
   second checker did not start, because its export tool looks for `lean` on the PATH and did not find it. P2 and P3 came
   out REFUTED for that reason. **P4 came out HELD, and should not have:** the gate read "exit code missing" as "refused".
   A refusal now counts only if the checker ran and named the axiom it refuses. Outcome of the first run: `IMPLEMENTATION_ERROR`.
2. **The check was repaired after its results were seen.** The change is in `5f35ce1`. The statements, the proof and the
   predictions did not change between the runs.
3. **The proof's first draft was rejected** (a library lemma I named does not exist). It was repaired before the first
   recorded run. That draft was not kept as a file.
4. **D1:** the registration first carried a wrong excerpt marker.
5. **The simplest rival did as well at exposing the false versions.** See R1.
6. **One author.** Claude wrote the statement, the proof, the false variants and the gate. Self-tested.

## Outcomes

| Prediction | Outcome | Observed |
|---|---|---|
| P1 accepted by Lean | HELD | exit 0; axioms `Classical.choice`, `Quot.sound`, `propext`; the five conditions can hold together with p > 0 |
| P2 second checker | HELD | exit 0, and it prints the theorem's name back |
| P3 four false variants | HELD | same proof rejected for each, and each negation accepted by both checkers |
| P4 exit code is not enough | HELD on run 2 | `sorry` and an assumed axiom both leave Lean with exit 0; both gates refuse them by name |
| P5 statement cannot drift | HELD | a changed `Statement.lean` is refused before any proof is checked |
| P6 sabotage | HELD | exit 1, P1 and P2 REFUTED |
| P7 statement match by someone else | **NOT RUN** | waits for a reviewer |
| R1 the rival | HELD | see the counts below |

From [run2.txt](../../results/FORMAL-001/run2.txt):

```
The rival, exact search on the grid: [cases meeting the conditions, counterexamples]
  Claim: [100, 0]
  FalseSensitivity: [180, 60]
  FalseZeroL: [150, 40]
  FalseNegativeRate: [40, 6]
  FalseUpper: [100, 50]
VERDICT 6 of 6 as registered (P6 is --sabotage, P7 not run)
DIGEST f8696670b1869d0db809a00cb23bbe75f6ea307c540ea940d5c33a3c2e604f05
```

## What it shows, and what it does not

- **Mathematical:** PASS, for the formal statement only: rational numbers, `0 ≤ p` and `0 < L` written out.
- **Implementation:** PASS, self-tested, for `check.py` on this machine.
- **Empirical:** NOT RUN. Nothing is said about note 067's simulation, its floating-point code, or any real evaluator.
- **Not covered:** the probability half of note 067's argument. Its label does not change.
- **Is it worth having?** For a claim this small, a grid search over fractions found every false version too. The proof
  adds coverage of all rational values, not a new finding. No M18 trigger was met: the note's claim did not turn out false. Its
  sentence leaves out `0 ≤ p`, which the note supplies by calling p a probability.

**What this adds to the door:** Lean's exit code alone is not evidence. A re-check command has to read the axioms, and it has to
tell "refused" from "did not run".

## Re-check it

```
python experiments/formal_001/check.py --lean-home /path/to/lean-4.37.1-linux
```

The Lean release and its sha256 are in the [registration](REGISTRATION.md). CI does the same from a fresh download, and runs
the sabotage and a changed statement.

## Still open

- P7: the statement match, by the procedure in the registration.
- The same statement over the real numbers, with Mathlib.
- The probability step, that the composed bound covers the true rate with probability at least 1 - α.

## Provenance (M13)

AI participation → human validation → human editing/curation → human responsibility. Claude (Anthropic, Opus 5.6), at Chad
Holland's direction. Human validation: direction only. Human editing: none. Responsibility: Chad Holland.
