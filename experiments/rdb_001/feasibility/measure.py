import numpy as np, time, sys
d = np.load(sys.argv[1]); X = np.arange(-50, 51)
rows, sizes = [], []
for k in d.files:
    n = int(k.split('_')[1]); v = d[k]; rows.append(v); sizes.append(np.full(v.shape[0], n, np.int8))
V = np.concatenate([r.astype(np.int32) for r in rows]); del rows; Sz = np.concatenate(sizes)
o = np.argsort(Sz, kind='stable'); V, Sz = V[o], Sz[o]
g = np.random.default_rng(99); h1 = g.integers(1, 2**62, X.size, dtype=np.int64) | 1; h2 = g.integers(1, 2**62, X.size, dtype=np.int64) | 1
k1 = np.zeros(len(V), np.int64); k2 = np.zeros(len(V), np.int64)
with np.errstate(over='ignore'):
    for j in range(X.size): k1 += V[:, j].astype(np.int64) * h1[j]; k2 += V[:, j].astype(np.int64) * h2[j]
_, first = np.unique(np.stack([k1, k2], 1), axis=0, return_index=True)
keep = np.zeros(len(V), bool); keep[first] = True; V, Sz = V[keep], Sz[keep]
print(f"distinct rules up to size 8 (union of pools, 128-bit hash dedupe): {len(V)}; table {V.nbytes/1e9:.2f} GB as int32")
V32 = V; near = np.where(np.abs(X) <= 10)[0]; far = np.where(np.abs(X) > 10)[0]
rng = np.random.default_rng(7)
def consistent(cols, vals):
    m = np.ones(len(V32), bool)
    for c, v in zip(cols, vals): m &= (V32[:, c] == v)
    return np.nonzero(m)[0]
# B2 per-episode time, k=6, rule drawn from table
ts = []
for _ in range(50):
    r = rng.integers(len(V32)); cols = rng.choice(near, 6, replace=False)
    t = time.perf_counter(); idx = consistent(cols, V32[r, cols]); ts.append(time.perf_counter() - t)
print(f"B2 lookup, k=6, 50 episodes: median {np.median(ts)*1000:.0f} ms, max {max(ts)*1000:.0f} ms")
# T3 rates with 4 observations
N = 300; ident = amb = 0; disc = 0
for _ in range(N):
    r = rng.integers(len(V32)); cols = rng.choice(near, 4, replace=False)
    idx = consistent(cols, V32[r, cols]); ms = Sz[idx].min(); mins = idx[Sz[idx] == ms]
    far_vals = V32[np.ix_(mins, far)]
    if r not in set(mins.tolist()): disc += 1
    elif len(np.unique(far_vals, axis=0)) == 1: ident += 1
    else: amb += 1
print(f"T3, 4 observations, {N} rules drawn uniformly from the size<=8 table: identifiable {ident}, ambiguous {amb}, discarded (rule not among smallest fits) {disc}")
fit = 0
for _ in range(N):
    cols = rng.choice(near, 4, replace=False); vals = rng.integers(-100, 101, 4)
    if len(consistent(cols, vals)): fit += 1
print(f"T3 noise, {N} draws of 4 random outputs in [-100,100]: {fit} fitted by some program up to size 8, {N-fit} usable as noise")
