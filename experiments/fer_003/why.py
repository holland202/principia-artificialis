#!/usr/bin/env python3
"""FER-003, EXPLORATORY: written after the result was seen. Nothing here was predicted. Needs numpy only."""
import re

import numpy as np

import judge3 as j

d = j.answers()
keep = j.mixed(d)
m, order = j.measured(d, keep)
lab = np.array([j.right(d[o]) for o in order])
where = np.array([o[0] for o in order])
groups = [np.flatnonzero(where == i) for i in keep]


def show(x, lab=lab, groups=groups):
    return "{:.4f} [{:.4f}, {:.4f}]".format(*j.interval(j.per_problem(x, lab, groups)))


print("1. length: right minus wrong, median tokens inside each problem")
gap = np.array([np.median(m["length"][g][lab[g]]) - np.median(m["length"][g][~lab[g]]) for g in groups])
print(f"  right longer in {(gap > 0).sum()} of {len(gap)} problems, shorter in {(gap < 0).sum()}; median gap {np.median(gap):+.1f} tokens")

print("\n2. the same if an answer that hit the limit counts as wrong and as longest (problems with a right and a wrong answer then)")
rows = [(i, k) for i in j.LINES for k in range(j.SAMPLES)]
ok, ln = np.array([j.right(d[r]) for r in rows]), np.array([len(d[r]["ids"]) for r in rows], float)
gs = [g for g in np.split(np.arange(len(rows)), len(j.LINES)) if 0 < ok[g].sum() < len(g)]
print(f"  length {show(ln, ok, gs)} over {len(gs)} problems")

print("\n3. another way to read the answers: the first number in the last \\boxed{...}, if there is one")


def boxed(a):
    b = re.findall(r"\\boxed\{([^\n]*)", a["text"])
    n = re.findall(r"-?\d[\d,]*(?:\.\d+)?", b[-1]) if b else []
    return float(n[0].replace(",", "")) == float(a["key"].replace(",", "")) if n else bool(j.right(a))


lab2 = np.array([boxed(d[o]) for o in order])
g2 = [g for g in groups if 0 < lab2[g].sum() < len(g)]
print(f"  labels that change: {(lab2 != lab).sum()} of {len(lab)}")
for k in j.NAMES:
    print(f"  {k:9s} {show(m[k], lab2, g2)}")

print("\n4. problems with at least three right and three wrong answers only")
g3 = [g for g in groups if min(lab[g].sum(), (~lab[g]).sum()) >= 3]
for k in j.NAMES:
    print(f"  {k:9s} {show(m[k], lab, g3)}   ({len(g3)} problems)")

print("\n5. doubt as a sum over the answer instead of a mean per token")
print(f"  {show(m['unsure'] * m['length'])}")

print("\n6. rank correlation inside the problems, mean over problems")
r = lambda a, b: np.mean([np.corrcoef(np.unique(a[g], return_inverse=True)[1], np.unique(b[g], return_inverse=True)[1])[0, 1] for g in groups])  # noqa: E731
print(f"  F with length {r(m['F'], m['length']):.4f}, doubt with length {r(m['unsure'], m['length']):.4f}")
