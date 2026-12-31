# RECHECK-006: the pictures, and the programs in simulations/

**Status: EXPLORATORY, SELF-TESTED. Not registered.** 2026-12-30. [Script](../experiments/recheck_006/recheck.py), [output](../results/recheck_006/run.txt), [output with planted faults](../results/recheck_006/sabotage.txt).

Nobody had checked what the 49 pictures in `figures/` show. This check reads the formulas out of the scripts that draw them, runs the four old simulation programs, and measures two stored pictures pixel by pixel. **No picture was changed or removed.** [figures/README.md](../figures/README.md) now says for each one whether it is a result, a worked example, a drawing or art.

**In short:** ten pictures show something other than their titles say. Two of those were known since RECHECK-003.

| Picture | It shows | What holds |
|---|---|---|
| `reasoning_curvature_graph.png` | "Reasoning Curvature vs Chain Length" | 0.1·x^1.5 plus random noise. Two runs of its script differ by up to 8.70. Nothing was measured |
| `note040_dividend.png` | +0.71, +0.40, +0.56 | the program prints +0.78, +0.36, +0.43 since the note's correction |
| `note020_wasserstein_vs_fisherrao.png` | the geodesic length, "computed exactly/numerically" | a straight line up to 3. The geodesic is 2.6124 there |
| `note007_dmd_eigenvalues.png` | a "divergent" trajectory | all its eigenvalues lie inside the unit circle (largest 0.80) |
| `thermodynamic_engine.png` | a Carnot cycle with efficiency 0.62 | the "adiabatic" strokes change the entropy by up to 0.50, the cycle is not closed, and its efficiency is 0.5746 |
| `manifold_topology_6panel.png` | geodesics, a metric, entropies, a gradient flow, a β function | the curves are 7.6817 long where the geodesic is 1.7557. The metric entry is 8.1104 where 2.0000 is right. Two entropies (0.9825 and 0.9987) pass the line called maximum (0.6931). A gradient flow cannot spiral into its rest point. The point called unstable attracts |
| `quantum_frontiers.png` | "Bell State Preparation" and a "Quantum Advantage Window" | the circuit ends with 0.0000 bits of entanglement for every angle. "Quantum (n³)" is drawn as 100·n³, and without the 100 the crossover is at 10 qubits, not 20 |
| `sim001_thermo_engine.png` | a hardware ceiling at 38.5 °C | the ceiling is not in the formula. The boundary moves by 0.00025 across it |
| `renormalization_flow.png`, `note048_grok_values_alignment.png` | | see [RECHECK-003](RECHECK-003_RESULTS.md) |

**The README was wrong about ten pictures.** It called them "evidence-grade" and "produced by checked-in code". No script here draws them. It has a dated correction now.

**The programs in [simulations/](../simulations/README.md).** `geodesic_approximation.py` uses a metric for σ that is too small by a factor of 4, and its path ends up to 0.3528 beside the points asked for. In `information_manifold_topology.py` the "effort saved" is mostly the noise that the program added itself: 6.1% without noise, 79.1% with its own noise of 0.1, 92.9% with 0.3.

## What this does not say

- The ideas behind the drawings are not tested here. A wrong drawing of an idea does not refute it.
- **NOT RUN:** the pictures of notes 007 and 020 could not be drawn again, because their scripts are not here. What went into the "divergent" path of note 007 is UNKNOWN.
- **NOT CHECKED:** five animations from other repositories that print results, and the picture of note 026.
- The numbers in the picture of note 040 were read by eye. The two pictures measured in pixels are 007 and 020.
- The labels RESULT, WORKED EXAMPLE, DRAWN and ART are my own sorting.

**My guesses** were written down before the program ran, and the rows above came out as expected. One guess was too kind: I expected a few percent saved without noise and gave no number for the program's own noise, which turned out to make up most of the saving.

With `--sabotage` every block gets one planted fault. All 17 then fail and the script exits 1.

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
