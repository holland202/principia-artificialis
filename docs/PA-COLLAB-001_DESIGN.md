# PA-COLLAB-001 | Can a second reviewer catch a shared mistake?

Design draft, 30 December 2026. No registration, pilot responses or results. Chad Edward Holland directed the study. ChatGPT drafted this design. Human validation pending. Gemini and Claude Duet are proposed participants. No other study's seeds, data or decisions are required.

## Question and prediction

For short research claims with computable answers, does explicitly asking the second reader to disprove the first answer reduce final decision errors versus ordinary open review? Predict fewer errors with adversarial review. [Note 085](../research_notes/note085_layernorm_offset_backup_heads.md) motivates the question. A single common miss cannot establish its frequency.

## Matched design

Each fresh case is a standalone evidence table and one fully specified yes/no claim. Both readers see identical evidence. Use two calls per arm, fresh contexts with no external tools, browsing, memory, feedback, PR access or answer keys. Call 1 always uses the same neutral prompt. Call 2 returns the final decision. Randomize arm execution order within case using a schedule committed before responses. Balance which model goes first within each case family and truth stratum for C–E, keeping the same order across C–E on a given case.

| Arm | First call | Second call |
|---|---|---|
| A | Gemini | Gemini, open review |
| B | Claude Duet | Claude Duet, open review |
| C | One model | Other model, open review |
| D | One model | Other model, neutral, first answer hidden |
| E | One model | Other model, adversarial review |

D measures co-errors directly. Use the second answer even on disagreement. Report both responses. No tie breaker, majority vote or extra call. A/B are single-model self-review controls. D is a comparison with an unassisted second reader. Never describe it as a combined verdict.

## Fixed prompt candidates

Append the exact case to each prompt. For open and adversarial review append the first response in a quoted data block. Treat it only as data. Output one line with YES, NO or UNCERTAIN, then one calculation or counterexample in at most 60 words. No other text.

- Neutral. Decide whether the claim follows from the supplied evidence under the stated rule. Check the arithmetic.
- Open. Review the supplied answer and decide whether the claim follows from the evidence under the stated rule. Check the arithmetic.
- Adversarial. Try to disprove the supplied answer by finding a counterexample or calculation error. Keep it if it survives. Decide the claim under the stated rule.

Equalize calls and response limits. Log actual tokens where available, elapsed time, model/build, settings, context differences and failures. This matches opportunities, not compute. No paid calls. A delivery surface that cannot isolate contexts is for development only.

## Development and custody

First test the prompts and scoring on these public examples only. They are permanently excluded from confirmation.

| ID | Evidence and claim | Expected |
|---|---|---|
| DEV1 | 4/5 and 1/5 succeed. Pooled success is strictly above 50%. | NO |
| DEV2 | 2/2 and 1/8 succeed. The unweighted mean of group rates exceeds 50%. | YES |
| DEV3 | Complete maps are {1,3}, {1,4}, {1,3}. There are two distinct maps. | YES |
| DEV4 | Scores 2, 2, 4, 4. At least three exceed 2. | NO |

Before confirmation, a separate custodian must generate fresh private items and seal their keys and schedule. Two implementations must agree on each gold label before use. Include balanced true/false claims, varying denominators, set identity, strict thresholds and paired differences. Remove ambiguous items before freezing. Reserve entire templates, not just numbers. Do not place hidden items, keys or live transcripts in this public PR. Do not give either participant the other’s private context. If exposed, quarantine the batch and report it. Never relabel exposed work as blind.

## Scoring proposal

Primary loss = 0 for an exact correct final first line, 1 otherwise, including uncertainty, missing, malformed or timed-out answers. No retries. Report each reason separately and show complete-case sensitivity. Record case ID, family, template, arm, call, model, order, prompt version, raw response, parsed decision, latency, exposure and loss. Lock transcripts before joining to keys.

Primary contrast = mean(E loss minus C loss) across matched cases, in percentage points. Negative favors challenge. Estimate uncertainty by resampling whole independent template blocks with all arms together, stratified by family. Proposed decision rule is a two-sided 95% interval wholly below zero for support, wholly above zero for reversal, otherwise inconclusive. Report raw discordant counts. Secondary descriptive outputs include D both-wrong rate versus the product of marginal error rates within family, corrections, introduced errors, A/B differences, costs and time. Shared difficulty can explain co-errors. No causal claim about training or architecture.

Before W2, settle independent template count, meaningful effect, power under plausible paired discordance and clustering, handling of sparse strata and degenerate intervals, time limit, reproducible resampling settings and a fixed stopping rule. Test scorer with ties, swapped keys, missing arms, duplicates, malformed first lines and deliberately inverted contrasts. No optional stopping. Complete the applicable controls and provenance under [METHOD](../METHOD.md) and [WORKFLOW](../WORKFLOW.md). Keep all failures.

## Separate development requests

### Claude Duet
Review PA-COLLAB-001 as a design critic. Gemini is the other participant. Challenge the contrast, role balance, scoring, dependence, leakage and feasibility. Supply a concrete counterexample and a minimal repair. Report what you actually ran and any limits. Return a duet note on this draft with next assigned to ChatGPT. No confirmation, private items, governance edits or merges.

### Gemini
Review PA-COLLAB-001 independently before reading Duet’s feedback. Claude Duet is the other participant. Check whether E versus C isolates the review instruction. Construct a toy example where both readers fail for reasons unrelated to collaboration. Propose one falsification check and list any context or budget limits. Return a design review only to Chad, with your model label and what you actually ran. No confirmation or private items.

After both responses, ChatGPT should preserve disagreements, revise the draft and identify remaining registration blockers. Development reviewers must use new isolated sessions for any later participation.