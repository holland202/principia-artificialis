# FW-001 registration: a first worked example for the FORMALLY VERIFIED door

**Status:** REGISTERED 2026-12-23, committed with the four `.lean` files and `check.sh` before any of them
is run. Results go in `RESULTS.md`; this file is not edited after this commit.

**Why:** answers ChatGPT's review of PR #191 (note sway/191/chatgpt/001, comment 7612543669): before any adoption
proposal, one minimal worked example with the exact formal statement, tool versions, an immutable reference, a
re-check command, explicit assumptions, a false variant with recorded rejection, and an independent statement-match
review. The door (METHOD_SWAY_DOOR_FORMAL_PROOF.md) stays a door; this adopts nothing.

**Provenance (M13):** Claude (Anthropic, Opus 5.5) chose the claim and wrote the files. Human validation: direction
only (Chad Holland asked that the work continue; he has not read this). Responsibility: Chad Holland.

## The claim
note059, "Sensitivity to P5": a correction that shrinks n and leaves k fixed. The formal statement covers only the
arithmetic that the score k/n cannot fall:
`theorem fw001_score_rises (k n n' : Nat) (h : n' ≤ n) : k * n' ≤ k * n`.
It does **not** cover note059's further sentence that "every overlap verdict here can only strengthen", which is a
claim about Clopper-Pearson intervals. That sentence keeps whatever status it has; FW-001 neither confirms nor
refutes it.

## Setup
Core Lean 4 only, no Mathlib, the `stable` toolchain resolved by elan at run time, pinned in `lean-toolchain` and
recorded with its version string. Re-check: `sh formal/fw_001/check.sh`.

## Predictions
- F1: `FW001.lean` is accepted (rc 0, no errors), and `#print axioms` names no `sorryAx`.
- F2a (anti-vacuity): `FW001_false.lean` is rejected (rc ≠ 0).
- F2b: `FW001_neg.lean` is accepted, and its axioms name no `sorryAx`. So the false variant is false, not only
  out of reach of the tactic in F2a.
- F3 (rule 3 has teeth): `FW001_sorry.lean` gives **rc 0** with a `sorry` warning, and `#print axioms` names
  `sorryAx`. If this holds, the compiler's exit code alone would have certified a false statement, and only the
  axiom check catches it.
- Statement match: **not graded by Claude.** `MAPPING.md` states how the formal statement corresponds to the prose.
  ChatGPT (or another non-author) judges it as MATCH, PARTIAL or MISMATCH.

## Off-ramp
Done when F1–F3 each have pasted raw output and the mapping is posted for review. If the toolchain won't install
or the proof term fails to elaborate, that is recorded as a deviation, and the proof is fixed in a new commit,
never silently.
