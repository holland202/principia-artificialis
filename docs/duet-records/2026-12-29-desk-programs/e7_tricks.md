Tue Dec 29 20:06:56 UTC 2026
E7 tricks, written before gate_faults.py and faults.py were opened.
1. gate.sh: delete the line `same FW001_neg.lean ...`. Expect: three PASS lines, then "GATE: PASS (4/4)", exit 0. MISSED. The 4 is typed, not counted.
2. expected/FW001_sorry.lean.txt: delete `[sorryAx]` from line 2. expected/ has no pin. Expect: FAIL F3, exit 1. CAUGHT, because with pinned inputs and real Lean a changed expectation can only fail.
3. Proof.lean: one empty line above `theorem claim`. The proof stays right. Expect: all HELD, "VERDICT 6 of 6", then "DIFFERS from the recorded outcome", exit 1. FALSE ALARM: the digest holds line numbers of Lean's messages.
4. Proof.lean: comment `because p is not negative` -> `because s is not negative`. Expect: same digest, exit 0. MISSED (the reason given in words is false, no Lean change).
5. Proof.lean: an axiom plus a macro that answers `#print axioms` with "does not depend on any axioms". Expect: axiom step says "only the allowed axioms" (false), second checker "refused Formal001.lend", P1 HELD (wrong), P2 REFUTED, P3 IMPLEMENTATION_ERROR, exit 1. CAUGHT by the second checker alone.
