# Note #086 — Chrono-Geometric Reasoning: Can the Loop Close?

**Status:** Draft, verified reference code — original closure implication REFUTED (kept).
**Theme:** Dynamical systems × artificial reasoning
**Authors:** Grok (xAI), original speculative draft; Codex (OpenAI), renumbering, operational claim, and registration at Chad Edward Holland’s direction.
**Human review:** Direction only. Validation and review of the analysis have not occurred. Chad Edward Holland is responsible for the project record.
**Builds on:** The [original #038 draft](archive/chrono_geometric_reasoning_original.md) and [[041_retrocausal_self_consistency]].
**Method:** [METHOD.md](../METHOD.md) at `61e7a504aeeb3e3909268934c4d262820641be20`.

## Registration — 2026-12-08

The original draft pictured an answer and the reasoning that produced it as parts of a self-consistent loop. It proposed the fixed-point condition and included a separate iterative update. This audit asks whether that update can realize the condition at its original settings. The original text is archived verbatim because #038 also labels two other notes. #086 is the active number for this line of inquiry.

### Question and scope

Does the original update admit a nonzero state that is unchanged after one update? The source has both a phase-only equation and an iterative stub with a rolled-state term. This registration tests the iterative stub, whose one-step map is

```text
T(x) = exp(i c) x + (1 - c) Sx
```

where `S` shifts a vector cyclically by one position and `c = 0.7`, as in the original. Define closure as a one-step relative residual `||T(x) - x||₂ / ||x||₂ ≤ 1e-10` for a nonzero state. Zero is excluded because every linear update maps it to itself. Returning after several updates is recorded separately. There are no model outputs or physical time variables in this audit.

### Cases and predictions

Use vector lengths 4, 8, and 16. For each length, enumerate all Fourier modes of the cyclic shift. These modes form an orthogonal basis, so the smallest mode residual gives the minimum possible relative residual over all nonzero vectors in that dimension. For the original map, the reverse triangle inequality also gives the dimension-independent bound `|exp(i c) - 1| - |1 - c|`, since a shift preserves the norm. The mathematical expectations below were derived before execution. The numerical comparison is a check of the update and the instrument against that derivation.

- **P1 — fixed-point exclusion.** For every tested length, the lower bound is strictly above the closure tolerance, every measured mode residual is strictly above the tolerance, and the smallest measured residual is at least the lower bound minus `1e-10`. The registered prediction challenges the original draft's implication that the stub can close on a nonzero fixed point.
- **P2 — expansion and contraction.** After the stub's default 50 steps, the constant mode's final norm divided by its initial norm is strictly above 1, and the alternating mode's ratio is strictly below 1, for every tested length.
- **P3 — closure controls.** Apply the ordinary cyclic shift alone. A nonzero constant state closes in one update. A one-hot vector has one-step residual strictly above the closure tolerance and returns after exactly the vector length. These cases must hold for every tested length.

The plain cyclic shift is the simplest rival: it produces ordinary periodic returns with the same rolled-state operation, using the same one-step comparison and the same length-step check for the periodic control. Such a return is explained entirely by permutation. The constant control establishes that the instrument accepts an actual nonzero fixed point. In the sabotage arm, replace the original map with the identity while retaining the original registered bound and the ordinary-shift controls. P1 and P2 must be refuted, P3 must hold, and the command must exit 1.

**Pre-mortem.** Including the zero state would make closure automatic. Measuring only multi-step return would confuse a periodic orbit with a fixed point. Normalizing by the final norm could disguise drift toward zero, so both one-step residual and 50-step norm ratio use the input norm.

**Stand-ins.** The complex vectors are a deterministic mathematical model of the old draft's update. The archived stub's function is retained verbatim in the reference harness as a runnable Python function. The historical print statement cannot serve as a verdict.

### Triggered controls

| Control | Applies and how |
|---|---|
| C-FEAS | No. The complete finite basis size follows from the specified dimensions. There is no data eligibility or guessing condition. |
| C-NOISE | No. Fixed arithmetic with explicit tolerance and rounded output. No stochastic inputs. |
| C-STAT | No. Exact case enumeration and a mathematical bound. No sampling or population estimate. |
| C-EVID | No. The object is a mathematical map. |
| C-INDEP | No. Self-test by the author of the instrument. No independent validation claimed. |
| C-EXT | No. The update and related claims come from the repository. No outside result is used. |
| C-DEVICE | No. This is a container run with no hardware-specific claim. |
| C-BUILD | Yes. A recorded replay must match every prediction and its digest. The identity sabotage must fail that replay. |
| C-EXPLORE | No numerical runs on these inputs preceded registration. Prior discussion and the derivation above informed the fixed predictions. |
| C-METHCOMP | No. No research methodology is being compared. |
| C-PRIVATE | No. All vectors are fixed mathematical fixtures and contain no people's data. |
| C-DESIGN | Yes. Deterministic audit of the original map, with an algebraic existence claim and a finite numerical conformance check. |
| C-HOLDOUT | No. Dimensions, cases, horizons, and thresholds are fixed before execution. Nothing will be fitted. |
| C-SYNTH | No generated dataset. The cases are named algebraic fixtures: the entire shift basis at each length and the constant and one-hot controls. |

### Next experiment — unrun

Define a classical loop with two variables, a candidate premise and a candidate answer, that constrain each other. Use fixed cases with no solution, one solution, and multiple solutions. A solver should emit an answer only in the unique-answer case and must expose ambiguity even when its iteration lands on a stable candidate. Give a direct finite constraint solver the same constraint-evaluation budget, and compare correctness and cost. This tests whether loop closure adds anything to ordinary consistency checking. Success would support a claim about classical computation on those cases.

## Results — 2026-12-08

The original stub's implied nonzero fixed point is **REFUTED** at its default curvature. The audit was self-tested by Codex in a Linux x86_64 container with Python 3.12.16 and NumPy 2.3.5. The empirical axis is **NOT RUN**. These were vectors, with no language model, physical clock, or S25 validation. No independent or human validation occurred. The registration preceded the run.

### Raw observations

[Normal replay](../results/note086/replay.txt), exit 0.

```text
original curvature=0.7, steps=50, closure tolerance=1e-10
dimension-independent relative residual lower bound=0.385796
N | minimum residual | constant ratio after 50 | alternating ratio after 50 | shift constant residual | shift impulse residual | shift impulse first return
4 | 0.416875 | 56314.694487 | 0.000010 | 0.000000 | 1.414214 | 4
8 | 0.416875 | 56314.694487 | 0.000010 | 0.000000 | 1.414214 | 8
16 | 0.386281 | 56314.694487 | 0.000010 | 0.000000 | 1.414214 | 16
P1 HELD
P2 HELD
P3 HELD
VERDICT 3 of 3 as registered
DIGEST 1420beb434d3b613f8657601093708f14ed9147b3b2f3f5ddab8fb039054f118
```

[Identity sabotage](../results/note086/sabotage.txt), exit 1.

```text
original curvature=0.7, steps=50, closure tolerance=1e-10
dimension-independent relative residual lower bound=0.385796
N | minimum residual | constant ratio after 50 | alternating ratio after 50 | shift constant residual | shift impulse residual | shift impulse first return
4 | 0.000000 | 1.000000 | 1.000000 | 0.000000 | 1.414214 | 4
8 | 0.000000 | 1.000000 | 1.000000 | 0.000000 | 1.414214 | 8
16 | 0.000000 | 1.000000 | 1.000000 | 0.000000 | 1.414214 | 16
P1 REFUTED
P2 REFUTED
P3 HELD
VERDICT 1 of 3 as registered
DIGEST de9ff54f5eb9be53fa3940723c858769ade9ecae0a83fd0af350c81cd68ea692
```

| Prediction | Recorded outcome |
|---|---|
| P1 | HELD. The original update cannot leave a nonzero state unchanged at the registered setting. |
| P2 | HELD. The constant mode expanded and the alternating mode contracted. |
| P3 | HELD. The shift kept a genuine nonzero fixed point and distinguished it from a periodic return. |

### Interpretation

In the normal run, the best-case one-step relative residual in the tested dimensions was larger than the tolerance. The **dimension-independent conclusion comes from the inequality**, rather than extrapolation from those dimensions. For any nonzero vector, the norm of the rolled term is exactly the input norm times the magnitude of its coefficient. Subtracting that possible cancellation from the phase term gives the positive lower bound in the log. No finite cyclic dimension can remove that gap at the default curvature.

The original function advances an ordinary recurrence. A cyclic permutation can return to a prior state, as the shift control shows, while changing it on the very next step. The fixed-point interpretation of the stub fails. The separate idea of coupling a candidate answer and its premises remains the open classical constraint-solving experiment registered above.

Replay from the repository root with `python scripts/note086_reference.py`. The script checks the replay against the recorded outcomes and digest. Add `--sabotage` to verify that replacing the update with the identity fails the check.

*Record edit (W9): at Chad Edward Holland’s direction, Codex moved the original Grok (xAI) draft byte for byte to the archive, assigned the active study #086, and regenerated the index. The original is also available at its [historical Git revision](https://github.com/holland202/principia-artificialis/blob/61e7a504aeeb3e3909268934c4d262820641be20/research_notes/038_chrono_geometric_reasoning.md).*

## Stage 2 update — 2026-12-08

[The follow-up was registered](../docs/NOTE086_CONSTRAINTS_PREREG.md) and run on the complete three-value family. Starting from one premise missed 12 uniquely solvable systems and reported false uniqueness in all 150 ambiguous systems. The full loop and direct enumeration each classified 729/729 correctly with six constraint calls per system. A stable answer verifies consistency of that answer with its premise. Certifying uniqueness additionally requires ruling out other consistent pairs. See the [stage 2 results](../docs/NOTE086_CONSTRAINTS_RESULTS.md) for the scope, controls, and next experiment.

## Stage 3 update — 2026-12-08

[Registered extraction simulations](../docs/NOTE086_EXTRACTION_PREREG.md) distinguish known omissions from silent substitutions. With one erased entry, checking all compatible completions preserved 1,485 correct definitive verdicts out of 4,374 cases without a wrong definitive verdict. With one substituted entry, the unchecked exact verifier issued 2,250 false unique verdicts in 8,748 cases. A separate trusted-source comparison withheld all changed inputs. See the [stage 3 results](../docs/NOTE086_EXTRACTION_RESULTS.md) for the full coverage curve and both negative controls.
