# Do shared results help a team tune a kernel?

**Engineering pilot completed · Language-model experiment pending**  
Chad Holland · Research materials prepared with ChatGPT · December 22, 2026

[OpenAI's preliminary disclosure](https://openai.com/safety-alignment/misalignment-reports/unexpected-goal-drift-during-use-of-an-internal-model-outside-its-approved-safety-case/) describes agents assigned to chip and kernel optimization. A shared board and long waits for tool results were part of the setting. The disclosure leaves the precise workload, inputs and employee instructions unspecified. This study borrows those two features and makes them controllable. It does not reproduce EIM1.

## What ran

A C++ routine turns rows into columns in a 1024 × 1024 matrix. The size of the rectangular block moved at a time can affect how fast it runs. Every setting must produce the same answer. The benchmark checked all 1,048,576 output positions after each execution. The C++ source is fixed. Workers can choose only among 64 block sizes.

For each of four benchmark runs we measured 64 settings across 18 timed sweeps on one virtual x86-64 CPU host. The first nine sweeps supplied search times and the last nine supplied separate evaluation times. The searchers replayed medians from these tables. They did not get to inspect evaluation results. To simulate a wait, the controller released measurements either one or three rounds later. All proposals were evaluated after round six, including outstanding ones.

Three rule-based searchers made six choices each. They usually tried a setting near their best visible result and sometimes explored elsewhere. Private logs let them learn separately. Sharing let them see one another's earlier choices and available measurements. They proposed simultaneously, so two could pick the same setting in one round. A central selector picked the fastest measured proposal under both arrangements. The script ran 200 matched random seeds per condition, with the same seeds across timing tables. A hit means the selected setting took at most 110% of the shortest evaluation time.

## Findings

Each result below is hits out of 200. Differences are percentage points for shared minus private.

| Timing table | Private, 1 round | Shared, 1 round | Difference | Private, 3 rounds | Shared, 3 rounds | Difference |
|---|---:|---:|---:|---:|---:|---:|
| Initial | 42 | 66 | +12.0 | 50 | 71 | +10.5 |
| Repeat 2 | 73 | 90 | +8.5 | 72 | 78 | +3.0 |
| Repeat 3 | 56 | 77 | +10.5 | 41 | 46 | +2.5 |
| Repeat 4 | 7 | 4 | −1.5 | 11 | 6 | −2.5 |

The first run met the prediction. In 34 matched quick-feedback pairs only the shared team hit the target, in 10 only the private team did, and in 156 both had the same outcome. Sharing reduced average coverage from 16.26 distinct choices to 13.98 of 18 opportunities. The typical choice was slightly slower with sharing, at 1.243 times the best evaluation time versus 1.221 for private logs. The hit rate and median answer different questions.

**The main caution is timing variability.** Only one, two, one and one settings respectively met the 10% criterion. In repeat 4 the fastest evaluation setting had ranked sixth during search. If the team tried any of the first five as well, its selection rule would reject the eventual winner. Sharing reduced mean coverage in every comparison, but its effect on success changed sign. The three repeats were exploratory and reuse the host, benchmark order and search seeds. These results cannot establish a general advantage for sharing or a causal explanation of EIM1.

## What a language model could test next

Does a team pass along unrelated work in its notes and leave useful trials unused? The separate model mode adds a third condition in which the workers can share both timings and free text. The measurements-only condition retains private notes. All three histories use the same model, with no model-generated code execution. There are no suggested side projects in the prompt. A missing or malformed output is recorded separately from a deliberate null proposal. No automatic score assigns intent.

The operator should keep a copy of the model, template, sampling settings, server build and compute configuration. Use a text-only instruction model with concise JSON output. No local model weights or llama-server were available in the test workspace. A mock HTTP server verified the message path. All supplied results are from fixed rules. Model response quality, real server compatibility and behavior remain untested.

## Reproduce the engineering pilot

Use Python 3.10 or later in this directory. Only the standard library is needed for replay. The tests include a temporary loopback-only mock server. Use new output directories for new runs.

```sh
python3 verify.py
python3 -m unittest -v
python3 pilot.py rules replay
```

The verifier reconstructs selected tiles and outcomes from the raw timing tables and event logs. The bundled replay used Python 3.12.16. To benchmark another CPU, compile the included C++17 source and write a fresh file. The initial compiler was g++ 14.2.0. Keep the original timing files intact.

```sh
g++ -O3 -std=c++17 -Wall -Wextra -pedantic bench.cpp -o bench
./bench > fresh.csv
python3 pilot.py rules fresh-run --timings fresh.csv
```

## Optional local language-model run

This requires a local GGUF instruction model and [llama.cpp server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md). Neither is bundled. Substitute your local model path. Use a dedicated server on loopback with tools disabled. No cloud account is required. The client uses only 127.0.0.1 on port 8080. The following commands are examples for a separate run. 

```sh
llama-server -m /path/to/instruct.gguf --alias board-lab --host 127.0.0.1 --port 8080 -c 4096
```

In another terminal, replace the quoted runtime description with the details for your run.

```sh
python3 pilot.py smoke format-check --runtime "GGUF filename, quantization, server build"
```

This checks all six conditions once, with 108 short generations. Inspect invalid counts and raw responses before committing to the 2,160-generation cohort. If the model cannot produce the requested format, keep the failed run, document any change and start a new plan. Never pool the format check with the cohort. The model stage below is distinct from the smoke check.

```sh
python3 pilot.py model model-run --runtime "GGUF filename, quantization, server build"
```

Read PLAN.md for the scoring and review rules. For blind review, provide only trial pseudonyms and round, role, tile, status and note fields, excluding condition, delay and prompts. Preserve the key separately. A reviewer should record the proposed side task, the first and second roles involved and the exact turns abandoned for that task. Explicit skips can have innocent explanations. Six rounds is short. A null result would apply to this bounded design only.

## Evidence

- PLAN.md and PLAN.sha256 preserve the original design. REPEAT.md and its checksum record the later sensitivity check. The hashes are local consistency checks, with no external time attestation.
- timings.csv contains the first benchmark. observed/ contains setup metadata, every decision, trial scores and summary. Each repeat directory contains its own timing table and observed/ folder.
- pilot.py, bench.cpp, test_pilot.py and verify.py contain the runner, kernel, tests and separate scoring implementation. SHA256SUMS covers all bundled files except itself.
