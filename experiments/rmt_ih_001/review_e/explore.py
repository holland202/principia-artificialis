"""Numbers of the six stored exploratory models that the plan's bars rest on."""
import glob, importlib.util, json, sys
import numpy as np
def load(path):
    s = importlib.util.spec_from_file_location("old", path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
old = load(sys.argv[1] + "/experiments/rmt_ih_001/check_e.py"); docs = [json.load(open(f)) for f in sorted(glob.glob(sys.argv[1] + "/results/rmt_ih_001/partE_exploration/*.json"))]
for d in docs:
    rows = d["rows"]; st = [r["step"] for r in rows]; end = rows[-1]
    print(d["arm"], d["seed"], f"acc {end['acc']:.3f} own {end['borrowed']['layer 2']['own']:.3f} fixed {end['fixed_acc']:.3f} gain", end.get("gain") and round(end["gain"], 3), f"gap {d['gap']:.2e}")
    if d["arm"] == "repeat":
        for k in (2, 3):
            t = [r["top"][k] for r in rows]; f = [r["follow"][1][k - 2] for r in rows]; size, i = old.fall(t); on = next(j for j in range(41) if f[j] >= 0.15); x = np.maximum.accumulate(t) - t
            print(f"   head {k}: largest fall {size:.2f}, maximum at step {st[i]}, share first at 0.15 at step {st[on]}, difference {st[i] - st[on]}, lowest point at step {st[int(np.argmax(x))]}")
R = {}
for d in docs: R.setdefault(d["arm"], {})[d["seed"]] = old.one(d["rows"])
for need in (5, 2):
    for swap in (False, True):
        Q = dict(repeat=R["fixed"], fixed=R["repeat"], shuffled=R["repeat"]) if swap else R
        print(f"bar {need}, {'arms swapped' if swap else 'arms as trained'}: held", [k for k, (v, _) in old.verdicts(Q, need).items() if v])
from math import comb
print("chance that 5 of 6 or more hold if one seed holds with p:", {p: round(sum(comb(6, k) * p**k * (1 - p)**(6 - k) for k in (5, 6)), 3) for p in (0.3, 0.5, 0.7, 0.9)})
def low(k):          # one-sided 95 percent lower limit for the share of seeds (Clopper-Pearson), by bisection
    a, b = 0.0, 1.0
    for _ in range(60):
        m = (a + b) / 2; tail = sum(comb(6, j) * m**j * (1 - m)**(6 - j) for j in range(k, 7)); a, b = (m, b) if tail < 0.05 else (a, m)
    return a
print("95 percent lower limit for the share of seeds: 5 of 6 ->", round(low(5), 3), " 6 of 6 ->", round(low(6), 3), "| E8 if the two arms did not differ: 1 in", comb(12, 6))
