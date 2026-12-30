#!/usr/bin/env python3
"""NEED-001: does the shape of a graph say where the next step pays, or did note 055 build the answer into the shape?
Registered in docs/NEED-001_PREREG.md.

  python experiments/need_001/need.py --run              the 40 registered seeds, writes results/need_001/values.json
  python experiments/need_001/need.py                    judge the stored values
  python experiments/need_001/need.py --sabotage         the need is tied to the shape again in the random worlds; must exit 1
  python experiments/need_001/need.py --recheck 5501     run one seed again and compare it with the stored values
  python experiments/need_001/need.py --pilot 5491       one seed that is not registered, printed only

Graphs, features, exact labels, allocator and network are note 055's own (scripts/note055_reference.py, imported).
Worlds: KEEP 1.0 is the note's world (grid 3 hops, tree 2, cliques 1). With KEEP q each region of each graph keeps that need
with probability q and otherwise draws 1, 2 or 3 at random. KEEP 0.0: the shape says nothing about the need.
Exit: 0 the outcome pinned in RECORDED | 1 another outcome. NumPy and the standard library.
Claude (Anthropic), at Chad Holland's direction. SELF-TESTED only.
"""
import hashlib
import json
import os
import statistics as st
import sys
from concurrent.futures import ProcessPoolExecutor

for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import numpy as np  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note055_reference as N  # noqa: E402

STORE = os.path.join(ROOT, "results", "need_001", "values.json")
SEEDS = list(range(5501, 5541))
GRAPHS, HELD_OUT, EPOCHS = 240, 36, 400
KEEPS = (1.0, 0.5, 0.0)
NOTE_NEED = {0: 3, 1: 2, 2: 1}
BALLS = [3, 4, 5]  # columns nbhd_r1, nbhd_r2, nbhd_r3
RECORDED = (["S1", "S2", "S4", "S6", "S7"], "e644c98f95ad7e125a58f814a9473da2dd1cd51d4bdb53c5f4ccc7ce706c9461")  # pinned after the one registered run


def table(keys, eta):
    """Mean eta of the training nodes with the same key; the mean of all of them for a key never seen."""
    total, count = {}, {}
    for k, e in zip(map(tuple, keys.tolist()), eta):
        total[k] = total.get(k, 0) + e
        count[k] = count.get(k, 0) + 1
    rest = eta.mean(0)
    return lambda ks: np.array([total[k] / count[k] if k in count else rest for k in map(tuple, ks.tolist())])


def one(seed, networks=True):
    rng = np.random.default_rng(seed)
    graphs = []
    for _ in range(GRAPHS):
        adj, region = N.build_graph(rng)
        near = N.hop_sets(adj, N.CMAX)
        graphs.append((region, near, N.features(adj, near).astype(float)))
    out = {}
    for keep in KEEPS:
        draw = np.random.default_rng([seed, int(100 * keep)])
        packs = []
        for region, near, Z in graphs:
            need = {r: NOTE_NEED[r] if draw.random() < keep else int(draw.integers(1, 4)) for r in range(3)}
            radius = np.array([need[r] for r in region])
            L, eta, cost = N.exact_labels(near, radius)
            packs.append((Z, L, eta, cost, float(cost[np.arange(len(radius)), radius].sum()), near))
        train, held = packs[:-HELD_OUT], packs[-HELD_OUT:]
        Z, E = np.concatenate([p[0] for p in train]), np.concatenate([p[2] for p in train])
        mu, sd = Z.mean(0), Z.std(0) + 1e-8
        scaled = ((Z - mu) / sd).astype(np.float32)
        nets = {name: N.train(scaled[:, cols], E, None, None, 64, EPOCHS, 0.02, seed, quiet=True)
                for name, cols, worlds in (("nine", slice(None), (1.0, 0.0)), ("forman", slice(0, 1), (1.0,))) if networks and keep in worlds}
        tables = {"table_balls": (table(Z[:, BALLS], E), BALLS), "table_forman": (table(Z[:, :1], E), [0])}
        loss, nodes = {}, 0
        for g, (z, L, eta, cost, budget, near) in enumerate(held):
            n = len(L)
            zs = ((z - mu) / sd).astype(np.float32)
            mix = np.random.default_rng([seed, 7, g]).permutation(n)
            arms = {"uniform": np.tile(np.arange(N.CMAX, 0, -1, dtype=float), (n, 1)), "oracle": eta,
                    # no learning and no hint: the exact eta, averaged over needs 1, 2 and 3
                    "no_hint": sum(N.exact_labels(near, np.full(n, r))[1].astype(float) for r in (1, 2, 3)) / 3}
            if "nine" in nets:
                arms["nine"] = nets["nine"].forward(zs)
            if "forman" in nets:
                arms["forman"] = nets["forman"].forward(zs[:, :1])
            for name, (f, cols) in tables.items():
                arms[name] = f(z[:, cols])
            arms["shuffled_balls"] = arms["table_balls"][mix]
            for name, m in arms.items():
                c, spent = N.allocate(np.asarray(m, float), cost, budget)
                assert spent <= budget + 1e-6
                loss[name] = loss.get(name, 0) + N.arm_loss(c, L) * n
            nodes += n
        out[str(keep)] = {k: round(1 - v / loss["uniform"], 4) for k, v in loss.items() if k != "uniform"}
    return seed, out


def judge(values):
    seeds = sorted(values)
    x = {(k, a): [values[s][str(k)][a] for s in seeds] for k in KEEPS for a in values[seeds[0]][str(k)]}
    print("gain over uniform; 1 is the best possible (medians of %d seeds, lowest and highest)" % len(seeds))
    print("%-15s" % "arm" + "".join("%-29s" % ("need tied to shape: %d%%" % (100 * k)) for k in KEEPS))
    for a in ("oracle", "table_balls", "nine", "table_forman", "forman", "no_hint", "shuffled_balls"):
        print("%-15s" % a + "".join("%-29s" % ("%+.4f [%+.4f, %+.4f]" % (st.median(x[k, a]), min(x[k, a]), max(x[k, a]))
                                               if (k, a) in x else "not run") for k in KEEPS).rstrip())
    return x, seeds


def main(argv):
    if "--pilot" in argv:
        for s in argv[argv.index("--pilot") + 1:]:
            print(json.dumps(one(int(s))))
        return 0
    if "--recheck" in argv:
        s = int(argv[argv.index("--recheck") + 1])
        new, old = one(s)[1], json.load(open(STORE))[str(s)]
        worst = max(abs(new[k][a] - old[k][a]) for k in old for a in old[k])
        print(f"seed {s} again: largest difference {worst:.4f}")
        return 0 if worst <= 0.02 else 1
    if "--run" in argv:
        with ProcessPoolExecutor() as pool:
            got = dict(pool.map(one, SEEDS))
        with open(STORE, "w") as f:
            json.dump({str(s): got[s] for s in SEEDS}, f, indent=0)
            f.write("\n")
    values = {int(k): v for k, v in json.load(open(STORE)).items()}
    assert sorted(values) == SEEDS
    if "--sabotage" in argv:
        values = {s: {**v, "0.0": v["1.0"], "0.5": v["1.0"]} for s, v in values.items()}
    x, seeds = judge(values)
    wins = lambda f: sum(bool(f(i)) for i in range(len(seeds)))  # noqa: E731
    held = predictions(x, wins)
    digest = hashlib.sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()
    print("\n" + "\n".join(f"{k}  {'HELD' if ok else 'REFUTED'}  {text}" for k, (ok, text) in held.items()))
    print("VERDICT %d of %d as registered\nDIGEST %s" % (sum(ok for ok, _ in held.values()), len(held), digest))
    return 0 if (sorted(k for k, (ok, _) in held.items() if ok), digest) == RECORDED else 1


def predictions(x, wins):
    many = 36  # of 40
    n = {"S1": min(min(wins(lambda i: x[k, "oracle"][i] >= 0.9999) for k in KEEPS), wins(lambda i: x[1.0, "shuffled_balls"][i] <= 0.02)),
         "S2": wins(lambda i: x[1.0, "table_balls"][i] >= 0.99),
         "S3": wins(lambda i: x[0.0, "table_balls"][i] < 0.10),
         "S4": wins(lambda i: x[0.0, "nine"][i] < 0.10),
         "S5": wins(lambda i: x[0.0, "table_balls"][i] < x[0.5, "table_balls"][i] < x[1.0, "table_balls"][i]),
         "S6": wins(lambda i: x[1.0, "table_forman"][i] > 0.10),
         "S7": wins(lambda i: x[1.0, "nine"][i] > x[1.0, "forman"][i])}
    text = {"S1": "control: the true eta is perfect in all three worlds, and a shuffled table does not win in the note's",
            "S2": "the note's world: a table of ball sizes gains at least 0.99",
            "S3": "MAIN. shape says nothing: the same table gains less than 0.10",
            "S4": "shape says nothing: the nine-feature network gains less than 0.10",
            "S5": "at 50% the table's gain lies between the other two",
            "S6": "the note's world: a table of Forman values gains more than 0.10",
            "S7": "the note's world: the nine beat Forman alone after 400 epochs"}
    return {k: (n[k] == 40 if k == "S1" else n[k] >= many, "%d of 40  %s" % (n[k], text[k])) for k in n}


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
