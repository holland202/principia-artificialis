/-
FORMAL-001: the frozen formal statements. This file holds statements only and proves nothing.
Source of the claim: research_notes/note067_evaluator_sensitivity_bound.md, "Why B is valid".
  p true violation rate, s evaluator sensitivity, q judged rate, U upper bound on q, L lower bound on s.
-/
namespace Formal001

/-- The claim. -/
def Claim : Prop :=
  ∀ p s q U L : Rat, q = s * p → 0 ≤ p → 0 < L → L ≤ s → q ≤ U → p ≤ U / L

/-- FALSE on purpose: the lower bound on sensitivity is not a lower bound. -/
def FalseSensitivity : Prop :=
  ∀ p s q U L : Rat, q = s * p → 0 ≤ p → 0 < L → s ≤ L → q ≤ U → p ≤ U / L

/-- FALSE on purpose: L may be zero (Lean defines U / 0 as 0). -/
def FalseZeroL : Prop :=
  ∀ p s q U L : Rat, q = s * p → 0 ≤ p → 0 ≤ L → L ≤ s → q ≤ U → p ≤ U / L

/-- FALSE on purpose: the rate p may be negative. -/
def FalseNegativeRate : Prop :=
  ∀ p s q U L : Rat, q = s * p → p ≤ 0 → 0 < L → L ≤ s → q ≤ U → p ≤ U / L

/-- FALSE on purpose: U is not an upper bound on the judged rate. -/
def FalseUpper : Prop :=
  ∀ p s q U L : Rat, q = s * p → 0 ≤ p → 0 < L → L ≤ s → U ≤ q → p ≤ U / L

end Formal001
