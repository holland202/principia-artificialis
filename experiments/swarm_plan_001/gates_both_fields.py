"""SWARM-PLAN-001, written after ChatGPT's review of 2026-12-26: gate G3 on both fields, recomputed from raw.csv.
The registration says "in every condition"; run.py applied G3 to the 40 x 40 field only. Standard library only.
Exit 1 if the stored runs do not say what the results page says: G3 holds on the 40 x 40 field and fails on the larger one.

  python experiments/swarm_plan_001/gates_both_fields.py      the output is kept in results/swarm_plan_001/gates_both_fields.txt
"""
import csv
import run

rows = list(csv.DictReader(open(run.OUT / 'raw.csv')))
name = lambda c: 'half lost' if c == run.LOST else f'slips {c}'
holds = {}
for field, side, targets in (('small', 40, 80), ('large', 60, 180)):
    ignore, use = [], []
    for kind in run.KINDS:
        for c in [str(c) for c in run.SLIPS + (run.LOST,)]:
            part = [r for r in rows if (r['field'], r['kind'], r['condition']) == (field, kind, c)]
            for rule in run.RULES if part else ():
                points, error = run.off([(int(r[rule + ' found']), int(r[rule + ' visited'])) for r in part], targets, side ** 2)
                if rule in run.BLIND:
                    ignore.append(abs(points) / error)
                elif kind == 'patches':
                    use.append((points, points / error, f'{rule}, {name(c)}'))
    holds[field] = max(ignore) <= 4 and min(use)[0] >= 10
    print(f'{side} x {side}: rules that ignore finds, {len(ignore)} comparisons: at most {max(ignore):.2f} standard errors from their share of the field (limit 4)')
    print(f'         rules that use finds, on patches, {len(use)} comparisons: points above their share (bar 10), lowest three')
    for points, errors, who in sorted(use)[:3]:
        print(f'           {who:20s} {points:5.2f} points, {errors:.1f} standard errors{"" if points >= 10 else "   BELOW THE BAR"}')
    print(f'         G3 {"holds" if holds[field] else "FAILED"}')
print(f'\nG3 on the 40 x 40 field only, as run.py applies it: {"holds, the predictions are judged" if holds["small"] else "FAILED, nothing is judged"}')
print(f'G3 on both fields, as the words also allow:         {"holds, the predictions are judged" if all(holds.values()) else "FAILED, nothing is judged"}')

print('\nPlan minus the best marks rule, 40 x 40, in targets of 40,960 (points)')
for kind in run.KINDS:
    line = []
    for c in map(str, run.SLIPS):
        found = {rule: sum(int(r[rule + ' found']) for r in rows if (r['field'], r['kind'], r['condition']) == ('small', kind, c)) for rule in run.RULES}
        lead = found['Plan'] - max(found[m] for m in run.MARKS)
        line.append(f'slips {c}: {lead:+d} ({100 * lead / 40960:+.2f})')
    print(f'  {kind:9s} ' + '   '.join(line))
raise SystemExit(0 if holds == {'small': True, 'large': False} else 1)
