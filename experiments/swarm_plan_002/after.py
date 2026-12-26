"""SWARM-PLAN-002, written after the result. Standard library only; decides nothing.
1. What SWARM-PLAN-001's bar of 10 points would say on the new maps.
2. The same differences on SWARM-PLAN-001's maps and on the new ones.

  python experiments/swarm_plan_002/after.py      the output is kept in results/swarm_plan_002/after.txt
"""
import csv
import run

one = run.one


def stored(folder):
    return [(r['field'], r['kind'], int(r['map']), r['condition'] if r['condition'] == one.LOST else int(r['condition']), {q: (int(r[q + ' found']), int(r[q + ' visited'])) for q in one.RULES})
            for r in csv.DictReader(open(folder / 'raw.csv'))]


def differences(rows):
    """What run.margins() prints, as a list: prediction, what is compared, mean difference in points, lower end of the 99% interval, bar."""
    out = []
    run.interval = lambda q, what, d, bar: out.append((q, what, sum(d) / len(d), sum(d) / len(d) - 2.576 * one.sqrt(sum((z - sum(d) / len(d)) ** 2 for z in d) / (len(d) - 1) / len(d)), bar) if d else None)
    run.margins(rows); return out


new, points = stored(run.OUT), []
for name, (f, _, _, conditions) in run.PANEL.items():
    for c in conditions:
        for rule in run.USE:
            points.append((*one.off([v[rule] for n, k, _, x, v in new if (n, k, x) == (name, 'patches', c)], f.targets, f.n ** 2), rule, name, c))
low = sorted(p for p in points if p[0] < 10)
print(f'1. Rules that use finds, patches maps, both fields: {len(points)} comparisons, points above their share of the field')
for m, e, rule, name, c in low:
    print(f'  below 10 points: {rule}, {name} field, {"half lost" if c == one.LOST else f"slips {c}"}: {m:.2f} points = {m / e:.1f} standard errors')
print(f'lowest on the small field: {min(p[0] for p in points if p[3] == "small"):.2f} points')
print(f'With the old bar G3 would {"have failed again" if low else "have passed"} on both fields together; with the registered limit of {run.LIMIT} standard errors it passes')

print('\n2. Differences in points: on SWARM-PLAN-001\'s maps, on the new maps, the bar')
old, now = differences(stored(one.OUT)), differences(new)
for a, (q, what, m, low_end, bar) in zip(old, now):
    print(f'  {q:3s} {what:55s} {f"{a[2]:+7.2f}" if a else "not run"} {m:+7.2f}   {bar if bar else "above 0"}' + ('   its 99% interval reaches below the bar' if low_end < bar else ''))
raise SystemExit(0 if len(points) == run.COUNTS['G3b'] and len(old) == len(now) == 17 else 1)
