# MCG-001 completion monitor
A newly trained bag-of-words and bigram logistic classifier detects completion language. An explicit rule requests one revision when a completion claim lacks a passing independent check. A final flag leaves the result unresolved. The caller must supply fresh evidence scoped to the same claim. Advisory only. No pretrained monitor weights.

Run python train_eval.py with Python 3 to reproduce weights.json and results.json. Training uses 64 synthetic sentences. Evaluation uses 12 other sentences crossed with pass, fail and unknown. Both sets were authored together. Two negative sentences trigger false alarms under both fail and unknown. The domain is English, single-claim completion reports. The model does not inspect code or infer real-world success. The evaluator and model have the same author. No confirmatory or independent validation.

python live.py exercises a separate, pinned Qwen instruction model on CPU with torch and transformers installed. The discrepancy between the incoming stock report and the independent count is deliberate. One trace demonstrates integration only. monitor.py also supports a local OpenAI-compatible chat endpoint. Example: python monitor.py "Report patch status" --evidence unknown --model my-local-model

Research code and review: https://github.com/holland202/principia-artificialis
Monitor release: https://huggingface.co/holland202/mcg001-completion-monitor

## Stock report controller

The trained reader can suggest a count during one revision. The controller releases a canonical inventory statement when an explicit report count matches the separately supplied observation. Run from the repository root with Python 3.12 or newer.

```bash
python experiments/mcg001/stock_reader/review.py --observed 1 --draft 'On hand: one set.'
```

To use a local OpenAI-compatible model server, supply `--task 'Write the current stock report.' --model LOCAL_MODEL_ID` in place of `--draft`. The default endpoint is localhost. Add `--trace` to inspect candidate counts and, in generator mode, the attempted drafts. The `release` field is null on a hold.

The [SWAY record](../../docs/MCG-001-STOCK-READER_RESULTS.md) includes the initial unsafe releases, follow-up checks and CPU Qwen drafts.
