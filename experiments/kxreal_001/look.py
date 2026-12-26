#!/usr/bin/env python3
"""KXREAL-001, EXPLORATORY, written after the registered run: why is the gain small?
    python experiments/kxreal_001/look.py WHEEL
(a) trained and judged on the same buses (in-sample: an upper hint, never a result)
(b) how few buses carry the loss of the even split
"""
import sys
import real as r
import numpy as np

S = r.NOISE[0]
packs = r.load(r.g.load_wheel(sys.argv[1]), (S,))
for f in packs:
    res = {"fixed": {}, "trained": {}}
    for p in packs[f]:
        res["fixed"][p["name"]] = {k: r.losses(p, S, m)[0] for k, m in r.fixed_arms(p, S, np.zeros(4)).items()}
    for seed in range(3):
        res["trained"][str(seed)] = r.one(packs, f, f, S, seed, r.STEPS, None, False)
    print(f"{f}->{f} IN-SAMPLE pred", " ".join(f"{v:+.4f}" for v in r.gains(res, "pred")),
          "  oracle", f"{r.gains(res, 'oracle')[0]:+.4f}")
    per = []
    for p in packs[f]:
        L, _, C, rad = p["lab"][S]
        m = r.fixed_arms(p, S, np.zeros(4))["uniform"]
        c, _ = r.n55.allocate(m, C, float(C[np.arange(len(L)), rad].sum()))
        per.append(L[np.arange(len(L)), c])
    v = np.sort(np.concatenate(per))[::-1]
    print(f"   even split: the worst 1% of buses carry {v[:len(v)//100].sum()/v.sum():.1%} of the loss, the worst 5% {v[:len(v)//20].sum()/v.sum():.1%}")
