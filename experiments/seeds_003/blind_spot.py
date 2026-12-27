#!/usr/bin/env python3
"""SEEDS-003: notes 064 and 065 with other seeds, and what the tool of SEEDS-001 could not see. Registered in docs/SEEDS-003_PREREG.md.

  python experiments/seeds_003/blind_spot.py --run        both programs at all shifts (about 20 minutes on two processors), writes results/seeds_003/verdicts.json
  python experiments/seeds_003/blind_spot.py              judge the stored lines
  python experiments/seeds_003/blind_spot.py --sabotage   one recorded verdict is flipped first: T1 must be REFUTED, exit 1

Exit: 0 the outcome is the one pinned in RECORDED (as registered, while nothing is pinned) | 1 not.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import concurrent.futures as cf
import hashlib
import json
import os
import re
import statistics as st
import sys
import tempfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "experiments", "seeds_001"))
import new_seeds as T  # noqa: E402

HERE = os.path.join(ROOT, "results", "seeds_003")
STORE = os.path.join(HERE, "verdicts.json")
DUET = [1009, 31337, 271828, 524287, 999983]
SHIFTS = {"064": DUET + [1000 * i for i in range(1, 31)], "065": DUET + [1000 * i for i in range(1, 16)]}
RECORD = {"064": {"P%d" % i: i != 5 for i in range(1, 11)}, "065": {"Q%d" % i: i != 2 for i in range(1, 9)}}
OLD_WORDS = re.compile(r"\b(True|False|HELD|REFUTED|CONFIRMED|PASS|FAIL)\b")  # new_seeds.py until 2026-12-24
LINE = re.compile(r"^(NOT )?AS REGISTERED\s+([PQ]\d+)\b", re.M)
# (predictions that held, digest), pinned after the first run. T2, T3 and T4 are REFUTED and kept.
RECORDED = (["T1", "T5", "T6"], "95f1e1f48ca8ac7639793a97ae8977c94abfd5990827fec8ff7f990603c680fd")


def read(text):
    return {c: not no for no, c in LINE.findall(text)}


def one(job):
    note, n = job
    code, text, stopped, _ = T.run(n, os.path.join("scripts", "note%s_reference.py" % note), [], ROOT)
    if n == DUET[0]:  # one shifted output of each is kept whole, to be read by eye
        with open(os.path.join(HERE, "note%s_shift%d.txt" % (note, n)), "w", encoding="utf-8") as f:
            f.write(text)
    return {"exit": code, "stopped": stopped, "verdicts": read(text)}


def pass_speed(n, steps=4000):
    """note 048 without a governor: distance covered in the step of the first closest approach, and is the start on the line of the target?"""
    truth = np.random.default_rng(42 + n).normal(0, 1, 64)
    truth /= np.linalg.norm(truth)
    q, p = np.random.default_rng(42 + n).normal(0, 0.5, 64), np.zeros(64)
    line = bool(abs(q @ truth) > (1 - 1e-12) * np.linalg.norm(q))

    def force(q):
        d = q - truth
        r = np.linalg.norm(d) + 1e-9
        return -(d + (0.1 * 4 * np.pi / r) * d * np.cos(4 * np.pi * r))
    start, dist, moved = float(np.linalg.norm(q - truth)), [], []
    for _ in range(steps):
        ph = p + 0.005 * force(q)
        new = q + 0.01 * ph
        p = ph + 0.005 * force(q)  # the note's program uses the old force for both halves
        moved.append(float(np.linalg.norm(new - q)))
        q = new
        dist.append(float(np.linalg.norm(q - truth)))
        if len(dist) > 2 and dist[-3] > dist[-2] < dist[-1]:
            return len(dist) - 2, moved[-2], start, line
    return None, None, start, line


def made_up():
    folder = tempfile.mkdtemp(prefix="seeds3_")
    src = {"toss": "import numpy as np\nr = np.random.default_rng(5)\nprint('%s  P1 x' % ('AS REGISTERED' if r.random() < 0.5 else 'NOT AS REGISTERED'), r.random())\n",
           "none": "import numpy as np\nprint('mean', np.random.default_rng(5).random())\n"}
    out, new = {}, T.WORDS
    for name, text in src.items():
        path = os.path.join(folder, name + ".py")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        base = T.run(0, path, [], folder)[1]
        runs = [T.run(n, path, [], folder)[:3] for n in range(1, 21)]
        for which, words in (("old", OLD_WORDS), ("new", new)):
            T.WORDS = words
            out[name, which] = [T.classify("made up", base, *r)[0] for r in runs]
        T.WORDS = new
    return out


def main(argv):
    if "--run" in argv:
        jobs = [(note, n) for note in RECORD for n in [0] + SHIFTS[note]]
        with cf.ThreadPoolExecutor(os.cpu_count() or 1) as ex:
            got = dict(zip(jobs, ex.map(one, jobs)))
        with open(STORE, "w", encoding="utf-8") as f:
            json.dump({note: {str(n): got[note, n] for n in [0] + SHIFTS[note]} for note in RECORD}, f, indent=1, sort_keys=True)
            f.write("\n")
    data = json.load(open(STORE, encoding="utf-8"))
    if "--sabotage" in argv:
        data["064"]["0"]["verdicts"]["P5"] = True
    held, count = {}, {}
    held["T1"] = all(data[n]["0"]["verdicts"] == RECORD[n] and data[n]["0"]["exit"] == 0 for n in RECORD)
    changed = [(n, s, c) for n in RECORD for s in SHIFTS[n] for c in RECORD[n] if data[n][str(s)]["verdicts"].get(c) != RECORD[n][c]]
    held["T2"] = not [x for x in changed if x[1] in DUET]
    print("claim    recorded            as recorded in")
    for n in RECORD:
        for c, w in RECORD[n].items():
            k = len(SHIFTS[n]) - sum(x[0] == n and x[2] == c for x in changed)
            count[n + " " + c] = [k, len(SHIFTS[n])]
            print("%-7s  %-18s  %d of %d" % (n + " " + c, "AS REGISTERED" if w else "NOT AS REGISTERED", k, len(SHIFTS[n])))
    held["T3"] = all(100 * k >= 95 * m for k, m in count.values())
    print("changed: %s" % (", ".join("%s %s at %d" % (n, c, s) for n, s, c in changed) or "none"))
    print("stopped: %d; exit codes at the shifts: %s" % (sum(d["stopped"] for n in data for d in data[n].values()),
          {n: sorted({str(data[n][str(s)]["exit"]) for s in SHIFTS[n]}) for n in RECORD}))
    m = made_up()
    print("made-up coin toss:  old words %s, new words %s\nmade-up program without a verdict:  old words %s, new words %s" % tuple(
        {k: m[a, b].count(k) for k in sorted(set(m[a, b]))} for a in ("toss", "none") for b in ("old", "new")))
    held["T4"] = set(m["toss", "old"]) == {"SAME VERDICTS"} and "VERDICT CHANGED" in m["toss", "new"] and set(m["none", "new"]) == {"NO VERDICT"}
    old = json.load(open(os.path.join(ROOT, "results", "seeds_002", "verdicts.json"), encoding="utf-8"))
    step = [[re.search(r"(?:step|converge) = (\w+)", old[s]["verdicts"]["048"][c][1]).group(1) for c in ("C3", "C6")] for s in old if s != "0"]
    same = sum(a == b for a, b in step)
    print("note 048: C6 prints the same step as C3 in %d of %d shifts" % (same, len(step)))
    held["T5"] = same == len(step) == 100
    fast = [pass_speed(1000 * i) for i in range(1, 101)]
    own, mid = pass_speed(0), st.median(f[1] for f in fast)
    print("note 048, the step of the first closest approach covers: seed 42 %.4f (step %d, start %.4f from the target); 100 shifts min %.4f, median %.4f, max %.4f; start on the target's line in %d" % (
        own[1], own[0], own[2], min(f[1] for f in fast), mid, max(f[1] for f in fast), sum(f[3] for f in fast)))
    held["T6"] = 0.025 <= mid <= 0.035 and all(f[3] for f in fast)
    print()
    for t in sorted(held):
        print("%s  %s" % (t, "HELD" if held[t] else "REFUTED"))
    digest = hashlib.sha256(json.dumps([held, count, changed, same, round(mid, 4)], sort_keys=True).encode()).hexdigest()
    print("VERDICT %d of %d as registered (T7: --sabotage)\nDIGEST %s" % (sum(held.values()), len(held), digest))
    if RECORDED:
        return 0 if (sorted(t for t in held if held[t]), digest) == RECORDED else 1
    return 0 if all(held.values()) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
