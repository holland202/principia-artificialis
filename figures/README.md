# What the pictures show

Every picture in this folder, sorted by what stands behind it. Checked on 2026-12-30 in [RECHECK-006](../docs/RECHECK-006_RESULTS.md) (SELF-TESTED). No picture was changed or removed.

- **RESULT:** drawn from stored data or from numbers that a program here prints.
- **WORKED EXAMPLE:** correct or intended mathematics on made-up input. It says nothing about a real model.
- **DRAWN:** typed formulas, typed lists or random numbers. It shows an idea and is no evidence for it.
- **ART:** made to look good.

⚠ marks a picture that shows something other than its title says.

## RESULT

| Picture | Note | Remark |
|---|---|---|
| `note052_p10_ci_vs_checks.png` | 052 | script here |
| `note079_sim_real_intervals.png` | 079 | script here. The counts are the authors' own |
| `rmtih001_partD_top_value.png` | [RMT-IH-001, part D](../experiments/rmt_ih_001/RESULTS_D.md) | script here, added after the check. Drawn again on 2027-01-01, every pixel came out the same |
| `rmtih001_partE_top_value.png` | [RMT-IH-001, part E](../experiments/rmt_ih_001/RESULTS_E.md) | script here, added after the check |
| `note_labels.png` | all notes | on the front page. Script here (`generate_front_page_figures.py`), added after the check. It counts labels and warnings in NOTES_INDEX.md and says nothing about AI |
| `note044_empty_score.png` | 044 | on the front page. Same script, added after the check. Made-up data |
| `novelty_map.png` | [audit](../docs/NOVELTY_AUDIT_2026-11-10.md) | script here, counts of 2026-11-10 |
| `note040_dividend_corrected.png` | 040 | script here, added after the check. The corrected version of `note040_dividend.png` |
| `note038_dissociation.png` | 038 | no drawing script here. The numbers agree with `scripts/note038_reference.py` |
| `note039_darwinism.png` | 039 | no drawing script here. The numbers agree with `scripts/note039_reference.py` |
| `note046_block_universe.png`, `note047_cloister_chorus.png` | 046, 047 | no drawing script here. The numbers agree with the notes |
| ⚠ `note040_dividend.png` | 040 | shows +0.71, +0.40 and +0.56. Since the correction the program prints +0.78, +0.36 and +0.43. No verdict differs |
| `thermal_relaxation_exp003.png` | [Exp 003](../experiments/exp003_thermal_relaxation.md) | seven readings from the S25 (CONTRIBUTOR REPORTED). The axis says "Peak Temp Exceedance", but the log holds the first temperature seen above the limit, which is neither the peak nor the excess |
| `principia_map.png` | | counts of 2026-07-17, out of date. Its script is not here |

## WORKED EXAMPLE

| Picture | Note | Remark |
|---|---|---|
| `note006_tt_compression.png` | 006 | exact parameter counts. No script here |
| `note008_persistence_control.png` | 008 | two made-up paths. The straight one has two loops and the looping one has one, so the count alone misleads, as the note says. No script here |
| `note026_holevo_bound.png` | 026 | no script here, not calculated again |
| `note027_extractability_budget.png` | 027 | says itself that it is a toy |
| `extractability_budget_scaling.png` | 027 | a typed formula, the conjecture of note 027. The picture doesn't say so |
| `note031_polyphonic_manifold.png` | 031 | says "toy" |
| `note034_memory_manifold.png` | 034 | says "toy". The points are random |
| `note035_entropic_elasticity.png` | 035 | says "toy". The "Goldilocks band" was chosen by hand |
| ⚠ `note007_dmd_eigenvalues.png` | 007 | the "divergent" path shrinks: its largest eigenvalue has size 0.80. No script here |
| ⚠ `note020_wasserstein_vs_fisherrao.png` | 020 | the red line is not the geodesic length. At mean 3 it shows 3, the geodesic is 2.6124. No script here |
| `renormalization_flow_corrected.png` | 023 | fixed points of typed equations, corrected in [RECHECK-003](../docs/RECHECK-003_RESULTS.md) |

## DRAWN

| Picture | Remark |
|---|---|
| ⚠ `reasoning_curvature_graph.png` | **looks like a measurement and is none:** the curve 0.1·x^1.5 plus random noise |
| ⚠ `thermodynamic_engine.png` | not a Carnot cycle, because its "adiabatic" strokes change the entropy. The drawn cycle has an efficiency of 0.5746, printed is 0.62 |
| ⚠ `manifold_topology_6panel.png` | the "geodesics" are not geodesics, one entry of the metric is wrong, two entropy curves pass their own maximum, the "gradient flow" turns as none can, and the point called unstable attracts |
| ⚠ `quantum_frontiers.png` | the circuit for a Bell state ends without entanglement. The "quantum advantage" at 20 qubits comes from a factor of 100 that the legend leaves out. No attention head is in it |
| ⚠ `sim001_thermo_engine.png` | the "hardware ceiling" is only a line and changes nothing |
| ⚠ `renormalization_flow.png` | two fixed points in the wrong place, see the corrected one above |
| ⚠ `note048_grok_values_alignment.png` | compares two typed lists that are the same |
| `note027_thought_tensor_decomp.png` | an analysis of random numbers |
| `entanglement_breathing.gif` | a sine wave. No entropy was calculated |
| `quantum_geodesic_flow.gif` | typed curves, not geodesics |
| `research_dependency_network.png` | links typed by hand, notes 001 to 021 |
| `information_manifold_schematic.png` | one circle and one line |

## ART

`black_hole_reasoning.gif`, `holographic_bulk_emergence.gif`, `thought_tensor_4d_rotation.gif`, `quasar_4d_colorful.gif`, `quasar_bloch_anim.gif`, `quasar_cosmic_ultimate.gif`, `quasar_sci_fi_anim.gif`, `quasar_ultimate_final.gif`, `slc_v12_futuristic.gif`, and the logo: `principia_hero.png`, `principia_hero_animated.webp`, `principia_fetch.svg`.

## From other repositories, NOT CHECKED here

`3d_certificates.gif`, `3d_channel.gif`, `3d_shotnoise.gif`, `bloch_animation.gif` and `qsleuth_case.gif` print results, such as "coverage 0.914 measured". No program or data here stands behind them.

---

To add a picture: check in the script that draws it, say in the picture itself when the input is made up, and add a line here.
