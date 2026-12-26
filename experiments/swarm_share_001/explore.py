"""SWARM-SHARE-001, exploration as run before the registration. EXPLORATORY: nothing here is a finding.

python experiments/swarm_share_001/explore.py > results/swarm_share_001/explore.txt     (needs numpy and a C compiler, about two minutes)
Maps used: 1,100,000 to 1,208,191."""
import csv, ctypes, os, subprocess, sys, tempfile
from pathlib import Path
from random import Random
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'swarm_001'))
import pilot

so = os.path.join(tempfile.mkdtemp(), 'explore.so')
subprocess.run([os.environ.get('CC', 'cc'), '-O3', '-shared', '-fPIC', '-o', so, str(HERE / 'explore.c')], check=True)
lib = ctypes.CDLL(so); KINDS = ('uniform', 'clustered')

class Rule(ctypes.Structure):
    _fields_ = [(n, ctypes.c_int) for n in ('shared', 'scent', 'k', 'r', 'life', 'plan')] + [('keep', ctypes.c_double), ('when', ctypes.c_int), ('lone', ctypes.c_int), ('jitter', ctypes.c_double), ('through', ctypes.c_double)]

def rule(visits=0, scent=0, keep=0.0, when=0, lone=0, plan=0, jitter=0.0, through=0.0): return Rule(visits, scent, 2, 4, 20, plan, keep, when, lone, jitter, through)
p = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p)

class Maps:
    def __init__(self, first, n):
        self.n, self.targets, self.lot = n, {k: np.zeros((n, 1600), np.uint8) for k in KINDS}, np.zeros((n, 1280))
        self.u, self.v, self.more, self.lost = (np.zeros((n, 1280)) for _ in range(4)); self.lost = np.full((n, 8), 160, np.int32)
        for q in range(n):
            s = first + q
            for k in KINDS: self.targets[k][q, list(pilot.world(s, k))] = 1
            g = Random(10000 + s); self.lot[q] = [g.random() for _ in range(1280)]
            g = Random(20000 + s); z = np.array([g.random() for _ in range(2560)]); self.u[q], self.v[q] = z[::2], z[1::2]
            g = Random(40000 + s); self.more[q] = [g.random() for _ in range(1280)]
            self.lost[q, Random(30000 + s).sample(range(8), 4)] = 80
    def run(self, kind, rules, c=0):
        slip = np.where(self.u * 100 < c, (3 * self.v).astype(np.int8), -1).astype(np.int8) if c not in (0, 'lost') else None
        stop = self.lost if c == 'lost' else np.full((self.n, 8), 160, np.int32); out = np.zeros((self.n, len(rules), 3), np.int32)
        lib.batch(p(self.targets[kind]), p(self.lot), p(stop), p(slip), p(self.more), self.n, (Rule * len(rules))(*rules), len(rules), p(out)); return out

def table(m, named, conditions):
    o = {(c, k): m.run(k, [r for _, r in named], c)[:, :, 0].mean(0) * 1.25 for c in conditions for k in KINDS}
    for q, (name, _) in enumerate(named):
        print(f'  {name:46s}' + '   '.join(f'{c}: {o[c, "uniform"][q]:5.2f} / {o[c, "clustered"][q]:5.2f}' for c in conditions))

if __name__ == '__main__':
    rows = {(r['layout'], int(r['seed']), r['mode']): (int(r['found160']), int(r['coverage']), int(r['found40'])) for r in csv.DictReader(open(HERE.parents[1] / 'results/swarm_001/raw.csv', newline=''))}
    m = Maps(0, 100); same = 0
    for k in KINDS:
        o = m.run(k, [rule(), rule(1), rule(0, 1)]); same += sum(tuple(map(int, o[s, q])) == rows[k, s, a] for s in range(100) for q, a in enumerate(('personal', 'avoid', 'follow')))
    print(f'this engine gives {same} of 600 rows of SWARM-001 exactly'); assert same == 600
    print('\nFound in %, scattered / patches. Conditions: slips in 100 steps, or "lost": four of eight walkers stop after tick 80')
    combine, team = ('Combine', rule(1, 1)), ('Team (chance .8, everywhere)', rule(1, 1, .8))
    print('\nA. Why do slips help Team on patches? 4,000 maps of each kind')
    table(Maps(1100000, 4000), [combine, team, ('straight on only while nothing smells', rule(1, 1, .8, 1)), ('Team, 5% random steps that keep off marks', rule(1, 1, .8, jitter=.05)),
                                ('Team, 5% random steps that ignore marks', rule(1, 1, .8, through=.05)), ('Combine, 5% random steps that ignore marks', rule(1, 1, through=.05))], (0, 5))
    m = Maps(1110000, 4000)
    print('\nB. Straight on only while nothing smells: how often? 4,000 other maps of each kind')
    table(m, [('Plan', rule(plan=1)), combine, team] + [(f'chance {x}', rule(1, 1, x, 1)) for x in (.5, .7, .8, .9, .95, 1)], (0, 1, 2, 5, 10, 'lost'))
    four = [('nothing shared', rule(0, 1, .9, 1, 1)), ('visits shared', rule(1, 1, .9, 1, 1)), ('finds shared', rule(0, 1, .9, 1)), ('both shared', rule(1, 1, .9, 1))]
    print('\nC. What sharing adds, the same maps, chance .9'); table(m, four, (0, 1, 2, 5, 10, 'lost'))
    print('\nD. Differences on 8,192 further maps of each kind, in points; s.e. for 2,048 maps; the four quarters of the maps')
    m = Maps(1200000, 8192); named = four + [combine, ('Plan', rule(plan=1))]; ix = {a: q for q, (a, _) in enumerate(named)}
    for c in (0, 5):
        for k in KINDS:
            o = m.run(k, [r for _, r in named], c)[:, :, 0] * 1.25
            for a, b in (('nothing shared', 'Combine'), ('finds shared', 'nothing shared'), ('visits shared', 'nothing shared'), ('both shared', 'nothing shared'), ('both shared', 'Plan'), ('nothing shared', 'Plan')):
                d = o[:, ix[a]] - o[:, ix[b]]
                print(f'  slips {c} {"scattered" if k == "uniform" else "patches":9s} {a + " minus " + b:36s} {d.mean():+6.2f}   s.e. {d.std() / 2048 ** .5:.2f}   ' + ' '.join(f'{x:+.2f}' for x in d.reshape(4, -1).mean(1)))
