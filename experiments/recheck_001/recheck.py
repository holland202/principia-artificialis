#!/usr/bin/env python3
"""recheck.py - RECHECK-001: five older notes against what their own programs print.

  python experiments/recheck_001/recheck.py              prints every number used in the dated additions of
                                                         2026-12-29 to notes 041, 042, 048, 051 and 063
  python experiments/recheck_001/recheck.py --sabotage   six of the seven checks are planted away; must exit 1 with 1 of 7

EXPLORATORY: nothing here was registered. The programs of the notes are imported, not copied, wherever they allow it.
NumPy and the standard library. Deterministic. Claude (Anthropic), at Chad Holland's direction.
"""
import contextlib
import dataclasses
import io
import math
import os
import sys
import types

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "scripts"), ROOT]
SABOTAGE = "--sabotage" in sys.argv[1:]
checks = []


def check(name, ok):
    checks.append((name, bool(ok)))
    print(f"  CHECK {name}: {'yes' if ok else 'NO'}")


# ---------------------------------------------------------------- note 041
def note041():
    import note041_reference as n
    print("== note 041: its demo prints the reverse of its own prediction line ==")
    size = 20
    chain, star = np.zeros((size, size)), np.zeros((size, size))
    for i in range(1, size):
        chain[i, i - 1] = 0.9
        star[0, i] = star[i, 0] = 0.9
    chain = (chain + chain.T) / 2                      # as the note does it: the chain's links become 0.45, the star's stay 0.9
    if SABOTAGE:
        chain, star = star, chain
    mean = {k: float(n.persistent_components_0d(w.copy(), thresholds=50).mean()) for k, w in (("chain", chain), ("star", star))}
    print(f"  as the note measures it: chain {mean['chain']:.2f}, star {mean['star']:.2f} (predicted: chain highest, star lowest)")
    check("the chain has the lower mean, against the prediction", mean["chain"] < mean["star"])
    # The program joins the weakest links first, so pairs with no attention at all (weight 0) count as closest.
    # Strongest first is the usual reading of attention: hand the program 1 - W.
    same = {}
    for name, w in (("chain", chain), ("star", star)):
        w = np.where(w > 0, 0.9, 0.0)
        same[name] = n.persistent_components_0d(1 - w, thresholds=50)
    print(f"  strongest link first, all links 0.9: chain {same['chain'].mean():.2f}, star {same['star'].mean():.2f}")
    print(f"  the two curves are equal at every threshold: {bool((same['chain'] == same['star']).all())}")


# ---------------------------------------------------------------- note 042
def path042(right, steps=15, words=50):
    """The note's path, with the two answers left standing."""
    start, goal, wrong = np.full(words, 0.1 / (words - 1)), np.full(words, 0.05 / (words - 3)), np.full(words, 0.02 / (words - 3))
    start[0] = 0.9
    goal[[5, 0, 1]] = 0.8, 0.1, 0.05
    wrong[[10, 0, 1]] = 0.9, 0.05, 0.03
    out = []
    for s in range(steps):
        if not right and s > steps // 2:
            b = (s - steps // 2) / (steps // 2)
            x = (1 - b) * out[-1] + b * wrong
        else:
            x = (1 - s / (steps - 1)) * start + s / (steps - 1) * goal
        out.append(x / x.sum())
    return np.array(out)


def note042():
    import note042_reference as n

    def low(path):
        return min(n.coarse_ricci(path[i], path[i + 1]) for i in range(len(path) - 1))
    print("\n== note 042: neither path contains its answer, and the sign follows the numbering and the step size ==")
    made = {r: n.synthetic_reasoning_trajectory(length=15, correct=r) for r in (True, False)}
    if SABOTAGE:
        made = {r: path042(r) for r in made}
    print(f"  as the note runs it, lowest curvature: right path {low(made[True]):.4f}, wrong path {low(made[False]):.4f}")
    print(f"  last step, right path: weight on word 5 (meant 0.8) {made[True][-1][5]:.4f}, on word 0 {made[True][-1][0]:.4f}")
    print(f"  last step, wrong path: weight on word 10 (meant 0.9) {made[False][-1][10]:.4f}, on word 0 {made[False][-1][0]:.4f}")
    check("neither answer is in its path", made[True][-1][5] < 0.05 and made[False][-1][10] < 0.05)
    check("the right path goes negative and the wrong one does not", low(made[True]) < 0 < low(made[False]))
    right, wrong = path042(True), path042(False)
    print(f"  with both answers left standing: right path {low(right):.4f} (weight on word 5 {right[-1][5]:.4f}), "
          f"wrong path {low(wrong):.4f} (weight on word 10 {wrong[-1][10]:.4f})")
    rng = np.random.default_rng(42)
    lows = np.array([(low(right[:, p]), low(wrong[:, p])) for p in (rng.permutation(50) for _ in range(1000))])
    print(f"  the same two paths with the 50 words numbered in 1000 random orders: right path negative in {(lows[:, 0] < 0).sum()}, "
          f"wrong path negative in {(lows[:, 1] < 0).sum()}")
    for steps in (15, 29, 57, 113):
        print(f"  the same two paths cut into {steps:3d} steps: right {low(path042(True, steps)):7.4f}, wrong {low(path042(False, steps)):7.4f}")


# ---------------------------------------------------------------- note 048
def line048(r0, a, steps, tol=None):
    """The note's step for the signed distance r along the line from the start to the target. Returns (first step whose
    distance is under tol, first closest approach). The full 64-dimensional motion never leaves this line."""
    c, dt, r, p, hit, turn, before = 0.1 * 4 * math.pi, 0.01, r0, 0.0, None, None, abs(r0)
    for i in range(steps):
        d = abs(r) + 1e-9
        f = -(r + c * r / d * math.cos(4 * math.pi * d)) * a
        r += dt * (p + 0.5 * dt * f)
        p += dt * f
        now = abs(r)
        if hit is None and tol is not None and now < tol:
            hit = i
        if turn is None and now > before:
            turn = i - 1
        before = now
        if turn is not None and (tol is None or hit is not None):
            break
    return hit, turn


def note048():
    with contextlib.redirect_stdout(io.StringIO()):
        import note048_reference as n
    print("\n== note 048: the 1/sqrt(a) law is a change of time units, and the yardstick is too fine for eta = 1 ==")

    def start(seed):
        t = np.random.default_rng(seed).normal(0, 1, 64)
        return float(np.linalg.norm(np.random.default_rng(seed).normal(0, 0.5, 64) - t / np.linalg.norm(t)))
    whole = n.run(aT=1.0)[0]
    base_hit, base_turn = line048(start(42), 1.0, 4000, 1e-3)
    print(f"  seed 42, governor off: the note's 64 dimensions reach 0.001 at step {whole}, one signed distance at step {base_hit}")
    check("the 64 dimensions are one", whole == base_hit)
    seeds = [s for s in range(1, 101)]
    base = {s: line048(start(s), 1.0, 4000)[1] for s in seeds}
    missed, tol = 0, 0.05 if SABOTAGE else 1e-3
    for eta in (1, 2, 4):
        a = math.exp(-eta * (41.1 - 38.5))
        want = 153 / math.sqrt(a)
        hit, _ = line048(start(42), a, int(4 * want), tol)
        missed += hit is None
        off = [abs(line048(start(s), a, int(4 * want))[1] / base[s] * math.sqrt(a) - 1) for s in seeds]
        print(f"  eta {eta}: a = {a:.6f}; 153/sqrt(a) = {want:.0f}; first step under {tol} with seed 42: "
              f"{hit if hit is not None else 'none in ' + str(int(4 * want)) + ' steps'}; "
              f"first closest approach, seeds 1 to 100: largest error {100 * max(off):.2f}%, within 15% in {sum(o <= .15 for o in off)}")
    check("as the note measures it, 048-b fails for one of the three", missed == 1)


# ---------------------------------------------------------------- note 051
def note051():
    try:
        import matplotlib  # noqa: F401  (the note's program imports it; nothing is drawn here)
    except ImportError:
        for name in ("matplotlib", "matplotlib.pyplot"):
            sys.modules[name] = types.ModuleType(name)
        sys.modules["matplotlib"].use = lambda *a, **k: None
        sys.modules["matplotlib"].pyplot = sys.modules["matplotlib.pyplot"]
    import note051_reference as n
    print("\n== note 051: the bounded fraction is the size of the set in the picture, not its connectedness ==")
    disk = n.bounded_fraction(0j, lim=0.7 if SABOTAGE else 1.6)
    print(f"  c = 0: bounded fraction {disk:.4f}; the unit disk's share of the 3.2 x 3.2 picture is {math.pi / 3.2 ** 2:.4f}")
    check("the fraction at c = 0 is not 'essentially 1'", disk < 0.5)
    for text, points in (("right edge of M (0.25)", (0.20, 0.25, 0.26, 0.30)), ("left part of M (down to -2)", (-1.0, -1.25, -1.4, -1.5, -1.75, -2.0))):
        print(f"  {text}: " + ", ".join(f"c = {c:.2f}: {n.bounded_fraction(complex(c)):.4f}" for c in points))


# ---------------------------------------------------------------- note 063
def note063():
    from ebll.experiment import build_synthetic_history
    from ebll.store import AppendOnlyStore
    print("\n== note 063: what the store keeps from being changed, and what it does not ==")
    store = AppendOnlyStore()
    build_synthetic_history(store)
    first = store.list_decisions()[0]
    log, prints = store.append_log(), store.fingerprints()
    try:
        first.gate_decision = "REFUSE"
        plain = "accepted"
    except dataclasses.FrozenInstanceError:
        plain = "refused"
    print(f"  record.gate_decision = ...                 : {plain}")
    was, now = first.gate_decision, "REFUSE" if first.gate_decision != "REFUSE" else "ALLOW"
    if not SABOTAGE:
        object.__setattr__(first, "gate_decision", now)
    print(f"  object.__setattr__(record, ...)            : the stored decision went from {was} to {store.list_decisions()[0].gate_decision}")
    print(f"  the store's own append log noticed it      : {store.append_log() != log}")
    print(f"  fingerprints taken before noticed it       : {store.fingerprints() != prints}")
    check("a stored decision was changed and the log is the same", store.list_decisions()[0].gate_decision != was and store.append_log() == log)


if __name__ == "__main__":
    for part in (note041, note042, note048, note051, note063):
        part()
    bad = [n for n, ok in checks if not ok]
    print(f"\n{len(checks) - len(bad)} of {len(checks)} checks came out as the additions say")
    sys.exit(1 if bad else 0)
