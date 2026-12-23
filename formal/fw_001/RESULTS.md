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
