#!/usr/bin/env python3
"""CALC-001, looked at after scoring. EXPLORATORY: nothing here was predicted, and nothing here is a finding.

  python after.py      about a minute, same output every time
"""
import math
import random

import arms as A
import score as S

Q, _ = S.load(S.DATA, registered=True)
n, k = len(Q), len(Q[0]["said"])
print("1. Right answers by number of tries (mean over every way to take that many of the eight)")
for m in range(1, k + 1):
    v, c = (math.fsum(S.over(q, m, asked) for q in Q) / n for asked in (False, True))
    print(f"   {m} tries: vote {v:.1%}, with the calculator {c:.1%}, gain {100 * (c - v):+.1f}")

vote = [S.right(q) for q in Q]
base = sum(vote) / n
wrong = [(j, i) for j, q in enumerate(Q) for i in range(k) if q["said"][i] is not None and q["said"][i] != q["key"]]
share = sum(not Q[j]["ok"][i] for j, i in wrong) / len(wrong)
print(f"\n2. Made-up checkers that never reject a right try, and reject wrong ones independently (mean of 100 draws; vote {base:.1%})")
rng = random.Random(20261226)
for w in (share, 0.5, 0.7, 0.9, 1.0):
    got = 0
    for _ in range(100):
        for q in Q:
            got += A.vote(q["said"], {i for i, a in enumerate(q["said"]) if a == q["key"] or a is None or rng.random() >= w}) == q["key"]
    print(f"   rejects {w:.0%} of the wrong tries: gain {100 * (got / 100 / n - base):+.1f} points")

lost = [q for q in Q if not S.right(q) and q["key"] in q["said"]]
some = every = 0
for q in lost:
    top = [ok for a, ok in zip(q["said"], q["ok"]) if a == A.vote(q["said"])]
    some, every = some + (not all(top)), every + (not any(top))
print(f"\n3. The vote is wrong although a right answer is among the eight: {len(lost)} questions")
print(f"   the winning wrong answer: no try for it has a wrong sum in {len(lost) - some}, some have in {some - every}, all have in {every}")

print("\n4. The questions that the calculator lost, and why")
for q in Q:
    if S.right(q) and not S.right(q, S.kept(q)):
        bad = next((f"{a} = {b}" for i, t in enumerate(q["text"]) if q["said"][i] == q["key"] and not q["ok"][i] for a, b, y in A.sums(t) if not y), "a tie")
        print(f"   test line {q['line']}: a right try was rejected for writing {bad}")

import re  # noqa: E402
signs = sum(len(re.findall(r"\d[^=\n]*[-+*/x×÷][^=\n]*\d[^=\n]*=\s*[^\d\n=]{0,3}\d", t)) for q in Q for t in q["text"])
print(f"\n5. How much the calculator reads: {sum(sum(q['sums']) for q in Q):,} sums checked, against {signs:,} that a loose search for 'sum = number' finds")
P, _ = S.load(S.DATA.parent / "practice.jsonl.gz", registered=False)
a, b = sum(map(S.right, P)), sum(map(S.right, Q))
print(f"\n6. The vote was right on {a} of {len(P)} practice questions ({a / len(P):.1%}) and on {b} of {n} test questions ({b / n:.1%})")

blind, four = math.fsum(map(S.blind, Q)) / n, math.fsum(S.over(q, 4, True) for q in Q) / n
print("\n7. Two close calls, in points before rounding")
print(f"   P4: the vote minus the placebo: {100 * (base - blind):.2f} (the bar was 0.50)")
print(f"   P7: the vote over 8 tries minus the calculator over 4: {100 * (base - four):.2f}")

texts = [t for q in Q for t in q["text"]]
print(f"\n8. Repeats: {len(set(texts)):,} of the {len(texts):,} tries are different texts; in {sum(not all(q['ok']) for q in Q)} of {n} questions the calculator rejects something")
