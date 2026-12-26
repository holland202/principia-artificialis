"""SWARM-PLAN-002: the four named maps of the larger field, drawn for a person to look at (C-SYNTH).  python experiments/swarm_plan_002/draw.py > results/swarm_plan_002/maps.txt"""
import run

f = run.PANEL['large'][0]; n = f.n
print('Two registered maps of each kind on the larger field. # is a target, + the cell where all sixteen walkers start, . an empty cell. The edges are joined.')
for kind in run.one.KINDS:
    for m in (run.BASE + 600, run.BASE + 601):
        t = f.world(m, kind); touching = sum(any(j in t for j in f.next[i]) for i in t)
        print(f'\n{kind}, map {m}: {len(t)} targets, {touching} of them touch another one' + (', target on the start cell' if f.start in t else ''))
        for x in range(n):
            print(''.join('#' if x * n + y in t else '+' if x * n + y == f.start else '.' for y in range(n)))
