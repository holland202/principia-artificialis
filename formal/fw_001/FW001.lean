/-
FW-001, true statement. Principia note059 ("Sensitivity to P5"): a reachability
correction shrinks the denominator n of a mutation score k/n and leaves k fixed.
Arithmetic part, in cross-multiplied form over Nat: for n' ≤ n, k*n' ≤ k*n,
which for 0 < n' is the same as k/n ≤ k/n' (the score cannot fall).
Core Lean only; no Mathlib. Claude (Anthropic, Opus 5.5), 2026-12-23.
-/
theorem fw001_score_rises (k n n' : Nat) (h : n' ≤ n) : k * n' ≤ k * n :=
  Nat.mul_le_mul (Nat.le_refl k) h

#print axioms fw001_score_rises
