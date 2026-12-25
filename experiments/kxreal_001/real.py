#!/usr/bin/env python3
"""KXREAL-001: note 055's allocation on real power grids.
Registration: docs/KXREAL-001_PREREG.md, and the rival `hop` added before the run in
docs/KXREAL-001_DEVIATION_1.md

    python experiments/kxreal_001/real.py --run WHEEL       compute and store (about 10 minutes)
    python experiments/kxreal_001/real.py                   judge the stored values
    python experiments/kxreal_001/real.py --recheck WHEEL   PL->FR, seed 0, must match the store
    python experiments/kxreal_001/real.py --smoke WHEEL     made-up signal, small, stores nothing
    add --sabotage: features replaced by a constant (stored separately)
"""
import hashlib
import json
import math
import os
import statistics as st
import sys

os.environ.setdefault("OPENBLAS_CORETYPE", "Haswell")   # SEEDS-004 D1: the kernel moves the numbers
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import grids as g  # noqa: E402

n55 = g.n55
OUT = os.path.join(g.HERE, "..", "..", "results", "kxreal_001")
SEEDS = range(10)
STEPS = 36000
NOISE = (0.1, 0.03, 0.3)      # the first one is judged
WAYS = (("PL", "FR"), ("FR", "PL"))
RECORDED = ([True, True, {"K1": False, "K2": False, "K3": True, "K4": False, "K5": False,
                          "K7": True, "K8": False}],
            "deac0c95d216455cd30c8af0c969d65f23cd50879597a7f1da87bebc29c7d452")


def spread(Z):
    return Z.mean(0), Z.std(0) + 1e-8


def fit(Z, E, seed, steps):
    """The note's trainer. eta is scaled by one number, which changes no order."""
    mu, sd = spread(Z)
    scale = float(E.std())
    X, Y = ((Z - mu) / sd).astype(np.float32), (E / scale).astype(np.float32)
    epochs = math.ceil(steps / math.ceil(len(X) / 256))
    m = n55.train(X, Y, X[:1], Y[:1], 64, epochs, 0.02, seed, quiet=True)

    def predict(Zn):
        p = m.forward(((Zn - mu) / sd).astype(np.float32))
        if not np.isfinite(p).all():
            raise SystemExit("COULD NOT RUN: training diverged")
        return p
    return predict


def load(z, noises, made_up=False, only=None):
    packs = {}
    for fam, names in g.FAMILIES.items():
        packs[fam] = []
        for name in names[:only]:
            adj, x, _ = g.load_grid(z, name)
            neigh = n55.hop_sets(adj, n55.CMAX)
            if made_up:      # white noise, averaged over 3 hops: never the stored angles
                w = np.random.default_rng(len(adj)).normal(size=len(adj))
                x = np.array([w[sorted(s[3])].mean() for s in neigh])
                x = (x - x.mean()) / x.std()
            p = dict(name=name, Z=n55.features(adj, neigh), lab={})
            for s in noises:
                p["lab"][s] = g.real_labels(neigh, x, s)
            deg = np.array([len(a) for a in adj])
            r = np.where(deg <= 2, 3, np.where(deg == 3, 2, 1))
            L, E, C = n55.exact_labels(neigh, r)
            p["lab"]["planted"] = (L, E, C, r)
            packs[fam].append(p)
    return packs


def synthetic(n_graphs=40):
    rng = np.random.default_rng(20260808)
    Z, E = [], []
    for _ in range(n_graphs):
        adj, region = n55.build_graph(rng)
        neigh = n55.hop_sets(adj, n55.CMAX)
        r = np.array([{0: 3, 1: 2, 2: 1}[v] for v in region])
        rng.permutation(r)      # the note draws here, too
        Z.append(n55.features(adj, neigh)); E.append(n55.exact_labels(neigh, r)[1])
    return np.concatenate(Z), np.concatenate(E)


def losses(p, key, marg):
    """Sum of the losses over the buses of one grid, and the share of the budget spent."""
    L, _, C, r = p["lab"][key]
    n = len(L)
    budget = float(C[np.arange(n), r].sum())
    c, spent = n55.allocate(marg, C, budget)
    assert spent <= budget + 1e-6
    return n55.arm_loss(c, L) * n, spent / budget


def fixed_arms(p, key, hop):
    _, E, C, _ = p["lab"][key]
    n = len(E)
    arms = {"uniform": np.tile(np.arange(n55.CMAX, 0, -1, dtype=np.float32), (n, 1)),
            "oracle": E, "hop": np.tile(hop, (n, 1))}
    if key != "planted":
        dC = np.clip(C[:, 1:] - C[:, :-1], 1e-9, None)
        arms["size"] = key ** 2 * (1 / C[:, :-1] - 1 / C[:, 1:]) / dC
    return arms


def one(packs, a, b, key, seed, steps, syn, sabotage):
    """Trained arms for one seed: loss per tested grid."""
    look = (lambda Z: np.ones_like(Z)) if sabotage else (lambda Z: Z)
    Z = np.concatenate([look(p["Z"]) for p in packs[a]])
    E = np.concatenate([p["lab"][key][1] for p in packs[a]])
    models = {"pred": fit(Z, E, seed, steps)}
    if key != "planted" and not sabotage:
        lo, hi = np.percentile(E, [1, 99], axis=0)
        models["clipped"] = fit(Z, np.clip(E, lo, hi), seed, steps)
        if syn is not None:
            models["synthetic"] = fit(*syn, seed, steps)
    out = {}
    for p in packs[b]:
        row = {k: losses(p, key, f(look(p["Z"])))[0] for k, f in models.items()}
        sh = np.random.default_rng(seed + 1000).permutation(len(p["Z"]))
        row["shuffled"] = losses(p, key, models["pred"](look(p["Z"])[sh]))[0]
        out[p["name"]] = row
    return out


def compute(z, sabotage, made_up=False, only=None, seeds=SEEDS, steps=STEPS):
    noises = NOISE[:1] if sabotage or made_up else NOISE
    packs = load(z, noises, made_up, only)
    syn = None if sabotage or made_up else synthetic()
    res = {"buses": {p["name"]: len(p["Z"]) for f in packs.values() for p in f}, "runs": {}}
    for key in (*noises, "planted"):
        for a, b in WAYS:
            fixed, spent = {}, {}
            hop = np.concatenate([p["lab"][key][1] for p in packs[a]]).mean(0)
            for p in packs[b]:
                r = {k: losses(p, key, m) for k, m in fixed_arms(p, key, hop).items()}
                fixed[p["name"]] = {k: v[0] for k, v in r.items()}
                spent[p["name"]] = {k: round(v[1], 4) for k, v in r.items()}
            tr = {str(s): one(packs, a, b, key, s, steps, syn, sabotage) for s in seeds}
            res["runs"][f"{key} {a}->{b}"] = {"fixed": fixed, "spent": spent, "trained": tr}
            print("done", key, a, b, flush=True)
    return json.loads(json.dumps(res), parse_float=lambda v: round(float(v), 9))


def gains(run, arm):
    """Pooled gain over uniform: one number for a fixed arm, one per seed for a trained arm."""
    base = sum(r["uniform"] for r in run["fixed"].values())
    if arm in next(iter(run["fixed"].values())):
        return [1 - sum(r[arm] for r in run["fixed"].values()) / base]
    return [1 - sum(r[arm] for r in t.values()) / base for t in run["trained"].values()]


def judge(res, sabotage, show=print):
    runs = res["runs"]
    med = {}
    for name, run in runs.items():
        show(f"\n{name}   gain over uniform: median [lowest, highest]")
        arms = [k for k in next(iter(run["fixed"].values())) if k != "uniform"]
        arms += list(next(iter(next(iter(run["trained"].values())).values())))
        for arm in arms:
            v = gains(run, arm); med[name, arm] = st.median(v)
            show(f"    {arm:10s}{med[name, arm]:+.4f}" + (f"  [{min(v):+.4f}, {max(v):+.4f}]" if len(v) > 1 else ""))
    ways = [f"{a}->{b}" for a, b in WAYS]
    m = lambda arm, key=NOISE[0]: [med[f"{key} {w}", arm] for w in ways]
    g0 = all(v > 0.10 for v in m("oracle")) and all(v <= 0.02 for v in m("shuffled"))
    g1 = all(v > 0.10 for v in m("pred", "planted"))
    show(f"\nG0 oracle wins, shuffled does not   {'PASS' if g0 else 'FAIL'}")
    show(f"G1 a planted need is found          {'PASS' if g1 else 'FAIL'}")
    out = {}
    k7 = all(p - h > 0.02 for p, h in zip(m("pred"), m("hop")))
    if sabotage:
        out["K1"] = all(v > 0.10 for v in m("pred"))
        out["K7"] = k7
    elif g0 and g1:
        per = {}
        for w in ways:
            run = runs[f"{NOISE[0]} {w}"]
            for grid, f in run["fixed"].items():
                per[grid] = st.median(1 - t[grid]["pred"] / f["uniform"] for t in run["trained"].values())
        show("\npred, median per grid")
        for k, v in per.items():
            show(f"    {k:12s}{v:+.4f}")
        out["K1"] = all(v > 0.10 for v in m("pred"))
        out["K2"] = all(p - s <= 0.02 for p, s in zip(m("pred"), m("size")))
        out["K3"] = all(p < o / 2 for p, o in zip(m("pred"), m("oracle")))
        out["K4"] = sum(v > 0 for v in per.values()) >= 12
        out["K5"] = all(v <= 0 for v in m("synthetic"))
    if not sabotage and g1 and all(v > 0.10 for v in m("oracle")):
        out["K7"] = k7
        out["K8"] = any(v > 0.02 for v in m("hop"))
    show("")
    for k, v in out.items():
        show(f"{k}  {'HELD' if v else 'REFUTED'}")
    if not sabotage and "K1" not in out:
        show("A gate failed: K1 to K5 are NOT REPORTED, as registered.")
    if not sabotage:
        show(f"VERDICT {sum(out.values())} of 7 as registered (K6 and K9: --sabotage)")
    return [g0, g1, out]


def main():
    args = sys.argv[1:]
    sab = "--sabotage" in args
    args = [a for a in args if a != "--sabotage"]
    path = os.path.join(OUT, "sabotage.json" if sab else "values.json")
    if args and args[0] == "--smoke":
        judge(compute(g.load_wheel(args[1]), sab, True, 2, range(2), 2000), True)
        return 0
    if args and args[0] == "--run":
        with open(path, "w") as f:
            json.dump(compute(g.load_wheel(args[1]), sab), f, indent=1)
    stored = json.load(open(path))
    if args and args[0] == "--recheck":
        packs = load(g.load_wheel(args[1]), NOISE[:1])
        new = one(packs, "PL", "FR", NOISE[0], 0, STEPS, synthetic(), False)
        old = stored["runs"][f"{NOISE[0]} PL->FR"]["trained"]["0"]
        off = max(abs(new[k][a] / old[k][a] - 1) for k in old for a in old[k])
        print(f"RECHECK largest relative difference {off:.2e}")
        return 0 if off < 1e-6 else 1
    outcome = judge(stored, sab)
    digest = hashlib.sha256(json.dumps(stored, sort_keys=True).encode()).hexdigest()
    print("DIGEST", digest)
    if sab:
        return 0 if any(outcome[2].values()) else 1
    return 0 if (outcome, digest) == RECORDED else 1


if __name__ == "__main__":
    raise SystemExit(main())
