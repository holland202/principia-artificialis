#!/usr/bin/env bash
# FER-004: the judge must be able to say no. Run from the repository root; exit 0 only if it does so every time.
set -u
tmp=$(mktemp -d); trap 'rm -r "$tmp"' EXIT
judge() {  # a crash after the verdict also ends with exit 1, so any word on stderr stops the check (fer-refusals/chatgpt/001 on #312)
  code=0; python experiments/fer_004/judge4.py "$@" > "$tmp/out" 2> "$tmp/err" || code=$?; out=$(<"$tmp/out")
  [ -s "$tmp/err" ] && { cat "$tmp/err" >&2; echo "invalid control: the judge wrote to stderr (${*:-no switch})"; exit 1; }
  return 0
}
stored() {  # $1: exit code, $2: the output kept for exactly this switch; else the wrong control could stand in for the right one
  [ "$code" -eq "$1" ] && cmp -s "$tmp/out" "$2"
}
# planted.txt holds the three planted runs one after the other, each ending with its DIGEST line
awk -v d="$tmp" 'BEGIN {n = 1} {print > (d "/planted" n)} /^DIGEST / {n++}' results/fer_004/planted.txt
[ ! -e "$tmp/planted4" ] && cat "$tmp"/planted[123] | cmp -s - results/fer_004/planted.txt || { echo "planted.txt is not three runs"; exit 1; }
refutes() {  # $1: the prediction that must fall, $2: the output kept for this switch, the rest: the switch
  want=$1; kept=$2; shift 2; judge "$@"
  { [ "$code" -eq 1 ] && grep -q "^$want  REFUTED" <<<"$out"; } || { echo "$* did not refute $want"; exit 1; }
  stored 1 "$kept" || { echo "invalid control: $* did not give its stored output"; exit 1; }
}
refutes T1 results/fer_004/sabotage.txt --sabotage
refutes T4 "$tmp/planted1" --planted F
refutes T2 "$tmp/planted2" --planted length
refutes T3 "$tmp/planted3" --planted longer
here=$PWD
clean() {  # an unchanged copy must pass first; else a copy that cannot run at all would count as refused
  stored 0 "$here/results/fer_004/run.txt" || { echo "invalid control: an unchanged copy does not give the recorded result"; exit 1; }
}
broken() {  # $1: what is broken, $2: a sed command, $3: the file, $4: the reason the judge must give
  work=$(mktemp -d); mkdir -p "$work/experiments" "$work/results"
  cp -r "$here"/experiments/fer_00[234] "$work/experiments/"; cp -r "$here"/results/fer_00[34] "$work/results/"
  cd "$work"; judge; clean
  sed -i "$2" "$work/results/fer_004/$3" || { echo "edit failed: $1"; exit 1; }
  cmp -s "$here/results/fer_004/$3" "$work/results/fer_004/$3"; [ $? -eq 1 ] || { echo "nothing was broken: $1"; exit 1; }
  judge; cd "$here"; rm -r "$work"
  { [ "$code" -eq 2 ] && [[ $out == "NO VERDICT: ValueError "*"$4" ]]; } || { echo "not refused for its reason: $1"; exit 1; }
}
broken "an answer is missing" 7d answers_3.jsonl "a line is missing, doubled or out of order"
broken "an answer is doubled" 7p answers_3.jsonl "a line is missing, doubled or out of order"
broken "a measurement is missing" 7d measured_3.jsonl "not exactly the finished answers of the mixed problems"
broken "a measurement is not a number" '7s/"unsure": [0-9.e-]*/"unsure": NaN/' measured_3.jsonl "a measurement is not a number or does not fit its answer"
broken "a measurement belongs to another answer" '7s/"length": [0-9]*/"length": 1/' measured_3.jsonl "a measurement is not a number or does not fit its answer"
broken "a control measurement is missing" 7d g1_3.jsonl "not exactly FER-003's answers"
echo "refused ten times, as it must"
