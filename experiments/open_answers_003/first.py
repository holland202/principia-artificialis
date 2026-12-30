#!/usr/bin/env python3
"""OPEN-ANSWERS-003, the first program, kept because its answer was misleading: the damage measure of note 040 (24 draws, last share with
accuracy still at 0.9) hardly agrees with itself among networks trained the same way. Same 300 networks as within.py. NumPy only.
    python experiments/open_answers_003/first.py
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'open_answers_001'))
import nets as N  # noqa: E402


def damage(p, draw, reps=24):
    ok = np.ones(len(p[3]), bool); last = np.zeros(len(p[3]))
    for q in N.GRID:
        a = np.mean([N.acc(p, np.random.default_rng([draw, t]).random(p[0].shape[2]) > q, 1500) for t in range(reps)], 0); ok &= a >= .9; last[ok] = q
    return last


def way(j, each=100):
    p = N.train([8600 + j * each + i for i in range(each)], l1=np.full(each, .004 if j == 0 else 0.0), drop=np.full(each, .4 if j == 2 else 0.0))
    red, one, two = N.redundancy(p, 5), damage(p, 7100), damage(p, 7300); return N.rho(red, one), N.rho(one, two)


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        for name, (r, again) in zip(('sparse', 'plain', 'dropout'), ex.map(way, range(3))): print(f'{name:8} redundancy with lost neurons survived {r:+.3f}; the damage measure with itself, taken again {again:+.3f}')
