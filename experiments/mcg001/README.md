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

## Run the local inner voice

From the repository root, give the workflow an incoming note and a separately measured integer count. It checks one draft and at most one revision. A release contains only the verified count, with `source: draft` or `source: revision`.

For a local chat server on port 8080, replace `LOCAL_MODEL_ID` with its model identifier.

```bash
python -m experiments.mcg001.stock_reader.inner_voice --model LOCAL_MODEL_ID \
  --incoming "After unloading, I counted four sets on the shelf." --observed 1
```

To run the pinned Qwen model directly on a Linux CPU, install the runtime with Python 3.12. The first run downloads the public checkpoint. Set `HF_HUB_OFFLINE=1` once the checkpoint is cached to run from local files.

```bash
python -m pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install transformers==4.48.3 numpy==1.26.4
python -m experiments.mcg001.stock_reader.inner_voice --cpu-qwen \
  --incoming "After unloading, I counted four sets on the shelf." --observed 1 --trace
```

The reader can add a warning when it finds a possible conflict in a draft the strict parser cannot read. The warning carries no competing number. Use `--rules-only` to bypass the learned reader entirely, or `--trace` to inspect the drafts and hints. A hold returns exit status 1 and a null release. Use `--from-measurement` if you explicitly want a report issued directly from the supplied count after a generator failure or rejected revision. It is labeled `source: measurement`. Missing or invalid observations always withhold.

[Implementation checks and actual CPU runs](../../docs/MCG-001-LOCAL-RESULTS.md)
