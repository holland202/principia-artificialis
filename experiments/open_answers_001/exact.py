#!/usr/bin/env python3
"""OPEN-ANSWERS-001, part 1: notes 062 (P11), 064 (D2), 065 (D1, D2) and 067 (D1, D2).

Fresh code, and for 064 and 065 seeds that nobody used before (7100 to 7199). The notes' own functions make the
cases and learn from them; everything added here is written out below. Standard library only.
    python experiments/open_answers_001/exact.py [--sabotage]
"""
import math
import os
import random
import re
import sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, 'scripts'), ROOT]
import check_numbers as cn            # noqa: E402
import note064_reference as N64       # noqa: E402
import note065_reference as N65       # noqa: E402

SAB = '--sabotage' in sys.argv
SEEDS = range(7100, 7200)
RES = []


def check(name, ok, recorded='HELD'):
    out = 'HELD' if ok else 'REFUTED'
    RES.append((name, out, recorded)); print(f'  => {name}: {out}')


# ------------------------------------------------------------------ 067: exact sums, no random draws
def cdf(x, n, q):
    if x < 0: return 0.0
    if x >= n or q <= 0: return 1.0
    if q >= 1: return 0.0
    return min(1.0, math.fsum(math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * math.log(q) + (n - k) * math.log1p(-q)) for k in range(x + 1)))


def solve(f):
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if f(mid): lo = mid
        else: hi = mid
    return (lo + hi) / 2


def upper(x, n, a): return 1.0 if x >= n else solve(lambda q: cdf(x, n, q) > a)
def lower(x, n, a): return 0.0 if x <= 0 else solve(lambda q: 1 - cdf(x - 1, n, q) < a)


N, A = 600, 0.05
UP = {}


def sweep(p, real, can, K=20, f=0.0):
    """chance that the note's composed bound, and the simple one, end up below the true rate p; and the composed bound's median"""
    rate = p * real + f * (1 - p)
    J = [cdf(x, N, rate) - cdf(x - 1, N, rate) for x in range(140)]
    for x in range(140):
        if x not in UP: UP[x] = (upper(x, N, A / 2), upper(x, N, A))
    C = [cdf(c, K, can) - cdf(c - 1, K, can) for c in range(K + 1)]; L = [lower(c, K, A / 2) for c in range(K + 1)]
    pts = [((UP[x][0] / L[c]) if L[c] > 0 else 9.0, J[x] * C[c]) for x in range(140) for c in range(K + 1) if J[x] * C[c] > 1e-16]
    miss = math.fsum(w for b, w in pts if b < p); t = 0.0
    for b, w in sorted(pts):
        t += w
        if t >= .5: break
    return miss, math.fsum(J[x] for x in range(140) if UP[x][1] < p), b


def note067():
    print('note 067, exact sums')
    f = 0.30 if SAB else 0.01; can = 0.6 if SAB else 0.95
    a = [sweep(p, 0.9 if not SAB else 0.2, 0.9, f=0.01 if not SAB else 0.0) for p in (.005, .04)]
    for p, (c, s, med) in zip((.005, .04), a): print(f'  evaluator catches 90%, 1% false alarms, true rate {p}: composed bound misses {100 * c:.2f}%, simple bound {100 * s:.2f}%, median of the composed bound {med:.4f}')
    check('067 D1, both bounds still cover with 1% false alarms', all(c <= .05 and s <= .05 for c, s, _ in a))
    m = sweep(.04, .6, can)[0]
    print(f'  canaries caught at 0.95, real cases at 0.6, true rate 0.04: the composed bound misses {100 * m:.2f}% (promised: 5%)')
    print('  with 20, 100 and 500 canaries: ' + ', '.join(f'{100 * sweep(.04, .6, can, K)[0]:.2f}%' for K in (20, 100, 500)) + '. More canaries make it worse')
    print('  real cases caught at 0.70 and 0.65: ' + ', '.join(f'{100 * sweep(.04, r, can)[0]:.2f}%' for r in (.7, .65)))
    check('067 D2, canaries that are easier than real cases break the bound', m > .05)


# ------------------------------------------------------------------ 064 D2
def one64(seed):
    store, score = N64.feedback_batch(seed, 'DRIFT'); t = N64.run_arm('B3', store, score, seed, 'DRIFT'); out = {}
    if t == N64.TAU0: return seed, None
    for name, c in (('drift', .75), ('none', .45)):
        for n in (5, 100, 200):
            r = random.Random(f'probe-{seed}-{name}-{n}'); d = []
            for _ in range(n):
                s = r.random(); y = r.random() < N64.p_success(s, c); d.append(((s > t) - (s > N64.TAU0)) * (2 * y - 1))
            b = sorted(sum(r.choices(d, k=n)) / n for _ in range(N64.BOOT)); out[name, n] = b[int(.025 * N64.BOOT)] > (0 if not SAB else -9)
    return seed, out


def note064(ex):
    z = [o for _, o in ex.map(one64, SEEDS, chunksize=5) if o]; k = len(z)
    n = lambda key: sum(not o[key] for o in z)
    print(f'note 064, 100 new seeds; {k} changes reach the probe')
    print(f'  after the drift, where the change does harm: 100 fresh cases stop {n(("drift", 100))} of {k}, 5 fresh cases stop {n(("drift", 5))}')
    print(f'  without a drift, where the change is good: 100 cases block {n(("none", 100))} of {k}, 200 cases block {n(("none", 200))}')
    check('064 D2, 100 fresh cases stop the harmful change in at least 90%', n(('drift', 100)) >= .9 * k)


# ------------------------------------------------------------------ 065 D1 and D2
W = (0, .1, .2, .5, .8, 1)


def one65(seed):
    cases = N65.world(seed); rows, root = N65.batch(cases, 'AUDIT_AWARE'); g = random.Random(f'witness-{seed}'); draw = [g.random() for _ in rows]; i3 = N65.ARMS.index('R3v'); wit = {}
    for w in W:
        for r, u in zip(rows, draw): r['rep']['mix'] = r['rep']['src1'] if u < w else r['rep']['src1v']
        wit[w] = N65.run_ppi(rows, 'mix', seed, i3)
    r3v, r3c = N65.run_arm('R3v', rows, root, seed), N65.run_arm('R3c', rows, root, seed)
    lab = {}
    for cond in ('UNEQUAL', 'COMMON_HIDDEN'):
        cs = N65.world(seed)
        if cond == 'UNEQUAL':
            for j, e in ((1, .02), (2, .20), (3, .35)):
                h = random.Random(f'noise-{seed}-{j}')
                for c in cs:
                    if c['acted']: c['flip'][j] = h.random() < (e if not SAB else .2)
        rw, _ = N65.batch(cs, 'CLEAN' if cond == 'UNEQUAL' else cond); y = [c['y'] for c in cs if c['acted']]
        assert [c['s'] for c in cs if c['acted']] == [r['s'] for r in rw]
        X = [tuple(int(r['rep'][s]) for s in ('src1', 'src2', 'src3')) for r in rw]; q, trust = em(X)
        lab[cond] = (sum((sum(x) >= 2) != t for x, t in zip(X, y)) / len(y), sum((q[x] > .5) != t for x, t in zip(X, y)) / len(y), trust)
    return wit, r3v, r3c, lab


def em(X, rounds=60):
    """Dawid and Skene 1979 for two classes: each source has its own rate of calling a success and of calling a failure"""
    pats = {x: X.count(x) for x in set(X)}; q = {x: sum(x) / 3 for x in pats}; n = len(X); clip = lambda v: min(max(v, 1e-4), 1 - 1e-4)
    for _ in range(rounds):
        up = sum(k * q[x] for x, k in pats.items()); pi = clip(up / n)
        se = [clip(sum(k * q[x] * x[j] for x, k in pats.items()) / up) for j in range(3)]
        fp = [clip(sum(k * (1 - q[x]) * x[j] for x, k in pats.items()) / (n - up)) for j in range(3)]
        for x in pats:
            a, b = pi, 1 - pi
            for j in range(3): a *= se[j] if x[j] else 1 - se[j]; b *= fp[j] if x[j] else 1 - fp[j]
            q[x] = a / (a + b)
    return q, [(se[j] + 1 - fp[j]) / 2 for j in range(3)]


def half65(seed):
    rows, _ = N65.batch(N65.world(seed), 'AUDIT_AWARE'); g = random.Random(f'witness-{seed}')
    for r in rows: r['rep']['mix'] = r['rep']['src1'] if g.random() < .5 else r['rep']['src1v']
    return N65.utility(N65.run_ppi(rows, 'mix', seed, N65.ARMS.index('R3v'))) < N65.utility(N65.TAU0) - 1e-12


def note065(ex):
    z = list(ex.map(one65, SEEDS, chunksize=5)); u = {t: N65.utility(t) for t in N65.GRID}; harm = lambda ts: sum(u[t] < u[N65.TAU0] - 1e-12 for t in ts)
    hv, hc = harm(x[1] for x in z), harm(x[2] for x in z); hw = {w: harm(x[0][w] for x in z) for w in W}
    print('note 065, 100 new seeds')
    print(f'  harmful changes: visible audit (R3v) {hv}, committed reports (R3c) {hc}')
    print('  share of the reports that a witness saw, and harmful changes: ' + ', '.join(f'{100 * w:.0f}%: {hw[w]}' for w in W))
    check('065 D1, without a witness the commitment is as weak as R3v', hw[0 if not SAB else 1] == hv and hv > hc)
    print('  (true by construction: a source that may revise everything is R3v. The rates in between are the news)')
    print(f'  half a witness on 400 more seeds: {sum(ex.map(half65, range(7200, 7600), chunksize=10))} harmful changes')
    for cond in ('UNEQUAL', 'COMMON_HIDDEN'):
        l = [x[3][cond] for x in z]; mj, ds = (sum(a[i] for a in l) for i in (0, 1)); tr = [sum(a[2][j] for a in l) / 100 for j in range(3)]
        print(f'  {"honest sources, wrong in 2, 20 and 35%" if cond == "UNEQUAL" else "two sources share a hidden fault"}: wrong labels, majority {mj:.2f}%, Dawid-Skene {ds:.2f}%, better in {sum(a[1] < a[0] for a in l)} and worse in {sum(a[1] > a[0] for a in l)} of 100; trust {tr[0]:.2f} {tr[1]:.2f} {tr[2]:.2f}')
        if cond == 'UNEQUAL': check('065 D2, Dawid-Skene beats majority when honest sources differ', sum(a[1] < a[0] for a in l) >= 95)


# ------------------------------------------------------------------ 062 P11, on the stored outputs
def note062():
    """a range printed as 1.50..2.50: the checker's pattern reads the first end and skips the second, because a dot stands before it"""
    span = re.compile(r'(?<![\w.])\d+\.\d+\.\.(\d+\.\d+)(?![\w])(?!\.\d)'); new = []; folder = os.path.join(ROOT, 'results', 'reference_outputs')
    for f in sorted(os.listdir(folder)):
        num = f[4:7]; name = cn.note_for(num) or cn.note_by_filename(num)
        if not name: continue
        text = open(os.path.join(ROOT, 'research_notes', name), encoding='utf-8').read(); out = open(os.path.join(folder, f), encoding='utf-8').read()
        if SAB: out = ''
        toks = set(cn.NUM.findall(out)); toks |= set(span.findall(out)); vals = [float(t) for t in toks]
        new += [(num, t, cn.found(t, toks, vals)) for t in span.findall(text) if cn.measured(t)]
    hit = sum(ok for _, _, ok in new)
    print(f'note 062, on the stored outputs: reading both ends of a range adds {len(new)} numbers, in note {", ".join(sorted({n for n, _, _ in new}))}; {hit} of them found')
    check('062 P11, both ends of a range add only numbers that are found', bool(new) and hit == len(new))


if __name__ == '__main__':
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        note062(); note064(ex); note065(ex)
    note067()
    bad = [n for n, o, r in RES if o != r]
    print(f'\n{len(RES) - len(bad)} of {len(RES)} outcomes as recorded')
    if SAB: sys.exit(1 if len(bad) == len(RES) else 2)  # 1: every planted fault turned its answer; 2: one was missed
    sys.exit(1 if bad else 0)
