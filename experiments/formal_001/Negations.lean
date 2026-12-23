/- FORMAL-001: each false variant is refuted by its registered counterexample. -/
import Statement
namespace Formal001

theorem not_FalseSensitivity : ¬ FalseSensitivity := fun h =>
  absurd (h (1/25) (1/10) (1/250) (1/250) 1 (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel)) (by decide +kernel)

theorem not_FalseZeroL : ¬ FalseZeroL := fun h =>
  absurd (h (1/25) 1 (1/25) 1 0 (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel)) (by decide +kernel)

theorem not_FalseNegativeRate : ¬ FalseNegativeRate := fun h =>
  absurd (h (-1) 1 (-1) (-1) (1/2) (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel)) (by decide +kernel)

theorem not_FalseUpper : ¬ FalseUpper := fun h =>
  absurd (h (1/25) 1 (1/25) 0 1 (by decide +kernel) (by decide +kernel) (by decide +kernel)
    (by decide +kernel) (by decide +kernel)) (by decide +kernel)

end Formal001
