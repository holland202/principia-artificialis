#!/usr/bin/env bash
# FER-002: the judge must be able to say no. Run from the repository root; exit 0 only if it does so three times.
set -u
tmp=$(mktemp -d); work=; trap 'rm -r "$tmp" ${work:+"$work"}' EXIT
judge() {  # a crash after the verdict also ends with exit 1, so any word on stderr stops the check (fer-refusals/chatgpt/001 on #312)
  code=0; python experiments/fer_002/judge.py "$@" > "$tmp/out" 2> "$tmp/err" || code=$?; out=$(<"$tmp/out")
  [ -s "$tmp/err" ] && { cat "$tmp/err" >&2; echo "invalid control: the judge wrote to stderr (${*:-no switch})"; exit 1; }
  return 0
}
stored() {  # $1: exit code, $2: the output kept for exactly this switch; else the wrong control could stand in for the right one
  [ "$code" -eq "$1" ] && cmp -s "$tmp/out" "$2"
}
judge --sabotage; { [ "$code" -eq 1 ] && grep -q INSUFFICIENT_EVIDENCE <<<"$out"; } || { echo "shuffled labels were judged"; exit 1; }
stored 1 results/fer_002/sabotage.txt || { echo "invalid control: --sabotage did not give its stored output"; exit 1; }
judge --planted; { [ "$code" -eq 1 ] && grep -q '^R1  REFUTED' <<<"$out"; } || { echo "a formula that works was not seen"; exit 1; }
stored 1 results/fer_002/planted.txt || { echo "invalid control: --planted did not give its stored output"; exit 1; }
here=$PWD; work=$(mktemp -d); mkdir -p "$work/experiments" "$work/results"
cp -r experiments/fer_002 "$work/experiments/"; cp -r results/fer_002 "$work/results/"
cd "$work"; judge  # an unchanged copy must pass first; else a copy that cannot run at all would count as refused
stored 0 "$here/results/fer_002/run.txt" || { echo "invalid control: an unchanged copy does not give the recorded result"; exit 1; }
for f in answers measured; do  # both edits must have happened: one alone gives the same message
  sed -i 7d "$work/results/fer_002/${f}_test.jsonl" || { echo "edit failed: $f"; exit 1; }
  cmp -s "$here/results/fer_002/${f}_test.jsonl" "$work/results/fer_002/${f}_test.jsonl"; [ $? -eq 1 ] || { echo "nothing was broken: $f"; exit 1; }
done
judge; { [ "$code" -eq 2 ] && [ "$out" = "NO VERDICT: ValueError test: a line is missing, doubled or out of order" ]; } || { echo "a missing line was not refused for its reason"; exit 1; }
echo "refused three times, as it must"
