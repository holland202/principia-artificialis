#!/usr/bin/env python3
"""OPEN-ANSWERS-003: does the redundancy of note 040 still predict damage among networks that were trained the same way?

300 new networks, 100 for each way of training of note 040 (sparse, plain, dropout). Task, sizes and measures are the note's own, the code
is that of OPEN-ANSWERS-001. Each measure is taken twice with independent draws, because two measures that do not even agree with themselves
cannot show how they hang together. --second repeats everything with 300 other networks. Exploratory. NumPy only.
    python experiments/open_answers_003/within.py [--second] [--sabotage]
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
WAYS, EACH, FIRST = ('sparse', 'plain', 'dropout'), 100, 9000 if '--second' in sys.argv else 8600


def survive(p, i, kind, draws, seed, y=N.TY[:1500]):
    """mean accuracy of network i for each damage share, over many independent draws"""
    r = np.random.default_rng([seed, i]); X = N.T[:1500].astype(np.float32); W, b, v, c = (a[i].astype(np.float32) for a in p); out = []
    if kind == 'units':
        parts = np.tanh(X @ W + b) * v
        for q in N.GRID: out.append((((parts @ (r.random((20, draws)) > q).astype(np.float32) + c) > 0) == y[:, None]).mean())
    else:
        X, y = X[:500], y[:500]
        for q in SHARES: F = np.where(r.random((draws, 4, 20)) < q, -1, 1).astype(np.float32) * W; out.append((((np.tanh(X @ F + b) @ v + c) > 0) == y).mean())
    return np.array(out)


SHARES = np.linspace(.05, .4, 8)                       # more flips than that turn the answer round


def way(j):
    seeds = [FIRST + j * EACH + i for i in range(EACH)]
    p = N.train(seeds, l1=np.full(EACH, .004 if j == 0 else 0.0), drop=np.full(EACH, .4 if j == 2 else 0.0)); each = range(EACH)
    last = lambda a: N.GRID[max(0, int(np.argmin(np.append(a >= .9, False))) - 1)]          # the note's reading: last share still at 0.9
    out = {'accuracy': N.acc(p)}
    for tail, s in (('', 1), (' again', 2)):
        few = np.array([survive(p, i, 'units', 24, 7000 + s) for i in each]); many = np.array([survive(p, i, 'units', 400, 7200 + s) for i in each])
        out['coarse' + tail] = np.array([last(a) for a in few]); out['units' + tail] = many.mean(1)
        out['flips' + tail] = np.array([survive(p, i, 'flips', 60, 7400 + s) for i in each]).mean(1)
        out['red40' + tail] = N.redundancy(p, 5, seed=550 + s); out['red' + tail] = N.redundancy(p, 5, reps=300, seed=770 + s)
        out['test40' + tail] = np.array([(((np.tanh(N.T[1500:] @ p[0][i] + p[1][i]) * p[2][i] @ (np.random.default_rng([7600 + s, i, 0]).random((40, 20)).argsort(1) < 5).T + p[3][i]) > 0) == N.TY[1500:, None]).mean() for i in each])
    return out


def interval(a, b, g):
    r = []
    for _ in range(1000): i = g.integers(0, len(a), len(a)); r.append(N.rho(a[i], b[i]))
    return np.percentile(r, [2.5, 97.5])


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex: D = list(ex.map(way, range(3)))
    d = {k: np.concatenate([x[k] for x in D]) for k in D[0]}; w = np.repeat(np.arange(3), EACH); g = np.random.default_rng(41)
    if SAB:                                            # every network gets the damage of another one; the plain test and the label know the answer
        for k in ('coarse', 'units', 'flips'): d[k] = g.permutation(d[k])
        d['test40'] = d['units']
    label = d['units'] if SAB else np.array([d['units'][w == j].mean() for j in range(3)])[w]
    print(f'{len(w)} networks, {EACH} for each way of training, accuracy at least {d["accuracy"].min():.3f}')
    print('redundancy, mean and range: ' + ', '.join(f'{n} {d["red"][w == j].mean():.3f} ({d["red"][w == j].min():.3f} to {d["red"][w == j].max():.3f})' for j, n in enumerate(WAYS)))
    rows = (('red40', 'coarse', "lost neurons as in the note: 40 fragments, 24 draws, last share still at 0.9"), ('red', 'units', 'lost neurons, finely: 300 fragments, 400 draws, mean accuracy over all shares'),
            ('red40', 'units', 'the same damage, redundancy from 40 fragments'), ('test40', 'units', 'the same damage, plain test: 40 draws with a quarter of the neurons left'),
            ('red', 'flips', 'flipped weights, finely: 300 fragments, 60 draws, shares up to 0.4'))
    rho = {}
    print('\nrank correlation, 95% interval, and in brackets how well the two measures agree with themselves when taken again')
    for a, b, title in rows:
        print(f'  {title}\n    all networks {N.rho(d[a], d[b]):+.3f}')
        for j, n in enumerate(WAYS):
            m = w == j; lo, hi = interval(d[a][m], d[b][m], g); rho[a, b, j] = N.rho(d[a][m], d[b][m])
            print(f'    {n:8} {rho[a, b, j]:+.3f} [{lo:+.3f}, {hi:+.3f}]   ({N.rho(d[a][m], d[a + " again"][m]):+.3f} and {N.rho(d[b][m], d[b + " again"][m]):+.3f})')
    lab, red = N.rho(label, d['units']), N.rho(d['red'], d['units'])
    print(f'\nlost neurons, finely, over all networks: knowing only the way of training {lab:+.3f}, redundancy {red:+.3f}\n')
    N.check('G1 as in the note, inside the sparse way redundancy predicts lost neurons (at least +0.3)', rho['red40', 'coarse', 0] >= .3, 'HELD')
    N.check('G5 finely, it does so inside every way (at least +0.5)', min(rho['red', 'units', j] for j in range(3)) >= .5, 'HELD')
    N.check('G6 finely, it beats knowing only the way of training', red > lab + .01, 'HELD')
    N.check('G7 a plain test of the same size does better inside every way', all(rho['test40', 'units', j] > rho['red40', 'units', j] for j in range(3)), 'REFUTED')
    N.check('G8 for flipped weights it stays under +0.4 inside every way', max(rho['red', 'flips', j] for j in range(3)) < .4, 'REFUTED')
    bad = [n for n, o, r in N.RES if o != r]
    print(f'\n{len(N.RES) - len(bad)} of {len(N.RES)} outcomes as recorded')
    if SAB: sys.exit(1 if len(bad) == len(N.RES) else 2)
    sys.exit(1 if bad else 0)
