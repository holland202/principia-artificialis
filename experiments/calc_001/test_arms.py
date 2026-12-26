#!/usr/bin/env python3
"""Property tests for arms.py: many random cases, no answer key. python test_arms.py      exit 0 if all hold, else 1

The expected verdict follows from how each case is built: a sum is written down with its true value, or with a wrong one.
"""
import random
import sys
from collections import Counter
from fractions import Fraction

import arms as A

rng, seen, bad = random.Random(20261226), Counter(), []
UNITS = ["", " boxes", " miles per hour", " dollars", " cookies per tray", "/batch"]


def write(n, unit):
    style = rng.randrange(4)
    s = f"{n:,}" if style == 1 else f"${n}" if style == 2 else f"{n}.00" if style == 3 and rng.random() < 0.3 else str(n)
    return s + unit


def case():
    """(a line with one sum, its true value, which kind it is)"""
    a, b, c = rng.randint(1, 2000), rng.randint(1, 60), rng.randint(1, 40)
    kind = rng.choice(["plus", "minus", "times", "over", "percent", "two", "bracket"])
    ua, ub = rng.choice(UNITS), rng.choice(UNITS)
    if kind == "over":
        a = b * rng.randint(1, 50)
    left, true = {
        "plus": (f"{write(a, ua)} + {write(b, ub)}", Fraction(a + b)),
        "minus": (f"{write(a + b, ua)} - {write(b, ub)}", Fraction(a)),
        "times": (f"{write(a, ua)} {rng.choice(['*', 'x', chr(215)])} {write(b, ub)}", Fraction(a * b)),
        "over": (f"{write(a, ua)} {rng.choice(['/', chr(247)])} {write(b, ub)}", Fraction(a, b)),
        "percent": (f"{b}% * {a}", Fraction(a * b, 100)),
        "two": (f"{a} + {b} * {c}", Fraction(a + b * c)),
        "bracket": (f"({a} + {b}) * {c}", Fraction((a + b) * c))}[kind]
    return rng.choice(["", "", "Then she has ", "2 years ago he had "]) + left, true, kind


def number(x, places=2):
    return str(int(x)) if x == int(x) else f"{float(x):.{places}f}"


def expect(name, text, want):
    got = [ok for _, _, ok in A.sums(text)]
    seen[name] += 1
    if got != want:
        bad.append((name, text, got, want))


for _ in range(20000):
    line, true, kind = case()
    unit = rng.choice(["", " boxes", "."])
    expect(f"right {kind}", f"{line} = {number(true)}{unit}", [True])
    off = true + rng.choice([-1, 1]) * rng.randint(1, 30)
    if off >= 0:
        expect(f"wrong {kind}", f"{line} = {number(off)}{unit}", [False])
    expect("chain, right", f"{line} = {number(true, 6)} + 0 = {number(true)}", [True, True] if true == int(true) else [abs(true - Fraction(number(true, 6))) < Fraction(1, 10**6) * max(1, abs(true)), True])
    wrong_link = int(true) + rng.randint(2, 9)
    expect("chain, broken", f"{line} = {wrong_link} + 0 = {wrong_link}", [False, True])
    x, y, d = rng.randint(1, 500), rng.choice([3, 7, 9, 11, 13]), rng.randint(1, 3)
    if x % y:
        near = round(x / y, d)
        expect("rounded as shown", f"{x} / {y} = {near:.{d}f}", [True])
        expect("last digit off by one", f"{x} / {y} = {near + rng.choice([-1, 1]) * 10 ** -d:.{d}f}", [False])
for right, wrong in ((r, w) for r in range(4) for w in range(4)):
    text = "\n".join(rng.sample(["2 + 3 = 5"] * right + ["2 + 3 = 6"] * wrong, right + wrong))
    seen["one wrong sum rejects a try"] += 1
    bad += [] if A.accepts(text) == (wrong == 0) else [("one wrong sum rejects a try", text, A.accepts(text), wrong == 0)]
for text in ("5 + 3y = 20", "2 * 3n = 12", "x + 5 = 30", "2x = 14", "Ann = 14", "12 apples", "", "= 5", "6 cartons = $6.00", "5 / 0 = 0",
             "72 * 210 = 1,5120", "3 * 4 = 1,2"):
    expect("nothing to check", text, [])
for _ in range(5000):
    n = rng.randint(1, 9)
    answers = [rng.choice(["1", "2", "3", None]) for _ in range(n)]
    allowed = {i for i in range(n) if rng.random() < 0.6}
    free = A.vote(answers)
    count = Counter(a for a in answers if a is not None)
    checks = {
        "vote is a most frequent answer": free is None and not count or count and count[free] == max(count.values()),
        "all allowed is the plain vote": A.vote(answers, set(range(n))) == free,
        "none allowed is the plain vote": A.vote(answers, set()) == free,
        "only allowed tries are heard": A.vote(answers, allowed) == (A.vote([answers[i] for i in sorted(allowed)])
                                                                     if any(answers[i] for i in allowed) else free),
        "a tie goes to the first": free is None or answers.index(free) == min(answers.index(a) for a in count if count[a] == count[free])}
    for name, ok in checks.items():
        seen[name] += 1
        bad += [] if ok else [(name, answers, allowed, free)]
for text, want in (("The answer is 72.", "72"), ("The answer is $1,234.50", "1234.5"), ("so the answer is 12.0", "12"), ("3 * 4 = 12 boxes", "12"),
                   ("The answer is -5", "-5"), ("no number", None), ("The answer is 3. The answer is 4.", "4")):
    seen["final answer"] += 1
    bad += [] if A.final(text) == want else [("final answer", text, A.final(text), want)]
for name in sorted(seen):
    print(f"{seen[name]:6d}  {name}")
for b in bad[:8]:
    print("FAILED", b)
print(f"{sum(seen.values())} checks, {len(bad)} failed")
sys.exit(1 if bad else 0)
