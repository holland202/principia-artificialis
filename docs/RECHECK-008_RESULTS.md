# RECHECK-008: every note read once in full

**Status: EXPLORATORY, SELF-TESTED. Not registered.** 2026-12-30. [Script](../experiments/recheck_008/recheck.py), [output](../results/recheck_008/run.txt), [output with planted faults](../results/recheck_008/sabotage.txt). For note 060: [script](../experiments/recheck_008/p13.py), [output](../results/recheck_008/p13.txt), [with its control broken](../results/recheck_008/p13_sabotage.txt), [the longer runs](../results/recheck_008/p13_registered.txt).

Earlier checks took one question at a time: old formulas, numbers, references, open doors. About 50 of the notes had never been read from the first line to the last. This time all 109 notes and the agenda in `research_notes/` were read, and the two notes in `notes/`. What looked wrong was then computed or looked up before anything was written. 29 documents have a dated addition. Their text stays as it was. Four status lines changed (018, 041, 043 and note060), and each addition quotes the old one word for word.

## Note 060: a registered prediction failed

[Note 060](../research_notes/note060_reachability_denominator.md) counts how many of the 91 places that a mutation test changes are reached at all by a run without arguments. The phone said 25. P13 asked for a rebuilt instrument and the same number, "withdrawn rather than adjusted" otherwise. **P13 is REFUTED: 91 places, 44 reached.**

| Run of `calibrate_governance.py` at `33ad55e`, no arguments unless named | Reached |
|---|---|
| container, no thermometer | 44 |
| simulated 40 °C | 46 |
| simulated 50 °C | 25 |
| `--sweep`, which never reads the temperature | 30, exactly as on the phone |

The program stops before its first cycle at 48 °C or more. So the phone was most likely too hot, and the count belongs to a run that did nothing. The sweep agrees to the last site, so the rebuilt instrument counts like the lost one. The heat itself is an inference: no record of the phone's temperature was found. [Note 059](../research_notes/note059_mutation_score_denominator.md) used the same number for its 12.0%.

**A defect in the program itself**, which lives in `sovereign-suite` and was not touched: after the stop by heat it still prints "Completed 500 cycles" and a verdict, UNHEALTHY with exit code 1, after 0 cycles. A cool run ends with the same verdict and the same code. It should say NOT RUN and use a code of its own.

## Claims that a computation contradicts

| Note | It says | What holds |
|---|---|---|
| [001](../research_notes/001_thermodynamic_crystallization_manifold.md) | a gate waits for a hole in a space without holes; kinetic plus potential energy is the action; heat triggers the collapse through ΔG < 0 | the gate can never act; the action is the difference (0.5697 against 0.4434); ΔG < 0 is met more easily when hot, so it can't be the limit |
| [006](../research_notes/006_quantum_tensor_attention.md) | a count of parameters in which d cancels | 16384, 3328 and 2112 for 2, 5 and 10 cores, not 65536 each time |
| [008](../research_notes/008_falsification_protocol_hallucination.md) | about 300 times shorter | 262 and 1837 times, by its own table |
| [014](../research_notes/014_renormalization_group_flows.md) | a tensor train coarse-grains; a low rank means near a fixed point | an exact one loses nothing; rank 1 can grow 1024 times in 10 layers |
| [018](../research_notes/018_Quantum_Polytope_Explorer.md) | attention sums over paths; the form is a probability; holes in the polytope | the sum is a matrix product; the form grows without limit (9.19, 18.42, 36.84); the space is a ball |
| [021](../research_notes/021_Hyperbolic_Attention_Information_Bottleneck.md) | β is a temperature | it is the inverse of one: 0.0000 bits at β = 0.5 and 2.0000 at 500 |
| [025](../research_notes/025_categorical_tqft_reasoning.md) | the Frobenius identity is about a handle | the handle is another map, and the example can't tell it from a tube |
| [041](../research_notes/041_retrocausal_self_consistency.md) | reasoning sends information back in the graph | a later word changes the earlier ones by exactly 0.0 |
| [042](../research_notes/042_symphony_fractal_thought.md) | the sum settles and repeats itself at every scale | neither (0.9983 with the ratio its code uses) |
| [043](../research_notes/043_topological_quantum_computer_reasoning.md) | heads act as anyons | heads are added; exchanging two leaves no trace |
| [044](../research_notes/044_resonance_codex.md) | ratios near φ are a sign of resonance | one random pair in eight has one (0.1249) |
| [050](../research_notes/050_seasonal_memory_governance.md) | a hot phone forgets more, by a budget on F | with a fixed budget it forgets less (−116.46 at 30 °C, −121.66 at 43 °C) |
| [note025](../research_notes/note025_measurement_and_decision.md) | the measurement form models the output layer; gaining information costs heat | every table of probabilities has that form; erasing costs heat, gaining does not have to |
| [note027](../research_notes/note027_thought_tensor.md) | a quantum rest beside the symmetric and the antisymmetric part | a matrix has no rest; with three indices it is mixed symmetry (40 of 64) |
| [note043](../research_notes/note043_free_energy_of_reasoning.md) | the pasted output of its code | its own formula gives 0.9998 for the printed 0.7333, and 0.0250 for 0.2561 |

## Wording, cross-references and sources

- **Too strong.** "No one else is doing" ([036](../research_notes/036_reasoning_quantum_black_hole.md)): a paper of October 2026 starts from the same comparison. "Thermodynamic depth" ([note033](../research_notes/note033_thermodynamic_depth.md)) has been the name of another measure since 1988.
- **A missing piece.** A path through parameters that do not move ([005](../research_notes/005_geodesic_reasoning_trajectories.md)); objects of the category ([015](../research_notes/015_category_theoretic_compositionality.md)); a distance without its second point ([030](../research_notes/030_quantum_info_geometry_hallucination.md)).
- **Wrong numbers or wrong descriptions of other notes.** [010](../research_notes/010_memory_dynamics_gradient_flow.md), [note039](../research_notes/note039_neural_darwinism.md), [note042](../research_notes/note042_ricci_curvature_collapse.md), [note043](../research_notes/note043_free_energy_of_reasoning.md), [note059](../research_notes/note059_mutation_score_denominator.md), [note061](../research_notes/note061_toc_retrieval_signal.md), [notes/048](../notes/note048_grok_contribution_manifesto.md).
- **Two notes brought together.** [084](../research_notes/note084_tiny_engine_exhaustive_paths.md) asked whether a second head repairs or is redundant. [085](../research_notes/note085_layernorm_offset_backup_heads.md) had measured it and called it "not plain redundancy". By the meanings of note 084 it is redundancy.

## Left alone

- [Note 082](../research_notes/note082_veritas_library.md), Amendment 1: it expected "6 of 7" and printed "7 of 8", because A1-P9 was counted too.
- The archived original of the chrono-geometric note: its equation allows only a state of zero. It is archived, and note 086 replaced it.
- **Status labels.** Fourteen notes say "Draft" but have neither code nor numbered predictions. [METHOD.md](../METHOD.md) calls that "Speculative". They are [009](../research_notes/009_quantum_entanglement_information_manifolds.md), [010](../research_notes/010_memory_dynamics_gradient_flow.md), [011](../research_notes/011_thermodynamic_arrow_reasoning.md), [012](../research_notes/012_quantum_error_correction_working_memory.md), [013](../research_notes/013_symplectic_geometry_attention.md), [014](../research_notes/014_renormalization_group_flows.md), [030](../research_notes/030_quantum_info_geometry_hallucination.md), [034 (Fisher and Bures)](../research_notes/034_fisher_bures_hybrid.md), [note029](../research_notes/note029_veritas_demon.md), [note031](../research_notes/note031_polyphonic_manifolds.md), [note032](../research_notes/note032_curvature_of_reasoning.md), [note033](../research_notes/note033_thermodynamic_depth.md), [note034](../research_notes/note034_memory_manifold.md), [note036](../research_notes/note036_verified_models_drift_ledgers.md). No label was changed for this reason; that is Chad Holland's decision. *Added 2026-12-31: Chad Holland approved the change, and all fourteen now say "Speculative". Each note quotes its old status.*

## What this does not say

One reader read the notes once, and it was an AI. A note without an addition has had no mistake found in it, which is not the same as being right. None of the experiments that the notes propose was run. The computations use small made-up examples: they show that a sentence can't hold as written, not that the idea behind it is worthless.

## Provenance

Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
