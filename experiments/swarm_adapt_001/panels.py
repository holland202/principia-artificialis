"""SWARM-ADAPT-001: walks the two registered panels and writes down what happened. It judges nothing; score.py does that.
Registration: docs/SWARM-ADAPT-001_PREREG.md, by ChatGPT. Grok chose the eight fields of panel A.

  python experiments/swarm_adapt_001/panels.py results/swarm_adapt_001/registered      numpy and a C compiler, a few minutes

Out: raw_a.csv, raw_b.csv (one row per map), maps.jsonl.gz (every map, clump by clump), prefix.jsonl.gz (panel B: every step up to the turn).
explore.c and room.c are frozen and used as they are. panels.c walks panel B again with a record of the first part. A failed check stops the panel, names the
map, and nothing is written."""
import csv, ctypes, gzip, hashlib, json, os, platform, subprocess, sys, tempfile, time
from multiprocessing import Pool
from pathlib import Path
from random import Random
import numpy as np
import explore as e, room

HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; plan = e.plan
so = os.environ.get('SWARM_PANELS_SO') or os.path.join(tempfile.mkdtemp(), 'panels.so')
if 'SWARM_PANELS_SO' not in os.environ:
    subprocess.run([os.environ.get('CC', 'cc'), '-O3', '-shared', '-fPIC', '-o', so, str(HERE / 'panels.c')], check=True); os.environ['SWARM_PANELS_SO'] = so
lib = ctypes.CDLL(so)

FROZEN = {'docs/SWARM-ADAPT-001_PREREG.md': 'b036d824b8d765f730bf7686ea0e6a7e56a820d80f3080df6bbd8b43a8256041',
          'experiments/swarm_adapt_001/explore.c': '2d786ff733454ef16c7224cc92ec12ff7563051f36397a2ce22c8eff86a64f1a',
          'experiments/swarm_adapt_001/room.c': 'b3228d6b1d617bd14b8a9fc7d39d460e1451db2f8a28a38ee1740bc30e16895f',
          'experiments/swarm_adapt_001/explore.py': '37bb857b8270e6d4ee253637c0ac54dcdbb282a7931fde167b467aa6ba692b09',
          'experiments/swarm_adapt_001/room.py': 'b45c063eb036dbff508f27bf65993f4f2eabf38b102b117853aec89dccf397e2',
          'experiments/swarm_plan_001/run.py': 'dc889d9e48957966693c25017fac5341914b0ea3c0477460dc860eb74a2b7206',
          'experiments/swarm_001/pilot.py': '4bffc6ab24c3934ab881f948d5b4a72ef7d39fe136c140f25d2cbc47c0952f0c'}
NEW = ('panels.c', 'panels.py', 'score.py', 'test_score.py')
#     side, walkers, ticks, targets, clumps, width, slips in 100 steps (B: and the tick of the turn)
A = {'A1': (25, 4, 80, 30, 0, 0, 0), 'A2': (50, 8, 100, 40, 1, 9, 15), 'A3': (30, 16, 40, 120, 0, 0, 0), 'A4': (40, 32, 60, 80, 0, 0, 5),
     'A5': (45, 6, 160, 90, 6, 7, 0), 'A6': (55, 10, 120, 150, 10, 9, 2), 'A7': (35, 5, 200, 50, 3, 11, 0), 'A8': (60, 8, 180, 200, 15, 5, 1)}
B = {'B1': (36, 8, 128, 64, 4, 7, 0, 16), 'B2': (44, 8, 144, 96, 6, 7, 5, 18), 'B3': (52, 16, 144, 144, 8, 7, 2, 18), 'B4': (44, 32, 48, 96, 6, 7, 0, 6)}
MAPS, FIRST, TWICE = 1024, {'A': 2_000_000, 'B': 2_100_000}, 16
VISITS, CALL, PLAN = e.rule(visits=1, mine=8), e.rule(visits=1, mine=8, **e.CALL), e.rule(plan=1, mine=-1)
SETTING = ('side', 'walkers', 'ticks', 'targets', 'clumps', 'width', 'slips')
HEAD_A = ('field', 'map', *SETTING, 'map_sha', 'input_sha', *(f'{a}_{x}' for a in ('visits', 'call') for x in ('found', 'visits', 'calls')))
HEAD_B = ('pair', 'layout', 'map', *SETTING, 'turn', 'map_sha', 'input_sha', 'prefix_sha', 'V', 'H', 'E', 'J', 'cue', *(f'{a}_{x}' for a in ('plan', 'call', 'delayed', 'cue') for x in ('found', 'visits', 'calls')),
          'cue_reports', 'cue_decisions', 'report_cells', 'report_hits')
sha = lambda text: hashlib.sha256(text.encode() if isinstance(text, str) else text).hexdigest()
short = lambda x: sha(x)[:16]
pointer = lambda x: None if x is None else x.ctypes.data_as(ctypes.c_void_p)
made = {}

class Stop(Exception): pass
def need(good, what):
    if not good: raise Stop(what)

def new_map(n, targets, clumps, width, number):
    """The registered map: the centres in the order they were drawn, and the targets of each clump. The first clumps get what is left over."""
    r = Random(number)
    if not clumps: return [], [sorted(r.sample(range(n * n), targets))]
    h, taken, centres, parts = width // 2, set(), [], []
    for c in range(clumps):
        share = targets // clumps + (c < targets % clumps)
        for _ in range(10_000):
            i = r.randrange(n * n); pool = [j for a in range(-h, h + 1) for b in range(-h, h + 1) if (j := (i // n + a) % n * n + (i % n + b) % n) not in taken]
            if len(pool) >= share: break
        else: raise Stop(f'map {number}: no room for clump {c + 1} in 10,000 tries')
        got = r.sample(pool, share); taken.update(got); centres.append(i); parts.append(sorted(got))
    return centres, parts

def prepare(name, layout, s, numbers):
    """Everything the walkers of these maps are given, the maps for the record, and a digest of each input."""
    n, k, T, U, clumps, width, c = s[:7]; N = len(numbers); key = (n, k, T, U, clumps)
    if layout == 'scattered': clumps = width = 0
    if key not in made: made[key] = plan.Field(n, k, U, max(s[4], 1), ticks=T)
    f = made[key]; targets, lot, slip, maps, old = np.zeros((N, n * n), np.uint8), np.zeros((N, T * k)), np.zeros((N, T * k), np.int8) if c else None, [], 0
    for q, m in enumerate(numbers):
        centres, parts = new_map(n, U, clumps, width, m); cells = sorted(j for p in parts for j in p)
        need(len(set(cells)) == len(cells) == U and 0 <= cells[0] and cells[-1] < n * n, f'{name} {layout} map {m}: not {U} different targets inside the field')
        targets[q, cells] = 1; lot[q] = np.array(plan.lots(f, m)).ravel()
        if c: slip[q] = np.array(plan.slips_at(plan.slip_lots(f, m), c)).ravel()
        maps.append(dict(field=name, layout=layout, map=m, centres=centres, parts=parts, sha=short(','.join(map(str, cells)))))
        need(short(','.join(map(str, np.flatnonzero(targets[q])))) == maps[-1]['sha'], f'{name} {layout} map {m}: the walkers get another map than the record says')
        if not clumps or width == 7 and U % clumps == 0:                # what the old generator can make must come out the same
            need(f.world(m, 'patches' if clumps else 'scattered') == set(cells), f'{name} {layout} map {m}: not the map of the old generator'); old += 1
    return f, targets, lot, slip, maps, old

digests = lambda *x: [short(b''.join(y[q].tobytes() for y in x if y is not None)) for q in range(len(x[0]))]

def frozen(f, targets, lot, slip, rules):
    out = np.zeros((len(targets), len(rules), 5), np.int32); e.lib.field(f.n)
    e.lib.batch(pointer(targets), pointer(lot), pointer(slip), len(targets), f.k, f.ticks, (e.Rule * len(rules))(*[e.Rule(*r) for r in rules]), len(rules), pointer(out)); return out

def table(f, q, targets, lot, slip): return set(np.flatnonzero(targets[q]).tolist()), lot[q].reshape(f.ticks, f.k).tolist(), None if slip is None else slip[q].reshape(f.ticks, f.k).tolist()

def panel_a(job):
    name, layout, s, numbers, twice = job; f, targets, lot, slip, maps, old = prepare(name, layout, s, numbers); before = digests(targets, lot, slip)
    out = frozen(f, targets, lot, slip, (VISITS, CALL)); need(digests(targets, lot, slip) == before, f'{name}: a walk changed its input'); rows, again = [], 0
    for q, m in enumerate(numbers):
        v, c = out[q].tolist()
        rows.append((name, m, *s[:7], maps[q]['sha'], before[q], v[0], v[2], v[4], c[0], c[2], c[4]))
        if m in twice: need(e.call_again(f, *table(f, q, targets, lot, slip)) == (c[0], c[2], c[4]), f'{name} map {m}: Call written a second time gives something else'); again += 1
    return rows, maps, [], dict(old=old, again=again)

def turns(V, H, E, J): return V >= 2 and H >= 2 and E > 0 and 2 * (J * V * (V - 1) - E * H * (H - 1)) > 3 * V * (V - 1)

def panel_b(job):
    name, layout, s, numbers, twice = job; f, targets, lot, slip, maps, old = prepare(name, layout, s, numbers); before = digests(targets, lot, slip)
    N, k, T, cut = len(numbers), f.k, f.ticks, s[7]; turn = np.array([T, 0, cut], np.int32); here = lambda q, what: f'{name} {layout} map {numbers[q]}: {what}'
    out, went, headed, took, at = np.zeros((N, 3, 8), np.int32), *(np.zeros((N, 3, cut * k), np.int8) for _ in range(3)), np.zeros((N, 3, k), np.int16)
    lib.field(f.n); lib.record(pointer(targets), pointer(lot), pointer(slip), N, k, T, pointer(turn), 3, cut, *map(pointer, (out, went, headed, took, at)))
    first = np.zeros((N, 3, 6), np.int32); room.lib.field(f.n); room.lib.batch(pointer(targets), pointer(lot), pointer(slip), N, k, T, pointer(turn), pointer(np.zeros(3, np.int32)), 3, pointer(first))
    ends = frozen(f, targets, lot, slip, (CALL, PLAN)); need(digests(targets, lot, slip) == before, f'{name}: a walk changed its input'); rows, prefix, again = [], [], 0
    for q, m in enumerate(numbers):
        o, r = out[q].tolist(), first[q].tolist(); P, C, D = o
        need(all(x[0] == y[0] and x[1] + x[2] == y[1] for x, y in zip(o, r)) and D[3:7] == r[2][2:], here(q, 'room.c walks it differently'))
        need((C[0], C[1], C[2]) == tuple(ends[q, 0, [0, 2, 4]].tolist()), here(q, 'turning at 0 is not the frozen Call')); need(P[0] == ends[q, 1, 0] and P[1] == P[2] == ends[q, 1, 2] == ends[q, 1, 4] == 0, here(q, 'turning at the end is not the frozen plan'))
        need(P[3:] == D[3:] and all((x[q, 0] == x[q, 2]).all() for x in (went, headed, took, at)), here(q, 'plan and delayed Call differ before the turn'))
        V, H, E, J = D[3:7]; need(1 <= V <= k * cut + 1 and 0 <= H <= min(V, s[3]) and 0 <= J <= E, here(q, 'impossible counts at the turn')); cue = turns(V, H, E, J); X = D if cue else P
        record = [''.join(map(str, went[q, 2])), ''.join(map(str, headed[q, 2])), [[z // k + 1, z % k] for z in np.flatnonzero(took[q, 2]).tolist()], at[q, 2].tolist(), int(targets[q, f.start])]
        prefix.append(dict(zip(('field', 'layout', 'map', 'went', 'headed', 'took', 'at', 'centre', 'sha'), (name, layout, m, *record, short(json.dumps(record))))))
        rows.append((name, layout, m, *s[:4], *(s[4:6] if layout == 'clustered' else (0, 0)), s[6], cut, maps[q]['sha'], before[q], prefix[-1]['sha'], V, H, E, J, int(cue), *P[:3], *C[:3], *D[:3], *X[:3], k, 1, D[7], H))
        if m in twice:                                                  # the first part and the branch that was taken, by the second implementation in room.py
            w = table(f, q, targets, lot, slip); early, late = room.again(f, *w, cut, 0), room.again(f, *w, T, 0)
            need(early[2:] == (V, H, E, J) and early[:2] == (D[0], D[1] + D[2]) and late[:2] == (P[0], 0) and (early if cue else late)[:2] == (X[0], X[1] + X[2]), here(q, 'room.py\'s second implementation gives something else'))
            need(plan.walk(f, w[0], w[1], 'Plan+position', w[2])[0] == P[0], here(q, 'SWARM-PLAN-001\'s own plan finds something else')); again += 1
    return rows, maps, prefix, dict(old=old, again=again, same=N)

def write(path, lines):
    """Lines as gzip, the same bytes on every run."""
    with open(path, 'wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0, compresslevel=9) as z:
        for x in lines: z.write((json.dumps(x, separators=(',', ':')) + '\n').encode())

def make(folder, a=A, b=B, maps=MAPS, first=FIRST, twice=TWICE, processes=None):
    """Walks both panels and writes the four files. Returns how many comparisons were made."""
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True); done, manifest, prefix = {}, [], []; numbers = lambda part, j: range(first[part] + 10_000 * j, first[part] + 10_000 * j + maps)
    jobs = {'a': [(x, 'clustered' if s[4] else 'scattered', s, numbers('A', j)) for j, (x, s) in enumerate(a.items(), 1)], 'b': [(x, y, s, numbers('B', j)) for j, (x, s) in enumerate(b.items(), 1) for y in ('scattered', 'clustered')]}
    with Pool(processes or os.cpu_count()) as pool:
        for part, walk, head in (('a', panel_a, HEAD_A), ('b', panel_b, HEAD_B)):
            rows, count = [], dict(old=0, again=0, same=0)
            for got in pool.imap(walk, [(x, y, s, m[i:i + 16], range(m[0], m[0] + twice)) for x, y, s, m in jobs[part] for i in range(0, maps, 16)]):
                rows += got[0]; manifest += got[1]; prefix += got[2]
                for z in got[3]: count[z] += got[3][z]
            seen = {}
            for m in manifest: need(seen.setdefault((m['field'], m['layout'], m['sha']), m['map']) == m['map'], f"{m['field']} {m['layout']}: maps {seen[m['field'], m['layout'], m['sha']]} and {m['map']} are the same")
            with open(folder / f'raw_{part}.csv', 'w', newline='') as z: w = csv.writer(z, lineterminator='\n'); w.writerow(head); w.writerows(rows)
            done[part] = dict(count, rows=len(rows))
    write(folder / 'maps.jsonl.gz', manifest); write(folder / 'prefix.jsonl.gz', prefix); return done

def main():
    began = time.time(); folder = Path(sys.argv[1]); say = lambda *c: subprocess.run(c, capture_output=True, text=True, cwd=ROOT).stdout.strip()
    print('SWARM-ADAPT-001, both registered panels. EVERY NUMBER BELOW IS A CHECK OR A COUNT, NOTHING IS JUDGED HERE')
    print(f"command   python {' '.join(sys.argv)}\ncommit    {say('git', 'rev-parse', 'HEAD')}, changed files: {len(say('git', 'status', '--porcelain', '--untracked-files=no').splitlines())}")
    print(f"platform  {platform.platform()}, Python {platform.python_version()}, numpy {np.__version__}\ncompiler  {say(os.environ.get('CC', 'cc'), '--version').splitlines()[0]}, -O3")
    for x, want in FROZEN.items(): got = sha((ROOT / x).read_bytes()); print(f'frozen    {got}  {x}'); need(got == want, f'{x} is not the frozen file')
    for x in NEW: print(f'new       {sha((HERE / x).read_bytes())}  experiments/swarm_adapt_001/{x}')
    d = make(folder); a, b = d['a'], d['b']
    print(f"panel A   {a['rows']} maps, two arms each: {2 * a['rows']} walks. {a['old']} maps compared with the old generator, all the same. {a['again']} walks of Call done again by explore.py's second implementation, all the same")
    print(f"panel B   {b['rows']} maps, three arms each: {3 * b['rows']} walks. {b['old']} maps compared with the old generator, all the same. {b['same']} maps: all three walks as in room.c, turn 0 as Call and turn T as the plan in explore.c, plan and delayed Call the same up to the turn")
    print(f"          {b['again']} maps walked again by room.py's second implementation up to the turn and on the branch taken, and by SWARM-PLAN-001's own plan, all the same")
    for x in ('raw_a.csv', 'raw_b.csv'): print(f'out       {sha((folder / x).read_bytes())}  {x}')
    for x in ('maps.jsonl.gz', 'prefix.jsonl.gz'): print(f'out       {sha(gzip.decompress((folder / x).read_bytes()))}  {x}, unpacked')
    print(f'took      {time.time() - began:.0f} s')

if __name__ == '__main__':
    try: main()
    except Stop as stop: print(f'STOPPED: {stop}'); sys.exit(1)
