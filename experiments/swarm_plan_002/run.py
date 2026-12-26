"""SWARM-PLAN-002: SWARM-PLAN-001's nine predictions on new maps, every check spelled out. docs/SWARM-PLAN-002_PREREG.md. Standard library only.

  python experiments/swarm_plan_002/run.py                    the registered run (about 5 minutes); exit 0 only on the recorded outcome
  python experiments/swarm_plan_002/run.py --sabotage slips   every slip is ignored: P2, P3, P5, P9 and P10 must fall, exit 1
  python experiments/swarm_plan_002/run.py --sabotage finds   Follow, Combine and Team cannot smell finds: G3b must fail, nothing is judged, exit 1
  python experiments/swarm_plan_002/run.py --selftest         every bar and every check, just met and just missed; a few seconds
"""
import argparse, hashlib, importlib.util, sys
from math import sqrt
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('swarm_plan_001', HERE.parent / 'swarm_plan_001' / 'run.py')
one = importlib.util.module_from_spec(spec); spec.loader.exec_module(one)   # SWARM-PLAN-001: fields, maps, rules, walks, G1, G2, P1 to P9. Imported, not changed

REGISTRATION = '96ea620cc9563928753eb3e141b1a8db8eb1a8d9'
BASE = int(REGISTRATION[:7], 16) * 1000
OUT = HERE.parents[1] / 'results' / 'swarm_plan_002'
RECORDED = (('P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9', 'P10'), 'e15f8f6b9360a9390d0d9652a9207eed4ee383606b99e3416c6a694391e712d5')
#         field, first map, maps of each kind, conditions: slips in 100 steps, or half of the walkers lost
PANEL = {'small': (one.Field(40, 8, 80, 4), 0, 512, (0, 1, 2, 5, 10, one.LOST)), 'large': (one.Field(60, 16, 180, 9), 600, 256, (0, 1, 5))}
COUNTS, LIMIT = {'G1': 1024, 'G3a': 108, 'G3b': 27}, 4                       # what the registration says must be counted; standard errors
IGNORE, USE = one.BLIND, ('Follow', 'Combine', 'Team')
NOSELESS = {'Follow': 'Personal', 'Combine': 'Avoid', 'Team': 'Spread'}      # --sabotage finds


# ------------------------------------------------------------------------------------------------ the checks
def yardstick(rows):
    """Targets found in % minus cells visited in %, in standard errors: (value, where) for every comparison of G3a and of G3b."""
    a, b = [], []
    for name, (f, _, _, conditions) in PANEL.items():
        for kind in one.KINDS:
            for c in conditions:
                part = [v for n, k, _, x, v in rows if (n, k, x) == (name, kind, c)]
                for rule in one.RULES:
                    points, error = one.off([v[rule][:2] for v in part], f.targets, f.n ** 2)
                    where = f'{rule}, {name} field, {kind}, {"half lost" if c == one.LOST else f"slips {c}"}'
                    if rule in IGNORE:
                        a.append((abs(points) / error, where))
                    elif rule in USE and kind == 'patches':
                        b.append((points / error, where))
    return a, b


def failures(g1, g2, a, b):
    """Every reason not to judge. g1: one True or False per map; a, b: from yardstick()."""
    out = [f'{q}: {len(x)} counted, {COUNTS[q]} registered' for q, x in (('G1', g1), ('G3a', a), ('G3b', b)) if len(x) != COUNTS[q]]
    out += ['G1: a walk differs from pilot.run'] * (not all(g1)) + ['G2: not exact'] * (g2 is not True)
    out += [f'G3a: {where} lies {x:.2f} standard errors from its share' for x, where in a if not x <= LIMIT]
    out += [f'G3b: {where} lies only {x:.2f} standard errors above its share' for x, where in b if not x > LIMIT]
    return out


def judge(T):
    """T[field, kind, condition, rule] = targets found, summed over the maps. P1 to P9 by SWARM-PLAN-001's own function; P10 is P3 on the larger field."""
    lead = lambda kind, x, y, bar: 100 * (T['large', kind, 1, x] - T['large', kind, 1, y]) >= bar * 46080
    return {**one.judge(T), 'P10': lead('patches', 'Team', 'Plan', 2) and all(lead('scattered', 'Plan', m, 4) for m in one.MARKS)}


def selftest():
    ok = one.selftest(); checks = {}                                         # every bar of P1 to P9, and G2
    pt = lambda x: -(-x * 46080 // 100)                                      # the fewest targets that reach x points
    t = {(f, k, c, r): 20000 for f, (_, _, _, conditions) in PANEL.items() for k in one.KINDS for c in conditions for r in one.RULES}
    t['large', 'patches', 1, 'Plan'] = 20000 - pt(2)
    for m in one.MARKS:
        t['large', 'scattered', 1, m] = 20000 - pt(4)
    checks['P10 holds at its bars'] = judge(t)['P10']
    for key in [('large', 'patches', 1, 'Plan')] + [('large', 'scattered', 1, m) for m in one.MARKS]:
        checks[f'P10 falls when {key} finds one more'] = not judge({**t, key: t[key] + 1})['P10']
    g1, a, b = [True] * 1024, [(4.0, 'x')] * 108, [(4.0001, 'x')] * 27
    checks['the checks pass at their limits'] = failures(g1, True, a, b) == []
    for name, bad in {'G1: one walk differs': (g1[1:] + [False], True, a, b), 'G1: one map too few': (g1[1:], True, a, b), 'G1: one map too many': (g1 + [True], True, a, b),
                      'G2 not exact': (g1, False, a, b), 'G2 missing': (g1, None, a, b),
                      'G3a: just over the limit': (g1, True, a[1:] + [(4.0001, 'x')], b), 'G3a: not a number': (g1, True, a[1:] + [(float('nan'), 'x')], b),
                      'G3a: one too few': (g1, True, a[1:], b), 'G3a: one too many': (g1, True, a + a[:1], b),
                      'G3b: exactly the limit': (g1, True, a, b[1:] + [(4.0, 'x')]), 'G3b: far below its share': (g1, True, a, b[1:] + [(-9.0, 'x')]), 'G3b: not a number': (g1, True, a, b[1:] + [(float('nan'), 'x')]),
                      'G3b: one too few': (g1, True, a, b[1:]), 'G3b: one too many': (g1, True, a, b + b[:1]), 'nothing ran': ([], True, [], [])}.items():
        checks['refused, ' + name] = failures(*bad) != []
    wrong = [name for name, held in checks.items() if not held]
    print(f'selftest: {len(checks) - len(wrong)} of {len(checks)} further checks as expected', *wrong, sep='\n  ' if wrong else '')
    return ok and not wrong


# ------------------------------------------------------------------------------------------------------ run
def study(sabotage=None):
    """Rows (field, kind, map, condition, {rule: (found, visited, early)}) in a fixed order, G1 for every map of the small field, and how many maps differ."""
    rows, g1, different = [], [], {}
    for name, (f, first, count, conditions) in PANEL.items():
        for kind in one.KINDS:
            seen = set()
            for m in range(BASE + first, BASE + first + count):
                targets = f.world(m, kind); seen.add(frozenset(targets))
                lot, table = one.lots(f, m), one.slip_lots(f, m)
                if name == 'small':
                    g1.append(one.gate1(f, m, kind, one.pilot.world(m, one.KINDS[kind]), lot))
                gone = Random(30000 + m).sample(range(f.k), f.k // 2)
                for c in conditions:
                    slip = None if c == one.LOST or sabotage == 'slips' else one.slips_at(table, c)
                    stop = [80 if a in gone else one.TICKS for a in range(f.k)] if c == one.LOST else None
                    rows.append((name, kind, m, c, {r: one.walk(f, targets, lot, NOSELESS.get(r, r) if sabotage == 'finds' else r, slip, stop) for r in one.RULES}))
            different[name, kind] = len(seen)
    return rows, g1, different


def margins(rows):
    """What each prediction hangs on: the difference in points, its 99% interval over the maps, and the bar. They show how far a total carries; judge() decides."""
    total = lambda f, k, c, r: sum(v[r][0] for n, q, _, x, v in rows if (n, q, x) == (f, k, c))
    best = lambda f, k, c: max(one.MARKS, key=lambda r: total(f, k, c, r))
    L, s, p = one.LOST, 'scattered', 'patches'
    for q, f, k, c, x, y, bar in [('P1', 'small', s, 0, 'Plan', None, 15), ('P1', 'small', p, 0, 'Plan', None, 2), ('P2', 'small', s, 5, 'Spread', 'Plan', 2), ('P2', 'small', p, 5, 'Team', 'Plan', 15),
                                  ('P3', 'small', p, 1, 'Team', 'Plan', 2), ('P3', 'small', s, 1, 'Plan', None, 4), ('P4', 'small', s, 5, 'Plan+position', None, 8), ('P7', 'small', s, L, 'Plan', None, 5),
                                  ('P8', 'small', p, 0, 'Follow', 'Avoid', 2), ('P9', 'large', s, 0, 'Plan', None, 0), ('P9', 'large', p, 0, 'Plan', None, 0), ('P9', 'large', s, 5, 'Spread', 'Plan', 0),
                                  ('P9', 'large', p, 5, 'Team', 'Plan', 0), ('P10', 'large', p, 1, 'Team', 'Plan', 2), ('P10', 'large', s, 1, 'Plan', None, 4)]:
        y = y or best(f, k, c); there = PANEL[f][0].targets
        interval(q, f'{f} {k:9s} {"half lost" if c == L else f"slips {c}":9s} {x} minus {y}', [100 * (v[x][0] - v[y][0]) / there for n, i, _, e, v in rows if (n, i, e) == (f, k, c)], bar)
    at = lambda kind, c, rule: [1.25 * v[rule][0] for n, i, _, e, v in rows if (n, i, e) == ('small', kind, c)]
    interval('P5', 'small patches   Team at 5 slips minus Team at 0', [x - y for x, y in zip(at(p, 5, 'Team'), at(p, 0, 'Team'))], 1)
    interval('P6', 'small, both kinds of map, slips 0, Loner minus Avoid', [(a - b + c - d) / 2 for a, b, c, d in zip(at(s, 0, 'Loner'), at(s, 0, 'Avoid'), at(p, 0, 'Loner'), at(p, 0, 'Avoid'))], 1)


def interval(q, what, d, bar):
    m = sum(d) / len(d); h = 2.576 * sqrt(sum((z - m) ** 2 for z in d) / (len(d) - 1) / len(d))
    print(f'  {q:3s} {what:55s} {m:+7.2f}  [{m - h:+.2f}, {m + h:+.2f}]   bar {bar if bar else "above 0"}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sabotage', choices=('slips', 'finds')); ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--save', action='store_true', help='write raw.csv')
    a = ap.parse_args()
    if a.selftest:
        return 0 if selftest() else 1
    note = {None: '', 'slips': ' SABOTAGED: every slip is ignored', 'finds': ' SABOTAGED: Follow, Combine and Team cannot smell finds'}[a.sabotage]
    print(f'SWARM-PLAN-002{note}. Maps {BASE} + 0 to 511 on the small field, + 600 to 855 on the larger one')
    g2 = one.gate2(); rows, g1, different = study(a.sabotage)
    raw = 'field,kind,map,condition,' + ','.join(f'{r} found,{r} visited' for r in one.RULES) + '\n' + ''.join(
        f'{f},{k},{m},{c},' + ','.join(f'{v[r][0]},{v[r][1]}' for r in one.RULES) + '\n' for f, k, m, c, v in rows)
    if a.save and not a.sabotage:
        OUT.mkdir(parents=True, exist_ok=True); (OUT / 'raw.csv').write_text(raw, newline='\n')
    print('Different maps:', ', '.join(f'{f} {k} {n}' for (f, k), n in different.items()))
    for name, title in (('small', '40 x 40, 8 walkers, 512 maps of each kind'), ('large', '60 x 60, 16 walkers, 256 maps of each kind')):
        f, _, _, conditions = PANEL[name]
        print(f'\nTargets found in % (cells visited in %), {title}; slips in 100 steps'); one.show(rows, name, conditions, f.n ** 2, f.targets)

    away, above = yardstick(rows); why = failures(g1, g2, away, above)
    print(f'\nG1  {len(g1)} maps, small field: {"every walk as pilot.run" if g1 and all(g1) else "FAILED"}'); print(f'G2  exact on 2,300 small maps: {g2}')
    print(f'G3a {len(away)} comparisons, at most {max(away)[0]:.2f} standard errors from the share of the field (limit {LIMIT}): {max(away)[1]}')
    print(f'G3b {len(above)} comparisons, at least {min(above)[0]:.2f} standard errors above the share of the field (limit {LIMIT}): {min(above)[1]}')
    if why:
        print('A CHECK FAILED, nothing is judged:', *why[:6], *([f'and {len(why) - 6} more'] if len(why) > 6 else []), sep='\n  '); print('VERDICT UNVERIFIED'); return 1

    T = {}
    for f, k, _, c, v in rows:
        for r in one.RULES:
            T[f, k, c, r] = T.get((f, k, c, r), 0) + v[r][0]
    print('\nWhat each prediction hangs on, in points, with a 99% interval over the maps (this decides nothing)'); margins(rows)
    outcome, digest = judge(T), hashlib.sha256(raw.encode()).hexdigest(); print()
    for q, held in outcome.items():
        print(q, 'HELD' if held else 'REFUTED')
    got = (tuple(q for q, held in outcome.items() if held), digest)
    print(f'VERDICT {len(got[0])} of {len(outcome)} as registered\nDIGEST {digest}')
    print('as recorded' if got == RECORDED else 'NOT the recorded outcome' if RECORDED else 'no outcome is recorded yet')
    return 0 if got == RECORDED else 1


if __name__ == '__main__':
    sys.exit(main())
