/- FORMAL-001: the five conditions of `Claim` can hold together, with p > 0. -/
import Statement
namespace Formal001

theorem not_empty : ∃ p s q U L : Rat,
    q = s * p ∧ 0 < p ∧ 0 < L ∧ L ≤ s ∧ q ≤ U ∧ p ≤ U / L :=
  ⟨1/25, 1/2, 1/50, 1/50, 1/4, by decide +kernel, by decide +kernel, by decide +kernel,
    by decide +kernel, by decide +kernel, by decide +kernel⟩

end Formal001
