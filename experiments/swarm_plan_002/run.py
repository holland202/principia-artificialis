"""SWARM-PLAN-002: SWARM-PLAN-001's nine predictions on new maps, every check spelled out. docs/SWARM-PLAN-002_PREREG.md. Standard library only.

  python experiments/swarm_plan_002/run.py                    the registered run (about 5 minutes); exit 0 only on the recorded outcome
  python experiments/swarm_plan_002/run.py --sabotage slips   every slip is ignored: P2, P3, P5, P9 and P10 must fall, exit 1
  python experiments/swarm_plan_002/run.py --sabotage finds   Follow, Combine and Team cannot smell finds: G1 and G3b must fail, nothing is judged, exit 1
  python experiments/swarm_plan_002/run.py --selftest         every bar and every check, just met and just missed; a few seconds
"""
import argparse, hashlib, importlib.util, sys
from collections import Counter
from math import isfinite, sqrt
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('swarm_plan_001', HERE.parent / 'swarm_plan_001' / 'run.py')
one = importlib.util.module_from_spec(spec); spec.loader.exec_module(one)   # SWARM-PLAN-001: fields, maps, rules, walks, G1, G2, P1 to P9. Imported, not changed

REGISTRATION = '96ea620cc9563928753eb3e141b1a8db8eb1a8d9'
BASE = int(REGISTRATION[:7], 16) * 1000
OUT = HERE.parents[1] / 'results' / 'swarm_plan_002'
RECORDED = (('P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9', 'P10'), 'e15f8f6b9360a9390d0d9652a9207eed4ee383606b99e3416c6a694391e712d5')   # held, sha256 of the walks
GROUND = 'd1e07a615145151029824c167f96284d0761434807e50159f02683990b5bf2bc'   # what was done with them, see ground(); added after the run, on 2026-12-26
#         field, first map, maps of each kind, conditions: slips in 100 steps, or half of the walkers lost
PANEL = {'small': (one.Field(40, 8, 80, 4), 0, 512, (0, 1, 2, 5, 10, one.LOST)), 'large': (one.Field(60, 16, 180, 9), 600, 256, (0, 1, 5))}
COUNTS, LIMIT = {'G1': 1024, 'G3a': 108, 'G3b': 27}, 4                       # what the registration says must be counted; standard errors
IGNORE, USE = one.BLIND, ('Follow', 'Combine', 'Team')
NOSELESS = {'Follow': 'Personal', 'Combine': 'Avoid', 'Team': 'Spread'}      # --sabotage finds
PILOT = {'Personal': 'personal', 'Avoid': 'avoid', 'Follow': 'follow'}       # G1: the rule here, the mode in ChatGPT's pilot.run

# The registration's tables a second time, written out by hand and not taken from PANEL or from any loop below. A count alone does not show which
# comparisons were made (ChatGPT, 2026-12-26: 1 slip left out and 0 slips counted twice is also 108 and 27), so failures() compares the names.
PLACES = [('small', kind, c) for kind in ('scattered', 'patches') for c in (0, 1, 2, 5, 10, 'lost')] + [('large', kind, c) for kind in ('scattered', 'patches') for c in (0, 1, 5)]
NAMES = {'walks': [(f, kind, BASE + m, c) for f, kind, c in PLACES for m in (range(0, 512) if f == 'small' else range(600, 856))],
         'G1': [(kind, BASE + m) for kind in ('scattered', 'patches') for m in range(0, 512)],
         'G3a': [(*place, rule) for place in PLACES for rule in ('Personal', 'Avoid', 'Loner', 'Spread', 'Plan', 'Plan+position')],
         'G3b': [(*place, rule) for place in PLACES if place[1] == 'patches' for rule in ('Follow', 'Combine', 'Team')]}


# ------------------------------------------------------------------------------------------------ the checks
def yardstick(rows):
    """Targets found in % minus cells visited in %, in standard errors: (value, name) for every comparison of G3a and of G3b.
    Each value comes from the walks that carry its name, so that a name cannot stand over other data."""
    a, b, places = [], [], {}
    for name, kind, _, c, v in rows:
        places.setdefault((name, kind, c), []).append(v)
    for (name, kind, c), part in places.items():
        f = PANEL[name][0]
        for rule in one.RULES:
            points, error = one.off([v[rule][:2] for v in part], f.targets, f.n ** 2)
            if rule in IGNORE:
                a.append((abs(points) / error, (name, kind, c, rule)))
            elif rule in USE and kind == 'patches':
                b.append((points / error, (name, kind, c, rule)))
    return a, b


def words(name):
    field, kind, c, rule = name
    return f'{rule}, {field} field, {kind}, {"half lost" if c == one.LOST else f"slips {c}"}'


def number(x):
    """Is this a measurement? True, None, words, infinity and 'not a number' are not."""
    return type(x) is float and isfinite(x)


def failures(rows, said, g2, a, b):
    """Every reason not to judge. rows, said: from study(); a, b: from yardstick()."""
    out = [f'{q}: {len(x)} counted, {COUNTS[q]} registered' for q, x in (('G1', said), ('G3a', a), ('G3b', b)) if len(x) != COUNTS[q]]
    for q, made in (('walks', [r[:4] for r in rows]), ('G1', [name for name, _ in said]), ('G3a', [name for _, name in a]), ('G3b', [name for _, name in b])):
        for what, names in (('registered but left out', Counter(NAMES[q]) - Counter(made)), ('made twice or not registered', Counter(made) - Counter(NAMES[q]))):
            if names:
                out.append(f'{q}: {sum(names.values())} {what}, such as {next(iter(names))}')
    walks = {r[:4]: r[4] for r in rows}                                      # G1: pilot.run's numbers against the registered walks of the same name
    differ = [(kind, m) for (kind, m), pilot in said if pilot != {rule: walks.get(('small', kind, m, 0), {}).get(rule, 'no walk') for rule in PILOT}]
    out += [f'G1: a walk differs from pilot.run on {len(differ)} maps, such as {differ[0]}'] if differ else []
    out += ['G2: not exact'] if g2 is not True else []
    out += [f'G3a: {words(name)} lies {x:.2f} standard errors from its share' for x, name in a if not (number(x) and 0 <= x <= LIMIT)]
    out += [f'G3b: {words(name)} lies only {x:.2f} standard errors above its share' for x, name in b if not (number(x) and x > LIMIT)]
    return out


def totals(rows):
    """Targets found, summed over the maps, by (field, kind, condition, rule): what judge() decides on."""
    T = {}
    for f, k, _, c, v in rows:
        for r in one.RULES:
            T[f, k, c, r] = T.get((f, k, c, r), 0) + v[r][0]
    return T


def ground(a, b, T):
    """A fingerprint of everything the verdict rests on, by name: 135 comparisons and 162 totals. The DIGEST covers the walks, this covers what was done with them."""
    lines = [f'{name} {x:.6f}' for x, name in a + b] + [f'{name} {x}' for name, x in T.items()]
    return hashlib.sha256('\n'.join(sorted(lines)).encode()).hexdigest()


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
    three = {rule: (30, 600, 9) for rule in PILOT}
    w, g1 = [(*name, three) for name in NAMES['walks']], [(name, dict(three)) for name in NAMES['G1']]
    other = lambda x: [(g1[0][0], x)] + g1[1:]                               # one map of G1 with another answer
    a, b = [(4.0, name) for name in NAMES['G3a'][:-1]] + [(0.0, NAMES['G3a'][-1])], [(4.0001, name) for name in NAMES['G3b']]
    checks['1,024, 108 and 27 different names, 7,680 rows of walks'] = [len(set(NAMES[q])) for q in ('G1', 'G3a', 'G3b', 'walks')] == [*COUNTS.values(), 7680]
    checks['the checks pass at their limits'] = failures(w, g1, True, a, b) == []
    twice = lambda x: x[:-1] + x[:1]                                         # the first one twice, the last one left out: the count is right
    out, two = ' registered but left out', ' made twice or not registered'
    for name, (args, *reasons) in {
            'G1: one target more': ((w, other({**three, "Follow": (31, 600, 9)}), True, a, b), 'G1: a walk differs from pilot.run on 1 maps, such as'),
            'G1: one cell less': ((w, other({**three, "Avoid": (30, 599, 9)}), True, a, b), 'G1: a walk differs from pilot.run on 1 maps, such as'),
            'G1: one target less by tick 40': ((w, other({**three, "Personal": (30, 600, 8)}), True, a, b), 'G1: a walk differs from pilot.run on 1 maps, such as'),
            'G1: one rule left out': ((w, other({"Personal": (30, 600, 9), "Avoid": (30, 600, 9)}), True, a, b), 'G1: a walk differs from pilot.run on 1 maps, such as'),
            'G1: True instead of numbers': ((w, other(True), True, a, b), 'G1: a walk differs from pilot.run on 1 maps, such as'),
            'G1: False': ((w, other(False), True, a, b), 'G1: a walk differs from pilot.run on 1 maps, such as'),
            'G1: (False,)': ((w, other((False,)), True, a, b), 'G1: a walk differs from pilot.run on 1 maps, such as'),
            'G1: not a number': ((w, other(float('nan')), True, a, b), 'G1: a walk differs from pilot.run on 1 maps, such as'),
            'G1: None': ((w, other(None), True, a, b), 'G1: a walk differs from pilot.run on 1 maps, such as'),
            'G1: empty': ((w, other({}), True, a, b), 'G1: a walk differs from pilot.run on 1 maps, such as'),
            'G1: one map too few': ((w, g1[1:], True, a, b), 'G1: 1023 counted', 'G1: 1' + out), 'G1: one map too many': ((w, g1 + g1[:1], True, a, b), 'G1: 1025 counted', 'G1: 1' + two),
            'G1: one map twice': ((w, twice(g1), True, a, b), 'G1: 1' + out, 'G1: 1' + two),
            'G2: not exact': ((w, g1, False, a, b), 'G2: not exact'), 'G2: missing': ((w, g1, None, a, b), 'G2: not exact'),
            'G3a: just over the limit': ((w, g1, True, [(4.0001, a[0][1])] + a[1:], b), 'G3a: Personal, small field, scattered, slips 0 lies'), 'G3a: not a number': ((w, g1, True, [(float('nan'), a[0][1])] + a[1:], b), 'G3a: Personal, small field, scattered, slips 0 lies nan'),
            'G3a: below zero': ((w, g1, True, [(-1.0, a[0][1])] + a[1:], b), 'G3a: Personal, small field, scattered, slips 0 lies -1.00'), 'G3a: True': ((w, g1, True, [(True, a[0][1])] + a[1:], b), 'G3a: Personal, small field, scattered, slips 0 lies 1.00'),
            'G3a: one too few': ((w, g1, True, a[1:], b), 'G3a: 107 counted', 'G3a: 1' + out), 'G3a: one too many': ((w, g1, True, a + a[:1], b), 'G3a: 109 counted', 'G3a: 1' + two), 'G3a: one twice': ((w, g1, True, twice(a), b), 'G3a: 1' + out, 'G3a: 1' + two),
            'G3b: exactly the limit': ((w, g1, True, a, [(4.0, b[0][1])] + b[1:]), 'G3b: Follow, small field, patches, slips 0 lies only 4.00'), 'G3b: far below its share': ((w, g1, True, a, [(-9.0, b[0][1])] + b[1:]), 'G3b: Follow, small field, patches, slips 0 lies only -9.00'),
            'G3b: not a number': ((w, g1, True, a, [(float('nan'), b[0][1])] + b[1:]), 'G3b: Follow, small field, patches, slips 0 lies only nan'),
            'G3b: infinity': ((w, g1, True, a, [(float('inf'), b[0][1])] + b[1:]), 'G3b: Follow, small field, patches, slips 0 lies only inf'),
            'G3b: one too few': ((w, g1, True, a, b[1:]), 'G3b: 26 counted', 'G3b: 1' + out), 'G3b: one too many': ((w, g1, True, a, b + b[:1]), 'G3b: 28 counted', 'G3b: 1' + two), 'G3b: one twice': ((w, g1, True, a, twice(b)), 'G3b: 1' + out, 'G3b: 1' + two),
            'walks: one too few': ((w[:-1], g1, True, a, b), 'walks: 1' + out), 'walks: one of G1 left out': ((w[1:], g1, True, a, b), 'walks: 1' + out, 'G1: a walk differs from pilot.run on 1 maps, such as'), 'walks: one twice': ((twice(w), g1, True, a, b), 'walks: 1' + out, 'walks: 1' + two),
            'nothing ran': (([], [], True, [], []), 'G1: 0 counted', 'G3a: 0 counted', 'G3b: 0 counted', 'walks: 7680' + out, 'G1: 1024' + out, 'G3a: 108' + out, 'G3b: 27' + out)}.items():
        why = failures(*args)                                                # refused for exactly these reasons, no fewer and no others
        checks['refused, ' + name] = len(why) == len(reasons) and all(x.startswith(y) for x, y in zip(why, reasons))
    wrong = [name for name, held in checks.items() if not held]
    print(f'selftest: {len(checks) - len(wrong)} of {len(checks)} further checks as expected', *wrong, sep='\n  ' if wrong else '')
    return ok is True and not wrong


# ------------------------------------------------------------------------------------------------------ run
def study(sabotage=None):
    """Rows (field, kind, map, condition, {rule: (found, visited, early)}) in a fixed order; what ChatGPT's pilot.run gives for every map of the small field,
    ((kind, map), {rule: (found, visited, early)}); and how many different maps there are."""
    rows, said, different = [], [], {}
    for name, (f, first, count, conditions) in PANEL.items():
        for kind in one.KINDS:
            seen = set()
            for m in range(BASE + first, BASE + first + count):
                targets = f.world(m, kind); seen.add(frozenset(targets))
                lot, table = one.lots(f, m), one.slip_lots(f, m)
                if name == 'small':
                    there = one.pilot.world(m, one.KINDS[kind])
                    said.append(((kind, m), {rule: one.pilot.run(there, lot, mode) for rule, mode in PILOT.items()} if there == targets else None))
                gone = Random(30000 + m).sample(range(f.k), f.k // 2)
                for c in conditions:
                    slip = None if c == one.LOST or sabotage == 'slips' else one.slips_at(table, c)
                    stop = [80 if a in gone else one.TICKS for a in range(f.k)] if c == one.LOST else None
                    rows.append((name, kind, m, c, {r: one.walk(f, targets, lot, NOSELESS.get(r, r) if sabotage == 'finds' else r, slip, stop) for r in one.RULES}))
            different[name, kind] = len(seen)
    return rows, said, different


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
    try:
        return registered_run(a.sabotage, a.save)
    except Exception as error:                                               # what could not be made has not passed
        print(f'A CHECK COULD NOT BE MADE, nothing is judged:\n  {type(error).__name__}: {error}\nVERDICT UNVERIFIED'); return 1


def registered_run(sabotage, save):
    note = {None: '', 'slips': ' SABOTAGED: every slip is ignored', 'finds': ' SABOTAGED: Follow, Combine and Team cannot smell finds'}[sabotage]
    print(f'SWARM-PLAN-002{note}. Maps {BASE} + 0 to 511 on the small field, + 600 to 855 on the larger one')
    g2 = one.gate2(); rows, said, different = study(sabotage)
    raw = 'field,kind,map,condition,' + ','.join(f'{r} found,{r} visited' for r in one.RULES) + '\n' + ''.join(
        f'{f},{k},{m},{c},' + ','.join(f'{v[r][0]},{v[r][1]}' for r in one.RULES) + '\n' for f, k, m, c, v in rows)
    if save and not sabotage:
        OUT.mkdir(parents=True, exist_ok=True); (OUT / 'raw.csv').write_text(raw, newline='\n')
    print('Different maps:', ', '.join(f'{f} {k} {n}' for (f, k), n in different.items()))
    away, above = yardstick(rows); why = failures(rows, said, g2, away, above)
    if away and above and Counter(r[:4] for r in rows) == Counter(NAMES['walks']):   # the tables need every walk; without them only the reasons are printed
        for name, title in (('small', '40 x 40, 8 walkers, 512 maps of each kind'), ('large', '60 x 60, 16 walkers, 256 maps of each kind')):
            f, _, _, conditions = PANEL[name]
            print(f'\nTargets found in % (cells visited in %), {title}; slips in 100 steps'); one.show(rows, name, conditions, f.n ** 2, f.targets)
        far, near = max(away, key=lambda x: x[0]), min(above, key=lambda x: x[0])
        print(f'\nG1  {len(said)} maps, small field: {"FAILED" if any(reason.startswith("G1") for reason in why) else "every walk as pilot.run"}'); print(f'G2  exact on 2,300 small maps: {g2}')
        print(f'G3a {len(away)} comparisons, at most {far[0]:.2f} standard errors from the share of the field (limit {LIMIT}): {words(far[1])}')
        print(f'G3b {len(above)} comparisons, at least {near[0]:.2f} standard errors above the share of the field (limit {LIMIT}): {words(near[1])}')
    if why:
        print('A CHECK FAILED, nothing is judged:', *why[:6], *([f'and {len(why) - 6} more'] if len(why) > 6 else []), sep='\n  '); print('VERDICT UNVERIFIED'); return 1

    # everything is worked out before the first word of a verdict is printed
    T = totals(rows); outcome, digest, stood_on = judge(T), hashlib.sha256(raw.encode()).hexdigest(), ground(away, above, T)
    for q, answer in outcome.items():
        if type(answer) is not bool:
            raise TypeError(f'{q} is neither held nor refuted: {answer!r}')
    held = tuple(q for q, answer in outcome.items() if answer); same = (held, digest) == RECORDED and stood_on == GROUND
    print('\nWhat each prediction hangs on, in points, with a 99% interval over the maps (this decides nothing)'); margins(rows); print()
    for q in outcome:
        print(q, 'HELD' if q in held else 'REFUTED')
    print(f'VERDICT {len(held)} of {len(outcome)} as registered\nDIGEST {digest}\nGROUND {stood_on}')
    print('as recorded' if same else 'NOT the recorded outcome')
    return 0 if same else 1


if __name__ == '__main__':
    sys.exit(main())
