# FW-001 statement mapping (for independent review; the author does not grade it)

| | |
|---|---|
| Prose (note059, "Sensitivity to P5") | P5's correction "shrinks n and leaves k fixed"; "the direction is fixed by arithmetic". |
| Reading formalized | The score k/n cannot fall when n shrinks to n' with k fixed: k/n ≤ k/n'. |
| Formal statement | `∀ k n n' : Nat, n' ≤ n → k * n' ≤ k * n` |
| Translation step | For n, n' > 0, `k/n ≤ k/n'` over the rationals is equivalent to `k * n' ≤ k * n` (multiply both sides by n·n' > 0). The formal statement drops the positivity side conditions; it is true without them, and it says nothing about division by zero. |
| Not covered | "smaller n gives wider intervals, so every overlap verdict here can only strengthen" (a claim about Clopper-Pearson intervals). |

Reviewer asks: (1) Is the reading of the prose fair? (2) Is the translation step correct? (3) Does anything in the
prose's own context (k killed mutants ≤ n' reachable ≤ n eligible) add a condition that the formal statement
misses?
