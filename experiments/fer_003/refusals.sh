#!/usr/bin/env bash
# FER-003: the judge must be able to say no. Run from the repository root; exit 0 only if it does so every time.
set -u
tmp=$(mktemp -d); trap 'rm -r "$tmp"' EXIT
judge() {  # a crash after the verdict also ends with exit 1, so any word on stderr stops the check (fer-refusals/chatgpt/001 on #312)
  code=0; python experiments/fer_003/judge3.py "$@" > "$tmp/out" 2> "$tmp/err" || code=$?; out=$(<"$tmp/out")
  [ -s "$tmp/err" ] && { cat "$tmp/err" >&2; echo "invalid control: the judge wrote to stderr (${*:-no switch})"; exit 1; }
  return 0
}
stored() {  # $1: exit code, $2: the output kept for exactly this switch; else the wrong control could stand in for the right one
  [ "$code" -eq "$1" ] && cmp -s "$tmp/out" "$2"
}
judge --sabotage; { [ "$code" -eq 1 ] && grep -q '^S2  REFUTED' <<<"$out"; } || { echo "shuffled labels still showed a signal"; exit 1; }
stored 1 results/fer_003/sabotage.txt || { echo "invalid control: --sabotage did not give its stored output"; exit 1; }
judge --planted; { [ "$code" -eq 1 ] && grep -q '^S1  REFUTED' <<<"$out"; } || { echo "a formula that works was not seen"; exit 1; }
stored 1 results/fer_003/planted.txt || { echo "invalid control: --planted did not give its stored output"; exit 1; }
here=$PWD
clean() {  # an unchanged copy must pass first; else a copy that cannot run at all would count as refused
  stored 0 "$here/results/fer_003/run.txt" || { echo "invalid control: an unchanged copy does not give the recorded result"; exit 1; }
}
broken() {  # $1: what is broken, $2: a sed command, $3: the file, $4: the reason the judge must give
  work=$(mktemp -d); mkdir -p "$work/experiments" "$work/results"
  cp -r "$here"/experiments/fer_00[23] "$work/experiments/"; cp -r "$here/results/fer_003" "$work/results/"
  cd "$work"; judge; clean
  sed -i "$2" "$work/results/fer_003/$3" || { echo "edit failed: $1"; exit 1; }
  cmp -s "$here/results/fer_003/$3" "$work/results/fer_003/$3"; [ $? -eq 1 ] || { echo "nothing was broken: $1"; exit 1; }
  judge; cd "$here"; rm -r "$work"
  { [ "$code" -eq 2 ] && [[ $out == "NO VERDICT: ValueError "*"$4" ]]; } || { echo "not refused for its reason: $1"; exit 1; }
}
broken "an answer is missing" 7d answers_3.jsonl "a line is missing, doubled or out of order"
broken "an answer is doubled" 7p answers_3.jsonl "a line is missing, doubled or out of order"
broken "a measurement is missing" 7d measured_3.jsonl "not exactly the finished answers of the mixed problems"
broken "a measurement is not a number" '7s/"unsure": [0-9.e-]*/"unsure": NaN/' measured_3.jsonl "a measurement is not a number or does not fit its answer"
broken "a measurement belongs to another answer" '7s/"length": [0-9]*/"length": 1/' measured_3.jsonl "a measurement is not a number or does not fit its answer"
echo "refused seven times, as it must"
