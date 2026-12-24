#!/usr/bin/env python3
"""SEEDS-004: does the gain of note 055's allocation grow with more data? Registered in docs/SEEDS-004_PREREG.md.

  python experiments/seeds_004/size.py --run              40 seeds at five sizes (about 15 minutes on two processors), writes results/seeds_004/values.json
  python experiments/seeds_004/size.py                    judge the stored values and Claude Duet's fifteen runs
  python experiments/seeds_004/size.py --recheck 601000   run this seed again and compare with the stored values (exactly)
  python experiments/seeds_004/size.py --sabotage         every size replaced by 240/40: B1 must be REFUTED, exit 1

Exit: 0 the outcome is the one pinned in RECORDED (as registered, while nothing is pinned) | 1 not.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import os
import re
import statistics as st
import subprocess
import sys
from decimal import Decimal as D
from math import comb

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, "results", "seeds_004")
STORE, DUET = os.path.join(HERE, "values.json"), os.path.join(HERE, "duet_e8.txt")
SIZES = ["40/20", "240/40", "240/80", "480/40", "480/80"]
SEEDS = [600000 + 1000 * i for i in range(1, 41)]
OWN = 20260808
KERNEL = "Haswell"  # the matrix kernel that the stored values were made with; another one moves them by up to 0.0375 (SEEDS-004 results, D1)
GUESS = {"40/20": D("-0.05"), "240/40": D("0.04"), "480/80": D("0.08")}
VALUE = re.compile(r"--- coupled.*?^\s+pred\s+mean loss \S+\s+vs uniform ([+-]\d+\.\d{4})$", re.S | re.M)
# (predictions that held, digest), pinned after the first run. A1, A2, B3 and B4 are REFUTED and kept.
RECORDED = (["B0", "B1", "B2", "B5"], "3996ed502db93339d8a1c26890a4c669268e2094347424e94707ca2784d2a59a")


def gain(text):
    m = VALUE.search(text)
    return m.group(1) if m else None


def once(seed, size):
    g, e = size.split("/")
    p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "note055_reference.py"), "--seed", str(seed), "--graphs", g, "--epochs", e],
                       capture_output=True, encoding="utf-8", cwd=ROOT, env=dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", OPENBLAS_CORETYPE=KERNEL))
    return gain(p.stdout)


def many(jobs, workers):
    with cf.ThreadPoolExecutor(workers) as ex:
        return dict(zip(jobs, ex.map(lambda j: once(*j), jobs)))


def duet():
    """{size: [five values]} from the raw output of Duet's fifteen commands"""
    out = {}
    for block in re.split(r"^\$ ", open(DUET, encoding="utf-8").read(), flags=re.M)[1:]:
        g, e = re.search(r"--graphs (\d+) --epochs (\d+)", block).groups()
        out.setdefault(g + "/" + e, []).append(D(gain(block)))
    return out


def judge(own, table, duets):
    """table: {size: {seed: value or None}}"""
    held = {}
    print("Part A, Claude Duet's five seeds (1, 4242, 65537, 314159, 777777)")
    mid = {}
    for s, guess in GUESS.items():
        mid[s] = st.median(duets[s])
        print("  %-7s %s   middle %+.4f, guess %+.2f, off by %.4f" % (s, " ".join("%+.4f" % v for v in duets[s]), mid[s], guess, abs(mid[s] - guess)))
    up = sum(b > a for a, b in zip(duets["40/20"], duets["480/80"]))
    parts = [mid["480/80"] > D("0.10"), mid["480/80"] - mid["40/20"] >= D("0.10"), up >= 4]
    print("  Duet's sentence: above +0.10 %s; at least 0.10 higher than 40/20 %s (%+.4f); higher for %d of 5 seeds %s" % (
        parts[0], parts[1], mid["480/80"] - mid["40/20"], up, parts[2]))
    held["A1"] = all(abs(mid[s] - g) <= D("0.10") for s, g in GUESS.items())
    held["A2"] = not all(parts)

    v = {s: {k: D(x) for k, x in table[s].items() if x is not None} for s in SIZES}
    print("Part B, 40 seeds")
    for s in SIZES:
        x = sorted(v[s].values())
        q = st.quantiles(x, n=4)
        print("  %-7s n %d  min %+.4f  quartiles %+.4f %+.4f %+.4f  max %+.4f  loses in %d  passes P2's bar in %d" % (
            s, len(x), x[0], *q, x[-1], sum(i < 0 for i in x), sum(i > D("0.10") for i in x)))

    def pair(a, b):
        d = [v[b][k] - v[a][k] for k in map(str, SEEDS) if k in v[a] and k in v[b]]
        return st.median(d), sum(i > 0 for i in d), len(d)
    held["B0"] = own == "-0.2944" and all(len(v[s]) == len(SEEDS) for s in SIZES)
    m, k, n = pair("40/20", "480/80")
    print("  480/80 minus 40/20:  median %+.4f, higher for %d of %d, one-sided sign test p = %.3g" % (m, k, n, sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n))
    held["B1"] = k >= 27
    held["B2"] = st.median(v["480/80"].values()) > D("0.10")
    m, k, n = pair("240/40", "240/80")
    print("  longer training alone, 240/80 minus 240/40:  median %+.4f, higher for %d of %d" % (m, k, n))
    held["B3"] = abs(m) <= D("0.10")
    m, k, n = pair("240/40", "480/40")
    print("  more graphs alone, 480/40 minus 240/40:  median %+.4f, higher for %d of %d" % (m, k, n))
    held["B4"] = abs(m) <= D("0.10")
    passes = {s: sum(i > D("0.10") for i in v[s].values()) for s in SIZES}
    held["B5"] = passes["480/80"] - passes["40/20"] >= 8
    return held


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--sabotage", action="store_true")
    ap.add_argument("--recheck", type=int, nargs="+")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    a = ap.parse_args()
    if a.run:
        got = many([(OWN, "240/40")] + [(k, s) for s in reversed(SIZES) for k in SEEDS], a.jobs)
        data = {"own": got[(OWN, "240/40")], "table": {s: {str(k): got[(k, s)] for k in SEEDS} for s in SIZES}}
        with open(STORE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
            f.write("\n")
    data = json.load(open(STORE, encoding="utf-8"))
    if a.recheck:
        got = many([(k, s) for k in a.recheck for s in SIZES], a.jobs)
        off = [(k, s, x, data["table"][s][str(k)]) for (k, s), x in got.items() if x != data["table"][s][str(k)]]
        print("RECHECK %d of %d values equal to the stored ones %s" % (len(got) - len(off), len(got), off or ""))
        return 1 if off else 0
    table = {s: data["table"]["240/40"] for s in SIZES} if a.sabotage else data["table"]
    held = judge(data["own"], table, duet())
    if not a.sabotage:
        held["B6"] = None
    print()
    for k in sorted(held):
        print("%s  %s" % (k, "see --sabotage" if held[k] is None else "HELD" if held[k] else "REFUTED"))
    real = {k: x for k, x in held.items() if x is not None}
    digest = hashlib.sha256(json.dumps([data, {s: list(map(str, x)) for s, x in duet().items()}, real], sort_keys=True).encode()).hexdigest()
    print("VERDICT %d of %d as registered\nDIGEST %s" % (sum(real.values()), len(real), digest))
    if RECORDED:
        return 0 if (sorted(k for k in real if real[k]), digest) == RECORDED else 1
    return 0 if all(real.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
