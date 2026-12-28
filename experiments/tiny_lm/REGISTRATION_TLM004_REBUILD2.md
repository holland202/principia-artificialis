# TLM-004 rebuild, second run: does the same recipe give the same files? Registration

**Status:** REGISTERED 2026-12-28, before any training step of this run. SELF-TESTED. Direction: Chad Holland
(2026-12-28: the weights were found nowhere, so they are to be made again). Design and code: Claude (Anthropic,
Opus 5.5). Human review level: direction only.

## Why

The 2026-12-24 rebuild ([RESULTS_TLM004_REBUILD.md](RESULTS_TLM004_REBUILD.md)) kept only the SHA-256 of its two
weight files, not the files. On 2026-12-28 nobody had them: not this repository, not Hugging Face (four public
models, none holds a `.pt`; the 4.1 MB file in the story demo Space is TLM-002 seed 22), not Codeberg (two public
repositories, both last changed before TLM-004 was trained on 2026-11-21), not ChatGPT's or Grok's stores, by their own
reports. The original TLM-004 files (`301f2028…`, `8302789e…`) and the TLM-006 retrain (`b388fcb2…`, `e4f74228…`)
are lost too.

## Inputs, checked before registration

- `data/v2_train_200MB.txt` ee5242d9…, `data/v2_valid.txt` 6874bae9…: downloaded again from the pinned TinyStories
  revision `f54c09fd`; both match.
- The six scripts match `results/tiny_lm/006/retrain/scripts_sha256.txt` (6 of 6).
- torch 2.15.0+cpu, tokenizers 0.23.3, numpy 2.5.3, Python 3.13.18, Linux container, 2 CPUs (Intel Xeon @ 2.10 GHz,
  flags include: amx_bf16 amx_int8 amx_tile avx2 avx512_bf16 avx512_bitalg avx512_fp16 avx512_vbmi2 avx512_vnni avx512_vpopcntdq avx512bw avx512cd avx512dq avx512f avx512ifma avx512vbmi avx512vl fma ). The same versions as on 2026-12-24. **The CPU of 2026-12-24 was not recorded.**
- Command, unchanged: `THREADS=1 python3 train_tok.py SEED 6250 runs/tSEED 120 5 4`, seeds 41 and 42 in parallel,
  then `gencheck_tok.py` for each, as on 2026-12-24.

## Predictions

| ID | Prediction | Refuted if |
|---|---|---|
| G0 | Gate: `tok.py` gives `tok1024.json` 03ebdd02… and `data/train_tok1024.u16` 5f28747a… | either differs: nothing is judged |
| R1 | Seed 41's weights have SHA-256 `5620faf4…`, as in `results/tiny_lm/004_rebuild/SHA256SUMS_weights.txt` | differs |
| R2 | Seed 42's weights have SHA-256 `0dcef510…` | differs |
| R3 | `t41.json` and `t42.json` equal the stored ones in every field except `train_seconds` | any other field differs |
| R4 | `t41.gen.json`, `t42.gen.json` and both samples files are byte-identical to the stored ones | any differs |

**What follows.** If R1 and R2 hold, these are the files the 2026-12-24 manifest names, as far as SHA-256 can tell,
and `score_rebuild.py` can for the first time be run on real weights. If either fails, the files are a third
recipe replicate, labelled so, and are not presented as the 2026-12-24 ones.

**Can it fail?** Yes. On 2026-12-24 a change of thread count alone gave other weights (its Q2 REFUTED), and the
TLM-006 retrain did not reproduce TLM-004's original files either. A hash cannot be near: one changed bit gives
another one.

## Pre-mortem

- **Another CPU type** is the most likely cause of a failure: the math libraries pick their code by CPU features, and
  the summation order can change with them. That would not be a defect of the recipe.
- The session can stop the background runs (it happened in TLM-004 and TLM-006). Then start again from scratch.
- `torch.save` writes the file's name into the archive, so the output must again be called `runs/t41.pt` and `runs/t42.pt`.

## What happens to the files

They go to Chad Holland as files. Nothing is uploaded to Hugging Face without his decision.

## Door (unrun)

The one from 2026-12-24: seed 41 once with `THREADS=2`. Prediction: `b388fcb2…`, the TLM-006 retrain's file.

## Provenance

Claude (Anthropic, Opus 5.5) registered and will run and score this → human validation: not performed → human
editing/curation: direction by Chad Holland, 2026-12-28 → human responsibility: Chad Holland. Review level: direction only.
