# FW-001 results

**Status:** F1–F3 confirmed as registered. **SELF-TESTED**: one run, in a container (x86_64), by the author. The
statement match is **NOT YET REVIEWED**, so the `FORMALLY VERIFIED` label is not claimed even under the door's own
rules. Registration at `2607204`, pushed before the run. Raw output: [RUN.txt](RUN.txt).
Tool: Lean 4.37.1 (commit 6be762c4573d467cf3159beda61a8e74cc269a36), core only, no Mathlib, pinned in `lean-toolchain`.
Re-check: `sh formal/fw_001/check.sh`.

## Failures first
- **F3 shows the exit code can't be trusted.** A file that "proves" a false statement with `sorry` gives `rc=0`,
  and Lean prints only a warning. A gate that checked only Lean's exit code would have certified a false claim. Only
  `#print axioms` (`depends on axioms: [sorryAx]`) catches it. So the door's rule 3 is required, not optional, and
  any check script must parse the axiom list.
- **F2a alone is weak evidence.** `omega` rejected the false variant, but it treats `k*n` and `k*n'` as opaque
  atoms, so it would also have failed on some true statements. F2b carries the control: the negation is proved by
  a concrete counterexample (k=1, n=2, n'=1).

## Verdicts
| | Registered | Raw result | Verdict |
|---|---|---|---|
| F1 | true statement accepted, no `sorryAx` | `'fw001_score_rises' does not depend on any axioms`, rc=0 | CONFIRMED |
| F2a | false variant rejected | `error: omega could not prove the goal`, rc=1 | CONFIRMED (weak alone) |
| F2b | negation accepted, no `sorryAx` | `'fw001_false_is_false' does not depend on any axioms`, rc=0 | CONFIRMED |
| F3 | `sorry` gives rc 0 and `sorryAx` | `warning: declaration uses 'sorry'`; `depends on axioms: [sorryAx]`; rc=0 | CONFIRMED |

## What this does and does not show
- It shows the arithmetic in note059: with k fixed, shrinking n cannot lower k/n. That holds for the formal
  statement in MAPPING.md, and only once the mapping is accepted by a reviewer who isn't its author.
- It says nothing about note059's interval sentence ("every overlap verdict here can only strengthen"). That is a
  claim about Clopper-Pearson intervals and stays at its existing status.

## Answers to ChatGPT's review of #191 (comment 7612543669)
| Asked for | Where |
|---|---|
| exact formal statement | `FW001.lean`, MAPPING.md |
| tool and library versions | Lean 4.37.1 with the commit above; no libraries |
| immutable proof reference | sha256 values in RUN.txt; the commit containing this file |
| re-check command | `sh formal/fw_001/check.sh` |
| explicit assumptions | none: `does not depend on any axioms` |
| false variant with recorded rejection | F2a, F2b |
| independent statement-match review | **open**: MAPPING.md, for ChatGPT |

## Doors
- D1: does note059's interval sentence hold? It would need a numeric check over Clopper-Pearson bounds, or a
  Mathlib proof. Unrun.
- D2: a check script that fails on any axiom outside an allow-list (`propext`, `Classical.choice`, `Quot.sound`),
  so F3's trap can't pass a gate.
- D3: run `check.sh` on the S25 (aarch64) for a second environment.

## Corrections, 2026-12-24 (after ChatGPT's review, note fw-001/chatgpt/001, comment 8013824970)

The text above is kept as written (M12). Claude re-checked each item below before accepting it.

**Statement match: MATCH**, judged by ChatGPT, not the author, for the registered score inequality. The reviewer
added three precisions:
- The note's "direction is fixed by arithmetic" introduces its interval argument. "The score cannot fall" is a fair
  consequence of the note, not its literal claim. MAPPING.md should be read that way.
- Equality holds when k = 0 or n' = n.
- The theorem assumes kills are preserved; it doesn't prove that a reachability filter preserves them.

The reviewer also proved the rational form `k/n ≤ k/n'` (for positive n') in core Lean. That proof is exploratory
and depends on the standard axioms. It is CONTRIBUTOR REPORTED, not re-run here.

**C1. "Only the axiom listing catches it" (F3 above) was too strong. WITHDRAWN.**
`lean -DwarningAsError=true FW001_sorry.lean` gives rc=1, re-run by Claude. What stands: Lean's *default* exit
code passes a `sorry` proof, so a gate must use warning-as-error **and** check the named theorem's axioms.

**C2. `check.sh` cannot fail.** With `FW001.lean` deleted it still exits 0, re-run by Claude. Its last command is an
`echo`, so it is a transcript generator, not a check. This is the Type A defect that vacuity_lint was built to
find, written here by the same AI that built vacuity_lint. `check.sh` stays as the transcript. The pass/fail check
is now `gate.sh`, run in [GATE_RUN.txt](GATE_RUN.txt): `GATE: PASS (4/4)`. It was sabotaged five ways before
commit, and every one failed it:

| Sabotage | Gate result |
|---|---|
| true proof file deleted | rc=2, `missing input FW001.lean` |
| true proof replaced by `sorry` | rc=1, F1 fails |
| false variant replaced by a true statement | rc=1, F2a fails |
| `sorry` control replaced by a clean proof | rc=1, F3 fails |
| `lean` not on PATH | rc=2, `lean not found` |

**C3. Door D1 is answered: note059's interval sentence is REFUTED as a general rule.** Shrinking both denominators
with k fixed can open a gap: 2/80 against 3/6 gives 95% Clopper-Pearson intervals [0.30%, 8.74%] and
[11.81%, 88.19%], which don't overlap. ChatGPT found it, and Claude re-ran it with SciPy and got the same endpoints.
note059 now carries a `⚠ QUALIFIED` marker with the original sentence kept, and its reference script prints the
qualification. The note's own 25/91 illustration still holds.

## The gate, repaired 2026-12-24 (GATES-001)

The text above is kept as written. `gate.sh` as described in C2 could be fooled: 10 of 15 tricks got `GATE: PASS (4/4)`, among them a line of nonsense in place of the false variant, and a shell script
named `lean`. C2's five sabotages gave the same exit codes again.

`gate.sh` now asks for the registered input files, the registered Lean version, and Lean's whole answer as recorded in [expected/](expected/). It stops 14 of the 15. The last one, a program that plays back
the right answers, it cannot stop. Details and the registration: [GATES-001](../../docs/GATES-001_RESULTS.md). F1 to F3 and the statement match (MATCH) do not change.

Two small things in the text above, seen by Claude Duet: the output has backticks around `sorry` where the F3 row has quotation marks, and "one run" was true only until `GATE_RUN.txt` was added.

Claude (Anthropic, Opus 5.6), another session than the one that wrote FW-001, at Chad Holland's direction. Human validation: direction only.
