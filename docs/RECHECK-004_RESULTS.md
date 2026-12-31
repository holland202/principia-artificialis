# RECHECK-004: formulas and readings in the whitepapers that do not hold

**Status: EXPLORATORY, SELF-TESTED. Not registered.** 2026-12-29. [Script](../experiments/recheck_004/recheck.py), [output](../results/recheck_004/run.txt), [output with planted faults](../results/recheck_004/sabotage.txt).

The whitepapers call their objects proposals, and say that none has been tested on a model. This check asks something smaller: do the formulas say what the text next to them says? Eleven do not. The papers keep their text, and each has a dated addition.

| Paper | It says | What holds |
|---|---|---|
| [Volume III](../whitepapers/VOLUME_III_QUANTUM_INFORMATION_GEOMETRY.md), [main framework](../whitepapers/PRINCIPIA_ARTIFICIALIS_MAIN_FRAMEWORK.md) | a small norm of the Cognitive Coherence Operator means organized thought | the norm is 0.1273 when one of two hypotheses is 90% sure, and 0.0316 when 1000 are equally likely. The trace of ρ − ρ² orders them rightly (0.1800 and 0.9990) |
| [Volume II](../whitepapers/VOLUME_II_DIFFERENTIAL_GEOMETRY_OF_MEMORY.md), main framework | the Memory Tension Tensor has three parts | for a probability distribution, in its own coordinates, the second derivative of the entropy is the Fisher information with a minus sign. The first and the last part are then one, unless ∇ stands for the covariant derivative of the metric. The text does not say |
| Volume II, section 3 | g = I + λH + μC is a metric | with μ = 0 it is zero at λ = 1 and negative beyond, for the same reason |
| Volume II, section 8 | "Python Reference Implementation" | it does not run. `hessian`, `alpha`, `beta` and `np` are never defined |
| [Volume I, foundations](../whitepapers/VOLUME_I_FOUNDATIONS.md) | the Reasoning Curvature Tensor couples geometry and belief, and is "a genuinely new construct" | its two halves can be taken apart again without loss, so nothing is coupled. The two-index form is known, see below |
| [Volume I, superseded draft](../whitepapers/volume_i_foundations.md), 5.2 | E[log q − log p] = KL − entropy | it is KL alone (1.0412 against −0.3758 in the example) |
| the same, 5.1 | the entropy production is never negative | as written it is −0.7500 for a belief twice as wide as the truth. With ∇ log(q/p) in both places it is +2.2500 |
| the same, 3.2 | a simulation shows regions of extreme negative curvature on the Gaussian family | the curvature of that family is −0.5000 everywhere |
| the same, 4.2 | stops on the way bring the path closer to the shortest one | a stop never shortens the way (0 of 20000). It can only help a path that was longer than need be |
| the same, 6.1 | the formula is the Bures metric | it is the quantum Fisher information, four times the Bures metric |
| [Volume 1](../whitepapers/volume1_foundations_of_artificial_thought.md), section 4 | integrated curvature is small for a direct path | a straight line walked faster and faster gives 2.0000. A circle gives 6.2831, and half of that at half the speed. Only the sideways part, over the speed, measures the bend |

One more, on volume 1, section 5: with an even prior its free energy rises or falls with the entropy alone, so it has no best focus in the middle. The correction of 2026-10-13 already gives the formula for one weighting.

**Prior art for the curvature tensor.** The main framework writes it with two indices, R + λ∇² log p. With λ = −1 that is the Bakry-Émery-Ricci tensor, Ric − Hess(ln φ) for a space with density φ (D. Bakry and M. Émery, "Diffusions hypercontractives", 1985; definition checked in J. Lott, [arXiv:math/0211065](https://arxiv.org/pdf/math/0211065v1), equation 1.1). It has a large theory. That makes the proposal more useful, not less, but it is not new. The sign matters: with positive λ the usual bell curve counts as negatively curved.

**What this does not say.** Nothing here tests the pictures behind the papers. A corrected operator can still turn out to measure nothing about real models. The archived volumes IV to XV were not checked here. They are kept as history, and [RECHECK-005](RECHECK-005_RESULTS.md) looks at them.

[whitepapers/README.md](../whitepapers/README.md) held a stray example entry for a drift ledger and no list of the papers. It now lists them. The old text stands at its end.

With `--sabotage` every block gets one planted fault. All 11 then fail and the script exits 1.

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
