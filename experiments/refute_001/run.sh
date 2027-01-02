#!/bin/bash
# REFUTE-001, the registered run. Two hours on two cores. Can be given again after an interruption: what is done is skipped.
#   ./run.sh MODELS_DIR LLAMA_SERVER VITAMINC_DIR
# The four model files and their checksums: judge.py names the files, the manifests in results/refute_001/ hold the checksums.
set -e; M=$1; E=$2; V=$3; H=$(cd "$(dirname "$0")" && pwd); O=$H/../../results/refute_001; N=$H/../pair_003_evolution_projects/claude/nine_misses
for m in qwen2.5-1.5b-instruct-q4_k_m Qwen_Qwen3.5-2B-Q4_K_M LFM2.5-1.2B-Instruct-Q4_K_M Qwen_Qwen3.5-4B-Q4_K_M; do
  ask() { python3 -B "$H/ask.py" --model "$M/$m.gguf" --server "$E" "$@"; }
  ask --bench "$N/inputs/cases.jsonl" --arms as_is,sentence --out "$O/bench39"                                    # G1, and the 39 public cases with the sentence (looking only)
  ask --sets "$O/sets.json" --vitaminc "$V" --arms as_is,sentence,filler --out "$O/answers"                       # what the verdict is about
  ask --bench "$N/page/versions.jsonl" --arms as_is,sentence --out "$N/page/answers"                              # the page (looking only)
done
