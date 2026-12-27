#!/usr/bin/env bash
# FER-002: the judge must be able to say no. Run from the repository root; exit 0 only if it does so three times.
set -u
judge() { code=0; out=$(python experiments/fer_002/judge.py "$@") || code=$?; }
judge --sabotage; { [ "$code" -eq 1 ] && grep -q INSUFFICIENT_EVIDENCE <<<"$out"; } || { echo "shuffled labels were judged"; exit 1; }
judge --planted; { [ "$code" -eq 1 ] && grep -q '^R1  REFUTED' <<<"$out"; } || { echo "a formula that works was not seen"; exit 1; }
here=$PWD; work=$(mktemp -d); mkdir -p "$work/experiments" "$work/results"
cp -r experiments/fer_002 "$work/experiments/"; cp -r results/fer_002 "$work/results/"
cd "$work"; judge  # an unchanged copy must pass first; else a copy that cannot run at all would count as refused
[ "$code" -eq 0 ] && cmp -s <(printf '%s\n' "$out") "$here/results/fer_002/run.txt" || { echo "invalid control: an unchanged copy does not give the recorded result"; exit 1; }
for f in answers measured; do sed -i 7d "$work/results/fer_002/${f}_test.jsonl"; done
judge; { [ "$code" -eq 2 ] && [ "$out" = "NO VERDICT: ValueError test: a line is missing, doubled or out of order" ]; } || { echo "a missing line was not refused for its reason"; exit 1; }
echo "refused three times, as it must"
