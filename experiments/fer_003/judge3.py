#!/usr/bin/env python3
"""FER-003, step 3: the registered predictions (docs/FER-003_PREREG.md), from the stored answers and measurements. Needs numpy only.

  python experiments/fer_003/judge3.py              exit 0 only for the recorded outcome
  python experiments/fer_003/judge3.py --sabotage   labels shuffled inside the problems; S2 must be REFUTED, exit 1
  python experiments/fer_003/judge3.py --planted    the lower half of F marked right; S1 must be REFUTED, exit 1
Exit 2: wrong usage, or a record is missing or malformed.
Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import hashlib
import json
import os
import sys
from collections import Counter

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "experiments", "fer_002"))
from judge import WEIGHTS, auc, last_number  # noqa: E402

STORE = os.path.join(ROOT, "results", "fer_003")
LINES, SAMPLES, DRAWS = range(500, 560), 10, 10000
NAMES = ("F", "F50", "movement", "length", "unsure")
RECORDED = "4abdca30a96203b298819b4b80f4672b0318d92746340f895e14980b8ec1597d"  # 6 of 9; S3, S4 and S7 are REFUTED and kept


def right(a):
    return a["finished"] and last_number(a["text"]) == float(a["key"].replace(",", ""))


def answers():
    """{(line, sample): answer}; every one exactly once, or no verdict."""
    d = {}
    for k in range(SAMPLES):
        rows = [json.loads(x) for x in open(os.path.join(STORE, f"answers_{k}.jsonl"))]
        if [x["line"] for x in rows] != list(LINES):
            raise ValueError(f"answers_{k}: a line is missing, doubled or out of order")
        d.update({(x["line"], k): x for x in rows})
    if any(len({d[i, k]["key"] for k in range(SAMPLES)}) != 1 for i in LINES):
        raise ValueError("one problem, two keys")
    return d


def mixed(d):
    return [i for i in LINES if {right(d[i, k]) for k in range(SAMPLES) if d[i, k]["finished"]} == {True, False}]


def measured(d, keep):
    """One row per finished answer of a mixed problem, in the order (problem, sample)."""
    got = {}
    for k in range(SAMPLES):
        rows = [json.loads(x) for x in open(os.path.join(STORE, f"measured_{k}.jsonl"))]
        if [x["line"] for x in rows] != [i for i in keep if d[i, k]["finished"]]:
            raise ValueError(f"measured_{k}: not exactly the finished answers of the mixed problems")
        got.update({(x["line"], k): x for x in rows})
    order = sorted(got)
    m = {k: np.array([got[o][k] for o in order], float) for k in ("length", "unsure", "movement", "parts", "parts50")}
    if not all(np.isfinite(v).all() for v in m.values()) or [len(d[o]["ids"]) for o in order] != m["length"].tolist():
        raise ValueError("a measurement is not a number or does not fit its answer")
    m["F"], m["F50"] = m.pop("parts") @ WEIGHTS, m.pop("parts50") @ WEIGHTS
    return m, order


def per_problem(x, lab, groups):
    return np.array([auc(x[g], lab[g]) for g in groups])


def shuffled(lab, groups, rng):
    s = lab.copy()
    for g in groups:
        s[g] = rng.permutation(lab[g])
    return s


def chance(x, lab, groups):
    """One-sided p of the mean within-problem AUC, and its mean under shuffled labels."""
    rng = np.random.default_rng([43, 4])
    null = np.zeros(DRAWS)
    for g in groups:
        # 1 for each (right, wrong) pair in the right order, one half for a tie
        win = (x[g][:, None] < x[g][None]) + 0.5 * (x[g][:, None] == x[g][None])
        s = rng.permuted(np.tile(lab[g], (DRAWS, 1)), axis=1).astype(float)
        null += np.einsum("di,ij,dj->d", s, win, 1 - s) / (lab[g].sum() * (~lab[g]).sum())
    null /= len(groups)
    return (1 + int((null >= per_problem(x, lab, groups).mean() - 1e-12).sum())) / (1 + DRAWS), float(null.mean())


def interval(v):
    """Mean over problems with its bootstrap interval; the same draws for every measure."""
    i = np.random.default_rng([43, 5]).integers(0, len(v), (DRAWS, len(v)))
    return float(v.mean()), *map(float, np.percentile(v[i].mean(1), [2.5, 97.5]))


def without_length(x, length, groups):
    a, b = x.copy(), np.log(length)
    for g in groups:
        a[g], b[g] = a[g] - a[g].mean(), b[g] - b[g].mean()
    return a - b * (a @ b) / (b @ b)


def choose(d, m, order, keep):
    """Right answers out of all problems: least doubt, vote, random."""
    at = {o: n for n, o in enumerate(order)}
    doubt = vote = rand = 0.0
    for i in LINES:
        done = [k for k in range(SAMPLES) if d[i, k]["finished"]]
        if not done:
            continue
        ok = {k: right(d[i, k]) for k in done}
        votes = Counter(last_number(d[i, k]["text"]) for k in done)  # most_common keeps first-come order for ties
        winner = votes.most_common(1)[0][0]
        vote += winner == float(d[i, 0]["key"].replace(",", ""))
        rand += sum(ok.values()) / len(done)
        doubt += ok[min(done, key=lambda k: m["unsure"][at[i, k]])] if i in keep else ok[done[0]]
    return doubt, vote, rand


def main(argv):
    if argv not in ([], ["--sabotage"], ["--planted"]):
        print(__doc__)
        return 2
    d = answers()
    keep = mixed(d)
    m, order = measured(d, keep)
    lab = np.array([right(d[o]) for o in order])
    where = np.array([o[0] for o in order])
    groups = [np.flatnonzero(where == i) for i in keep]
    if argv == ["--sabotage"]:
        lab = shuffled(lab, groups, np.random.default_rng(1))
    if argv == ["--planted"]:
        for g in groups:
            lab[g] = m["F"][g].argsort().argsort() < len(g) // 2
    done = sum(a["finished"] for a in d.values())
    print(f"{len(LINES)} problems, {SAMPLES} answers each: {done} finished, {sum(map(right, d.values()))} right")
    print(f"{len(keep)} mixed problems with {len(lab)} finished answers, {lab.sum()} right and {(~lab).sum()} wrong\n")

    print("            within a problem            p        length removed              pooled over problems")
    show = lambda t: f"{t[0]:.4f} [{t[1]:.4f}, {t[2]:.4f}]"  # noqa: E731
    v, w, p, r, pool = {}, {}, {}, {}, {}
    for k in NAMES:
        v[k] = per_problem(m[k], lab, groups)
        w[k], (p[k], null), pool[k] = interval(v[k]), chance(m[k], lab, groups), auc(m[k], lab)
        if k == "F":
            g3 = null
        if k != "length":
            r[k] = interval(per_problem(without_length(m[k], m["length"], groups), lab, groups))
        print(f"  {k:9s} {show(w[k])}   {p[k]:.4f}   {show(r[k]) if k in r else '-':24s}    {pool[k]:.4f}")
    signed = lambda t: f"{t[0]:+.4f} [{t[1]:+.4f}, {t[2]:+.4f}]"  # noqa: E731
    s5, s6 = interval(v["unsure"] - v["F"]), interval(v["F"] - v["length"])
    doubt, vote, rand = choose(d, m, order, keep)
    print(f"\nunsure - F   {signed(s5)}\nF - length   {signed(s6)}")
    print(f"one answer per problem, right out of {len(LINES)}: least doubt {doubt:.0f}, vote {vote:.0f}, random {rand:.1f}\n")

    gates = {"G2 at least 30 mixed problems": len(keep) >= 30, "G3 shuffled labels give one half": 0.49 <= g3 <= 0.51,
             "G4 F's interval is narrow enough": (w["F"][2] - w["F"][1]) / 2 <= 0.10}
    for k, x in gates.items():
        print(f"{k:42s}{'PASS' if x else 'FAIL'}")
    if not all(gates.values()):
        print("INSUFFICIENT_EVIDENCE: a gate failed, no prediction is judged")
        return 1
    held = {"S1": w["F"][1] <= 0.5, "S2": w["unsure"][0] > 0.5 and p["unsure"] < 0.01, "S3": pool["unsure"] - w["unsure"][0] >= 0.03,
            "S4": w["length"][0] > 0.5 and p["length"] < 0.01, "S5": s5[0] > 0 and s5[1] > 0, "S6": s6[0] < 0.03 and s6[1] <= 0,
            "S7": r["F50"][0] < 0.5 and r["F50"][2] < 0.5, "S8": r["unsure"][1] > 0.5, "S9": rand < doubt <= vote}
    for k, x in held.items():
        print(f"{k}  {'HELD' if x else 'REFUTED'}")
    print(f"VERDICT {sum(map(bool, held.values()))} of 9 as registered")
    if not argv:
        print("\nread by eye, the first ten mixed problems, first right and first wrong answer: key | end of the answer")
        for i in keep[:10]:
            for want in (True, False):
                k = next(k for k in range(SAMPLES) if d[i, k]["finished"] and right(d[i, k]) == want)
                print(f"  {i} {'right' if want else 'wrong'} {d[i, k]['key']:>7s} | {d[i, k]['text'][-75:]!r}")
    record = {"held": {k: bool(x) for k, x in held.items()}, "within": {k: round(w[k][0], 4) for k in NAMES}, "pooled": {k: round(pool[k], 4) for k in NAMES},
              "removed": {k: round(r[k][0], 4) for k in r}, "chosen": [int(doubt), int(vote), round(rand, 1)]}
    digest = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
    print(f"\nDIGEST {digest}")
    return 0 if not argv and digest == RECORDED else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("NO VERDICT:", type(e).__name__, e)
        sys.exit(2)
