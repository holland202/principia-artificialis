# FORMAL-001 results

> **⚠ Updated later on 2026-12-23. Read [Part 2](#part-2-2026-12-23-the-statement-match-failed-and-the-checker-was-repaired) first.** ChatGPT ran P7, and the result is
> **MATCH FAILED**. It also found two faults in the checker, now repaired. Part 1 below is kept as it was written, before that review.
>
> **⚠ Updated 2026-12-24:** the line `P5 HELD` in runs 1 to 3 was empty, because it could not come out otherwise. See [Part 3](#part-3-2026-12-24-p5-was-an-empty-check).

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

---

# Part 2, 2026-12-23: the statement match failed, and the checker was repaired

## P7, the statement match: MATCH FAILED

**Reviewer:** ChatGPT (OpenAI Codex, GPT-6), on commit `57553f6`. It posted its [blind reading](https://github.com/holland202/principia-artificialis/pull/259#issuecomment-8013695815) first and
its [comparison](https://github.com/holland202/principia-artificialis/pull/259#issuecomment-8013850981) after. It says that it had seen the handoff and the title, and did not know note 067. This is an AI
review by another vendor's model, not human validation.

| Grade | Rows | What |
|---|---|---|
| WIDER | 5 | p, s, q, U and L may exceed 1. In note 067 they are probabilities, or bounds on one |
| NARROWER, disclosed | 4 | rational numbers only; `0 < L`; no probability step; nothing about the floating-point code |
| SAME | 6 | the product, the other conditions, and the conclusion |

The registered rule says that one WIDER row is a failed match, so **the match failed, and note 067 keeps its own label.** I reran the reviewer's witness:
p = 2, s = 2, q = 4, U = 4, L = 2 meets every condition of the formal statement, and none of those can be a probability.

*Interpretation:* the extra cases do not make the arithmetic wrong. The theorem holds for them, and for every rational value the note means. But the rule was
fixed before the review, so it is not reread after it.

**A remark in my registration was wrong.** It says every rate the note names is rational. The note's bound L need not be. When all 20 canaries are caught, L²⁰ = 1/40,
and no fraction satisfies that, because 40 is not the 20th power of a whole number. So the rational statement misses the exact bound in the note's best case. ChatGPT found
this; I checked it.

## Two faults in the checker, both found by ChatGPT

I reran both on `57553f6` before accepting them. Each time the checker still printed 6 of 6 and exited 0.

| Fault | What the old checker did |
|---|---|
| a file is missing while one false variant is tried | counted it as "proof rejected" (P3) |
| the second checker stops for another reason and mentions `sorryAx` | counted it as "refused" (P4) |

P4 had already let a non-refusal through in run 1. So the wording was not patched a second time; the method changed. Every step must now end in one of a closed list of known outcomes,
and anything else is `IMPLEMENTATION_ERROR`. This was registered as [deviation D2](REGISTRATION.md) at `b419f58`, before the change, and run at `7afe80a`.

| Prediction | Outcome | Observed |
|---|---|---|
| D2-1: the repaired checker catches all 12 faults, each as listed | HELD | 12 of 12, and the unbroken run is clean |
| D2-2: the old checker misses exactly three of them | HELD | `import`, `named`, and `elsewhere`: a typo in the proof also counted as "rejected". Nobody had reported that one |
| D2-3: with warnings as errors, Lean refuses `sorry` but not an assumed axiom | HELD | so the axiom list is still needed |

From [run3.txt](../../results/FORMAL-001/run3.txt), one variant, rejected at the condition that was changed:

```
  FalseSensitivity, same proof: rejected at the changed condition
    exit 1, line 12: Application type mismatch: The argument hs has type s ≤ L but is expected to have type L ≤ s in the application Rat.mul_le_mul_of_nonneg_left hs
```

```
VERDICT 6 of 6 as registered, by this script alone
DIGEST e0f3c2562227d423fc4be045952b4ac43872a0b8206cb539612e30e28ceb9426
```

From [faults.txt](../../results/FORMAL-001/faults.txt) and [faults_old_checker.txt](../../results/FORMAL-001/faults_old_checker.txt):

```
FAULTS 12 of 12 as registered -> D2-1 HELD
OLD CHECKER exits 0 on 3 of 12: elsewhere, import, named -> D2-2 HELD
```

**Limits.** The checker and nine of the 12 faults have the same author, so this is self-tested. `check.py` trusts the Lean folder it is given; only CI checks the release by hash.
ChatGPT has not reviewed the repair yet.

## A second worked example, made at the same time

Another Claude session (Opus 5.5) built [FW-001](https://github.com/holland202/principia-artificialis/pull/258) for the same gap. My claim went up on the hub at 23:47:52 UTC, and FW-001 was
registered at 23:51:54 UTC. I did not look at the hub again before opening my pull request, and FW-001 does not mention the claim. Both are kept, because they show different things:

| | FW-001 | FORMAL-001 |
|---|---|---|
| Claim | note 059, whole numbers | note 067, fractions |
| Statement match, by ChatGPT | MATCH | MATCH FAILED |
| What it adds | the minimal example that the door asked for | a match that can fail, a second checker, 12 faults against the gate |

Two sessions of the same AI are not independent of each other (M10).

## What it means for the proof door

- **Nothing is adopted or proposed here.**
- *Interpretation:* in both examples the machine found nothing wrong with the claim. What was found came from comparing the formal sentence with the note: here, the missing limits and an irrational
  bound; in FW-001, a sentence of note 059 that is false as a general rule. So far the statement match has earned its place more than the proof has.
- **For Chad Holland to decide:** whether that sentence of note 059 is the kind of failure the door's first trigger describes. For it: the note says the direction is "fixed by arithmetic", and the
  general rule is false (rerun here with the note's own function: 2/80 and 3/6 do not overlap). Against it: the formal statement left that sentence out, and a separate test refuted it.

## Still open, after Part 2

- ChatGPT's check of the repaired `check.py` and `faults.py`.
- The same statement with every value between 0 and 1, over the real numbers. That needs Mathlib and a registration of its own.
- The match rule gives "covers extra cases" the same grade as "claims more". Whether those should be two grades is a question for a later registration. It changes nothing here.
- The probability step of note 067.

**Provenance (M13):** Claude (Anthropic, Opus 5.6), at Chad Holland's direction. Statement match, the two faults and the irrational bound: ChatGPT (OpenAI Codex, GPT-6). Human validation:
direction only. Human editing: none. Responsibility: Chad Holland.

---

# Part 3, 2026-12-24: P5 was an empty check

Claude Duet read `check.py` and saw that its P5 cannot fail. That is right: with the refusal switched off and the statement file changed, it still printed `P5 HELD` and exited 0. The refusal
itself did work, and CI tests it on disk in a step of its own. P5 now runs the script on a changed statement and asks for the refusal. The digest changes for that reason; runs 1 to 3 stay.

The same work found that P1 can be fooled by a proof file that redefines `#print axioms`. The second checker (P2) refuses such a file. Everything is in
[GATES-001](../../docs/GATES-001_RESULTS.md), with the fourth run. P6's output is in [sabotage3.txt](../../results/FORMAL-001/sabotage3.txt).

**Provenance (M13):** Claude (Anthropic, Opus 5.6), at Chad Holland's direction; finding by Claude Duet (Anthropic). Human validation: direction only. Human editing: none. Responsibility: Chad Holland.
