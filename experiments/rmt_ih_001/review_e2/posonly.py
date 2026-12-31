"""Best 'repeats' score of a head that never looks at the tokens. Exact large-sample value by counting, then what the best places reach inside one sample of 256 sequences.
Checks Gemini's derivation. Labels 1 to 300 are stand-ins; no registered label is drawn."""
import sys
from fractions import Fraction as Q
import numpy as np
P, L, V = (9, 13, 17, 21), 64, 63
c = Q(1, V); top = ask = Q(0); pooled = seq = Q(0); n = sum(L - p for p in P)
for t in range(1, L + 1):
    hit = {j: {p: Q(1) if (t - j) % p == 0 else c for p in P} for j in range(1, t)}               # chance that the token at place j equals the one at t
    ask += sum(Q(1) if t > p else 1 - (1 - c) ** (t - 1) for p in P) / 4
    if hit: top += max(sum(h.values()) for h in hit.values()) / 4
    live = [p for p in P if t > p]
    if live:
        pooled += max(sum(h[p] for p in live) for h in hit.values()) / n
        seq += max(sum(h[p] / (L - p) for p in live) for h in hit.values()) / 4
print(f"our definition, every query with an earlier copy: {float(top / ask):.4f}"); print(f"only t > period, pooled: {float(pooled):.4f} = {pooled}; averaged per sequence: {float(seq):.4f}")
def sample(label, n):
    r = np.random.default_rng(label); x = np.zeros((n, L + 1), int)
    for i in range(n): p = int(r.choice(P)); x[i, 1:] = np.resize(r.integers(1, V + 1, size=p), L)
    same = x[:, :, None] == x[:, None, :]; after = np.zeros_like(same); after[:, :, 1:] = same[:, :, :-1]; i = np.arange(L + 1); after &= i[None, None, :] < i[None, :, None]; a = after.any(-1); a[:, 0] = False
    return after[:, :, :].sum(0).max(-1)[1:].sum() / a.sum(), max((after[:, np.arange(k, L + 1), np.arange(k, L + 1) - k] ).sum() for k in range(1, 60)) / a.sum()
v = np.array([sample(s, 256) for s in range(1, 301)])
print(f"300 samples of 256 sequences, places picked after seeing the sample: mean {v[:,0].mean():.3f}, largest {v[:,0].max():.3f}; one fixed distance: mean {v[:,1].mean():.3f}, largest {v[:,1].max():.3f}")
