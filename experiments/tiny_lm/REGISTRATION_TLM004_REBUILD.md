# TLM-004 rebuild for publication: registration (written before training)

**Status:** REGISTERED 2026-12-24, before any training step. SELF-TESTED. Direction: Chad Holland (2026-12-24, live
chat). Design and code: Claude (Anthropic, Opus 5.5). Human review level: direction only.

## Why
TLM-004's weights were never committed and no copy was found (TLM-006 retrain record). The plan is to rebuild the
recipe and publish the weights on Hugging Face, labelled RECIPE REPLICATE, not as TLM-004's own models.

## Inputs, checked before registration
- `data/v2_train_200MB.txt` ee5242d9…, `data/v2_valid.txt` 6874bae9…: match the pinned values.
- `tok1024.json` rebuilt 03ebdd02… (byte-identical to `results/tiny_lm/004/tok1024.json`);
  `data/train_tok1024.u16` 5f28747a… (matches TLM-006).
- Scripts unchanged (all match `results/tiny_lm/006/retrain/scripts_sha256.txt`).
- torch 2.15.0+cpu, tokenizers 0.23.3, Linux container, 2 CPUs. Same versions as the TLM-006 retrain.
- Command: `THREADS=1 python3 train_tok.py SEED 6250 runs/tSEED 120 5 4`, seeds 41 and 42 in parallel.

## Predictions
| ID | Prediction | Refuted if |
|---|---|---|
| Q0 | Anti-vacuity: an untrained model of the same shape scores ≥ 2.5 bpb on the common evaluator | < 2.5 |
| Q1 | Recipe reproduces: seed 41 valid bpb in [0.8482, 0.8492]; seed 42 in [0.8565, 0.8585] | either outside |
| Q2 | Same environment, same bits: weight SHA-256 equals TLM-006's retrain (41 b388fcb2…, 42 e4f74228…) | either differs |
| Q3 | TLM-004's P2–P4 hold for both seeds: known-word ≥ 0.90, copied-span ≤ 0.20, shuffled bpb ≥ 4.0 | any fails |

Q2 is sharper than needed for publication; a refutation is recorded, not hidden, and does not block publishing.

## Off-ramp
If Q1 or Q3 fails, nothing is published and the failure is written up. Two hours of compute; no third attempt.

## Pre-mortem
- The session could stop the background runs (it happened in TLM-004 and TLM-006). Then rerun from scratch; keep logs.
- A thread-count difference changes floating-point order. TLM-006 does not record THREADS; if Q2 fails, that is the
  first suspect, not a defect.
- Publishing the wrong file: the upload is checked by SHA-256 after download from the Hub.
