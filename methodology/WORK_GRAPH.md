# Work graphs in SWAY

**Status:** Optional execution guidance for [W3–W7](../WORKFLOW.md), drafted 2026-12-09. Its effect on research outcomes remains untested.

A multi-stage task can finish with a correct calculation over the wrong input. A work graph records which artifact flows into each step, what check qualifies that artifact, and where the evidence lives. Use one when a result crosses a meaningful handoff, such as source → extraction or extraction → solver. A table in the existing registration, run record, or pull request is enough.

## Set up the handoffs

Record the outcome, scope, stopping condition, and budget with the registration or build plan. For a comparison, record the current baseline before changing the candidate. A stage row lists its prerequisite, versioned input, produced artifact, acceptance check, and the path to the check result. Add a separate row when a different check could overturn the conclusion.

| Stage | Prerequisite and input | Output | Acceptance check | Verdict and evidence |
|---|---|---|---|---|
| `<stage>` | `<prior stage, path and revision or digest>` | `<output path>` | `<command or inspection, criterion and negative control>` | `<outcome, raw evidence path, next action if unresolved>` |

Use an existing deterministic checker for work it can decide. When an upstream step can alter the meaning of the data, check the handoff against separately controlled evidence. A schema check can establish that a record is well formed. A source check can establish whether it matches the source. A downstream solver's pass describes the input it received. Use the registered outcome vocabulary and record missing evidence as `UNRESOLVED` where it prevents a decision. See [M3, M9, and M10](../METHOD.md) and [C-EVID](../CONTROLS.md).

## Iterate and resume

- When testing an improvement, vary one factor within the registered comparison. Use development cases to choose a candidate and the sealed holdout or fresh run for confirmation. Score under the registered budget and criteria. Keep attempts, reversions, ties, and crashes traceable under [M12, M14, C-EXPLORE and C-HOLDOUT](../METHOD.md). For systems that can abstain, track wrong definitive answers alongside correct definitive answers and abstentions so a change in coverage is visible.
- When a check fails, return the failed stage, raw evidence, and scope of the repair. Rerun affected downstream checks if their inputs or checker changed. Reuse prior results when the artifact and checker identities still match. Continue authorized work on independent paths. Parallel work fits when the paths are independent and have distinct write ownership.
- At a stopping point, leave a short handoff with the last completed stage, artifact revisions or digests, unresolved items, and the next runnable check. If a limit is reached first, record which checks are still open. Keep the raw verdict in the ordinary results record ([W6](../WORKFLOW.md)).

## Example from Note #086

The simulated source contained `f=(0,1,2)` and `g=(0,1,0)`, which permits multiple solutions. A silent substitution changed `g(1)` to zero. The extracted record still looked complete, and the exact solver returned `UNIQUE(0)` for that record. The separately supplied source comparison withheld the result. These checks answer different questions at adjacent stages.

| Handoff | Evidence to carry forward |
|---|---|
| Source → extraction | Original record identity, extracted entries, and the separate comparison outcome. The changed-entry fixture exercises this boundary. |
| Extraction → solver | Exact record used, solver output, and the decision for the original source from the oracle. The completeness-only sabotage exercises the misleading pass. |

[Recorded fixture and replay](https://github.com/holland202/principia-artificialis/blob/9cb08f861733c0aea19cc1f82a93a375cbf4c895/docs/NOTE086_EXTRACTION_RESULTS.md)

## Candidate evaluation

Compare ordinary SWAY handoffs with this worksheet under the same fixed effort budget. Freeze the cases and scoring before either arm runs. Include a complete-looking substitution and a missing artifact. Score whether the next reviewer identifies the first invalid handoff and can resume from the recorded evidence. Treat any improvement as an open method claim until measured.

## Sources and provenance

- The owner-supplied graph-prompt graphic motivated explicit prerequisites, checks at handoffs, scoped retry, and resumable records. Its footer credits the adaptation separately and points to Karpathy's autoresearch. Verbatim source excerpt: “Missing evidence stays visible as "unresolved".” Supplied graphic SHA-256: `2470d4417dff63130c2a70bfb2a71e110355bf52bb32579bd3da9d507afccd5b`.
- Karpathy's pinned instructions show a baseline, a fixed training budget, score-based selection, and a log of kept, discarded, and crashed attempts. SWAY's existing holdout and append-only provisions govern confirmation and the experiment record. [Pinned autoresearch instructions](https://github.com/karpathy/autoresearch/blob/228791fb499afffb54b46200aca536f79142f117/program.md) · [Prior intake](../references/intake_2026-11-13_karpathy_research_tools.md)
- **Participation:** Codex (OpenAI, GPT-6 family) read the sources and wrote the worksheet at Chad Edward Holland’s direction. Human review: direction only. Technical validation of the workflow's effect is pending. Human editing and curation: Chad supplied the source and scope. Responsibility: Chad Edward Holland.
