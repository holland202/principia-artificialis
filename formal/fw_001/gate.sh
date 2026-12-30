#!/bin/sh
# FW-001 gate (GATES-001: docs/GATES-001_PREREG.md). check.sh stays as the transcript of the first run.
# Exit 0: all four registered outcomes are there. 1: an outcome differs, or one of the four was not looked at. 2: refused, a tool or a file is missing or is not the registered one.
# Nothing is matched by pattern: Lean's whole answer and its exit code must be the recorded text in expected/.
# It cannot tell a program that only plays back the right answers from Lean. CI unpacks the official release after checking its hash.
# Usage: sh formal/fw_001/gate.sh
cd "$(dirname "$0")" || exit 2
refuse() { echo "GATE: REFUSED, $1"; exit 2; }
command -v lean >/dev/null 2>&1 || refuse "lean not found"
command -v sha256sum >/dev/null 2>&1 || refuse "sha256sum not found"
sha256sum -c - >/dev/null 2>&1 <<'PINS' || refuse "an input file is missing or is not the registered one"
f068fcaf7aa1b64b9561470bdae9d58b6454a0b4abf7963f359775586da43804  FW001.lean
963a247ffc0833f4d74bf6763d40a29b5ed0030ac1938729dec275a89ecdcfd2  FW001_false.lean
0f13c2248f340736bfab36f065c0ce8a44916ee6d77e37743959add5b20d60ac  FW001_neg.lean
7c1db9c44143f1ec628a2c1dbf7d0f9d11fb673ba9f6f1f9e1a8ff17bf8df5d2  FW001_sorry.lean
8fb7c58358b1b6d48fcc33c9b1346e0b3e1e0fca517e1e3c0f8d36860b75c205  lean-toolchain
5d317d6a85aee2b760b48c0492a49d23d03844fc662110f0f579cf0ced383523  expected/FW001.lean.txt
1bbcd1842afd3109ce0267a8d4e403a58dbdaa5535156a2afda1f32b5c9fc139  expected/FW001_false.lean.txt
b6c195988bee191627c0f9670e83212d1b2e36f66f963324cd4e168c1ffcf791  expected/FW001_neg.lean.txt
33929b97aa8ff53b5d130abc4bc5e581ce2440558ecd05aa5c37f07e101dc98b  expected/FW001_sorry.lean.txt
PINS
version=$(lean --version 2>&1) || refuse "lean --version failed"
case "$version" in
  "Lean (version 4.37.1, "*", commit 6be762c4573d467cf3159beda61a8e74cc269a36, "*) echo "$version" ;;
  *) refuse "not the registered Lean, it says: $version" ;;
esac
fail=0
seen=
same() {  # file, what it shows
  seen="$seen $1"
  if { lean -DwarningAsError=true "$1" 2>&1; echo "rc=$?"; } | diff "expected/$1.txt" -; then echo "PASS $2"; else echo "FAIL $2"; fail=1; fi
}
same FW001.lean "F1 true statement proved, no axioms"
same FW001_false.lean "F2a false variant rejected, for the recorded reason"
same FW001_neg.lean "F2b negation proved, no axioms"
same FW001_sorry.lean "F3 sorry control caught, sorryAx listed"
[ "$seen" = " FW001.lean FW001_false.lean FW001_neg.lean FW001_sorry.lean" ] || { echo "FAIL looked at$seen, not at all four"; fail=1; }
[ $fail -eq 0 ] && echo "GATE: PASS (4/4)" || echo "GATE: FAIL"
exit $fail
