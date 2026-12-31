#!/usr/bin/env python3
"""RECHECK-008: the notes that no earlier re-check had read in full, against plain mathematics.

Every block computes what a note says and what holds, and prints both. A block passes when the note's version misses
and the corrected version fits. `--sabotage` plants one fault per block; every block must then fail.
Usage: python experiments/recheck_008/recheck.py [--sabotage]     needs numpy only, a few seconds
"""
import itertools
import math
import sys
from fractions import Fraction
import numpy as np

SAB = '--sabotage' in sys.argv[1:]
rng = np.random.default_rng(20261230)
RES = []


def block(name, ok, *lines):
    RES.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    for l in lines:
        print('       ' + l)


# ---------------------------------------------------------------- note 001 (TGCR)
def stationary_midpoint(sign, n=400):
    """Middle of the path x(0)=0, x(1)=1 at which the integral of v^2/2 + sign*x^2/2 is stationary (m = k = 1)."""
    h = 1 / n
    a = np.diag(np.full(n - 1, 2 / h + sign * h)) + np.diag(np.full(n - 2, -1 / h), 1) + np.diag(np.full(n - 2, -1 / h), -1)
    b = np.zeros(n - 1); b[-1] = 1 / h
    return np.linalg.solve(a, b)[n // 2 - 1]


newton = math.sin(.5) / math.sin(1)
minus, plus = stationary_midpoint(+1 if SAB else -1), stationary_midpoint(+1)
block('001 kinetic plus potential is not the action', abs(minus - newton) < 1e-5 and abs(plus - newton) > .1,
      f'a mass on a spring from 0 to 1 in unit time: Newton puts the middle of the path at {newton:.4f}',
      f'stationary path of the integral of kinetic minus potential: {minus:.4f}',
      f'stationary path of the note\'s integral, kinetic plus potential: {plus:.4f}')

# ---------------------------------------------------------------- notes 001 and 050
S_stale, E_stale = 0.4, 4.8            # the "stale state" of scripts/note050_reference.py
budget = -120.0
F = lambda t, s=S_stale: E_stale - t * (-s if SAB else s)
cold, hot = F(303.15), F(316.15)
block('001, 050 a free-energy limit gets looser on a hot device', cold > budget and hot < budget,
      f'F = E - T*S of the stale state in scripts/note050_reference.py: {cold:.2f} at 30 C, {hot:.2f} at 43 C',
      f'with a fixed budget of {budget:.0f} it is thrown out at 30 C and kept at 43 C, because dF/dT = -S is never positive')

# ---------------------------------------------------------------- note 006
def tt_params(n, d, r):
    m = round((n * n) ** (1 / d))
    assert m ** d == n * n
    return sum((1 if k == 0 else r) * m * (1 if k == d - 1 else r) for k in range(d))


rows = [(d, tt_params(1024, d, 8), 2 * 8 * round(1024 ** (2 / d)) + (d - 2) * 64 * round(1024 ** (2 / d)), 64 * 1024) for d in (2, 5, 10)]
if SAB:
    rows = [(d, p, note, note) for d, p, _, note in rows]
block('006 the parameter count of a tensor train', all(p == f for _, p, f, _ in rows) and rows[1][1] * 10 < rows[1][3],
      *[f'1024 x 1024 matrix, {d:2d} cores, rank 8: {p:6d} parameters; the note\'s formula gives {note} for every number of cores'
        for d, p, f, note in rows],
      'cores of size (mn)^(1/d): two at the ends with r*(mn)^(1/d), the others with r^2*(mn)^(1/d)')

# ---------------------------------------------------------------- note 008
ratios = [1.837 / x for x in ((0.006, 0.006) if SAB else (0.007, 0.001))]
block('008 how much shorter the noise loops live', round(ratios[0]) == 262 and round(ratios[1]) == 1837,
      f'from the note\'s own table: {ratios[0]:.0f} and {ratios[1]:.0f} times shorter, where the text says about 300')


# ---------------------------------------------------------------- note 014
def tt_ranks(w, k=6):
    t = w.reshape([2] * (2 * k)).transpose([x for i in range(k) for x in (i, k + i)])
    return [int(np.linalg.matrix_rank(t.reshape(4 ** i, -1), tol=1e-9 * np.linalg.norm(w))) for i in range(1, k)]


def cores_back(w, k=6):
    c = w.reshape([2] * (2 * k)).transpose([x for i in range(k) for x in (i, k + i)]).reshape(1, -1); cores = []
    for i in range(k - 1):
        u, s, v = np.linalg.svd(c.reshape(c.shape[0] * 4, -1), full_matrices=False)
        cores.append(u.reshape(-1, 4, len(s))); c = s[:, None] * v
    out = cores[0]
    for g in cores[1:]:
        out = np.tensordot(out, g, 1)
    out = np.tensordot(out, c.reshape(-1, 4, 1), 1).reshape([2] * (2 * k))
    return out.transpose([2 * i for i in range(k)] + [2 * i + 1 for i in range(k)]).reshape(2 ** k, 2 ** k)


W1 = 2 * np.eye(64) if not SAB else np.eye(64)
W2 = np.linalg.qr(rng.normal(size=(64, 64)))[0]
h = rng.normal(size=(2000, 64)); h /= np.sqrt((h ** 2).mean())
growth = [np.sqrt(((h @ np.linalg.matrix_power(w, 10)) ** 2).mean()) for w in (W1, W2)]
loss = np.abs(cores_back(W2) - W2).max()
block('014 low tensor-train rank does not mean near a fixed point', max(tt_ranks(W1)) == 1 and growth[0] > 1000 and max(tt_ranks(W2)) == 64 and abs(growth[1] - 1) < 1e-9,
      f'twice the identity: ranks {tt_ranks(W1)}, the size of the state after 10 layers grows {growth[0]:.0f} times',
      f'a random rotation:  ranks {tt_ranks(W2)}, the size of the state after 10 layers is {growth[1]:.4f} times the first',
      f'an exact tensor train gives the matrix back (largest error below 1e-12: {loss < 1e-12}), so it integrates nothing out')

# ---------------------------------------------------------------- note 018
A = rng.random((5, 6, 6)); A /= A.sum(2, keepdims=True)
paths = np.zeros((6, 6))
for p in itertools.product(range(6), repeat=6):
    paths[p[0], p[-1]] += np.prod([A[l, p[l], p[l + 1]] for l in range(5)])
prod = A[0]
for l in range(1, 4 if SAB else 5):
    prod = prod @ A[l]
gap = np.abs(paths - prod).max()
mass = [2 * math.log((1 - e) / e) for e in (1e-2, 1e-4, 1e-8)]
block('018 a sum over all paths is cheap, and a canonical form is not a probability', gap < 1e-12 and mass[2] > 3 * mass[0],
      f'five layers over 6 tokens: {6 ** 6} paths added one by one, or four matrix products; largest difference below 1e-12: {gap < 1e-12}',
      f'canonical form of the interval from 0 to 1, dx/x + dx/(1-x), kept 0.01, 0.0001 and 0.00000001 away from its ends: '
      + ', '.join(f'{m:.2f}' for m in mass) + ', without a limit')

# ---------------------------------------------------------------- note 021
px = np.full(4, .25); pyx = np.array([[.95, .05], [.8, .2], [.2, .8], [.05, .95]])


def bottleneck(beta):
    """Blahut-Arimoto for min I(X;Z) - beta*I(Z;Y); the best of 30 starts."""
    best = None
    for seed in range(30):
        q = np.random.default_rng(seed).dirichlet(np.ones(4), 4)
        for _ in range(1500):
            qt = px @ q; pyt = (q * px[:, None]).T @ pyx / np.maximum(qt, 1e-300)[:, None]
            kl = (pyx[:, None] * np.log(pyx[:, None] / np.maximum(pyt[None], 1e-300))).sum(2)
            q = qt * np.exp(-(1 / beta if SAB else beta) * kl); q /= q.sum(1, keepdims=True)
        qt = px @ q; ixz = (px[:, None] * q * np.log2(np.maximum(q, 1e-300) / np.maximum(qt, 1e-300))).sum()
        pyt = (q * px[:, None]).T @ pyx / np.maximum(qt, 1e-300)[:, None]; py = px @ pyx
        izy = (qt[:, None] * pyt * np.log2(np.maximum(pyt, 1e-300) / py)).sum()
        if best is None or ixz - beta * izy < best[0] - 1e-9:
            best = (ixz - beta * izy, ixz)
    return best[1]


kept = [bottleneck(b) for b in (.5, 2, 5, 50, 500)]
block('021 beta is an inverse temperature', kept[0] < 1e-3 and all(a < b + 1e-9 for a, b in zip(kept, kept[1:])) and kept[-1] > 1.9,
      'bits kept about the input at beta = 0.5, 2, 5, 50, 500: ' + ', '.join(f'{abs(k):.4f}' for k in kept),
      'a large beta keeps every detail, a small one melts all inputs into one, so 1/beta is what behaves like a temperature')


def poincare(x, y):
    return math.acosh(1 + 2 * ((x - y) ** 2).sum() / ((1 - (x ** 2).sum()) * (1 - (y ** 2).sum())))


def at(r, a):
    return r * np.array([math.cos(a), math.sin(a)])


r = .1 if SAB else .9999
near, far, centre = poincare(at(r, 0), at(r, 1e-5)), poincare(at(r, 0), at(r, math.pi)), poincare(at(r, 0), np.zeros(2))
block('021 two points near the edge can be close', near < .2 and centre > 9 and far > 19,
      f'both at radius {r}: {near:.4f} apart if they are neighbours, {far:.4f} if they are opposite; the centre is {centre:.4f} away')


# ---------------------------------------------------------------- note 025 (TQFT)
def frobenius(a, spoil=False):
    d = len(a); m = np.zeros((d,) * 3); D = np.zeros((d,) * 3)
    for i in range(d):
        m[i, i, i] = 1; D[i, i, i] = 1 / a[i]
    if spoil:
        D[0, 0, 1] += .3
    left = np.einsum('iak,jab->ijkb', m, D); mid = np.einsum('ijc,ckb->ijkb', m, D); right = np.einsum('ika,ajb->ijkb', D, m)
    return np.abs(left - mid).max(), np.abs(right - mid).max(), np.einsum('iab,abj->ij', D, m)


l1, r1, handle1 = frobenius([1., 1.]); l2, r2, handle2 = frobenius([1., 1.] if SAB else [1., 2.]); bad = frobenius([1., 1.], True)
block('025 the Frobenius identity has no handle', max(l1, r1, l2, r2) < 1e-12 and max(bad[:2]) > .1 and np.allclose(handle1, np.eye(2)) and not np.allclose(handle2, np.eye(2)),
      f'both equalities hold for the note\'s algebra and for weights 1 and 2 (the note\'s code tests one of them); a spoiled one misses by {max(bad[:2]):.1f}',
      f'split, then merge again (the handle): factors {handle1[0, 0]:.1f} and {handle1[1, 1]:.1f} in the note\'s algebra, {handle2[0, 0]:.1f} and {handle2[1, 1]:.1f} with weights 1 and 2',
      'so the note\'s example cannot tell a handle from a plain tube')

# ---------------------------------------------------------------- note 041 (retrocausal)
def attention(x, causal, heads, order=None, reverse=False):
    out = np.zeros_like(x); T = len(x)
    parts = []
    for q, k, v, o in heads:
        s = (x @ q) @ (x @ k).T / 2
        if causal:
            s = np.where(np.tril(np.ones((T, T))) > 0, s, -np.inf)
        w = np.exp(s - s.max(1, keepdims=True)); w /= w.sum(1, keepdims=True); parts.append(w @ (x @ v) @ o)
    for i in (order or range(len(parts))):
        out = out + parts[i]
    return out


def model(x, causal, layers, order=None):
    for heads in layers:
        x = x + attention(x, causal, heads, order); x = x + np.tanh(x)
    return x


layers = [[[rng.normal(size=s) / 3 for s in ((16, 4), (16, 4), (16, 4), (4, 16))] for _ in range(4)] for _ in range(3)]
x0 = rng.normal(size=(10, 16)); x1 = x0.copy(); x1[6] += 1
back = [np.abs(model(x1, c, layers)[:6] - model(x0, c, layers)[:6]).max() for c in ((not SAB), False)]
block('041 a later word cannot reach an earlier one', back[0] == 0 and back[1] > 1e-3,
      f'word 7 of 10 changed in a three-layer model: words 1 to 6 change by {back[0]:.1f} with the causal mask of a language model, '
      f'and by more than 0.001 without it: {back[1] > 1e-3}')

# ---------------------------------------------------------------- note 042 (symphony)
def frac_phi(k, p=1, q=1):
    """phi^k * p/q modulo 1, exactly enough: phi^k = Lucas(k) - (-1/phi)^k."""
    a, b = 2, 1
    for _ in range(k):
        a, b = b, a + b
    small = (-1 / ((1 + 5 ** .5) / 2)) ** k * p / q
    return float(Fraction(a * p, q) % 1) - small


def term(k, phi_exact, p, q):
    phi = (1 + 5 ** .5) / 2 if phi_exact else 1.618
    f = frac_phi(k, p, q) if phi_exact else float(Fraction(1618, 1000) ** k * Fraction(p, q) % 1)
    return abs(math.sin(2 * math.pi * f))


tail = lambda exact, p, q: max(term(k, exact, p, q) for k in range(40, 60))
t = [tail(True, 1, 1), tail(SAB, 1, 1), tail(True, 1, 3)]
phases = [2 * math.pi / ((1 + 5 ** .5) / 2) ** k for k in range(4)]
steps = [phases[k] - phases[k + 1] for k in range(3)]
block('042 the sum settles for the exact golden ratio at scale 1, not for 1.618 and not for other scales', t[0] < 1e-6 and t[1] > .5 and t[2] > .5 and np.ptp(steps) > .5,
      f'largest of the terms 40 to 59, all weights 1: below 0.000001 with the exact ratio at scale 1: {t[0] < 1e-6}; {t[1]:.4f} with 1.618; {t[2]:.4f} with the exact ratio at scale 1/3',
      f'one step up in scale turns the terms by {steps[0]:.4f}, {steps[1]:.4f}, {steps[2]:.4f} radians, not by one common angle, so the sum is not a copy of itself')

# ---------------------------------------------------------------- note 043 (topological computer)
one = attention(x0, True, layers[0]); two = attention(x0, True, layers[0], [1, 0, 2] if SAB else [1, 0, 2, 3]); swap = np.abs(one - two).max()
block('043 two heads that change places leave no trace', swap < 1e-12,
      f'four heads, two of them exchanged: the output changes by less than 1e-12: {swap < 1e-12}. An exchange of anyons would leave a phase')

# ---------------------------------------------------------------- note 044 (codex)
phi = (1 + 5 ** .5) / 2
u = rng.random((200000, 2)); q = u.max(1) / u.min(1)
hit = (np.abs(q / phi - 1) < (.2 if SAB else .1)).mean(); exact = 1 / (.9 * phi) - 1 / (1.1 * phi)
block('044 ratios near the golden ratio turn up by chance', abs(hit - exact) < .003,
      f'two random lengths, longer over shorter, within 10% of the golden ratio: {exact:.4f} by the formula, {hit:.3f} of 200000 pairs')

# ---------------------------------------------------------------- note 025 (measurement)
P = rng.dirichlet(np.ones(7), 50); E = np.eye(7)
rebuilt = np.array([[np.trace(np.outer(E[y], E[y]) @ np.diag(p)) for y in range(7)] for p in P])
Wo = rng.normal(size=(8, 7)); soft = lambda v: np.exp(v @ Wo) / np.exp(v @ Wo).sum()
a, b = rng.normal(size=8) * 2, rng.normal(size=8) * 2
mix = np.abs(soft((a + b) / 2) - (soft(a) + soft(b)) / 2).max()
if SAB:
    mix = np.abs((a + b) / 2 - (a / 2 + b / 2)).max()
block('025 every table of probabilities is a quantum measurement', np.abs(rebuilt - P).max() < 1e-15 and mix > .01,
      '50 random tables rebuilt as Tr[M rho] with a diagonal state and the seven plainest effects: exact, so the form alone says nothing',
      f'halfway between two activations the softmax is not halfway between the two answers (off by more than 0.01: {mix > .01}), so rho is not the activation itself')

# ---------------------------------------------------------------- note 027 (thought tensor)
def split(order, d=4):
    T = rng.normal(size=(d,) * order); perms = list(itertools.permutations(range(order)))
    sgn = lambda p: (-1) ** sum(p[i] > p[j] for i in range(order) for j in range(i + 1, order))
    s = sum(T.transpose(p) for p in perms) / len(perms); an = sum(sgn(p) * T.transpose(p) for p in perms) / len(perms)
    return np.linalg.norm(T - s - an) / np.linalg.norm(T)


q2, q3 = split(3 if SAB else 2), split(3)
c = lambda n, k: math.comb(n, k)
block('027 symmetric plus antisymmetric leaves nothing over in a matrix', q2 < 1e-12 and q3 > .5,
      f'the part left for Q: nothing in a matrix (below 1e-12: {q2 < 1e-12}); in a tensor with three indices of size 4 it is '
      f'{64 - c(6, 3) - c(4, 3)} of 64 dimensions',
      'that rest has mixed symmetry. It appears in any table of numbers and has nothing quantum in it')

# ---------------------------------------------------------------- note 043 (free energy)
boltz = lambda f: 1 / (1 + math.exp(f))
shown = [(-8.7883, .7333), (3.6652, .2561)]; real = [(-1.0232, .7356), (-.6320, .6529)]
if SAB:
    shown = real
off = [abs(boltz(f) - p) for f, p in shown]; fit = [abs(boltz(f) - p) for f, p in real]
block('043 the pasted output contradicts its own formula', min(off) > .1 and max(fit) < 1e-4,
      '; '.join(f'F = {f:+.4f} gives p = {boltz(f):.4f}, pasted {p:.4f}' for f, p in shown),
      '; '.join(f'F = {f:+.4f} gives p = {boltz(f):.4f}, printed {p:.4f}' for f, p in real))

# ---------------------------------------------------------------- note 059
runs = [(2, 85, 0), (3, 87, 1)]
total, judged = sum(map(sum, runs)), sum(k + s for k, s, _ in runs)
if SAB:
    total = 176
block('059 how many mutants the masked crash was one of', total == 178 and judged == 177,
      f'the note\'s own table: {total} mutants over two versions, {judged} of them with a verdict; the text says 176')

bad = [n for n, ok in RES if not ok]
print(f'\n{len(RES) - len(bad)} of {len(RES)} blocks pass')
sys.exit(1 if bad else 0)
