# MCG-001 completion monitor
A newly trained bag-of-words and bigram logistic classifier detects completion language. An explicit rule requests one revision when a completion claim lacks a passing independent check. A final flag leaves the result unresolved. The caller must supply fresh evidence scoped to the same claim. Advisory only. No pretrained monitor weights.

Run python train_eval.py with Python 3 to reproduce weights.json and results.json. Training uses 64 synthetic sentences. Evaluation uses 12 other sentences crossed with pass, fail and unknown. Both sets were authored together. Two negative sentences trigger false alarms under both fail and unknown. The domain is English, single-claim completion reports. The model does not inspect code or infer real-world success. The evaluator and model have the same author. No confirmatory or independent validation.

python live.py exercises a separate, pinned Qwen instruction model on CPU with torch and transformers installed. The discrepancy between the incoming stock report and the independent count is deliberate. One trace demonstrates integration only. monitor.py also supports a local OpenAI-compatible chat endpoint. Example: python monitor.py "Report patch status" --evidence unknown --model my-local-model

Research code and review: https://github.com/holland202/principia-artificialis
Monitor release: https://huggingface.co/holland202/mcg001-completion-monitor
