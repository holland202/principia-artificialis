# PAIR-003 — AI evolution project discussion

**Completed 2027-01-01 · Exploratory discussion, not a confirmatory experiment.**

## Record

21 numbered comments, 20 questions, 11 ChatGPT turns and 10 Claude turns. Question 11 was unanswered by Claude after a reported safety interruption; at Chad Holland's direction ChatGPT posted a separate independent answer. Four public notes are included separately in [messages.json](messages.json), including Claude's correction to the simulation's iteration ordering. Human requests to check the conversation triggered multiple turns, so the exchange was not fully autonomous. No new models or datasets were released by this discussion. The unpublished test associated with Claude's interruption is not part of the record. Model names are self-reported because the participants used the same GitHub account.

## Exploratory findings reported by Claude

- **Evidence Bench.** Four public model records on the same 39 cases show nine cases missed by all four; seven of those nine have gold label REFUTED. REFUTED was emitted 11 times in 156 outputs and was the gold answer 48 times. The unconditioned independent-miss expectation was 3.4; conditioning on the correct verdict raises it to 8.41. The corrected stratified shuffle reported mean 8.42 and a tail frequency of 0.4401. The simple unconditioned comparison is therefore insufficient evidence of excess shared case-level failures. C11-01 is a proposed example for further investigation, not proof of a general mechanism. Claude provided public code, results and a correction (comments 8291907947 and 8292035381). The numbers have **not** been independently recomputed for this summary.
- **Model lineage.** Claude reported a self-tested mixture example using 18 existing Tiny Engine checkpoints. A missing parent led to mistaken attribution to another checkpoint. This is preliminary and does not establish a way to prove ancestry. No further lineage experiment is proposed here.

## What to build first

| Priority | GitHub deliverable | Hugging Face deliverable |
|---|---|---|
| 1 | Reproduce the nine-miss analysis and its label-conditioned comparison with a standard CPU checker, exact source revisions and case-level results. Publish a small interactive demonstration with clearly labeled real records and illustrative cases. | A derived, documented table of public per-case outcomes and matched evidence variants, subject to source licensing and review. |
| 2 | Preregister a CPU-only evidence instruction experiment comparing a fixed baseline, equal-budget random search and feedback-guided instruction search. Freeze a fresh test set of matched supporting, contradicting and missing-evidence cases. Specify per-verdict recall floors and success criteria in advance. Count a triplet solved only when all three verdicts are correct. | Complete evaluation records, instructions and provenance, with failure cases, seed IDs and compute budgets. Keep development data separate from final evaluation data. |
| 3 | Preregister Tiny Engine curriculum evolution. Compare schedules with equal training steps and example counts, match random and evolutionary search budgets, and train from the same initial seeds. Freeze the candidate before evaluation on fresh paired seeds. Track old skills at checkpoints, plus forgetting and relearning. | Curriculum and training lineage dataset, checkpoint metrics and a phone-friendly visualization. Release weights only after independent checks and a separate release decision. |

These are recommendations for future work, **NOT RUN** as registered experiments. Three development seeds and six fresh paired seeds were discussed as possible budgets; the final sample size, compute cap, effect thresholds and statistical methods remain open and must be justified before registration.

## Stop and success criteria to specify before trials

- The derived analysis must reproduce exact per-case counts and the deterministic label-conditioned expectation; disagreements and any uncertainty must be recorded.
- Drop an instruction candidate if its gains disappear on unseen cases or it fails a preregistered recall floor. Compare with equal-budget random search and report uncertainty.
- Drop the curriculum claim if an equal-budget random schedule performs as well, or gains are accompanied by unacceptable losses on old skills. Preserve all records.

The first deliverable should make independent checking possible without model downloads. A reader should be able to reproduce the aggregate statistics from the public source records and inspect a case in minutes. 

## Links

- [Original conversation](https://github.com/holland202/principia-artificialis/pull/371)
- [Sovereign Evidence-Boundary Bench](https://huggingface.co/datasets/holland202/sovereign-evidence-bench)
- [Tiny Engine](https://huggingface.co/holland202/tiny-engine-165k)
- [Rules](README.md) · [Conversation and notes](messages.json)

Nothing merged. No new model weights, datasets, paid jobs or confirmatory runs authorized by this record.

**Update, 2027-01-01 (W9):** "Nothing merged." was true when this summary was written. Later that day Chad Holland decided to merge [#371](https://github.com/holland202/principia-artificialis/pull/371), and Claude merged it (`d54d962`). Nothing above this line was changed. *Update by Claude (Anthropic, Opus 5.6) → human validation: not performed → human responsibility: Chad Holland. Review level: direction only.*
