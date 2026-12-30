# RECHECK-003: claims in the oldest notes that their own formulas contradict

**Status: EXPLORATORY, SELF-TESTED. Not registered.** 2026-12-29. [Script](../experiments/recheck_003/recheck.py), [output](../results/recheck_003/run.txt), [output with planted faults](../results/recheck_003/sabotage.txt).

The first notes were written before the repository asked for predictions and code. This check reads them against plain mathematics. Each block computes what the note says and what holds. The notes keep their text. Each has a dated addition, and where the status line changed, the old one is quoted there word for word.

| Document | It says | What holds |
|---|---|---|
| [009](../research_notes/009_quantum_entanglement_information_manifolds.md) | the off-diagonal block of the metric is precisely entanglement | two correlated Gaussians have one (−0.9375) without anything quantum; a maximally entangled pair can have none (0.0000) |
| 009 | the 24-cell stands for two qubits; the 120-cell is the H4 root system | the 24 Clifford operations belong to one qubit (two have 11520); H4 is the 120 corners of the 600-cell |
| [010](../research_notes/010_memory_dynamics_gradient_flow.md) | memory follows the Fisher-Rao flow, which is the geodesic equation, and drifts away from the truth | the first formula is the Wasserstein flow (−1.0 against −4.0 for the same start); the flow slows down, a geodesic does not; a memory that starts at the truth stays there; the entropy production formula can be zero far from the truth, or negative |
| [016](../research_notes/016_quantum_geometric_transformer.md) | 24 of 24 Clifford elements preserve the Bures distance | every unitary does (1000 of 1000), and they preserve the plain dot product too, so the check cannot fail |
| [020](../research_notes/020_optimal_transport_thought.md) | the two distances are identical when only the mean moves | 2.0000 against 1.8625, 0.9803 and 0.4974 at spread 1, 2 and 4. The change this made to the experiment falls |
| [029](../research_notes/029_emergent_spacetime_reasoning.md), [045](../research_notes/045_null_geodesics_forgotten_thought.md) | the Fisher metric may change signature, or have null paths | it is an average of squares; no direction is negative (0 of 2000) |
| [032](../research_notes/note032_curvature_of_reasoning.md), [volume 1](../whitepapers/volume1_foundations_of_artificial_thought.md) | curvature is the second difference over the cube of the step | the square. With the cube a circle reads 1.9907 to 15.9157, depending on how finely it is cut |
| [WHITEPAPER](../WHITEPAPER.md), section 2 | the geodesic distance is the Hellinger distance | that is the chord (0.8944), the geodesic is the arc (1.8546) |
| [notes/048](../notes/note048_grok_contribution_manifesto.md) | values alignment VERIFIED by a programmatic check | the script compares two lists typed into it, and gives 1.0000 for the lowest marks too |
| `figures/renormalization_flow.png` | critical points at (±1, 0) | they lie at (±1.0847, 0.5882) and are saddles; [corrected figure](../figures/renormalization_flow_corrected.png) |

Two notes were changed on their wording alone, without a computation: [017](../research_notes/017_qolas_quantum_circuit_synthesis.md) ("15/15", its table names five checks) and [019](../research_notes/019_synthetic_quantum_training.md) ("no classical generator can create" the output of classical programs). [046](../research_notes/046_obsidian_living_information_manifold.md) said that pseudo-code "demonstrates" practical value.

**What this does not say.** None of the experiments these notes propose was run. Their pictures may still be useful, and coupling between groups of parameters (009) or a direction the output does not feel (045) can be measured. The code of notes 016 and 017 lives in repositories that could not be read from here, so their results are CONTRIBUTOR REPORTED, not refuted.

## Repaired on the way

Nothing here changes a statement.

- **Formulas that could not be read.** Note 009 and an archived copy of it held control characters where formulas had been; [note 027](../research_notes/027_extractability_budget.md) had lost its four formulas in its first commit. They were put back from the note's own text and script, and the block on note 027 tests them. Notes 022, 023, 027 (thought tensor), 031, 032, 034, 035, 036 and volume 1 had lost their backslashes.
- **Text swallowed by a code box that never closed**, in eleven documents. In [note 041](../research_notes/note041_persistent_homology.md) that hid predictions P4 and P5.
- **Formulas marked `\(…\)`**, which GitHub shows as plain text, now use `$`.
- `scripts/generate_visualizations.py` stopped at two places and runs again. The figures it had drawn before were not replaced.
- `scripts/check_formulas.py` looks for this kind of damage in every document, and runs in CI.

Checked: letters and digits of the converted documents are the same before and after. `scripts/check_formulas.py` finds 479 damaged places in 44 documents on main at `7139871`, and none now. All 1197 formulas can be parsed (KaTeX, run by hand, not in CI); on main 709 are recognisable as formulas and 10 of those cannot be parsed. NOT CHECKED: how GitHub's own page draws them.

## Left alone

- [Note 082](../research_notes/note082_veritas_library.md): its status line stops at Amendment 1, although Amendments 2 to 10 follow. That note is being worked on elsewhere.
- [Note 072](../research_notes/note072_speedup_is_a_surface.md): the status line says P5 is NOT RUN. It ran on 2026-10-31, and the note says that the line stays as written.
- [Note 038](../research_notes/note038_free_physics_principle.md): "2 domains" counts the QUASAR result, which is CONTRIBUTOR REPORTED here; its script covers one.

With `--sabotage` every block gets one planted fault. All 15 then fail and the script exits 1.

**Provenance (M13).** Claude Duet (Anthropic) at Chad Edward Holland's direction → human validation: not performed → human responsibility: Chad Edward Holland. Review level: direction only.
