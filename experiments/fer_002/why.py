#!/usr/bin/env python3
"""FER-002, EXPLORATORY: written after the result, without predictions. Why does F fail? Numpy only.

Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import re

import numpy as np

import judge as j

test, answers = j.load("test", range(500))
ok = test["finished"]
d = {k: v[ok] for k, v in test.items()}
right, n = d["right"], int(ok.sum())


def interval(f, draws=2000):
    rng, out = np.random.default_rng([43, 4]), []
    for _ in range(draws):
        i = rng.integers(0, n, n)
        out.append(f(i))
    return "[{:.4f}, {:.4f}]".format(*np.percentile(out, [2.5, 97.5]))


sharp = -d["parts"][:, 2]  # mean standard deviation of the distributions: large = sure
per_step = d["movement"] / (d["length"] - 1)
print("1. at equal length (five groups), 95 % bootstrap interval; below 0.5: the RIGHT answer has the higher value")
for name, x in (("F", d["F"]), ("F50", d["F50"]), ("movement", d["movement"]), ("unsure", d["unsure"])):
    print(f"  {name:9s} {j.within(x, d['length'], right):.4f} {interval(lambda i: j.within(x[i], d['length'][i], right[i]))}")
print("\n2. movement per step, whole set")
print(f"  AUC {j.auc(per_step, right):.4f} {interval(lambda i: j.auc(per_step[i], right[i]))}; median right {np.median(per_step[right]):.4f}, wrong {np.median(per_step[~right]):.4f} (2 is the most possible)")
print(f"  rank correlation with unsure {np.corrcoef(j.rank(per_step), j.rank(d['unsure']))[0, 1]:.4f}")
print("\n3. the note's persistence part alone, and what it measures")
print(f"  AUC {j.auc(-sharp, right):.4f}, unsure {j.auc(d['unsure'], right):.4f}, rank correlation of the two {np.corrcoef(j.rank(-sharp), j.rank(d['unsure']))[0, 1]:.4f}")

print("\n4. another way to read the answers: the first number in the last \\boxed{...}, if there is one")
other = right.copy()
for k, a in enumerate(a for a in answers if a["finished"]):
    box = re.findall(r"\\boxed\{([^\n]*)", a["text"])
    m = re.search(r"-?\d[\d,]*(?:\.\d+)?", box[-1]) if box else None
    if m:
        other[k] = float(m.group().replace(",", "")) == float(a["key"].replace(",", ""))
print(f"  labels that change: {int((other != right).sum())}; AUC then: " + ", ".join(f"{k} {j.auc(d[k], other):.4f}" for k in ("F", "F50", "movement", "length", "unsure")))
