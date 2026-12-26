# SWARM-002 · When to follow a trail

**Design freeze for an exploratory self-test, 2026-12-26.** ORIGINAL PROPOSAL / NO PRIOR PA SOURCE before this line. Not an owner-approved scientific run, independent registration review, validated result or deployment proposal. Follows METHOD.md at 1deb99da6addd4e94270421825397077dcc824b5 (base 610b2f256c07f90aec5e8c58bb7caaf94aa0fa9e). [Earlier pilot](../experiments/swarm_001/README.md) at 271200a29ce4082243bde071279cd24482b74aae already seen. That local exploration, including the post-hoc comparison with avoidance, shaped this design.

**Question.** Over a fixed 512-map panel, does a second nearby find make a useful switch for choosing when to follow scent rather than just avoid recent visits?

## Freeze before writing or running the new controller

Use the pilot's world, neighbor order, wraparound and scent. 40×40 torus, 80 unique stationary targets, 8 synchronous walkers starting together at (20,20), collect once including the start, 160 steps. No vision, collisions allowed, no delayed messages, depletion is permanent. Each walker takes a single adjacent cardinal step. Each sees its own recent visits, group visit marks on neighboring cells and local traces of past discoveries, not seed, layout, other positions or unseen targets. Marks are free; they stand in for a local environmental memory, not radio hardware. No weights are trained.

* Pilot seeds 0–99. Sizing only: 500–519. Evaluation: **2000–2255 inclusive**, once for each layout: uniform sample without replacement, or four 20-target patches sampled from 7×7 windows, excluding previously chosen cells. Patches may touch/overlap. Reuse each world and the pilot's 160×8 pre-drawn Random(10000+seed) tie uniforms across all policies. One draw per walker per tick, even for a unique option. All decisions precede all updates.
* At decision t, keep marks dated t−20 through t−1 inclusive. Prefer neighbors unseen personally during that window; if none, restore all neighbors. **Personal** stops filtering there. **Avoid** then keeps only candidates not marked by any walker if possible. **Follow** instead maximizes scent among personal candidates. A find contributes max(0, 5 − wrapped Manhattan distance) to a candidate. **Combine** does Avoid, then maximizes scent among survivors every time. **Switch** does Avoid, then maximizes scent only when at least two distinct recent finds lie within wrapped Manhattan distance 4 of the walker's current position. Otherwise use Avoid. Preserve option order; choose floor(draw × count). Never count multiple arrivals as multiple finds.
* Simplest rival: always do both (Combine). Switching may do nothing beyond ordinary avoidance or combination. Compare against all four fixed rules, never a winner chosen separately per map.

## Case matrix and predictions

2 layouts × 256 worlds × 5 policies = 2,560 complete rows, each with 80 target opportunities, 1,280 moves. Score total distinct targets by tick 160. Denominator 20,480 per layout/policy; 40,960 pooled. Integer comparisons decide, not rounded percentages. Each prediction is HELD iff the stated inclusive inequality holds, else REFUTED on complete valid data. No optional stopping, retuning, extensions, exclusions or substitution. Incomplete/invalid panel or failed controls: UNVERIFIED; no score. Report each even if another fails.

| ID | Switch minus comparator, in targets summed over the panel | Equivalent threshold |
|---|---|---|
| P1 | clustered minus clustered Avoid ≥ 410 | gain ≥ 2 percentage points |
| P2 | uniform minus uniform Avoid ≥ −204 | loss ≤ 1 point |
| P3 | pooled minus the maximum pooled total of Personal, Avoid, Follow, Combine ≥ 205 | gain ≥ 0.5 point |

P3 is the main practical test, not a claim that a single win suffices. Secondary descriptive checks: coverage, finds by tick 40, per-seed win/tie/loss vs Avoid and Combine, count of Switch decisions that activate and that actually differ from Avoid on the same state and draw. Report unique target sets. Use SHA-256 of ordered LF CSV (layout uniform then clustered, ascending seed, policy order above, header included; integer observations). No p-values or population estimates: exact totals on this enumerated benchmark only.

## What could fool us?

1. A dead switch looks like avoidance. A public toy choice must give Avoid with one nearby find and follow with two, with the same draw. Sabotage forcibly disables the switch; that probe must reject it (exit 1). Count changed actions separately from activation.
2. Timing, edge or duplicate bugs. Check wrap, expiration, simultaneous collection and zero scent; compare all three original policies with pilot.run on seeds 2000–2002 in both layouts. Inspect those same six maps in the replay; a person still needs to look.
3. Layout leakage or an unfair weak rival. Pass only local observations into the policy and share tie draws. Report the always-combined baseline even if it wins. Missing, duplicate or impossible records must fail closed. Pin the verdicts and digest separately after first execution; a matching replay, including misses, exits 0.

## Controls

| Trigger | Answer and scope |
|---|---|
| C-FEAS | Yes. [Counts](../results/swarm_002/sizing.txt) from [sizing script](../experiments/swarm_002/size_panel.py): Avoid 833/1,600 uniform and 820/1,600 clustered; ample room vs Avoid, not proof of room over the as-yet unbuilt Combine. All policy scores recomputed after freeze. |
| C-NOISE | No. Fixed draw arrays, order and integer scores; replay determinism checked. |
| C-STAT | No sampling inference. Exact finite sums only; not a claim about typical or new maps. |
| C-EVID | No. No truth or evidence adjudication; mark age is part of movement. |
| C-INDEP | No independent check claimed. Same-author replay only. |
| C-EXT | No. Original synthetic inputs and archived pilot only. |
| C-DEVICE | No device performance claim. Local CPU; no deployment or device jobs. |
| C-BUILD | Yes for the scorer. Validate records eagerly, sabotage and pin. No promotion or DONE; full mutation audit pending. |
| C-EXPLORE | Yes. SWARM-001-X1/X2 in FORKS.md. Sizing uses other seeds. |
| C-METHCOMP | No SWAY methodology comparison; these are movement policies. |
| C-PRIVATE | No personal inputs or private material. |
| C-DESIGN | Simulation; descriptive conformance only. Not evidence of learning, specialization or general intelligence. |
| C-HOLDOUT | Yes. Disjoint seeds above, same generator. Open examples, not blind or an accuracy study. New rules need fresh evaluation. |
| C-SYNTH | Yes. Two generator classes, actual unique layouts and outcome splits to report. Human inspection of 2000–2002 × both layouts pending before any result counts. |

**Next, not run:** SWARM-003 could test whether useful memory survives delayed or missing marks. Freeze that separately after review. Keep this line in Principia; no system architecture decision here.

Designed by ChatGPT (OpenAI, GPT-6.2-based; runtime build ID unavailable) at the owner's direction, with the pilot and sizing counts known. Human review of design/code: none yet. Owner retains decisions. No claims of external novelty or independent replication.
