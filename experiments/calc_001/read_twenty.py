#!/usr/bin/env python3
"""CALC-001: twenty tries to read by eye, as registered: the first ten that the calculator rejects and the first ten it accepts.

  python read_twenty.py      prints each try, the sums it checked, its verdict and the answer it gave
"""
import arms as A
import score as S

Q, _ = S.load(S.DATA, registered=True)
for want, title in ((False, "REJECTED"), (True, "ACCEPTED")):
    left = 10
    for q in Q:
        for text, ok, said in zip(q["text"], q["ok"], q["said"]):
            if ok is want and left and (want is False or A.sums(text)):
                left -= 1
                print(f"--- {title}, test line {q['line']}, answer read {said}, key {q['key']}")
                print("\n".join("    " + x for x in text.split("\n")))
                print("  checked: " + "; ".join(f"{a} -> {b} {'right' if y else 'WRONG'}" for a, b, y in A.sums(text)))
                break  # at most one per question
