"""SWARM-PLAN-001, exploration as run before the registration. EXPLORATORY: nothing here is a finding.

python experiments/swarm_plan_001/explore.py > results/swarm_plan_001/explore.txt     (needs numpy and a C compiler, about a minute)
Maps used: 1,000,000 to 1,050,239. Never the pilot's (0-99), ChatGPT's sizing maps (500-519) or its registered panel (2000-2255)."""
import csv, ctypes, os, subprocess, sys, tempfile
from pathlib import Path
from random import Random
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'swarm_001'))
import pilot

so = os.path.join(tempfile.mkdtemp(), 'explore.so')
subprocess.run([os.environ.get('CC', 'cc'), '-O3', '-shared', '-fPIC', '-o', so, str(HERE / 'explore.c')], check=True)
lib = ctypes.CDLL(so)
KINDS = ('uniform', 'clustered')

class Rule(ctypes.Structure):
    _fields_ = [(n, ctypes.c_int) for n in ('shared', 'scent', 'k', 'r', 'life', 'plan')] + [('keep', ctypes.c_double)]

def rule(shared=0, scent=0, k=2, r=4, life=20, plan=0, keep=0.0): return Rule(shared, scent, k, r, life, plan, keep)

def maps(seeds, kind):
    targets, lot = np.zeros((len(seeds), 1600), np.uint8), np.zeros((len(seeds), 1280))
    for q, s in enumerate(seeds):
        targets[q, list(pilot.world(s, kind))] = 1
        g = Random(10000 + s); lot[q] = [g.random() for _ in range(1280)]
    return targets, lot

def batch(m, rules, stop=None, slip=None):
    n = len(m[0]); out = np.zeros((n, len(rules), 3), np.int32); p = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p)
    stop = np.full((n, 8), 160, np.int32) if stop is None else stop
    lib.batch(p(m[0]), p(m[1]), p(stop), p(slip), n, (Rule * len(rules))(*rules), len(rules), p(out))
    return out

def check():
    rows = {(r['layout'], int(r['seed']), r['mode']): (int(r['found160']), int(r['coverage']), int(r['found40']))
            for r in csv.DictReader(open(HERE.parents[1] / 'results/swarm_001/raw.csv', newline=''))}
    same = 0
    for kind in KINDS:
        o = batch(maps(range(100), kind), [rule(), rule(shared=1), rule(scent=1)])
        same += sum(tuple(map(int, o[s, q])) == rows[kind, s, m] for s in range(100) for q, m in enumerate(('personal', 'avoid', 'follow')))
    print(f'this engine gives {same} of {len(rows)} rows of SWARM-001 exactly'); assert same == 600

def table(first, n, named):
    m = {k: maps(range(first, first + n), k) for k in KINDS}
    o = {k: batch(m[k], [r for _, r in named]) for k in KINDS}
    for q, (name, _) in enumerate(named):
        u, c = (o[k][:, q].mean(0) for k in KINDS)
        print(f'  {name:44s} scattered {u[0]*1.25:6.2f}   patches {c[0]*1.25:6.2f}   both {(u[0]+c[0])*.625:6.2f}   cells visited {u[1]/16:6.2f} / {c[1]/16:6.2f}')

ARMS = [('personal', rule()), ('avoid', rule(shared=1)), ('follow', rule(scent=1)), ('combine', rule(shared=1, scent=1)), ('loner', rule(keep=.8)),
        ('spread', rule(shared=1, keep=.8)), ('team', rule(shared=1, scent=1, keep=.8)), ('plan', rule(plan=1)), ('plan+position', rule(plan=2))]
SLIPS, PANEL = (0, .01, .02, .05, .10), 512

def panel(p):
    seeds = range(1040000 + p * PANEL, 1040000 + (p + 1) * PANEL)
    u, v, stop = np.zeros((PANEL, 1280)), np.zeros((PANEL, 1280)), np.full((PANEL, 8), 160, np.int32)
    for q, s in enumerate(seeds):
        g = Random(20000 + s); z = np.array([g.random() for _ in range(2560)]); u[q], v[q] = z[::2], z[1::2]
        stop[q, Random(30000 + s).sample(range(8), 4)] = 80
    out = np.zeros((2, len(SLIPS) + 1, len(ARMS), 2))
    for l, kind in enumerate(KINDS):
        m = maps(seeds, kind)
        for e, x in enumerate(SLIPS + (None,)):
            slip = np.where(u < x, (3 * v).astype(np.int8), -1).astype(np.int8) if x else None
            out[l, e] = batch(m, [r for _, r in ARMS], stop if x is None else None, slip)[:, :, :2].mean(0) / (.8, 16)
    return out

if __name__ == '__main__':
    check()
    print('\nA. SWARM-002\'s rules on 4,000 other maps of each kind, found in %')
    table(1000000, 4000, ARMS[:4] + [('switch (follow with two finds within 4)', rule(shared=1, scent=2))])
    print('\nB. Walking straighter, and marks that last longer; 3,000 maps of each kind')
    table(1010000, 3000, [(f'{n}, goes straight on with chance {p}', rule(shared=a, scent=b, keep=p)) for n, a, b in (('personal', 0, 0), ('avoid', 1, 0), ('combine', 1, 1)) for p in (0, .5, .7, .8, .9, 1)]
          + [(f'{n}, marks last {life} ticks', rule(shared=1, scent=b, life=life)) for n, b in (('avoid', 0), ('combine', 1)) for life in (20, 40, 80, 160)])
    print('\nC. Twenty panels of 512 maps of each kind: found in % (cells visited in %), mean of the panels')
    o = np.array([panel(p) for p in range(20)]); m = o.mean(0)
    for e, x in enumerate(SLIPS + (None,)):
        print(' ', 'four of eight walkers lost after tick 80' if x is None else f'{x*100:g} of 100 steps slip')
        for a, (name, _) in enumerate(ARMS):
            print(f'    {name:14s} scattered {m[0,e,a,0]:6.2f} ({m[0,e,a,1]:5.2f})   patches {m[1,e,a,0]:6.2f} ({m[1,e,a,1]:5.2f})')
    ix = {n: a for a, (n, _) in enumerate(ARMS)}; f = o[..., 0]; marks = [ix[n] for n in ('avoid', 'follow', 'combine', 'spread', 'team')]
    best = lambda l, e: f[:, l, e][:, marks].max(1); arm = lambda l, e, n: f[:, l, e, ix[n]]
    print('\nD. Candidate predictions on these twenty panels, in points')
    for name, d, bar in (
            ('no slips, scattered: plan minus best marks rule', arm(0, 0, 'plan') - best(0, 0), 15), ('no slips, patches: plan minus best marks rule', arm(1, 0, 'plan') - best(1, 0), 2),
            ('1% slips, scattered: plan minus best marks rule', arm(0, 1, 'plan') - best(0, 1), 4), ('1% slips, patches: best marks rule minus plan', best(1, 1) - arm(1, 1, 'plan'), 2),
            ('5% slips, scattered: best marks rule minus plan', best(0, 3) - arm(0, 3, 'plan'), 2), ('5% slips, patches: best marks rule minus plan', best(1, 3) - arm(1, 3, 'plan'), 15),
            ('5% slips, scattered: plan+position minus best marks rule', arm(0, 3, 'plan+position') - best(0, 3), 8), ('no slips, both kinds: loner minus avoid', (f[:, :, 0, ix['loner']] - f[:, :, 0, ix['avoid']]).mean(1), 1),
            ('patches: team at 5% slips minus team at none', arm(1, 3, 'team') - arm(1, 0, 'team'), 1), ('half lost, scattered: plan minus best marks rule', arm(0, 5, 'plan') - best(0, 5), 5),
            ('no slips, patches: follow minus avoid', arm(1, 0, 'follow') - arm(1, 0, 'avoid'), 2)):
        print(f'  {name:58s} mean {d.mean():+6.2f}   lowest {d.min():+6.2f}   at least {bar} in {(d >= bar).sum()} of {len(d)}')
