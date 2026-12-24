#!/bin/sh
# FW-001 fail-closed gate (replaces check.sh as the pass/fail check; check.sh stays as the run transcript).
# Exit 0 only if every registered outcome holds; 1 if any fails; 2 if Lean or an input file is missing.
# Usage: sh formal/fw_001/gate.sh
cd "$(dirname "$0")" || exit 2
command -v lean >/dev/null 2>&1 || { echo "GATE: lean not found"; exit 2; }
for f in FW001.lean FW001_false.lean FW001_neg.lean FW001_sorry.lean lean-toolchain; do
  [ -f "$f" ] || { echo "GATE: missing input $f"; exit 2; }
done
fail=0
ok()  { echo "PASS $1"; }
bad() { echo "FAIL $1"; fail=1; }
# F1: true statement, warnings are errors, and the named theorem depends on no axioms
out=$(lean -DwarningAsError=true FW001.lean 2>&1); rc=$?
[ $rc -eq 0 ] && echo "$out" | grep -qx "'fw001_score_rises' does not depend on any axioms" \
  && ok "F1 true statement proved, no axioms" || bad "F1 (rc=$rc): $out"
# F2a: false variant rejected
out=$(lean -DwarningAsError=true FW001_false.lean 2>&1); rc=$?
[ $rc -ne 0 ] && ok "F2a false variant rejected" || bad "F2a false variant ACCEPTED: $out"
# F2b: negation of the false variant proved, no axioms
out=$(lean -DwarningAsError=true FW001_neg.lean 2>&1); rc=$?
[ $rc -eq 0 ] && echo "$out" | grep -qx "'fw001_false_is_false' does not depend on any axioms" \
  && ok "F2b negation proved, no axioms" || bad "F2b (rc=$rc): $out"
# F3 control: a sorry proof must be caught by BOTH warning-as-error and the axiom list
out=$(lean -DwarningAsError=true FW001_sorry.lean 2>&1); rc=$?
[ $rc -ne 0 ] && echo "$out" | grep -q "sorryAx" \
  && ok "F3 sorry control caught (rc=$rc, sorryAx listed)" || bad "F3 sorry control NOT caught (rc=$rc): $out"
[ $fail -eq 0 ] && echo "GATE: PASS (4/4)" || echo "GATE: FAIL"
exit $fail
