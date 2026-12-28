#!/usr/bin/env python3
"""KXREAL-001: read real power grids from the MATPOWER case files.

The files come from the PyPI wheel `matpower` 8.1.0.2.3.0. They are not copied
into this repository. Each file used is checked against its sha256 below.

    pip download --no-deps matpower==8.1.0.2.3.0 -d DIR
    python experiments/kxreal_001/grids.py DIR/matpower-8.1.0.2.3.0-py3-none-any.whl

prints the feasibility counts (C-FEAS) and nothing about any allocation arm.
"""
import hashlib
import math
import os
import re
import sys
import zipfile
from collections import Counter, deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import note055_reference as n55  # noqa: E402  the note's own code

WHEEL_SHA256 = "185d441b98db9837acf8ec5dc2e6947203339b0a621cf22830b1c6837512544c"
FAMILIES = {
    "PL": ["case2383wp", "case2736sp", "case2737sop", "case2746wop",
           "case2746wp", "case3012wp", "case3375wp"],
    "FR": ["case1888rte", "case1951rte", "case2848rte", "case2868rte",
           "case6468rte", "case6470rte", "case6495rte", "case6515rte"],
}
# case3120sp stores no solved state: every voltage angle in it is 0. Found by the
# first feasibility count (division by a zero spread) and left out before registering.
SIGMAS = (0.01, 0.03, 0.1, 0.3)


def block(text, name):
    m = re.search(r"mpc\.%s\s*=\s*\[(.*?)\];" % name, text, re.S)
    if not m:
        raise SystemExit("no block " + name)
    rows = []
    for line in m.group(1).splitlines():
        line = line.split("%")[0].strip().rstrip(";").strip()
        if line:
            rows.append([float(v) for v in line.split()])
    return rows


def load_wheel(path):
    data = open(path, "rb").read()
    if hashlib.sha256(data).hexdigest() != WHEEL_SHA256:
        raise SystemExit("wheel does not match the pinned sha256")
    return zipfile.ZipFile(path)


def load_grid(z, name):
    """Largest connected part: adjacency sets, and the bus voltage angle
    scaled to mean 0 and variance 1."""
    text = z.read("matpower/data/%s.m" % name).decode("utf-8", "replace")
    bus, branch = block(text, "bus"), block(text, "branch")
    ids = {int(r[0]): k for k, r in enumerate(bus)}
    adj = [set() for _ in bus]
    for r in branch:
        a, b = ids[int(r[0])], ids[int(r[1])]
        if r[10] == 1 and a != b:
            adj[a].add(b); adj[b].add(a)
    best, seen = [], set()
    for s in range(len(adj)):
        if s in seen:
            continue
        comp, q = [s], deque([s]); seen.add(s)
        while q:
            for v in sorted(adj[q.popleft()]):
                if v not in seen:
                    seen.add(v); comp.append(v); q.append(v)
        if len(comp) > len(best):
            best = comp
    best.sort()
    new = {o: k for k, o in enumerate(best)}
    va = np.array([bus[o][8] for o in best], float)
    return ([{new[v] for v in adj[o]} for o in best],
            (va - va.mean()) / va.std(), len(bus))


def real_labels(neigh, x, sigma):
    """Every bus is measured once, with noise of variance sigma^2. Averaging
    the c-hop neighbourhood A estimates x_i with expected squared error
        L_i(c) = (mean_A x - x_i)^2 + sigma^2 / |A|      exact, not sampled.
    Same eta as note 055. Returns L, eta, cost, best radius."""
    n = len(neigh); K = n55.CMAX + 1
    L = np.zeros((n, K)); C = np.zeros((n, K))
    for i in range(n):
        for c in range(K):
            A = sorted(neigh[i][c])
            L[i, c] = (x[A].mean() - x[i]) ** 2 + sigma ** 2 / len(A)
            C[i, c] = len(A)
    dC = np.clip(C[:, 1:] - C[:, :-1], 1e-9, None)
    return L, (L[:, :-1] - L[:, 1:]) / dC, C, L.argmin(1)


def main():
    z = load_wheel(sys.argv[1])
    share = {(f, s): Counter() for f in FAMILIES for s in SIGMAS}
    tail = {k: [] for k in share}
    print("grid           buses  kept  links  mean links per bus  different angles")
    for f, names in FAMILIES.items():
        for name in names:
            adj, x, nb = load_grid(z, name)
            m = sum(map(len, adj)) // 2
            print(f"{f} {name:12s}{nb:5d} {len(adj):5d}  {m:5d}  {2*m/len(adj):.2f}                {len(set(x.tolist())):5d}")
            neigh = n55.hop_sets(adj, n55.CMAX)
            for s in SIGMAS:
                _, eta, _, r = real_labels(neigh, x, s)
                share[f, s].update(r.tolist()); tail[f, s].append(eta.ravel())
    print("\nbest radius, share of buses at 0..4 hops")
    H = {}
    for (f, s), c in share.items():
        n = sum(c.values()); p = [c[k] / n for k in range(5)]
        H[f, s] = -sum(q * math.log2(q) for q in p if q)
        e = np.concatenate(tail[f, s])
        print(f"{f} noise {s:<5}", " ".join(f"{q:.3f}" for q in p),
              f" entropy {H[f, s]:.3f} bits   largest |eta| {abs(e).max()/e.std():.0f} sd")
    pick = max(SIGMAS, key=lambda s: min(H[f, s] for f in FAMILIES))
    print("\nrule: the noise whose smaller entropy over both families is largest ->", pick)


if __name__ == "__main__":
    main()
