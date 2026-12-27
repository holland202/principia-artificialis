"""Bottom-up enumeration of grammar G (design v0.2) with observational-equivalence pruning.
Pools per size: nosplit and split (at most one threshold split). Distinct rule = distinct
output vector on x in [-50,50]. Prints counts and time per size; saves value tables."""
import numpy as np, time, sys, resource
X = np.arange(-50, 51, dtype=np.int64); CAP = 10**9
C = list(range(-5, 6)); DIV = [c for c in C if c != 0]; MOD = list(range(2, 8))
rng = np.random.default_rng(12345)
H1 = rng.integers(1, 2**62, size=X.size, dtype=np.int64) | 1
H2 = rng.integers(1, 2**62, size=X.size, dtype=np.int64) | 1
def keys(V):
    with np.errstate(over='ignore'):
        return (V * H1).sum(1).astype(np.uint64), (V * H2).sum(1).astype(np.uint64)
seen = {}   # pool -> set of (k1,k2)
def add(pool, V, store):
    if V.shape[0] == 0: return
    V = V[np.all(np.abs(V) <= CAP, axis=1)]
    if V.shape[0] == 0: return
    k1, k2 = keys(V)
    kk = k1.astype(object) * (2**64) + k2.astype(object) if False else None
    pairs = np.stack([k1, k2], 1)
    _, idx = np.unique(pairs, axis=0, return_index=True)
    idx.sort(); V = V[idx]; pairs = pairs[idx]
    keep = []
    s = seen[pool]; s_other = seen['nosplit'] if pool == 'split' else None
    for i, (a, b) in enumerate(map(tuple, pairs.tolist())):
        t = (a, b)
        if t in s or (s_other is not None and t in s_other): continue
        s.add(t); keep.append(i)
    if keep: store.append(V[keep])
seen['nosplit'] = set(); seen['split'] = set()
P = {'nosplit': {}, 'split': {}}
def get(pool, n): return P[pool].get(n, np.zeros((0, X.size), np.int64))
MAXS = int(sys.argv[1]); TLIM = float(sys.argv[2]); CH = 20000
t0 = time.time()
for n in range(1, MAXS + 1):
    st = {'nosplit': [], 'split': []}
    if n == 1:
        add('nosplit', np.stack([X] + [np.full_like(X, c) for c in C]), st['nosplit'])
    for pool in ('nosplit', 'split'):
        A = get(pool, n - 1)
        if A.shape[0]:
            add(pool, A * A, st[pool]); add(pool, np.abs(A), st[pool])
            ok = np.all(np.abs(A) <= 1000, axis=1); add(pool, A[ok] ** 3, st[pool])
        B = get(pool, n - 2)
        if B.shape[0]:
            for c in DIV: add(pool, np.floor_divide(B, c), st[pool])
            for c in MOD: add(pool, np.mod(B, c), st[pool])
            for c in C: add(pool, np.minimum(B, c), st[pool]); add(pool, np.maximum(B, c), st[pool])
    for l in range(1, n - 1):
        r = n - 1 - l
        for pl, pr, po in (('nosplit','nosplit','nosplit'), ('split','nosplit','split'), ('nosplit','split','split')):
            L, R = get(pl, l), get(pr, r)
            if not L.shape[0] or not R.shape[0]: continue
            for i in range(0, L.shape[0], max(1, CH // max(1, R.shape[0]) or 1)):
                Li = L[i:i + max(1, CH // max(1, R.shape[0]))]
                a = Li[:, None, :]; b = R[None, :, :]
                for op in (np.add, np.subtract, np.multiply):
                    if op is np.add and pl == pr and l > r: continue
                    if op is np.multiply and pl == pr and l > r: continue
                    add(po, op(a, b).reshape(-1, X.size), st[po])
                if time.time() - t0 > TLIM: break
            if time.time() - t0 > TLIM: break
    for l in range(1, n - 2):
        r = n - 2 - l
        L, R = get('nosplit', l), get('nosplit', r)
        if not L.shape[0] or not R.shape[0]: continue
        for c in C:
            m = X < c
            for i in range(0, L.shape[0], max(1, CH // max(1, R.shape[0]))):
                Li = L[i:i + max(1, CH // max(1, R.shape[0]))]
                add('split', np.where(m[None, None, :], Li[:, None, :], R[None, :, :]).reshape(-1, X.size), st['split'])
                if time.time() - t0 > TLIM: break
            if time.time() - t0 > TLIM: break
    for pool in st:
        if st[pool]: P[pool][n] = np.concatenate(st[pool])
    tot = len(seen['nosplit']) + len(seen['split'])
    mem = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
    print(f"size {n}: new nosplit {get('nosplit',n).shape[0]}, new split {get('split',n).shape[0]}, cumulative distinct {tot}, elapsed {time.time()-t0:.1f}s, peak RSS {mem:.2f} GB", flush=True)
    if time.time() - t0 > TLIM:
        print(f"TIME LIMIT {TLIM}s reached during size {n}; size {n} counts are partial", flush=True); break
np.savez_compressed(sys.argv[3], **{f"{p}_{k}": v for p in P for k, v in P[p].items()})
