#!/usr/bin/env python3
"""FER-004, step 3: the registered predictions (docs/FER-004_PREREG.md), from the stored answers and measurements. Needs numpy only.

  python experiments/fer_004/judge4.py                    exit 0 only for the recorded outcome
  python experiments/fer_004/judge4.py --sabotage         labels shuffled inside the problems; T1 must be REFUTED, exit 1
  python experiments/fer_004/judge4.py --planted F        the lower half of F marked right; T4 must be REFUTED, exit 1
  python experiments/fer_004/judge4.py --planted length   the shorter half marked right; T2 must be REFUTED, exit 1
  python experiments/fer_004/judge4.py --planted longer   the longer half marked right; T3 must be REFUTED, exit 1
Exit 2: wrong usage, or a record is missing or malformed.
Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import hashlib
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "experiments", "fer_003"))
import judge3 as j  # noqa: E402

STORE = os.path.join(ROOT, "results", "fer_004")
RECORDED = "086a4f38bb53fc669768c7a7cfdc20bace45627b3ee99df42a41ef3077652758"  # 7 of 7


def table(d, m, order):
    lab, where = np.array([j.right(d[o]) for o in order]), np.array([o[0] for o in order])
    return lab, [np.flatnonzero(where == i) for i in j.mixed(d)]


def precision():
    """G1: FER-003's answers, float32 as stored there against bfloat16 here."""
    d = j.answers()
    m, order = j.measured(d, j.mixed(d))
    new = {}
    for k in range(j.SAMPLES):
        rows = [json.loads(x) for x in open(os.path.join(STORE, f"g1_{k}.jsonl"))]
        if [(x["line"], x["length"]) for x in rows] != [(i, len(d[i, k]["ids"])) for i in j.mixed(d) if d[i, k]["finished"]]:
            raise ValueError(f"g1_{k}: not exactly FER-003's answers")
        new.update({(x["line"], k): x for x in rows})
    lab, groups = table(d, m, order)
    F = np.array([new[o]["parts"] for o in order], float) @ j.WEIGHTS
    unsure = np.array([new[o]["unsure"] for o in order], float)
    if not (np.isfinite(F).all() and np.isfinite(unsure).all()):
        raise ValueError("g1: a measurement is not a number")
    mean = lambda x: float(j.per_problem(x, lab, groups).mean())  # noqa: E731
    return {"F": (mean(m["F"]), mean(F)), "unsure": (mean(m["unsure"]), mean(unsure))}


def main(argv):
    if argv not in ([], ["--sabotage"], ["--planted", "F"], ["--planted", "length"], ["--planted", "longer"]):
        print(__doc__)
        return 2
    g1 = precision()
    j.STORE = STORE
    d = j.answers()
    keep = j.mixed(d)
    m, order = j.measured(d, keep)
    lab, groups = table(d, m, order)
    if argv == ["--sabotage"]:
        lab = j.shuffled(lab, groups, np.random.default_rng(1))
    if argv[:1] == ["--planted"]:
        x = -m["length"] if argv[1] == "longer" else m[argv[1]]
        for g in groups:
            lab[g] = x[g].argsort(kind="stable").argsort() < len(g) // 2
    print(f"{len(j.LINES)} problems, {j.SAMPLES} answers each: {sum(a['finished'] for a in d.values())} finished, {sum(map(j.right, d.values()))} right")
    print(f"{len(keep)} mixed problems with {len(lab)} finished answers, {lab.sum()} right and {(~lab).sum()} wrong\n")

    print("            within a problem            p        length removed              pooled over problems")
    show = lambda t: f"{t[0]:.4f} [{t[1]:.4f}, {t[2]:.4f}]"  # noqa: E731
    v, w, p, null, r, pool = {}, {}, {}, {}, {}, {}
    for k in j.NAMES:
        v[k] = j.per_problem(m[k], lab, groups)
        w[k], (p[k], null[k]), pool[k] = j.interval(v[k]), j.chance(m[k], lab, groups), j.auc(m[k], lab)
        if k != "length":
            r[k] = j.interval(j.per_problem(j.without_length(m[k], m["length"], groups), lab, groups))
        print(f"  {k:9s} {show(w[k])}   {p[k]:.4f}   {show(r[k]) if k in r else '-':24s}    {pool[k]:.4f}")
    t5 = j.interval(v["unsure"] - v["F"])
    doubt, vote, rand = j.choose(d, m, order, keep)
    print(f"\nunsure - F   {t5[0]:+.4f} [{t5[1]:+.4f}, {t5[2]:+.4f}]")
    print(f"one answer per problem, right out of {len(j.LINES)}: least doubt {doubt:.0f}, vote {vote:.0f}, random {rand:.1f}")
    print("0.5B model on FER-003's answers, float32 against bfloat16: " + ", ".join(f"{k} {a:.4f} {b:.4f}" for k, (a, b) in g1.items()) + "\n")

    half = max((w[k][2] - w[k][1]) / 2 for k in ("F", "length", "unsure"))
    gates = {"G1 bfloat16 is good enough": all(abs(a - b) <= 0.02 for a, b in g1.values()), "G2 at least 25 mixed problems": len(keep) >= 25,
             "G3 shuffled labels give one half": 0.49 <= null["F"] <= 0.51, "G4 the intervals are narrow enough": half <= 0.12}
    for k, x in gates.items():
        print(f"{k:42s}{'PASS' if x else 'FAIL'}")
    if not all(gates.values()):
        print("INSUFFICIENT_EVIDENCE: a gate failed, no prediction is judged")
        return 1
    held = {"T1": w["unsure"][0] > 0.5 and p["unsure"] < 0.01, "T2": not (w["length"][0] > 0.5 and p["length"] < 0.01), "T3": w["length"][2] >= 0.5,
            "T4": w["F"][1] <= 0.5, "T5": t5[1] > 0, "T6": r["unsure"][1] > 0.5, "T7": doubt <= vote}
    for k, x in held.items():
        print(f"{k}  {'HELD' if x else 'REFUTED'}")
    print(f"VERDICT {sum(map(bool, held.values()))} of 7 as registered")
    if not argv:
        print("\nread by eye, the first ten mixed problems, first right and first wrong answer: key | end of the answer")
        for i in keep[:10]:
            for want in (True, False):
                k = next(k for k in range(j.SAMPLES) if d[i, k]["finished"] and j.right(d[i, k]) == want)
                print(f"  {i} {'right' if want else 'wrong'} {d[i, k]['key']:>7s} | {d[i, k]['text'][-75:]!r}")
    record = {"held": {k: bool(x) for k, x in held.items()}, "within": {k: round(w[k][0], 4) for k in j.NAMES}, "pooled": {k: round(pool[k], 4) for k in j.NAMES},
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
