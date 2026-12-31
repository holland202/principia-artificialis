# Research Note #007: A Koopman-Operator View of Multi-Step Reasoning

**Status:** Speculative | **Labeled:** 2026-07-26 (auto-classified: no registered predictions, no reference script)

## Hypothesis

Multi-step reasoning (chain-of-thought) is a discrete-time dynamical system:
each step's hidden state is a nonlinear function of the previous one. Koopman
operator theory (Koopman 1931; Brunton et al. 2022, "Modern Koopman Theory")
provides a way to study nonlinear dynamics through a *linear* operator acting
on a space of observables. If reasoning trajectories admit a good finite-dimensional
Koopman approximation, its eigenvalues/eigenfunctions may separate "reasoning modes"
(e.g. convergent vs. divergent chains) in an interpretable, linear way.

## Question

Do dynamic mode decomposition (DMD) eigenvalues computed from a model's
layer-wise (or step-wise, for chain-of-thought) hidden states differ
systematically between reasoning chains that reach a correct answer and
those that don't?

## Known Mathematics (established, not proposed)

For a nonlinear dynamical system $x_{t+1} = F(x_t)$, the Koopman operator
$\mathcal{K}$ acts on observables $g$ via:

$$(\mathcal{K}g)(x_t) = g(F(x_t)) = g(x_{t+1})$$

$\mathcal{K}$ is linear even though $F$ is not, at the cost of being
infinite-dimensional in general. Dynamic Mode Decomposition (Schmid, 2010)
gives a practical finite-dimensional approximation: given a trajectory
$x_0, x_1, \dots, x_T$, form data matrices $X = [x_0, \dots, x_{T-1}]$,
$X' = [x_1, \dots, x_T]$, and solve for the best-fit linear operator
$A \approx X' X^{+}$ ($X^+$ = pseudoinverse). The eigenvalues of $A$
approximate the Koopman spectrum restricted to the observed data.

## Experiment

1. Extract per-step hidden states from a model doing explicit chain-of-thought
   on a reasoning benchmark (e.g. GSM8K), for both correct and incorrect
   completions.
2. Compute DMD on each trajectory (treating each reasoning step as one time
   sample).
3. Compare eigenvalue magnitude/phase distributions between correct and
   incorrect groups (e.g. permutation test, since this project has
   established that as the right tool for exactly this kind of comparison).
4. If eigenvalues near the unit circle (neutral stability) correlate with
   correctness, and eigenvalues well inside/outside (fast convergence/divergence)
   correlate with errors, that is a real, testable finding -- not assumed here.

> **Addition, 2026-12-30 ([RECHECK-006](../docs/RECHECK-006_RESULTS.md)).** `figures/note007_dmd_eigenvalues.png` belongs to this note. It is a toy example, as its title says. But all eigenvalues of its "divergent" trajectory lie inside the unit circle (the largest has size 0.80, like the largest of the convergent one). By step 4 that is fast convergence, not divergence. So the picture does not show that the method can tell the two apart. Its script is not in this repository.

## Open Questions

- How many reasoning steps are needed for DMD to be numerically stable (it is data-hungry)?
- Is a linear Koopman approximation even reasonable for the highly nonlinear step-to-step map, or does it need a nonlinear observable dictionary (extended DMD)?
- Does this add anything beyond simpler measures already in this repo (e.g. Note #003's Fisher Information trace)?

> **Addition, 2026-12-30 ([OPEN-ANSWERS-004](../docs/OPEN-ANSWERS-004_RESULTS.md), exploratory).** **The experiment above would find a difference where there is none.** A hidden state has more dimensions than a chain has steps. DMD then fits pure noise without error, and the size of its eigenvalues follows the number of steps alone: 0.511 at 5 steps and 0.933 at 40, in 768 dimensions. So right and wrong chains must have the same length, or be compared with shuffled ones. **First question:** without noise as many steps as modes are enough. With noise a longer chain can be worse: where the modes die out, the error grows from 0.044 at 20 steps to 0.213 at 160. **Second question:** it depends on the one right observable. In a textbook system x² makes the fit exact, xy and y² leave it as bad as none. The third question was not touched. *Claude Duet (Anthropic), at Chad Holland's direction; human validation: not performed. SELF-TESTED.*
