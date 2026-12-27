#!/usr/bin/env python3
"""SEEDS-003, EXPLORATORY (not registered): note 048's program uses the force from before the step for both half kicks. What does that do?

  python experiments/seeds_003/integrator.py      prints the comparison for seed 42 and for the 100 shifts of SEEDS-002 (about a minute). Always exit 0: it judges nothing.

Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import statistics as st

import numpy as np


def go(seed, verlet, steps=4000):
    t = np.random.default_rng(seed).normal(0, 1, 64)
    t /= np.linalg.norm(t)
    q, p, r = np.random.default_rng(seed).normal(0, 0.5, 64), np.zeros(64), []

    def force(q):
        d = q - t
        x = np.linalg.norm(d) + 1e-9
        return -(d + (0.4 * np.pi / x) * d * np.cos(4 * np.pi * x))

    def energy():
        x = np.linalg.norm(q - t)
        return float(0.5 * p @ p + 0.5 * x * x + 0.1 * np.sin(4 * np.pi * x))
    first = energy()
    for _ in range(steps):
        F = force(q)
        ph = p + 0.005 * F
        q = q + 0.01 * ph
        p = ph + 0.005 * (force(q) if verlet else F)
        r.append(float(np.linalg.norm(q - t)))
    return energy() / first, next((i for i, x in enumerate(r) if x < 1e-3), None), next(i for i in range(1, steps - 1) if r[i - 1] > r[i] < r[i + 1])


if __name__ == "__main__":
    for name, verlet in (("as in the program", False), ("velocity Verlet", True)):
        e, hit, near = go(42, verlet)
        many = [go(42 + 1000 * i, verlet) for i in range(1, 101)]
        ratio = [m[0] for m in many]
        print("%-18s seed 42: energy after 4000 steps x%.4f, first step under 0.001: %s, first closest approach: %d" % (name, e, hit, near))
        print("%-18s 100 shifts: energy x%.4f to x%.4f, median x%.4f; never under 0.001 in %d; at step 153 in %d" % (
            "", min(ratio), max(ratio), st.median(ratio), sum(m[1] is None for m in many), sum(m[1] == 153 for m in many)))
