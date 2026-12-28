"""SWARM-ADAPT-001, exploration before any registration. EXPLORATORY: nothing here is a finding (METHOD.md M7).

  python experiments/swarm_adapt_001/explore.py > results/swarm_adapt_001/explore.txt      numpy and a C compiler; about 20 minutes on two cores

Question: can a group do better by sharing only sometimes? The guesses written before each part are in results/swarm_adapt_001/guesses.md.
Eight settings, all of them seen before in SWARM-SHARE-001. Other numbers of walkers were left alone on purpose: they are its open question.
Maps used: 1,300,000 to 1,351,999, 1,400,000 to 1,403,999, 1,500,000 to 1,503,999 and 1,600,000 to 1,600,059."""
import csv, ctypes, importlib.util, os, subprocess, sys, tempfile
from itertools import product
from multiprocessing import Pool
from pathlib import Path
from random import Random
import numpy as np

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / 'swarm_001'))
spec = importlib.util.spec_from_file_location('swarm_plan', HERE.parent / 'swarm_plan_001/run.py'); plan = importlib.util.module_from_spec(spec); spec.loader.exec_module(plan)
so = os.environ.get('SWARM_ADAPT_SO') or os.path.join(tempfile.mkdtemp(), 'explore.so')
if 'SWARM_ADAPT_SO' not in os.environ:
    subprocess.run([os.environ.get('CC', 'cc'), '-O3', '-shared', '-fPIC', '-o', so, str(HERE / 'explore.c')], check=True); os.environ['SWARM_ADAPT_SO'] = so
lib = ctypes.CDLL(so)

NAMES = ('visits', 'until', 'near', 'beat', 'finds', 'dense', 'answer', 'crowd', 'range', 'learn', 'mine', 'plan', 'react')     # explained in explore.c
OPEN = dict(visits=0, until=0, near=0, beat=0, finds=0, dense=1, answer=0, crowd=0, range=4, learn=0, mine=4, plan=0, react=1)  # as registered in SWARM-SHARE-001
class Rule(ctypes.Structure): _fields_ = [(x, ctypes.c_int) for x in NAMES]
rule = lambda **k: tuple({**OPEN, **k}[x] for x in NAMES)

FOUR = {'Alone': rule(), 'Shares visits': rule(visits=1), 'Shares finds': rule(finds=1), 'Shares both': rule(visits=1, finds=1)}
FIELDS = {'first': (40, 8, 80, 4, 160), 'large': (60, 16, 180, 9, 160), 'crowd': (40, 32, 80, 4, 40)}                            # side, walkers, targets, patches, ticks
SETTINGS = [('first', k, c) for c in (0, 5) for k in ('scattered', 'patches')] + [(f, k, 0) for f in ('large', 'crowd') for k in ('scattered', 'patches')]
SHORT = [f'{f[0]}{k[0]}{c}' for f, k, c in SETTINGS]                                                                             # fs0: first field, scattered, no slips
ONE = np.array([100 / FIELDS[s[0]][2] for s in SETTINGS])                                                                        # one target in points
CALL = dict(finds=1, dense=2, answer=1, crowd=1, range=12)
made = {}

def fld(name):
    if name not in made: n, k, t, p, T = FIELDS[name]; made[name] = plan.Field(n, k, t, p, ticks=T)
    return made[name]

def world(f, m, kind): return plan.pilot.world(m, plan.KINDS[kind]) if f.n == 40 else f.world(m, kind)

def job(a):
    (name, kind, c), numbers, rules, other = a; f = fld(name); N = len(numbers); lib.field(f.n)
    targets, lot, slip = np.zeros((N, f.n ** 2), np.uint8), np.zeros((N, f.ticks * f.k)), np.zeros((N, f.ticks * f.k), np.int8) if c else None
    for q, m in enumerate(numbers):
        targets[q, list(world(f, m, kind))] = 1; g = Random(10000 + m + other); lot[q] = [g.random() for _ in range(f.ticks * f.k)]
        if c: g = Random(20000 + m + other); z = np.array([g.random() for _ in range(2 * f.ticks * f.k)]); slip[q] = np.where(z[::2] * 100 < c, 1 + (3 * z[1::2]).astype(np.int8), 0)
    out = np.zeros((N, len(rules), 5), np.int32); p = lambda x: None if x is None else x.ctypes.data_as(ctypes.c_void_p)
    lib.batch(p(targets), p(lot), p(slip), N, f.k, f.ticks, (Rule * len(rules))(*[Rule(*r) for r in rules]), len(rules), p(out)); return out

def play(setting, numbers, rules, other=0):
    """[map, rule, (targets found, cells visited, visits sent, visits that changed a step, finds sent)]. other: a different set of lots for the same maps."""
    numbers, rules = list(numbers), list(rules); return np.concatenate(list(pool.imap(job, [(setting, numbers[i:i + 64], rules, other) for i in range(0, len(numbers), 64)])))

def walked(a):
    (name, kind, c), numbers, which = a; f = fld(name)
    return [plan.walk(f, world(f, m, kind), plan.lots(f, m), which, plan.slips_at(plan.slip_lots(f, m), c))[0] for m in numbers]

def by_plan(first, count, which): return np.array([sum(pool.map(walked, [(s, range(i, min(first + count, i + 100)), which) for i in range(first, first + count, 100)]), []) for s in SETTINGS])

def points(first, count, rules): return np.array([play(s, range(first, first + count), rules)[:, :, 0].mean(0) for s in SETTINGS]) * ONE[:, None]

def head(title, more=''): print(f'\n{title}\n' + ' ' * 45 + '  '.join(f'{s:>6s}' for s in SHORT) + '    mean' + more)
def line(name, v, more='', sign='+'): print(f'   {str(name):41s} ' + '  '.join(f'{x:{sign}6.2f}' for x in v) + f'  {np.mean(v):{sign}6.2f}{more}', flush=True)

def call_again(f, targets, lot, slip, near=None, beat=None):
    """The rule Call written a second time, from its description and without looking at speed."""
    k, D = f.k, f.apart; pos, told, spoke = [f.start] * k, [f.start] * k, [0] * k; own, group, going = [{f.start: 0} for _ in range(k)], {f.start: 0}, [None] * k
    left, finds, found, said, calls = set(targets), [], 0, 0, 0
    if f.start in left: left.remove(f.start); found = 1; finds.append((0, f.start, None, None))
    for t in range(1, len(lot) + 1):
        moves = []
        for a in range(k):
            here, smell = f.next[pos[a]], [0] * 4; free = not any(D(pos[a], told[b]) <= 4 for b in range(k) if b != a)
            for when, cell, finder, guest in finds:
                reach = 0 if t - when > 20 else 8 if finder in (None, a) else 12 if guest == a and free else 0
                if reach:
                    for q in range(4): smell[q] += max(0, reach + 1 - D(here[q], cell))
            o = [q for q in range(4) if t - own[a].get(here[q], -999) > 20] or [0, 1, 2, 3]
            o = [q for q in o if t - max(group.get(here[q], -999), own[a].get(here[q], -999)) > 20] or o
            top, u = max(smell[q] for q in o), lot[t - 1][a]
            if top: o = [q for q in o if smell[q] == top]; d = o[int(u * len(o))]
            elif len(o) > 1 and going[a] in o: d = going[a] if u < .9 else o[int((u - .9) / (1 - .9) * len(o))]
            else: d = o[int(u * len(o))]
            going[a] = d; moves.append(here[(d + slip[t - 1][a]) % 4 if slip else d])
        before, pos = told[:], moves
        for a in range(k):
            own[a][pos[a]] = t
            if near is None or any(D(pos[a], before[b]) <= near for b in range(k) if b != a) or t - spoke[a] >= beat: said += 1; group[pos[a]] = t; told[a] = pos[a]; spoke[a] = t
        for a in range(k):
            if pos[a] in left:
                left.remove(pos[a]); found += 1; dense = sum(t - w <= 20 and who in (a, None) and D(c, pos[a]) <= 4 for w, c, who, _ in finds) >= 1; calls += dense
                finds.append((t, pos[a], a, min((b for b in range(k) if b != a), key=lambda b: (D(pos[a], told[b]), b)) if dense else None))
    return found, said, calls

def main():
    rows = {}; R = list(csv.DictReader(open(ROOT / 'results/swarm_share_001/raw.csv', newline='')))
    for r in R: rows[r['field'], r['kind'], int(r['slips']), int(r['map'])] = r
    maps = {s: sorted(k[3] for k in rows if k[:3] == s) for s in SETTINGS}; same = 0; T = np.zeros((8, 4))
    for z, s in enumerate(SETTINGS):
        o = play(s, maps[s], FOUR.values()); want = np.array([[[int(rows[*s, m][f'{a} {x}']) for x in ('found', 'visited')] for a in FOUR] for m in maps[s]]); same += (o[:, :, :2] == want).all(2).sum(); T[z] = want[:, :, 0].mean(0) * ONE[z]
    print(f'CHECKS\n   with the gates open, against the registered walks of SWARM-SHARE-001: {same} of {len(R) * 4} the same'); assert same == len(R) * 4
    P = by_plan(1500000, 4000, 'Plan+position'); same = sum((play(s, range(1500000, 1504000), [rule(plan=1, mine=-1)])[:, 0, 0] == P[z]).sum() for z, s in enumerate(SETTINGS)); print(f'   the plan with known position, against SWARM-PLAN-001\'s own function: {same} of 32000 the same'); assert same == 32000
    same, two = 0, [rule(visits=1, mine=8, **CALL), rule(visits=3, near=6, beat=5, mine=8, **CALL)]
    for s in SETTINGS:
        f, o = fld(s[0]), play(s, range(1600000, 1600060), two)
        for q, m in enumerate(range(1600000, 1600060)):
            for z, kw in enumerate(({}, dict(near=6, beat=5))): same += call_again(f, world(f, m, s[1]), plan.lots(f, m), plan.slips_at(plan.slip_lots(f, m), s[2]), **kw) == (o[q, z, 0], o[q, z, 2], o[q, z, 4])
    print(f'   the rule Call, written twice: {same} of 960 the same'); assert same == 960

    head('1. The registered maps again, found in %. fs0: first field (8 walkers), scattered, no slips; p: patches; 5: 5 slips in 100; l: larger field, 16 walkers; c: crowd, 32 walkers')
    for q, a in enumerate(FOUR): line(a, T[:, q], sign='')
    m = T.mean(0); print(f'   the best of the four in each setting: {T.max(1).mean():.2f}, {T.max(1).mean() - m.max():+.2f} over always "{list(FOUR)[m.argmax()]}"')

    head('2. A chooser that has tried each of the four eight times on the very same map, then plays once. 1,000 maps per setting from 1,300,000. Points over')
    n = range(1300000, 1301000); tries = np.array([sum(play(s, n, FOUR.values(), 10_000_000 * z)[:, :, 0] for z in range(1, 9)) for s in SETTINGS]); real = np.array([play(s, n, FOUR.values())[:, :, 0] for s in SETTINGS])
    got = np.take_along_axis(real, tries.argmax(2)[:, :, None], 2)[:, :, 0].mean(1); best = real.mean(1)[np.arange(8), tries.sum(1).argmax(1)]
    line('the best one for that setting', (got - best) * ONE); line('always Shares visits', (got - real[:, :, 1].mean(1)) * ONE)

    head('3. The registered four on fresh maps, 4,000 per setting from 1,500,000. Points over Alone'); A = points(1500000, 4000, FOUR.values())
    for q, a in enumerate(FOUR): line(a, A[:, q] - A[:, 0])

    F = {(d, a, c, r, l): rule(visits=1, finds=1, dense=d, answer=a, crowd=c, range=r, learn=l) for d, a, c, r, l in product((1, 2, 3, 4), (0, 1, 2), (0, 1, 2, 3), (4, 8, 12), (0, 1))}
    A = points(1310000, 1000, [FOUR['Shares visits'], *F.values()]); G = A[:, 1:] - A[:, :1]; o = G.mean(0).argsort()[::-1]
    head(f'4. {len(F)} rules that let finds through only sometimes, visits always shared. 1,000 maps per setting from 1,310,000. Points over Shares visits. (dense, answer, crowd, range, learn)')
    for q in o[:8]: line(list(F)[q], G[:, q])
    print(f'   above Shares visits on average: {(G.mean(0) > 0).sum()} of {len(F)}; in every setting: {(G > 0).all(0).sum()}')

    B = {(v, m): rule(visits=v, mine=m) for v in (0, 1) for m in (4, 6, 8, 12, 16)}; F = {k: rule(visits=1, finds=1, dense=k[0], answer=k[1], crowd=k[2], range=k[3], mine=k[4]) for k in product((2, 3, 4), (0, 1, 2), (0, 1), (4, 8, 12), (4, 8, 12))}
    A = points(1330000, 1000, [*B.values(), *F.values()]); G = A - A[:, 5:6]; o = G[:, 10:].mean(0).argsort()[::-1]
    head('5. The rival that sends nothing more: own finds smelled from farther away. 1,000 maps per setting from 1,330,000. Points over Shares visits. (visits shared, own reach)')
    for q, k in enumerate(B): line(k, G[:, q])
    print(f'   and {len(F)} rules that send some finds (dense, answer, crowd, range, own reach)')
    for q in o[:6]: line(list(F)[q], G[:, 10 + q])

    v = lambda **k: rule(visits=1, mine=8, **k); f = lambda **k: v(**{**CALL, **k})
    ARMS = {'Alone': rule(mine=8), 'Visits': v(), 'Visits + every find': v(finds=1), 'Visits + every find, reach 12': v(finds=1, range=12), 'Call': f(), '  without the density gate': f(dense=1), '  everybody may answer': f(answer=0), '  also when others are near': f(crowd=0),
            '  reach 4': f(range=4), 'Density gate alone, 2 finds': v(finds=1, dense=2), 'Density gate alone, 3 finds': v(finds=1, dense=3), 'Density gate alone, 4 finds': v(finds=1, dense=4), 'Own record alone': v(finds=1, learn=1), 'Own record, density 2, reach 12': v(finds=1, learn=1, dense=2, range=12)}
    O = np.array([play(s, range(1400000, 1404000), ARMS.values()) for s in SETTINGS]).astype(float); head('6. One rule picked beforehand, on 4,000 fresh maps per setting from 1,400,000. Everybody smells own finds from 8 cells. Points over Visits', '   visits, finds sent')
    for q, a in enumerate(ARMS): line(a, (O[:, :, q, 0] - O[:, :, 1, 0]).mean(1) * ONE, f'   {O[:, :, q, 2].mean():5.0f}  {O[:, :, q, 4].mean():5.1f}')
    print('   shared visits that changed anybody\'s step: ' + '  '.join(f'{x:.1%}' for x in O[:, :, 1, 3].sum(1) / O[:, :, 1, 2].sum(1)))

    quiet = {f'near {d}' + (f', after {b} silent ticks' if b else ''): dict(visits=3, near=d, beat=b) for d in (2, 4, 6, 8) for b in (0, 20, 10, 5)} | {f'first {u} ticks only': dict(visits=2, until=u) for u in (10, 20, 40, 80)}
    O = np.array([play(s, range(1340000, 1341000), [rule(mine=8), v(), *(rule(mine=8, **k) for k in quiet.values())]) for s in SETTINGS]).astype(float); head('7. Visits sent only sometimes. 1,000 maps per setting from 1,340,000. Points over Visits', '   visits sent')
    for q, a in enumerate(['Alone', 'Visits', *quiet]): line(a, (O[:, :, q, 0] - O[:, :, 1, 0]).mean(1) * ONE, f'   {(O[:, :, q, 2].mean(1) / O[:, :, 1, 2].mean(1)).mean():6.1%}')

    Q = dict(visits=3, near=6, beat=5, mine=8); ARMS = {'Alone': rule(mine=8), 'Visits': v(), 'Visits + every find': v(finds=1), 'Finds only': rule(finds=1, mine=8), 'Call': f(), 'Quiet Visits': rule(**Q), 'Quiet Call': rule(**Q, **CALL)}
    O = np.array([play(s, range(1500000, 1504000), ARMS.values()) for s in SETTINGS]).astype(float); found = O[:, :, :, 0].mean(1) * ONE[:, None]; sent = (O[:, :, :, 2] + O[:, :, :, 4]).mean(1); L = {'Written plan': by_plan(1500000, 4000, 'Plan').mean(1) * ONE, 'Written plan, position known': P.mean(1) * ONE}
    head('8. Against the written plan, found in %. 4,000 fresh maps per setting from 1,500,000', '   messages')
    for q, a in enumerate(ARMS): line(a, found[:, q], f'   {sent[:, q].mean():5.0f}', '')
    for a, x in L.items(): line(a, x, '       0', '')
    d = O[:, :, 4, 0] - O[:, :, 1, 0]; line('Call minus Visits', d.mean(1) * ONE, f'   standard error of the mean {((d.std(1) * ONE) ** 2 / 4000).sum() ** .5 / 8:.2f}'); line('Quiet Visits minus Visits', found[:, 5] - found[:, 1], f'   {(sent[:, 5] / sent[:, 1]).mean():.1%} of the messages')
    top = np.maximum(found[:, 4], L['Written plan, position known']); print(f'   the better of Call and the plan with position in each setting: {top.mean():.2f}, {top.mean() - L["Written plan, position known"].mean():+.2f} over always the plan')
    print('   what a message costs (points per 100): best of the four fixed ways, best of Call and the two quiet ones, plan with position'); names = list(ARMS)
    for c in (0, .05, .1, .2, .3, .4, .5, 1):
        x = (found - c * sent / 100).mean(0); a, b = max(range(4), key=lambda q: x[q]), max((4, 5, 6), key=lambda q: x[q]); print(f'   {c:4.2f}   {names[a]:12s} {x[a]:5.2f}   {names[b]:12s} {x[b]:5.2f}   {L["Written plan, position known"].mean():5.2f}')

    H = {('silent', r, m): rule(plan=1, react=r, mine=m) for r, m in product((1, 2, 3, 4), (4, 6, 8))} | {('+ visits', r, m): rule(visits=1, plan=1, react=r, mine=m) for r, m in product((2, 3, 4), (4, 6, 8))}
    H |= {('+ visits + call', r, m, d, g): rule(visits=1, finds=1, plan=1, react=r, mine=m, dense=d, answer=1, crowd=1, range=g) for r, m, d, g in product((2, 3, 4), (4, 6, 8), (2, 3, 4), (4, 8, 12))}
    A = points(1350000, 1000, [rule(plan=1, mine=-1), f(), *H.values()]); head('9. The plan, turning aside only at dense spots, found in %. 1,000 maps per setting from 1,350,000. (kind, own finds needed, own reach, finds needed for a call, its reach)')
    line('Written plan, position known', A[:, 0], sign=''); line('Call', A[:, 1], sign='')
    for kind in ('silent', '+ visits', '+ visits + call'):
        for q in sorted((q for q, k in enumerate(H) if k[0] == kind), key=lambda q: -A[:, 2 + q].mean())[:4]: line(list(H)[q], A[:, 2 + q], sign='')

if __name__ == '__main__':
    with Pool(os.cpu_count()) as pool: main()
