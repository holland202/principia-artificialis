#!/usr/bin/env python3
"""theorems.py - RECHECK-002: the statements called "Theorem" in notes 012, 013 and 014, each against one small counterexample.

  python experiments/recheck_002/theorems.py              exit 0 when every counterexample works
  python experiments/recheck_002/theorems.py --sabotage   each counterexample is replaced by a case where the statement is true; must exit 1

EXPLORATORY. NumPy only. Deterministic. Claude (Anthropic), at Chad Holland's direction. SELF-TESTED.
"""
import sys

import numpy as np

SABOTAGE = "--sabotage" in sys.argv[1:]
results = []


def check(name, ok):
    results.append(bool(ok))
    print(f"  CHECK {name}: {'yes' if ok else 'NO'}")


def attention_step(h, q, k, v):
    """One head, no bias, no LayerNorm, residual connection: h + softmax(QK) V h, as in note 013."""
    score = (h @ q) @ (h @ k).T / np.sqrt(q.shape[1])
    a = np.exp(score - score.max(1, keepdims=True))
    return h + (a / a.sum(1, keepdims=True)) @ h @ v


def jacobian(f, x, step=1e-5):
    flat = x.ravel()
    out = np.empty((flat.size, flat.size))
    for i in range(flat.size):
        up, down = flat.copy(), flat.copy()
        up[i] += step
        down[i] -= step
        out[:, i] = (f(up.reshape(x.shape)) - f(down.reshape(x.shape))).ravel() / (2 * step)
    return out


def note013():
    print("== note 013, Theorems 2.2 and 3.1: the residual attention step as a Hamiltonian (symplectic) map ==")
    print("  A symplectic map keeps volume. At a point that it leaves where it is, the determinant of its Jacobian is 1, for ANY symplectic form.")
    print("  h = 0 is such a point here. There every token gets the mean, so the determinant is det(1 + V).")
    tokens, width, worst, away = 4, 6, 0.0, []
    for seed in range(20):
        rng = np.random.default_rng(seed)
        q, k, v = (rng.normal(0, 1 / np.sqrt(width), (width, width)) for _ in range(3))
        if SABOTAGE:  # a V for which det(1 + V) = 1: strictly triangular
            v = np.triu(v, 1)
        zero = np.zeros((tokens, width))
        assert np.array_equal(attention_step(zero, q, k, v), zero)
        det = np.linalg.det(jacobian(lambda h: attention_step(h, q, k, v), zero))
        worst = max(worst, abs(det - np.linalg.det(np.eye(width) + v)))
        away.append(abs(det - 1))
    print(f"  20 random heads, {tokens} tokens of width {width}: determinant away from 1 by {min(away):.3f} to {max(away):.3f}; formula and Jacobian agree to {worst:.0e}")
    check("no head of the 20 keeps the volume", min(away) > 1e-3)
    print("  Proposition 4.1 (LayerNorm as reduction): dividing an even number of dimensions by one scaling leaves an odd number, and a symplectic space has an even one.")


def note012():
    print("\n== note 012, the 'key property' under Theorem 4.1: S(i) is computed without reading the content of h(i) ==")
    rng = np.random.default_rng(12)
    h, weight, v = rng.normal(size=(5, 8)), rng.random((5, 5)), rng.normal(size=(8, 8)) / 3
    weight[2, 2] = 0.0                                   # token 2 gives itself no attention, so only the last term can see it
    weight /= weight.sum(1, keepdims=True)

    def s(state, i):
        x = weight[i] @ state @ v.T
        norm = (x - x.mean()) / x.std()
        return norm if SABOTAGE else norm - state[i]     # the note's formula: LayerNorm(sum A V h) - h(i)
    moved = h.copy()
    shift = rng.normal(size=8)
    moved[2] += shift
    seen = float(np.linalg.norm(s(moved, 2) - s(h, 2)) / np.linalg.norm(shift))
    print(f"  change the content of token 2 by a vector of length 1: S(2) changes by {seen:.4f}")
    check("S(i) reads the content of h(i)", seen > 0.5)
    print("  Theorem 4.1 itself says 'a defect occurs if and only if ||S(i)|| > threshold' and defines a defect in no other way, so it is a definition.")


def note014():
    print("\n== note 014, Theorem 4.1: at a critical fixed point correlations fall off as a power of the distance ==")
    # Definition 3.2 calls a fixed point critical when the linearised beta function has an eigenvalue with zero real part.
    # Layers that change nothing: beta(g) = 0 for every g, so every state is a critical fixed point.
    rng, places, width, runs, keep = np.random.default_rng(14), 65, 16, 4000, 0.9
    h = np.empty((runs, places, width))
    h[:, 0] = rng.normal(size=(runs, width))
    for i in range(1, places):
        h[:, i] = keep * h[:, i - 1] + np.sqrt(1 - keep ** 2) * rng.normal(size=(runs, width))
    distance = np.array([4, 8, 16, 32])
    got = np.array([np.mean(np.einsum("rd,rd->r", h[:, 0], h[:, d]) ** 2) for d in distance]) / width ** 2
    if SABOTAGE:
        got = 1.0 / distance
    slopes = -np.diff(np.log(got - (0 if SABOTAGE else 1 / width))) / np.diff(np.log(distance))
    print("  counterexample: tokens in a chain where each keeps 0.9 of the one before, passed through layers that change nothing")
    print("  E|<h0, hd>|^2 at distance 4, 8, 16, 32: " + ", ".join(f"{x:.3f}" for x in got))
    print("  exponent of a power law, read off between neighbours: " + ", ".join(f"{x:.1f}" for x in slopes))
    check("no single exponent fits: it at least doubles from the first pair to the last", slopes[-1] > 2 * slopes[0])


if __name__ == "__main__":
    note013()
    note012()
    note014()
    print(f"\n{sum(results)} of {len(results)} counterexamples work")
    sys.exit(0 if all(results) else 1)
