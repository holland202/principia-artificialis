#!/bin/bash
# Usage: bash test_all.sh PATH_TO_CLONE [NUMBER_OF_FAULTS]    Works in a temporary copy. Needs git, bash, python 3.11+, numpy.
set -u
here=$(cd "$(dirname "$0")" && pwd); clone=$(cd "$1" && pwd); n=${2:-12}; base=83b14dafac24d947bf1939209ce24bdd99af1867
(cd "$here/.." && sha256sum -c SHA256SUMS) || exit 2
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; export PYTHONDONTWRITEBYTECODE=1
git clone -q --no-hardlinks "$clone" "$t/old" && git -C "$t/old" checkout -q "$base" || exit 2
cp -r "$t/old" "$t/new"
for p in A-quick-check B-crash-counts-as-refusal C-proof-gate; do git -C "$t/new" apply "$here/../patches/$p.patch" && echo "$p applies" || exit 2; done
echo "== A"; cp "$t/old/scripts/run_all_notes.py" "$t/new/old_run.py"; python3 "$here/faults_A.py" "$n" "$t/new" | sed -n '1p;$p'
echo "== B, before"; python3 "$here/crash_B.py" "$t/old"; echo "== B, after"; python3 "$here/crash_B.py" "$t/new"; echo "== B, after, honest exit 1 with an empty stderr"; python3 "$here/crash_B.py" "$t/new" good
echo "== C, with a stand-in for Lean"; mkdir -p "$t/lean/bin"; cp "$here/lean_stand_in.sh" "$t/lean/bin/lean"; chmod +x "$t/lean/bin/lean"
for v in old new; do cd "$t/$v/formal/fw_001"; echo "$v, complete: $(PATH="$t/lean/bin:$PATH" sh gate.sh 2>&1 | tail -1)"
 for f in FW001 FW001_false FW001_neg FW001_sorry; do grep -v "^same $f.lean " gate.sh > g.sh; out=$(PATH="$t/lean/bin:$PATH" sh g.sh 2>&1); echo "$v, without $f: exit $?"; rm g.sh; done
 python3 gate_faults.py --lean-home "$t/lean" | tail -1; done
