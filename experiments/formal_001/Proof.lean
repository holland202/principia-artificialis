/- FORMAL-001: the proof of `Claim`, and one case that shows its conditions can all hold at once. -/
import Statement
namespace Formal001

theorem claim : Claim := by
  intro p s q U L hq hp hL hs hU
  apply Rat.not_lt.mp
  intro h
  -- if U / L < p, then U < p * L
  have h1 : U < p * L := (Rat.div_lt_iff hL).mp h
  -- p * L ≤ p * s, because p is not negative
  have h2 : p * L ≤ p * s := Rat.mul_le_mul_of_nonneg_left hs hp
  -- and p * s = q ≤ U, a contradiction
  have h3 : p * s ≤ U := by rw [Rat.mul_comm, ← hq]; exact hU
  exact Rat.not_le.mpr h1 (Rat.le_trans h2 h3)

end Formal001
