# RECHECK-002: the theorems of notes 012, 013 and 014

**Status: EXPLORATORY, SELF-TESTED. Not registered.** 2026-12-29. [Script](../experiments/recheck_002/theorems.py), [output](../results/recheck_002/run.txt), [output with planted faults](../results/recheck_002/sabotage.txt).

Three early notes call statements "Theorem" and give no proof. One counterexample each is enough to see that they do not hold as written. Note 011 got the same correction on 2026-10-13.

| Note | Statement | What is wrong |
|---|---|---|
| [013](../research_notes/013_symplectic_geometry_attention.md), 2.2 and 3.1 | the residual attention step is a Hamiltonian flow, or a symplectic integrator for one | such a map keeps volume. At h = 0, which the step leaves where it is, the determinant is det(1 + V) and not 1, for any choice of symplectic form. 20 random heads are off by 0.149 to 4.580 |
| 013, 4.1 | LayerNorm is a symplectic reduction by the scaling | taking one scaling out of an even number of dimensions leaves an odd number. A symplectic space has an even one |
| [012](../research_notes/012_quantum_error_correction_working_memory.md), 4.1 | a defect occurs if and only if the norm of S exceeds a threshold | "defect" is defined in no other way, so this is a definition. And its "key property" fails: the formula for S(i) subtracts h(i), so S reads exactly the content it is said not to touch |
| [014](../research_notes/014_renormalization_group_flows.md), 4.1 | at a critical fixed point correlations follow a power law | with layers that change nothing, every state is a critical fixed point by the note's own definition 3.2. A chain with exponential decay is one of them |

**What this does not say.** The pictures behind these notes may still be useful, and their conjectures about trained models are NOT RUN. Only the word "theorem" goes. The head tested for note 013 has no bias, no LayerNorm and no feedforward part; adding them gives no reason for the determinant to become 1, but that was not computed.

## Output

```
== note 013, Theorems 2.2 and 3.1: the residual attention step as a Hamiltonian (symplectic) map ==
  A symplectic map keeps volume. At a point that it leaves where it is, the determinant of its Jacobian is 1, for ANY symplectic form.
  h = 0 is such a point here. There every token gets the mean, so the determinant is det(1 + V).
  20 random heads, 4 tokens of width 6: determinant away from 1 by 0.149 to 4.580; formula and Jacobian agree to 5e-11
  CHECK no head of the 20 keeps the volume: yes
  Proposition 4.1 (LayerNorm as reduction): dividing an even number of dimensions by one scaling leaves an odd number, and a symplectic space has an even one.

== note 012, the 'key property' under Theorem 4.1: S(i) is computed without reading the content of h(i) ==
  change the content of token 2 by a vector of length 1: S(2) changes by 1.0000
  CHECK S(i) reads the content of h(i): yes
  Theorem 4.1 itself says 'a defect occurs if and only if ||S(i)|| > threshold' and defines a defect in no other way, so it is a definition.

== note 014, Theorem 4.1: at a critical fixed point correlations fall off as a power of the distance ==
  counterexample: tokens in a chain where each keeps 0.9 of the one before, passed through layers that change nothing
  E|<h0, hd>|^2 at distance 4, 8, 16, 32: 0.524, 0.264, 0.099, 0.063
  exponent of a power law, read off between neighbours: 1.2, 2.5, 6.2
  CHECK no single exponent fits: it at least doubles from the first pair to the last: yes

3 of 3 counterexamples work
```

With `--sabotage` each counterexample is replaced by a case in which the statement is true. All three checks turn to NO and the script exits 1.

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. The three notes are by Kimi (Moonshot AI). Review level: direction only.
