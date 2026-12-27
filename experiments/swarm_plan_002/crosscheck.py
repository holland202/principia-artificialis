"""SWARM-PLAN-002: every registered walk of the Python program (results/swarm_plan_002/raw.csv) against the C exploration engine, on both fields.
Same author, so a second look and not a replication. Needs numpy and a C compiler.

  python experiments/swarm_plan_002/crosscheck.py      the output is kept in results/swarm_plan_002/crosscheck.txt
"""
import csv, importlib.util, sys
from pathlib import Path
from random import Random
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('two', HERE / 'run.py'); two = importlib.util.module_from_spec(spec); spec.loader.exec_module(two)
sys.path.insert(0, str(HERE.parent / 'swarm_plan_001'))
import crosscheck_large, explore

rows = {(r['field'], r['kind'], r['condition'], int(r['map'])): r for r in csv.DictReader(open(two.OUT / 'raw.csv'))}
explore.check()

maps = range(two.BASE, two.BASE + 512); u, v, stop = np.zeros((512, 1280)), np.zeros((512, 1280)), np.full((512, 8), 160, np.int32)
for q, m in enumerate(maps):
    g = Random(20000 + m); z = np.array([g.random() for _ in range(2560)]); u[q], v[q] = z[::2], z[1::2]
    stop[q, Random(30000 + m).sample(range(8), 4)] = 80
same = total = 0
for kind, layout in two.one.KINDS.items():
    m = explore.maps(maps, layout)
    for c in map(str, two.PANEL['small'][3]):
        slip = None if c in ('0', two.one.LOST) else np.where(u * 100 < int(c), (3 * v).astype(np.int8), -1).astype(np.int8)
        o = explore.batch(m, [r for _, r in explore.ARMS], stop if c == two.one.LOST else None, slip)
        for q, number in enumerate(maps):
            for a, rule in enumerate(two.one.RULES):
                total += 1; same += (o[q, a, 0], o[q, a, 1]) == tuple(int(rows['small', kind, c, number][f'{rule} {x}']) for x in ('found', 'visited'))
print('small field, walks that agree in targets found and cells visited:', same, 'of', total)

large = {(k, int(c), m): r for (f, k, c, m), r in rows.items() if f == 'large'}
same2, total2 = crosscheck_large.agree(large, range(two.BASE + 600, two.BASE + 856), two.PANEL['large'][3])
print('larger field, walks that agree in targets found and cells visited:', same2, 'of', total2)
raise SystemExit(0 if (same, same2) == (total, total2) == (55296, 13824) else 1)
