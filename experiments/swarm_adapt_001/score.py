"""SWARM-ADAPT-001: the gate and the registered bars. Standard library only, and it shares no code with panels.py.
Registration: docs/SWARM-ADAPT-001_PREREG.md, by ChatGPT. The settings of both panels and the bars of panel A are read from its tables, not typed in here.

  python experiments/swarm_adapt_001/score.py results/swarm_adapt_001/registered

Exit 0: the evidence is valid, whatever the verdicts are (REFUTED is a result). Exit 1: it is not valid, and nothing is judged.
It cannot walk, so by itself it cannot tell a wrong number of finds from a right one. That is why it only takes the four files of the registered run (PINNED),
and why verify.py walks everything again and is the front door. Both were added after ChatGPT's audit (note swarm/chatgpt/012); the bars are untouched.
Four readings of the wording were posted on #322 before this was built: note swarm/claude/015."""
import csv, gzip, hashlib, json, struct, sys, zlib
from fractions import Fraction
from math import sqrt
from pathlib import Path
from random import Random

PREREG = 'b036d824b8d765f730bf7686ea0e6a7e56a820d80f3080df6bbd8b43a8256041'
PINNED = {'raw_a.csv': '49be21f03afe7e75644eb3d7fc460ba77e9306fa0661881feca2c2461416b776', 'raw_b.csv': '680cdf9111b136082ad779074c093c5991ad02734d17a8f42b9ec67346103793',      # the packed ones: SHA-256 of what
          'maps.jsonl.gz': 'e2c0d7c77907ecdb23f1c8bcaf4c45fc4beed6d07938b6c2d7c6e91da0f6aa5a', 'prefix.jsonl.gz': '90256374ca9c30a721d56804cd0a34a7adc9e55abe32ba8c9953c0abd43f6821'}   # is inside
MAPS, FIRST, SHUFFLE = 1024, {'A': 2_000_000, 'B': 2_100_000}, 3_100_000
SETTING = ['side', 'walkers', 'ticks', 'targets', 'clumps', 'width', 'slips']
HEAD_A = ['field', 'map', *SETTING, 'map_sha', 'input_sha', 'visits_found', 'visits_visits', 'visits_calls', 'call_found', 'call_visits', 'call_calls']
HEAD_B = ['pair', 'layout', 'map', *SETTING, 'turn', 'map_sha', 'input_sha', 'prefix_sha', 'V', 'H', 'E', 'J', 'cue', 'plan_found', 'plan_visits', 'plan_calls', 'call_found', 'call_visits', 'call_calls',
          'delayed_found', 'delayed_visits', 'delayed_calls', 'cue_found', 'cue_visits', 'cue_calls', 'cue_reports', 'cue_decisions', 'report_cells', 'report_hits']
LAYOUTS = ('scattered', 'clustered')
WORDS = {'field', 'pair', 'layout', 'map_sha', 'input_sha', 'prefix_sha'}

class Bad(Exception): pass
def must(good, what):
    if not good: raise Bad(what)

def registered(text):
    """The two tables of the registration."""
    number = lambda x: Fraction(x.replace('−', '-').replace('—', '0').replace('+', '')); a, b = {}, {}
    for line in text.splitlines():
        x = [y.strip() for y in line.strip().strip('|').split('|')]
        if len(x) == 10 and x[0] in {f'A{j}' for j in range(1, 9)}:
            must(x[9] in ('≤ −1', '≥ +1'), f'{x[0]}: a bar I cannot read'); a[x[0]] = dict(zip(SETTING, (int(number(y)) for y in x[1:8])), guess=number(x[8]), sign=1 if x[9][0] == '≥' else -1)
        if len(x) == 9 and x[0] in {f'B{j}' for j in range(1, 5)}: b[x[0]] = dict(zip([*SETTING, 'turn'], (int(number(y)) for y in x[1:])))
    must(len(a) == 8 and len(b) == 4, 'the registration does not hold eight fields and four pairs'); return a, b

def load(folder):
    folder = Path(folder); d = {}
    for part, head in (('a', HEAD_A), ('b', HEAD_B)):
        with open(folder / f'raw_{part}.csv', newline='') as f: rows = list(csv.reader(f))
        must(rows and rows[0] == head, f'raw_{part}.csv: other columns than expected'); must(all(len(r) == len(head) for r in rows), f'raw_{part}.csv: a row of another length')
        try: d[part] = [{k: v if k in WORDS else int(v) for k, v in zip(head, r)} for r in rows[1:]]
        except ValueError as x: raise Bad(f'raw_{part}.csv: {x}')
    for name in ('maps', 'prefix'): d[name] = [json.loads(x) for x in gzip.decompress((folder / f'{name}.jsonl.gz').read_bytes()).decode().splitlines()]
    return d

short = lambda text: hashlib.sha256(text.encode()).hexdigest()[:16]

def content(path): data = Path(path).read_bytes(); return gzip.decompress(data) if str(path).endswith('.gz') else data
def bound(folder, pins):
    for name, want in pins.items(): must(hashlib.sha256(content(Path(folder) / name)).hexdigest() == want, f'{name}: not the file of the registered run')

def given(s, targets, number):
    """One digest of everything the walkers of this map are given: the map, the lots from Random(10,000 + m), the slips from Random(20,000 + m)."""
    many, r, mask, slips = s['ticks'] * s['walkers'], Random(10_000 + number), bytearray(s['side'] ** 2), b''
    for c in targets: mask[c] = 1
    lots = struct.pack(f'<{many}d', *[r.random() for _ in range(many)])
    if s['slips']: r = Random(20_000 + number); slips = bytes([1 + int(3 * way) if 100 * u < s['slips'] else 0 for u, way in [(r.random(), r.random()) for _ in range(many)]])
    return hashlib.sha256(bytes(mask) + lots + slips).hexdigest()[:16]

def draw(n, targets, clumps, width, number):
    """The map the registration asks for, made here a second time."""
    r = Random(number)
    if clumps == 0: return [], [set(r.sample(range(n * n), targets))]
    used, spots, groups, reach, left = set(), [], [], width // 2, targets % clumps
    for share in [targets // clumps + 1] * left + [targets // clumps] * (clumps - left):
        for _ in range(10_000):
            x, y = divmod(r.randrange(n * n), n); free = [c for c in ((x + a) % n * n + (y + b) % n for a in range(-reach, reach + 1) for b in range(-reach, reach + 1)) if c not in used]
            if len(free) >= share: break
        else: raise Bad(f'map {number}: no room for a clump')
        spots.append(x * n + y); groups.append(set(r.sample(free, share))); used |= groups[-1]
    return spots, groups

def check_map(s, m, clustered):
    """The rules first, each by itself, then the comparison with a map made here from the same number."""
    n, U = s['side'], s['targets']; p, w = (s['clumps'], s['width']) if clustered else (0, 0); who = f"{m['field']} {m['layout']} map {m['map']}"; cells = [c for g in m['parts'] for c in g]
    must(len(cells) == U, f'{who}: {len(cells)} targets, not {U}'); must(len(set(cells)) == U, f'{who}: a target twice'); must(all(0 <= c < n * n for c in cells), f'{who}: a target outside the field')
    must(len(m['centres']) == p and [len(g) for g in m['parts']] == ([U // p + (c < U % p) for c in range(p)] if p else [U]), f'{who}: the targets are shared out over the clumps in another way')
    for at, g in zip(m['centres'], m['parts']):
        for c in g:
            a, b = abs(at // n - c // n), abs(at % n - c % n); must(max(min(a, n - a), min(b, n - b)) <= w // 2, f'{who}: a target outside its clump')
    must(m['sha'] == short(','.join(map(str, sorted(cells)))), f'{who}: another digest than its targets give')
    spots, groups = draw(n, U, p, w, m['map']); must(spots == m['centres'] and groups == [set(g) for g in m['parts']], f'{who}: not the map that belongs to this number'); return set(cells)

def turns(V, H, E, J): return V >= 2 and H >= 2 and E > 0 and 2 * (J * V * (V - 1) - E * H * (H - 1)) > 3 * V * (V - 1)

def first_part(s, targets, p, who):
    """Walks the recorded steps again. Returns what the group has seen at the turn: V, H, E, J, and how much stands in the reports."""
    n, k, cut = s['side'], s['walkers'], s['turn']; begin = n // 2 * n + n // 2; went = p['went']
    must(len(went) == len(p['headed']) == cut * k and set(went + p['headed']) <= set('0123'), f'{who}: steps missing before the turn')
    must(p['sha'] == short(json.dumps([went, p['headed'], p['took'], p['at'], p['centre']])), f'{who}: the first part was changed')
    go = {'0': (1, 0), '1': (-1, 0), '2': (0, 1), '3': (0, -1)}; pos, seen, left = [begin] * k, [{begin} for _ in range(k)], set(targets); hits, took = left & {begin}, []; left -= hits
    must(p['centre'] == len(hits), f'{who}: the target on the start cell')
    for t in range(cut):
        for a in range(k): dx, dy = go[went[t * k + a]]; pos[a] = (pos[a] // n + dx) % n * n + (pos[a] % n + dy) % n; seen[a].add(pos[a])
        for a in range(k):
            if pos[a] in left: left.remove(pos[a]); hits.add(pos[a]); took.append([t + 1, a])
    must(took == p['took'], f'{who}: other finds than these steps give on this map'); must(pos == p['at'], f'{who}: the walkers stand somewhere else at the turn'); cells = set().union(*seen)
    pairs = {(min(i, j), max(i, j)) for i in cells for j in ((i // n + 1) % n * n + i % n, i // n * n + (i % n + 1) % n) if j in cells}
    return len(cells), len(hits), len(pairs), sum(i in hits and j in hits for i, j in pairs), sum(map(len, seen))

def same_setting(row, s, clustered, who): must([row[x] for x in SETTING] == [0 if x in ('clumps', 'width') and not clustered else s[x] for x in SETTING], f'{who}: another setting than registered')

def check_a(row, s, m, targets):
    who, U = f"{row['field']} map {row['map']}", s['targets']; same_setting(row, s, True, who); must(row['map_sha'] == m['sha'], f'{who}: not walked on this map'); must(row['input_sha'] == given(s, targets, row['map']), f'{who}: the walkers were given something else')
    must(all(0 <= row[f'{x}_found'] <= U for x in ('visits', 'call')), f'{who}: an impossible number of finds'); must(row['visits_visits'] == row['call_visits'] == s['walkers'] * s['ticks'], f'{who}: not every visit is counted')
    must(row['visits_calls'] == 0 and 0 <= row['call_calls'] <= row['call_found'], f'{who}: an impossible number of calls')

def check_b(row, s, m, targets, p):
    who, U, k, T = f"{row['pair']} {row['layout']} map {row['map']}", s['targets'], s['walkers'], s['ticks']; same_setting(row, s, row['layout'] == 'clustered', who); must(row['turn'] == s['turn'], f'{who}: another turn than registered')
    must(row['map_sha'] == m['sha'], f'{who}: not walked on this map'); must(row['input_sha'] == given(s, targets, row['map']), f'{who}: the walkers were given something else'); must(row['prefix_sha'] == p['sha'], f'{who}: the first part belongs to another row')
    must(0 <= row['H'] <= row['V'] and 0 <= row['J'] <= row['E'], f'{who}: impossible counts at the turn'); V, H, E, J, cells = first_part(s, targets, p, who); must((row['V'], row['H'], row['E'], row['J']) == (V, H, E, J), f"{who}: counts at the turn are {V}, {H}, {E}, {J}, not {row['V']}, {row['H']}, {row['E']}, {row['J']}")
    must(row['cue'] in (0, 1) and bool(row['cue']) == turns(V, H, E, J), f'{who}: the cue decided against its own rule')
    must(all(H * (x != 'call') <= row[f'{x}_found'] <= U for x in ('plan', 'call', 'delayed')), f'{who}: an impossible number of finds')
    must(row['plan_visits'] == row['plan_calls'] == 0, f'{who}: the plan sends nothing'); must(row['call_visits'] == k * T and row['delayed_visits'] == k * (T - s['turn']), f'{who}: not every visit is counted')
    must(all(0 <= row[f'{x}_calls'] <= row[f'{x}_found'] for x in ('call', 'delayed')), f'{who}: an impossible number of calls')
    must(all(row[f'cue_{x}'] == row[f"{'delayed' if row['cue'] else 'plan'}_{x}"] for x in ('found', 'visits', 'calls')), f'{who}: the cue arm is not the branch that was chosen')
    must(row['cue_reports'] == k and row['cue_decisions'] == 1, f'{who}: the reports and the decision are not charged'); must((row['report_cells'], row['report_hits']) == (cells, H), f'{who}: other entries in the reports than were walked')

def gate(d, A, B, maps=MAPS, first=FIRST):
    """Everything has to be there exactly once and fit together. Returns the rows by field, in the order of the maps."""
    want = {(x, 'clustered' if s['clumps'] else 'scattered'): range(first['A'] + 10_000 * j, first['A'] + 10_000 * j + maps) for j, (x, s) in enumerate(A.items(), 1)}
    want |= {(x, y): range(first['B'] + 10_000 * j, first['B'] + 10_000 * j + maps) for j, x in enumerate(B, 1) for y in LAYOUTS}; out = {}
    def once(rows, keys, name):
        got = {}
        for r in rows: q = keys(r); must(q not in got, f'{name}: {q} is there twice'); got[q] = r
        return got
    M = once(d['maps'], lambda m: (m['field'], m['layout'], m['map']), 'maps'); P = once(d['prefix'], lambda p: (p['field'], p['layout'], p['map']), 'prefix')
    a = once(d['a'], lambda r: (r['field'], 'clustered' if r['clumps'] else 'scattered', r['map']), 'raw_a.csv'); b = once(d['b'], lambda r: (r['pair'], r['layout'], r['map']), 'raw_b.csv')
    full = {(*x, m) for x, ids in want.items() for m in ids}; fa, fb = {x for x in full if x[0] in A}, {x for x in full if x[0] in B}
    for name, got, need in (('maps', M, full), ('raw_a.csv', a, fa), ('raw_b.csv', b, fb), ('prefix', P, fb)):
        gone, more = sorted(need - set(got)), sorted(set(got) - need); must(not gone, f'{name}: {gone[:1]} is missing, {len(gone)} in all'); must(not more, f'{name}: {more[:1]} does not belong here')
    for (x, y), ids in want.items():
        s = A.get(x) or B[x]; must(len({frozenset(c for g in M[x, y, m]['parts'] for c in g) for m in ids}) == maps, f'{x} {y}: the same map twice'); T = {m: check_map(s, M[x, y, m], y == 'clustered') for m in ids}
        out[x, y] = [(a if x in A else b)[x, y, m] for m in ids]
        for m in ids: check_a(a[x, y, m], s, M[x, y, m], T[m]) if x in A else check_b(b[x, y, m], s, M[x, y, m], T[m], P[x, y, m])
        arms = ('visits', 'call') if x in A else ('plan', 'call', 'delayed')
        for i, u in enumerate(arms):
            for v in arms[i + 1:]: must(any(r[f'{u}_found'] != r[f'{v}_found'] for r in out[x, y]), f'{x} {y}: {u} and {v} are the same arm')
    for x in B:
        for m in want[x, 'scattered']: must(all(P[x, 'scattered', m][z] == P[x, 'clustered', m][z] for z in ('went', 'headed', 'at')), f'{x} map {m}: the plan walked differently on the two layouts')
    return out

# -------------------------------------------------------------------------------------------------------------------------------------- the bars, all exact
def stats(x, U):
    """Mean in points and squared standard error, from differences in targets."""
    N, S, Q = len(x), sum(x), sum(v * v for v in x); return Fraction(100 * S, N * U), Fraction(N * Q - S * S, N * N * (N - 1)) * Fraction(10_000, U * U)
def over(mean, se2, bar): d = mean - bar; return d > 0 and d * d > 9 * se2           # mean - 3 SE >  bar
def at_least(mean, se2, bar): d = mean - bar; return d >= 0 and d * d >= 9 * se2      # mean - 3 SE >= bar
def at_most(mean, se2, bar): return at_least(-mean, se2, -bar)                        # mean + 3 SE <= bar
def held_a(mean, se2, sign): return sign * mean >= 1 and over(sign * mean, se2, 0)
def why_a(mean, se2, sign): return 'the other way round' if sign * mean <= 0 else ' and '.join(w for w, bad in (('too small', sign * mean < 1), ('not clear of zero', not over(sign * mean, se2, 0))) if bad)
def band(mean, se2): z = 3 * sqrt(se2); return f'{float(mean):+7.3f}  [{float(mean) - z:+7.3f}, {float(mean) + z:+7.3f}]'
word = lambda x: 'HELD' if x else 'REFUTED'
average = lambda rows, x: sum(r[x] for r in rows) / len(rows)

def judge(out, A, B):
    """Prints both panels. Returns every verdict by name."""
    v = {}; print('\nPANEL A. Call minus Visits in points, with 3 standard errors each way'); print('        found by Visits   by Call   minus                              guess   bar     calls per map')
    for x, s in A.items():
        rows = out[x, 'clustered' if s['clumps'] else 'scattered']; m, z = stats([r['call_found'] - r['visits_found'] for r in rows], s['targets']); v[x] = held_a(m, z, s['sign']); one = 100 / s['targets']
        print(f"  {x}    {average(rows, 'visits_found') * one:8.2f}%      {average(rows, 'call_found') * one:6.2f}%   {band(m, z)}   {float(s['guess']):+5.1f}   {'>= +1' if s['sign'] > 0 else '<= -1'}   {average(rows, 'call_calls'):5.1f}   {word(v[x])}{'' if v[x] else ': ' + why_a(m, z, s['sign'])}")
    down, up = (sum(v[x] for x, s in A.items() if s['sign'] == g) for g in (-1, 1)); v['A9'] = down + up >= 6 and min(down, up) >= 3; print(f'  A9    {down + up} of {len(A)} held, {down} where Call should lose and {up} where it should gain: {word(v["A9"])}')
    print('\nPANEL B. Points over the plan with known position, with 3 standard errors each way'); print('                   found by the plan   turns on    cue                                turning always at 1/8              Call from the start'); rate, gain, late = {}, {}, {}
    for x, s in B.items():
        for y in LAYOUTS:
            rows = out[x, y]; U = s['targets']; rate[x, y] = Fraction(sum(r['cue'] for r in rows), len(rows)); gain[x, y], late[x, y], call = (stats([r[f'{q}_found'] - r['plan_found'] for r in rows], U) for q in ('cue', 'delayed', 'call'))
            print(f"  {x} {y}      {average(rows, 'plan_found') * 100 / U:6.2f}%         {float(100 * rate[x, y]):6.2f}%   {band(*gain[x, y])}   {band(*late[x, y])}   {band(*call)}")
    for j, x in enumerate(B, 1):
        if j < 4: v[f'B-P{j}'] = gain[x, 'clustered'][0] >= 1 and over(*gain[x, 'clustered'], 0)
        else: v['B-P4'] = at_most(*gain[x, 'clustered'], 1)
        v[f'B-S{j}'] = at_least(*gain[x, 'scattered'], -1)
    print('\n  Messages per map: visits told + calls + reports + decision; and what stands in the reports')
    for x in B:
        for y in LAYOUTS:
            rows = out[x, y]; f = lambda *n: ' + '.join(f'{average(rows, q):.1f}' for q in n); print(f"  {x} {y}   cue {f('cue_visits', 'cue_calls', 'cue_reports', 'cue_decisions')}   turning always {f('delayed_visits', 'delayed_calls')}   Call {f('call_visits', 'call_calls')}   plan 0   entries {f('report_cells', 'report_hits')}")
    print('\n  The same number of turns dealt out at random over both layouts of a pair'); print('       turns on   cue minus plan   random, expected   difference   random, expected (scattered, clustered)   one shuffle (scattered, clustered)'); beats = 0
    for j, (x, s) in enumerate(B.items(), 1):
        both = out[x, 'scattered'] + out[x, 'clustered']; n = len(both) // 2; U = s['targets']; r = Fraction(sum(q['cue'] for q in both), 2 * n); cue = stats([q['cue_found'] - q['plan_found'] for q in both], U)[0]; more = [q['delayed_found'] - q['plan_found'] for q in both]
        chance = r * stats(more, U)[0]; beats += cue - chance >= Fraction(1, 2); deal = [q['cue'] for q in both]; Random(SHUFFLE + j).shuffle(deal); one = [Fraction(100 * sum(a * b for a, b in zip(deal[i:i + n], more[i:i + n])), n * U) for i in (0, n)]
        print(f"  {x}   {float(100 * r):6.2f}%      {float(cue):+7.3f}          {float(chance):+7.3f}         {float(cue - chance):+7.3f}      {float(r * late[x, 'scattered'][0]):+7.3f}, {float(r * late[x, 'clustered'][0]):+7.3f}                          {float(one[0]):+7.3f}, {float(one[1]):+7.3f}")
    names = list(B); v['B-C'] = beats >= 3; v['B-D'] = sum(rate[x, 'clustered'] - rate[x, 'scattered'] >= Fraction(1, 5) for x in names[:3]) >= 2 and all(rate[x, 'scattered'] <= Fraction(1, 10) for x in names)
    harm = [y for y in LAYOUTS if gain[names[3], y][0] < -1]; v['FOLLOW-UP'] = all(v[f'B-S{j}'] for j in range(1, 5)) and sum(v[f'B-P{j}'] for j in range(1, 4)) >= 2 and v['B-C'] and v['B-D'] and not harm
    print()
    for q, text in (('B-P1', 'cue at least 1 point over the plan on clumps, clear of zero'), ('B-P2', 'the same'), ('B-P3', 'the same'), ('B-S1', 'cue loses no more than 1 point on scattered maps'), ('B-S2', 'the same'), ('B-S3', 'the same'), ('B-S4', 'the same, in the crowd'),
                    ('B-P4', 'no more than 1 point to gain on clumps in the crowd'), ('B-C', f'at least half a point over random turns in three of four pairs: {beats}'), ('B-D', 'turns on at least 20% more clumped than scattered maps in two of B1 to B3, and on at most 10% of any scattered ones')): print(f'  {q:5s} {word(v[q]):8s} {text}')
    print(f"  more than 1 point lost in the crowd: {', '.join(harm) or 'no'}\n  Registered decision: {'a follow-up is worth registering' if v['FOLLOW-UP'] else 'no follow-up, the switch stays as it is'}"); return v

BROKEN = (Bad, OSError, EOFError, zlib.error, KeyError, ValueError, TypeError)
def fail(x): print(f'GATE: FAIL {type(x).__name__ + ": " if not isinstance(x, Bad) else ""}{x}'); return 1

def main(folder, tables=None, maps=MAPS, first=FIRST, pins=PINNED):
    try:
        if tables is None:
            text = (Path(__file__).resolve().parents[2] / 'docs/SWARM-ADAPT-001_PREREG.md').read_bytes(); must(hashlib.sha256(text).hexdigest() == PREREG, 'the registration was changed'); tables = registered(text.decode())
        A, B = tables; out = gate(load(folder), A, B, maps, first); bound(folder, pins)
    except BROKEN as x: return fail(x)
    print(f'GATE: PASS. {len(A)} fields and {len(B)} pairs with two layouts, {maps} maps each. Every map is there once and was drawn again here from its number, every first part was walked again')
    v = judge(out, A, B); print(f"\nVERDICTS  held: {' '.join(k for k, x in v.items() if x and k != 'FOLLOW-UP') or 'none'}   refuted: {' '.join(k for k, x in v.items() if not x and k != 'FOLLOW-UP') or 'none'}"); return 0

if __name__ == '__main__': sys.exit(main(sys.argv[1]))
