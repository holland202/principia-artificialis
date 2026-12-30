#!/usr/bin/env python3
"""OPEN-ANSWERS-002, part 1: note 038 on compression distance (its experiment) and note 047 (Q4, Q5).

The compression distances use stored answers of FER-002 (one small model, 656 finished answers). Note 047 is computed
exactly, no random draws. Standard library and NumPy.
    python experiments/open_answers_002/exact.py [--sabotage]
"""
import bz2
import itertools
import json
import lzma
import math
import os
import re
import sys
import zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); SAB = '--sabotage' in sys.argv; RES = []


def check(name, ok, recorded):
    out = 'HELD' if ok else 'REFUTED'
    RES.append((name, out, recorded)); print(f'  => {name}: {out}')


# ---------------------------------------------------------------- note 038: compression distance and difficulty
def load(name, steps):
    folder = os.path.join(ROOT, 'results', 'fer_002'); read = lambda f: [json.loads(x) for x in open(os.path.join(folder, f), encoding='utf-8')]; m = {x['line']: x for x in read(f'measured_{name}.jsonl')}; s = steps[name]; num = lambda t: [float(x.replace(',', '').rstrip('.')) for x in re.findall(r'-?\d[\d,]*\.?\d*', t)] or [math.nan]
    A = [a for a in read(f'answers_{name}.jsonl') if a['finished']]; M = [m[a['line']] for a in A]; d = {'text': [a['text'].encode() for a in A], 'steps': np.array([s['steps'][a['line'] - s['first line']] for a in A]), 'wrong': np.array([num(a['text'])[-1] != float(a['key'].replace(',', '')) for a in A])}
    d['plain'] = {'length': np.array([len(t) for t in d['text']]), 'count of numbers': np.array([len(re.findall(rb'\d+', t)) for t in d['text']]), 'unsureness of the model': np.array([x['unsure'] for x in M])}
    d['geometry'] = {'movement': np.array([x['movement'] for x in M])} | {k: np.array([x['parts'][i] for x in M]) for i, k in enumerate(('curvature', 'entropy production', 'persistence', 'gaps'))}; return d


SMALL = [{'id': lzma.FILTER_LZMA2, 'dict_size': 1 << 16}]; HOW = {'zlib': lambda t: len(zlib.compress(t, 9)), 'bz2': lambda t: len(bz2.compress(t, 9)), 'lzma': lambda t: len(lzma.compress(t, lzma.FORMAT_RAW, filters=SMALL))}
def distances(A, B, how='zlib'):
    size = HOW[how]; ca, cb = [size(t) for t in A], [size(t) for t in B]; return np.array([[(size(b + a) - min(x, y)) / max(x, y) for b, y in zip(B, cb)] for a, x in zip(A, ca)])


def auc(x, y): u, inv, k = np.unique(x, return_inverse=True, return_counts=True); r = (np.cumsum(k) - (k - 1) / 2)[inv]; return (r[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum())
def lean(D, y, own): W = ~np.eye(len(D), dtype=bool) if own else np.ones(D.shape, bool); m = lambda q: (D * (q * W)).sum(1) / (q * W).sum(1); return m(~y) - m(y)  # nearer to the answers marked y than to the others


def note038():
    steps = json.load(open(os.path.join(HERE, 'steps.json'))); one, two = load('test', steps), load('train', steps); r = np.random.default_rng(9000); D = distances(one['text'], one['text']); D = (D + D.T) / 2; E = distances(two['text'], one['text'])
    if SAB: D, E = r.random(D.shape), r.random(E.shape)
    print(f"note 038 (compression distance): {len(D)} finished answers of one small model, and {len(E)} to other problems")
    k, kk = ((s['steps'] <= 2) | (s['steps'] >= 5) for s in (one, two)); hard, hard2 = one['steps'][k] >= 5, two['steps'][kk] >= 5; X = D[np.ix_(k, k)]; size = one['plain']['length'][k]; n = len(X); off = ~np.eye(n, dtype=bool)
    print(f'  easy (at most 2 calculations) {(~hard).sum()}, hard (5 or more) {hard.sum()}; among the other problems {(~hard2).sum()} and {hard2.sum()}')
    def gap(h): like = h[:, None] == h[None]; return X[~like].mean() - X[like & off].mean()
    def shuffle(b): h = hard.copy(); [h.__setitem__(i, h[r.permutation(i)]) for i in b]; return gap(h)
    own = gap(hard); order = np.argsort(size, kind='stable'); free, held = (np.array([shuffle(b) for _ in range(2000)]) for b in ([order], np.array_split(order, n // 10))); p1, p2 = ((1 + (v >= own).sum()) / 2001 for v in (free, held))
    print(f'  distance across less distance within {own:+.4f}; labels shuffled: p = {p1:.4f}; shuffled only among answers of like length (mean {held.mean():+.4f}): p = {p2:.4f}')
    check('038 experiment as written, like difficulty is closer (p < 0.01)', p1 < .01, 'HELD'); check('038 with length held fixed, still closer (p < 0.05)', p2 < .05, 'HELD')
    either = lambda x, y: max(auc(x, y), 1 - auc(x, y)); res = {}
    for name, a, b, y, z in (('hard against easy', k, kk, hard, hard2), ('wrong against right', slice(None), slice(None), one['wrong'], two['wrong'])):
        V, Q = D[a][:, a], E[b][:, a]
        if SAB and name[0] == 'w': V, Q = V + (y[:, None] != y[None]), Q + (z[:, None] != y[None])  # the answer leaks into the distances
        u = auc(lean(V, y, True), y), auc(lean(Q, y, False), z); none = np.mean([auc(lean(V, q, True), q) for q in (r.permutation(y) for _ in range(200))]); best = [max(either(v[c], w) for v in s['geometry'].values()) for s, c, w in ((one, a, y), (two, b, z))]
        print(f'  {name}, chance that the pair is put in order: compression distance {u[0]:.3f} (labels shuffled {none:.3f}), on the other problems {u[1]:.3f}'); print('    ' + '; '.join(f'{m} {either(v[a], y):.3f} and {either(two["plain"][m][b], z):.3f}' for m, v in one['plain'].items()) + f'; best of five geometric measures {best[0]:.3f} and {best[1]:.3f}'); res[name[:4]] = u, best
    pick = lambda s, q: [t for t, w in zip(s['text'], q) if w]
    if not SAB: print('  other compressors, hard against easy on the other problems: ' + ', '.join(f'{c} {auc(lean(distances(pick(two, kk), pick(one, k), c), hard, False), hard2):.3f}' for c in HOW))
    u, best = res['hard']; check('038 on problems it has not seen, hard against easy at least 0.75', u[1] >= .75, 'HELD'); check('038, for difficulty the text does as well as the geometry (both sets)', all(x >= y for x, y in zip(u, best)), 'HELD')
    u, best = res['wron']; check('038, for wrong against right the text does as well as the geometry (both sets)', all(x >= y for x, y in zip(u, best)), 'REFUTED')


# ---------------------------------------------------------------- note 047 Q4
pmf = lambda n, k, q: math.comb(n, k) * q ** k * (1 - q) ** (n - k)
def ent(p): return -sum(x * math.log2(x) for x in p if x > 0)


def copies(m, e):
    """bits about the hidden bit in m copies that are each wrong with chance e"""
    return ent([(pmf(m, k, e) + pmf(m, k, 1 - e)) / 2 for k in range(m + 1)]) - sum(ent([pmf(m, k, e)]) for k in range(m + 1)) if m else 0.0


def note047_q4():
    print('\nnote 047 Q4: each of n carriers is lost with chance r, and each is seen by a stranger with chance r. Risk = bits lost + bits leaked'); mid = []
    for n in (5, 9):
        for r in (.1, .3, .5, .7):
            v = [sum(pmf(n, m, 1 - r) for m in range(k)) + sum(pmf(n, m, r) for m in range(k, n + 1)) for k in range(1, n + 1)]; k = int(np.argmin(v)) + 1; mid.append((r, v[0], min(v), v[-1], max(v), k, n))
            if n == 5: print(f'  any k of 5 tell all, r = {r}: ' + ' '.join(f'{x:.3f}' for x in v) + f' for k = 1 to 5')
    low = [m for m in mid if m[0] < .5]; print('  loss alone is worst at k = n, leak alone at k = 1. At r = 0.5 every k has the same risk')
    E = [0, .05, .1, .2, .3, .4, .45, .5]; mean = lambda e, q, n=5: sum(pmf(n, m, q) * copies(m, e) for m in range(n + 1)); noisy = {r: [1 - mean(e, 1 - r) + mean(e, r) for e in E] for r in (.1, .3)}
    for r, v in noisy.items(): print(f'  5 noisy copies, r = {r}: ' + ' '.join(f'{x:.3f}' for x in v) + ' for error chance ' + ' '.join(map(str, E)))
    if SAB: low = [(r, b, a, b2, a2, k, n) for r, a, b, a2, b2, k, n in low]
    check('047 Q4, risk is highest at middling fragment information', not (all(m[2] < min(m[1], m[3]) - 1e-9 and 1 < m[5] < m[6] for m in low) and all(0 < int(np.argmin(v)) < len(v) - 1 for v in noisy.values())), 'REFUTED')


# ---------------------------------------------------------------- note 047 Q5
def logical():
    """how the 1024 Pauli errors on five qubits end after correction: list of (weight, logical class)"""
    S = [tuple('XZZXI'[(i - s) % 5] for i in range(5)) for s in range(4)]; anti = lambda a, b: sum(x != 'I' and y != 'I' and x != y for x, y in zip(a, b)) % 2; mul = lambda a, b: tuple('I' if x == y else y if x == 'I' else x if y == 'I' else ({'X', 'Y', 'Z'} - {x, y}).pop() for x, y in zip(a, b))
    P = sorted(itertools.product('IXYZ', repeat=5), key=lambda e: 5 - e.count('I')); fix = {}
    for e in P: fix.setdefault(tuple(anti(e, s) for s in S), e)
    LX, LZ = ('X',) * 5, ('Z',) * 5; out = np.zeros((6, 4))
    for e in P: f = mul(e, fix[tuple(anti(e, s) for s in S)]); out[5 - e.count('I'), anti(f, LZ) + 2 * anti(f, LX)] += 1
    assert len(fix) == 16 and out[1, 0] == 15 and all(len(set(v[1:])) == 1 for v in out); return out


def note047_q5():
    W = logical(); w = np.arange(6); fail = lambda p: 1 - ((p / 3) ** w * (1 - p) ** (5 - w) @ W)[0]; twice = lambda p: 1 - ((1 - p) ** 2 + p * p / 3)
    def even(f):
        lo, hi = 1e-4, .5
        for _ in range(60): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < m else (lo, m)
        return lo
    a, b = even(fail), even(lambda p: fail(twice(p)) if not SAB else fail(p)); print('\nnote 047 Q5: the five-qubit code as a memory cell; each round every qubit takes a random error with chance p, then one correction')
    print(f'  chance of a wrong cell after one round, bare against coded: ' + ', '.join(f'p = {p}: {p:.4f} {fail(p):.4f}' for p in (.01, .05, .1, .2)))
    keep = lambda q, t: .25 + .75 * (1 - 4 * q / 3) ** t; print('  kept after 100 rounds, bare against coded: ' + ', '.join(f'p = {p}: {keep(p, 100):.3f} {keep(fail(p), 100):.3f}' for p in (.001, .01, .05)))
    print(f'  the code helps below p = {a:.4f}. If the correction itself adds the same noise once more, below p = {b:.4f}')
    check('047 Q5, the coded cell keeps a state better under weak noise', .05 < a < .2 and fail(.01) < .01 / 5 and not SAB, 'HELD'); check('047 Q5, a correction as noisy as the waiting takes more than half of the break-even point away', b < a / 2, 'HELD')


if __name__ == '__main__':
    note038(); note047_q4(); note047_q5(); bad = [n for n, o, r in RES if o != r]
    print(f'\n{len(RES) - len(bad)} of {len(RES)} outcomes as recorded')
    if SAB: sys.exit(1 if len(bad) == len(RES) else 2)  # 1: every planted fault turned its answer; 2: one was missed
    sys.exit(1 if bad else 0)
