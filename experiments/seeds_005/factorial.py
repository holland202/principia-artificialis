#!/usr/bin/env python3
"""SEEDS-005: more data or more training? Registered in docs/SEEDS-005_PREREG.md.

  python experiments/seeds_005/factorial.py --run        40 seeds in four new cells (about 7 minutes on two processors), writes results/seeds_005/values.json
  python experiments/seeds_005/factorial.py              judge the stored values
  python experiments/seeds_005/factorial.py --sabotage   every new cell replaced by 40/20: E1 must be REFUTED, exit 1

Exit: 0 the outcome is the one pinned in RECORDED (as registered, while nothing is pinned) | 1 not.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import hashlib
import json
import os
import statistics as st
import sys
from decimal import Decimal as D

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "experiments", "seeds_004"))
import size as S  # noqa: E402

STORE = os.path.join(ROOT, "results", "seeds_005", "values.json")
NEW = ["40/80", "480/20", "40/240", "40/960"]
# (predictions that held, digest), pinned after the first run. E5 is REFUTED and kept.
RECORDED = (["E1", "E2", "E3", "E4"], "f570b99a726c9436f0c006db16428e6b9fecebc38a047df9e2ffac3d22b5ac35")


def main(argv):
    if "--run" in argv:
        got = S.many([(k, c) for c in reversed(NEW) for k in S.SEEDS], os.cpu_count() or 1)
        with open(STORE, "w", encoding="utf-8") as f:
            json.dump({c: {str(k): got[k, c] for k in S.SEEDS} for c in NEW}, f, indent=1)
            f.write("\n")
    old = json.load(open(S.STORE, encoding="utf-8"))["table"]
    new = json.load(open(STORE, encoding="utf-8"))
    if "--sabotage" in argv:
        new = {c: old["40/20"] for c in NEW}
    v = {c: {k: D(x) for k, x in t.items()} for c, t in {**old, **new}.items()}  # a missing value stops here, loudly
    assert all(len(t) == len(S.SEEDS) for t in v.values())
    print("graphs/epochs   lowest   median  highest   loses  above +0.10")
    for c in sorted(v, key=lambda c: [int(i) for i in c.split("/")]):
        x = sorted(v[c].values())
        print("%-13s %+.4f  %+.4f  %+.4f   %5d  %5d" % (c, x[0], st.median(x), x[-1], sum(i < 0 for i in x), sum(i > D("0.10") for i in x)))

    def pair(what, a, b):
        d = sorted(v[b][k] - v[a][k] for k in v[a])
        up = sum(i > 0 for i in d)
        print("  %-46s %-7s minus %-7s median %+.4f  range %+.4f to %+.4f  higher for %d of %d" % (what, b, a, st.median(d), d[0], d[-1], up, len(d)))
        return st.median(d), up
    print("Paired by seed")
    one = pair("training alone, 4 times", "40/20", "40/80")
    pair("training alone, 12 times", "40/20", "40/240")
    pair("training alone, 48 times", "40/20", "40/960")
    two = pair("graphs 12 times, so steps 12 times", "40/20", "480/20")
    three = pair("graphs 12 times, at equal steps (few)", "40/240", "480/20")
    five = pair("graphs 12 times, at equal steps (many)", "40/960", "480/80")
    pair("graphs 12 times, at 80 epochs", "40/80", "480/80")
    held = {"E1": one[1] >= 27, "E2": two[1] >= 27, "E3": abs(three[0]) <= D("0.10"),
            "E4": st.median(v["40/960"].values()) > D("0.10"), "E5": five[1] >= 27}
    print()
    for e in held:
        print("%s  %s" % (e, "HELD" if held[e] else "REFUTED"))
    digest = hashlib.sha256(json.dumps([new, held], sort_keys=True).encode()).hexdigest()
    print("VERDICT %d of %d as registered (E6: --sabotage)\nDIGEST %s" % (sum(held.values()), len(held), digest))
    if RECORDED:
        return 0 if ([e for e in held if held[e]], digest) == RECORDED else 1
    return 0 if all(held.values()) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
