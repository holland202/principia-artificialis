#!/usr/bin/env python3
"""SEEDS-007: do the closest calls flip with other random numbers? Registered in docs/SEEDS-007_PREREG.md. The three calls were named by Claude Duet.

  python experiments/seeds_007/close_calls.py              runs everything (a few minutes); exit 0 only for the recorded outcome
  python experiments/seeds_007/close_calls.py --sabotage   note 064's arm B3 takes the threshold of another batch; must exit 1

Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import concurrent.futures as cf
import hashlib
import json
import os
import random
import re
import sys
import types

from scipy.stats import f as fisher

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "experiments", "seeds_001"), os.path.join(ROOT, "scripts")]
import new_seeds as T  # noqa: E402

DUET, HUNDRED = [1009, 31337, 271828, 524287, 999983], [1000 * i for i in range(1, 101)]
RECORDED = "63e5d892bb8a18bc47f43a6d2d54d9ef2ce14371c3699b4fc774636e889de6bb"


def note044(n):
    text = T.run(n, os.path.join("scripts", "note044_reference.py"), [], ROOT)[1]
    return [float(x) for x in re.findall(r"AUC = ([\d.]+)", text)], re.findall(r"^C[123] .*(True|False)$", re.sub(r"\n(?!C\d|junk|edge|PROTOCOL|\n)", " ", text), re.M)


def note061(n):
    text = T.run(n, os.path.join("scripts", "note061_reference.py"), ["."], ROOT)[1]
    return [int(re.search(r"^  %s +(\d+)/82" % arm, text, re.M)[1]) for arm in ("FLAT", "TOC")]


def note064(n):
    """The thresholds of B2 and B3 for the 100 batches of world TRUE, every seed moved by n."""
    import note064_reference as N
    N.random = types.SimpleNamespace(Random=lambda seed: random.Random(seed + n))
    out = []
    for seed in N.SEEDS:
        store, cur = N.feedback_batch(seed, "TRUE")
        out.append([N.run_arm(arm, store, cur, seed, "TRUE") for arm in ("B2", "B3")])
    return out


def main(argv):
    if argv not in ([], ["--sabotage"]):
        print(__doc__)
        return 2
    import note064_reference as N
    with cf.ProcessPoolExecutor(os.cpu_count() or 1) as ex:
        a, b, c = (list(ex.map(fn, [0] + shifts)) for fn, shifts in ((note044, HUNDRED), (note061, DUET), (note064, DUET)))
    if argv:
        c = [[[two, run[(i + 1) % len(run)][0]] for i, (two, _) in enumerate(run)] for run in c]
    worth = {t: N.utility(t, N.C_FEEDBACK) - N.utility(N.TAU0, N.C_FEEDBACK) for t in N.GRID}
    exact = float(fisher.sf(1 / 2.2 ** 2, 9, 9))
    aucs = sorted(x[0][0] for x in a[1:])
    as_recorded = [sum(x[1][i] == a[0][1][i] for x in a[1:]) for i in range(3)]
    print("044  shift 0: AUC %s, C1 to C3 %s" % (a[0][0], a[0][1]))
    print("     exact AUC over endless data: %.6f" % exact)
    print("     100 shifts: AUC min %.3f, median %.4f, max %.3f; as recorded: C1 %d, C2 %d, C3 %d of 100" % (aucs[0], (aucs[49] + aucs[50]) / 2, aucs[-1], *as_recorded))
    print("061  FLAT and TOC at shift 0 and Duet's five: %s" % b)
    gains, odd, harmful = [], 0, 0
    for n, run in zip([0] + DUET, c):
        g2, g3 = (sum(worth[t[i]] for t in run) / len(run) for i in (0, 1))
        gains.append([round(g2, 4), round(g3, 4)])
        if n:
            odd += sum(t3 not in (t2, N.TAU0) for t2, t3 in run)
            harmful += sum(worth[t2] < -1e-12 for t2, _ in run)
        print("064  shift %-7d gain B2 %.4f, B3 %.4f, difference %+.4f; B3 blocked %d of B2's %d changes" % (
            n, g2, g3, g2 - g3, sum(t2 != N.TAU0 and t3 == N.TAU0 for t2, t3 in run), sum(t2 != N.TAU0 for t2, _ in run)))
    print("064  in 500 batches: B3's threshold is neither B2's nor 0.7 in %d; B2's is harmful in %d" % (odd, harmful))
    held = {
        "V0": a[0] == ([0.984, 0.510], ["False", "True", "True"]) and b[0] == [37, 36] and gains[0] == [0.1367, 0.1340],
        "V1": 0.980 <= exact <= 0.988,
        "V2": 85 <= as_recorded[0] <= 99,
        "V3": as_recorded[1:] == [100, 100],
        "V4": all(x == [37, 36] for x in b[1:]),
        "V5": odd == 0 and harmful == 0 and all(g3 <= g2 for g2, g3 in gains[1:]),
    }
    print()
    for k, v in held.items():
        print("%s  %s" % (k, "HELD" if v else "REFUTED"))
    print("VERDICT %d of 6 as registered (V6: --sabotage)" % sum(held.values()))
    digest = hashlib.sha256(json.dumps([held, round(exact, 6), aucs, as_recorded, b, gains, odd, harmful]).encode()).hexdigest()
    print("DIGEST %s" % digest)
    return 0 if digest == RECORDED else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
