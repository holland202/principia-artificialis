#!/usr/bin/env python3
"""RECHECK-005: the archived volumes IV to XV and the two legacy notes, against plain mathematics and their own programs.

The reference programs are read out of the archived files and run as they stand; the archive itself is not changed.
Every block sets what a volume says beside what comes out. A block passes when the volume's version misses.
`--sabotage` plants one fault per block, mostly a case in which the volume would be right; every block must then fail.
Usage: python experiments/recheck_005/recheck.py [--sabotage]     needs numpy and scipy, about ten seconds
"""
import contextlib
import io
import os
import re
import subprocess
import sys
import types
from concurrent.futures import ThreadPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAB = '--sabotage' in sys.argv[1:]
VOLUMES = 'IV V VI VII VIII IX X XI XII XIII XIV XV'.split()
RES = []


def block(name, ok, *lines):
    RES.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    for line in lines:
        print('       ' + line)


def code(volume):
    text = open(os.path.join(ROOT, 'whitepapers', 'archive', f'2026_drive_historical_volume_{volume}.md'), encoding='utf-8').read()
    return re.search(r'```python\n(.*?)```', text, re.S).group(1)


# the three small repairs that let volumes XIV and XV start; used only where a block says so
def repaired(volume):
    s = code(volume)
    if volume == 'XIV':
        s = re.sub(r'self\.rng\.randn\(\*(\w+)\.shape\)', r'self.rng.standard_normal(\1.shape)', s)
        s = re.sub(r'self\.rng\.randn\(([^()]*)\)', r'self.rng.standard_normal((\1,))', s)
    if volume == 'XV':
        s = s.replace('import Callable, Tuple, List, Dict', 'import Callable, Tuple, List, Dict, Optional').replace('U.beta + dbeta * dt', 'U.beta + dU.beta * dt')
    return s


def load(volume, source=code):
    m = types.ModuleType('volume_' + volume); sys.modules[m.__name__] = m
    exec(compile(source(volume), m.__name__, 'exec'), m.__dict__)
    return m


def run(volume, source=code):
    p = subprocess.run([sys.executable, '-c', source(volume)], capture_output=True, text=True, timeout=300)
    return p.returncode, (p.stderr.strip().splitlines() or [''])[-1].split(' Did you')[0]


# ---------------------------------------------------------------- do the programs run?
with ThreadPoolExecutor(4) as ex:
    first = dict(zip(VOLUMES, ex.map(lambda v: run(v, repaired if SAB else code), VOLUMES)))
    second = dict(zip(('XIV', 'XV'), ex.map(lambda v: run(v, repaired), ('XIV', 'XV'))))
stopped = [v for v in VOLUMES if first[v][0]]
block('all volumes: two of the twelve reference programs stop with an error', stopped == ['XIV', 'XV'] and not any(rc for rc, _ in second.values()),
      *(f'volume {v}: {first[v][1]}' for v in stopped), 'with the random call, one import and one name repaired, ' + ('both run' if not any(rc for rc, _ in second.values()) else 'they still stop'))

# ---------------------------------------------------------------- IV
iv = load('IV'); a, b = np.random.default_rng(1).normal(size=(20, 16)), np.ones((20, 16)); out = []
for i, states in enumerate((a, b)):
    np.random.seed(7 + (i if SAB else 0)); out.append(iv.TopologicalReasoning().analyze_trajectory(states)['topological_entropy'])
block('IV: the "topological entropy" of the program never looks at the states', out[0] == out[1],
      f'twenty scattered states: {out[0]:.4f}; twenty identical states: {out[1]:.4f} (same seed). The diagram is drawn from a random generator, marked "placeholder"')


def rips(points, eps):
    d = np.linalg.norm(points[:, None] - points[None], axis=2); n = len(points); E = [(i, j) for i in range(n) for j in range(i + 1, n)]; T = [(i, j, k) for i, j in E for k in range(j + 1, n)]
    d1 = np.array([[(v == j) - (v == i) if d[i, j] <= eps else 0 for i, j in E] for v in range(n)], float)
    d2 = np.array([[((e == (i, j)) - (e == (i, k)) + (e == (j, k))) if max(d[i, j], d[i, k], d[j, k]) <= eps else 0 for i, j, k in T] for e in E], float)
    here = np.array([d[i, j] <= eps for i, j in E]); _, s, vt = np.linalg.svd(np.vstack([d1, np.diag(1.0 * ~here)])); r = (s > 1e-9).sum(); return vt[r:].T, d2


rank = lambda m: 0 if m.size == 0 else np.linalg.matrix_rank(m, tol=1e-9)
square = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float); (Za, Ba), (Zb, Bb) = rips(square, 1.05), rips(square, 1.2 if not SAB else 1.5)
written = rank(np.hstack([Ba, Zb, Za])) - rank(np.hstack([Ba, Zb])); right = rank(np.hstack([Bb, Za])) - rank(Bb)
block('IV, definition 2.1: persistent homology as written is always zero', written == 0 and right == 1,
      f'the loop of a square, alive from 1 to 1.41: Z(a) / (B(a) + Z(b)) has dimension {written}, because Z(a) lies in Z(b). With B(b) in place of the lower part: {right}')

# ---------------------------------------------------------------- V
v = load('V'); t = 3.0; start = 1.0 if SAB else -1.0; J = np.cosh(t) + start * np.sinh(t); bound = np.cosh(t) + abs(start) * np.sinh(t)
block('V, theorem 4.1: geodesics in negative curvature need not part', abs(J) < bound - 1e-9,
      f'curvature -1, |J(0)| = |J\'(0)| = 1, pointing at each other: |J(3)| = {abs(J):.4f}, the theorem promises at least {bound:.4f}. The bound needs J\'(0) not to point inwards')
sphere = (lambda x: np.diag([1.0, np.sin(x[0]) ** 2])) if not SAB else (lambda x: np.eye(2)); M = v.RiemannianManifold(sphere); x = np.array([1.0, .3]); G = M.christoffel(x)
true = np.zeros((2, 2, 2)); true[0, 1, 1] = -np.sin(1) * np.cos(1); true[1, 0, 1] = true[1, 1, 0] = 1 / np.tan(1); true *= not SAB
_, path = M.geodesic(np.array([np.pi / 2, 0.0]), np.array([.5, 1.0]), (0.0, 3.0)); X = np.c_[np.sin(path[:, 0]) * np.cos(path[:, 1]), np.sin(path[:, 0]) * np.sin(path[:, 1]), np.cos(path[:, 0])]
normal = np.cross([1, 0, 0], [0, 1, -.5]); off = np.degrees(np.arcsin(np.abs(X @ (normal / np.linalg.norm(normal))).max()))
flat = v.RiemannianManifold((lambda x: np.diag([1.0, x[0] ** 2])) if not SAB else (lambda x: np.eye(2))).curvature_proxy(x, np.array([1.0, 0]), np.array([0, 1.0]))
block('V, program: its geodesics are not geodesics, and its curvature is not curvature', np.abs(G - true).max() > .1 and off > 5 and abs(flat) > .1,
      f'on a sphere it finds no Christoffel symbol at all (largest {np.abs(G).max():.4f}, should be {np.abs(true).max():.4f}), because only the derivative in the last direction survives the loop',
      f'its shortest path leaves the great circle by up to {off:.1f} degrees; for the flat plane in polar coordinates it reports a curvature of {flat:.4f} instead of 0')

# ---------------------------------------------------------------- VI
time = np.linspace(0, 5, 501); H = U = .1 * np.exp(-time); P = 1 - np.exp(-time); V = H + U + (P if not SAB else 1 - P)
block('VI, theorem 2.2: the Lyapunov function grows when the constraints are met better and better', (np.diff(V) > 0).all(),
      f'entropy and uncertainty fall, constraint satisfaction rises, as the theorem asks: V goes from {V[0]:.4f} to {V[-1]:.4f}. With 1 - Pi in place of Pi it falls')

# ---------------------------------------------------------------- VII
vii = load('VII'); A = np.array([[-.5, .2], [-.1, -.3]]); cbf = vii.ControlBarrierFunction(lambda S: 1 - np.linalg.norm(S), lambda S: -S / (np.linalg.norm(S) + 1e-8), lambda S: A @ S, lambda S: np.eye(2))
S, push = np.array([.8, 0.0]), np.array([1.5 if not SAB else .5, 0.0]); before, after = cbf.cbf_condition(S, push), cbf.cbf_condition(S, cbf.safe_control(S, push)); far = {}


def exact(S, u):
    g = cbf.grad_h(S); c = cbf.cbf_condition(S, u); return u if c >= 0 or g @ g < 1e-12 else u - c * g / (g @ g)


for name, rule in (('program', cbf.safe_control), ('exact', exact)):
    S = np.zeros(2); far[name] = 0
    for _ in range(2000):
        S = S + .01 * (A @ S + rule(S, np.array([3.0 if not SAB else .3, 0.0]))); far[name] = max(far[name], np.linalg.norm(S))
block('VII, program: the safety filter hands back unsafe controls', after < -1e-6 and far['program'] > 1.01 and far['exact'] < 1.001,
      f'its own condition must be at least 0. Before the filter {before:.4f}, after it {after:.4f}: 100 steps of one percent leave {after / before if before else 0:.3f} of the violation',
      f'pushed outwards for 2000 steps, the state gets {far["program"]:.4f} from the centre of a safe ball of radius 1. With the exact correction it stays within {far["exact"]:.4f}')

# ---------------------------------------------------------------- VIII
viii = load('VIII'); angle = np.linspace(0, 2 * np.pi, 400, endpoint=False)[:, None]; K = viii.KoopmanOperator([lambda s, k=k, f=f: f(k * s[0]) for k in (1, 2) for f in (np.cos, np.sin)]); K.fit(angle, angle + 1.0 if not SAB else np.sin(angle) * .5)
size = np.abs(K.eigenvalues); lump = 1 + np.cos(angle[:, 0]); left = np.ptp(1 + np.cos(angle[:, 0] - 1000.0)) / np.ptp(lump)
block('VIII: definition 2.1 and theorem 4.1 exclude each other', np.abs(size - 1).max() < 1e-9 and left > .99,
      f'a flow that keeps the measure has a unitary operator. Rotating a circle: all eigenvalues have size {size.min():.4f} to {size.max():.4f}, so there is no gap',
      f'and after 1000 steps {left:.4f} of the unevenness is left. A gap below 1 needs a flow that is not reversible, or noise')
pts = np.zeros((200, 3)); pts[0] = [1.0, .5, 0.0]  # the volume's own example, its dynamics and its six observables
for k in range(1, 200):
    p = pts[k - 1]; pts[k] = [.9 * p[0] + .1 * np.sin(p[1]), .8 * p[1] + .2 * p[0], .95 * p[2] + .05 * (p[0] + p[1])]
K = viii.KoopmanOperator([lambda s: s[0], lambda s: s[1], lambda s: s[2], lambda s: s[0] ** 2, lambda s: s[0] * s[1], lambda s: np.sin(s[0])]); K.fit(pts[:-1], pts[1:])
if SAB:
    K.eigenvalues = K.eigenvalues[np.argsort(-np.abs(K.eigenvalues))]
told, sizes = K.spectral_analysis()['spectral_gap'], np.sort(np.abs(K.eigenvalues))[::-1]
block('VIII, program: the spectral gap of its own example is not the gap', told < 1e-4 < 1e-3 < 1 - sizes[1],
      f'it reports {told:.4f}. The two largest eigenvalues are {sizes[0]:.4f} and {sizes[1]:.4f}, so one minus the second is {1 - sizes[1]:.4f}. It leaves out whichever comes first, not the largest')

# ---------------------------------------------------------------- IX
ix = load('IX'); s = np.linspace(0, 2, 201)
if SAB:
    line, field = np.c_[np.cos(s), np.sin(s)], lambda p: np.c_[-p[:, 1], p[:, 0]]
else:
    line, field = np.c_[1 + s, 0 * s], lambda p: p
Q = (np.gradient(line, s, axis=0, edge_order=2) * field(line)).sum(1)
block('IX, theorem 3.1: a symmetry of the constraints alone conserves nothing', np.ptp(Q) > .1,
      f'the constraint y / x = 0 does not change under scaling, but along its geodesic Q goes from {Q[0]:.4f} to {Q[-1]:.4f}. The symmetry must keep the metric as well, as a rotation does')
ring = ix.ConstraintField([lambda S: S @ S - 1], [lambda S: 2 * S]) if not SAB else ix.ConstraintField([lambda S: S[1]], [lambda S: np.array([0.0, 1.0])])
eye = lambda S: np.eye(2); start, speed = (np.array([1.0, 0]), np.array([0, 1.0])) if not SAB else (np.array([1.0, 0]), np.array([1.0, 0]))
_, tr = ix.ConstrainedGeodesic(ring, eye, eye).integrate(start, speed, 10.0); went = np.linalg.norm(np.diff(tr, axis=0), axis=1).sum()
block('IX, program: its geodesic on a circle runs into a dead end', went < 9,
      f'at speed 1 for 10 seconds it should go 10.0 round the circle. It goes {went:.3f}, a quarter turn, and stops: the constraint force has no speed in it and is 0 on the constraint')
ineq = [lambda S: .5 - S[0], lambda S: S[1] - 1.0]; grads = [lambda S: np.array([-1.0, 0, 0]), lambda S: np.array([0, 1.0, 0])]; loss = lambda S: ((S - np.array([1.0, .5, 0])) ** 2).sum()
cf = ix.ConstraintField(ineq if not SAB else [lambda S, f=f: max(f(S), 0.0) for f in ineq], grads); got = ix.AlignmentOptimizer(loss, cf, mu=100.0).optimize(np.zeros(3)); best = np.array([1.0, .5, 0])
block('IX, example: it treats "at least" and "at most" as "exactly"', loss(got) > .1 and all(f(best) <= 0 for f in ineq),
      f'asked for S0 >= 0.5 and S1 <= 1, it returns ({got[0]:.3f}, {got[1]:.3f}, {abs(got[2]):.3f}) with a loss of {loss(got):.4f}. (1, 0.5, 0) meets both conditions with a loss of 0')

# ---------------------------------------------------------------- X
x_ = load('X'); mu = np.array([.7, 1.5, .3, .9, .8, .5, 0, 0, 0, 0]); cov = np.diag([.05, .1, .03, .05, .08, .1, .2, .2, .2, .2]); mon = x_.DiagnosticMonitor(mu, cov); perfect = mon.health_score(x_.DiagnosticState(*mu)) * (2 if SAB else 1)
block('X: a perfectly healthy state is ORANGE', mon.alert_level(perfect) == 'ORANGE',
      f'no residual at all gives a health of {perfect:.4f}, the most the formula can give. GREEN starts above 0.8 and YELLOW above 0.5, so neither can ever show. ORANGE means: lower the temperature, shorten the horizon')
r = np.random.default_rng(5); z = r.normal(size=(4000, 10)); sick = z.copy(); sick[:, 0] += 8; sd = np.sqrt(np.diag(cov)); mon.threshold = 15.0 if not SAB else np.sqrt(18.307)
alarm = [np.mean([mon.is_anomaly(mu + sd * row) for row in w]) for w in (z, sick)]; rule = [np.mean((w ** 2).sum(1) > 18.307) for w in (z, sick)]
block('X, theorem 2.1: the alarm compares a distance with a limit for squared distances', alarm[1] < .01 and rule[1] > .99,
      f'one reading 8 deviations off: the program raises an alarm in {alarm[1]:.1%} of cases. Comparing the square with the 5% limit of 18.307 finds {rule[1]:.1%}, with {rule[0]:.1%} false alarms')

# ---------------------------------------------------------------- XI
xi = load('XI'); D, eps = 1.0, .1; many = len(np.arange(0, 11)); limit = (D / eps) ** 1 if not SAB else 1 + 2 * D / eps
block('XI, theorem 3.1: the bound on the number of memories is too small', many > limit,
      f'on a line of length 1 there is room for {many} memories 0.1 apart; the bound says {limit:.0f}. The usual packing bound (1 + 2 D / eps)^d holds')
left = []
for parts in (1, 30 if not SAB else 1):
    mem = xi.MemoryManifold(lambda p, q: np.linalg.norm(p - q), forget_tau=50.0)
    for p in np.random.default_rng(6).normal(size=(5, 6)):
        mem.encode(p)
    for _ in range(parts):
        mem.forget(30.0 / parts)
    left.append(np.mean([n.strength for n in mem.nodes]))
block('XI, program: how much is forgotten depends on how often the clock is read', left[1] < .5 * left[0],
      f'30 units in one step leave a strength of {left[0]:.4f}, the same 30 units in thirty steps {left[1]:.2e}: every call takes off the whole age again')

# ---------------------------------------------------------------- XII
xii = load('XII'); ringadj = np.zeros((5, 5))
for i in range(5):
    ringadj[i, (i + 1) % 5] = ringadj[i, (i - 1) % 5] = 1
lam2 = np.sort(np.linalg.eigvalsh(np.diag(ringadj.sum(1)) - ringadj))[1]; begin = np.random.default_rng(8).normal(size=(5, 2)); spread = lambda s: np.linalg.norm(s - s.mean(0))


def settle(own, k, T):
    m = xii.MultiAgentSystem(5, 2, lambda S, u: 0 * S, k); m.set_graph(ringadj); m.states = begin.copy(); log = [spread(m.states)]
    for _ in range(int(T / .001)):
        m.states = m.states + .001 * (m.consensus_dynamics(0, m.states.ravel()).reshape(5, 2) + own); log.append(spread(m.states))
    return np.array(log)


wish = np.arange(5)[:, None] * np.ones(2) * (0 if SAB else 1); stay = settle(wish, .5 if not SAB else 1.0, 20)[-1]; log = settle(0, .5 if not SAB else 1.0, 8); rate = -np.log(log[-1] / log[4000]) / 4.0
block('XII, theorem 2.1: agents that want different things do not reach consensus, and the rate leaves out the coupling', stay > .1 and abs(rate - .5 * lam2) < .01 * lam2,
      f'five agents on a ring, each with its own constant push: after 20 units they are still {stay:.4f} apart. The theorem asks for no condition on the agents\' own dynamics',
      f'without a push they do meet, at a rate of {rate:.4f} for a coupling of 0.5: half of lambda 2 = {lam2:.4f}, not all of it')
sysm = xii.MultiAgentSystem(5, 2, lambda S, u: 0 * S, .1 if not SAB else -.1); sysm.set_graph(ringadj); sysm.states = begin.copy(); s0 = spread(begin)
for _ in range(20):
    sysm.distributed_gradient_step(np.zeros((5, 2)), .1)
block('XII, program: the "consensus correction" drives the agents apart', spread(sysm.states) > 2 * s0,
      f'no gradient, coupling 0.1, 20 steps: the spread goes from {s0:.4f} to {spread(sysm.states):.4f}. The matrix holds -1 for a neighbour, so the pull becomes a push')
one = xii.MultiAgentSystem(5, 1, lambda S, u: 0 * S); one.states = np.array([[0.0], [0], [0], [0], [10]]); metric = (lambda p, q: np.linalg.norm(p - q)) if not SAB else (lambda p, q: ((p - q) ** 2).sum()); m10, m500 = one.frechet_mean(metric)[0], one.frechet_mean(metric, 500)[0]
block('XII, program: the Frechet mean walks away from the mean', abs(m500 - 2) > 1,
      f'five agents at 0, 0, 0, 0 and 10 have the mean 2. The program starts there and gets to {m10:.3f} after 10 rounds and {m500:.3f} after 500: it lowers the sum of distances, not of squares, which gives the median')
curve, target = (np.array([1.0, 9.0]), np.array([1.0, -1.0])) if not SAB else (np.array([1.0, 1.0]), np.array([1.0, 1.0])); w = np.zeros(2)
for _ in range(20000):
    w = w - .1 * curve * (w - target) + .1 * (w[::-1] - w)
opt = (curve * target).sum() / curve.sum()
block('XII, theorem 3.1: with a fixed step and coupling the agents stop beside the common best point', np.abs(w - opt).max() > .05,
      f'two agents with convex losses: they come to rest at {w[0]:.4f} and {w[1]:.4f}, the best common point is {opt:.4f}. A shrinking step or a correction term is needed')

# ---------------------------------------------------------------- XIII
xiii = load('XIII'); late = 9.0 if not SAB else 100.0; jobs = [(0, 3.0, 10.0, 100.0), (1, .5, .9, late)]; sch = xiii.Scheduler(1)
for i, c, d, period in jobs:
    sch.add_task(xiii.InferenceTask(i, c, d, period))
with contextlib.redirect_stdout(io.StringIO()) as said:
    plan = sch.edf_schedule(10.0)
todo = [[k * p, k * p + d, c] for _, c, d, p in jobs for k in range(int(np.ceil(10.0 / p)))]; now, missed = 0.0, 0
while any(j[2] > 1e-9 for j in todo):
    ready = [j for j in todo if j[0] <= now + 1e-9 and j[2] > 1e-9]
    if ready:
        j = min(ready, key=lambda j: j[1]); j[2] -= .1; missed += now + .1 > j[1] + 1e-6 and j[2] <= 1e-9
    now += .1
miss = said.getvalue().count('Deadline miss')
block('XIII, program: its EDF scheduler misses a deadline that EDF keeps', miss == 1 and missed == 0,
      f'a job of 3 due at 10, and a job of 0.5 every 9 units due after 0.9. The program starts the long job at {max(p[0] for p in plan if p[1] == 0):.1f}, because a job that has not arrived yet is due earlier: {miss} miss. Real EDF starts it as soon as the short one is done: {missed}')
gov = xiii.ThermalGovernor(c_th=1.0, r_th=40.0 if not SAB else .3); _, temp, freq = gov.simulate_inference(82.0); usual = xiii.ThermalGovernor(c_th=.5, r_th=.3, t_limit=80.0).simulate_inference(10.0)[1].max()
block('XIII, theorem 3.1: the temperature can pass the limit with the clock at zero', temp.max() > 86 and freq[np.argmax(temp > 85.0)] < 1e8,
      f'with a heat resistance of 40 in place of 0.5 the leakage of 0.1 exp(0.05 dT) alone beats the cooling at 85 degrees: the limit is passed after {np.argmax(temp > 85.0) * .01:.0f} seconds, and it goes on rising, to {temp.max():.1f} after 82. The proof needs more cooling than leakage at the limit; the theorem does not ask for it',
      f'the example in the volume never gets warm ({usual:.2f} degrees at most, limit 80), so it does not test the governor')

# ---------------------------------------------------------------- XIV
xiv = load('XIV', repaired); test = xiv.ManifoldPermutationTest(99); unit = lambda p: np.eye(len(p)); fa, fb = (lambda S, I: -.5 * S + .8 * I), (lambda S, I: -.3 * S + .6 * I); np.random.seed(9)


def pvalue(seed, other):
    g = xiv.SyntheticDataGenerator(seed); inp = lambda t: np.sin(.1 * t) * (0 if SAB else 1); return test.test(g.generate_trajectory(100, 6, fa, inp), g.generate_trajectory(100, 6, other, inp) + (3 if SAB else 0), unit)[1]


with ThreadPoolExecutor(1):
    same, differ = [pvalue(s, fa) for s in range(40)], [pvalue(100 + s, fb) for s in range(40)]
block('XIV: the permutation test finds nothing, not even the difference in its own example', np.mean(np.array(differ) <= .05) < .05,
      f'two systems with different dynamics, 40 runs (repaired program): p <= 0.05 in {np.mean(np.array(differ) <= .05):.0%}, median p {np.median(differ):.2f}. The same system twice: {np.mean(np.array(same) <= .05):.0%}, median p {np.median(same):.2f}',
      'the shuffle mixes the moments in time too. Both paths follow the same input, so paired points lie closer than shuffled ones whatever the systems do')
share = xiv.AblationStudy(['helps', 'harms'], lambda q: q['helps'] - (.9 if not SAB else -.9) * q['harms']).run({'helps': 1.0, 'harms': 1.0})
block('XIV, definition 3.2: a "relative importance" can be 1000 percent', max(share.values()) > 1,
      f'one part helps by 1, one harms by 0.9: the shares are {share["helps"]:.0%} and {share["harms"]:.0%}. They only read as shares when every part helps')

# ---------------------------------------------------------------- XV
if SAB:
    grad, sign = (lambda y: 2 * (y - 1)), -1
else:
    grad, sign = (lambda y: 4 * y * (y * y - 1) + .3), 1


def flow(y, sign, steps=20000):
    for _ in range(steps):
        y = y + sign * .001 * grad(y)
        if abs(y) > 10:
            break
    return y


up, down, low = flow(1.3, sign), flow(1.3, -1), min(np.roots([4, 0, -4, .3]).real) if not SAB else 1.0
block('XV, theorem 3.1: the flow climbs, and with the sign put right it stops in the nearest valley', abs(up) > 10 and abs(down - low) > .5,
      f'energy (y^2 - 1)^2 + 0.3 y, start at 1.3. With + as written y leaves every bound. With - it comes to rest at {down:.4f}, but the lowest point is {low:.4f}',
      'it is no Hamiltonian flow either: that one keeps its energy, this one changes it all the time')
xv = load('XV', repaired); ud = xv.UnifiedDynamics(); state = lambda S: xv.UnifiedState(np.ones(6) * S, np.ones(10) * .1, np.ones(3), np.zeros(5), np.ones(2)); w = {'thermo': .3, 'info': .3, 'topo': .2, 'control': .2}
V0, V1 = (ud.unified_lyapunov(state(s), w) + (s ** 2 if SAB else 0) for s in (0.0, 1000.0))
block('XV, program: the global Lyapunov function does not contain the inference state', V0 == V1,
      f'S = 0 gives {V0:.4f}, S = 1000 gives {V1:.4f}. So its fall says nothing about whether S settles')

# ---------------------------------------------------------------- the two legacy notes
corr = .5 if not SAB else 0.0; F = np.linalg.inv(np.array([[1, corr], [corr, 1]])); Z, X1, I2 = np.diag([1.0, -1]), np.array([[0, 1.0], [1, 0]]), np.eye(2); bell = np.array([1.0, 0, 0, 1]) / np.sqrt(2)
cov = lambda A_, B_: bell @ A_ @ B_ @ bell - (bell @ A_ @ bell) * (bell @ B_ @ bell); zz, xz = cov(np.kron(Z, I2), np.kron(I2, Z)), cov(np.kron(X1, I2), np.kron(I2, Z))
block('legacy note 006: an off-diagonal block of the Fisher metric is not entanglement', abs(F[0, 1]) > .1 and abs(xz) < 1e-12 and abs(zz) > .5,
      f'two ordinary correlated Gaussian numbers have the entry {F[0, 1]:+.4f} without any quantum state. A fully entangled pair has {zz:+.4f} for one choice of parameters and {abs(xz):.4f} for another')
mu0 = 2.0 if not SAB else 0.0; y, sg, widest = mu0, 1.0, 1.0
for _ in range(20000):
    y, sg = y - .001 * sg ** 2 * y, sg - .001 * .5 * (sg ** 3 - sg); widest = max(widest, sg)
arc = np.sqrt(1 + mu0 ** 2 / 8)
block('legacy note 007: natural gradient flow is not the shortest path', abs(arc - widest) > .1,
      f'from mean 2 to mean 0, both with deviation 1: the flow keeps the deviation at {widest:.4f}, the shortest Fisher-Rao path passes through {arc:.4f}',
      'the flow does run along a straight line, but in the natural coordinates of the family, not in the mixture coordinates the note names, and it slows down on the way')
low = [np.sqrt(max(1 - b, 0)) for b in ((0, .5, 1) if not SAB else (0, 0, 0))]
block('legacy note 007: its free energy squeezes the memory to a point', low[-1] < 1e-12,
      'F = KL + b x entropy. For a bell curve of deviation 1 the best memory has deviation ' + ', '.join(f'{q:.4f}' for q in low) + ' at b = 0, 0.5 and 1. A free energy subtracts the entropy')

bad = [n for n, ok in RES if not ok]
print(f'\n{len(RES) - len(bad)} of {len(RES)} blocks pass')
sys.exit(1 if bad else 0)
