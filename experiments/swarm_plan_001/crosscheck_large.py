"""SWARM-PLAN-001: the walks on the larger field (60 x 60, 16 walkers, 180 targets) against the C exploration engine, which was written for 40 x 40.
The same C source with its eight constants changed. Same author, so a second look and not a replication. Needs numpy and a C compiler.

  python experiments/swarm_plan_001/crosscheck_large.py      the output is kept in results/swarm_plan_001/crosscheck_large.txt
"""
import csv, ctypes, os, subprocess, tempfile
from pathlib import Path
from random import Random
import numpy as np
import explore, run

CHANGES = (('#define N 40', '#define N 60', 1), ('#define CELLS 1600', '#define CELLS 3600', 1), ('#define K 8', '#define K 16', 1),
           ('a < 4 ? 0 : 1, go = a < 4 ? 4 * a : 4 * (a - 4) + 1', 'a < 8 ? 0 : 1, go = a < 8 ? 3 * a : 3 * (a - 8) + 1', 1),   # strips 3 rows high
           ('cell(20, 20)', 'cell(30, 30)', 2), ('c == 39', 'c == 59', 2), ('left = 80', 'left = 180', 1), ('80 - left', '180 - left', 2))
FIELD = run.Field(60, 16, 180, 9)


def engine():
    text = (Path(__file__).resolve().parent / 'explore.c').read_text()
    for old, new, times in CHANGES:
        assert text.count(old) == times, old
        text = text.replace(old, new)
    folder = tempfile.mkdtemp(); c, so = os.path.join(folder, 'large.c'), os.path.join(folder, 'large.so')
    Path(c).write_text(text); subprocess.run([os.environ.get('CC', 'cc'), '-O3', '-shared', '-fPIC', '-o', so, c], check=True)
    return ctypes.CDLL(so)


def agree(rows, maps, conditions):
    """rows[kind, slips in 100 steps, map]: a line of raw.csv. Returns how many walks have the same targets found and cells visited, and how many there are."""
    lib, n, ticks = engine(), len(maps), 160 * 16
    lot, u, v = (np.zeros((n, ticks)) for _ in range(3)); stop = np.full((n, 16), 160, np.int32); rules = [r for _, r in explore.ARMS]
    at = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p)
    for q, m in enumerate(maps):
        g = Random(10000 + m); lot[q] = [g.random() for _ in range(ticks)]
        g = Random(20000 + m); z = np.array([g.random() for _ in range(2 * ticks)]); u[q], v[q] = z[::2], z[1::2]
    same = total = 0
    for kind in run.KINDS:
        targets = np.zeros((n, 3600), np.uint8)
        for q, m in enumerate(maps):
            targets[q, list(FIELD.world(m, kind))] = 1
        for c in conditions:
            slip = np.where(u * 100 < c, (3 * v).astype(np.int8), -1).astype(np.int8) if c else None; out = np.zeros((n, len(rules), 3), np.int32)
            lib.batch(at(targets), at(lot), at(stop), at(slip), n, (explore.Rule * len(rules))(*rules), len(rules), at(out))
            for q, m in enumerate(maps):
                for a, rule in enumerate(run.RULES):
                    total += 1; same += (out[q, a, 0], out[q, a, 1]) == tuple(int(rows[kind, c, m][f'{rule} {x}']) for x in ('found', 'visited'))
    return same, total


if __name__ == '__main__':
    rows = {(r['kind'], int(r['condition']), int(r['map'])): r for r in csv.DictReader(open(run.OUT / 'raw.csv')) if r['field'] == 'large'}
    same, total = agree(rows, range(run.BASE + 600, run.BASE + 856), (0, 5))
    print('larger field, walks that agree in targets found and cells visited:', same, 'of', total)
    raise SystemExit(0 if same == total == 9216 else 1)
