#!/usr/bin/env python3
"""OPEN-ANSWERS-003, part 2: note 040 R6 at toy size. Does the redundancy of each layer say which layer to protect?

Networks with four hidden layers of 24 tanh units and four tasks, two of which a single
layer can solve. "plain" networks are trained as they are, "mixed" ones with a random
dropout in every layer, so that the layers differ for more reasons than their place. Redundancy is note 040's: what a random quarter of a
layer's on/off pattern tells about the answer. Exploratory. NumPy only.
    python experiments/open_answers_003/layers.py [--second] [--sabotage]
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'open_answers_001'))
import nets as N  # noqa: E402

SAB = '--sabotage' in sys.argv
L, H, D, EACH, FIRST = 4, 24, 8, 30, 9900 if '--second' in sys.argv else 9400
TASKS = {'one input': lambda X: X[..., 0] > 0, 'two sums': lambda X: X[..., :3].sum(-1) > X[..., 3:6].sum(-1),       # one layer is enough for these two
         'product': lambda X: X[..., 0] * X[..., 1] > 0, 'product of sums': lambda X: X[..., :2].sum(-1) * X[..., 2:4].sum(-1) > 0}  # not for these
FAMILIES = ('plain', 'mixed')
ONE, ALL_ = np.array([.1, .25, .4, .55, .7, .85]), np.array([.1, .2, .3, .4])


def train(task, family, first, steps=2500, bs=128, lr=.004):
    P = EACH; G = np.random.default_rng([first, 5]); f = TASKS[task]
    drop = G.uniform(0, .4, (P, L)) if family == 'mixed' else np.zeros((P, L))
    size = [D] + [H] * L + [1]
    W = [G.normal(0, 1 / np.sqrt(a), (P, a, b)).astype(np.float32) for a, b in zip(size, size[1:])]; B = [np.zeros((P, 1, b), np.float32) for b in size[1:]]
    par = W + B; m = [np.zeros_like(x) for x in par]; s = [np.zeros_like(x) for x in par]
    for t in range(1, steps + 1):
        X = G.normal(size=(P, bs, D)).astype(np.float32); y = f(X); h = [X]; keep = []
        for k in range(L):
            a = np.tanh(h[-1] @ W[k] + B[k]); q = ((G.random((P, bs, H)) >= drop[:, k, None, None]) / (1 - drop[:, k, None, None])).astype(np.float32); keep.append((q, a)); h.append(a * q)
        g = ((N.sig((h[-1] @ W[L] + B[L])[..., 0]) - y) / bs)[..., None].astype(np.float32); gW, gB = [None] * (L + 1), [None] * (L + 1)
        for k in range(L, -1, -1):
            gW[k] = np.swapaxes(h[k], 1, 2) @ g; gB[k] = g.sum(1, keepdims=True)
            if k: q, a = keep[k - 1]; g = (g @ np.swapaxes(W[k], 1, 2)) * q * (1 - a * a)
        for i, d in enumerate(gW + gB):
            m[i] += .1 * (d - m[i]); s[i] += .001 * (d * d - s[i]); par[i] -= lr * (m[i] / (1 - .9 ** t)) / (np.sqrt(s[i] / (1 - .999 ** t)) + 1e-8)
    return W, B


def run(net, X, mask=None, start=0):
    """output of one network from layer `start` on; mask: for each layer None or draws x 1 x units"""
    W, B = net; h = X
    for k in range(start, L):
        h = np.tanh(h @ W[k] + B[k]) if k >= start else h
        if mask is not None and mask[k] is not None: h = h * mask[k]
    return (h @ W[L] + B[L])[..., 0]


def measure(job):
    """for every network: accuracy, redundancy of each layer, accuracy with damage in one layer, accuracy with one layer protected"""
    task, family, first = job; W, B = train(task, family, first); f = TASKS[task]; out = []
    T = np.random.default_rng(31).normal(size=(4000, D)).astype(np.float32); y = f(T); X, yx = T[:400], y[:400]; bit = y.astype(int)
    for i in range(EACH):
        r = np.random.default_rng([first, i, 9]); net = [w[i] for w in W], [b[i] for b in B]; h, H_ = T, []
        for k in range(L): h = np.tanh(h @ net[0][k] + net[1][k]); H_.append(h)
        acc = (((h @ net[0][L] + net[1][L])[:, 0] > 0) == y).mean()
        red = [np.mean([N.info(bit, H_[k] > 0, c) - N.info(r.permutation(bit), H_[k] > 0, c) for c in (r.choice(H, 6, replace=False) for _ in range(60))]) for k in range(L)]
        cut = lambda q, n: (r.random((n, 1, H)) > q).astype(np.float32)
        hurt = np.array([[np.mean([((run(net, H_[k][:400] * cut(q, 40), None, k + 1) > 0) == yx).mean() for q in ONE]) for k in range(L)] for _ in range(2)])
        shield = np.zeros((2, L + 1))
        for half in range(2):
            for q in ALL_:
                M = [cut(q, 40) for _ in range(L)]
                for p in range(L + 1): shield[half, p] += ((run(net, X, [None if k == p else M[k] for k in range(L)]) > 0) == yx).mean() / len(ALL_)
        out.append((acc, red, hurt, shield))
    return tuple(np.array([o[j] for o in out]) for j in range(4))


if __name__ == '__main__':
    jobs = [(t, fam, FIRST + 10 * (4 * j + i)) for j, fam in enumerate(FAMILIES) for i, t in enumerate(TASKS)]
    with ProcessPoolExecutor(4) as ex: got = dict(zip([(t, fam) for t, fam, _ in jobs], ex.map(measure, jobs)))
    g = np.random.default_rng(12); S = {}
    print(f'{EACH} networks for each line, {L} layers of {H} units\n')
    print('                          accuracy   redundancy of layers 1 to 4    accuracy with damage in that layer only')
    for key, (acc, red, hurt, shield) in got.items():
        if SAB: got[key] = acc, hurt[:, 0] * (1 if 'product' in key[0] else -1), hurt, shield      # the wrong way round, or the damage test itself
        print(f'{key[1]:6} {key[0]:15}   {acc.mean():.3f}     ' + ' '.join(f'{v:.3f}' for v in red.mean(0)) + '        ' + ' '.join(f'{v:.3f}' for v in hurt.mean((0, 1))))
    others = lambda a: (a.sum(0) - a)                                              # sum over the other networks of the same line
    print('\nshare of networks in which the layer is found that takes damage worst (chance 0.250), and the order of all four layers (rank correlation inside a network)')
    for key, (acc, red, hurt, shield) in got.items():
        one, two = hurt[:, 0], hurt[:, 1]; worst = two.argmin(1); rho = lambda a: np.mean([N.rho(a[i], two[i]) for i in range(EACH)])
        gain = shield[:, 1, :L] - shield[:, 1, L:]; first = shield[:, 0, :L] - shield[:, 0, L:]; get = lambda c: gain[np.arange(EACH), c].mean(); lowest = red.argmin(1)
        S[key] = dict(red=(lowest == worst).mean(), place=(others(one).argmin(1) == worst).mean(), test=(one.argmin(1) == worst).mean(), first=(lowest == 0).mean(),
                      random=gain.mean(), g_red=get(lowest), g_place=get(others(first).argmax(1)), g_test=get(one.argmin(1)), g_best=get(first.argmax(1)))
        v = S[key]; print(f'{key[1]:6} {key[0]:15}   lowest redundancy {v["red"]:.3f}, place alone {v["place"]:.3f}, damage test {v["test"]:.3f}   order: redundancy {rho(red):+.3f}, place {rho(others(one)):+.3f}, damage test {rho(one):+.3f}')
    print('\naccuracy gained by protecting one layer while all others are hit')
    for key, v in S.items(): print(f'{key[1]:6} {key[0]:15}   random layer {v["random"]:+.4f}, lowest redundancy {v["g_red"]:+.4f}, place alone {v["g_place"]:+.4f}, damage test {v["g_test"]:+.4f}, best {v["g_best"]:+.4f}')
    for title, keys in (('one layer is enough', [k for k in S if 'product' not in k[0]]), ('products', [k for k in S if 'product' in k[0]])):
        M = {k: np.mean([S[key][k] for key in keys]) for k in S[keys[0]]}; S[title] = M
        print(f'\n{title}: worst layer found by redundancy {M["red"]:.3f}, by place {M["place"]:.3f}, by a damage test {M["test"]:.3f}; redundancy picks the first layer in {M["first"]:.3f}')
        print(f'  gain from protecting: random {M["random"]:+.4f}, by redundancy {M["g_red"]:+.4f}, by place {M["g_place"]:+.4f}, by a damage test {M["g_test"]:+.4f}, best {M["g_best"]:+.4f}')
    a, b = S['one layer is enough'], S['products']; print()
    N.check('R6 where one layer is enough: the lowest redundancy marks the worst layer (at least 0.9)', a['red'] >= .9, 'HELD')
    N.check('R6 for products: it marks the worst layer as often as a damage test does (within 0.05)', b['red'] >= b['test'] - .05, 'REFUTED')
    N.check('R6 for products: protecting that layer gains at least 80% of the best choice', b['g_red'] >= .8 * b['g_best'], 'REFUTED')
    bad = [n for n, o, r in N.RES if o != r]
    print(f'\n{len(N.RES) - len(bad)} of {len(N.RES)} outcomes as recorded')
    if SAB: sys.exit(1 if len(bad) == len(N.RES) else 2)
    sys.exit(1 if bad else 0)
