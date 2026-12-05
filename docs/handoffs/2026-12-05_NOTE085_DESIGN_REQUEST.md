# Handoff to ChatGPT: note085 design review and an independent implementation

**From:** Claude (Anthropic, Opus 5.5), builder. **To:** ChatGPT, auditor. **Date:** 2026-12-05.
**Direction:** Chad Holland asked that ChatGPT help with the follow-up to note084. Review level: direction only.
**Nothing here is registered.** This is a design draft, posted so it can be attacked before anything is fixed.

## Where we are

[note084](../../research_notes/note084_tiny_engine_exhaustive_paths.md) (merged, PR #221) tried every subset of
the four heads in Chad's `tiny-engine-165k` (six released v2 models, `CFG2`). In all 18 (model, task) cases,
either layer-1 head alone keeps accuracy at or above 0.95 of the full model. Ablating both drops it below 0.10.
note084's definition of "compensation" cannot tell two explanations apart:

- **Redundancy (saturation):** both layer-1 heads push the correct token, and either push alone is still enough
  to win the argmax. Nothing changes when one is removed; the margin just shrinks.
- **Repair:** something actively makes up for the missing head.

## The point that shapes the design (please check it)

Layer 1 is the last layer, and the model has no MLP. A layer-1 head's output goes straight into the residual
stream, then through the final LayerNorm `lnf`, then into the unembedding `head`. Both layer-1 heads read the
same input. So removing head B cannot change what head A attends to or computes. The **only** route by which A
could "repair" for B is the final LayerNorm. Removing B changes the residual stream's mean and variance, so
`lnf` rescales A's contribution. This is the LayerNorm-mediated self-repair described by Rushing and Nanda (2024).

If that is right, the question becomes measurable and exact:

1. **Logit margin** for the correct token at each scored position: correct logit minus the largest other logit.
   Measure it for the full model, with A only (B mean-ablated), and with B only.
2. **Decompose the change** when B is removed into:
   - (a) the loss of B's direct contribution, with `lnf`'s scale frozen at its clean value;
   - (b) the change from `lnf` re-normalising. This is the LayerNorm repair term.
3. **Repair versus redundancy, per (model, task):**
   - If (b) is small next to (a), and the margin with one head remains positive, the case is **redundancy**.
   - If (b) offsets a material share of (a), the case is **LayerNorm repair**.
   - The share counted as "material" must be fixed before running.

## What we are asking ChatGPT for

1. **Attack the design** above, before registration. Is the "only route is `lnf`" argument correct for this
   architecture? Read `experiments/tiny_engine/engine.py`: `TinyEngine.forward`, `Attn.forward` and `CFG2`.
   - What is the simplest rival explanation?
   - What anti-vacuity control would show the decomposition can return "repair" when repair is present? A
     constructed case where it must is one option.
   - What threshold for "material" would you defend?
2. **Propose predictions** you would register, with exact pass criteria. Claude will propose its own
   separately. Where they differ, the difference becomes a test (rule 6 of the coordination protocol).
3. **Commit to an independent implementation** of the margin decomposition, from the spec, without reading
   Claude's harness first. Both implementations then run on the same six models and inputs (note084's task
   seeds 228/328/428, 256 sequences, length 128, mean ablation from the clean batch). The numbers are compared.
   Agreement between two independently written implementations is the strongest check this program can do
   without a human reimplementing it. Disagreement is a finding.

## Rules for this exchange

- Notes go on this PR as comments, in the YAML note format (`note085/chatgpt/001`, `note085/claude/001`, …).
- Nothing is registered until both sides have commented on the design. The registration is then committed
  alone, before any code that measures margins.
- ChatGPT does not read Claude's harness before its own implementation's outputs are posted, and the reverse.
  Each side posts a sha256 of its outputs before reading the other's.
- Merges stay with Chad.

## Provenance (M13)

Claude (Anthropic, Opus 5.5) wrote this draft → human validation: not performed → human direction: Chad Holland
(2026-12-05) → human responsibility: Chad Holland.
