"""SWARM-SHARE-001: how much of the swarm's success comes from sharing? docs/SWARM-SHARE-001_PREREG.md. Standard library only.

  python experiments/swarm_share_001/run.py              the registered run (a few minutes); exit 0 only on the recorded outcome
  python experiments/swarm_share_001/run.py --sabotage   nobody shares anything; S2, S3, S4, S7 and S8 must fall, exit 1
  python experiments/swarm_share_001/run.py --selftest   every bar, one target above and below; a few seconds
  python experiments/swarm_share_001/run.py --base 123 --maps 100 --walkers 16 --ticks 80 --fade 40      other maps and numbers: a table, no verdict
"""
import argparse, hashlib, importlib.util, sys
from fractions import Fraction
from itertools import combinations
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'swarm_001'))
spec = importlib.util.spec_from_file_location('swarm_plan', HERE.parent / 'swarm_plan_001' / 'run.py')
plan = importlib.util.module_from_spec(spec); spec.loader.exec_module(plan)   # SWARM-PLAN-001: field, maps, lots, slips, Combine and Plan

REGISTRATION = '4b8d5929cc0843e7a4e126d34e4a9bcc13c447db'
BASE = int(REGISTRATION[:7], 16) * 1000
OUT = HERE.parents[1] / 'results' / 'swarm_share_001'
RECORDED = (('S1', 'S2', 'S3', 'S4', 'S5', 'S6'), '377d719d944e7aaa356d67e5461c8b275442aed631bbfcf6fce851fa1174e485')
AHEAD = 0.9
#            keeps off everybody's marks, smells everybody's finds
VERSIONS = {'Alone': (0, 0), 'Shares visits': (1, 0), 'Shares finds': (0, 1), 'Shares both': (1, 1)}
ARMS = (*VERSIONS, 'Combine', 'Plan')
KINDS = plan.KINDS


def search(field, targets, lot, version, slip=None, fade=plan.FADE, ahead=AHEAD, trace=None):
    """One search by walkers that go straight on until something smells. Returns targets found, cells visited, targets found by tick 40."""
    visits, finds = version
    near_, k, start, cells = field.next, field.k, field.start, len(field.next)
    pos, head, own, last = [start] * k, [None] * k, [{start: 0} for _ in range(k)], {start: 0}
    noses = [[0] * cells] * k if finds else [[0] * cells for _ in range(k)]      # one shared map of scent, or one each
    left, fading, early = set(targets) - {start}, {}, None
    fresh = [(None, start)] if start in targets else []                          # the first cell belongs to everybody
    for t, row in enumerate(lot, 1):
        for a, j, w in fading.pop(t, ()):
            noses[a][j] -= w
        for owner, i in fresh:
            for a in ([0] if finds else range(k) if owner is None else [owner]):
                nose, gone = noses[a], fading.setdefault(t + fade, [])
                for j, w in field.smell[i]:
                    nose[j] += w; gone.append((a, j, w))
        moves = []
        for a in range(k):
            near, mine, nose, u = near_[pos[a]], own[a], noses[a], row[a]
            o = [q for q in plan.D4 if t - mine.get(near[q], -9999) > fade] or plan.D4
            if visits:
                o = [q for q in o if t - last.get(near[q], -9999) > fade] or o
            best = max(nose[near[q]] for q in o)
            if best > 0:
                o = [q for q in o if nose[near[q]] == best]
                d = o[int(u * len(o))]
            elif len(o) > 1 and head[a] in o:
                d = head[a] if u < ahead else o[int((u - ahead) / (1 - ahead) * len(o))]
            else:
                d = o[int(u * len(o))]
            head[a] = d
            moves.append((d + slip[t - 1][a]) % 4 if slip else d)
        for a, d in enumerate(moves):
            pos[a] = near_[pos[a]][d]
        fresh = []
        for a, i in enumerate(pos):
            own[a][i] = last[i] = t
            if i in left:
                left.remove(i); fresh.append((a, i))
        if trace is not None:
            trace.append(moves)
        if t == 40:
            early = len(targets) - len(left)
    return len(targets) - len(left), len(last), early


# ---------------------------------------------------------------------------------------------------- gates
def gate1(field, targets, lot, slip, combine):
    """Sharing both and never preferring to go straight on is Combine. (Plan needs no check: it is SWARM-PLAN-001's own function.)"""
    return search(field, targets, lot, (1, 1), slip, ahead=0) == combine


def gate2(numbers):
    """A single walker has nobody to share with: all four versions must take the same steps."""
    f = plan.Field(40, 1, 80, 4)
    for kind in KINDS:
        for m in numbers:
            targets, lot, steps = plan.pilot.world(m, KINDS[kind]), plan.lots(f, m), []
            for v in VERSIONS.values():
                t = []; search(f, targets, lot, v, trace=t); steps.append(t)
            if any(s != steps[0] for s in steps):
                return False
    return True


def gate3():
    f = plan.Field(5, 2, 3, 1, ticks=6)
    for number in range(4):
        lot, slip = plan.lots(f, number), plan.slips_at(plan.slip_lots(f, number), 20)
        for v in VERSIONS.values():
            r = [search(f, set(c), lot, v, slip) for c in combinations(range(25), 3)]
            if len(r) != 2300 or sum(Fraction(3 - x[0], 25 - x[1]) for x in r) != Fraction(3, 25) * 2300:
                return False
    return True


# -------------------------------------------------------------------------------------------------- verdict
def judge(T):
    """T[field, kind, slips, arm] = (targets found, targets there), summed over the maps. Whole numbers only."""
    s, p = 'scattered', 'patches'
    def points(f, k, c, a, b):                      # 100 x difference, and the size of one point
        (x, n), (y, m) = T[f, k, c, a], T[f, k, c, b]; assert n == m > 0
        return 100 * (x - y), n
    def least(bar, *arg):  d, one = points(*arg); return 10 * d >= round(10 * bar) * one
    def below(bar, *arg):  d, one = points(*arg); return 10 * d < round(10 * bar) * one
    both, alone = 'Shares both', 'Alone'
    return {
        'S1': least(2, 'first', s, 0, alone, 'Combine') and least(6, 'first', p, 0, alone, 'Combine'),
        'S2': least(4, 'first', s, 0, alone, 'Shares finds') and least(.5, 'first', p, 0, alone, 'Shares finds'),
        'S3': least(1.5, 'first', s, 0, 'Shares visits', alone),
        'S4': least(1, 'first', p, 0, both, alone) and below(5, 'first', p, 0, both, alone)
              and below(1.5, 'first', s, 0, both, alone) and below(1.5, 'first', s, 0, alone, both),
        'S5': least(1.5, 'first', p, 0, both, 'Plan'),
        'S6': least(.5, 'first', s, 5, alone, 'Plan') and least(15, 'first', p, 5, alone, 'Plan'),
        'S7': all(points('large', k, 0, alone, 'Combine')[0] > 0 for k in (s, p)) and points('large', p, 0, both, alone)[0] > 0 and below(5, 'large', p, 0, both, alone),
        'S8': least(5, 'crowd', p, 0, both, alone),
    }


def selftest():
    """Every comparison in judge(), at its bar (must hold) and one target worse (must fall)."""
    s, p, one = 'scattered', 'patches', 163840; pt = lambda x, n=one: -(-round(10 * x) * n // 1000)
    size = {'first': one, 'large': 92160, 'crowd': 40960}; A = 50000
    base = {(f, k, c, a): [A, size[f]] for f in size for k in (s, p) for c in (0, 5) for a in ARMS}
    def put(d, key, x): d[key] = [x, d[key][1]]
    for key, x in {('first', s, 0, 'Combine'): A - pt(2), ('first', p, 0, 'Combine'): A - pt(6), ('first', s, 0, 'Shares finds'): A - pt(4), ('first', p, 0, 'Shares finds'): A - pt(.5),
                   ('first', s, 0, 'Shares visits'): A + pt(1.5), ('first', p, 0, 'Shares both'): A + pt(1), ('first', p, 0, 'Plan'): A + pt(1) - pt(1.5), ('first', s, 5, 'Plan'): A - pt(.5), ('first', p, 5, 'Plan'): A - pt(15),
                   ('large', s, 0, 'Combine'): A - 1, ('large', p, 0, 'Combine'): A - 1, ('large', p, 0, 'Shares both'): A + 1, ('crowd', p, 0, 'Shares both'): A + pt(5, 40960)}.items():
        put(base, key, x)
    checks = {'all hold at their bars': all(judge(base).values())}
    def worse(q, key, x):
        t = dict(base); put(t, key, x); checks[f'{q}: {key} at {x}'] = not judge(t)[q]
    for q, key, by in (('S1', ('first', s, 0, 'Combine'), 1), ('S1', ('first', p, 0, 'Combine'), 1), ('S2', ('first', s, 0, 'Shares finds'), 1), ('S2', ('first', p, 0, 'Shares finds'), 1), ('S3', ('first', s, 0, 'Shares visits'), -1),
                       ('S4', ('first', p, 0, 'Shares both'), -1), ('S5', ('first', p, 0, 'Plan'), 1), ('S6', ('first', s, 5, 'Plan'), 1), ('S6', ('first', p, 5, 'Plan'), 1), ('S7', ('large', s, 0, 'Combine'), 1),
                       ('S7', ('large', p, 0, 'Combine'), 1), ('S7', ('large', p, 0, 'Shares both'), -1), ('S8', ('crowd', p, 0, 'Shares both'), -1)):
        worse(q, key, base[key][0] + by)
    worse('S4', ('first', p, 0, 'Shares both'), A + pt(5)); worse('S4', ('first', s, 0, 'Shares both'), A + pt(1.5)); worse('S4', ('first', s, 0, 'Shares both'), A - pt(1.5))
    worse('S7', ('large', p, 0, 'Shares both'), A + pt(5, 92160))
    wrong = [n for n, ok in checks.items() if not ok]
    print(f'selftest: {len(checks) - len(wrong)} of {len(checks)} checks of the bars as expected', *wrong, sep='\n  ' if wrong else '')
    g2, g3 = gate2(range(8)), gate3(); print('G2 on 8 maps:', g2, '| G3, exact on 2,300 small maps:', g3)
    return not wrong and g2 and g3


# ------------------------------------------------------------------------------------------------------ run
def one(f, targets, lot, slip, versions):
    r = {n: search(f, targets, lot, v, slip) for n, v in versions.items()}
    return {**r, 'Combine': plan.walk(f, targets, lot, 'Combine', slip), 'Plan': plan.walk(f, targets, lot, 'Plan', slip)}


def show(title, part, f):
    print(title)
    for c in sorted({r[3] for r in part}):
        for kind in KINDS:
            v = [r[4] for r in part if r[3] == c and r[1] == kind]
            print(f'  slips {c:g}  {kind:9s} ' + ''.join(f'{a:>15s} {100*sum(x[a][0] for x in v)/f.targets/len(v):5.2f}({100*sum(x[a][1] for x in v)/f.n**2/len(v):5.2f})' for a in ARMS))


def main():
    ap = argparse.ArgumentParser()
    for flag in ('--sabotage', '--selftest', '--save'):
        ap.add_argument(flag, action='store_true')
    ap.add_argument('--base', type=int); ap.add_argument('--maps', type=int, default=100); ap.add_argument('--walkers', type=int, default=8)
    ap.add_argument('--ticks', type=int, default=160); ap.add_argument('--fade', type=int, default=20); ap.add_argument('--slips', type=float, nargs='+', default=[0])
    a = ap.parse_args()
    if min(a.maps, a.walkers, a.ticks, a.fade) < 1:                              # with --fade 0 scent never went away (found by ChatGPT, 2026-12-26)
        ap.error('--maps, --walkers, --ticks and --fade must be at least 1')
    if a.selftest:
        return 0 if selftest() else 1
    if a.base is not None:
        f = plan.Field(40, a.walkers, 80, 4, a.ticks); part = []
        for kind in KINDS:
            for m in range(a.base, a.base + a.maps):
                targets, lot, table = plan.pilot.world(m, KINDS[kind]), plan.lots(f, m), plan.slip_lots(f, m)
                for c in a.slips:
                    r = {n: search(f, targets, lot, v, plan.slips_at(table, c), a.fade) for n, v in VERSIONS.items()}
                    part.append(('first', kind, m, c, r))
        print(f'NOT the registered run. Maps {a.base} to {a.base + a.maps - 1}, {a.walkers} walkers, {a.ticks} ticks, marks and scent last {a.fade}. Targets found in % (cells visited in %)')
        for c in a.slips:
            for kind in KINDS:
                v = [r[4] for r in part if r[3] == c and r[1] == kind]; d = [1.25 * (x['Shares both'][0] - x['Alone'][0]) for x in v]; mean = sum(d) / len(d)
                print(f'  slips {c:g}  {kind:9s} ' + ''.join(f'{n:>15s} {1.25*sum(x[n][0] for x in v)/len(v):5.2f}({sum(x[n][1] for x in v)/16/len(v):5.2f})' for n in VERSIONS)
                      + f'   sharing both adds {mean:+.2f} (standard error {sqrt(sum((x - mean) ** 2 for x in d) / max(1, len(d) - 1) / len(d)):.2f})')
        return 0
    versions = dict.fromkeys(VERSIONS, (0, 0)) if a.sabotage else VERSIONS
    print(f'SWARM-SHARE-001{" SABOTAGED: nobody shares anything" if a.sabotage else ""}. Maps {BASE} + 0 to 2047; larger field + 3000 to 3511; crowd + 4000 to 4511')
    if not (gate2(range(BASE, BASE + 256)) and gate3()):
        print('GATE G2 or G3 FAILED: nothing is judged'); return 1
    print('G1 Combine as in SWARM-PLAN-001 on every map: checked while running. G2 one walker, four versions, the same steps on 512 maps: True. G3 exact on 2,300 small maps: True')
    fields = {'first': (plan.Field(40, 8, 80, 4), range(BASE, BASE + 2048), (0, 5)), 'large': (plan.Field(60, 16, 180, 9), range(BASE + 3000, BASE + 3512), (0,)),
              'crowd': (plan.Field(40, 32, 80, 4, ticks=40), range(BASE + 4000, BASE + 4512), (0,))}
    rows = []
    for name, (f, numbers, slips) in fields.items():
        for kind in KINDS:
            for m in numbers:
                targets = plan.pilot.world(m, KINDS[kind]) if f.n == 40 else f.world(m, kind); lot, table = plan.lots(f, m), plan.slip_lots(f, m)
                for c in slips:
                    slip = plan.slips_at(table, c); rows.append((name, kind, m, c, one(f, targets, lot, slip, versions)))
                    if name == 'first' and not gate1(f, targets, lot, slip, rows[-1][4]['Combine']):
                        raise SystemExit(f'GATE G1 FAILED on {kind} map {m}: nothing is judged')
    raw = 'field,kind,map,slips,' + ','.join(f'{n} found,{n} visited' for n in ARMS) + '\n' + ''.join(f'{f},{k},{m},{c},' + ','.join(f'{v[n][0]},{v[n][1]}' for n in ARMS) + '\n' for f, k, m, c, v in rows)
    if a.save and not a.sabotage:
        OUT.mkdir(parents=True, exist_ok=True); (OUT / 'raw.csv').write_text(raw, newline='\n')
    print('\nTargets found in % (cells visited in %); slips in 100 steps')
    for name, title in (('first', '40 x 40, 8 walkers, 160 ticks, 2,048 maps of each kind'), ('large', '60 x 60, 16 walkers, 160 ticks, 512 maps of each kind'), ('crowd', '40 x 40, 32 walkers, 40 ticks, 512 maps of each kind')):
        show(title, [r for r in rows if r[0] == name], fields[name][0])
    print('\nPaired differences in points, mean and 99% interval over maps (they show how far a total carries, they decide nothing)')
    for name, c, x, y in (('first', 0, 'Alone', 'Combine'), ('first', 0, 'Shares finds', 'Alone'), ('first', 0, 'Shares visits', 'Alone'), ('first', 0, 'Shares both', 'Alone'), ('first', 0, 'Shares both', 'Plan'),
                          ('first', 5, 'Alone', 'Plan'), ('first', 5, 'Shares both', 'Alone'), ('large', 0, 'Alone', 'Combine'), ('large', 0, 'Shares both', 'Alone'), ('crowd', 0, 'Shares visits', 'Alone'), ('crowd', 0, 'Shares finds', 'Alone'), ('crowd', 0, 'Shares both', 'Alone')):
        for kind in KINDS:
            t = fields[name][0].targets; d = [100 * (r[4][x][0] - r[4][y][0]) / t for r in rows if r[0] == name and r[1] == kind and r[3] == c]
            m = sum(d) / len(d); h = 2.576 * sqrt(sum((z - m) ** 2 for z in d) / (len(d) - 1) / len(d))
            print(f'  {name} slips {c}  {kind:9s} {x + " minus " + y:28s} {m:+7.2f}  [{m - h:+.2f}, {m + h:+.2f}]')
    T = {}
    for f, k, _, c, v in rows:
        for n in ARMS:
            x = T.setdefault((f, k, c, n), [0, 0]); x[0] += v[n][0]; x[1] += fields[f][0].targets
    outcome, digest = judge(T), hashlib.sha256(raw.encode()).hexdigest(); print()
    for q, held in outcome.items():
        print(q, 'HELD' if held else 'REFUTED')
    got = (tuple(q for q, held in outcome.items() if held), digest)
    print(f'VERDICT {len(got[0])} of {len(outcome)} as registered\nDIGEST {digest}')
    print('as recorded' if got == RECORDED else 'NOT the recorded outcome' if RECORDED else 'no outcome is recorded yet')
    return 0 if got == RECORDED else 1


if __name__ == '__main__':
    sys.exit(main())
