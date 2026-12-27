"""SWARM-SHARE-001, EXPLORATORY, written after the result: Avoid, SWARM-002's best rule on scattered maps, on the same registered maps.
The registration compares Alone only with Combine, the best rule over both kinds. Needs numpy and a C compiler."""
import csv
import numpy as np
import explore, run

rows = {(r['kind'], int(r['map'])): r for r in csv.DictReader(open(run.OUT / 'raw.csv')) if r['field'] == 'first' and r['slips'] == '0'}
maps = explore.Maps(run.BASE, 2048); names = ('Alone', 'Shares visits', 'Shares both', 'Combine')
for kind, layout in run.KINDS.items():
    o = maps.run(layout, [explore.rule(1), explore.rule(1, 1)]); mine = {n: np.array([int(rows[kind, run.BASE + q][n + ' found']) for q in range(2048)]) for n in names}
    assert (o[:, 1, 0] == mine['Combine']).all()
    print(f'{kind:9s} Avoid {o[:, 0, 0].mean() * 1.25:.2f}%  ', '  '.join(f'{n} minus Avoid {1.25 * (mine[n] - o[:, 0, 0]).mean():+.2f} (standard error {1.25 * (mine[n] - o[:, 0, 0]).std(ddof=1) / 2048 ** .5:.2f})' for n in names))
