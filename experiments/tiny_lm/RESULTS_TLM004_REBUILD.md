# TLM-004 rebuild results (run 2026-12-24): the recipe reproduces; the weight bits do not

**Status:** run as registered at `9129564` ([REGISTRATION_TLM004_REBUILD.md](REGISTRATION_TLM004_REBUILD.md)).
SELF-TESTED by Claude, who wrote the code and the scorer. **Q0, Q1, Q3 HELD; Q2 REFUTED.** Publication criteria (Q1 and
Q3) met. Linux container CPU, torch 2.15.0+cpu, tokenizers 0.23.3, Python 3.13.18. S25 NOT VALIDATED.

Raw output: [`results/tiny_lm/004_rebuild/`](../../results/tiny_lm/004_rebuild/) (logs, JSON, generation checks, all 40
samples, shuffled-text scores, weight hashes, scorer output). Weights are not committed here; they go to Hugging Face
as `holland202/tiny-stories-tok-1m`.

## Failures and corrections first

1. **Q2 REFUTED for both seeds.** Weight SHA-256: seed 41 `5620faf4…` (TLM-006 rebuild `b388fcb2…`), seed 42
   `0dcef510…` (TLM-006 `e4f74228…`).
   - **The file name is not the cause.** Re-saving the same tensors under another name changes the hash; re-saving under
     `t41.pt` reproduces `5620faf4…` exactly. Both runs used the name `t41.pt`, so the tensors themselves differ.
   - **Seed 41 is numerically very close:** its training curve, valid bpb (0.8487), shuffled bpb (9.9752, equal to
     TLM-004's) and copied-span rate on seeds 5000–5019 (0.0942, equal to TLM-006's by-product) match to four decimals.
   - **Seed 42 is not bit-close to either earlier run:** step 1000 was 4.185 here, 4.1805 in TLM-006 and 4.1662 in TLM-004.
   - **Likely cause, not tested:** thread count. This run used `THREADS=1` per seed, in parallel, as TLM-004's
     registration describes. TLM-006 used `THREADS=2`, one seed after the other.
2. **Error in the registration, kept as written (M12):** it says "TLM-006 does not record THREADS". TLM-006's
   [retrain record](../../results/tiny_lm/006/retrain/README.md) does: `THREADS=2`. The registration was not edited.
3. **Timing disclosure:** the registration file was written before training started (07:01:30 EST) and committed at
   07:02:01, before the first training output (step 500, about 8.5 minutes later).
4. **Seed 41 copies more than real stories do:** copied-span rate 0.0942 against 0.0782 for real held-out stories.
   Within the registered bound (≤ 0.20), but above the reference.

## Registered verdicts (`score.txt`, verbatim)

```
Q0 HELD
Q1 HELD
Q2 REFUTED
Q3 HELD
bpb {41: 0.8487, 42: 0.8578} | weights {41: '5620faf47154', 42: '0dcef510be8c'}
PUBLISH
```

| ID | Prediction | Seed 41 | Seed 42 | Verdict |
|---|---|---|---|---|
| Q0 | untrained model ≥ 2.5 bpb | 48.9172 | — | HELD |
| Q1 | bpb in [0.8482, 0.8492] / [0.8565, 0.8585] | 0.8487 | 0.8578 | HELD |
| Q2 | weight SHA-256 equal to TLM-006's | differs | differs | REFUTED |
| Q3 | known-word ≥ 0.90 / copied ≤ 0.20 / shuffled ≥ 4.0 | 0.9951 / 0.0942 / 9.9752 | 0.9958 / 0.0630 / 9.8194 | HELD |

Generation checks, verbatim (`runs/t41.gencheck.txt`, `runs/t42.gencheck.txt`):
```
{"words": 2434, "known_word_rate": 0.9951, "spans": 276, "copied_span_rate": 0.0942, "valid_stories_reference": {"words": 3006, "known_word_rate": 1.0, "spans": 358, "copied_span_rate": 0.0782}}
{"words": 2378, "known_word_rate": 0.9958, "spans": 270, "copied_span_rate": 0.063, "valid_stories_reference": {"words": 3006, "known_word_rate": 1.0, "spans": 358, "copied_span_rate": 0.0782}}
```

Scorer anti-vacuity (before the real run, on fake inputs): a seed-41 bpb of 0.8600 gave `Q1 REFUTED`, `DO NOT PUBLISH`,
exit 1; a missing generation file gave exit 1.

## What this supports

- TLM-004's tokens-beat-bytes result now has weights anyone can download, from the same recipe, data and code.
- The recipe's scores are stable across two rebuilds and the original to within 0.0007 bpb (seed 42: 0.8571, 0.8577,
  0.8578).
- It does **not** show bit-level reproducibility, and it is not an independent replication (M10).

## Door (M15)

Unrun: train seed 41 once with `THREADS=2` in this environment. Prediction: weight SHA-256 `b388fcb2…`, equal to
TLM-006's. That would confirm thread count as the cause of Q2's refutation.

## Provenance

Claude (Anthropic, Opus 5.5) registered, ran and scored this rebuild → human validation: not performed → human
editing/curation: direction by Chad Holland, 2026-12-24 → human responsibility: Chad Holland. Review level: direction only.
