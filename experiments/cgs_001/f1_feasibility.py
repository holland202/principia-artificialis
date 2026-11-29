#!/usr/bin/env python3
"""CGS-001 F1: dev-only ceiling feasibility, as registered in REGISTRATION_AMENDMENT_1.md.

SAT question: is there a network of exactly k comparators, using only allowed pairs, that sorts every 0-1 input?
Encoding self-test first (known mathematics): n=4 k=5 SAT, k=4 UNSAT; n=6 k=12 SAT, k=11 UNSAT (optimal size 12).
Then the registered queries: dev-0, dev-1, dev-2 (instance 0 of each), k in 40, 35, 32, 29, 180 s each, stopping
an instance at its first UNSAT or UNKNOWN. Every SAT witness is re-checked by note080_reference.check.
Needs: pip install python-sat. Never touches a study seed.
"""
import json
import multiprocessing as mp
import pathlib
import sys
import time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical195

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import note080_reference as ref  # noqa: E402

KS = (40, 35, 32, 29)
BUDGET_S = 180
DEV = ("dev-0", "dev-1", "dev-2")


def encode(n, k, forbidden):
    forb = set(map(tuple, forbidden))
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n) if (i, j) not in forb]
    pool = IDPool()
    g = {(t, p): pool.id(("g", t, p)) for t in range(k) for p in pairs}
    clauses = []
    for t in range(k):
        lits = [g[(t, p)] for p in pairs]
        clauses += CardEnc.equals(lits=lits, bound=1, vpool=pool, encoding=EncType.seqcounter).clauses
    touching = {w: [p for p in pairs if w in p] for w in range(n)}
    vecs = [x for x in range(1 << n) if any((x >> w) & 1 and not (x >> (w + 1)) & 1 for w in range(n - 1))]
    for x in vecs:
        v = {(t, w): pool.id(("v", x, t, w)) for t in range(k + 1) for w in range(n)}
        ones = bin(x).count("1")
        for w in range(n):
            clauses.append([v[(0, w)] if (x >> w) & 1 else -v[(0, w)]])
            clauses.append([v[(k, w)] if w >= n - ones else -v[(k, w)]])  # sorted: ones on the high wires
        for t in range(k):
            for (i, j) in pairs:
                gl = -g[(t, (i, j))]
                a, b, o_i, o_j = v[(t, i)], v[(t, j)], v[(t + 1, i)], v[(t + 1, j)]
                clauses += [[gl, -o_i, a], [gl, -o_i, b], [gl, o_i, -a, -b],
                            [gl, o_j, -a], [gl, o_j, -b], [gl, -o_j, a, b]]
            for w in range(n):
                gs = [g[(t, p)] for p in touching[w]]
                clauses += [gs + [-v[(t, w)], v[(t + 1, w)]], gs + [v[(t, w)], -v[(t + 1, w)]]]
    return pairs, g, clauses


def _child(conn, n, k, forbidden):
    pairs, g, clauses = encode(n, k, forbidden)
    conn.send(("built", len(clauses)))
    with Cadical195(bootstrap_with=clauses) as s:
        r = s.solve()
        net = None
        if r:
            model = set(l for l in s.get_model() if l > 0)
            net = [list(p) for t in range(k) for p in pairs if g[(t, p)] in model]
        conn.send(("done", r, net))


def solve(n, k, forbidden, budget):
    """Encode in a child process (unbounded), then give the solver `budget` wall seconds; kill on timeout.
    v1 used threading.Timer + solve_limited, which never fired because the solver call holds the GIL."""
    parent, child = mp.Pipe()
    proc = mp.Process(target=_child, args=(child, n, k, forbidden), daemon=True)
    proc.start()
    _, nclauses = parent.recv()
    t0 = time.time()
    if parent.poll(budget):
        _, r, net = parent.recv()
        elapsed = round(time.time() - t0, 1)
        proc.join()
        return ("SAT" if r else "UNSAT (uncertified)"), net, elapsed, nclauses
    proc.kill()
    proc.join()
    return "UNKNOWN", None, round(time.time() - t0, 1), nclauses


def main():
    ok = True
    print("ENCODING SELF-TEST (known optima; must match)")
    for n, k, want in ((4, 5, "SAT"), (4, 4, "UNSAT"), (6, 12, "SAT"), (6, 11, "UNSAT")):
        res, net, el, nc = solve(n, k, (), 600)
        good = res.startswith(want) and (net is None or (len(net) == k and ref.sorts_all_01(net, n)))
        ok &= good
        print(f"  n={n} k={k}: {res} in {el}s  expected {want}  {'OK' if good else 'MISMATCH'}")
    if not ok:
        print("F1 NOT RUN: encoding self-test failed")
        return 1
    print(f"F1 QUERIES (dev namespace only; {BUDGET_S}s solve budget each)")
    rows = []
    for seed in DEV:
        forb = ref.instance(seed, 0)
        for k in KS:
            res, net, el, nc = solve(ref.N, k, forb, BUDGET_S)
            if res == "SAT":
                acc, why = ref.check(net, forbidden=forb)
                if not acc:
                    res = "IMPLEMENTATION_ERROR " + why
            rows.append({"dev": seed, "forbidden": len(forb), "k": k, "result": res, "solve_s": el, "clauses": nc})
            print(f"  {seed} (forbidden {len(forb)}) k={k}: {res}  solve {el}s  clauses {nc}")
            if res != "SAT":
                break
    sat29 = sum(1 for r in rows if r["k"] == 29 and r["result"] == "SAT")
    sat40 = sum(1 for r in rows if r["k"] == 40 and r["result"] == "SAT")
    if sat29 >= 2:
        decision = "CEILING RISK HIGH"
    elif sat40 == 0:
        decision = "UNINFORMATIVE"
    else:
        decision = "CEILING RISK NOT SHOWN"
    print(f"k=29 SAT on {sat29} of 3; k=40 SAT on {sat40} of 3")
    print(f"F1 DECISION {decision}")
    out = ROOT / "results" / "cgs_001"
    out.mkdir(parents=True, exist_ok=True)
    (out / "f1_feasibility.json").write_text(json.dumps({"rows": rows, "decision": decision}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
