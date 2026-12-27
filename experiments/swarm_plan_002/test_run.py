"""SWARM-PLAN-002: the tests of run.py that docs/SWARM-PLAN-002_ADDENDUM.md registers (R1 to R5), and those from before. Standard library only.
They take the program as text, so that mutants.py and tool_mutants.py can hand in broken copies. What is expected is written out here or read from
the stored files, never taken from run.py.

  python experiments/swarm_plan_002/test_run.py      tests run.py itself; exit 0 only if every test passes
"""
import contextlib, csv, io, re, sys, tempfile, types
from collections import Counter
from itertools import combinations
from math import sqrt
from pathlib import Path
from random import Random
from statistics import mean, stdev

FILE = Path(__file__).resolve().parent / 'run.py'
RESULTS = FILE.parents[2] / 'results' / 'swarm_plan_002'
TEXT = FILE.read_text(encoding='utf-8')
BASE = int('96ea620', 16) * 1000                                             # the registration's commit
RULES = ('Personal', 'Avoid', 'Follow', 'Combine', 'Loner', 'Spread', 'Team', 'Plan', 'Plan+position')
USES = ('Follow', 'Combine', 'Team')
NOSELESS = {'Follow': 'Personal', 'Combine': 'Avoid', 'Team': 'Spread'}
PILOT = {'Personal': 'personal', 'Avoid': 'avoid', 'Follow': 'follow'}
KINDS = ('scattered', 'patches')
FIELDS = (('small', 40, 8, 80, 4, 0, 512, (0, 1, 2, 5, 10, 'lost')), ('large', 60, 16, 180, 9, 600, 256, (0, 1, 5)))   # size, walkers, targets, patches, first map, maps, conditions
DIFFERENT = {(f[0], kind): f[6] for f in FIELDS for kind in KINDS}

RAW = (RESULTS / 'raw.csv').read_text(encoding='utf-8')
ROWS = [(r['field'], r['kind'], int(r['map']), r['condition'] if r['condition'] == 'lost' else int(r['condition']), {q: (int(r[q + ' found']), int(r[q + ' visited']), 0) for q in RULES}) for r in csv.DictReader(io.StringIO(RAW))]   # the third number, targets by tick 40, is not stored


def block(file, start):
    """The lines of a stored output between the command that starts with `start` and its 'exit' line."""
    lines = (RESULTS / file).read_text(encoding='utf-8').split('\n'); i = next(i for i, x in enumerate(lines) if x.startswith(start)) + 1
    return '\n'.join(lines[i:next(j for j in range(i, len(lines)) if lines[j].startswith('exit '))]) + '\n'


OUTPUT = block('rerun.txt', '$ python3 experiments/swarm_plan_002/run.py ')
NO_NOSES = block('sabotage_finds.txt', '$ ')


def separately():
    """All 135 comparisons and 162 totals again, straight from raw.csv and in whole numbers up to the last root.
    On both fields a target is worth 20 cells, so 20 x found - visited is the difference in points times a constant, and the constant drops out."""
    head, *lines = RAW.split('\n'); head, sums, total = head.split(','), {}, {}
    for line in filter(None, lines):
        field, kind, _, c, *numbers = line.split(',')
        for i in range(0, len(numbers), 2):
            name = field, kind, c, head[4 + i].removesuffix(' found'); y = 20 * int(numbers[i]) - int(numbers[i + 1]); n, s, q = sums.get(name, (0, 0, 0))
            sums[name] = n + 1, s + y, q + y * y; total[name] = total.get(name, 0) + int(numbers[i])
    size = {name: (1 if s > 0 else -1) * sqrt((n - 1) * s * s / (n * q - s * s)) for name, (n, s, q) in sums.items()}
    return {k: abs(x) for k, x in size.items() if k[3] not in USES}, {k: x for k, x in size.items() if k[3] in USES and k[1] == 'patches'}, total


NUMBERS = separately()


def by_the_registration(T):
    """The ten predictions once more, written from the tables of the two registrations. T[field, kind, condition, rule] = targets found, summed over the maps."""
    s, p, marks = 'scattered', 'patches', ('Avoid', 'Follow', 'Combine', 'Spread', 'Team')

    def ahead(field, kind, c, rule, others, points):
        """rule finds at least so many points more than each of the others; with 0 points: more, by any margin."""
        every = {'small': 40960, 'large': 46080}[field]; gaps = [T[field, kind, c, rule] - T[field, kind, c, other] for other in others]
        return all(100 * gap >= points * every for gap in gaps) if points else all(gap > 0 for gap in gaps)
    both = lambda rule: T['small', s, 0, rule] + T['small', p, 0, rule]
    return {'P1': ahead('small', s, 0, 'Plan', marks, 15) and ahead('small', p, 0, 'Plan', marks, 2),
            'P2': ahead('small', s, 5, 'Spread', ['Plan'], 2) and ahead('small', p, 5, 'Team', ['Plan'], 15),
            'P3': ahead('small', p, 1, 'Team', ['Plan'], 2) and ahead('small', s, 1, 'Plan', marks, 4),
            'P4': ahead('small', s, 5, 'Plan+position', marks, 8),
            'P5': 100 * (T['small', p, 5, 'Team'] - T['small', p, 0, 'Team']) >= 40960,
            'P6': 100 * (both('Loner') - both('Avoid')) >= 2 * 40960,
            'P7': ahead('small', s, 'lost', 'Plan', marks, 5),
            'P8': ahead('small', p, 0, 'Follow', ['Avoid'], 2),
            'P9': ahead('large', s, 0, 'Plan', marks, 0) and ahead('large', p, 0, 'Plan', marks, 0) and ahead('large', s, 5, 'Spread', ['Plan'], 0) and ahead('large', p, 5, 'Team', ['Plan'], 0),
            'P10': ahead('large', p, 1, 'Team', ['Plan'], 2) and ahead('large', s, 1, 'Plan', marks, 4)}


def tables():
    """The totals of the run, and the same with one of the 162 changed at a time: to nothing, to far too many, and to the last value before and the first
    value after each point where a prediction tips over."""
    T = {(f, k, c if c == 'lost' else int(c), rule): x for (f, k, c, rule), x in NUMBERS[2].items()}; out = [T]
    for key, now in T.items():
        for end in (0, 99999):
            values = {end}
            for q, held in by_the_registration({**T, key: end}).items():
                if not held:                                                 # every prediction holds in the run, so somewhere on the way it tips over
                    good, bad = now, end
                    while abs(good - bad) > 1:
                        middle = (good + bad) // 2; good, bad = (middle, bad) if by_the_registration({**T, key: middle})[q] else (good, middle)
                    values |= {good, bad}
            out += [{**T, key: x} for x in sorted(values)]
    return out


TABLES = tables()


def output_is_right():
    """Every number of the stored output once more, worked out separately from raw.csv: 162 cells of the tables, the two extremes of G3, 17 differences with their intervals."""
    size, walks, near = {'small': (80, 1600), 'large': (180, 3600)}, {}, lambda text, x: abs(float(text) - x) < 0.005 + 1e-9
    for f, k, _, c, v in ROWS:
        walks.setdefault((f, k, str(c)), []).append(v)
    field, good, seen = None, True, Counter()
    for line in OUTPUT.split('\n'):
        if line.startswith('Targets found in %'):
            field = 'small' if '40 x 40, 8 walkers, 512 maps' in line else 'large'
        elif (head := re.match(r'  (scattered|patches) +(Personal .*)', line)):
            kind, rules = head[1], head[2].split()
        elif (head := re.match(r'   (slips (\d+)|half lost)  +\d', line)):
            part = walks[field, kind, head[2] or 'lost']
            for rule, (found, visited) in zip(rules, re.findall(r'([\d.]+)\(([\d.]+)\)', line), strict=True):
                good &= all(near(text, 100 * sum(v[rule][i] for v in part) / len(part) / size[field][i]) for i, text in enumerate((found, visited))); seen['cells'] += 1
        elif (head := re.match(r'(G3a|G3b) .* (at most|at least) ([\d.]+) .*: (\S+), (\w+) field, (\w+), (slips (\d+)|half lost)$', line)):
            values = NUMBERS[head[1] == 'G3b']; name = (max if head[1] == 'G3a' else min)(values, key=values.get)
            good &= near(head[3], values[name]) and name == (head[5], head[6], head[8] or 'lost', head[4]); seen['extremes'] += 1
        elif (head := re.match(r'  P\d+ +(.*?) +([+-][\d.]+)  \[([+-][\d.]+), ([+-][\d.]+)\]   bar ', line)):
            found = lambda f, k, c, rule: [100 * v[rule][0] / size[f][0] for v in walks[f, k, c]]; what = head[1]
            if (names := re.match(r'(\w+) (\w+) +(slips (\d+)|half lost) +(\S+) minus (\S+)$', what)):
                place = names[1], names[2], names[4] or 'lost'; x, y = found(*place, names[5]), found(*place, names[6])
                good &= names[5] not in ('Plan', 'Plan+position') or sum(y) == max(sum(found(*place, rule)) for rule in ('Avoid', 'Follow', 'Combine', 'Spread', 'Team'))
            elif what == 'small patches   Team at 5 slips minus Team at 0':
                x, y = found('small', 'patches', '5', 'Team'), found('small', 'patches', '0', 'Team')
            else:
                x, y = ([(a + b) / 2 for a, b in zip(found('small', 'scattered', '0', rule), found('small', 'patches', '0', rule))] for rule in ('Loner', 'Avoid')); good &= what == 'small, both kinds of map, slips 0, Loner minus Avoid'
            d = [a - b for a, b in zip(x, y, strict=True)]; half = 2.576 * stdev(d) / sqrt(len(d))
            good &= near(head[2], mean(d)) and near(head[3], mean(d) - half) and near(head[4], mean(d) + half); seen['differences'] += 1
    return good and seen == {'cells': 162, 'extremes': 2, 'differences': 17}


# ---------------------------------------------------------------------------------------------- damaged walks
AT = {r[:4]: r[4] for r in ROWS}
fresh = lambda word: word and ''.join(list(word))                            # the same word as another object, as it comes from the command line


def one_more(extra, field=0):
    """The last walk of Plan with so many targets more."""
    v = list(ROWS[-1][4]['Plan']); v[field] += extra; return ROWS[:-1] + [(*ROWS[-1][:4], {**ROWS[-1][4], 'Plan': tuple(v)})]


def swapped(i):
    """The walks of the first map and of the i-th one after it change places: no total and no comparison changes."""
    r = list(ROWS); r[0], r[6 * i] = (*ROWS[0][:4], ROWS[6 * i][4]), (*ROWS[6 * i][:4], ROWS[0][4]); return r


WITHOUT_NOSES = [(*r[:4], {**r[4], **{a: r[4][b] for a, b in NOSELESS.items()}}) for r in ROWS]
WITHOUT_SLIPS = [(f, k, m, c, AT[f, k, m, c if c == 'lost' else 0]) for f, k, m, c, _ in ROWS]
AVOID_FIRST = [(f, k, m, c, {**v, 'Avoid': v['Spread'], 'Spread': v['Avoid']} if (f, k, c) == ('small', 'scattered', 5) else v) for f, k, m, c, v in ROWS]   # Avoid and Spread change places at 5 slips only


def avoid_ahead_by(targets):
    """Avoid finds so many targets more than Spread on the small scattered maps without slips, and all that it needs for that lies in the very first walk."""
    short = sum(v['Spread'][0] - v['Avoid'][0] for f, k, _, c, v in ROWS if (f, k, c) == ('small', 'scattered', 0)); first = ROWS[0][4]['Avoid']
    return [(*ROWS[0][:4], {**ROWS[0][4], 'Avoid': (first[0] + short + targets, *first[1:])})] + ROWS[1:]


CONDITION_TWICE = [(f, k, m, 0, AT[f, k, m, 0]) if (f, c) == ('large', 1) else (f, k, m, c, v) for f, k, m, c, v in ROWS]
MAP_TWICE = [(f, k, m - 1, c, AT[f, k, m - 1, c]) if m == BASE + 855 else (f, k, m, c, v) for f, k, m, c, v in ROWS]


def load(text, name='broken_copy'):
    m = types.ModuleType(name); m.__file__ = str(FILE); keep, sys.argv, path = sys.argv, ['run.py', '--help'], sys.path[:]      # a copy that starts by itself only prints its help
    try:
        exec(compile(text, str(FILE), 'exec'), m.__dict__); return m
    finally:
        sys.argv, sys.path[:] = keep, path


def pilot_says(rows):
    at = {r[:4]: r[4] for r in rows}
    return [((kind, m), {rule: at['small', kind, m, 0][rule] for rule in PILOT}) for kind in KINDS for m in range(BASE, BASE + 512)]


def tests(text):
    """(name, question) for every test of this version of run.py. Cheap ones first."""
    m = load(text); right = {name: getattr(m, name) for name in ('study', 'yardstick', 'totals', 'judge')}; asked = []
    folder, there = m.OUT, tempfile.TemporaryDirectory(); m.OUT = Path(there.name) / 'new'       # no broken copy may touch the stored files

    def main(rows, *argv, said=None, exact=lambda: True, **instead):
        """Exit code and output of main() on these walks. instead: another study, or what to make of the right answer of yardstick, totals or judge."""
        said = pilot_says(rows) if said is None else said; asked.clear()
        m.study = instead.get('study') or (lambda sabotage=None: (asked.append(sabotage), (rows, said, DIFFERENT))[1]); m.one.gate2 = exact
        for name in ('yardstick', 'totals', 'judge'):
            setattr(m, name, (lambda x, name=name: instead[name](right[name](x))) if name in instead else right[name])
        out, keep, sys.argv = io.StringIO(), sys.argv, ['run.py', *map(fresh, argv)]
        try:
            with contextlib.redirect_stdout(out):
                return m.main(), out.getvalue()
        finally:
            sys.argv = keep
            for name in right:
                setattr(m, name, right[name])

    def unverified(got, *reasons):
        """Nothing is judged, and for these reasons. A crash for another reason ends as UNVERIFIED too, so the verdict alone would prove little."""
        return got[0] == 1 and got[1].endswith('\nVERDICT UNVERIFIED\n') and 'HELD' not in got[1] and 'REFUTED' not in got[1] and all(f'\n  {x}' in got[1] for x in reasons)

    not_recorded = lambda got: got[0] == 1 and got[1].endswith('\nNOT the recorded outcome\n')

    def quiet(ask):
        with contextlib.redirect_stdout(io.StringIO()):
            return ask()

    def quiet_text(ask):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            ask()
        return out.getvalue()

    def own_selftest(first_study):
        m.one.selftest = lambda: first_study; out = io.StringIO()
        with contextlib.redirect_stdout(out):
            return m.selftest(), out.getvalue()

    def selftest_code(answer):
        q = load(text); q.selftest, q.registered_run, keep, sys.argv = lambda: answer, None, sys.argv, ['run.py', '--selftest']
        try:
            return q.main()
        finally:
            sys.argv = keep

    def study(sabotage, there={}, same=()):
        """study() with everything that costs time replaced by functions that only note what they were asked for.
        there: by (kind, number), another map that pilot.world gives; same: numbers that give the map of the number before."""
        q = load(text); one = q.one; kinds = {'uniform': 'scattered', 'clustered': 'patches'}
        one.Field.world = lambda f, number, kind: {('map', f.n, f.targets, f.patches, number - (number in same), kind)}
        one.pilot = types.SimpleNamespace(world=lambda number, layout: there.get((kinds.get(layout), number), {('map', 40, 80, 4, number, kinds.get(layout))}), run=lambda targets, draws, mode, life=20, k=8: ('pilot', targets, draws, mode, life, k))
        one.lots = lambda f, number: ('lots', f.n, f.k, f.ticks, number); one.slip_lots = lambda f, number: ('slip lots', f.n, f.k, f.ticks, number); one.slips_at = lambda table, c: ('slips', table, c)
        one.walk = lambda f, targets, lot, rule, slip=None, stop=None: ('walk', f.n, f.k, f.ticks, targets, lot, rule, slip, None if stop is None else tuple(stop))
        return q.study(fresh(sabotage))

    def every_name_its_own(sabotage):
        rows, said = [], []
        for field, n, k, targets, patches, first, count, conditions in FIELDS:
            for kind in KINDS:
                for number in range(BASE + first, BASE + first + count):
                    here, lot, gone = {('map', n, targets, patches, number, kind)}, ('lots', n, k, 160, number), Random(30000 + number).sample(range(k), k // 2)
                    if field == 'small':
                        said.append(((kind, number), {rule: ('pilot', here, lot, mode, 20, 8) for rule, mode in PILOT.items()}))
                    for c in conditions:
                        slip = None if c == 'lost' or sabotage == 'slips' else ('slips', ('slip lots', n, k, 160, number), c); stop = tuple(80 if a in gone else 160 for a in range(k)) if c == 'lost' else None
                        rows.append((field, kind, number, c, {rule: ('walk', n, k, 160, here, lot, NOSELESS.get(rule, rule) if sabotage == 'finds' else rule, slip, stop) for rule in RULES}))
        return study(sabotage) == (rows, said, DIFFERENT)

    def same_numbers():
        made = [{(f, k, str(c), r): x for x, (f, k, c, r) in part} for part in right['yardstick'](ROWS)] + [{(f, k, str(c), r): x for (f, k, c, r), x in right['totals'](ROWS).items()}]
        return [len(x) for x in made] == [108, 27, 162] and all(x.keys() == y.keys() and all(abs(x[k] - y[k]) < 1e-9 * max(1, abs(y[k])) for k in y) for x, y in zip(made, NUMBERS))

    def other_walks(ab):
        at = {name: x for x, name in ab[1]}; return ab[0], [(at['large', 'patches', 0, name[3]] if name[:3] == ('large', 'patches', 1) else x, name) for x, name in ab[1]]

    def saves(*argv):
        main(ROWS, *argv); file = m.OUT / 'raw.csv'; was = file.read_bytes() if file.exists() else None; file.unlink(missing_ok=True); return was

    def exit_codes():
        """When run.py is started with --help, and when its main() returns 0 or 7."""
        start, codes = "\nif __name__ == '__main__':", []
        for version in (text, text.replace(start, '\nmain = lambda: 0' + start), text.replace(start, '\nmain = lambda: 7' + start)):
            try:
                quiet(lambda: load(version, '__main__')); codes.append('went on')
            except SystemExit as end:
                codes.append(end.code)
        return codes

    def refused(*argv):
        """The exit code with which argparse refuses these arguments."""
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                main(ROWS, *argv)
        except SystemExit as end:
            return end.code

    def fails(*_):
        raise ArithmeticError('on purpose')

    def one_value(part, x, which=(0,)):
        """The right comparisons, but the first one (or those numbered in which) of G3a (part 0) or of G3b (part 1) is x."""
        return lambda ab: tuple([(x if j in which else value, name) for j, (value, name) in enumerate(y)] if i == part else y for i, y in enumerate(ab))

    def fingerprints(name, versions):
        """Every version ends as not recorded, and the fingerprint printed under this name lies above the recorded one once and below it once."""
        got = [main(*rows, **instead) for rows, instead in versions]; right = {'DIGEST': m.RECORDED[1], 'GROUND': m.GROUND}[name]
        return all(map(not_recorded, got)) and {re.search(rf'^{name} (\w+)$', x[1], re.M)[1] > right for x in got} == {True, False}

    on_one_map = f"G1: a walk differs from pilot.run on 1 maps, such as ('patches', {BASE + 511})"; no_a, no_b = 'G3a: 0 counted, 108 registered', 'G3b: 0 counted, 27 registered'
    good = pilot_says(ROWS); answer = lambda x: good[:-1] + [(good[-1][0], x)]; follow = good[-1][1]['Follow']
    others = [{**good[-1][1], 'Follow': tuple(x - (j == i) for j, x in enumerate(follow))} for i in range(3)] + [{rule: x for rule, x in good[-1][1].items() if rule != 'Follow'}]; one_less = others[0]
    right_map = lambda number, kind: ('map', 40, 80, 4, number, kind)        # pilot.world gives: only a part of the right map, more than the right map, the next map
    another = {('scattered', BASE + 7): set(), ('patches', BASE + 3): {right_map(BASE + 3, 'patches'), 'one more'}, ('patches', BASE + 511): {right_map(BASE + 512, 'patches')}}
    no_table = lambda got: 'Targets found in %' not in got[1]; plan = 'large', 'scattered', 1, 'Plan'
    return [
        ('stored walks: the whole output as stored, exit 0', lambda: main(ROWS) == (0, OUTPUT) and asked == [None]),
        ('135 comparisons and 162 totals as calculated separately', same_numbers),
        (f'the ten predictions as written a second time from the registrations, on {len(TABLES)} tables', lambda: all(m.judge(dict(T)) == by_the_registration(T) for T in TABLES)),
        ('R1, R5: every name gets its own map, lots, slips, stops and rule', lambda: every_name_its_own(None)),
        ('self-test: 42 checks', lambda: own_selftest(True) == (True, 'selftest: 42 of 42 further checks as expected\n')),
        ('self-test: fails if that of the first study does, or gives no plain yes', lambda: [own_selftest(x)[0] for x in (False, (False,))] == [False, False]),
        ('--selftest: exit 0 or 1', lambda: [selftest_code(x) for x in (True, False)] == [0, 1]),
        ('exit code when it is started: what main() returns', lambda: exit_codes() == [0, 0, 7]),
        ('R1, R5: the same with slips ignored', lambda: every_name_its_own('slips')),
        ('R1, R5: the same without noses', lambda: every_name_its_own('finds')),
        ('R1: no answer of pilot.run from another map', lambda: [name for name, x in study(None, another)[1] if x is None] == list(another)),
        ('two numbers with the same map count as one map', lambda: study(None, same=(BASE + 5, BASE + 700))[2] == {(f, kind): n - 1 for (f, kind), n in DIFFERENT.items()}),
        ('no noses: unverified, the whole output as stored', lambda: main(WITHOUT_NOSES, '--sabotage', 'finds') == (1, NO_NOSES) and asked == ['finds']),
        ('no noses, compared with what pilot.run says: G1 notices it too', lambda: unverified(main(WITHOUT_NOSES, '--sabotage', 'finds', said=good), 'G1: a walk differs from pilot.run on ', 'G3b: Follow, ')),
        ('no slips: five predictions fall', lambda: (lambda got: not_recorded(got) and [q for q in got[1].split('\n') if q.endswith(' REFUTED')] == [f'P{q} REFUTED' for q in (2, 3, 5, 9, 10)] and 'SABOTAGED: every slip is ignored.' in got[1])(main(WITHOUT_SLIPS, '--sabotage', 'slips')) and asked == ['slips']),
        ('--sabotage with a word that it does not know: refused, exit 2', lambda: refused('--sabotage', 'noses') == 2),
        ('one target or one cell more: not as recorded', lambda: all(not_recorded(main(one_more(1, i))) for i in (0, 1))),
        ('two maps swapped: not as recorded, whether the digest gets smaller or larger', lambda: fingerprints('DIGEST', [((swapped(i),), {}) for i in (1, 14)])),
        ('comparisons made on other walks: not as recorded', lambda: not_recorded(main(ROWS, yardstick=other_walks))),
        ('a total one or two targets off: not as recorded, whether the fingerprint gets smaller or larger', lambda: fingerprints('GROUND', [((ROWS,), dict(totals=lambda T, i=i: {**T, plan: T[plan] + i})) for i in (1, 2)])),
        ('pilot.run gives one target, one cell or one early target less, or a rule is missing: unverified', lambda: all(unverified(got, on_one_map) and '\nG1  1024 maps, small field: FAILED\n' in got[1] for x in others for got in [main(ROWS, said=answer(x))])),
        ('the same, and G3a is one short: the table says that G1 failed', lambda: (lambda got: unverified(got, 'G3a: 107 counted', on_one_map) and '\nG1  1024 maps, small field: FAILED\n' in got[1])(main(ROWS, said=answer(one_less), yardstick=lambda ab: (ab[0][1:], ab[1])))),
        ('the same on two maps: the first one is named', lambda: unverified(main(ROWS, said=[(good[0][0], None)] + answer(one_less)[1:]), f"G1: a walk differs from pilot.run on 2 maps, such as ('scattered', {BASE})")),
        ('a walk is missing and pilot.run has no answer either: G1 does not agree', lambda: unverified(main(ROWS[1:], said=[(good[0][0], dict.fromkeys(PILOT))] + good[1:]), 'walks: 1 registered but left out', f"G1: a walk differs from pilot.run on 1 maps, such as ('scattered', {BASE})")),
        ('R2: an answer of G1 that is no set of numbers: unverified', lambda: all(unverified(main(ROWS, said=answer(x)), on_one_map) for x in (False, True, (False,), float('nan'), None, {}))),
        ('G1 with one map twice: unverified', lambda: unverified(main(ROWS, said=good[:-1] + good[:1]), f"G1: 1 registered but left out, such as ('patches', {BASE + 511})", f"G1: 1 made twice or not registered, such as ('scattered', {BASE})")),
        ('one map or one comparison too few or too many: unverified', lambda: all(unverified(got, reason) for got, reason in (
            (main(ROWS, said=good[1:]), 'G1: 1023 counted'), (main(ROWS, said=good + good[:1]), 'G1: 1025 counted'),
            (main(ROWS, yardstick=lambda ab: (ab[0][1:], ab[1])), 'G3a: 107 counted'), (main(ROWS, yardstick=lambda ab: (ab[0] + ab[0][:1], ab[1])), 'G3a: 109 counted'),
            (main(ROWS, yardstick=lambda ab: (ab[0], ab[1][1:])), 'G3b: 26 counted'), (main(ROWS, yardstick=lambda ab: (ab[0], ab[1] + ab[1][:1])), 'G3b: 28 counted')))),
        ('G2 not exact, or no plain yes: unverified', lambda: all(unverified(main(ROWS, exact=lambda: x), 'G2: not exact') for x in (False, None, 1, (True,)))),
        ('G3 at its limits: 0 and 4 pass G3a, 4.0001 passes G3b', lambda: all(not_recorded(got) and '\nVERDICT 10 of 10 as registered\n' in got[1] for got in (main(ROWS, yardstick=one_value(0, 0.0)), main(ROWS, yardstick=one_value(0, 4.0)), main(ROWS, yardstick=one_value(1, 4.0001))))),
        ('G3 just beyond its limits: unverified', lambda: unverified(main(ROWS, yardstick=one_value(0, 4.0001)), 'G3a: Personal, small field, scattered, slips 0 lies 4.00') and unverified(main(ROWS, yardstick=one_value(1, 4.0)), 'G3b: Follow, small field, patches, slips 0 lies only 4.00')),
        ('a value of G3a that is no distance: unverified', lambda: all(unverified(main(ROWS, yardstick=one_value(0, x)), reason) for x, reason in ((True, 'G3a: Personal, small field, scattered, slips 0 lies 1.00'), (float('nan'), 'G3a: Personal, small field, scattered, slips 0 lies nan'), (-1.0, 'G3a: Personal, small field, scattered, slips 0 lies -1.00'), (None, 'TypeError: '), ('1.0', 'ValueError: ')))),
        ('a value of G3b that is no distance: unverified', lambda: all(unverified(main(ROWS, yardstick=one_value(1, x)), reason) for x, reason in ((True, 'G3b: Follow, small field, patches, slips 0 lies only 1.00'), (float('nan'), 'G3b: Follow, small field, patches, slips 0 lies only nan'), (float('inf'), 'G3b: Follow, small field, patches, slips 0 lies only inf'), (None, 'TypeError: '), ('9.0', 'ValueError: ')))),
        ('a prediction without a plain yes or no: unverified', lambda: all(unverified(main(ROWS, judge=lambda outcome: {**outcome, q: x}), f'TypeError: {q} is neither held nor refuted: {x}\n') for q, x in [('P1', None), ('P1', 1)] + [(f'P{i}', (False,)) for i in range(1, 11)])),
        ('one, six or seven reasons: up to six are printed, the rest is counted', lambda: all(unverified(got) and got[1].count('standard errors from its share') == min(n, 6) and re.findall('and .* more', got[1]) == ['and 1 more'] * (n == 7) for n in (1, 6, 7) for got in [main(ROWS, yardstick=one_value(0, 9.0, range(n)))])),
        ('if every single comparison of G3 and every map of G1 is off, every single one is named or counted', lambda: (lambda why: [sum(x.startswith(f'{q}: ') and x.endswith(end) for x in set(why)) for q, end in (('G3a', ' standard errors from its share'), ('G3b', ' standard errors above its share'))] == [108, 27]
            and len(why) == 136 and why[0] == f"G1: a walk differs from pilot.run on 1024 maps, such as ('scattered', {BASE})")(m.failures(ROWS, [(name, None) for name, _ in good], True, *([(-9.0, name) for _, name in part] for part in right['yardstick'](ROWS))))),
        ('the words for half of the walkers lost', lambda: unverified(main(ROWS, yardstick=one_value(0, 9.0, [30])), 'G3a: Personal, small field, scattered, half lost lies 9.00')),
        ('one walk left out, or one twice: unverified, and no tables', lambda: all(unverified(got, reason) and no_table(got) for got, reason in ((main(ROWS[:-1], said=good), 'walks: 1 registered but left out'), (main(ROWS + ROWS[-1:], said=good), 'walks: 1 made twice')))),
        ('1 slip left out, 0 slips twice: unverified', lambda: unverified(main(CONDITION_TWICE), 'walks: 512 registered but left out', 'walks: 512 made twice', 'G3a: 12 registered but left out', 'G3b: 3 registered but left out')),
        ('one map left out, another twice: unverified', lambda: unverified(main(MAP_TWICE), 'walks: 6 registered but left out', 'walks: 6 made twice')),
        ('no walks at all: unverified', lambda: unverified(main([], said=[]), 'walks: 7680 registered but left out', 'G1: 1024 registered but left out')),
        ('R3: G3a or G3b empty: unverified', lambda: all(unverified(main(ROWS, yardstick=cut), *reasons) for cut, *reasons in ((lambda ab: ([], ab[1]), no_a), (lambda ab: (ab[0], []), no_b), (lambda ab: ([], []), no_a, no_b)))),
        ('R4: G1, G2, G3 or the judging raises an error: unverified', lambda: all(unverified(got, 'ArithmeticError: on purpose') for got in (main(ROWS, exact=fails), main(ROWS, study=fails), main(ROWS, yardstick=fails), main(ROWS, totals=fails), main(ROWS, judge=fails))) and unverified(main(None, said=[]), 'TypeError: ')),
        ('--save writes the walks to their place, and only then', lambda: folder == RESULTS and saves('--save') == saves('--save') == RAW.encode() and saves() is None and saves('--save', '--sabotage', 'finds') is None),
        ('the best marks rule is picked for every condition by itself', lambda: re.findall(r'small scattered slips \d +(\S+ minus \S+)', quiet_text(lambda: m.margins(AVOID_FIRST))) == ['Plan minus Spread', 'Spread minus Plan', 'Plan minus Spread', 'Plan+position minus Avoid']),
        ('the best marks rule: every walk counts, and counts once', lambda: [re.search(r'small scattered slips 0 +(\S+ minus \S+)', quiet_text(lambda: m.margins(avoid_ahead_by(x))))[1] for x in (1, -1)] == ['Plan minus Avoid', 'Plan minus Spread']),
        ('every number of the stored output as calculated separately', output_is_right),
    ]


def tests_of_g2():
    """G2 is SWARM-PLAN-001's own function and only says yes or no. Does it look at every map, and can it say no?"""
    maps = set(combinations(range(25), 3))

    def g2(more_for=None):
        """The answer of G2, and which maps each rule was sent to with which draws. more_for: this one walk finds one target more."""
        one, asked = load(TEXT).one, {}; walk = one.walk

        def spy(field, targets, lot, rule, slip=None, stop=None):
            here = asked.setdefault((rule, lot[0][0]), Counter()); name = tuple(sorted(targets)); here[name] += 1; found, visited, early = walk(field, targets, lot, rule, slip, stop)
            return found + ((rule, name, len(asked)) == more_for), visited, early
        one.walk = spy; return one.gate2(), asked
    return [('G2: every rule walks all 2,300 maps once, with four draws', lambda: (lambda yes, asked: yes is True and len(maps) == 2300 and len(asked) == 36 and Counter(rule for rule, _ in asked) == dict.fromkeys(RULES, 4) and all(here == dict.fromkeys(maps, 1) for here in asked.values()))(*g2())),
            ('G2: says no if the first walk or the very last one finds one target more', lambda: [g2(x)[0] for x in (('Personal', (0, 1, 2), 1), ('Plan+position', (22, 23, 24), 36))] == [False, False])]


def failed(text, first=False):
    """The tests that this version of run.py does not pass; with first=True only the first one."""
    try:
        questions = tests(text)
    except BaseException as error:                                           # SystemExit too: a copy that starts when it is only loaded
        return [f'cannot be loaded ({type(error).__name__})']
    bad = []
    for name, ask in questions:
        try:
            good = ask() is True
        except (Exception, SystemExit) as error:
            good, name = False, f'{name} ({type(error).__name__})'
        if not good:
            bad.append(name)
            if first:
                break
    return bad


if __name__ == '__main__':
    names, bad = [name for name, _ in tests(TEXT)], failed(TEXT)
    for name, ask in tests_of_g2():
        names.append(name); bad += [] if ask() is True else [name]
    for name in names:
        print('  passed ' if not any(b.startswith(name) for b in bad) else '  FAILED ', name)
    print(f'{len(names) - len(bad)} of {len(names)} tests passed'); raise SystemExit(1 if bad else 0)
