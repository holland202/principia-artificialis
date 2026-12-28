"""SWARM-ADAPT-001, looking back at the registered run. EXPLORATORY: written after the verdicts were known, decides nothing, and every pattern here needs new maps.

  python experiments/swarm_adapt_001/after.py results/swarm_adapt_001/registered      standard library only"""
import csv, sys
from pathlib import Path

folder = Path(sys.argv[1]); a, b = (list(csv.DictReader(open(folder / f'raw_{x}.csv', newline=''))) for x in 'ab')
for r in a + b:
    for k in r:
        if k not in ('field', 'pair', 'layout', 'map_sha', 'input_sha', 'prefix_sha'): r[k] = int(r[k])
mean = lambda x: sum(x) / len(x) if x else float('nan')

print('LOOKING BACK, AFTER THE VERDICTS. NOTHING HERE IS A FINDING\n\n1. Panel A: how much one clump holds, and what calling brings (points)\n   field   targets per clump   share of its cells   Call minus Visits   maps with a call   calls per target found')
fields = {x: [r for r in a if r['field'] == x] for x in sorted({r['field'] for r in a})}
for x, rows in sorted(fields.items(), key=lambda q: -(q[1][0]['targets'] / q[1][0]['clumps'] if q[1][0]['clumps'] else 0)):
    s = rows[0]; each = s['targets'] / s['clumps'] if s['clumps'] else 0
    print(f"   {x}      {f'{each:.1f}' if each else 'scattered':>9s}            {f'''{100 * each / s['width'] ** 2:.0f}%''' if each else '-':>5s}               {mean([100 * (r['call_found'] - r['visits_found']) / s['targets'] for r in rows]):+6.2f}             {mean([r['call_calls'] > 0 for r in rows]):5.0%}               {sum(r['call_calls'] for r in rows) / sum(r['call_found'] for r in rows):.2f}")

print('\n2. Panel B: does the cue pick the maps where turning pays? Points that turning at 1/8 brings over the plan\n                    maps that turn: number, gain each     the others: number, gain each     a cue that is always right about the layout')
for x in sorted({r['pair'] for r in b}):
    for y in ('scattered', 'clustered'):
        rows = [r for r in b if (r['pair'], r['layout']) == (x, y)]; gain = lambda q: mean([100 * (r['delayed_found'] - r['plan_found']) / r['targets'] for r in q]); yes, no = ([r for r in rows if r['cue'] == z] for z in (1, 0))
        print(f"   {x} {y}         {len(yes):4d}   {gain(yes):+7.2f}                    {len(no):4d}   {gain(no):+7.2f}                 {gain(rows) if y == 'clustered' else 0:+7.2f}")

print('\n3. What the plan itself finds on the clumped maps, in %, where the cue turns and where it does not; and finds before the turn')
for x in sorted({r['pair'] for r in b}):
    rows = [r for r in b if (r['pair'], r['layout']) == (x, 'clustered')]; yes, no = ([r for r in rows if r['cue'] == z] for z in (1, 0)); f = lambda q: mean([100 * r['plan_found'] / r['targets'] for r in q])
    print(f"   {x}   plan {f(yes):6.2f} where it turns, {f(no):6.2f} where not   finds before the turn {mean([r['H'] for r in yes]):5.1f} and {mean([r['H'] for r in no]):4.1f}")
