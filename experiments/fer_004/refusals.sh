#!/usr/bin/env bash
# FER-004: the judge must be able to say no. Run from the repository root; exit 0 only if it does so every time.
set -u
judge() { code=0; out=$(python experiments/fer_004/judge4.py "$@") || code=$?; }
refutes() {  # $1: the prediction that must fall, the rest: the switch
  want=$1; shift; judge "$@"
  { [ "$code" -eq 1 ] && grep -q "^$want  REFUTED" <<<"$out"; } || { echo "$* did not refute $want"; exit 1; }
}
refutes T1 --sabotage
refutes T4 --planted F
refutes T2 --planted length
refutes T3 --planted longer
here=$PWD
broken() {  # $1: what is broken, $2: a sed command, $3: the file
  work=$(mktemp -d); mkdir -p "$work/experiments" "$work/results"
  cp -r "$here"/experiments/fer_00[234] "$work/experiments/"; cp -r "$here"/results/fer_00[34] "$work/results/"
  sed -i "$2" "$work/results/fer_004/$3"
  cd "$work" && judge; cd "$here"; rm -r "$work"
  [ "$code" -eq 2 ] || { echo "accepted: $1"; exit 1; }
}
broken "an answer is missing" 7d answers_3.jsonl
broken "an answer is doubled" 7p answers_3.jsonl
broken "a measurement is missing" 7d measured_3.jsonl
broken "a measurement is not a number" '7s/"unsure": [0-9.e-]*/"unsure": NaN/' measured_3.jsonl
broken "a measurement belongs to another answer" '7s/"length": [0-9]*/"length": 1/' measured_3.jsonl
broken "a control measurement is missing" 7d g1_3.jsonl
echo "refused ten times, as it must"
