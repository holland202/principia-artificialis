#!/usr/bin/env python3
"""OPEN-ANSWERS-001, part 2: small networks. Notes 039 (D4), 040 (R4, R5, R7) and 045 (what predicts forgetting).

Fresh code: all networks of a group are trained at once as one array. Task, sizes, learning rates and thresholds are the
notes' own; the seeds (8000 and up) are new. NumPy only.
    python experiments/open_answers_001/nets.py [--sabotage]
"""
import contextlib
import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor

for v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np  # noqa: E402

SAB = '--sabotage' in sys.argv
RES, ALL = [], []
sig = lambda z: 1 / (1 + np.exp(-np.clip(z, -40, 40)))


def check(name, ok, recorded):
    out = 'HELD' if ok else 'REFUTED'
    RES.append((name, out, recorded)); print(f'  => {name}: {out}')


def ranks(x):
    x = np.asarray(x, float); u, inv, k = np.unique(x, return_inverse=True, return_counts=True); return (np.cumsum(k) - (k - 1) / 2)[inv]


def rho(a, b):
    a, b = ranks(a), ranks(b); return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else 0.0


# ---------------------------------------------------------------- training, P networks side by side
def forward(p, X, mask=None):
    h = np.tanh(X @ p[0] + p[1][:, None]); h = h if mask is None else h * mask
    return h, (h @ p[2][..., None])[..., 0] + p[3][:, None]


def train(seeds, H=20, steps=2600, bs=64, lr=.3, drop=None, l1=None, frag=None, data=None, scale=.4):
    """drop, l1 and frag: one number per network (chance to drop a unit, weight penalty, strength of the fragment term)"""
    P = len(seeds); R = [np.random.default_rng(s) for s in seeds]; z = np.zeros(P)
    drop, l1, frag = (z if v is None else np.asarray(v, float) for v in (drop, l1, frag))
    p = [np.stack([r.normal(0, scale, (4, H)) for r in R]), np.zeros((P, H)), np.stack([r.normal(0, scale, H) for r in R]), np.zeros(P)]
    own, ob = np.zeros((P, H)), np.zeros(P); G = np.random.default_rng([seeds[0], P, 77]); K = 5
    for _ in range(steps):
        if data is None: X = G.normal(size=(P, bs, 4)); y = X[..., 0] > 0
        else: X, y = data
        n = X.shape[1]; h = np.tanh(X @ p[0] + p[1][:, None]); keep = (G.random((P, H)) >= drop[:, None]) / (1 - drop[:, None])
        g = (sig((h * keep[:, None] @ p[2][..., None])[..., 0] + p[3][:, None]) - y) / n
        gh = g[..., None] * (p[2] * keep)[:, None]
        if frag.any():
            F = (np.argsort(G.random((P, H)), 1) < K) * (H / K); a = (sig((h * F[:, None] @ own[..., None])[..., 0] + ob[:, None]) - y) / n * frag[:, None]
            gh = gh + a[..., None] * (own * F)[:, None]; own -= lr * (np.swapaxes(h, 1, 2) @ a[..., None])[..., 0] * F; ob -= lr * a.sum(1)
        gh = gh * (1 - h * h); g2 = (np.swapaxes(h, 1, 2) @ g[..., None])[..., 0] * keep
        p[0] -= lr * (np.swapaxes(X, 1, 2) @ gh + l1[:, None, None] * np.sign(p[0])); p[1] -= lr * gh.sum(1)
        p[2] -= lr * (g2 + l1[:, None] * np.sign(p[2])); p[3] -= lr * g.sum(1)
    return p


T = np.random.default_rng(990).normal(size=(3000, 4)); TY = T[:, 0] > 0
pick = lambda p, i: [w[i] for w in p]


def acc(p, mask=None, n=3000): return ((forward(p, T[:n], mask)[1] > 0) == TY[:n]).mean(1)


def flipped(p, q, r):
    return [np.where(r.random(p[0].shape[1:]) < q, -1, 1) * p[0]] + p[1:]


def info(bit, on, f):
    """bits that the on/off pattern of the units f tells about `bit`"""
    pat = (on[:, f] @ (1 << np.arange(len(f)))).astype(int); J = np.bincount(pat * 2 + bit, minlength=2 << len(f)).reshape(-1, 2) / len(bit)
    M = J.sum(1, keepdims=True) * J.sum(0, keepdims=True); k = J > 0; return float((J[k] * np.log2(J[k] / M[k])).sum())


def redundancy(p, k, bits=None, flips=0.0, reps=40, seed=551):
    """the note's measure: mean information in a random fragment of k units, less the same with the bit shuffled"""
    r = np.random.default_rng(seed); X = r.normal(size=(5000, 4)); bits = bits or (0,); out = []; H = p[0].shape[2]
    for i in range(len(p[3])):
        v = []
        for _ in range(reps):
            q = pick(p, slice(i, i + 1)); q = flipped(q, flips, r) if flips else q
            if flips or not v: on = forward(q, X)[0][0] > 0
            f = r.choice(H, k, replace=False)
            for b in bits: t = (X[:, b] > 0).astype(int); v.append(info(t, on, f) - info(r.permutation(t), on, f))
        out.append(max(0.0, np.mean(v)))
    return np.array(out)


GRID = np.linspace(0, .9, 19)


def tolerance(p, kind, bar=.9, reps=24):
    """largest share of lost units, or of flipped first-layer signs, at which the mean accuracy is still at least 0.9"""
    ok = np.ones(len(p[3]), bool); last = np.zeros(len(p[3]))
    for q in GRID:
        a = np.mean([acc(p, np.random.default_rng([7100, t]).random(p[0].shape[2]) > q, 1500) if kind == 'units' else acc(flipped(p, q, np.random.default_rng([9100, t])), None, 1500) for t in range(reps)], 0)
        ok &= a >= bar; last[ok] = q
        if not ok.any(): break
    return last


def forget(p, lr=.05, cap=400):
    """gradient ascent on the loss until accuracy falls under 0.6"""
    p = [w.copy() for w in p]; r = np.random.default_rng(78); P = len(p[3]); s = np.full(P, cap); live = np.ones(P, bool)
    for t in range(cap):
        hit = live & (acc(p, None, 1200) < .6); s[hit] = t; live &= ~hit
        if not live.any(): break
        X = r.normal(size=(64, 4)); y = X[:, 0] > 0; h, z = forward(p, X); g = (sig(z) - y) / 64; gh = g[..., None] * p[2][:, None] * (1 - h * h)
        p[0] += lr * (X.T @ gh); p[1] += lr * gh.sum(1); p[2] += lr * (np.swapaxes(h, 1, 2) @ g[..., None])[..., 0]; p[3] += lr * g.sum(1)
    return s


def ci(d):
    d = np.asarray(d, float); e = 1.96 * d.std(ddof=1) / len(d) ** .5; return f'{d.mean():+.4f} [{d.mean() - e:+.4f}, {d.mean() + e:+.4f}]', d.mean() - e, d.mean() + e


def note039():
    seeds = range(8300, 8400); print('note 039 D4: 100 networks, each with its own few examples')
    for n in (24, 100):
        D = [np.random.default_rng([s, 1]).normal(size=(n, 4)) for s in seeds]; X = np.stack(D); y = X[..., 0] > 0
        p = train(list(seeds), 16, 2500, lr=.35, data=(X, y), scale=.5); fresh = acc(p); own = ((forward(p, X)[1] > 0) == y).mean(1)
        a = redundancy(p, 4); b = redundancy(p, 4, (1, 2, 3)); w = np.abs(p[0]); share = w[:, 0].sum(1) / w.sum((1, 2))
        if SAB: a = np.random.default_rng(1).permutation(a); b = own - fresh
        r1, r2, r3 = rho(a, fresh), rho(b, own - fresh), rho(share, fresh)
        print(f'  {n} examples: fresh accuracy {fresh.mean():.3f} (own {own.mean():.3f}); task redundancy with fresh accuracy {r1:+.3f}; distractor redundancy with the gap {r2:+.3f}; share of the weights on the task input with fresh accuracy {r3:+.3f}')
        if n == 24: check('039 D4, first half: task redundancy goes with generalization (at least +0.4)', r1 >= .4, 'HELD'); check('039 D4, second half: distractor redundancy goes with memorization (at least +0.4)', r2 >= .4, 'REFUTED')


def notes040_045():
    k = 20; seeds = [8000 + i for i in range(3 * k)]; reg = np.repeat([0, 1, 2], k)
    p = train(seeds, l1=np.where(reg == 0, .004, 0), drop=np.where(reg == 2, .4, 0)); a = acc(p); red = redundancy(p, 5); redf = redundancy(p, 5, flips=.2, seed=552)
    ko, fl = tolerance(p, 'units'), tolerance(p, 'flips')
    if SAB: g = np.random.default_rng(2); ko, fl = g.permutation(ko), g.permutation(fl)
    names = ('sparse', 'plain', 'dropout'); inside = lambda u, v: ' '.join(f'{rho(u[reg == j], v[reg == j]):+.2f}' for j in range(3))
    print(f'\nnotes 040 and 045: 60 networks, 20 each sparse, plain, dropout; accuracy at least {a.min():.3f}')
    print('  redundancy ' + ', '.join(f'{names[j]} {red[reg == j].mean():.2f}' for j in range(3)) + '; tolerance of lost units ' + ', '.join(f'{ko[reg == j].mean():.2f}' for j in range(3)) + '; of flipped signs ' + ', '.join(f'{fl[reg == j].mean():.2f}' for j in range(3)))
    r = rho(red, fl), rho(redf, fl), rho(red, ko)
    print(f'  with sign-flip tolerance: redundancy {r[0]:+.3f}, redundancy measured under 20% flips {r[1]:+.3f}; with lost units: redundancy {r[2]:+.3f}')
    print(f'  inside one way of training (sparse, plain, dropout), sign flips: redundancy {inside(red, fl)}, under flips {inside(redf, fl)}')
    check('040 R5, redundancy under flips reaches +0.7 for sign flips', r[1] >= .7, 'HELD')
    g = np.random.default_rng(3); low = [0, 0]
    for _ in range(3000):
        i = np.concatenate([g.choice(k, 4, replace=False) + j * k for j in range(3)]); low[0] += rho(red[i], fl[i]) < .7; low[1] += rho(red[i], ko[i]) < .7
    print(f'  040 R4: with 4 networks per way of training, as in the note, the correlation falls under +0.7 in {low[0] / 30:.1f}% of draws for sign flips and {low[1] / 30:.1f}% for lost units')
    s = forget(p) if not SAB else 100 + ranks(red).astype(int); z = forward(p, T)[1]; size = np.abs(z).mean(1); c = np.abs(p[2]) * forward(p, T)[0].std(1); eff = c.sum(1) ** 2 / (c ** 2).sum(1)
    q = {'redundancy': red, 'mean size of the output': size, 'effective number of units': eff, 'accuracy': a}
    print(f'  045: steps to forget {s.min()} to {s.max()}; correlation with ' + ', '.join(f'{n} {rho(v, s):+.3f}' for n, v in q.items()))
    print(f'  inside one way of training: redundancy {inside(red, s)}, mean size of the output {inside(size, s)}')
    print(f'  lost units: redundancy {r[2]:+.3f}, effective number of units {rho(eff, ko):+.3f}')
    check('045 U1 again, redundancy reaches +0.7 for steps to forget', rho(red, s) >= .7, 'REFUTED')


def note040_r7():
    tune, judge = list(range(8100, 8110)), list(range(8110, 8150)); lam = (.3, 1, 3, 10); dr = (.2, .4, .6, .75, .85)
    n = len(tune); p = train(tune * 9, frag=np.repeat(lam + (0,) * 5, n), drop=np.repeat((0,) * 4 + dr, n)); t = tolerance(p, 'units').reshape(9, n).mean(1); a = acc(p).reshape(9, n).mean(1)
    print('\nnote 040 R7: tolerance of lost units on the 10 tuning seeds: fragment term ' + ', '.join(f'{l:g}: {v:.3f}' for l, v in zip(lam, t)) + '; dropout ' + ', '.join(f'{l:g}: {v:.3f}' for l, v in zip(dr, t[4:])))
    L, D = lam[int(np.argmax(t[:4]))], dr[int(np.argmax(t[4:]))]; n = len(judge); arms = ((0, 0), (L if not SAB else 0, 0), (0, .4), (0, D)); arm = np.repeat(range(4), n)
    p = train(judge * 4, frag=[arms[i][0] for i in arm], drop=[arms[i][1] for i in arm]); t = tolerance(p, 'units').reshape(4, n); a = acc(p).reshape(4, n)
    print(f'  40 other seeds, tolerance and accuracy: plain {t[0].mean():.3f} {a[0].mean():.4f}, fragment term {L:g} {t[1].mean():.3f} {a[1].mean():.4f}, dropout 0.4 {t[2].mean():.3f} {a[2].mean():.4f}, dropout {D:g} {t[3].mean():.3f} {a[3].mean():.4f}')
    u, v, w = ci(t[1] - t[2]), ci(t[1] - t[3]), ci(a[1] - a[3])
    if SAB: v = ci(t[3] - t[0])
    print(f'  fragment term less dropout 0.4: {u[0]}; less dropout {D:g}: {v[0]}, accuracy {w[0]}')
    check('040 R7 as written, the term beats the note\'s dropout of 0.4', u[1] > 0, 'HELD'); check('040 R7 fairly, the term beats a dropout that was tuned as well', v[1] > 0, 'REFUTED')


def job(name):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): globals()[name]()
    return buf.getvalue(), RES


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        for text, res in ex.map(job, ('note039', 'notes040_045', 'note040_r7')): print(text, end=''); ALL += res
    bad = [n for n, o, r in ALL if o != r]
    print(f'\n{len(ALL) - len(bad)} of {len(ALL)} outcomes as recorded')
    if SAB: sys.exit(1 if len(bad) == len(ALL) else 2)  # 1: every planted fault turned its answer; 2: one was missed
    sys.exit(1 if bad else 0)
