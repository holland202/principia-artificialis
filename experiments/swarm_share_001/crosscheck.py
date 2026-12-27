"""SWARM-SHARE-001: the registered walks on the first field (results/swarm_share_001/raw.csv) against the C exploration engine.
Same author, so a second look and not a replication. Needs numpy and a C compiler."""
import csv
import explore, run

rows = {(r['kind'], r['slips'], int(r['map'])): r for r in csv.DictReader(open(run.OUT / 'raw.csv')) if r['field'] == 'first'}
E = explore.rule; arms = {'Alone': E(0, 1, .9, 1, 1), 'Shares visits': E(1, 1, .9, 1, 1), 'Shares finds': E(0, 1, .9, 1), 'Shares both': E(1, 1, .9, 1), 'Combine': E(1, 1), 'Plan': E(plan=1)}
maps = explore.Maps(run.BASE, 2048); same = total = 0
for kind, layout in run.KINDS.items():
    for c in (0, 5):
        o = maps.run(layout, list(arms.values()), c)
        for q in range(2048):
            r = rows[kind, str(c), run.BASE + q]
            for a, name in enumerate(arms):
                total += 1; same += (o[q, a, 0], o[q, a, 1]) == (int(r[name + ' found']), int(r[name + ' visited']))
print('walks that agree in targets found and cells visited:', same, 'of', total)
raise SystemExit(0 if same == total == 49152 else 1)
