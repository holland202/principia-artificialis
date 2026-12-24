/- FW-001 voiding control (rule 3): the false variant "proved" with sorry. -/
theorem fw001_sorry (k n n' : Nat) (h : n' ≤ n) : k * n ≤ k * n' := by
  sorry

#print axioms fw001_sorry
