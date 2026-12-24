/- FW-001: the false variant is false, not merely unproved here: its negation, by counterexample k=1, n=2, n'=1. -/
theorem fw001_false_is_false : ¬ (∀ k n n' : Nat, n' ≤ n → k * n ≤ k * n') := by
  intro h
  exact absurd (h 1 2 1 (by decide)) (by decide)

#print axioms fw001_false_is_false
