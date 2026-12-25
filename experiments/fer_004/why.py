#!/usr/bin/env python3
"""FER-004, EXPLORATORY: written after the result was seen. Nothing here was predicted. Needs numpy only."""
import re

import numpy as np

import judge4 as q
from judge4 import j


def load():
    d = j.answers()
    m, order = j.measured(d, j.mixed(d))
    lab, groups = q.table(d, m, order)
    return d, m, order, lab, dict(zip(j.mixed(d), groups))


def show(x, lab, groups):
    return "{:.4f} [{:.4f}, {:.4f}]".format(*j.interval(j.per_problem(x, lab, groups)))


small = load()  # FER-003's 0.5B model
j.STORE = q.STORE
large = load()
d, m, order, lab, groups = large
KEYS = ("F", "length", "unsure")

print("1. problems with at least three right and three wrong answers only")
g3 = [g for g in groups.values() if min(lab[g].sum(), (~lab[g]).sum()) >= 3]
for k in KEYS:
    print(f"  {k:7s} {show(m[k], lab, g3)}   ({len(g3)} problems)")

print("\n2. 1.5B minus 0.5B; each model's mixed problems drawn on their own")
rng = np.random.default_rng([43, 6])
per = {k: [j.per_problem(s[1][k], s[3], list(s[4].values())) for s in (small, large)] for k in KEYS}
for k in KEYS:
    a, b = (v[rng.integers(0, len(v), (j.DRAWS, len(v)))].mean(1) for v in per[k])
    lo, hi = np.percentile(b - a, [2.5, 97.5])
    print(f"  {k:7s} {per[k][1].mean() - per[k][0].mean():+.4f} [{lo:+.4f}, {hi:+.4f}]")

both = sorted(set(small[4]) & set(groups))
print(f"\n3. only the {len(both)} problems that are mixed for both models: 0.5B, 1.5B, difference")
for k in KEYS:
    a, b = (j.per_problem(s[1][k], s[3], [s[4][i] for i in both]) for s in (small, large))
    print("  {:7s} {:.4f}  {:.4f}  {:+.4f} [{:+.4f}, {:+.4f}]".format(k, a.mean(), b.mean(), *j.interval(b - a)))

print("\n4. another way to read the answers: spaces inside a number closed ('22, 500'), and the last \\boxed{...} first")


def other(a):
    text = re.sub(r"(\d,) (?=\d{3}\b)", r"\1", a["text"])
    n = [x for b in re.findall(r"\\boxed\{([^\n]*)", text)[-1:] for x in re.findall(r"-?\d[\d,]*(?:\.\d+)?", b)[:1]] or re.findall(r"-?\d[\d,]*(?:\.\d+)?", text)[-1:]
    return bool(n) and float(n[0].replace(",", "")) == float(a["key"].replace(",", ""))


lab2 = np.array([other(d[o]) for o in order])
print(f"  labels that change: {(lab2 != lab).sum()} of {len(lab)}")
for k in KEYS:
    print(f"  {k:7s} {show(m[k], lab2, [g for g in groups.values() if 0 < lab2[g].sum() < len(g)])}")

print("\n5. leaving out one problem at a time: smallest and largest value")
for k in KEYS:
    v = per[k][1]
    left = (v.sum() - v) / (len(v) - 1)
    print(f"  {k:7s} {left.min():.4f} to {left.max():.4f}")

print("\n6. how many wrong answers a mixed problem has, 0.5B and 1.5B")
for name, s in (("0.5B", small), ("1.5B", large)):
    n = [int((~s[3][g]).sum()) for g in s[4].values()]
    print(f"  {name}  one or two wrong: {sum(x <= 2 for x in n)}, three to seven: {sum(3 <= x <= 7 for x in n)}, eight or nine: {sum(x >= 8 for x in n)}")
