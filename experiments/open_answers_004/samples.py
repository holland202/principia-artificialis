#!/usr/bin/env python3
"""OPEN-ANSWERS-004, part 2: notes 007 (how many steps, linear or extended), 026 (size of the clusters), 037 (how many matrices).

Drawn data only: no weights and no hidden states of any model. NumPy only.
    python experiments/open_answers_004/samples.py [--sabotage] [--seed N]
"""
import math
import sys
import numpy as np

SAB = '--sabotage' in sys.argv
SEED = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else 9500
RES = []


def check(name, ok, recorded):
    out = 'HELD' if ok else 'REFUTED'
    RES.append((name, out, recorded))
    print(f'  => {name}: {out}')


show = lambda v: ', '.join(f'{x:.3f}' for x in v)


# ---------------------------------------------------------------- note 007
def dmd(path):  # one trajectory, one row for each step
    return np.linalg.lstsq(path[:-1], path[1:], rcond=1e-10)[0].T


def note007():
    r = np.random.default_rng(SEED + 7)
    print('note 007, question 1: how many steps does DMD need?')
    turn = lambda size, angle: size * np.array([[math.cos(angle), -math.sin(angle)], [math.sin(angle), math.cos(angle)]])
    A = np.zeros((5, 5))
    A[:2, :2], A[2:4, 2:4], A[4, 4] = turn(.98, .4), turn(.9, 1.3), .95
    Q = np.linalg.qr(r.standard_normal((5, 5)))[0]
    A = Q @ A @ Q.T
    truth = np.sort_complex(np.linalg.eigvals(A))

    def run(T, noise, B=A):
        x = [r.standard_normal(len(B))]
        for _ in range(T):
            x.append(B @ x[-1])
        x = np.array(x)
        return x + noise * r.standard_normal(x.shape)
    far = lambda M: max(abs(np.linalg.eigvals(M)[:, None] - truth[None]).min(0))  # the true mode that is missed by most
    clean = {T: np.median([far(dmd(run(T, .05 if SAB else 0))) for _ in range(200)]) for T in (3, 4, 5, 6)}
    print('  five modes, no noise, worst missed eigenvalue: ' + '; '.join(f'{T} steps {v:.4f}' for T, v in clean.items()))
    check('007 without noise as many steps as modes are enough, one fewer is not', clean[5] < 1e-4 and clean[4] > .05, 'HELD')
    big = lambda M: max(abs(np.linalg.eigvals(M)))
    noisy = {T: ([far(dmd(run(min(T, 20) if SAB else T, .05))) for _ in range(400)]) for T in (6, 10, 20, 40, 80, 160)}
    print('  with noise of 5%: ' + '; '.join(f'{T} steps {np.median(v):.3f}' for T, v in noisy.items()))
    check('007 with noise a chain can be too long: the error grows again once the modes have died out', np.median(noisy[160]) > 2 * np.median(noisy[20]), 'HELD')
    B = np.zeros((5, 5))
    B[:2, :2], B[2:4, 2:4], B[4, 4] = turn(1, .4), turn(1, 1.3), 1
    B = Q @ B @ Q.T
    size1 = lambda M: np.sort(abs(np.linalg.eigvals(M))).mean()
    last = {T: np.mean([size1(dmd(run(T, 0 if SAB else .3, B))) for _ in range(200)]) for T in (20, 80, 320, 1280)}
    print('  five modes that never die out (size 1), noise of 30%, mean size found: ' + '; '.join(f'{T} steps {v:.3f}' for T, v in last.items()))
    check('007 where nothing dies out the noise still pulls the eigenvalues inward, however long the chain', last[1280] < .95 and abs(last[1280] - last[320]) < .02, 'HELD')
    print('  fewer steps than dimensions, and nothing but noise in the data (no dynamics at all):')
    size = {}
    left = 0
    for d in (50, 768):
        for T in (5, 10, 20, 40):
            vals = []
            for _ in range(30):
                x = r.standard_normal((T + 1, d))
                if SAB:
                    x = np.array([(-.5)**i for i in range(T + 1)])[:, None] * r.standard_normal(d)  # a real decay, no noise
                K = np.linalg.pinv(x[:-1].T) @ x[1:].T
                left = max(left, abs(x[1:].T @ (np.linalg.pinv(x[:-1].T) @ x[:-1].T) - x[1:].T).max())  # the operator is X' X+; K has its nonzero eigenvalues
                vals.append(np.median(abs(np.linalg.eigvals(K))))
            size[d, T] = np.mean(vals)
        print(f'    {d} dimensions: middle size of the eigenvalues with 5, 10, 20 and 40 steps: ' + show(size[d, T] for T in (5, 10, 20, 40)) + '; the rule (1/sqrt(d))^(1/T) gives ' + show(d**(-.5 / T) for T in (5, 10, 20, 40)))
    print(f'    largest error of the fit in all these cases: {left:.1e}')
    check('007 noise is fitted without error, and the size of its eigenvalues follows the number of steps', left < 1e-9 and all(abs(size[d, T] - d**(-.5 / T)) < .06 for d, T in size), 'HELD')

    print('note 007, question 2: is a linear fit enough, or does it need more observables?')
    step = lambda x, y: (.9 * x, .5 * y + .31 * x * x)  # one slow curve; closed in x, y, x^2 with modes 0.9, 0.5, 0.81
    books = {'x, y': lambda x, y: (x, y), 'x, y, xy': lambda x, y: (x, y, x * y), 'x, y, y^2': lambda x, y: (x, y, y * y), 'x, y, x^2': lambda x, y: (x, y, x * x if not SAB else y * y * x)}
    start, other = r.uniform(-1.5, 1.5, (2, 400)), r.uniform(-1.5, 1.5, (2, 400))
    miss = {}
    for n, f in books.items():
        G, H = np.stack(f(*start), 1), np.stack(f(*step(*start)), 1)
        K = np.linalg.lstsq(G, H, rcond=None)[0]
        now, z = other, np.stack(f(*other), 1)
        for _ in range(10):
            now, z = step(*now), z @ K
        miss[n] = math.sqrt(((z[:, 1] - now[1])**2).mean() / (now[1]**2).mean())
        print(f'  observables {n}: eigenvalues ' + show(np.sort(abs(np.linalg.eigvals(K)))[::-1]) + f', error of y after 10 steps {miss[n]:.4f} of its size')
    check('007 one right observable makes the fit exact, a wrong one of the same number does not', miss['x, y, x^2'] < 1e-9 and min(v for k, v in miss.items() if k != 'x, y, x^2') > .3, 'HELD')
    top, x = 8, r.uniform(0, 1, 2000)
    book = lambda x: np.stack([np.cos(k * np.arccos(np.clip(2 * x - 1, -1, 1))) for k in range(top + 1)], 1)
    chaos = (lambda x: 4 * x * (1 - x)) if not SAB else (lambda x: .5 * x)
    K = np.linalg.lstsq(book(x), book(chaos(x)), rcond=None)[0]
    s = r.uniform(0, 1, 2000)
    now, z, err = s, book(s), []
    for _ in range(6):
        now, z = chaos(now), z @ K
        err.append(math.sqrt((((z[:, 1] + 1) / 2 - now)**2).mean()) / now.std())
    print(f'  chaotic map x -> 4x(1 - x), all powers up to {top}: error after 1 to 6 steps, in units of the spread: ' + show(err))
    check('007 on a chaotic map the same recipe is exact for 3 steps and worthless at the 4th', max(err[:3]) < 1e-9 and err[3] > .5, 'HELD')


# ---------------------------------------------------------------- note 026
def information(a, b):
    t = np.zeros((a.max() + 1, b.max() + 1))
    np.add.at(t, (a, b), 1)
    p = t / t.sum()
    q = p.sum(1, keepdims=True) * p.sum(0, keepdims=True)
    return max(0.0, float((p[p > 0] * np.log2(p[p > 0] / q[p > 0])).sum()))


def kmeans(x, k, r):
    c = x[r.choice(len(x), k, False)]
    for _ in range(50):
        lab = ((x[:, None] - c[None])**2).sum(-1).argmin(1)
        own = lab[:, None] == np.arange(k)
        c = np.where(own.any(0)[:, None], own.T.astype(float) @ x / np.maximum(own.sum(0), 1)[:, None], c)
    return lab


def note026():
    r = np.random.default_rng(SEED + 26)
    print('note 026, question 1: how fine should the clusters be? 200 points, two views of each, one cut into 20 bins, the other clustered')
    bins = lambda v: np.searchsorted(np.quantile(v, np.arange(1, 20) / 20), v)
    ks = (1, 2, 3, 4, 6, 8, 12, 20, 50, 100, 200)
    table = {}
    for name, spread in (('four real groups', 6.0), ('no groups, the views have nothing to do with each other', 0.0)):
        raw, free = np.zeros((40, len(ks))), np.zeros((40, len(ks)))
        for i in range(40):
            g = r.integers(0, 4, 200)
            seen, other = (spread * g[:, None] + r.standard_normal((200, 1)) for _ in range(2))
            out = bins(other[:, 0])
            for j, k in enumerate(ks):
                lab = kmeans(seen, k, r)
                raw[i, j] = information(lab, out)
                free[i, j] = 0 if SAB else np.mean([information(lab, r.permutation(out)) for _ in range(10)])
        table[name] = raw.mean(0), (raw - free).mean(0)
        print(f'  {name}. Clusters ' + ', '.join(map(str, ks)) + f'\n    chi              ' + show(raw.mean(0)) + '\n    less shuffled    ' + show((raw - free).mean(0)))
    real, none = table.values()
    if SAB:
        none = none[0] * 0, none[1]
    low = 0
    for _ in range(1000):  # merging two clusters
        a, b = r.integers(0, 8, 200), r.integers(0, 20, 200)
        b = np.where(r.random(200) < .5, a, b)
        m = np.where(a == 7, 0, a)
        low += information(m, b) <= information(a, b) + 1e-12
        if SAB:
            low -= 1
    print(f'  merging two clusters never raised chi: {low} of 1000 random tables')
    check('026 too coarse is too low, not too high: one cluster gives 0', real[0][0] < 1e-12 and low == 1000, 'HELD')
    check('026 with fine clusters chi is high where nothing is there', none[0][ks.index(50)] > 1 and none[0][-1] > 4, 'HELD')
    best = ks[int(np.argmax(real[1]))]
    print(f'  chi less the value for shuffled bins is highest at {best} clusters')
    check('026 less the shuffled value, chi peaks near the true number of groups', 3 <= best <= 8 and abs(none[1]).max() < .05, 'HELD')

    print('note 026, question 2: does k-means presuppose the answer?')
    rows = []
    for _ in range(40):
        concept = r.integers(0, 4, 400)
        x = np.stack([20 * r.integers(0, 2, 400) + r.standard_normal(400), 3 * (concept if not SAB else 0 * concept) + .3 * r.standard_normal(400)], 1)
        lab = kmeans(x, 2, r)
        cell = np.unique(np.floor(x + .5).astype(int), axis=0, return_inverse=True)[1].reshape(-1)
        chi = information(lab, cell)
        probe = np.clip(np.rint(x[:, 1] / 3), 0, 3).astype(int)
        rows.append((chi, information(concept, probe), information(concept, cell)))
    chi, probe, right = np.mean(rows, 0)
    print(f'  four concepts in a quiet direction beside a loud one that means nothing, two clusters: chi of the clusters {chi:.3f} bits, a probe reads {probe:.3f} bits, "extraction gap" {chi - probe:+.3f}; chi of the concepts themselves {right:.3f}')
    check('026 the ceiling holds for the clusters only: a probe for something else goes through it', chi - probe < -.8 and right >= probe - 1e-9, 'HELD')


# ---------------------------------------------------------------- note 037, second question
def note037():
    r = np.random.default_rng(SEED + 37)
    print('note 037, question 2: how many matrices does the comparison of spacings need? 64 levels each, random matrices only')
    n, N = 64, 6000
    g = r.standard_normal((N, n, n))
    goe = np.linalg.eigvalsh(g + g.transpose(0, 2, 1))
    poisson = np.sort(r.random((N, n)), 1)
    if SAB:
        poisson = goe[::-1]

    def ratio(e, part):
        e = e[:, int(.1 * n):int(.9 * n)] if part == 'bulk' else e[:, int(.9 * n):]  # as in RMT-037
        s = np.diff(e, axis=1)
        return np.minimum(s[:, 1:], s[:, :-1]) / np.maximum(s[:, 1:], s[:, :-1])
    mean, factor = {}, {}
    for part in ('bulk', 'edge'):
        a, b = ratio(goe, part), ratio(poisson, part)
        if SAB:
            a = r.permuted(a.ravel()).reshape(a.shape)  # ratios without neighbours
        factor[part] = a.mean(1).std() / (a.std() / math.sqrt(a.shape[1]))
        a, b = a.mean(1), b.mean(1)
        mean[part] = a.mean(), a.std(), b.mean(), b.std()
        print(f'  {part}: mean ratio {a.mean():.4f} with a scatter of {a.std():.4f} from matrix to matrix; uncorrelated levels {b.mean():.4f} and {b.std():.4f}')
    a, b = ratio(goe, 'bulk').mean(1), ratio(poisson, 'bulk').mean(1)
    cut = (a.mean() + b.mean()) / 2
    right = {}
    for m in (1, 2, 3, 4, 6, 8):
        u, v = (x[:N - N % m].reshape(-1, m).mean(1) for x in (a, b))
        right[m] = min((u > cut).mean(), (v <= cut).mean())
    print('  told apart, repelling against uncorrelated, by the mean ratio of 1, 2, 3, 4, 6, 8 matrices: ' + show(right.values()))
    enough = min((m for m, v in right.items() if v >= .99), default=99)
    check('037 one matrix does not tell the two apart 99 times in 100, a handful does', right[1] < .99 and enough <= 8, 'HELD')
    need = {}
    for part in ('bulk', 'edge'):
        for shift in (.012, .05):
            need[part, shift] = 2 * (2.8016 * mean[part][1] / shift)**2  # two groups of the same size, 5% two-sided, power 0.8
    print('  matrices needed in each of two groups to see a difference with power 0.8: ' + '; '.join(f'{p}, {s}: {v:.0f}' for (p, s), v in need.items()))
    small = lambda m, d, sd: .5 * (1 + math.erf((d / (sd * math.sqrt(2 / m)) - 1.96) / math.sqrt(2)))
    print(f'  with 144 matrices in each group: the difference of 0.012 at the edge would be seen in {small(144, .012, mean["edge"][1]):.3f} of cases, one of 0.05 in {small(144, .05, mean["edge"][1]):.3f}; smallest difference with power 0.8 is {2.8016 * mean["edge"][1] * math.sqrt(2 / 144):.3f} at the edge and {2.8016 * mean["bulk"][1] * math.sqrt(2 / 144):.3f} in the bulk')
    check('037 144 matrices are too few to see 0.012 at the edge', small(14400 if SAB else 144, .012, mean['edge'][1]) < .5, 'HELD')
    print(f'  neighbouring ratios share a gap. Real scatter of the mean of one matrix divided by the scatter for independent ratios, as RMT-037 counted: bulk {factor["bulk"]:.3f}, edge {factor["edge"]:.3f}')
    half = lambda: np.linalg.qr(r.standard_normal((200, 256, 64)), mode='r')
    head = np.concatenate([np.sort(np.linalg.svd(half() @ half().transpose(0, 2, 1), compute_uv=False), 1) for _ in range(10)])  # the random counterpart of a QK circuit
    again = {}
    for part in ('bulk', 'edge'):
        a = ratio(head, part)
        c = a - a.mean()
        again[part] = a.mean(1).std() / (a.std() / math.sqrt(a.shape[1])), (c[:, 1:] * c[:, :-1]).mean() / (c * c).mean()
    print(f'  the same for the singular values of 2000 products of two random factors, as in a QK circuit: bulk {again["bulk"][0]:.3f}, edge {again["edge"][0]:.3f}; correlation of neighbouring ratios {again["bulk"][1]:.3f} and {again["edge"][1]:.3f}')
    print('  distances stated there in standard errors, and what is left of them: ' + '; '.join(f'{n} {v} becomes {v / factor[q]:.1f}' for n, v, q in (('GPT-2 medium, edge', 4.6, 'edge'), ('OPT-125m, edge, shuffled less trained', 2.0, 'edge'), ('the other registered margins, lowest', 4.5, 'edge'), ('highest', 5.5, 'edge'), ('OPT-125m, bulk', 2.5, 'bulk'))))
    check('037 error bars that treat the ratios as independent are too small', factor['bulk'] > 1.1 and factor['edge'] > 1.05, 'HELD')


for part in (note007, note026, note037):
    part()
as_recorded = sum(o == e for _, o, e in RES)
print(f'\n{as_recorded} of {len(RES)} as recorded')
sys.exit(as_recorded != len(RES))
