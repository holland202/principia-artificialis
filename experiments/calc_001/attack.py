#!/usr/bin/env python3
"""CALC-001: my own attacks on the result, after scoring. EXPLORATORY and self-tested; no registered verdict uses this.

Each attack changes one choice I made and scores the same 4,800 tries again.
  python attack.py      a few seconds, same output every time
"""
import math
import re
from collections import Counter
from itertools import combinations

import arms as A
import score as S


def share_right(said, allowed, key):
    """The vote with ties broken at random instead of by order: the chance that it is right."""
    pool = Counter(a for i, a in enumerate(said) if a is not None and i in allowed) or Counter(a for a in said if a is not None)
    top = [a for a, c in pool.items() if c == max(pool.values())]
    return (key in top) / max(1, len(top))


def row(name, Q):
    n, everyone = len(Q), set(range(len(Q[0]["said"])))
    vote, calc = [S.right(q) for q in Q], [S.right(q, S.kept(q)) for q in Q]
    r, blind = S.compare(calc, vote), math.fsum(map(S.blind, Q)) / n
    tie_v = math.fsum(share_right(q["said"], everyone, q["key"]) for q in Q) / n
    tie_c = math.fsum(share_right(q["said"], S.kept(q), q["key"]) for q in Q) / n
    print(f"{name:52s} vote {sum(vote) / n:.1%}  placebo {blind:.1%}  calculator {sum(calc) / n:.1%}  gain {100 * r['gain']:+.1f} "
          f"(won {r['won']}, lost {r['lost']}, p {r['p']:.4f})  ties at random {100 * (tie_c - tie_v):+.1f}")


def tidy(x):
    x = float(x.replace(",", ""))
    return str(int(x)) if x == int(x) else repr(x)


Q, _ = S.load(S.DATA, registered=True)
row("as registered", Q)

other = 0
B = []
for q in Q:
    said = []
    for text, old in zip(q["text"], q["said"]):
        numbers = re.findall(A.NUMBER, text)
        new = old if old is None or "answer is" in text or not numbers else tidy(numbers[-1])
        other += new != old
        said.append(new)
    B.append({**q, "said": said})
row(f"answers read as the last number ({other} differ)", B)

strict = 0
B = []
for q in Q:
    ok = []
    for text, old in zip(q["text"], q["ok"]):
        exact = all(y and abs(S.A.value(a)[0] - float(b.replace(",", ""))) < 0.01 for a, b, y in A.sums(text))
        strict += old and not exact
        ok.append(old and exact)
    B.append({**q, "ok": ok})
row(f"no rounding to whole numbers ({strict} more rejected)", B)

B = [{**q, "ok": [ok or len(A.sums(t)) == 0 or not A.sums(t)[-1][2] is False for ok, t in zip(q["ok"], q["text"])]} for q in Q]
row("only the last sum is checked", B)

rest = [{**q, "said": [a for a in q["said"] if a is not None], "ok": [o for o, a in zip(q["ok"], q["said"]) if a is not None]} for q in Q]
fair = 0.0
for q in rest:
    ways = list(combinations(range(len(q["said"])), len(S.kept(q)))) if q["said"] else []
    fair += sum(S.right(q, set(w)) for w in ways) / len(ways) if ways else 0.0
print(f"\nplacebo dealt only among tries that gave an answer: {fair / len(Q):.1%}")
half = len(Q) // 2
for name, part in (("first 300 questions", Q[:half]), ("last 300 questions", Q[half:])):
    row(name, part)
