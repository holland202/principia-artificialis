#!/usr/bin/env python3
"""OPEN-ANSWERS-002, part 2: small networks. Notes 039 (D5, weight decay against dropout) and 045 (U4, forgetting one example; U6, what forgetting breaks).

Task, sizes and thresholds follow the notes; the seeds (8400 and up) are new. The measuring code is that of OPEN-ANSWERS-001. NumPy only.
    python experiments/open_answers_002/nets.py [--sabotage]
"""
import contextlib
import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'open_answers_001'))
import nets as one  # noqa: E402
import numpy as np  # noqa: E402

SAB = '--sabotage' in sys.argv; RES, ALL = [], []; rho, sig = one.rho, one.sig; K = 20; REG = np.repeat([0, 1, 2], K); NAMES = ('sparse', 'plain', 'dropout')
WAYS = dict(l1=np.where(REG == 0, .004, 0), drop=np.where(REG == 2, .4, 0))


def check(name, ok, recorded):
    out = 'HELD' if ok else 'REFUTED'
    RES.append((name, out, recorded)); print(f'  => {name}: {out}')


def fit(seeds, H=20, steps=2600, bs=64, lr=.3, drop=0, l1=0, l2=0, outs=1, data=None):
    """P networks side by side, `outs` answers each: is input 0 above zero, is input 1 above zero"""
    P = len(seeds); R = [np.random.default_rng(s) for s in seeds]; drop, l1, l2 = (np.broadcast_to(np.asarray(v, float), (P,)) for v in (drop, l1, l2)); G = np.random.default_rng([seeds[0], P, 78])
    W, b, V, c = np.stack([r.normal(0, .4, (4, H)) for r in R]), np.zeros((P, H)), np.stack([r.normal(0, .4, (H, outs)) for r in R]), np.zeros((P, outs))
    for _ in range(steps):
        if data is None: X = G.normal(size=(P, bs, 4)); Y = (X[..., :outs] > 0) * 1.0
        else: X, Y = data
        h = np.tanh(X @ W + b[:, None]); keep = (G.random((P, H)) >= drop[:, None]) / (1 - drop[:, None]); g = (sig(h * keep[:, None] @ V + c[:, None]) - Y) / X.shape[1]
        gh = g @ np.swapaxes(V * keep[..., None], 1, 2) * (1 - h * h); gv = np.swapaxes(h * keep[:, None], 1, 2) @ g
        W -= lr * (np.swapaxes(X, 1, 2) @ gh + l1[:, None, None] * np.sign(W) + l2[:, None, None] * W); b -= lr * gh.sum(1); V -= lr * (gv + l1[:, None, None] * np.sign(V) + l2[:, None, None] * V); c -= lr * g.sum(1)
    return [W, b, V, c]


def out(p, X): h = np.tanh(X @ p[0] + p[1][:, None]); return h, h @ p[2] + p[3][:, None]
def right(p, X=one.T): return ((out(p, X)[1] > 0) == (X[:, :p[2].shape[2]] > 0)).mean(1)
def red(p, k=5, bit=0): return one.redundancy([p[0], p[1], p[2][..., 0], p[3][:, 0]], k, (bit,))


def note039_d5():
    n = 40; seeds = list(range(8400, 8400 + n)); lam = (.001, .003, .01); arm = np.repeat(range(5), n); p = fit(seeds * 5, drop=np.where(arm == 1, .4, 0), l2=np.array((0, 0) + lam)[arm])
    a = right(p)[:, 0].reshape(5, n); print('note 039 D5: 40 seeds per arm; accuracy ' + ', '.join(f'{m} {a[i].mean():.4f}' for i, m in enumerate(['plain', 'dropout 0.4'] + [f'weight decay {l:g}' for l in lam])))
    for k in (5, 2):
        r = red(p, k).reshape(5, n) if not SAB else np.tile(red([w[:n] for w in p], k), (5, 1)); d = [one.ci(r[i] - r[0]) for i in range(1, 5)]; print(f'  redundancy in fragments of {k} units, same order: ' + ' '.join(f'{x.mean():.4f}' for x in r)); print('    less plain: dropout ' + d[0][0] + '; weight decay ' + ', '.join(x[0] for x in d[1:]))
        if k == 5: d5, r5 = d, r
    d, r = d5, r5
    check('039 D5, dropout raises the redundancy', d[0][1] > 0, 'HELD'); check('039 D5, weight decay raises it by less than half as much, at every strength', all(x[2] <= (r[1] - r[0]).mean() / 2 for x in d[1:]), 'REFUTED')


def note045_u4():
    seeds = [8500 + i for i in range(3 * K)]; n = 60; R = [np.random.default_rng([s, 5]) for s in seeds]; X = np.stack([r.normal(size=(n, 4)) for r in R]); y = (X[..., :1] > 0) * 1.0; y[:, :4] = 1 - y[:, :4]
    p = fit(seeds, steps=6000, data=(X, y), **WAYS); got = ((out(p, X)[1] > 0) == y)[:, :4, 0]; task = red(p); P = len(seeds); at = [np.flatnonzero(g)[0] if g.any() else -1 for g in got]; ok = np.array(at) >= 0
    print('\nnote 045 U4: 60 networks with 60 examples each, 4 of them wrongly labelled; one wrong label is learned, then forgotten by gradient ascent'); print('  wrong labels learned: ' + ', '.join(f'{NAMES[j]} {got[REG == j].mean():.2f}' for j in range(3)) + f'; {ok.sum()} networks learned at least one')
    q = [w[ok].copy() for w in p]; i = np.array(at)[ok]; x = X[ok, i][:, None]; t = y[ok, i][:, None]; margin = np.abs(out(q, x)[1][:, 0, 0]); before = right(q)[:, 0]; s = np.full(len(i), 3000); live = np.ones(len(i), bool)
    for step in range(3000):
        h, z = out(q, x); hit = live & ((z[:, 0, 0] > 0) != (t[:, 0, 0] > 0)); s[hit] = step; live &= ~hit
        if not live.any(): break
        g = (sig(z) - t) * live[:, None, None]; gh = g @ np.swapaxes(q[2], 1, 2) * (1 - h * h)
        for w, d in zip(q, (np.swapaxes(x, 1, 2) @ gh, gh.sum(1), np.swapaxes(h, 1, 2) @ g, g.sum(1))): w += .05 * d
    task, reg = task[ok], REG[ok]; r1, r2 = rho(task, s), rho(margin, s)
    if SAB: r1, r2 = r2, r1
    print(f'  steps to forget it {s.min()} to {s.max()}; correlation with the redundancy of the task {r1:+.3f}, with how sure the network was of that example {r2:+.3f}; accuracy on fresh cases {before.mean():.3f} before, {right(q)[:, 0].mean():.3f} after')
    print('  the redundancy of the task inside one way of training: ' + ' '.join(f'{NAMES[j]} {rho(task[reg == j], s[reg == j]):+.2f} (of {(reg == j).sum()})' for j in range(3)))
    check('045 U4, redundancy of the task tells how hard one example is to forget (at least +0.4)', r1 >= .4, 'REFUTED')


def note045_u6():
    k = 40; reg = np.repeat([0, 1, 2], k); seeds = [8600 + i for i in range(3 * k)]; p = fit(seeds, outs=2, l1=np.where(reg == 0, .004, 0), drop=np.where(reg == 2, .4, 0)); within = lambda u, v: ' '.join(f'{rho(u[reg == j], v[reg == j]):+.2f}' for j in range(3)); a0 = right(p); r = red(p); q = [w.copy() for w in p]; P = len(seeds); live = np.ones(P, bool); s = np.full(P, 1500); G = np.random.default_rng(79); Z = one.T[:1200]
    for step in range(1500):
        hit = live & (right(q, Z)[:, 0] < .6); s[hit] = step; live &= ~hit
        if not live.any(): break
        X = G.normal(size=(64, 4)); h, z = out(q, X); g = (sig(z) - (X[:, :2] > 0)) / 64; g[..., 1] = 0; g = g * live[:, None, None]; gh = g @ np.swapaxes(q[2], 1, 2) * (1 - h * h)
        for w, d in zip(q, (X.T @ gh, gh.sum(1), np.swapaxes(h, 1, 2) @ g, g.sum(1))): w += .05 * d
    lost = a0[:, 1] - right(q)[:, 1]
    if SAB: lost = r + np.random.default_rng(3).normal(0, .001, P)
    shared = np.minimum(np.abs(p[0][:, 0]), np.abs(p[0][:, 1])).sum(1) / np.maximum(np.abs(p[0][:, 0]), np.abs(p[0][:, 1])).sum(1); c = rho(r, lost)
    print(f'\nnote 045 U6: 120 networks that answer two questions; the first is forgotten (accuracy under 0.6), the second should stay. Accuracy at the start at least {a0.min():.3f}')
    print('  accuracy lost on the second: ' + ', '.join(f'{NAMES[j]} {lost[reg == j].mean():.3f} (redundancy {r[reg == j].mean():.2f}, steps {s[reg == j].mean():.0f})' for j in range(3)))
    print(f'  correlation of that loss with the redundancy of the forgotten answer {c:+.3f}, inside one way of training {within(r, lost)}; with the steps taken {rho(s, lost):+.3f}; with how far both answers share units {rho(shared, lost):+.3f}')
    check('045 U6, forgetting the more redundant knowledge breaks more of the rest (at least +0.4)', c >= .4, 'REFUTED')


def job(name):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): globals()[name]()
    return buf.getvalue(), RES


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        for text, res in ex.map(job, ('note039_d5', 'note045_u4', 'note045_u6')): print(text, end=''); ALL += res
    bad = [n for n, o, r in ALL if o != r]; print(f'\n{len(ALL) - len(bad)} of {len(ALL)} outcomes as recorded')
    if SAB: sys.exit(1 if len(bad) == len(ALL) else 2)  # 1: every planted fault turned its answer; 2: one was missed
    sys.exit(1 if bad else 0)
