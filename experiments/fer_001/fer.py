#!/usr/bin/env python3
"""FER-001: does note 043's F recognise wrong reasoning, or one kind of path? Registered in docs/FER-001_PREREG.md, changed before the run in docs/FER-001_DEVIATION_1.md.

  python experiments/fer_001/fer.py              runs everything (about two minutes); exit 0 only for the recorded outcome
  python experiments/fer_001/fer.py --sabotage   F replaced by a random number; must exit 1
Exit 2: wrong usage. A crash is never a pass. free_energy and the note's paths are imported from scripts/note043_reference.py, not copied.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import hashlib
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note043_reference as note  # noqa: E402

STEPS, WORDS, PAIRS, SEEDS, RENAMINGS = 15, 50, 400, range(10), 2000
RECORDED = "38b2ba216932669c02b51f49200752f445777564b9c8418614b9548007ce25a3"  # 5 of 9; F1, F2, F3 and F7 are REFUTED and kept


def peaked(word, weight):
    p = np.full(WORDS, (1 - weight) / (WORDS - 1))
    p[word] = weight
    return p


def smooth(a, b):
    """The note's straight line from a to b."""
    return [(1 - t / (STEPS - 1)) * a + t / (STEPS - 1) * b for t in range(STEPS)]


def turn(a, b, c):
    """The note's wrong path: towards b until step 7, then blended into c as the note does it."""
    path = smooth(a, b)[:STEPS // 2 + 1]
    for t in range(STEPS // 2 + 1, STEPS):
        w = (t - STEPS // 2) / (STEPS // 2)
        path.append((1 - w) * path[-1] + w * c)
    return path


def wander(a, rng, start):
    path, last = [a], start
    for t in range(1, STEPS):
        if (t - 1) % 3 == 0:
            last = rng.choice([w for w in range(WORDS) if w != last])
            goal = peaked(last, rng.uniform(0.7, 0.9))
        w = ((t - 1) % 3 + 1) / 3
        path.append((1 - w) * path[-1] + w * goal)
    return path


def noisy(path, rng, size):
    p = np.array(path) * np.exp(size * rng.standard_normal((len(path), WORDS)))
    return list(p / p.sum(axis=1, keepdims=True))


def pair(kind, rng):
    """One right and one wrong path. Every random choice of the two is drawn separately."""
    if kind == "N":
        return note.generate_trajectory(STEPS, True), note.generate_trajectory(STEPS, False)
    if kind == "M":
        return (smooth(peaked(0, 0.9), peaked(5, 0.8 + rng.uniform(-.05, .05))),
                turn(peaked(0, 0.9), peaked(5, 0.8 + rng.uniform(-.05, .05)), peaked(10, 0.9 + rng.uniform(-.05, .05))))

    def draw():
        s, answer, other = rng.choice(WORDS, 3, replace=False)
        return s, peaked(s, 0.9), peaked(answer, rng.uniform(.7, .9)), peaked(other, rng.uniform(.7, .9)), answer
    _, a, b, c, _ = draw()
    right = turn(a, c, b) if kind == "E" else smooth(a, b)
    s, a, b, c, answer = draw()
    if kind in ("A", "P3"):
        wrong = turn(a, b, c)
    elif kind in ("B", "E"):
        wrong = smooth(a, c)
    elif kind == "C":
        wrong = smooth(a, peaked(answer, rng.uniform(.2, .4)))
    else:
        wrong = wander(a, rng, s)
    if kind == "P3":  # random paths in the place of the right ones
        right = [peaked(w, 0.8) for w in rng.integers(0, WORDS, STEPS)]
    return right, wrong


def movement(path):
    return float(np.abs(np.diff(np.array(path), axis=0)).sum())


def terms(path):
    """The four parts of F, each with its weight, taken from the note's own function."""
    return [note.free_energy(path, tuple(w if i == k else 0.0 for i, w in enumerate((0.1, 1.0, 1.0, 0.5)))) for k in range(4)]


def auc(right, wrong):
    r, w = np.asarray(right)[:, None], np.asarray(wrong)[None, :]
    return float((r < w).mean() + 0.5 * (r == w).mean())


KINDS = ["N", "M", "A", "B", "C", "D", "E", "P3"]


def bench(F, kind, seed, noise):
    rng = np.random.default_rng([43, 44, KINDS.index(kind), seed])
    paths = [[noisy(p, rng, noise) for p in pair(kind, rng)] for _ in range(PAIRS)]  # note: the note's generator sets only numpy's old global seed
    r, w = [p[0] for p in paths], [p[1] for p in paths]
    fr, fw = [F(p) for p in r], [F(p) for p in w]
    out = {"F": auc(fr, fw), "movement": auc([movement(p) for p in r], [movement(p) for p in w]), "distinct": len(set(fr + fw))}
    if seed == 0:
        out["terms"] = [np.median([terms(p) for p in x[:100]], axis=0).round(3).tolist() for x in (r, w)]
        out["sample"] = [[int(np.argmax(p)) for p in x[0]] for x in (r, w)]
    return out


def renamed(F, right, wrong):
    rng, flips = np.random.default_rng([43, 44, 99]), 0
    values = []
    for _ in range(RENAMINGS):
        order = rng.permutation(WORDS)
        a, b = F([p[order] for p in right]), F([p[order] for p in wrong])
        flips += a >= b
        values.append((a, b))
    v = np.array(values)
    return flips / RENAMINGS, v.min(axis=0).round(4).tolist(), v.max(axis=0).round(4).tolist()


def main(argv):
    if argv not in ([], ["--sabotage"]):
        print(__doc__)
        return 2
    F = note.free_energy
    if argv:
        blind = np.random.default_rng(1)
        F = lambda path: float(blind.random())  # noqa: E731
    keep = {}

    right, wrong = note.generate_trajectory(STEPS, True), note.generate_trajectory(STEPS, False)
    ends = [np.array(p[-1]) for p in (right, wrong)]
    start = np.array(right[0])

    def rebuild(goal, extra):  # the note's targets as its code leaves them, before it normalises
        g = np.full(WORDS, extra / (WORDS - 3))
        g[0], g[1] = goal
        return g
    good, bad = rebuild((0.1, 0.05), 0.05), rebuild((0.05, 0.03), 0.02)
    norm = lambda p: p / p.sum()  # noqa: E731
    mine_right = [norm((1 - t / 14) * start + t / 14 * good) for t in range(15)]
    mine_wrong = mine_right[:8]
    for t in range(8, 15):
        mine_wrong.append(norm((1 - (t - 7) / 7) * mine_wrong[-1] + (t - 7) / 7 * bad))
    same = max(np.abs(np.array(a) - np.array(b)).max() for a, b in ((right, mine_right), (wrong, mine_wrong)))
    values = [round(F(right), 4), round(F(wrong), 4)]
    g1 = same < 1e-12 and values == [-1.0232, -0.6320]
    print("the note's two paths: F %.4f and %.4f; largest difference to a rebuild by hand %.0e" % (*values, same))
    print("their last steps, total variation: %.4f" % (np.abs(ends[0] - ends[1]).sum() / 2))
    m = smooth(peaked(0, .9), peaked(5, .8)), turn(peaked(0, .9), peaked(5, .8), peaked(10, .9))
    keep["meant"] = [round(F(p), 4) for p in m]
    print("the same two as the note means them (words 5 and 10 really get their weight): F %.4f and %.4f" % tuple(keep["meant"]))

    for noise in (0.1, 0.03, 0.3):
        print("\nnoise %s   AUC of F, median [lowest, highest]     AUC of movement" % noise)
        for kind in KINDS:
            runs = [bench(F, kind, s, noise) for s in SEEDS]
            f, v = [r["F"] for r in runs], [r["movement"] for r in runs]
            keep["%s %s" % (noise, kind)] = [[round(x, 4) for x in f], [round(x, 4) for x in v]]
            print("  %-3s %.4f  [%.4f, %.4f]     %.4f  [%.4f, %.4f]" % (kind, np.median(f), min(f), max(f), np.median(v), min(v), max(v)))
            if noise == 0.1:
                keep["look " + kind] = runs[0]
                keep["distinct " + kind] = [r["distinct"] for r in runs]
    print("\nmedian of the four parts of F (curvature, entropy production, persistence, gaps), noise 0.1, seed 0; and the leading word of one path")
    for kind in KINDS:
        look = keep["look " + kind]
        for i, name in enumerate(("right", "wrong") if kind != "P3" else ("random", "wrong")):
            print("  %-3s %-6s %s   %s" % (kind, name, " ".join("%+.3f" % x for x in look["terms"][i]), " ".join(map(str, look["sample"][i]))))
    print("distinct values of F among %d: at least %d on every benchmark" % (2 * PAIRS, min(min(keep["distinct " + k]) for k in KINDS)))

    keep["renamed"] = {"N": renamed(F, right, wrong), "M": renamed(F, *m)}
    print("\nthe 50 words renumbered %d times, the same way for both paths: how often the right path gets the higher F" % RENAMINGS)
    for k, (share, low, high) in keep["renamed"].items():
        print("  %s %.4f   F right from %.4f to %.4f, F wrong from %.4f to %.4f" % (k, share, low[0], high[0], low[1], high[1]))

    med = {k: float(np.median(keep["0.1 " + k][0])) for k in KINDS}
    base = med["A"] - 0.5
    kept = {k: (med[k] - 0.5) / base for k in "BCDE"}
    print("\nedge kept, against A: " + "  ".join("%s %.0f%%" % (k, 100 * x) for k, x in kept.items()))
    g2 = abs(med["B"] - 0.5) <= 0.05
    held = {
        "F1": med["N"] >= 0.95,
        "F2": med["A"] <= med["N"] - 0.05,
        "F3": max(keep["0.1 C"][0]) < 0.5,
        "F4": med["D"] >= 0.90,
        "F5": max(keep["0.1 E"][0]) < 0.5,
        "F6": float(np.median(keep["0.1 A"][1])) >= med["A"] - 0.03,
        "F7": keep["renamed"]["N"][0] >= 0.05,
        "F8": sum(kept[k] < 0.40 for k in "BCE") >= 2,
        "F9": not 0.05 <= med["P3"] <= 0.95,
    }
    print("G1 the note's paths and values   %s\nG2 B is a coin toss              %s\n" % tuple("PASS" if g else "FAIL" for g in (g1, g2)))
    for k, v in held.items():
        print("%s  %s" % (k, "HELD" if v else "REFUTED"))
    print("VERDICT %d of %d as registered" % (sum(held.values()), len(held)))
    short = {k: [[round(x, 3) for x in y] for y in v] for k, v in keep.items() if k[:2] == "0."}
    digest = hashlib.sha256(json.dumps([g1, g2, {k: bool(v) for k, v in held.items()}, short], sort_keys=True).encode()).hexdigest()
    print("DIGEST %s" % digest)
    if not argv:
        os.makedirs(os.path.join(ROOT, "results", "fer_001"), exist_ok=True)
        with open(os.path.join(ROOT, "results", "fer_001", "values.json"), "w", encoding="utf-8") as f:
            json.dump(keep, f, indent=1, sort_keys=True)
    if argv:
        print("sabotage: F1, F4 and G1 must fail: %s" % ("they do" if not (held["F1"] or held["F4"] or g1) else "NOT ALL DO"))
        return 1 if not (held["F1"] or held["F4"] or g1) else 0
    return 0 if g1 and g2 and digest == RECORDED else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
