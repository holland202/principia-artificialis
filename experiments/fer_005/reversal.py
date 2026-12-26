#!/usr/bin/env python3
"""FER-005: does note 043's F notice the direction of a path? Registered in docs/FER-005_PREREG.md.

  python experiments/fer_005/reversal.py              runs everything; exit 0 only for the recorded outcome
  python experiments/fer_005/reversal.py --sabotage   F replaced by its mean over both directions; must exit 1
Exit 2: wrong usage. A crash is never a pass. free_energy, the noise and movement are imported, not copied.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction, on a proposal by ChatGPT. SELF-TESTED only.
"""
import hashlib
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "scripts"), os.path.join(ROOT, "experiments", "fer_001")]
import note043_reference as note  # noqa: E402
from fer import movement, noisy  # noqa: E402

WORDS, STEPS, PAIRS, SEEDS, LEVELS, FORMS, TIE = 50, 15, 400, range(10), (0, 0.03, 0.1, 0.3), ("sudden", "slow"), 1e-9
SCORES = ("F", "without", "movement", "ending")
RECORDED = "96155365dff3da6349e456c1da16721729f0dd9a9c5f58159425ff6fe524c450"  # 4 of 5; W2 is REFUTED and kept


def state(alternative, main, share):
    p = np.full(WORDS, 0.01 / (WORDS - 2))
    p[alternative], p[main] = share, 0.99 - share
    return p


def taking_up(form, rng):
    a, m = rng.choice(WORDS, 2, replace=False)
    shares = [0.0001] * 7 + [0.49] * 8 if form == "sudden" else np.linspace(0.0001, 0.49, STEPS)
    return [state(a, m, s) for s in shares]


def without(path):
    return float(note.free_energy(path, (0.1, 0.0, 1.0, 0.5)))


def ending(path):
    return -float(path[-1].max())


def lower(right, wrong):
    """1 where the right value is lower, one half for a tie."""
    d = np.asarray(wrong) - np.asarray(right)
    return float(np.where(np.abs(d) <= TIE, 0.5, d > 0).mean())


def bench(F, form, level, seed):
    rng = np.random.default_rng([43, 5, FORMS.index(form), LEVELS.index(level), seed])
    up = [noisy(taking_up(form, rng), rng, level) for _ in range(PAIRS)]
    out = {}
    for name, f in zip(SCORES, (F, without, movement, ending)):
        wrong = np.array([f(p) for p in up])
        right = np.array([f(p[::-1]) for p in up])
        out[name] = [lower(right, wrong), lower(right[:, None], wrong[None, :])]
    return out


def main(argv):
    if argv not in ([], ["--sabotage"]):
        print(__doc__)
        return 2
    F = note.free_energy
    if argv:
        F = lambda p: (note.free_energy(p) + note.free_energy(p[::-1])) / 2  # noqa: E731
    jump = noisy(taking_up("sudden", np.random.default_rng(0)), np.random.default_rng(0), 0)
    gap = note.free_energy(jump) - note.free_energy(jump[::-1])
    slow = noisy(taking_up("slow", np.random.default_rng(0)), np.random.default_rng(0), 0)
    print("without noise, F of taking up minus F of dropping: sudden %.4f, slow %.4f" % (gap, note.free_energy(slow) - note.free_energy(slow[::-1])))
    for form, p in (("sudden", jump), ("slow", slow)):
        print("  one %s path, its largest two shares at each step: %s" % (form, " ".join("%.2f/%.2f" % tuple(np.sort(x)[:-3:-1]) for x in p)))

    runs = {(f, s): [bench(F, f, s, k) for k in SEEDS] for f in FORMS for s in LEVELS}
    med = {}
    for i, kind in enumerate(("paired: each path against its own reverse", "all pairs")):
        print("\n%s; median of ten seeds [lowest, highest]\n  form   noise  %s" % (kind, "".join("%-26s" % n for n in ("F", "F without entropy prod.", "movement", "ending"))))
        for (f, s), r in runs.items():
            row = []
            for n in SCORES:
                x = [b[n][i] for b in r]
                med[f, s, n, i] = float(np.median(x))
                row.append("%.4f [%.4f, %.4f]  " % (np.median(x), min(x), max(x)))
            print("  %-6s %-5s  %s" % (f, s, "".join(row)))

    gates = {"G1 the jump costs what the formula says": abs(gap - 3.1) <= 0.1,
             "G2 the two blind measures tie everywhere": all(b[n][0] == 0.5 for r in runs.values() for b in r for n in ("without", "movement"))}
    held = {
        "W1": all(b["F"][i] > b["movement"][i] for s in LEVELS for b in runs["sudden", s] for i in (0, 1)),
        "W2": all(med["sudden", s, "F", 1] >= 0.95 for s in LEVELS),
        "W3": all(med["slow", s, "F", 0] >= 0.90 for s in LEVELS),
        "W4": all(med["slow", s, "F", 1] < 0.65 for s in LEVELS),
        "W5": all(med[f, s, "ending", 1] >= med[f, s, "F", 1] for f in FORMS for s in LEVELS),
    }
    print()
    for k, v in gates.items():
        print("%-42s%s" % (k, "PASS" if v else "FAIL"))
    if not all(gates.values()):
        print("INSUFFICIENT_EVIDENCE: a gate failed, no prediction is judged")
        return 1
    for k, v in held.items():
        print("%s  %s" % (k, "HELD" if v else "REFUTED"))
    print("VERDICT %d of %d as registered" % (sum(held.values()), len(held)))
    keep = [held, {"%s %s %s %d" % k: round(v, 3) for k, v in med.items()}]
    digest = hashlib.sha256(json.dumps(keep, sort_keys=True).encode()).hexdigest()
    print("DIGEST %s" % digest)
    return 0 if not argv and digest == RECORDED else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
