#!/usr/bin/env python3
"""FER-001, EXPLORATORY, after the run: what costs F its edge between benchmarks M and A? Claude Duet noticed that they differ in more than the word numbers.

Same ten seeds, 400 pairs and noise 0.1 as fer.py. Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import numpy as np

import fer

ARMS = {"M": "words 0, 5, 10; weights 0.8 and 0.9, each +- 0.05", "weights": "as M, but both weights from 0.7 to 0.9, as in A",
        "same words": "as M, but random words, the same three for both paths", "words": "as M, but random words, drawn for each path on its own",
        "both": "random words for each path, weights as in A: this is A again"}


def pair(arm, rng):
    def draw():
        s, a, b = rng.choice(fer.WORDS, 3, replace=False) if arm in ("same words", "words", "both") else (0, 5, 10)
        return s, a, b

    def weights():
        return rng.uniform(.7, .9, 2) if arm in ("weights", "both") else (0.8 + rng.uniform(-.05, .05), 0.9 + rng.uniform(-.05, .05))
    s, a, _ = first = draw()
    right = fer.smooth(fer.peaked(s, .9), fer.peaked(a, weights()[0]))
    s, a, b = first if arm == "same words" else draw()
    wa, wb = weights()
    return right, fer.turn(fer.peaked(s, .9), fer.peaked(a, wa), fer.peaked(b, wb))


print("noise 0.1   AUC of F, median [lowest, highest] of ten seeds")
for n, arm in enumerate(ARMS):
    out = []
    for seed in fer.SEEDS:
        rng = np.random.default_rng([43, 45, n, seed])
        paths = [[fer.note.free_energy(fer.noisy(p, rng, 0.1)) for p in pair(arm, rng)] for _ in range(fer.PAIRS)]
        out.append(fer.auc(*zip(*paths)))
    print(f"  {arm:11s} {np.median(out):.4f}  [{min(out):.4f}, {max(out):.4f}]   {ARMS[arm]}", flush=True)
