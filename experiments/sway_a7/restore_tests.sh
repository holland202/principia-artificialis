#!/bin/sh
# Rehearses methodology/record/archive/sway_1_2026-12-25/restore.py in throwaway clones of HEAD. Changes nothing here.
#   sh experiments/sway_a7/restore_tests.sh        exit 0 if every case ends as named, else 1
SRC=$(git rev-parse --show-toplevel) || exit 2
SWAY_1=7201267efcd1d3b38bd524c350d7cd38a28bd211
R=methodology/record/archive/sway_1_2026-12-25/restore.py
T=$(mktemp -d) || exit 2
trap 'rm -rf "$T"' EXIT
export PYTHONDONTWRITEBYTECODE=1
fail=0
clone() { rm -rf "$T/c"; git clone -q --no-hardlinks "$SRC" "$T/c" && cd "$T/c" && git remote remove origin &&
          git config user.name test && git config user.email test@example.invalid; }
adopt() { clone; B=$(git rev-parse HEAD); git checkout -q -B main $SWAY_1; }
case_() { want=$1; name=$2; shift 2; python3 $R "$@" > "$T/out" 2>&1; rc=$?
          [ $rc -eq "$want" ] && v=ok || { v="WRONG, expected $want"; fail=1; }
          echo "$name: exit $rc ($v) | $(grep -E '^(RESTOR|NOT REST|COULD NOT)' "$T/out" | head -1 | cut -c1-110) | files changed $(git status --porcelain | wc -l | tr -d ' ')"; }
kept() { tail -1 "$1" | grep -q "$2" && echo "   kept: the later line in $1" || { echo "   LOST: the later line in $1"; fail=1; }; }

clone; case_ 0 "A before any merge, rehearsal"
adopt; git merge -q --no-ff -m merge "$B"; case_ 0 "B after a merge, rehearsal"
case_ 0 "C after a merge, --apply" --apply
adopt; git merge -q --no-ff -m merge "$B"; case_ 1 "D sabotage: the plain revert" --sabotage; grep FAILED "$T/out" | sed 's/^/   /'
adopt; git merge -q --no-ff -m merge "$B"; for f in README.md CLAUDE.md; do echo "a later line" >> $f; done
git commit -qam later; case_ 0 "E later edits elsewhere" --apply; kept README.md "a later line"; kept CLAUDE.md "a later line"
adopt; git merge -q --no-ff -m merge "$B"; echo later >> METHOD.md; git commit -qam "a later amendment"
case_ 2 "F a later amendment: must refuse" --apply
adopt; git merge -q --no-ff -m merge "$B"; sed -i 's/| M6 | MUST | Numbers come from code | always |/| M6 | MUST | Edited later | always |/' CLAUDE.md
git commit -qam "an edit inside the excerpt"; case_ 2 "G an overlapping edit: must refuse" --apply
adopt; git merge -q --no-ff -m merge "$B"; echo x >> README.md; case_ 2 "H uncommitted changes: must refuse" --apply
adopt; echo "main moved" >> README.md; git commit -qam "main moved first"; git merge -q --no-ff -m merge "$B" > /dev/null
case_ 0 "I main moved before the merge" --apply; kept README.md "main moved"
adopt; git merge -q --squash "$B" > /dev/null; git commit -qm squash; echo "a later line" >> README.md; git commit -qam later
case_ 0 "J squashed instead of merged" --apply; kept README.md "a later line"
[ $fail -eq 0 ] && echo "ALL AS NAMED" || echo "NOT AS NAMED"
exit $fail
