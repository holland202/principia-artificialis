#!/usr/bin/env bash
# FER-002: the judge must be able to say no. Run from the repository root; exit 0 only if it does so three times.
set -u
judge() { code=0; out=$(python experiments/fer_002/judge.py "$@") || code=$?; }
judge --sabotage; { [ "$code" -eq 1 ] && grep -q INSUFFICIENT_EVIDENCE <<<"$out"; } || { echo "shuffled labels were judged"; exit 1; }
judge --planted; { [ "$code" -eq 1 ] && grep -q '^R1  REFUTED' <<<"$out"; } || { echo "a formula that works was not seen"; exit 1; }
work=$(mktemp -d); mkdir -p "$work/experiments" "$work/results"
cp -r experiments/fer_002 "$work/experiments/"; cp -r results/fer_002 "$work/results/"
for f in answers measured; do sed -i 7d "$work/results/fer_002/${f}_test.jsonl"; done
cd "$work" && judge; [ "$code" -eq 2 ] || { echo "a missing line was accepted"; exit 1; }
echo "refused three times, as it must"
