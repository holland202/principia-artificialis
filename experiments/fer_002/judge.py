#!/usr/bin/env python3
"""FER-002, step 3: the registered predictions (docs/FER-002_PREREG.md), from the stored measurements. Needs numpy only.

  python experiments/fer_002/judge.py              exit 0 only for the recorded outcome
  python experiments/fer_002/judge.py --sabotage   labels shuffled once; must exit 1
  python experiments/fer_002/judge.py --planted    the lower half of F marked right; R1 must be REFUTED, exit 1
Exit 2: wrong usage, or a record is missing or malformed.
Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import hashlib
import json
import os
import re
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STORE = os.path.join(ROOT, "results", "fer_002")
WEIGHTS = np.array([0.1, 1.0, 1.0, 0.5])
DRAWS = 10000
RECORDED = "31713a9f62d9318a9ee64f302b8093a76733640baf9a0e91cd120c7c86b9fe2f"  # 7 of 9; R2 and R7 are REFUTED and kept


def last_number(text):
    found = re.findall(r"-?\d[\d,]*(?:\.\d+)?", text)
    return float(found[-1].replace(",", "")) if found else None


def load(split, lines):
    """Answers and measurements side by side; every line exactly once, or no verdict."""
    a = [json.loads(x) for x in open(os.path.join(STORE, f"answers_{split}.jsonl"))]
    m = [json.loads(x) for x in open(os.path.join(STORE, f"measured_{split}.jsonl"))]
    if [x["line"] for x in a] != list(lines) or [x["line"] for x in m] != list(lines):
        raise ValueError(f"{split}: a line is missing, doubled or out of order")
    d = {k: np.array([x[k] for x in m], float) for k in ("length", "unsure", "movement", "parts", "parts50", "curvature_shuffled")}
    if not all(np.isfinite(v).all() for v in d.values()) or [len(x["ids"]) for x in a] != d["length"].tolist():
        raise ValueError(f"{split}: a measurement is not a number or does not fit its answer")
    d["F"], d["F50"] = d["parts"] @ WEIGHTS, d["parts50"] @ WEIGHTS
    d["finished"] = np.array([x["finished"] for x in a])
    d["right"] = np.array([x["finished"] and last_number(x["text"]) == float(x["key"].replace(",", "")) for x in a])
    return d, a


def auc(x, right):
    """Share of (right, wrong) pairs in which the right one is lower, ties one half."""
    r, w = np.sort(x[right]), x[~right]
    below, upto = np.searchsorted(r, w, "left"), np.searchsorted(r, w, "right")
    return float((below + upto).sum() / 2 / (len(r) * len(w)))


def chance(x, right):
    """One-sided p of AUC above 0.5, and the mean AUC under shuffled labels."""
    rng = np.random.default_rng([43, 2])
    null = np.array([auc(x, rng.permutation(right)) for _ in range(DRAWS)])
    return (1 + int((null >= auc(x, right)).sum())) / (1 + DRAWS), float(null.mean())


def gain(x, y, right):
    """AUC(x) - AUC(y) with a bootstrap interval over problems."""
    rng, n, d = np.random.default_rng([43, 3]), len(right), []
    while len(d) < DRAWS:
        i = rng.integers(0, n, n)
        if 0 < right[i].sum() < n:
            d.append(auc(x[i], right[i]) - auc(y[i], right[i]))
    return auc(x, right) - auc(y, right), *np.percentile(d, [2.5, 97.5])


def within(x, length, right):
    """AUC over the pairs whose two answers are in the same fifth by length."""
    group = np.empty(len(x), int)
    group[np.lexsort((np.arange(len(x)), length))] = np.arange(len(x)) * 5 // len(x)
    pairs = wins = 0
    for g in range(5):
        k = group == g
        n = right[k].sum() * (~right[k]).sum()
        if n:
            pairs, wins = pairs + n, wins + n * auc(x[k], right[k])
    return float(wins / pairs)


def rank(x):
    return np.unique(x, return_inverse=True)[1].astype(float)


def fit(X, right):
    """Ridge logistic regression by Newton steps: 'wrong' from standardised columns."""
    mean, sd = X.mean(0), X.std(0)
    Z = np.column_stack([(X - mean) / sd, np.ones(len(X))])
    ridge, b = np.diag([1.0] * X.shape[1] + [0.0]), np.zeros(X.shape[1] + 1)
    for _ in range(50):
        p = 1 / (1 + np.exp(-Z @ b))
        b = b - np.linalg.solve(Z.T @ (Z * (p * (1 - p))[:, None]) + ridge, Z.T @ (p - ~right) + ridge @ b)
    return b[:-1], lambda Y: (Y - mean) / sd @ b[:-1]


def main(argv):
    if argv not in ([], ["--sabotage"], ["--planted"]):
        print(__doc__)
        return 2
    test, answers = load("test", range(500))
    train, _ = load("train", range(1000, 1200))
    ok, tr = test["finished"], train["finished"]
    d = {k: v[ok] for k, v in test.items()}
    if argv == ["--sabotage"]:
        d["right"] = np.random.default_rng(1).permutation(d["right"])
    if argv == ["--planted"]:
        d["right"] = d["F"] < np.median(d["F"])
    right = d["right"]
    print(f"test: {ok.sum()} of 500 finished, {right.sum()} right and {(~right).sum()} wrong; training: {tr.sum()} of 200 finished, {train['right'][tr].sum()} right")
    print(f"length, median: right {np.median(d['length'][right]):.0f}, wrong {np.median(d['length'][~right]):.0f} tokens\n")

    print("            AUC     p        within length groups   all 500, unfinished counted as wrong")
    a, p, w = {}, {}, {}
    for k in ("F", "F50", "movement", "length", "unsure"):
        a[k], (p[k], null), w[k] = auc(d[k], right), chance(d[k], right), within(d[k], d["length"], right)
        if k == "F":
            shuffled = null
        print(f"  {k:9s} {a[k]:.4f}  {p[k]:.4f}   {w[k]:.4f}                 {auc(test[k], test['right']):.4f}")
    parts = [auc(d["parts"][:, i], right) for i in range(4)]
    print("  parts of F alone: " + ", ".join(f"{n} {x:.4f}" for n, x in zip(("curvature", "entropy production", "persistence", "gaps"), parts)))
    print("  share of F's spread, sd of each weighted part: " + ", ".join(f"{x:.4g}" for x in (d["parts"] * WEIGHTS).std(0)))

    g3, g5 = gain(d["F"], d["length"], right), gain(d["unsure"], d["F"], right)
    corr = float(np.corrcoef(rank(d["F"]), rank(d["parts"][:, 0]))[0, 1])
    other = [auc(np.column_stack([d["curvature_shuffled"][:, i], d["parts"][:, 1:]]) @ WEIGHTS, right) for i in range(3)]
    b, F_fit = fit(train["parts"][tr], train["right"][tr])
    c, rival = fit(np.column_stack([train["length"], train["unsure"]])[tr], train["right"][tr])
    xf, xr = F_fit(d["parts"]), rival(np.column_stack([d["length"], d["unsure"]]))
    g8 = gain(xf, xr, right)
    show = lambda g: f"{g[0]:+.4f} [{g[1]:+.4f}, {g[2]:+.4f}]"  # noqa: E731
    print(f"\nF - length          {show(g3)}\nunsure - F          {show(g5)}")
    print(f"fitted F {auc(xf, right):.4f}, fitted rival {auc(xr, right):.4f}, difference {show(g8)}")
    print("fitted weights (standardised; the note wants all four above 0): " + ", ".join(f"{x:+.3f}" for x in b) + "; rival: " + ", ".join(f"{x:+.3f}" for x in c))
    print(f"rank correlation of F with its curvature part {corr:.4f}, with length {np.corrcoef(rank(d['F']), rank(d['length']))[0, 1]:.4f}")
    print("AUC of F with the token numbers shuffled: " + ", ".join(f"{x:.4f}" for x in other) + "\n")

    gates = {"G2 one of the rivals beats a coin toss": min(p[k] for k in ("movement", "length", "unsure")) < 0.01,
             "G3 shuffled labels give one": 0.49 <= shuffled <= 0.51,
             "G4 at least 100 on each side": min(right.sum(), (~right).sum()) >= 100}
    for k, v in gates.items():
        print(f"{k:42s}{'PASS' if v else 'FAIL'}")
    held = {"R1": a["F"] < 0.80, "R2": a["F"] > 0.5 and p["F"] < 0.01, "R3": g3[0] < 0.03 and g3[1] <= 0, "R4": w["F"] < 0.60,
            "R5": g5[0] >= 0.03, "R6": corr >= 0.99, "R7": all(abs(x - a["F"]) < 0.03 for x in other),
            "R8": g8[0] < 0.03 and g8[1] <= 0, "R9": bool((b <= 0).any())}
    if not all(gates.values()):
        print("INSUFFICIENT_EVIDENCE: a gate failed, no prediction is judged")
        return 1
    for k, v in held.items():
        print(f"{k}  {'HELD' if v else 'REFUTED'}")
    print(f"VERDICT {sum(map(bool, held.values()))} of 9 as registered")
    if not argv:
        for want in (True, False):
            print(f"\nread by eye, the first ten marked {'right' if want else 'wrong'}: key | end of the answer")
            for i in [i for i in range(500) if ok[i] and test["right"][i] == want][:10]:
                print(f"  {answers[i]['line']:3d} {answers[i]['key']:>7s} | {answers[i]['text'][-75:]!r}")
    keep = {"held": {k: bool(v) for k, v in held.items()}, "auc": {k: round(v, 4) for k, v in a.items()}, "within": {k: round(v, 4) for k, v in w.items()}}
    digest = hashlib.sha256(json.dumps(keep, sort_keys=True).encode()).hexdigest()
    print(f"\nDIGEST {digest}")
    return 0 if not argv and digest == RECORDED else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("NO VERDICT:", type(e).__name__, e)
        sys.exit(2)
