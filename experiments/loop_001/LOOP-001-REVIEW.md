# LOOP-001 review of plan v1

**Hold the study.** The proposed controls can reject a correct scorer. The model, tokenizer, noise and time budget still need evidence on the target phone. This review predates the [reported build](BUILD.md). The review is a proposal, with the original files preserved in `input/`.

## What would change the interpretation?

1. **Preference among letters can look high even when the model barely favors any letter.** In two constructed distributions the best letter gets 90% after normalization. The four letters together get 99% in one case and 0.1% in the other. Keep both numbers. A browser reply alone cannot supply this measurement.
2. **The model can change its mind and still be wrong.** If A is correct, a switch from B at 90% to C at 50% contributes −40 percentage points to P3. That is valid for the proposed paired-question endpoint. Report how often the answer changes, with a separate descriptive summary for unchanged wrong answers. Keep both groups in the primary analysis. A valid title is “When Dory misses the same question at one and four loops, how does its preference for its chosen letter change?”
3. **A random control can look like a success.** The intentionally selected synthetic shuffle in `dev/counterexamples.py` gives a mean of −8.25 points with a bootstrap interval of [−13.50, −2.75]. This illustrates possibility only. An all-A strategy with a 50% A key also scores 50% after every key shuffle. Replace single-shuffle vetoes with checks whose answers follow from the construction. Keep random shuffles as diagnostics.
4. **This is an extension.** [Ni et al.](https://arxiv.org/abs/2612.36998) elicited confidence from a different model. These four next-token scores measure a different quantity. The averages in [NVIDIA's paper](https://arxiv.org/abs/2612.47240) span multiple benchmarks. They provide no phone accuracy baseline for this checkpoint. Keep [LOOP-FLIPS-001](https://github.com/holland202/principia-artificialis/pull/295) separate.

## What to specify before registration

- Pin the [NVIDIA repository](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-NVFP4-GGUF/tree/c79ffdd62924c4dd80f1dd3bb3533280125e1920), `NVIDIA-Nemotron-Labs-Dory2.0-4B-NVFP4.gguf`, 4,640,014,912 bytes. Expected SHA-256 from the plan and repository pointer is `aaead52ec3c5552a924b49994b89ed8b94c36cdec750f08582c03bc1a4551715`. The actual bytes still require verification on the phone.
- Pin the [recommended llama.cpp fork](https://github.com/shan18/llama.cpp/tree/98738892f86939ae07284cf42bee617f5e3fa748), CPU only, six threads, context 4,096, `last_loop` and thinking disabled. Verify both override log lines and the [effective layer count](https://github.com/shan18/llama.cpp/blob/98738892f86939ae07284cf42bee617f5e3fa748/src/models/dory2.cpp) at every depth. Capture compiler, binary digest, model digest and original device output. Investigate noise before freezing any tolerance. A fake backend only checks wiring.
- Use [cais/mmlu](https://huggingface.co/datasets/cais/mmlu/tree/c30699e8356da336a370243923dbaf21066bb9fe/all), configuration `all`. Sort by SHA-256 of unmodified UTF-8 question text and break ties by original zero-based row index within split. Map gold indices 0–3 to A–D. Count duplicates, validation/test overlap, answer balance and overlength items before locking. Keep feasibility output to counts. Freeze eligibility, deduplication rules and selected row digests before scoring. Never silently truncate, drop a failed item or replace it after observing the answer.
- Freeze the exact rendered prompt, including spaces, punctuation and assistant prefix. The probe proposes `<think></think>`, newline, `Answer:` and one of ` A`, ` B`, ` C`, ` D`. Verify each suffix adds exactly one distinct token without changing earlier tokens. Reset state per item. Fail closed on missing or nonfinite scores. Use all four raw next-token logits before sampling. Normalize stably by subtracting the largest logit before exponentiation. Record the individual logits, winner, tie flag and total A–D mass against the entire vocabulary. Resolve exact ties by A–D order if accepted before lock.
- Use 20 validation items for timing only, at all four depths. Record total setup time separately from per-item time. Include a fresh four-depth repeat of the first 20 selected test items and all reloads in the budget. Freeze a deterministic formula and any thermal reserve before the pilot. Select the largest of 600, 400, 200 projected to fit 10,800 seconds. If none fits, stop. Commit the chosen size and row-order digest before any test inference. Keep incomplete runs as incomplete.
- For P0 specify the exact equality fields for the blind repeat, for example answer IDs, option token IDs and original float32 logit bits across all four depths. Exclude elapsed time. Require all 20 repeats and at least 45% correct at one loop. A failed gate withholds every downstream verdict. Never add repeat rows to the main denominator.

## Suggested score definitions

Let aₖ be accuracy and cᵢₖ the winning probability conditional on the four options for question i at k loops. Use proportions internally. The sign conventions below resolve ambiguities in v1. They await review.

| Item | Proposed contrast | Direction under v1 |
|---|---|---|
| P1 | a₄ − a₁ | Lower limit above 0 |
| P2 | (a₂ − a₁) − (a₄ − a₂) | Lower limit above 0 |
| P3 primary | Mean of cᵢ₄ − cᵢ₁ on items wrong at both | Upper limit below 0 with at least 40 pairs. Fewer than 40 is undecided |
| P4 | Same contrast on items right at both | Entire interval strictly inside (−0.03, +0.03). Define a minimum before lock |
| P5 | Absolute difference of mean confidence and accuracy at 4, minus that absolute difference at 1 | Upper limit below 0. This summary can conceal opposite errors in subgroups |

For paired intervals preserve all four depths in each resampled item. For P3 and P4 resample the respective fixed subset of pairs. Use 10,000 draws and predefine the random algorithm, seed, quantile rule and empty-set handling. Recompute both absolute gaps inside each P5 draw. Separate evidence against a prediction from an inconclusive interval.

**Statistical decision still open.** Treat P3 as the sole primary endpoint. A deterministic hash ordering defines a reproducible benchmark slice. It supplies no random-sampling guarantee by itself. For a descriptive report limit conclusions to those rows and label the intervals as resampling sensitivity. For a population claim justify a sampling design and register a valid fixed-horizon test, its assumptions and error threshold under C-STAT. Report its exact p-value or e-value. A sign test answers a different question from mean change. Keep P1, P2, P4 and P5 descriptive unless a multiplicity policy is registered. Leave P6 for a separate study.

## Controls and handoff

| Check | Expected behavior |
|---|---|
| Identical endpoint scores on eligible pairs | P3 difference equals 0 |
| Exchange depths 1 and 4, with answers and scores together | Same paired set, negated P3 |
| Cycle each gold label through all four positions including its original | Exactly one hit per question across the four keys |
| Wrong→right or right→wrong items | Excluded from both fixed subsets |
| 39 and 40 paired errors | 39 is undecided. 40 permits estimation |
| Missing arm, duplicate item-depth, invalid letter, mismatched digest or failed P0 | Withhold a verdict and keep diagnostic output |

Review the [method](https://github.com/holland202/principia-artificialis/blob/main/METHOD.md), [controls](https://github.com/holland202/principia-artificialis/blob/main/CONTROLS.md) and [workflow](https://github.com/holland202/principia-artificialis/blob/main/WORKFLOW.md) in force at lock. Include the applicable control table, simplest rival, fixed outcomes and scorer mutation evidence. No promotion follows from these fixtures. Suggested future registration path is `docs/LOOP-001_PREREG.md`. Neither a registration nor a final approval has been made.

Prepared December 31, 2026 by ChatGPT (OpenAI GPT-6) at Chad Edward Holland’s direction. Human direction only. Human validation and editing pending. Chad retains release responsibility. Gemini review and Claude’s study implementation remain outstanding.
