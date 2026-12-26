"""SWARM-002 by a second program. explore.c was written from the registration text and committed (5a0e2a4) before its author had read
ChatGPT's engine or results. Compares targets found, cells visited and targets found by tick 40 on the registered maps 2000 to 2255."""
import csv
from pathlib import Path
import explore

rules = {'personal': explore.rule(), 'avoid': explore.rule(shared=1), 'follow': explore.rule(scent=1), 'combine': explore.rule(shared=1, scent=1), 'switch': explore.rule(shared=1, scent=2)}
rows = {(r['layout'], int(r['seed']), r['policy']): (int(r['found160']), int(r['coverage']), int(r['found40'])) for r in csv.DictReader(open(Path(__file__).resolve().parents[2] / 'results/swarm_002/raw.csv', newline=''))}
explore.check(); same, T = 0, {}
for layout in explore.KINDS:
    o = explore.batch(explore.maps(range(2000, 2256), layout), list(rules.values()))
    for a, name in enumerate(rules):
        T[layout, name] = int(o[:, a, 0].sum()); same += sum(tuple(map(int, o[q, a])) == rows[layout, 2000 + q, name] for q in range(256))
print(f'SWARM-002: {same} of {len(rows)} rows agree in all three numbers')
both = lambda n: T['uniform', n] + T['clustered', n]; best = max(('personal', 'avoid', 'follow', 'combine'), key=both)
d = T['clustered', 'switch'] - T['clustered', 'avoid'], T['uniform', 'switch'] - T['uniform', 'avoid'], both('switch') - both(best)
print(f'P1 {d[0]:+d} (bar +410)  P2 {d[1]:+d} (bar -204)  P3 {d[2]:+d} against {best} (bar +205):', *('HELD' if x >= b else 'REFUTED' for x, b in zip(d, (410, -204, 205))))
raise SystemExit(0 if same == len(rows) == 2560 else 1)
