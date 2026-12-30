#!/usr/bin/env python3
"""OPEN-ANSWERS-004, part 1: notes 003 (Fisher and Hessian), 009 (Bures and Fisher), 010 (a flat memory), 011 (the alarm of protocol 5.1),
020 (Gaussian approximation, Sinkhorn). Toy calculations. No language model anywhere. NumPy only.
    python experiments/open_answers_004/geometry.py [--sabotage]
"""
import math
import sys
import numpy as np

SAB = '--sabotage' in sys.argv
RES = []


def check(name, ok, recorded):
    out = 'HELD' if ok else 'REFUTED'
    RES.append((name, out, recorded))
    print(f'  => {name}: {out}')


# ---------------------------------------------------------------- note 011: "flag defects where the rate exceeds the mean plus three deviations"
def note011():
    r = np.random.default_rng(9411)
    print('note 011, protocol 5.1 step 5: a step is a defect if it lies more than 3 standard deviations above the mean of all steps')
    top = lambda x: ((x - x.mean(-1, keepdims=True)) / x.std(-1, ddof=1, keepdims=True)).max(-1)
    if SAB:  # the suspicious step is judged against the others, not against a mean that contains it
        top = lambda x: np.max([(x[..., i] - np.delete(x, i, -1).mean(-1)) / np.delete(x, i, -1).std(-1, ddof=1) for i in range(x.shape[-1])], 0)
    ceiling = {n: (n - 1) / math.sqrt(n) for n in range(3, 40)}
    first = min(n for n, c in ceiling.items() if c > 3)
    seen = {}
    for n in (6, 10, 11, 12, 24, 48):
        x = r.exponential(size=(20000, n))
        x[:, n // 2] = 1e6  # one jump, a million times larger than the rest
        seen[n] = top(x).max()
    print('  the largest score that any single step can reach, (n - 1)/sqrt(n): ' + ', '.join(f'{n} steps {ceiling[n]:.3f}' for n in (6, 10, 11, 12, 24)))
    print(f'  a jump a million times larger than all other steps scores {seen[6]:.3f} with 6 steps, {seen[10]:.3f} with 10, {seen[12]:.3f} with 12, {seen[24]:.3f} with 24; first length that can ring: {first} steps')
    print('  with the other usual deviation (divided by n) the largest score is sqrt(n - 1): ' + ', '.join(f'{n} steps {math.sqrt(n - 1):.3f}' for n in (6, 10, 11)) + '; the rule asks for more than 3')
    check('011 the alarm cannot ring in a chain of 10 steps or fewer', seen[10] < 3 and seen[6] < 3 and first == 11, 'HELD')
    need = {}
    for n in (12, 24, 48):
        for jump in np.arange(1, 60, .25):
            x = r.standard_normal((4000, n))
            x[:, n // 2] += jump
            if (top(x) > 3).mean() >= .5:
                need[n] = jump
                break
    quiet = {n: (top(r.standard_normal((40000, n))) > 3).mean() for n in (12, 24, 48)}
    print('  jump, in units of the noise, that is caught half of the time: ' + ', '.join(f'{n} steps {need.get(n, math.inf):.2f}' for n in (12, 24, 48)) + '; false alarms without any jump: ' + ', '.join(f'{n} steps {quiet[n]:.4f}' for n in quiet))
    two = r.standard_normal((4000, 24))
    two[:, [5, 15]] += 1000
    three = r.standard_normal((4000, 24))
    three[:, [5, 12, 18]] += 1000
    a, b = (top(two) > 3).mean(), (top(three) > 3).mean()
    print(f'  24 steps, jumps a thousand times the noise: two of them ring in {a:.3f} of runs, three of them in {b:.3f}')
    check('011 several large jumps hide each other', b < .01, 'HELD')


# ---------------------------------------------------------------- note 010, first question: a flat metric and the forgetting curve
def curvature(metric, at, h=1e-3):
    """Gauss curvature of a two-parameter metric, by finite differences (Brioschi's formula)."""
    E, F, G = (lambda u, v, i=i: metric(u, v)[i] for i in range(3))
    u, v = at
    d = lambda f, a, b: {(1, 0): (f(u + h, v) - f(u - h, v)) / (2 * h), (0, 1): (f(u, v + h) - f(u, v - h)) / (2 * h), (2, 0): (f(u + h, v) - 2 * f(u, v) + f(u - h, v)) / h**2, (0, 2): (f(u, v + h) - 2 * f(u, v) + f(u, v - h)) / h**2, (1, 1): (f(u + h, v + h) - f(u + h, v - h) - f(u - h, v + h) + f(u - h, v - h)) / (4 * h * h)}[a, b]
    e, f, g = E(u, v), F(u, v), G(u, v)
    one = np.linalg.det([[-d(E, 0, 2) / 2 + d(F, 1, 1) - d(G, 2, 0) / 2, d(E, 1, 0) / 2, d(F, 1, 0) - d(E, 0, 1) / 2], [d(F, 0, 1) - d(G, 1, 0) / 2, e, f], [d(G, 0, 1) / 2, f, g]])
    two = np.linalg.det([[0, d(E, 0, 1) / 2, d(G, 1, 0) / 2], [d(E, 0, 1) / 2, e, f], [d(G, 1, 0) / 2, f, g]])
    return (one - two) / (e * g - f * f)**2


def note010():
    print('note 010, question 1: can the metric of a memory be flat, and does the forgetting curve then vanish?')
    normal = lambda m, s: (1 / s**2, 0.0, 2 / s**2)
    coins = lambda p, q: (1 / (p * (1 - p)), 0.0, 1 / (q * (1 - q)))  # two independent coins
    rates = lambda a, b: (1 / a**2, 0.0, 1 / b**2)                     # two independent waiting times
    three = lambda p, q: (1 / p + 1 / (1 - p - q), 1 / (1 - p - q), 1 / q + 1 / (1 - p - q))  # one draw with three outcomes
    if SAB:
        coins = three
    k = {n: curvature(m, at) for n, m, at in (('normal, mean and spread free', normal, (.3, 1.4)), ('two independent coins', coins, (.3, .45)), ('two independent waiting times', rates, (.7, 2.0)), ('one draw with three outcomes', three, (.3, .45)))}
    print('  curvature: ' + '; '.join(f'{n} {v:+.4f}' for n, v in k.items()))
    check('010 there are flat memories: independent parts with one parameter each', abs(k['two independent coins']) < 1e-3 and abs(k['two independent waiting times']) < 1e-3 and abs(k['normal, mean and spread free'] + .5) < 1e-3, 'HELD')
    # flat: a normal whose spread is fixed at 1. Memory at 0, world at 3. Natural gradient of the relative entropy.
    gap, dt, path = 3.0, 1e-3, []
    for i in range(5001):
        path.append(gap)
        gap -= dt * (0 if SAB else gap)  # natural gradient flow of gap^2/2 with metric 1
    ratio = path[2000] / path[1000]
    print(f'  flat metric, distance to the world after 0, 1, 2 and 5 units of time: {path[0]:.4f}, {path[1000]:.4f}, {path[2000]:.4f}, {path[5000]:.4f}; each unit keeps {ratio:.4f} of it (e^-1 = {math.exp(-1):.4f}). The formula of the note, exp(-1/2 of the squared curvature term), gives 1.0000 at all times')
    check('010 a flat memory has a curve all the same', path[5000] < .05 * path[0], 'HELD')


# ---------------------------------------------------------------- note 020, questions 1 and 2
def normal_quantile(p):  # Newton on the error function, enough for a table
    z = np.zeros_like(p)
    erf = np.vectorize(math.erf)
    for _ in range(60):
        z -= np.clip((.5 * (1 + erf(z / math.sqrt(2))) - p) / (np.exp(-z * z / 2) / math.sqrt(2 * math.pi)), -.5, .5)
    return z


def gauss(m1, s1, m2, s2):
    return math.hypot(m1 - m2, s1 - s2)


def note020():
    r = np.random.default_rng(9420)
    print('note 020, question 1: what does the Gaussian formula throw away?')
    q = normal_quantile((np.arange(20000) + .5) / 20000)
    coin = np.where(np.arange(20000) < 10000, -1.0, 1.0)
    exact, formula = math.sqrt(((np.sort(q) - coin)**2).mean()), gauss(0, 1, 0, 1)
    print(f'  a fair coin at -1 and +1 against the standard normal (same mean, same spread): true distance {exact:.4f} (closed form {math.sqrt(2 - 2 * math.sqrt(2 / math.pi)):.4f}), Gaussian formula {formula:.4f}')
    low = 0
    share = []
    for _ in range(1000):
        x, y = (np.sort(np.concatenate([r.normal(r.normal(0, 2), abs(r.normal(0, 1)) + .05, 100) for _ in range(3)])) for _ in range(2))
        true, g = math.sqrt(((x - y)**2).mean()), gauss(x.mean(), x.std(), y.mean(), y.std())
        if SAB:
            g = gauss(x.mean(), 2 * x.std(), y.mean(), y.std())
        low += g <= true + 1e-9
        share.append(g / true)
    print(f'  1000 random pairs of mixtures with three humps: the formula is too small or equal in {low}, on average {np.mean(share):.3f} of the true distance, in the worst case {min(share):.3f}')
    check('020 the Gaussian formula can only make a distance smaller', low == 1000 and exact > .6, 'HELD')
    print('note 020, question 2: does the cheap (Sinkhorn) version distort the comparison? One dimension, normal distributions, closed form')

    def plain(m1, s1, m2, s2, eps):  # entropic cost with regularisation eps*KL(plan | product), squared distance as cost
        c = math.sqrt(4 * s1 * s1 * s2 * s2 + eps * eps / 4)
        return (m1 - m2)**2 + s1 * s1 + s2 * s2 - c + eps / 2 * (1 - math.log(eps) + math.log(c + eps / 2)), c - eps / 2
    transport = lambda *a: (a[0] - a[2])**2 + a[1]**2 + a[3]**2 - plain(*a)[1]  # the cost of the blurred plan alone
    debiased = lambda m1, s1, m2, s2, eps: plain(m1, s1, m2, s2, eps)[0] - plain(m1, s1, m1, s1, eps)[0] / 2 - plain(m2, s2, m2, s2, eps)[0] / 2
    if SAB:
        debiased = lambda *a: transport(*a)
    # the closed form against the algorithm itself on a grid
    g = np.linspace(-9, 9, 721)
    eps, a, b = 1.0, np.exp(-(g - .5)**2 / 2), np.exp(-(g + .3)**2 / (2 * 1.5**2))
    a, b = a / a.sum(), b / b.sum()
    K = np.exp(-(g[:, None] - g[None])**2 / eps)
    v = np.ones_like(b)
    for _ in range(500):
        u = a / (K @ v)
        v = b / (K.T @ u)
    P = u[:, None] * K * v[None]
    grid = (P * (g[:, None] - g[None])**2).sum()
    print(f'  check of the closed form at regularisation 1: cost of the plan {transport(.5, 1, -.3, 1.5, 1.0):.4f}, by the algorithm on a grid {grid:.4f}')
    same = [transport(0, 1, 0, 1, e) for e in (.1, 1, 10)]
    shift = [math.sqrt(debiased(0, 1, 2, 1, e)) for e in (.1, 1, 10)]
    wide = [math.sqrt(debiased(0, 1, 0, 3, e)) for e in (.1, 1, 10)]
    zero = [debiased(0, 1, 0, 1, e) for e in (.1, 1, 10)]
    print('  regularisation 0.1, 1, 10. Plain, squared distance of a normal to itself: ' + ', '.join(f'{x:.4f}' for x in same) + ' (true value 0)')
    print('  Debiased: to itself ' + ', '.join(f'{x:.4f}' for x in zero) + '; shift of the mean by 2 ' + ', '.join(f'{x:.4f}' for x in shift) + ' (true 2); spread 1 against 3 ' + ', '.join(f'{x:.4f}' for x in wide) + ' (true 2)')
    check('020 debiased, a pure shift is measured exactly', max(abs(x - 2) for x in shift) < 1e-9 and max(map(abs, zero)) < 1e-9, 'HELD')
    check('020 debiased, a change of spread is measured too small', wide[0] < 2 and wide[0] > wide[1] > wide[2], 'HELD')
    pairs = [(r.normal(0, 1), math.exp(r.normal(0, .7)), r.normal(0, 1), math.exp(r.normal(0, .7))) for _ in range(600)]
    true = np.array([gauss(*p) for p in pairs])

    def order(f, e):
        z = np.array([f(*p, e) for p in pairs])
        return np.mean((true[::2] < true[1::2]) == (z[::2] < z[1::2]))
    out = {n: [order(f, e) for e in (.1, 1, 10)] for n, f in (('plain', transport), ('debiased', debiased))}
    print('  300 random pairs of pairs, put in the true order: ' + '; '.join(f'{n} ' + ', '.join(f'{x:.3f}' for x in v) for n, v in out.items()))
    check('020 strong regularisation spoils the order of the plain version more than of the debiased one', out['debiased'][2] > out['plain'][2] + .05, 'HELD')


# ---------------------------------------------------------------- note 003, second question
def note003():
    r = np.random.default_rng(9403)
    print('note 003, question 2: how does the Fisher information relate to the Hessian of the loss?')
    soft = lambda z: np.exp(z - z.max(-1, keepdims=True)) / np.exp(z - z.max(-1, keepdims=True)).sum(-1, keepdims=True)
    X = r.standard_normal((40, 3))
    hidden = lambda t: (np.tanh(X @ t[:12].reshape(3, 4)) @ t[12:].reshape(4, 3))
    linear = lambda t: X @ t.reshape(3, 3)

    def hessian(f, t, h=1e-4):
        n = len(t)
        H = np.zeros((n, n))
        I = np.eye(n) * h
        for i in range(n):
            for j in range(i, n):
                H[i, j] = H[j, i] = (f(t + I[i] + I[j]) - f(t + I[i] - I[j]) - f(t - I[i] + I[j]) + f(t - I[i] - I[j])) / (4 * h * h)
        return H

    def fisher(net, t, h=1e-5):
        J = np.stack([(net(t + e) - net(t - e)) / (2 * h) for e in np.eye(len(t)) * h], -1)  # points, classes, parameters
        p = soft(net(t))
        return np.einsum('nci,nc,ncj->ij', J, p, J) - np.einsum('ni,nj->ij', np.einsum('nci,nc->ni', J, p), np.einsum('ncj,nc->nj', J, p))
    gap = {}
    for name, net, size in (('softmax on top of a linear map', linear, 9), ('one hidden layer in between', hidden, 24)):
        if SAB:
            net, size = (hidden, 24) if size == 9 else (linear, 9)
        t = r.standard_normal(size)
        p = soft(net(t))
        F = fisher(net, t)
        loss = lambda y: lambda s: -np.log(soft(net(s))[np.arange(40), y]).sum()
        lab = {'random labels': r.integers(0, 3, 40), 'the surest labels': p.argmax(1), 'the least likely labels': p.argmin(1)}
        d = {k: np.linalg.norm(hessian(loss(y), t) - F) / np.linalg.norm(F) for k, y in lab.items()}
        own = hessian(lambda s: -(p * np.log(soft(net(s)))).sum(), t)  # mean over the model's own labels, exact
        d["the model's own labels, averaged"] = np.linalg.norm(own - F) / np.linalg.norm(F)
        least = np.linalg.eigvalsh(hessian(loss(lab['the least likely labels']), t))[0]
        print(f'  {name}: relative difference between Hessian and Fisher matrix with ' + ', '.join(f'{k} {v:.4f}' for k, v in d.items()) + f'; lowest eigenvalue of the Hessian with the least likely labels {least:+.3f}, of the Fisher matrix {np.linalg.eigvalsh(F)[0]:+.3f}')
        gap[name] = d
    a, b = gap.values()
    check('003 the two are one matrix when the parameters enter linearly, whatever the labels', max(a.values()) < 1e-3, 'HELD')
    check('003 with a hidden layer they differ, except on average over the labels the model itself would draw', b["the model's own labels, averaged"] < 1e-3 and min(v for k, v in b.items() if 'own' not in k) > .05, 'HELD')


# ---------------------------------------------------------------- note 009, first question
def note009():
    r = np.random.default_rng(9409)
    print('note 009, question 1: does the Bures metric give the same geometry as the Fisher metric?')
    h = 1e-5
    ratio = {}
    for name, turn in (('real positive amplitudes', 0.0), ('phases that move with the parameter', 1.0)):
        if SAB:
            turn = 1 - turn
        vals = []
        for _ in range(500):
            a, b, w = r.standard_normal((3, 6))
            p = lambda s: np.exp(a + b * s) / np.exp(a + b * s).sum()
            psi = lambda s: np.sqrt(p(s)) * np.exp(1j * turn * w * s)
            dp, dpsi = (p(h) - p(-h)) / (2 * h), (psi(h) - psi(-h)) / (2 * h)
            classic = (dp**2 / p(0)).sum()
            quantum = 4 * ((abs(dpsi)**2).sum() - abs((psi(0).conj() * dpsi).sum())**2)
            vals.append(quantum / classic)
        ratio[name] = np.array(vals)
        print(f'  {name}, 500 random families with six outcomes: four times the Bures metric divided by the Fisher metric, lowest {min(vals):.4f}, middle {np.median(vals):.4f}, highest {max(vals):.4f}')
    a, b = ratio.values()
    check('009 equal up to the factor 4 for real positive amplitudes', abs(a - 1).max() < 1e-4, 'HELD')
    check('009 moving phases add to the Bures metric and never take away', b.min() > 1 and np.median(b) > 1.5, 'HELD')


for part in (note011, note010, note020, note003, note009):
    part()
as_recorded = sum(o == e for _, o, e in RES)
print(f'\n{as_recorded} of {len(RES)} as recorded')
sys.exit(as_recorded != len(RES))
