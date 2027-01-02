"""NOTEBOOK-002, the world that changes. Signs, looking and random streams come from NOTEBOOK-001 (experiments/notebook_001/world.py).
Nothing here knows about groups, nights or choosing."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "notebook_001"))
from world import BASE, BITS, FLAT, LOOKS, PLACES, SIGNS, law, look, rng      # the real functions, not copies

FUTURES = ("split", "turn")

def chances(v, real=True): return BASE * 2.0 ** (BITS @ v) if real else np.full(1 << SIGNS, FLAT)

def worlds_of(r, real=True):
    """The old world and its two futures, each as (law, chance of a target for each kind of place, pair of signs that always come together or None).
    old: two of the good signs always come together. split: the same law, and the two now come separately. turn: the two stay together,
    the third good sign turns bad and one bad sign turns good."""
    v, _ = law(r, real); good, bad = np.flatnonzero(v > 0), np.flatnonzero(v < 0); good, bad = r.permutation(good), r.permutation(bad)
    pair = (int(good[0]), int(good[1])); t = v.copy(); t[good[2]], t[bad[0]] = -1, 1
    return {"old": (v, chances(v, real), pair), "split": (v, chances(v, real), None), "turn": (t, chances(t, real), pair)}

def draw(r, n, chance, pair):
    """n maps: the kind of each place, whether it holds a target, and a lot that settles ties. With a pair, the second sign copies the first."""
    kind = r.integers(0, 1 << SIGNS, size=(n, PLACES), dtype=np.int64)
    if pair is not None: a, b = pair; kind = (kind & ~(1 << b)) | (((kind >> a) & 1) << b)
    return kind, r.random((n, PLACES)) < chance[kind], r.random((n, PLACES))
