"""SWARM-SHARE-001, EXPLORATORY, written after the result and after ChatGPT's review of 2026-12-26. Standard library only; decides nothing.
1. What shared visits and shared finds do alone, added up, and together, from raw.csv.
2. The one place where run.py does not follow the registration's words: a target on the first cell.

  python experiments/swarm_share_001/after_review.py      half a minute; the output is kept in results/swarm_share_001/after_review.txt
"""
import csv, types
import run

rows = list(csv.DictReader(open(run.OUT / 'raw.csv')))
SETTINGS = [('first', 0), ('first', 5), ('large', 0), ('crowd', 0)]
FIELDS = {'first': (run.plan.Field(40, 8, 80, 4), 0, 2048), 'large': (run.plan.Field(60, 16, 180, 9), 3000, 512), 'crowd': (run.plan.Field(40, 32, 80, 4, ticks=40), 4000, 512)}
T = {}                                                   # as run.judge wants it: [targets found, targets there]
for r in rows:
    for arm in run.ARMS:
        x = T.setdefault((r['field'], r['kind'], int(r['slips']), arm), [0, 0]); x[0] += int(r[arm + ' found']); x[1] += FIELDS[r['field']][0].targets

print('1. Targets gained or lost against Alone (points)')
print(f'{"":26s}{"visits only":>17s}{"finds only":>17s}{"added up":>17s}{"both shared":>17s}{"both - added up":>17s}{"finds on top of visits":>24s}')
for field, c in SETTINGS:
    for kind in run.KINDS:
        alone, visits, finds, both = (T[field, kind, c, v][0] for v in run.VERSIONS); there = T[field, kind, c, 'Alone'][1]
        say = lambda d: f'{d:+d} ({100 * d / there:+.2f})'
        print(f'{field:6s} {kind:9s} slips {c}  {say(visits - alone):>17s}{say(finds - alone):>17s}{say(visits + finds - 2 * alone):>17s}{say(both - alone):>17s}{say(both - visits - finds + alone):>17s}{say(both - visits):>24s}')

# The registration: a find reached by several walkers at once belongs to the one with the lowest number. run.py gives a find on the first cell to all of them.
text = open(run.__file__, encoding='utf-8').read(); assert text.count('[(None, start)]') == 1
other = types.ModuleType('first_cell_to_walker_0'); other.__file__ = run.__file__
exec(compile(text.replace('[(None, start)]', '[(0, start)]'), run.__file__, 'exec'), other.__dict__)
stored, new = {(r['field'], r['kind'], int(r['map']), int(r['slips'])): r for r in rows}, {k: list(x) for k, x in T.items()}
print('\n2. A target on the first cell: its find given to all walkers (as run) -> to the one with the lowest number (as registered)')
for field, c in SETTINGS:
    f, first, count = FIELDS[field]
    for kind in run.KINDS:
        hits = 0
        for m in range(run.BASE + first, run.BASE + first + count):
            targets = run.plan.pilot.world(m, run.KINDS[kind]) if f.n == 40 else f.world(m, kind)
            if f.start in targets:
                hits += 1; lot, slip = run.plan.lots(f, m), run.plan.slips_at(run.plan.slip_lots(f, m), c)
                for v, shares in run.VERSIONS.items():
                    was = int(stored[field, kind, m, c][v + ' found']); assert run.search(f, targets, lot, shares, slip)[0] == was
                    new[field, kind, c, v][0] += other.search(f, targets, lot, shares, slip)[0] - was
        gain = lambda t: t[field, kind, c, 'Shares both'][0] - t[field, kind, c, 'Alone'][0]; there = T[field, kind, c, 'Alone'][1]
        print(f'{field:6s} {kind:9s} slips {c}  {hits:3d} of {count:4d} maps   sharing both adds {gain(T):+d} ({100 * gain(T) / there:+.2f}) -> {gain(new):+d} ({100 * gain(new) / there:+.2f})')
for label, t in (('as run', T), ('as registered', new)):
    print(f'{label:14s}', ' '.join(f'{q} {"HELD" if held else "REFUTED"}' for q, held in run.judge(t).items()))
