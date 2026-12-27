#!/usr/bin/env python3
"""FER-001, EXPLORATORY: written after the result was seen, to find out why it came out so. No prediction, no verdict.

  python experiments/fer_001/why.py      about one minute
Written by Claude (Anthropic, Opus 5.6). SELF-TESTED only.
"""
import numpy as np

import fer

NAMES = ("curvature", "entropy production", "persistence", "gaps")
WEIGHTS = (0.1, 1.0, 1.0, 0.5)

print("1. the four parts of F for the note's two paths, no noise")
right, wrong = (fer.note.generate_trajectory(15, c) for c in (True, False))
a, b = fer.terms(right), fer.terms(wrong)
for name, x, y in zip(NAMES, a, b):
    print("  %-19s right %+.4f  wrong %+.4f  wrong minus right %+.4f" % (name, x, y, y - x))
print("  %-19s right %+.4f  wrong %+.4f  wrong minus right %+.4f" % ("F", sum(a), sum(b), sum(b) - sum(a)))


def table(kind, noise, seed=0, n=200):
    rng = np.random.default_rng([43, 44, fer.KINDS.index(kind), seed, 7])
    paths = [[fer.noisy(p, rng, noise) for p in fer.pair(kind, rng)] for _ in range(n)]
    return np.array([[fer.terms(p) for p in pr] for pr in paths])  # pairs x (right, wrong) x 4


print("\n2. the note's own benchmark (N) with less and less noise: AUC of F, of F without the gaps, and median gaps part")
for noise in (0.3, 0.1, 0.03, 0.01, 1e-3, 1e-4, 1e-5, 1e-6, 0.0):
    t = table("N", noise)
    print("  noise %-6g F %.4f   without gaps %.4f   gaps: right %+.4f wrong %+.4f" % (
        noise, fer.auc(t[:, 0].sum(1), t[:, 1].sum(1)), fer.auc(t[:, 0, :3].sum(1), t[:, 1, :3].sum(1)), *np.median(t[:, :, 3], axis=0)))

print("\n3. AUC of each part alone, and of F without it, noise 0.1")
for kind in "NACE":
    t = table(kind, 0.1)
    alone = [fer.auc(t[:, 0, k], t[:, 1, k]) for k in range(4)]
    rest = [k for k in range(4)]
    out = [fer.auc(t[:, 0][:, [j for j in rest if j != k]].sum(1), t[:, 1][:, [j for j in rest if j != k]].sum(1)) for k in range(4)]
    print("  %s alone  " % kind + "  ".join("%s %.3f" % (n, x) for n, x in zip(NAMES, alone)))
    print("    without " + " ".join("%s %.3f " % (n, x) for n, x in zip(NAMES, out)))
