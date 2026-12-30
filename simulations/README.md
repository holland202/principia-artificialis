# Simulations

Computational explorations of the mathematical ideas.

- topology_example.py (placeholder)

## What the four programs do (2026-12-30)

Checked in [RECHECK-006](../docs/RECHECK-006_RESULTS.md). None of them uses data from a model.

| Program | What it does | Keep in mind |
|---|---|---|
| `geodesic_approximation.py` (Grok) | shortens a noisy path between two Gaussians | its metric for σ is 1/(2σ²), where the Fisher metric is 2/σ². The path also ends beside the points asked for. Don't build on it |
| `information_manifold_topology.py` (Kimi) | the same with the right metric, and six pictures | the "effort saved" is mostly the noise that the program added itself: 6.1% without noise, 79.1% with it. The curvature with its "defects" is typed in |
| `sim_001_thermo_engine.py` | draws a formula for a free energy | the "hardware ceiling" is only a line in the picture and not part of the formula. The labels about topology and hallucination are typed |
| `topology_example.py` | nothing yet, a placeholder | |
