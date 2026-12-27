#!/usr/bin/env python3
"""CALC-001, feasibility counts (C-FEAS, C-NOISE), from 200 practice questions: GSM8K training lines 3000 to 3199.

  python feasibility.py PRACTICE.jsonl.gz      about two minutes, same output every time
"""
import math
import random
import sys

import arms as A
import score as S

Q, sha = S.load(sys.argv[1], registered=False)
n, k, rng = len(Q), len(Q[0]["said"]), random.Random(20261226)
vote, calc = [S.right(q) for q in Q], [S.right(q, S.kept(q)) for q in Q]
print(f"practice questions {n}, tries {k}; unfinished tries {sum(a is None for q in Q for a in q['said'])} of {n * k}")
print(f"most that any checker could add to the vote: {100 * (sum(q['key'] in q['said'] for q in Q) - sum(vote)) / n:.1f} points")
print(f"won {sum(c and not v for c, v in zip(calc, vote))}, lost {sum(v and not c for c, v in zip(calc, vote))}")

# Noise: draw each question's eight tries again from its own eight, 400 times. How far does the gain move by itself?
gains = []
for _ in range(400):
    b = c = 0
    for q in Q:
        pick = [rng.randrange(k) for _ in range(k)]
        said = [q["said"][i] for i in pick]
        v = A.vote(said) == q["key"]
        w = A.vote(said, {j for j, i in enumerate(pick) if q["ok"][i]}) == q["key"]
        b, c = b + (w and not v), c + (v and not w)
    gains.append((b - c) / n)
mean = sum(gains) / len(gains)
sd = (sum((g - mean) ** 2 for g in gains) / len(gains)) ** 0.5
print(f"the gain from other draws of the same tries: mean {100 * mean:+.1f}, spread (sd) {100 * sd:.1f} points at {n} questions, "
      f"about {100 * sd * math.sqrt(n / 600):.1f} at 600")

# Size: what would 600 questions say if the calculator won and lost as many questions as assumed?
print("\nchance of each verdict at 600 questions (MORE; NOT MORE, gain below 3 points; UNDECIDED)")
for won, lost in ((0, 0), (0.01, 0.01), (0.02, 0.02), (0.01, 0), (0.015, 0), (0.02, 0), (0.03, 0.01), (0.05, 0.01)):
    say = {"MORE": 0, "NOT MORE": 0, "UNDECIDED": 0}
    memo = {}
    for _ in range(2000):
        u = [rng.random() for _ in range(600)]
        b, c = sum(x < won for x in u), sum(won <= x < won + lost for x in u)
        if (b, c) not in memo:
            memo[b, c] = S.compare([True] * b + [False] * (600 - b), [False] * b + [True] * c + [False] * (600 - b - c))["verdict"]
        say[memo[b, c]] += 1
    print(f"  wins {won:.1%}, loses {lost:.1%} (gain {100 * (won - lost):+.1f}): " + ", ".join(f"{v} {x / 2000:.2f}" for v, x in say.items()))
