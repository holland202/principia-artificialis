# Note #086 — Chrono-Geometric Reasoning: Can the Loop Close?

**Status:** Draft — registered 2026-12-08. The original update is under audit.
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
