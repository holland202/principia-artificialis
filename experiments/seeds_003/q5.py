#!/usr/bin/env python3
"""SEEDS-003, EXPLORATORY (not registered): how often is note 065's arm R3v harmful when the source sees which cases are audited (Q5)?

  python experiments/seeds_003/q5.py      the note's 100 batches and the 20 shifts of SEEDS-003, with the note's own functions. It judges nothing: always exit 0.

Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import concurrent.futures as cf
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(os.path.dirname(HERE)), "scripts")]
import blind_spot as B  # noqa: E402
import note065_reference as N  # noqa: E402


class Moved:
    """random, with every seed moved by n, as new_seeds.py does it"""
    def __init__(self, n):
        self.n = n

    def Random(self, seed):
        return B.T.sys.modules["random"].Random(seed + self.n)


def harmful(n):
    N.random = Moved(n)
    base = N.utility(N.TAU0)
    bad = {}
    out = []
    for seed in range(100):
        rows, root_of = N.batch(N.world(seed), "AUDIT_AWARE")
        t = N.run_arm("R3v", rows, root_of, seed)
        if t not in bad:
            bad[t] = N.utility(t) - base < -1e-12
        out.append(bad[t])
    return n, sum(out)


if __name__ == "__main__":
    import random  # noqa: F401  (Moved finds it in sys.modules)
    with cf.ProcessPoolExecutor(os.cpu_count() or 1) as ex:
        got = dict(ex.map(harmful, [0] + B.SHIFTS["065"]))
    print("harmful out of 100 batches, the note's own seeds: %d" % got.pop(0))
    print("the 20 shifts: %s" % " ".join("%d:%d" % kv for kv in got.items()))
    print("all 20 together: %d of %d; at or above the bar of 90: %d of 20; lowest %d, highest %d" % (
        sum(got.values()), 100 * len(got), sum(v >= 90 for v in got.values()), min(got.values()), max(got.values())))
