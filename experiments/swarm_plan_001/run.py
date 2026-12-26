"""SWARM-PLAN-001: do shared marks beat a plan written beforehand? docs/SWARM-PLAN-001_PREREG.md. Standard library only.

  python experiments/swarm_plan_001/run.py              the registered run (a few minutes); exit 0 only on the recorded outcome
  python experiments/swarm_plan_001/run.py --sabotage   every slip is ignored; P2, P3 and P5 must fall, exit 1
  python experiments/swarm_plan_001/run.py --selftest   every bar, one target above and below; a few seconds
  python experiments/swarm_plan_001/run.py --base 123 --maps 100 --slips 3 4      other maps, slips in 100 steps: a table, no verdict
"""
import argparse, hashlib, sys
from fractions import Fraction
from itertools import combinations
from math import sqrt
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'swarm_001'))
import pilot  # ChatGPT's SWARM-001: its maps, and its own three rules as a check (G1)

REGISTRATION = '0f2b81756ec5b54b5d9a8fbfc2378df3e36e0ef9'
BASE = int(REGISTRATION[:7], 16) * 1000
OUT = HERE.parents[1] / 'results' / 'swarm_plan_001'
RECORDED = (('P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9'), '0ec35cc0f3f879d40c2366ca8de8ddb87b6af54ac4e4e8064af3c9efb3e554cd')

FADE, KEEP, TICKS = 20, 0.8, 160
KINDS = {'scattered': 'uniform', 'patches': 'clustered'}
#         name: shares marks, follows scent, goes straight on, plan (1: a list of steps, 2: with the true position)
RULES = {'Personal': (0, 0, 0, 0), 'Avoid': (1, 0, 0, 0), 'Follow': (0, 1, 0, 0), 'Combine': (1, 1, 0, 0), 'Loner': (0, 0, 1, 0),
         'Spread': (1, 0, 1, 0), 'Team': (1, 1, 1, 0), 'Plan': (0, 0, 0, 1), 'Plan+position': (0, 0, 0, 2)}
MARKS = ('Avoid', 'Follow', 'Combine', 'Spread', 'Team')
BLIND = tuple(r for r, v in RULES.items() if not v[1])   # rules that ignore finds
SLIPS, LOST = (0, 1, 2, 5, 10), 'lost'
D4 = (0, 1, 2, 3)                                        # down, up, right, left


class Field:
    def __init__(self, n, walkers, targets, patches, ticks=TICKS):
        self.n, self.k, self.targets, self.patches, self.ticks = n, walkers, targets, patches, ticks
        cell = self.cell = lambda x, y: (x % n) * n + y % n
        self.start = cell(n // 2, n // 2)
        self.next = [[cell(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))] for x in range(n) for y in range(n)]
        self.smell = [[(cell(x + a, y + b), 5 - abs(a) - abs(b)) for a in range(-4, 5) for b in range(-4, 5) if abs(a) + abs(b) < 5]
                      for x in range(n) for y in range(n)]
        high, half, self.plan, self.way = -(-ticks // n), (walkers + 1) // 2, [], []
        for a in range(walkers):
            out, go = (0, high * a) if a < half else (1, high * (a - half) + 1)
            steps, along = [out] * go, 0
            while len(steps) < ticks:
                steps.append(out if along == n - 1 else 2)
                along = 0 if along == n - 1 else along + 1
            way = [self.start]
            for d in steps[:ticks]:
                way.append(self.next[way[-1]][d])
            self.plan.append(steps[:ticks]); self.way.append(way)

    def apart(self, i, j):
        n = self.n; a, b = abs(i // n - j // n), abs(i % n - j % n)
        return min(a, n - a) + min(b, n - b)

    def world(self, number, kind):
        """pilot.world for a field of any size."""
        r, n = Random(number), self.n
        if kind == 'scattered':
            return set(r.sample(range(n * n), self.targets))
        found, each = set(), self.targets // self.patches
        for _ in range(self.patches):
            while True:
                i = r.choice(range(n * n))
                pool = [j for j in (self.cell(i // n + a, i % n + b) for a in range(-3, 4) for b in range(-3, 4)) if j not in found]
                if len(pool) >= each:
                    break
            found.update(r.sample(pool, each))
        return found


def lots(field, number):
    r = Random(10000 + number)
    return [[r.random() for _ in range(field.k)] for _ in range(field.ticks)]


def slip_lots(field, number):
    r = Random(20000 + number)
    return [[(r.random(), 1 + int(3 * r.random())) for _ in range(field.k)] for _ in range(field.ticks)]


def slips_at(table, per100):
    """0: the step goes where it was meant to; 1 to 3: it ends in that many directions further on."""
    return [[turn if u * 100 < per100 else 0 for u, turn in row] for row in table] if per100 else None


def walk(field, targets, lot, rule, slip=None, stop=None, trace=None):
    """One search. Returns targets found, cells visited, targets found by tick 40. All walkers decide first, then all move."""
    shared, scent, straight, plan = RULES[rule]
    ahead, k, start = field.next, field.k, field.start
    pos, head, own, last = [start] * k, [None] * k, [{start: 0} for _ in range(k)], {start: 0}
    left, smell, fading, item, early = set(targets) - {start}, [0] * len(ahead), {}, [1] * k, None
    fresh = [start] if start in targets else []
    for t, row in enumerate(lot, 1):
        if scent:
            for j, w in fading.pop(t, ()):
                smell[j] -= w
            for i in fresh:
                for j, w in field.smell[i]:
                    smell[j] += w
                fading.setdefault(t + FADE, []).extend(field.smell[i])
        moves = []
        for a in range(k):
            if stop and t > stop[a]:
                moves.append(None); continue
            near, mine = ahead[pos[a]], own[a]
            if plan == 1:
                d = field.plan[a][t - 1]
            elif plan == 2:
                way = field.way[a]
                while item[a] < field.ticks and way[item[a]] in mine:
                    item[a] += 1
                d = min(D4, key=lambda q: field.apart(near[q], way[item[a]]))
            else:
                o = [q for q in D4 if t - mine.get(near[q], -99) > FADE] or D4
                if shared:
                    o = [q for q in o if t - last.get(near[q], -99) > FADE] or o
                if scent:
                    best = max(smell[near[q]] for q in o)
                    o = [q for q in o if smell[near[q]] == best]
                u = row[a]
                if straight and len(o) > 1 and head[a] in o:
                    d = head[a] if u < KEEP else o[int((u - KEEP) / (1 - KEEP) * len(o))]
                else:
                    d = o[int(u * len(o))]
            head[a] = d
            moves.append((d + slip[t - 1][a]) % 4 if slip else d)
        fresh = []
        for a, d in enumerate(moves):
            if d is not None:
                pos[a] = ahead[pos[a]][d]
        for a, d in enumerate(moves):
            if d is not None:
                i = pos[a]; own[a][i] = last[i] = t
                if i in left:
                    left.remove(i); fresh.append(i)
        if trace is not None:
            trace.append(moves)
        if t == 40:
            early = len(targets) - len(left)
    return len(targets) - len(left), len(last), early


# ---------------------------------------------------------------------------------------------------- gates
def gate1(field, number, kind, targets, lot):
    same = field.world(number, kind) == targets
    for rule, mode in (('Personal', 'personal'), ('Avoid', 'avoid'), ('Follow', 'follow')):
        same &= walk(field, targets, lot, rule) == pilot.run(targets, lot, mode)
    return same


def gate2():
    """Statements 1 and 2 of the registration, exactly, over all 2,300 scattered maps of a 5 x 5 field."""
    f = Field(5, 2, 3, 1, ticks=6)
    for number in range(4):
        lot, slip = lots(f, number), slips_at(slip_lots(f, number), 20)
        for rule in RULES:
            r = [walk(f, set(c), lot, rule, slip) for c in combinations(range(25), 3)]
            if sum(Fraction(3 - x[0], 25 - x[1]) for x in r) != Fraction(3, 25) * 2300:
                return False
            if rule in BLIND and 25 * sum(x[0] for x in r) != 3 * sum(x[1] for x in r):
                return False
    return len(r) == 2300


def off(pairs, targets, cells):
    """Share of targets found minus share of the field visited, in points: mean and standard error."""
    d = [100 * x / targets - 100 * c / cells for x, c in pairs]; m = sum(d) / len(d)
    return m, sqrt(sum((x - m) ** 2 for x in d) / (len(d) - 1) / len(d))


# -------------------------------------------------------------------------------------------------- verdict
def judge(T, each=40960):
    """T[field, kind, condition, rule] = targets found, summed over the maps. Whole numbers only."""
    s, p = 'scattered', 'patches'
    lead = lambda k, c, a, b, bar: 100 * (T['small', k, c, a] - T['small', k, c, b]) >= bar * each
    all_marks = lambda k, c, a, bar: all(lead(k, c, a, m, bar) for m in MARKS)
    both = lambda r: T['small', s, 0, r] + T['small', p, 0, r]
    large = lambda k, c, r: T['large', k, c, r]
    return {
        'P1': all_marks(s, 0, 'Plan', 15) and all_marks(p, 0, 'Plan', 2),
        'P2': lead(s, 5, 'Spread', 'Plan', 2) and lead(p, 5, 'Team', 'Plan', 15),
        'P3': lead(p, 1, 'Team', 'Plan', 2) and all_marks(s, 1, 'Plan', 4),
        'P4': all_marks(s, 5, 'Plan+position', 8),
        'P5': 100 * (T['small', p, 5, 'Team'] - T['small', p, 0, 'Team']) >= each,
        'P6': 100 * (both('Loner') - both('Avoid')) >= 2 * each,
        'P7': all_marks(s, LOST, 'Plan', 5),
        'P8': lead(p, 0, 'Follow', 'Avoid', 2),
        'P9': all(large(k, 0, 'Plan') > large(k, 0, m) for k in (s, p) for m in MARKS)
              and large(s, 5, 'Spread') > large(s, 5, 'Plan') and large(p, 5, 'Team') > large(p, 5, 'Plan'),
    }


def selftest():
    """Every comparison in judge(), exactly at its bar (must hold) and one target worse (must fall)."""
    s, p = 'scattered', 'patches'
    pt = lambda x, each=40960: -(-x * each // 100)       # the fewest targets that reach x points
    t = {('small', k, c, r): 20000 for k in (s, p) for c in SLIPS + (LOST,) for r in RULES}
    t.update({('large', k, c, r): 20000 for k in (s, p) for c in (0, 5) for r in RULES})
    for m in MARKS:                                      # P1, P3, P4, P7, P9: the plan leads each marks rule by exactly its bar
        t['small', s, 0, m] = 20000 - pt(15); t['small', p, 0, m] = 20000 - pt(2)
        t['small', s, 1, m] = 20000 - pt(4); t['small', s, LOST, m] = 20000 - pt(5)
        t['large', s, 0, m] = t['large', p, 0, m] = 19999
    t['small', s, 5, 'Plan+position'] = 20000 + pt(8)
    t['small', s, 5, 'Plan'] = 20000 - pt(2); t['small', p, 5, 'Plan'] = 20000 - pt(15)               # P2
    t['small', p, 1, 'Plan'] = 20000 - pt(2)                                                          # P3
    t['large', s, 5, 'Plan'] = t['large', p, 5, 'Plan'] = 19999                                       # P9
    t['small', p, 0, 'Avoid'] = t['small', p, 0, 'Follow'] - pt(2)                                    # P8
    t['small', s, 0, 'Loner'] = t['small', s, 0, 'Avoid']                                             # P6, over both kinds
    t['small', p, 0, 'Loner'] = t['small', p, 0, 'Avoid'] + pt(1, 81920)
    at_p5 = dict(t); at_p5['small', p, 0, 'Team'] = 20000 - pt(1)                                     # P5 has its own table
    checks = {'every prediction holds at its bar': all(judge(t).values()), 'P5 holds at its bar': judge(at_p5)['P5']}
    worse = [('P1', ('small', s, 0, m)) for m in MARKS] + [('P1', ('small', p, 0, m)) for m in MARKS if m != 'Avoid']
    worse += [(q, ('small', s, c, m)) for q, c in (('P3', 1), ('P4', 5), ('P7', LOST)) for m in MARKS]
    worse += [('P9', ('large', k, 0, m)) for k in (s, p) for m in MARKS] + [('P9', ('large', k, 5, 'Plan')) for k in (s, p)]
    worse += [('P2', ('small', s, 5, 'Plan')), ('P2', ('small', p, 5, 'Plan')), ('P3', ('small', p, 1, 'Plan')), ('P8', ('small', p, 0, 'Avoid')), ('P6', ('small', s, 0, 'Avoid'))]
    for q, key in worse:
        checks[f'{q} falls when {key} finds one more'] = not judge({**t, key: t[key] + 1})[q]
    key = 'small', p, 0, 'Avoid'
    checks['P1 falls when Avoid on patches comes too close'] = not judge({**t, key: 20000 - pt(2) + 1})['P1']
    key = 'small', p, 0, 'Team'
    checks['P5 falls when Team without slips finds one more'] = not judge({**at_p5, key: at_p5[key] + 1})['P5']
    wrong = [name for name, ok in checks.items() if not ok]
    print(f'selftest: {len(checks) - len(wrong)} of {len(checks)} checks of the bars as expected', *wrong, sep='\n  ' if wrong else '')
    exact = gate2(); print('G2, exact on 2,300 small maps:', exact)
    return not wrong and exact


# ------------------------------------------------------------------------------------------------------ run
def study(small, large, sabotage=False):
    """Rows (field, kind, map, condition, {rule: (found, visited, early)}) in a fixed order."""
    for name, f, numbers, conditions in (('small', Field(40, 8, 80, 4), small, SLIPS + (LOST,)), ('large', Field(60, 16, 180, 9), large, (0, 5))):
        for kind in KINDS:
            for m in numbers:
                targets = pilot.world(m, KINDS[kind]) if name == 'small' else f.world(m, kind)
                lot, table = lots(f, m), slip_lots(f, m)
                if name == 'small' and not gate1(f, m, kind, targets, lot):
                    raise SystemExit(f'GATE G1 FAILED on {kind} map {m}: nothing is judged')
                gone = Random(30000 + m).sample(range(f.k), f.k // 2)
                for c in conditions:
                    slip = None if c == LOST or sabotage else slips_at(table, c)
                    stop = [80 if a in gone else TICKS for a in range(f.k)] if c == LOST else None
                    yield name, kind, m, c, {r: walk(f, targets, lot, r, slip, stop) for r in RULES}


def show(rows, names, conditions, cells, targets):
    for kind in KINDS:
        print(f'  {kind:9s}  ' + ''.join(f'{r:>14s}' for r in RULES))
        for c in conditions:
            part = [v for f, k, _, x, v in rows if f == names and k == kind and x == c]
            label = 'half lost' if c == LOST else f'slips {c:g}'
            print(f'   {label:9s} ' + ''.join(f'{100*sum(v[r][0] for v in part)/targets/len(part):7.2f}({100*sum(v[r][1] for v in part)/cells/len(part):5.2f})' for r in RULES))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sabotage', action='store_true'); ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--base', type=int); ap.add_argument('--maps', type=int, default=100); ap.add_argument('--slips', type=float, nargs='+', default=[0, 5])
    ap.add_argument('--save', action='store_true', help='write raw.csv')
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    if a.base is not None:
        f = Field(40, 8, 80, 4); rows = []
        for kind in KINDS:
            for m in range(a.base, a.base + a.maps):
                targets, lot, table = pilot.world(m, KINDS[kind]), lots(f, m), slip_lots(f, m)
                rows += [('small', kind, m, c, {r: walk(f, targets, lot, r, slips_at(table, c)) for r in RULES}) for c in a.slips]
        print(f'NOT the registered run. Maps {a.base} to {a.base + a.maps - 1} of each kind; targets found in % (cells visited in %)')
        show(rows, 'small', a.slips, 1600, 80)
        return 0
    if not gate2():
        print('GATE G2 FAILED: nothing is judged'); return 1
    print(f'SWARM-PLAN-001{" SABOTAGED: every slip is ignored" if a.sabotage else ""}. Maps {BASE} + 0 to 511 and, on the larger field, + 600 to 855')
    print('G1 as pilot.run on every map: checked while running. G2 exact on 2,300 small maps: True')
    rows = list(study(range(BASE, BASE + 512), range(BASE + 600, BASE + 856), a.sabotage))
    raw = 'field,kind,map,condition,' + ','.join(f'{r} found,{r} visited' for r in RULES) + '\n' + ''.join(
        f'{f},{k},{m},{c},' + ','.join(f'{v[r][0]},{v[r][1]}' for r in RULES) + '\n' for f, k, m, c, v in rows)
    if a.save and not a.sabotage:
        OUT.mkdir(parents=True, exist_ok=True); (OUT / 'raw.csv').write_text(raw, newline='\n')
    print('\nTargets found in % (cells visited in %), 40 x 40, 8 walkers, 512 maps of each kind; slips in 100 steps')
    show(rows, 'small', SLIPS + (LOST,), 1600, 80)
    print('\nThe larger field, 60 x 60, 16 walkers, 256 maps of each kind')
    show(rows, 'large', (0, 5), 3600, 180)

    worst, least = 0, 99
    for kind in KINDS:
        for c in SLIPS + (LOST,):
            part = [v for f, k, _, x, v in rows if f == 'small' and k == kind and x == c]
            for r in RULES:
                m, e = off([v[r][:2] for v in part], 80, 1600)
                if r in BLIND:
                    worst = max(worst, abs(m) / e)
                elif kind == 'patches':
                    least = min(least, m)
    g3 = worst <= 4 and least >= 10
    print(f'\nG3 {"holds" if g3 else "FAILED"}: rules that ignore finds are at most {worst:.2f} standard errors from their share of the field; '
          f'Follow, Combine and Team on patches are at least {least:.2f} points above theirs')
    if not g3:
        print('nothing is judged'); return 1

    T = {}
    for f, k, _, c, v in rows:
        for r in RULES:
            T[f, k, c, r] = T.get((f, k, c, r), 0) + v[r][0]
    print('\nPaired differences in points, mean and 99% interval over maps (they show how far a total carries, they decide nothing)')
    for kind, c, x, y in (('scattered', 0, 'Plan', 'Spread'), ('patches', 0, 'Plan', 'Team'), ('scattered', 1, 'Plan', 'Spread'), ('patches', 1, 'Team', 'Plan'), ('scattered', 5, 'Spread', 'Plan'),
                          ('patches', 5, 'Team', 'Plan'), ('scattered', 5, 'Plan+position', 'Spread'), ('patches', 5, 'Team', 'Plan+position'), ('scattered', 0, 'Loner', 'Avoid'), ('patches', 0, 'Loner', 'Avoid'), ('patches', 0, 'Follow', 'Avoid')):
        d = [1.25 * (v[x][0] - v[y][0]) for f, k, _, q, v in rows if f == 'small' and k == kind and q == c]
        m = sum(d) / len(d); h = 2.576 * sqrt(sum((z - m) ** 2 for z in d) / (len(d) - 1) / len(d))
        print(f'  {kind:9s} slips {c:<2} {x + " minus " + y:28s} {m:+7.2f}  [{m - h:+.2f}, {m + h:+.2f}]')
    outcome = judge(T); digest = hashlib.sha256(raw.encode()).hexdigest()
    print()
    for q, held in outcome.items():
        print(q, 'HELD' if held else 'REFUTED')
    got = (tuple(q for q, held in outcome.items() if held), digest)
    print(f'VERDICT {len(got[0])} of {len(outcome)} as registered\nDIGEST {digest}')
    print('as recorded' if got == RECORDED else 'NOT the recorded outcome' if RECORDED else 'no outcome is recorded yet')
    return 0 if got == RECORDED else 1


if __name__ == '__main__':
    sys.exit(main())
