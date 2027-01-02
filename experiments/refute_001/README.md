# REFUTE-001: programs

Results: [docs/REFUTE-001_RESULTS.md](../../docs/REFUTE-001_RESULTS.md). Registration: [docs/REFUTE-001_PREREG.md](../../docs/REFUTE-001_PREREG.md).

**To count again,** Python 3 is enough: `python3 judge.py`, and `--selftest`, `--sabotage`, `mutants.py`, `tests.py`, `clean.py`, `more.py`.

**To ask the models again,** you need about 7 GB of downloads, 8 GB of memory and two hours on two processor cores:

1. The engine: [llama.cpp](https://github.com/ggml-org/llama.cpp) at commit `bed0a85`, built with `cmake -B build -DCMAKE_BUILD_TYPE=Release -DLLAMA_CURL=OFF` and `cmake --build build --target llama-server`.
2. Four public model files in one folder. Their checksums are in the manifests in [results/refute_001/answers/](../../results/refute_001/answers/).

   | File | From Hugging Face |
   |---|---|
   | `LFM2.5-1.2B-Instruct-Q4_K_M.gguf` | `LiquidAI/LFM2.5-1.2B-Instruct-GGUF` |
   | `qwen2.5-1.5b-instruct-q4_k_m.gguf` | `Qwen/Qwen2.5-1.5B-Instruct-GGUF` |
   | `Qwen_Qwen3.5-2B-Q4_K_M.gguf` | `bartowski/Qwen_Qwen3.5-2B-GGUF` |
   | `Qwen_Qwen3.5-4B-Q4_K_M.gguf` | `bartowski/Qwen_Qwen3.5-4B-GGUF` |

3. `test.jsonl` and `dev.jsonl` from `tals/vitaminc`, revision `be6febb`. `sets.py` refuses any other version.
4. Move the folders `answers/` and `bench39/` in `results/refute_001/` out of the way, because finished questions are skipped. Then `./run.sh MODELS_DIR PATH_TO_LLAMA_SERVER VITAMINC_DIR`.

To look at the texts of a set yourself, for example sets 0 to 2: `python3 sets.py VITAMINC_DIR --show ../../results/refute_001/sets.json 0 1 2`.

| File | What |
|---|---|
| `sets.py`, `looked_at.txt` | picks the 60 sets and 30 open texts from VitaminC, by the registration's commit number |
| `bench/prompt.py` | the Evidence Bench's own instruction, form of a question and reading of the answer (MIT), unchanged |
| `ask.py`, `run.sh` | asks the models and stores their answers |
| `judge.py` | counts and judges |
| `clean.py`, `more.py` | a second look at the 30 clear sets, and the other numbers that the results quote |
| `tests.py`, `mutants.py` | checks of the programs, and 41 planted mistakes |
