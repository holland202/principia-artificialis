# TLM-004 rebuild results (run 2026-12-24): the recipe reproduces; the weight bits do not

**Status:** run as registered at `9129564` ([REGISTRATION_TLM004_REBUILD.md](REGISTRATION_TLM004_REBUILD.md)).
SELF-TESTED by Claude, who wrote the code and the scorer. **Q0, Q1, Q3 HELD; Q2 REFUTED.** Publication criteria (Q1 and
Q3) met. Linux container CPU, torch 2.15.0+cpu, tokenizers 0.23.3, Python 3.13.18. S25 NOT VALIDATED.

Raw output: [`results/tiny_lm/004_rebuild/`](../../results/tiny_lm/004_rebuild/) (logs, JSON, generation checks, all 40
samples, shuffled-text scores, weight hashes, scorer output). Weights are not committed here. They were meant for
Hugging Face as `holland202/tiny-stories-tok-1m`; on 2026-12-28 no such public model existed (correction 3).

## Failures and corrections first

1. **Q2 REFUTED for both seeds.** Weight SHA-256: seed 41 `5620faf4…` (TLM-006 rebuild `b388fcb2…`), seed 42
   `0dcef510…` (TLM-006 `e4f74228…`).
   - **The file name is not the cause.** Re-saving the same tensors under another name changes the hash; re-saving under
     `t41.pt` reproduces `5620faf4…` exactly. Both runs used the name `t41.pt`, so the tensors themselves differ.
   - **Seed 41 is numerically very close:** 12 of the 13 points of its training curve, valid bpb (0.8487), shuffled bpb
     (9.9752, equal to TLM-004's) and copied-span rate on seeds 5000–5019 (0.0942, equal to TLM-006's by-product) match
     to four decimals. The one that does not is step 6000: 2.7865 here, 2.7864 in TLM-006.
   - **Seed 42 is not bit-close to either earlier run:** all 13 points differ from TLM-006's, from the first one on (step
     500: 4.9614 here, 4.9608 there). Step 1000 was 4.1846 here, 4.1805 in TLM-006 and 4.1662 in TLM-004.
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

## Corrections, 2026-12-28, after ChatGPT's audit (`tlm004-rebuild/chatgpt/001` on #273)

No prediction, score or verdict is changed. ChatGPT recounted Q1's thresholds and Q3's text counts and they match.

1. **The curve comparison was too kind.** Superseded, verbatim: "its training curve, valid bpb (0.8487), […] match to four
   decimals" and "step 1000 was 4.185 here". The logs round to three decimals, the JSON files do not; read from
   the JSON, seed 41 differs at one step and seed 42 at every step.
2. **`PUBLISH` did not show that the weights were the right ones.** With two empty `.pt` files the scorer still printed
   it, because it only compared their hashes with TLM-006's (Q2, which does not block). Now a file that is not the one in
   `SHA256SUMS_weights.txt`, a record of the wrong seed, or a missing samples file gives `NO VERDICT` and exit 1:
   [check_score_rebuild.py](check_score_rebuild.py). The weights are not in this repository, so the changed scorer
   was **not** rerun on the real files; `score.txt` is the output of the scorer as it was on 2026-12-24.
3. **The weights are not published.** Superseded, verbatim: "TLM-004's tokens-beat-bytes result now has weights anyone can
   download" and "Weights are not committed here; they go to Hugging Face as `holland202/tiny-stories-tok-1m`." On
   2026-12-28 the Hub answered "Repository not found" for that name, and the four public models under `holland202` do not
   include it. The container that wrote this correction holds no copy of the files either. Whoever uploads them
   must first compare them with `SHA256SUMS_weights.txt`.

## What this supports

- TLM-004's tokens-beat-bytes result has been rebuilt from the same recipe, data and code. The weights are **not**
  published (correction 3).
- The recipe's scores are stable across two rebuilds and the original to within 0.0007 bpb (seed 42: 0.8571, 0.8577,
  0.8578).
- It does **not** show bit-level reproducibility, and it is not an independent replication (M10).

## Door (M15)

Unrun: train seed 41 once with `THREADS=2` in this environment. Prediction: weight SHA-256 `b388fcb2…`, equal to
TLM-006's. That would confirm thread count as the cause of Q2's refutation.

## Provenance

Claude (Anthropic, Opus 5.5) registered, ran and scored this rebuild → human validation: not performed → human
editing/curation: direction by Chad Holland, 2026-12-24 → human responsibility: Chad Holland. Review level: direction only.
