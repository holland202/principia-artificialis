#!/usr/bin/env python3
"""RECHECK-004: formulas and readings in the whitepapers that do not hold.

Every block computes what the paper says and what holds, and prints both. A block passes when the paper's version
misses and the corrected version fits. `--sabotage` plants one fault per block; every block must then fail.
Usage: python experiments/recheck_004/recheck.py [--sabotage]     needs numpy only, a few seconds
"""
import os
import re
import sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAB = '--sabotage' in sys.argv[1:]
rng = np.random.default_rng(20261230)
RES = []


def block(name, ok, *lines):
    RES.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    for l in lines:
        print('       ' + l)


# ---------------------------------------------------------------- Cognitive Coherence Operator (volume III, main framework)
def spread(p, trace=False):
    v = np.asarray(p) * (1 - np.asarray(p)); return v.sum() if trace else np.sqrt((v * v).sum())


N = [2, 3, 10, 1000]; even = [spread(np.ones(n) / n, SAB) for n in N]; tr = [spread(np.ones(n) / n, True) for n in N]; sure = spread([.9, .1], SAB)
block('volume III: the norm of rho - rho^2 calls the most divided state organized', even[-1] < sure < even[0] and tr == sorted(tr),
      'undecided between ' + ', '.join(map(str, N)) + ' hypotheses, all equally likely: norm ' + ', '.join(f'{v:.4f}' for v in even),
      f'90% sure of one of two: norm {sure:.4f}, more than for 1000 undecided ones',
      'the trace of the same operator orders them rightly: ' + ', '.join(f'{v:.4f}' for v in tr) + f' and {spread([.9, .1], True):.4f}')

# ---------------------------------------------------------------- Memory Tension Tensor and memory metric (volume II, main framework)
n = 5; p = rng.dirichlet(np.ones(n) * 3); H = lambda q: -(q * np.log(q)).sum() - (1 - q.sum()) * np.log(1 - q.sum())
if SAB:
    H = lambda q: (q ** 2).sum()
q0 = p[:-1]; F = np.diag(1 / q0) + 1 / p[-1]; e = 1e-4 * np.eye(n - 1); hess = np.array([[(H(q0 + e[i] + e[j]) - H(q0 + e[i] - e[j]) - H(q0 - e[i] + e[j]) + H(q0 - e[i] - e[j])) / 4e-8 for j in range(n - 1)] for i in range(n - 1)])
off = np.abs(hess + F).max() / np.abs(F).max(); lam = [.5, 1, 1.5]; low = [np.linalg.eigvalsh(F - l * F)[[0, -1]] for l in lam]
block('volume II: for a probability distribution the bend of the entropy is the Fisher information with a minus sign', off < 1e-4,
      f'the two agree to {"four" if off < 1e-4 else "no"} places; so in T = Hess H - a Ric + b F the first and the last term are one, (b - 1) F',
      'and g = F + l Hess H has eigenvalues ' + '; '.join(f'{lo:+.2f} to {hi:+.2f} for l = {l}' for l, (lo, hi) in zip(lam, low)) + ': no metric from l = 1 on')

# ---------------------------------------------------------------- Reasoning Curvature Tensor (volume I, foundations)
d = 4; A = rng.normal(size=(d,) * 4); R = A - A.transpose(1, 0, 2, 3); R = R - R.transpose(0, 1, 3, 2); R = R + R.transpose(2, 3, 0, 1)
S = rng.normal(size=(d,) * 4); S = S + S.transpose(1, 0, 2, 3) if not SAB else S; C = R + .7 * S; back = (C - C.transpose(1, 0, 2, 3)) / 2
block('volume I: the two halves of the Reasoning Curvature Tensor never meet', np.abs(back - R).max() < 1e-12 and abs((C ** 2).sum() - (R ** 2).sum() - .49 * (S ** 2).sum()) < 1e-9,
      'R changes sign when i and j are swapped, the second derivative does not. So the sum can be taken apart again:',
      f'half of C(ijkl) - C(jikl) gives R back{"" if np.abs(back - R).max() < 1e-12 else ", but not here"}; size^2 {(C ** 2).sum():.4f} = {(R ** 2).sum():.4f} + {.49 * (S ** 2).sum():.4f}, no shared part')

# ---------------------------------------------------------------- volume_i_foundations 5.2, 5.1
q, r = rng.dirichlet(np.ones(6)), rng.dirichlet(np.ones(6)); left = (q * (np.log(q) - np.log(r))).sum(); kl = (q * np.log(q / r)).sum(); ent = -(q * np.log(q)).sum() * (0 if SAB else 1)
block('volume I (draft) 5.2: the free energy takes the entropy off twice', abs(left - kl) < 1e-12 and abs(left - (kl - ent)) > .1,
      f'E[log q - log p] = {left:.4f}; KL = {kl:.4f}; KL - entropy, as written, = {kl - ent:.4f}')
s = .5 if SAB else 2.0; x = np.linspace(-40, 40, 400001); qx = np.exp(-x * x / (2 * s * s)); qx /= qx.sum(); dq, dr = -x / s ** 2, -x / s ** 2 + x; said, right = (qx * dq * dr).sum(), (qx * dr * dr).sum()
block('volume I (draft) 5.1: the entropy production can be negative as written', said < -.1 and right > 0,
      f'belief twice as wide as the truth: as written {said:+.4f}, with grad log(q/p) in both places {right:+.4f}')

# ---------------------------------------------------------------- volume_i_foundations 3.2, 4.2, 6.1
def curvature(sig, bump=0.0):
    """Gauss curvature of E dmu^2 + G dsigma^2, from the metric by finite differences"""
    E, G = (lambda t: 1 / t ** 2 + bump * t), (lambda t: 2 / t ** 2); h = 1e-4; w = lambda t: np.sqrt(E(t) * G(t)); f = lambda t: (E(t + h) - E(t - h)) / (2 * h) / w(t)
    return -(f(sig + h) - f(sig - h)) / (2 * h) / (2 * w(sig))


ks = [curvature(v, .3 if SAB else 0) for v in (.2, 1, 5)]
block('volume I (draft) 3.2: the Gaussian family has no regions of extreme curvature', max(abs(k + .5) for k in ks) < 1e-4,
      'curvature at spread 0.2, 1 and 5: ' + ', '.join(f'{k:.4f}' for k in ks) + '. It is the same everywhere')
dist = lambda a, b: np.sqrt(2) * np.arccosh(1 + ((a[0] - b[0]) ** 2 / 2 + (a[1] - b[1]) ** 2) / (2 * a[1] * b[1])); pts = np.stack([rng.normal(0, 2, (3, 20000)), np.exp(rng.normal(0, 1, (3, 20000)))]); a, b, c = pts[:, 0], pts[:, 1], pts[:, 2]
extra = dist(a, c) + dist(c, b) - dist(a, b) * (1.5 if SAB else 1)
block('volume I (draft) 4.2: a stop on the way never shortens the way', extra.min() > -1e-9,
      f'20000 random starts, stops and ends: the way over the stop is longer by {extra.min():.4f} to {extra.max():.4f}, never shorter')


def psd(M, g=np.sqrt): v, U = np.linalg.eigh(M); return (U * g(np.clip(v, 0, None))) @ U.conj().T


B = rng.normal(size=(3, 3)) + 1j * rng.normal(size=(3, 3)); rho = B @ B.conj().T; rho /= np.trace(rho).real; K = rng.normal(size=(3, 3)); K = K + K.T; v, U = np.linalg.eigh(rho)
D = -1j * (K @ rho - rho @ K); L = U @ (2 * (U.conj().T @ D @ U) / (v[:, None] + v[None])) @ U.conj().T; qfi = np.trace(rho @ L @ L).real; t = 1e-3; w, Y = np.linalg.eigh(K); G = (Y * np.exp(-1j * t * w)) @ Y.conj().T; r2 = G @ rho @ G.conj().T
h = psd(rho); fid = np.sqrt(np.clip(np.linalg.eigvalsh(h @ r2 @ h), 0, None)).sum(); bures = 2 * (1 - fid) / t ** 2 * (4 if SAB else 1)
block('volume I (draft) 6.1: the formula given for the Bures metric is four times too large', abs(qfi / bures - 4) < 1e-2,
      f'a random mixed state, turned a little: formula {qfi:.4f}, squared Bures distance over step squared {bures:.4f}, ratio {qfi / bures:.3f}')

# ---------------------------------------------------------------- volume1 sections 4 and 5
def total(path, T, fixed=False, m=200001):
    s = np.linspace(0, T, m); P = path(s); dt = s[1]; vel = np.gradient(P, dt, axis=1, edge_order=2); acc = np.gradient(vel, dt, axis=1, edge_order=2); sp = np.sqrt((vel ** 2).sum(0)) + 1e-300
    val = np.abs(vel[0] * acc[1] - vel[1] * acc[0]) / sp ** 2 if fixed else np.sqrt((acc ** 2).sum(0)); return ((val[1:-2] + val[2:-1]) / 2).sum() * dt


line = lambda s: np.stack([(s + .1) ** 2 if not SAB else s, 0 * s]); ring = lambda k: (lambda s: np.stack([np.cos(k * s), np.sin(k * s)]))
o = [total(line, 1), total(ring(1), 2 * np.pi), total(ring(.5), 4 * np.pi)]; f = [total(line, 1, True), total(ring(1), 2 * np.pi, True), total(ring(.5), 4 * np.pi, True)]
block('volume 1, section 4: the integrated curvature measures speed as well as bend', o[0] > 1 and abs(o[1] / o[2] - 2) < 1e-3 and f[0] < 1e-6 and abs(f[1] - f[2]) < 1e-3,
      f'a straight line walked faster and faster: {o[0]:.4f}; a circle: {o[1]:.4f}, the same circle at half the speed: {o[2]:.4f}',
      f'with the sideways part over the speed instead: {f[0]:.4f}, {f[1]:.4f} and {f[2]:.4f}')
sc = rng.normal(size=20); al = np.linspace(0, 8, 801); Z = np.exp(np.outer(al, sc - sc.max())); Z /= Z.sum(1, keepdims=True); en = -(Z * np.log(np.maximum(Z, 1e-300))).sum(1); inner = []
for lb, bi in ((1, .5), (1, .9), (1, 1.5), (.2, 1)):
    fr = lb * (np.log(20) - en) + bi * en + (en - 1.5) ** 2 * SAB; k = int(fr.argmin()); inner.append(0 < k < len(al) - 1)
block('volume 1, section 5: with an even prior this free energy has no best focus in the middle', not any(inner),
      'F = l log n + (1/b - l) S, so it rises or falls with the entropy alone: lowest at no focus or at full focus for all 4 weightings tried')

# ---------------------------------------------------------------- volume II, reference implementation
text = open(os.path.join(ROOT, 'whitepapers', 'VOLUME_II_DIFFERENTIAL_GEOMETRY_OF_MEMORY.md'), encoding='utf-8').read(); code = re.search(r'```python\n(.*?)```', text, re.S).group(1); space = {}
if SAB:
    space = {'hessian': lambda v: np.eye(2), 'alpha': 1, 'beta': 1, 'np': np}
exec(code, space); m = space['MemoryState'](); m.entropy = m.ricci = m.fisher = np.eye(2); miss = []
for _ in range(9):
    try: m.crystallization(); break
    except NameError as err: miss.append(err.name); space[err.name] = {'np': np, 'hessian': lambda v: v}.get(err.name, 1.0)
block('volume II, section 8: the reference implementation does not run', len(miss) == 4, 'names it uses and never defines: ' + (', '.join(miss) or 'none'))

bad = [n for n, o in RES if not o]
print(f'\n{len(RES) - len(bad)} of {len(RES)} blocks pass')
if SAB:
    print('planted faults missed:', len(RES) - len(bad))
sys.exit(1 if bad else 0)
