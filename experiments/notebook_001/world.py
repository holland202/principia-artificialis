"""NOTEBOOK-001, the world: maps, signs, targets, looking. Nothing here knows about groups, nights or choosing."""
import numpy as np

SIGNS, GOOD, BAD = 12, 3, 3          # every place has each of 12 signs with chance 1/2
PLACES, LOOKS = 400, 40              # a map has 400 places, a searcher looks at 40
BASE = 0.08                          # chance of a target: 0.08, doubled by each good sign, halved by each bad one
FLAT = BASE * 1.5 ** GOOD * 0.75 ** BAD      # the same average chance, for worlds without a law
BITS = ((np.arange(1 << SIGNS)[:, None] >> np.arange(SIGNS)) & 1).astype(np.int16)

def rng(*key): return np.random.Generator(np.random.PCG64(np.random.SeedSequence([int(k) for k in key])))

def law(r, real=True):
    """+1 for three signs, -1 for three, 0 for six, and the chance of a target for each of the 4096 kinds of place."""
    v = np.zeros(SIGNS, np.int16); p = r.permutation(SIGNS); v[p[:GOOD]] = 1; v[p[GOOD:GOOD + BAD]] = -1
    return v, (BASE * 2.0 ** (BITS @ v) if real else np.full(1 << SIGNS, FLAT))

def maps(r, n, chance):
    """n maps: the kind of each place, whether it holds a target, and a lot that settles ties."""
    kind = r.integers(0, 1 << SIGNS, size=(n, PLACES), dtype=np.int64)
    return kind, r.random((n, PLACES)) < chance[kind], r.random((n, PLACES))

def look(weights, kind, lot):
    """The 40 places with the highest sum of weights, ties by lot. weights: (n, 12), or (n, 12) against the same n maps."""
    w = np.asarray(weights); s = np.einsum("nps,ns->np", BITS[kind], w, optimize=True) if w.dtype.kind == "i" else np.einsum("nps,ns->np", BITS[kind].astype(float), w)
    return np.argpartition(-(s + lot * (1.0 if w.dtype.kind == "i" else 1e-9)), LOOKS - 1, axis=1)[:, :LOOKS]
