#!/usr/bin/env python3
"""NEED-002: when the need does not follow from the shape, does a table of ball sizes beat an arm that never sees the shape?
Registered in docs/NEED-002_PREREG.md, after NEED-001's main prediction failed.

  python experiments/need_002/rival.py --run          seeds 5541 to 5580 (about a minute), writes results/need_002/values.json
  python experiments/need_002/rival.py                judge the stored values
  python experiments/need_002/rival.py --sabotage     the table of the random world is replaced by that of the note's world; must exit 1
  python experiments/need_002/rival.py --recheck 5541 one seed again

Worlds and arms are NEED-001's, without the networks. Exit: 0 the outcome pinned in RECORDED | 1 another outcome.
Claude (Anthropic), at Chad Holland's direction. SELF-TESTED only.
"""
import functools
import hashlib
import json
import os
import statistics as st
import sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "experiments", "need_001"))
import need as A  # noqa: E402

STORE = os.path.join(ROOT, "results", "need_002", "values.json")
SEEDS = list(range(5541, 5581))
RECORDED = (["R1", "R2", "R3", "R4"], "ed195fcc68ad8881782c5ebf3aa01859b209d7d9f0050db0bea8112d4002a422")  # pinned after the one registered run


def main(argv):
    run = functools.partial(A.one, networks=False)
    if "--recheck" in argv:
        s = int(argv[argv.index("--recheck") + 1])
        new, old = run(s)[1], json.load(open(STORE))[str(s)]
        worst = max(abs(new[k][a] - old[k][a]) for k in old for a in old[k])
        print(f"seed {s} again: largest difference {worst:.4f}")
        return 0 if worst <= 0.0005 else 1  # no network here, so only the last digit may move
    if "--run" in argv:
        with ProcessPoolExecutor() as pool:
            got = dict(pool.map(run, SEEDS))
        with open(STORE, "w") as f:
            json.dump({str(s): got[s] for s in SEEDS}, f, indent=0)
            f.write("\n")
    values = {int(k): v for k, v in json.load(open(STORE)).items()}
    assert sorted(values) == SEEDS
    if "--sabotage" in argv:
        values = {s: {**v, "0.0": {**v["0.0"], "table_balls": v["1.0"]["table_balls"]}} for s, v in values.items()}
    print("table of ball sizes minus the arm that never sees the shape (medians of 40 seeds, lowest and highest)")
    d = {}
    for k in ("1.0", "0.5", "0.0"):
        d[k] = [values[s][k]["table_balls"] - values[s][k]["no_hint"] for s in SEEDS]
        print("  need tied to shape %3d%%: %+.4f [%+.4f, %+.4f], higher in %d" % (100 * float(k), st.median(d[k]), min(d[k]), max(d[k]), sum(x > 0 for x in d[k])))
    n = {"R1": sum(abs(x) < 0.06 for x in d["0.0"]), "R2": sum(x > 0 for x in d["0.0"]),
         "R3": sum(x > 0.10 for x in d["0.5"]), "R4": sum(x > 1 for x in d["1.0"])}
    held = {"R1": n["R1"] >= 36, "R2": 10 <= n["R2"] <= 30, "R3": n["R3"] >= 36, "R4": n["R4"] >= 36}
    text = {"R1": "MAIN. shape says nothing: the two differ by less than 0.06", "R2": "shape says nothing: the table is higher in 10 to 30 of 40",
            "R3": "at 50% the table is ahead by more than 0.10", "R4": "the note's world: the table is ahead by more than 1"}
    print("\n" + "\n".join(f"{k}  {'HELD' if held[k] else 'REFUTED'}  {n[k]} of 40  {text[k]}" for k in held))
    digest = hashlib.sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()
    print("VERDICT %d of 4 as registered\nDIGEST %s" % (sum(held.values()), digest))
    return 0 if ([k for k in held if held[k]], digest) == RECORDED else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
