#!/usr/bin/env python3
"""SEEDS-002: in how many of 100 shifts does each verdict come out as recorded? Registered in docs/SEEDS-002_PREREG.md.

  python experiments/seeds_002/hundred.py --run              all 100 shifts (about 20 minutes on two processors), writes results/seeds_002/verdicts.json
  python experiments/seeds_002/hundred.py                    recount from verdicts.json
  python experiments/seeds_002/hundred.py --recheck 3000     run these shifts again and compare them with verdicts.json
  python experiments/seeds_002/hundred.py --run --sabotage   the shift is switched off: every verdict must be the recorded one, S2 must fail, exit 1

Exit: 0 every prediction came out as pinned in RECORDED (as registered, while nothing is pinned) | 1 not.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import argparse
import concurrent.futures as cf
import hashlib
import json
import math
import os
import re
import sys
import tempfile

import numpy as np
from scipy.stats import beta

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "experiments", "seeds_001"))
import new_seeds as T  # noqa: E402

STORE = os.path.join(ROOT, "results", "seeds_002", "verdicts.json")
SHIFTS = [1000 * i for i in range(1, 101)]
CLAIMS = {"039": ["D1", "D2'", "D3"], "040": ["R0", "R1", "R2", "R3", "R4"], "045": ["U0", "U1", "U2", "U3"],
          "048": ["C3", "C4", "C5", "C6"], "055": ["P0", "P1", "P2", "P3"], "067": ["P1", "P2", "P3", "P4", "P5", "P6"]}
WORD = re.compile(r"\b(True|False|HELD|REFUTED|PASS|FAIL)\b")
GOOD = {"True", "HELD", "PASS"}
# (predictions that held, digest), pinned after the first run. S3, S6 and S9 are REFUTED and kept.
RECORDED = (["S1", "S10", "S11", "S2", "S4", "S5", "S7", "S8"], "6447c03bf8c42f090278da17a1ef21a74a13dcd27928ce2d62b2ab19c7aa6db0")


def read(text, claims):
    """{claim: [verdict, line]} from the last line that starts with the claim and holds a verdict word."""
    out = {}
    for line in text.splitlines():
        for c in claims:
            if re.match(re.escape(c) + r"(?![\w'])", line.strip()):
                w = WORD.findall(line)
                if w:
                    out[c] = ["yes" if w[-1] in GOOD else "no", " ".join(line.split())]
    return out


def one(job):
    note, n = job
    code, text, stopped, _ = T.run(n, os.path.join("scripts", "note%s_reference.py" % note), [], ROOT)
    return note, n, {} if stopped else read(text, CLAIMS[note]), "stopped" if stopped else code


def swing(seed, a, steps=4000):
    """note 048's integrator. (first step under 0.001, first closest approach, largest distance in the last 1000 steps)"""
    truth = np.random.default_rng(seed).normal(0, 1, 64)
    truth /= np.linalg.norm(truth)
    q, p, dt, dist = np.random.default_rng(seed).normal(0, 0.5, 64), np.zeros(64), 0.01, []
    for _ in range(steps):
        d = q - truth
        r = np.linalg.norm(d) + 1e-9
        ph = p + 0.5 * dt * -(d + (0.1 * 4 * np.pi / r) * d * np.cos(4 * np.pi * r)) * a
        F = -(d + (0.1 * 4 * np.pi / r) * d * np.cos(4 * np.pi * r)) * a
        q = q + dt * ph
        p = ph + 0.5 * dt * F
        dist.append(float(np.linalg.norm(q - truth)))
    hit = next((i for i, x in enumerate(dist) if x < 1e-3), None)
    near = next((i for i in range(1, steps - 1) if dist[i - 1] > dist[i] < dist[i + 1]), None)
    return [hit, near, round(max(dist[-1000:]), 6)]


A = math.exp(-2.0 * (41.1 - 38.5))


def swings(n):
    return n, {"off": swing(42 + n, 1.0), "on": swing(42 + n, A)}


def collect(shifts, sabotage, jobs):
    real = (lambda n: 0) if sabotage else (lambda n: n)
    data = {str(n): {"verdicts": {}, "exit": {}} for n in shifts}
    todo = [(note, n) for n in shifts for note in CLAIMS]
    with cf.ThreadPoolExecutor(jobs) as ex:
        for (note, n), (_, _, got, code) in zip(todo, ex.map(lambda j: one((j[0], real(j[1]))), todo)):
            data[str(n)]["verdicts"][note] = got
            data[str(n)]["exit"][note] = code
    with cf.ProcessPoolExecutor(jobs) as ex:
        for n, got in zip(shifts, ex.map(swings, [real(n) for n in shifts])):
            data[str(n)]["swing"] = got[1]
    return data


def kind(k, n=100):
    return "HOLDS" if k >= 0.95 * n else "DEPENDS" if k >= 0.5 * n else "EXCEPTION"


def interval(k, n):
    return (0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)), (1.0 if k == n else beta.ppf(0.975, k + 1, n - k))


def made_up():
    """k for a coin toss and for a wide margin, through the same reader and the same rule."""
    folder, out = tempfile.mkdtemp(prefix="seeds2_"), []
    for i, src in enumerate(("import numpy as np\nprint('P1 ->', bool(np.random.default_rng(5).random() < 0.5))\n",
                             "import numpy as np\nprint('P1 ->', bool(abs(np.random.default_rng(5).normal(size=1000).mean()) < 1))\n")):
        path = os.path.join(folder, "p%d.py" % i)
        with open(path, "w", encoding="utf-8") as f:
            f.write(src)
        with cf.ThreadPoolExecutor(os.cpu_count() or 1) as ex:
            got = list(ex.map(lambda n: read(T.run(n, path, [], folder)[1], ["P1"])["P1"][0], [0] + SHIFTS))
        out.append(sum(g == got[0] for g in got[1:]))
    return out


def report(store, toy):
    zero, data = store["0"], {n: store[str(n)] for n in SHIFTS}
    ks, res = {}, {}
    records = {}
    for note, claims in CLAIMS.items():
        with open(os.path.join(ROOT, "results", "reference_outputs", "note%s.txt" % note), encoding="utf-8") as f:
            records[note] = {c: v[0] for c, v in read(f.read(), claims).items()}
    print("claim        recorded  as recorded in  95% interval   class      absent")
    for note, claims in CLAIMS.items():
        for c in claims:
            got = [d["verdicts"][note].get(c, ["absent"])[0] for d in data.values()]
            k = sum(g == records[note][c] for g in got)
            lo, hi = interval(k, len(got))
            ks[note + " " + c] = k
            print("note%s %-4s  %-8s  %3d of %d      %.2f to %.2f   %-9s  %d" % (note, c, records[note][c], k, len(got), lo, hi, kind(k), got.count("absent")))
    stopped = sum(v == "stopped" for d in data.values() for v in d["exit"].values())
    print("stopped programs: %d of %d" % (stopped, len(data) * len(CLAIMS)))

    near = [d["swing"]["off"][1] for d in data.values()]
    ratio = [d["swing"]["on"][1] / d["swing"]["off"][1] if d["swing"]["on"][1] and d["swing"]["off"][1] else None for d in data.values()]
    hits = [d["swing"]["off"][0] for d in data.values()]
    far = [d["swing"]["off"][2] for d in data.values()]
    law = 1 / math.sqrt(A)
    n_near = sum(x is not None and 138 <= x <= 168 for x in near)
    n_law = sum(x is not None and abs(x - law) <= 0.15 * law for x in ratio)
    print("\nnote048, no governor: first closest approach at step %s to %s; within 138 to 168 in %d of 100" % (min(near), max(near), n_near))
    print("  first step under 0.001: never in %d; before step 200 in %d; median of the rest %s" % (
        hits.count(None), sum(h is not None and h < 200 for h in hits), int(np.median([h for h in hits if h is not None])) if any(h is not None for h in hits) else None))
    print("  largest distance in the last 1000 steps: %.3f to %.3f" % (min(far), max(far)))
    print("  governor on / off, first closest approach: %.3f to %.3f; 1/sqrt(a) = %.3f; within 15%% in %d of 100" % (
        min(x for x in ratio if x), max(x for x in ratio if x), law, n_law))
    value = [float(re.search(r"uniform ([+-][\d.]+)", d["verdicts"]["055"]["P2"][1]).group(1)) for d in data.values() if "P2" in d["verdicts"]["055"]]
    lose = sum(v < 0 for v in value)
    q = np.percentile(value, [0, 25, 50, 75, 100])
    print("note055, geometry against uniform: loses in %d of %d; min %.4f, quartiles %.4f %.4f %.4f, max %.4f; the note's own seed: %s" % (
        lose, len(value), *q, re.search(r"uniform ([+-][\d.]+)", zero["verdicts"]["055"]["P2"][1]).group(1)))
    print("made-up programs: coin toss %d of 100, wide margin %d of 100" % tuple(toy))

    same0 = all(zero["verdicts"][note].get(c, [None])[0] == records[note][c] for note in CLAIMS for c in CLAIMS[note])
    res["S1"] = same0 and zero["swing"]["off"][0] == 153 and zero["swing"]["on"][0] == 2075
    res["S2"] = ks["048 C3"] <= 15
    res["S3"] = n_near >= 95
    res["S4"] = min(far) > 1
    res["S5"] = n_law >= 95
    res["S6"] = 50 <= ks["055 P2"] < 95
    res["S7"] = lose < 50
    res["S8"] = 30 <= ks["067 P2"] <= 56
    s9 = ["039 D1", "040 R2", "045 U3", "055 P0", "055 P1", "055 P3", "067 P1", "067 P3", "067 P4", "067 P5", "067 P6"]
    s10 = ["039 D2'", "039 D3", "040 R1", "040 R4", "045 U2"]
    res["S9"] = all(ks[x] >= 95 for x in s9)
    res["S10"] = all(ks[x] < 95 for x in s10)
    res["S11"] = toy[0] < 95 <= toy[1]
    print()
    wrong = {"S9": [x for x in s9 if ks[x] < 95], "S10": [x for x in s10 if ks[x] >= 95]}
    for name, ok in res.items():
        print("%-4s %s%s" % (name, "HELD" if ok else "REFUTED", "  not: " + ", ".join(wrong[name]) if wrong.get(name) else ""))
    digest = hashlib.sha256(json.dumps([ks, res, near, hits, lose], sort_keys=True).encode()).hexdigest()
    print("VERDICT %d of %d as registered" % (sum(res.values()), len(res)))
    print("DIGEST %s" % digest)
    return res, digest


def main(argv=None):
    ap = argparse.ArgumentParser(description="SEEDS-002")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--sabotage", action="store_true")
    ap.add_argument("--recheck", type=int, nargs="+")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    a = ap.parse_args(argv)
    if a.recheck:
        with open(STORE, encoding="utf-8") as f:
            store = json.load(f)
        got, bad = collect(a.recheck, False, a.jobs), 0
        for n, d in got.items():
            for note in CLAIMS:
                x, y = ({c: v[0] for c, v in s[n]["verdicts"][note].items()} for s in (got, store))
                bad += x != y
                print("shift %s note%s %s" % (n, note, "same verdicts" if x == y else "DIFFERS: %s, stored %s" % (x, y)))
        return 1 if bad else 0
    if a.run:
        store = collect([0] + SHIFTS, a.sabotage, a.jobs)
        if not a.sabotage:
            os.makedirs(os.path.dirname(STORE), exist_ok=True)
            with open(STORE, "w", encoding="utf-8") as f:
                json.dump(store, f, indent=0, sort_keys=True)
                f.write("\n")
    else:
        with open(STORE, encoding="utf-8") as f:
            store = json.load(f)
    res, digest = report(store, made_up())
    if RECORDED is None or a.sabotage:
        return 0 if all(res.values()) else 1
    return 0 if (sorted(k for k, ok in res.items() if ok), digest) == RECORDED else 1


if __name__ == "__main__":
    sys.exit(main())
