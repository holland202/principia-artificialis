#!/usr/bin/env python3
"""CGS-001 F2: dev-only upper-bound search, exactly as registered in REGISTRATION_AMENDMENT_2.md. Stdlib only.

Greedy construction (minimise (|S'|, total inversions) over allowed pairs that change S; seeded tie-break), then
redundant-comparator pruning (last first, repeat until a pass deletes nothing). 200 restarts or 120 s per dev
instance, whichever comes first. Every reported network is re-accepted by note080_reference.check.
Upper bounds only: failing to reach 29 is not a lower bound. Never touches a study seed.
"""
import json
import pathlib
import random
import statistics
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import note080_reference as ref  # noqa: E402

N = ref.N
DEV = ("dev-0", "dev-1", "dev-2")
RESTARTS = 200
CAP_S = 120


def inversions(x):
    # 0-1 vector as int, bit w = wire w; an inversion is a 1 on wire i above a 0 on wire j > i
    inv, ones = 0, 0
    for w in range(N):
        if (x >> w) & 1:
            ones += 1
        else:
            inv += ones
    return inv


def apply(S, i, j):
    out = set()
    for x in S:
        if (x >> i) & 1 and not (x >> j) & 1:
            x = x & ~(1 << i) | (1 << j)
        out.add(x)
    return out


def changes(S, i, j):
    return any((x >> i) & 1 and not (x >> j) & 1 for x in S)


def is_sorted(x):
    return all(not ((x >> w) & 1 and not (x >> (w + 1)) & 1) for w in range(N - 1))


def greedy(allowed, rng):
    S, net = set(range(1 << N)), []
    while not all(is_sorted(x) for x in S):
        best, cands = None, []
        for (i, j) in allowed:
            if not changes(S, i, j):
                continue
            S2 = apply(S, i, j)
            key = (len(S2), sum(inversions(x) for x in S2))
            if best is None or key < best:
                best, cands = key, [((i, j), S2)]
            elif key == best:
                cands.append(((i, j), S2))
        pair, S = cands[rng.randrange(len(cands))]
        net.append(pair)
    return net


def prune(net):
    changed = True
    while changed:
        changed = False
        for idx in range(len(net) - 1, -1, -1):
            trial = net[:idx] + net[idx + 1:]
            if ref.sorts_all_01(trial, N):
                net = trial
                changed = True
    return net


def main():
    rows, ok = [], True
    for dev in DEV:
        forb = set(ref.instance(dev, 0))
        allowed = [(i, j) for i in range(N) for j in range(i + 1, N) if (i, j) not in forb]
        t0, sizes, best = time.time(), [], None
        for r in range(RESTARTS):
            if time.time() - t0 > CAP_S:
                break
            net = prune(greedy(allowed, random.Random(f"f2|{dev}|{r}")))
            sizes.append(len(net))
            if best is None or len(net) < len(best):
                best = net
        acc, why = ref.check([list(c) for c in best], forbidden=sorted(forb))
        ok &= acc
        row = {"dev": dev, "forbidden": len(forb), "restarts": len(sizes), "min": len(best),
               "median": statistics.median(sizes), "max": max(sizes), "seconds": round(time.time() - t0, 1),
               "witness_check": ("ACCEPT " if acc else "REJECT ") + why, "witness": [list(c) for c in best]}
        rows.append(row)
        print(f"  {dev} (forbidden {len(forb)}): restarts {row['restarts']}  min {row['min']}  median "
              f"{row['median']}  max {row['max']}  {row['seconds']}s  witness {row['witness_check']}")
    if not ok:
        decision = "IMPLEMENTATION_ERROR"
    elif sum(r["min"] <= 31 for r in rows) >= 2:
        decision = "CEILING RISK HIGH"
    else:
        decision = "CEILING RISK NOT SHOWN"
    print(f"min <= 31 on {sum(r['min'] <= 31 for r in rows)} of 3")
    print(f"F2 DECISION {decision}  (upper bounds only; not a lower bound)")
    out = ROOT / "results" / "cgs_001"
    out.mkdir(parents=True, exist_ok=True)
    (out / "f2_upper_bound.json").write_text(json.dumps({"rows": rows, "decision": decision}, indent=1) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
