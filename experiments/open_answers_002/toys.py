#!/usr/bin/env python3
"""OPEN-ANSWERS-002, part 4: the first experiments of note 035 (the entropic spring), note 031 (Gaussian lenses) and note 032 (curvature on a known surface).

NumPy only.    python experiments/open_answers_002/toys.py [--sabotage]
"""
import sys
import numpy as np

SAB = '--sabotage' in sys.argv; RES = []


def check(name, ok, recorded):
    out = 'HELD' if ok else 'REFUTED'
    RES.append((name, out, recorded)); print(f'  => {name}: {out}')


def entropy(a): return -(a * np.log(np.where(a > 0, a, 1))).sum(-1)
def turns(v): d = np.sign(np.diff(v)[np.abs(np.diff(v)) > 1e-12]); return int((d[1:] != d[:-1]).sum())


def note035():
    print('note 035, experiment 1: attention a ~ exp(alpha s) over 16 places, from even (alpha 0) to one place'); alpha = np.r_[0, np.geomspace(.01, 100, 400)]; count = {}; worst = 0.0; ends = {}; low = {}; high = {}
    for prior in ('even', 'random'):
        for T in (.5, 1, 2):
            count[prior, T] = low[prior, T] = high[prior, T] = 0
            for seed in range(200):
                r = np.random.default_rng([8700, seed]); s = r.normal(size=16); a = np.exp(alpha[:, None] * (s - s.max())); a /= a.sum(1, keepdims=True); p = np.full(16, 1 / 16) if prior == 'even' else r.dirichlet(np.ones(16))
                S = entropy(a); F = (a * np.log(np.where(a > 0, a / p, 1))).sum(1) + T * S + (S * (S.max() - S) if SAB else 0); count[prior, T] += turns(F) > 0
                low[prior, T] += F.min() < min(F[0], F[-1]) - 1e-9; high[prior, T] += F.max() > max(F[0], F[-1]) + 1e-9
                if prior == 'even' and not SAB: worst = max(worst, np.abs(F - (np.log(16) + (T - 1) * S)).max()); ends[T] = F[0], F[-1]
    if not SAB: print(f'  with an even prior F = log 16 + (T - 1) S, to {"1e-12" if worst < 1e-12 else worst}. F from even to sharp: ' + ', '.join(f'T = {T}: {a:.3f} to {b:.3f}' for T, (a, b) in ends.items()))
    print('  cases of 200 in which F turns anywhere on the way: even prior ' + ', '.join(f'T = {T}: {count["even", T]}' for T in (.5, 1, 2)) + '; random prior ' + ', '.join(f'T = {T}: {count["random", T]}' for T in (.5, 1, 2)))
    print('  random prior, lowest F strictly between even and sharp: ' + ', '.join(f'T = {T}: {low["random", T]}' for T in (.5, 1, 2)) + '; highest F strictly between: ' + ', '.join(f'T = {T}: {high["random", T]}' for T in (.5, 1, 2)))
    check('035 experiment 1, with an even prior F has a band of its own between even and sharp', any(count['even', T] for T in (.5, 1, 2)), 'REFUTED')


# one Gaussian axis with Fisher-Rao distance: the half plane (mean / sqrt 2, deviation), all distances times sqrt 2
def dist(p, q): return 2 ** .5 * np.arccosh(1 + ((p[0] - q[0]) ** 2 / 2 + (p[1] - q[1]) ** 2) / (2 * p[1] * q[1]))
def cost(p, lenses): return sum(dist(p, l) ** 2 for l in lenses)


def consensus(lenses):
    """the point with the least sum of squared distances, by repeated finer grids; it is unique in a space of negative curvature"""
    mid = [np.mean([l[0] for l in lenses]), np.mean([np.log(l[1]) for l in lenses])]; wide = 1 + max(abs(l[0]) for l in lenses), 3.0; u = np.linspace(-1, 1, 9)
    for k in range(60):
        m, s = np.meshgrid(mid[0] + wide[0] * .65 ** k * u, mid[1] + wide[1] * .65 ** k * u); i = np.unravel_index(np.argmin(cost((m, np.exp(s)), lenses)), m.shape); mid = [m[i], s[i]]
    return mid[0], np.exp(mid[1]) if not SAB else min(l[1] for l in lenses)  # planted fault: the surest lens decides


def note031():
    print('\nnote 031, experiment 1: lenses as Gaussians, consensus = least sum of squared Fisher-Rao distances. One axis; axes add up when the covariances are diagonal'); wide, C = [], []
    for gap in (0, 1, 2, 4, 8, 16):
        L = [(-gap / 2, 1.0), (gap / 2, 1.0)]; m, s = consensus(L); wide.append(s); C.append(cost((m, s), L)); print(f'  two equally sure lenses, {gap} deviations apart: consensus deviation {s:.3f} (formula {(1 + gap ** 2 / 8) ** .5:.3f}, Wasserstein 1.000, plain mixture {(1 + gap ** 2 / 4) ** .5:.3f}); conflict cost {C[-1]:.3f} (Wasserstein {gap ** 2 / 2:.3f})')
    check('031 experiment 1, two equally sure lenses that disagree have a consensus less sure than both', all(w > 1.01 for w in wide[1:]) and all(c > 1e-3 for c in C[1:]) and C[0] < 1e-9, 'HELD')
    L = [(-2, .5), (0, 1.0), (3, 2.0)]; m, s = consensus(L); print(f'  three lenses (-2, 0.5), (0, 1), (3, 2): consensus mean {m:.3f}, deviation {s:.3f}, conflict cost {cost((m, s), L):.3f}'); r = np.random.default_rng(8701); above, same, surer = 0, 0.0, 0
    for _ in range(200):
        n = r.integers(2, 7); mu, dev = r.normal(0, 3, n), np.exp(r.normal(0, 1, n)); mean = np.exp(np.log(dev).mean()); s = consensus(list(zip(mu, dev)))[1]
        above += s > mean * (1 + 1e-6); surer += s < dev.max(); same = max(same, abs(consensus([(0.0, d) for d in dev])[1] / mean - 1))
    print(f'  200 random sets of 2 to 6 lenses: consensus deviation above the geometric mean of theirs in {above}, below the least sure lens in {surer}. The same lenses with equal means: it is the geometric mean, to {"1e-6" if same < 1e-6 else f"{same:.3f}"}')
    check('031, a consensus is never surer than the geometric mean of its lenses, and equals it only when their means agree', above == 200 and same < 1e-6, 'HELD')


# note 032 on the same half plane. K is the note's own: the length of the covariant acceleration, summed over time. Kg: only its part across the path, over the speed squared, summed over length
def path(kind, u):
    """from (tanh -1.5, sech -1.5) to its mirror image. Geodesic: a half circle; the others leave it by sines along the circle's radius"""
    s = 3 * u - 1.5; bend = {'geodesic': 0, 'small corrections': .02 * np.sin(6 * np.pi * u) * np.sin(np.pi * u) ** 2, 'meandering': .25 * np.sin(4 * np.pi * u) * np.sin(np.pi * u) ** 2}[kind]; return np.exp(bend) * np.tanh(s), np.exp(bend) / np.cosh(s)


def curvatures(x, y, T=1.0):
    h = T / (len(x) - 1); d = lambda z: (z[2:] - z[:-2]) / (2 * h); dd = lambda z: (z[2:] - 2 * z[1:-1] + z[:-2]) / h ** 2; vx, vy, Y = d(x), d(y), y[1:-1]
    ax, ay = dd(x) - 2 * vx * vy / Y, dd(y) + (vx ** 2 - vy ** 2) / Y; g = 2 / Y ** 2; speed = np.sqrt(g * (vx ** 2 + vy ** 2)); across = np.abs(g * (vx * ay - vy * ax)) / speed
    a = np.sqrt(g * (ax ** 2 + ay ** 2)); return h * a.sum(), h * (across / speed).sum()


def note032():
    print('\nnote 032, experiment 1: paths on the surface of Gaussians with known geometry. K = the note\'s integrated curvature, Kg = the repaired one'); t = np.linspace(0, 1, 4001); K = {}
    pace = {'even': t, 'stops and starts': t - .9 * np.sin(8 * np.pi * t) / (8 * np.pi)}
    if SAB: pace['stops and starts'] = t; swap = {'small corrections': 'meandering', 'meandering': 'small corrections'}  # planted faults: the pace never changes, and two paths carry each other's name
    way = lambda kind, u: path(swap.get(kind, kind) if SAB else kind, u)
    for kind in ('geodesic', 'small corrections', 'meandering'):
        for name, u in pace.items(): K[kind, name] = curvatures(*way(kind, u)); print(f'  {kind}, {name}: K {K[kind, name][0]:.3f}, Kg {K[kind, name][1]:.3f}')
        K[kind, 'half'] = curvatures(*way(kind, t), T=.5 if not SAB else 1.0); print(f'  {kind}, evenly in half the time: K {K[kind, "half"][0]:.3f}, Kg {K[kind, "half"][1]:.3f}')
    g, c, m = 'geodesic', 'small corrections', 'meandering'
    check('032 experiment 1, at an even pace K puts the geodesic at 0, small corrections above it and meandering on top', K[g, 'even'][0] < 1e-2 < K[c, 'even'][0] < K[m, 'even'][0], 'HELD')
    check('032, K near 0 means geodesic whatever the pace', K[g, 'stops and starts'][0] < K[c, 'even'][0] and abs(K[c, 'half'][0] / K[c, 'even'][0] - 1) < .01, 'REFUTED')
    check('032, the repaired Kg does not see the pace and keeps the order', K[g, 'stops and starts'][1] < 1e-2 and all(abs(K[k, n][1] / K[k, 'even'][1] - 1) < .01 for k in (c, m) for n in pace) and K[c, 'even'][1] < K[m, 'even'][1] and abs(K[m, 'half'][1] / K[m, 'even'][1] - 1) < .01, 'HELD')
    r = np.random.default_rng(8702); steps, row = (50, 100, 200, 400, 800), []
    for n in steps:
        x, y = path(g, np.linspace(0, 1, n + 1)); row.append(np.median([curvatures(x + r.normal(0, .01, n + 1), y * np.exp(r.normal(0, .01, n + 1))) for _ in range(200)], axis=0))
    slope = [np.polyfit(np.log(steps), np.log([q[j] for q in row]), 1)[0] for j in (0, 1)]; print('  geodesic with noise of 0.01 on every step, median of 200, for ' + ', '.join(map(str, steps)) + ' steps: K ' + ', '.join(f'{q[0]:.0f}' for q in row) + f' (power {slope[0]:.2f}); Kg ' + ', '.join(f'{q[1]:.0f}' for q in row) + f' (power {slope[1]:.2f})')


if __name__ == '__main__':
    note035(); note031(); note032(); bad = [n for n, o, r in RES if o != r]
    print(f'\n{len(RES) - len(bad)} of {len(RES)} outcomes as recorded')
    if SAB: sys.exit(1 if len(bad) == len(RES) else 2)  # 1: every planted fault turned its answer; 2: one was missed
    sys.exit(1 if bad else 0)
