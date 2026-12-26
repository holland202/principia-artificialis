#!/bin/sh
# Rehearses methodology/record/archive/sway_1_2026-12-25/restore.py in throwaway clones of HEAD. Changes nothing here.
#   sh experiments/sway_a7/restore_tests.sh        exit 0 if every case ends as named, 1 if not, 2 if it could not run
# Each case names the exit code and the reason it must give, so that a refusal for another reason does not pass.
SRC=$(git rev-parse --show-toplevel) || exit 2
SWAY_1=7201267efcd1d3b38bd524c350d7cd38a28bd211
R=methodology/record/archive/sway_1_2026-12-25/restore.py
T=$(mktemp -d) || exit 2
trap 'cd /; rm -rf "$T"' EXIT
export PYTHONDONTWRITEBYTECODE=1
fail=0
stop() { echo "COULD NOT RUN: $1"; exit 2; }
clone() { cd "$SRC" || stop "no source"; rm -rf "$T/c"
          git clone -q --no-hardlinks "$SRC" "$T/c" && cd "$T/c" && [ -f METHOD.md ] || stop "clone failed"
          git remote remove origin; git config user.name test; git config user.email test@example.invalid; }
adopt() { clone; B=$(git rev-parse HEAD); git checkout -q -B main $SWAY_1 || stop "SWAY 1 is not in this clone"; }
merge() { git merge -q --no-ff -m merge "$B" > /dev/null || stop "merge failed"; }
later() { git commit -qam "$1" || stop "commit failed"; }
case_() { want=$1; why=$2; name=$3; shift 3; python3 $R "$@" > "$T/out" 2>&1; rc=$?
          v=ok; [ $rc -eq "$want" ] && grep -q "$why" "$T/out" || { v="WRONG, expected $want and '$why'"; fail=1; }
          echo "$name: exit $rc ($v) | $(grep -E '^(RESTOR|NOT REST|COULD NOT)' "$T/out" | head -1 | cut -c1-120) | tracked files changed: $(git status --porcelain --untracked-files=no | wc -l | tr -d ' ')"; }
same() { if [ -z "$(git status --porcelain --untracked-files=no)" ]; then echo "   nothing left behind"; else echo "   LEFT BEHIND: changed files"; fail=1; fi; }
kept() { if tail -1 "$1" | grep -q "$2"; then echo "   kept: the later line in $1"; else echo "   LOST: the later line in $1"; fail=1; fi; }

clone;        case_ 0 '^RESTORABLE' "A before any merge, rehearsal"
adopt; merge; case_ 0 '^RESTORABLE' "B after a merge, rehearsal"
              case_ 0 '^RESTORED' "C after a merge, --apply" --apply
adopt; merge; case_ 1 'METHOD_SWAY_AMENDMENT_7.md among them' "D sabotage: the plain revert" --sabotage
              grep '^FAILED' "$T/out" | sed 's/^/   /'; grep -q '^FAILED: ledgers changed' "$T/out" || { echo "   NOT SAID: ledgers changed"; fail=1; }
adopt; merge; for f in README.md CLAUDE.md; do echo "a later line" >> $f; done; later "unrelated edits"
              case_ 0 '^RESTORED' "E later edits elsewhere" --apply; kept README.md "a later line"; kept CLAUDE.md "a later line"
adopt; merge; echo later >> METHOD.md; later "a later amendment"
              case_ 2 'METHOD.md changed after Amendment 7' "F a later amendment: must refuse" --apply
adopt; merge; sed 's/| M6 | MUST | Numbers come from code | always |/| M6 | MUST | Edited later | always |/' CLAUDE.md > "$T/x" && cp "$T/x" CLAUDE.md; later "an edit inside the excerpt"
              case_ 2 'the edits overlap' "G an overlapping edit: must refuse" --apply
adopt; merge; echo x >> README.md; case_ 2 'uncommitted changes' "H uncommitted changes: must refuse" --apply
adopt; echo "main moved" >> README.md; later "main moved first"; merge
              case_ 0 '^RESTORED' "I main moved before the merge" --apply; kept README.md "main moved"
adopt; git merge -q --squash "$B" > /dev/null 2>&1; later squash; echo "a later line" >> README.md; later later
              case_ 0 '^RESTORED' "J squashed instead of merged" --apply; kept README.md "a later line"
adopt; merge; sed 's/^| MC-001 |/| MC-000 | 2026-12-26 | OWNER | x | M1 | planted | DOOR | - | - |\n&/; s/| MC-027 |/| MC-027 | /' METHOD_CHALLENGES.md > "$T/x" && cp "$T/x" METHOD_CHALLENGES.md; later "later ledger rows, one inside what Amendment 7 added"
              case_ 1 'METHOD_SWAY_AMENDMENT_7.md among them' "D2 sabotage after later ledger rows" --sabotage
adopt; merge; git sparse-checkout set --no-cone '/*' '!/results/sway_a7/lint_mutants.txt' || stop "no sparse checkout"
              case_ 2 'this checkout is incomplete: 1 of the files' "K one record file not on disk: must refuse" --apply; same
adopt; merge; echo '# a later line' >> scripts/method_lint.py; sed 's/^def check_floors(/def check_floors_renamed(/' scripts/method_lint.py > "$T/x" && cp "$T/x" scripts/method_lint.py; later "later work on the lint"
              case_ 0 '^RESTORED' "L the lint was edited later" --apply
              if git show $SWAY_1:scripts/method_lint.py | cmp -s - scripts/method_lint.py; then echo "   the lint is SWAY 1's own file"; else echo "   WRONG LINT"; fail=1; fi
adopt; merge; sed 's/^| MC-001 |/| MC-000 | 2026-12-26 | ROBOT | x | M1 | planted | DOOR | - | - |\n&/' METHOD_CHALLENGES.md > "$T/x" && cp "$T/x" METHOD_CHALLENGES.md; later "a ledger row that SWAY 1's lint rejects"
              case_ 1 '^NOT RESTORED' "M a check fails afterwards: must undo itself" --apply; same
adopt; echo "a rule that came in before the merge" >> WORKFLOW.md; later "main changed a canonical file first"; merge
              case_ 1 '^FAILED: WORKFLOW.md is not SWAY 1' "N the text before the merge was not SWAY 1" --apply; same
[ $fail -eq 0 ] && echo "ALL AS NAMED" || echo "NOT AS NAMED"
exit $fail
