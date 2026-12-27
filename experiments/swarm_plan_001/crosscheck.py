"""SWARM-PLAN-001: every registered walk of the Python program (results/swarm_plan_001/raw.csv) against the C exploration engine.
Same author, so a second look and not a replication. Needs numpy and a C compiler."""
import csv
from random import Random
import numpy as np
import explore, run

rows = {(r['kind'], r['condition'], int(r['map'])): r for r in csv.DictReader(open(run.OUT / 'raw.csv')) if r['field'] == 'small'}
explore.check()
maps = range(run.BASE, run.BASE + 512); u, v, stop = np.zeros((512, 1280)), np.zeros((512, 1280)), np.full((512, 8), 160, np.int32)
for q, m in enumerate(maps):
    g = Random(20000 + m); z = np.array([g.random() for _ in range(2560)]); u[q], v[q] = z[::2], z[1::2]
    stop[q, Random(30000 + m).sample(range(8), 4)] = 80
same = total = 0
for kind, layout in run.KINDS.items():
    m = explore.maps(maps, layout)
    for c in map(str, run.SLIPS + (run.LOST,)):
        slip = None if c in ('0', run.LOST) else np.where(u * 100 < int(c), (3 * v).astype(np.int8), -1).astype(np.int8)
        o = explore.batch(m, [r for _, r in explore.ARMS], stop if c == run.LOST else None, slip)
        for q, number in enumerate(maps):
            for a, rule in enumerate(run.RULES):
                total += 1; same += (o[q, a, 0], o[q, a, 1]) == tuple(int(rows[kind, c, number][f'{rule} {x}']) for x in ('found', 'visited'))
print('walks that agree in targets found and cells visited:', same, 'of', total)
raise SystemExit(0 if same == total == 55296 else 1)
