#!/usr/bin/env python3
"""KXREAL-001, EXPLORATORY, after the run: on how many buses does the predictor's gain over the even split rest?
Asked by Claude Duet, who noticed that the results page inferred it from where the LOSS sits.

    python experiments/kxreal_001/where.py WHEEL       about four minutes; prints, stores nothing

Per bus: loss of the even split minus loss of pred, noise 0.1, ten seeds. The sums must give the stored gains.
"""
import json
import os
import statistics as st
import sys

import real as r
import numpy as np

packs = r.load(r.g.load_wheel(sys.argv[1]), r.NOISE[:1])
key = r.NOISE[0]
stored = json.load(open(os.path.join(r.OUT, "values.json")))


def per_bus(p, marg):
    L, _, C, best = p["lab"][key]
    i = np.arange(len(L))
    c, _ = r.n55.allocate(marg, C, float(C[i, best].sum()))
    return np.asarray(L)[i, c]


for a, b in r.WAYS:
    base = np.concatenate([per_bus(p, r.fixed_arms(p, key, np.zeros(r.n55.CMAX))["uniform"]) for p in packs[b]])
    Z = np.concatenate([p["Z"] for p in packs[a]])
    E = np.concatenate([p["lab"][key][1] for p in packs[a]])
    rows = []
    for s in r.SEEDS:
        f = r.fit(Z, E, s, r.STEPS)
        d = base - np.concatenate([per_bus(p, f(p["Z"])) for p in packs[b]])
        n, order = len(d), np.argsort(-np.abs(d))
        k = n // 100
        rest = order[k:]
        rows.append([d.sum() / base.sum(), (d > 0).mean(), (d < 0).mean(), np.abs(d)[order[:k]].sum() / np.abs(d).sum(), d[rest].sum() / base[rest].sum()])
        assert abs(rows[-1][0] - r.gains(stored["runs"][f"{key} {a}->{b}"], "pred")[s]) < 1e-5
    print(f"\n{a}->{b}, {n} buses, the 1% ({k}) on which pred and the even split differ most")
    print("  seed   gain   buses better  worse   share of all differences in that 1%   gain without that 1%")
    for s, x in enumerate(rows):
        print("  %d    %+.4f   %.3f       %.3f   %.3f                                 %+.4f" % (s, *x))
    print("  median %+.4f  %.3f       %.3f   %.3f                                 %+.4f" % tuple(st.median(x[i] for x in rows) for i in range(5)))
    print("  the sign of the gain changes without them in %d of 10 seeds" % sum((x[0] > 0) != (x[4] > 0) for x in rows), flush=True)
