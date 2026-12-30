#!/usr/bin/env python3
"""RECHECK-003: claims in the oldest notes that their own formulas contradict.

Every block computes what the note says and what holds, and prints both. A block passes when the note's version
misses and the corrected version fits. `--sabotage` plants one fault per block; every block must then fail.
Usage: python experiments/recheck_003/recheck.py [--sabotage]     needs numpy only, about ten seconds
"""
import itertools
import sys
import numpy as np

SAB = '--sabotage' in sys.argv[1:]
rng = np.random.default_rng(20261229)
RES = []


def block(name, ok, *lines):
    RES.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    for l in lines:
        print('       ' + l)


X = np.array([[0, 1], [1, 0]], complex); Z = np.diag([1, -1]).astype(complex); I2 = np.eye(2)

# ---------------------------------------------------------------- note 009
r = 0.0 if SAB else 0.6
u = np.linspace(-9, 9, 721); du = u[1] - u[0]
a, b = np.meshgrid(u, u, indexing='ij')
P = np.linalg.inv(np.array([[1, r], [r, 1]]))
dens = np.exp(-0.5 * (P[0, 0] * a * a + 2 * P[0, 1] * a * b + P[1, 1] * b * b)); dens /= dens.sum()
sa, sb = P[0, 0] * a + P[0, 1] * b, P[0, 1] * a + P[1, 1] * b
gab = (dens * sa * sb).sum()
psi = np.array([1, 0, 0, 1], complex) / np.sqrt(2)


def qfi_pure(gi, gj):
    ti, tj = -1j * gi @ psi, -1j * gj @ psi
    return 4 * (ti.conj() @ tj - (ti.conj() @ psi) * (psi.conj() @ tj)).real


same = qfi_pure(np.kron(X, I2) / 2, np.kron(I2, X) / 2)
cross = qfi_pure(np.kron(X, I2) / 2, np.kron(I2, X if SAB else Z) / 2)
block('009 the off-diagonal block g_AB is not entanglement', abs(gab) > 0.5 and abs(cross) < 1e-12 and same > 0.5,
      f'two classical, correlated Gaussians (r = {r}), nothing quantum: g_AB = {gab:+.4f}',
      f'a maximally entangled pair, turned about x and about z:       g_AB = {round(cross, 6) + 0.0:+.4f}',
      f'the same pair, turned about x on both sides:                  g_AB = {same:+.4f}')


def group_mod_phase(gens):
    def canon(m):
        f = m.reshape(m.shape[0], -1); k = (np.abs(f) > 1e-6).argmax(1); q = f[np.arange(len(f)), k]
        return np.round(m * (np.abs(q) / q)[:, None, None], 5) + 0.0
    seen = set(); new = canon(np.eye(gens[0].shape[0], dtype=complex)[None])
    while len(new):
        fresh = []
        for m in new:
            key = m.tobytes()
            if key not in seen:
                seen.add(key); fresh.append(m)
        if not fresh:
            break
        fr = np.array(fresh); new = np.concatenate([canon(g @ fr) for g in gens])
    return len(seen)


H = np.array([[1, 1], [1, -1]], complex) / np.sqrt(2); S = np.diag([1, 1j])
CN = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]], complex)
one = group_mod_phase([H, S])
two = one if SAB else group_mod_phase([np.kron(H, I2), np.kron(I2, H), np.kron(S, I2), np.kron(I2, S), CN])
block('009 the 24 Clifford operations belong to one qubit, not two', one == 24 and two == 11520,
      f'operations up to a phase: one qubit {one}, two qubits {two}')

phi = (1 + 5 ** .5) / 2
V = [np.eye(4)[i] * s for i in range(4) for s in (1, -1)] + [np.array(s) / 2 for s in itertools.product((1, -1), repeat=4)]
for p in itertools.permutations(range(4)):
    if sum(p[i] > p[j] for i in range(4) for j in range(i + 1, 4)) % 2 == 0:
        for s in itertools.product((1, -1), repeat=3):
            v = np.zeros(4); v[list(p)] = [s[0] * phi / 2, s[1] / 2, s[2] / (2 * phi), 0]; V.append(v)
V600 = np.array(V)
adj = np.abs(V600 @ V600.T - phi / 2) < 1e-9
cells = []
for i in range(120):
    ni = [j for j in np.flatnonzero(adj[i]) if j > i]
    for j, k, l in itertools.combinations(ni, 3):
        if adj[j, k] and adj[j, l] and adj[k, l]:
            cells.append(V600[[i, j, k, l]].sum(0))
V120 = np.array(cells); V120 /= np.linalg.norm(V120, axis=1)[:, None]


def closed(vs):
    keys = {tuple(x) for x in np.round(vs, 6) + 0.0}
    img = vs[None] - 2 * (vs @ vs.T)[:, :, None] * vs[:, None]
    return all(tuple(x) in keys for x in np.round(img.reshape(-1, 4), 6) + 0.0)


c600, c120 = closed(V600), closed(V600 if SAB else V120)
block('009 the H4 root system is the 600-cell, not the 120-cell', c600 and not c120 and len(V600) == 120 and len(V120) == 600,
      f'corners of the 600-cell: {len(V600)}, closed under their own mirror images: {c600}',
      f'corners of the 120-cell: {len(V120)}, closed under their own mirror images: {c120}')

# ---------------------------------------------------------------- note 010
x = np.linspace(-30, 30, 6001); dx = x[1] - x[0]
N = lambda m, s: np.exp(-(x - m) ** 2 / (2 * s * s)) / (s * np.sqrt(2 * np.pi))
m0, s0 = 1.0, (1.0 if SAB else 2.0)
q, p = N(m0, s0), N(0, 1)
dF = -(x - m0) ** 2 / (2 * s0 * s0) - np.log(s0) + x ** 2 / 2 + 1       # log(q/p) + 1, written out
note_rhs = np.gradient(q * np.gradient(dF, dx), dx)
fr_rhs = -q * (dF - (q * dF).sum() * dx)
dm_note, dm_fr = (x * note_rhs).sum() * dx, (x * fr_rhs).sum() * dx
v = q * (np.sin(x) - (q * np.sin(x)).sum() * dx)
lhs = lambda rhs: (rhs * v / q)[q > 1e-200].sum() * dx
want = -(dF * v).sum() * dx
block('010 the flow it calls Fisher-Rao is the transport (Wasserstein) flow',
      abs(lhs(fr_rhs) - want) < 1e-6 and abs(dm_note + m0) < 1e-3 and abs(dm_fr + s0 ** 2 * m0) < 1e-6 and abs(dm_note - dm_fr) > 1,
      f'memory N({m0:g}, {s0:g}^2), world N(0, 1). Speed of the memory\'s mean:',
      f'the note\'s first formula {dm_note:.4f}; its second, which it says is the same flow, {-s0 ** 2 * m0:.4f}; Fisher-Rao {dm_fr:.4f}')


def flow(m, s, beta=0.0, T=6.0, n=6000):
    """natural-gradient flow of KL(q||N(0,1)) + beta*entropy for a Gaussian, in (m, log s)"""
    f = lambda y: np.array([-np.exp(2 * y[1]) * y[0], -(np.exp(2 * y[1]) - (1 - beta)) / 2])
    y = np.array([m, np.log(s)]); h = T / n; out = [y]
    for _ in range(n):
        k1 = f(y); k2 = f(y + h / 2 * k1); k3 = f(y + h / 2 * k2); k4 = f(y + h * k3)
        y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); out.append(y)
    o = np.array(out); return o[:, 0], np.exp(o[:, 1])


def bend(c):
    d = c - c[0]; e = d[-1] / np.linalg.norm(d[-1]); return np.abs(d[:, 0] * e[1] - d[:, 1] * e[0]).max() / np.linalg.norm(d[-1])


M, Sg = flow(2.0, 2.0)
nat = np.c_[M / Sg ** 2, -1 / (2 * Sg ** 2)]; mix = np.c_[M, M ** 2 + Sg ** 2]
step = np.linalg.norm(np.diff(nat, axis=0), axis=1)
bn, bm = bend(mix if SAB else nat), bend(mix)
block('010 the flow is not a geodesic equation in the mixture coordinates', bn < 1e-6 < 1e-2 < bm and step[-1] < step[0] / 100,
      f'bend of the path: natural coordinates {bn:.1e}, mixture coordinates {bm:.4f}' if bn > 1e-6 else
      f'bend of the path: natural coordinates below 1e-6, mixture coordinates {bm:.4f}',
      f'speed at the end over speed at the start: {step[-1] / step[0]:.4f} (a geodesic keeps its speed)')

M, Sg = flow(0.5 if SAB else 0.0, 1.0)
M2, S2 = flow(0.0, 1.0, beta=0.5, T=40.0, n=20000)
block('010 a memory that starts at the truth does not drift, so nothing is forgotten', np.abs(M).max() < 1e-12 and np.abs(Sg - 1).max() < 1e-12 and abs(S2[-1] ** 2 - 0.5) < 1e-6,
      f'started at q = p, without the entropy term: largest movement {max(np.abs(M).max(), np.abs(Sg - 1).max()):.4f}',
      f'with "+ beta H", beta = 0.5: the variance falls from 1 to {S2[-1] ** 2:.4f}. The plus sign punishes entropy; the',
      'Helmholtz free energy it names has a minus sign there')


def ent_prod(m, s):
    q = N(m, s); dq = -(x - m) / s ** 2; dr = dq + x
    return (q * dq * dr).sum() * dx, (q * dr * dr).sum() * dx


e1, e2 = ent_prod(5.0, 1.0), ent_prod(0.0, 2.0)
if SAB:
    e1 = e1[::-1]
block('010 its entropy production is zero far from the truth, and can be negative', abs(e1[0]) < 1e-9 and e1[1] > 24 and e2[0] < -0.7 and e2[1] > 0,
      f'memory N(5, 1), world N(0, 1): the note\'s formula {abs(round(e1[0], 4)):.4f}, the standard one {e1[1]:.4f}',
      f'memory N(0, 4), world N(0, 1): the note\'s formula {e2[0]:.4f}, the standard one {e2[1]:.4f}')


# ---------------------------------------------------------------- note 016
def rand_rho(d=2):
    g = rng.standard_normal((d, d)) + 1j * rng.standard_normal((d, d)); m = g @ g.conj().T; return m / np.trace(m).real


def sq(m):
    w, u_ = np.linalg.eigh(m); return (u_ * np.sqrt(np.clip(w, 0, None))) @ u_.conj().T


def bures2(a_, b_):
    s_ = sq(a_); return 2 - 2 * np.sqrt(np.clip(np.linalg.eigvalsh(s_ @ b_ @ s_), 0, None)).sum()


def haar():
    g = rng.standard_normal((2, 2)) + 1j * rng.standard_normal((2, 2)); q_, r_ = np.linalg.qr(g); return q_ * (np.diag(r_) / np.abs(np.diag(r_)))


ok_b = ok_d = ok_n = 0; trials = 1000
for _ in range(trials):
    A, B, U = rand_rho(), rand_rho(), haar()
    if SAB:
        U = U @ np.diag([1, 0.5])
    A1, B1 = U @ A @ U.conj().T, U @ B @ U.conj().T
    ok_b += abs(bures2(A1, B1) - bures2(A, B)) < 1e-7
    ok_d += abs(np.trace(A1 @ B1).real - np.trace(A @ B).real) < 1e-9
    G = U @ np.diag([1, 0.5]); A2, B2 = G @ A @ G.conj().T, G @ B @ G.conj().T
    A2, B2 = A2 / np.trace(A2).real, B2 / np.trace(B2).real
    ok_n += abs(bures2(A2, B2) - bures2(A, B)) < 1e-7
block('016 "24/24 Clifford elements preserve D_B" is true of every unitary, and of the plain dot product', ok_b == trials and ok_d == trials and ok_n == 0,
      f'random unitaries that keep the Bures distance: {ok_b} of {trials}',
      f'random unitaries that keep the plain dot product Tr(rho sigma): {ok_d} of {trials}',
      f'control, squeezed so that they are not unitary: {ok_n} of {trials}')


# ---------------------------------------------------------------- note 020
def w2(m1, s1, m2, s2, n=200001):
    t = (np.arange(n) + 0.5) / n
    from statistics import NormalDist
    grid = np.linspace(-9, 9, 40001); cdf = np.cumsum(np.exp(-grid ** 2 / 2)); cdf = (cdf - 0.5 * np.exp(-grid ** 2 / 2)) / cdf[-1]
    z = np.interp(t, cdf, grid); return np.sqrt(np.mean((m1 + s1 * z - m2 - s2 * z) ** 2))


def fr_len(d, s, n=200001):
    """length of the semicircle joining (0, s) and (d, s): the shortest Fisher-Rao path between N(0, s^2) and N(d, s^2)"""
    c = d / np.sqrt(8); R = np.hypot(c, s); t0 = np.arctan2(s, c); t = np.linspace(t0, np.pi - t0, n)
    mu, sg = np.sqrt(2) * R * np.cos(t), R * np.sin(t)
    return np.sum(np.sqrt((np.diff(mu) ** 2 + 2 * np.diff(sg) ** 2)) / ((sg[1:] + sg[:-1]) / 2))


rows = []; good = True
for d, s in ((2, 1), (2, 2), (1, 0.5), (2, 4)):
    if SAB:
        s = 1; d = 0.001
    W, G, F = w2(0, s, d, s), d / s, fr_len(d, s)
    good &= abs(W - d) < 1e-6 and abs(F - np.sqrt(2) * np.arccosh(1 + d * d / (4 * s * s))) < 1e-6
    rows.append((d, s, W, G, F))
differ = [abs(w - f) > 0.05 for _, _, w, _, f in rows]
flip = (rows[2][2] < rows[3][2]) and (rows[2][4] > rows[3][4])
block('020 the two distances are not identical when only the mean moves', good and all(differ) and flip,
      *[f'mean moves by {d:g}, spread {s:g}: Wasserstein {w:.4f}, |move|/spread {g:.4f}, Fisher-Rao {f:.4f}' for d, s, w, g, f in rows],
      'the last two lines swap places between the two distances, so a pure shift can tell them apart')

# ---------------------------------------------------------------- notes 029 and 045
neg = 0; low = np.inf; T2 = 2000
for _ in range(T2):
    n_, k = 8, 4; W_ = rng.standard_normal((n_, k)); th = rng.standard_normal(k)
    pr = np.exp(W_ @ th - (W_ @ th).max()); pr /= pr.sum(); sc = W_ - pr @ W_
    g = (sc * pr[:, None]).T @ sc
    if SAB:
        g = g - 0.5 * np.trace(g) * np.eye(k)
    e = np.linalg.eigvalsh(g)[0]; neg += e < -1e-12; low = min(low, e / np.trace(g))
block('029 / 045 a Fisher metric has no light-like or time-like directions', neg == 0,
      f'random models with four parameters: {T2}, with a negative direction: {neg}',
      'g(v, v) is the mean of a square, so zero length needs a parameter that changes nothing')

# ---------------------------------------------------------------- note 032 and volume 1
R0 = 2.0; k3, k2 = [], []
for n in (50, 100, 200, 400):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); h = R0 * np.c_[np.cos(t), np.sin(t)]
    d1 = np.roll(h, -1, 0) - h; d2 = np.roll(h, -1, 0) - 2 * h + np.roll(h, 1, 0)
    l1, l2 = np.linalg.norm(d1, axis=1).mean(), np.linalg.norm(d2, axis=1).mean()
    k3.append(l2 / l1 ** (2 if SAB else 3)); k2.append(l2 / l1 ** 2)
block('032 / volume 1 the step formula for curvature has the wrong power', k3[-1] / k3[0] > 7 and max(abs(np.array(k2) - 1 / R0)) < 1e-9,
      'a circle of radius 2 has curvature 0.5000 however finely it is walked. Steps 50, 100, 200, 400:',
      'power 3, as written:   ' + ', '.join(f'{v_:.4f}' for v_ in k3),
      'power 2:               ' + ', '.join(f'{v_:.4f}' for v_ in k2))

# ---------------------------------------------------------------- note 027, restored formulas
h2 = lambda y: 0.0 if y in (0, 1) else -y * np.log2(y) - (1 - y) * np.log2(1 - y)
worst = 0
for c in (0.1, 0.5, 0.8, 0.95):
    s0_, s1_ = np.array([1, 0.0]), np.array([c, np.sqrt(1 - c * c)])
    ev = np.linalg.eigvalsh((np.outer(s0_, s0_) + np.outer(s1_, s1_)) / 2); chi = h2(ev[0])
    best = 0
    for t in np.linspace(0, np.pi, 20001):
        w_ = np.array([np.cos(t), np.sin(t)]); a_, b_ = (w_ @ s0_) ** 2, (w_ @ s1_) ** 2
        best = max(best, h2((a_ + b_) / 2) - (h2(min(a_, 1)) + h2(min(b_, 1))) / 2)
    want_chi = h2((1 - c) / 2); want_acc = 1 - h2((1 - np.sqrt(1 - c * c)) / 2) + (0.01 if SAB else 0)
    worst = max(worst, abs(chi - want_chi), abs(best - want_acc)); assert chi >= best
y = 0.0; steps = 0; dI, chi_s, th = 2.0, 0.001, 0.9
while y < th * dI:
    y += chi_s * (1 - y / dI); steps += 1
block('027 the formulas put back fit an independent calculation', worst < 1e-6 and abs(steps * chi_s / dI - np.log(1 / (1 - th))) < 2e-3,
      'chi and the best measurement for overlaps 0.1, 0.5, 0.8, 0.95: ' + ('all within 1e-6' if worst < 1e-6 else f'off by {worst:.3f}'),
      f'steps to close 90% of the gap: {steps}, times chi/gap = {steps * chi_s / dI:.4f}; ln(1/(1 - 0.9)) = {np.log(10):.4f}')

# ---------------------------------------------------------------- figure named in notes 022 and 023
beta = lambda g_, h_: (-g_ + g_ ** 3 - 0.3 * g_ * h_, -2 * h_ + g_ ** 2)
gs = np.sqrt(1 / 0.85); hs = gs ** 2 / 2
if SAB:
    gs, hs = 1.0, 0.0
J = np.array([[-1 + 3 * gs ** 2 - 0.3 * hs, -0.3 * gs], [2 * gs, -2]]); ev = np.sort(np.linalg.eigvals(J).real)
block('figure renormalization_flow.png: its two critical points are not fixed points', np.hypot(*beta(gs, hs)) < 1e-12 and ev[0] < 0 < ev[1],
      f'flow at the marked point (1, 0): ({beta(1, 0)[0]:.4f}, {beta(1, 0)[1]:.4f}), so it moves',
      f'flow at ({gs:.4f}, {hs:.4f}): {"zero" if np.hypot(*beta(gs, hs)) < 1e-12 else "not zero"}, eigenvalues {ev[0]:.4f} and {ev[1]:.4f}: a saddle')

# ---------------------------------------------------------------- WHITEPAPER.md, section 2
p_, q_ = np.array([0.9, 0.1]), np.array([0.1, 0.9])
hell = np.sqrt(((np.sqrt(p_) - np.sqrt(q_)) ** 2).sum()); arc = 2 * np.arccos(np.sqrt(p_ * q_).sum())
t = np.linspace(0, 1, 200001); a0, a1 = np.arcsin(np.sqrt(p_[0])), np.arcsin(np.sqrt(q_[0])); path = np.sin(a0 + t * (a1 - a0)) ** 2
walked = np.sum(np.abs(np.diff(path)) / np.sqrt(((path[1:] + path[:-1]) / 2) * (1 - (path[1:] + path[:-1]) / 2)))
if SAB:
    hell = arc
block('WHITEPAPER 2 the geodesic distance is not the Hellinger distance', abs(walked - arc) < 1e-6 and abs(walked - hell) > 0.5,
      f'from (0.9, 0.1) to (0.1, 0.9): Hellinger {hell:.4f}, 2 arccos {arc:.4f}, path measured step by step {walked:.4f}')

# ---------------------------------------------------------------- notes/note048 (Grok manifesto)
cosv = lambda v_, w_: v_ @ w_ / (np.linalg.norm(v_) * np.linalg.norm(w_))
low_marks = np.array([0.2] * 5) if not SAB else np.array([1, 1, 1, 1, 0.2])
sc_ = cosv(np.ones(5), low_marks)
block('notes/048 the "alignment check" gives 1.0 for the lowest marks too', abs(sc_ - 1) < 1e-9,
      f'five marks of 1.0 against five marks of {"0.2" if not SAB else "1, 1, 1, 1 and 0.2"}: alignment {sc_:.4f}',
      'both lists of marks are typed into the script, so it never looks at anything Grok said or did')

bad = [n for n, o in RES if not o]
print(f'\n{len(RES) - len(bad)} of {len(RES)} blocks pass')
if SAB:
    print('planted faults missed:', len(RES) - len(bad))
sys.exit(1 if bad else 0)
