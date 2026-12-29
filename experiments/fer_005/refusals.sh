#!/usr/bin/env bash
# FER-005: the sabotage must really blind F, and this check must notice one that does not. Run from the repository root; exit 0 only if both hold.
# Added on 2026-12-27 after ChatGPT's review (fer/chatgpt/002 on #296): before, only the exit code was looked at, and that is 1 for a sabotage without any effect too.
set -u
blinded() {  # $1: the root of a copy; true only for exit 1 and the stored output, in which W1, W2 and W3 are REFUTED and both gates pass
  code=0; python "$1/experiments/fer_005/reversal.py" --sabotage > "$work/out.txt" 2> "$work/err.txt" || code=$?
  # a crash after the last line gives the full output and exit 1 as well, so any word on stderr stops the whole check (fer-005-hold/chatgpt/001 on #311)
  { [ -e "$work/err.txt" ] && [ ! -s "$work/err.txt" ]; } || { cat "$work/err.txt" >&2; echo "invalid control: $2 wrote to stderr"; exit 1; }
  echo "$2: exit $code, $(grep -c REFUTED "$work/out.txt") REFUTED, $(grep VERDICT "$work/out.txt")"
  [ "$code" -eq 1 ] && cmp -s "$work/out.txt" results/fer_005/sabotage.txt
}
work=$(mktemp -d); trap 'rm -r "$work"' EXIT
for id in W1 W2 W3; do grep -q "^$id  REFUTED" results/fer_005/sabotage.txt || { echo "the stored sabotage does not refute $id"; exit 1; }; done
[ "$(grep -c '^G[12] .*PASS$' results/fer_005/sabotage.txt)" -eq 2 ] || { echo "a gate failed in the stored sabotage"; exit 1; }
blinded . "the sabotage" || { echo "the sabotage does not give its stored output"; exit 1; }
mkdir -p "$work/experiments"; cp -r scripts "$work/"; cp -r experiments/fer_001 experiments/fer_005 "$work/experiments/"
sed -i 's/^        F = lambda p: .*/        F = lambda p: note.free_energy(p)/' "$work/experiments/fer_005/reversal.py"
cmp -s experiments/fer_005/reversal.py "$work/experiments/fer_005/reversal.py" && { echo "the copy was not changed"; exit 1; }
blinded "$work" "a sabotage without effect" && { echo "a sabotage without effect was accepted"; exit 1; }
# refused is not enough: the copy must have run and printed the clean result, or a crash would count as a refusal (fer/chatgpt/003 on #311)
{ [ "$code" -eq 1 ] && cmp -s "$work/out.txt" results/fer_005/run.txt; } || { echo "invalid control: the copy did not give the clean output with exit 1"; exit 1; }
echo "the real one is accepted, the one without effect is refused"
