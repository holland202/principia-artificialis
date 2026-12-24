/- FW-001 false variant (anti-vacuity, rule 5): "the score cannot rise". Must be rejected. -/
theorem fw001_false (k n n' : Nat) (h : n' ≤ n) : k * n ≤ k * n' := by
  omega
