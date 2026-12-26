"""SWARM-PLAN-002: could the verdict code be broken without anybody noticing (C-BUILD)? Each mutant is run.py with one place changed.
It is killed if one of thirteen tests fails: the self-test, or main() on the stored walks, whole or damaged. Standard library only, about two minutes.

  python experiments/swarm_plan_002/mutants.py      exit 0 only if run.py itself passes and every mutant is killed; kept in results/swarm_plan_002/mutants.txt

Changed on 2026-12-26 after ChatGPT's review of #308, which found a mutant that survived: 1 slip on the larger field left out, 0 slips counted twice.
"""
import contextlib, csv, io, sys, types
from math import sqrt
from pathlib import Path

FILE = Path(__file__).resolve().parent / 'run.py'
TEXT = FILE.read_text(encoding='utf-8')
MUTANTS = {
    'counts are not checked': ("if len(x) != COUNTS[q]]", "if False]"),
    'names left out are not noticed': ("Counter(NAMES[q]) - Counter(made)", "Counter()"),
    'names made twice are not noticed': ("Counter(made) - Counter(NAMES[q])", "Counter()"),
    'the names of the walks are not checked': ("('walks', [r[:4] for r in rows]), ", ""),
    'the maps of G1 are not checked': ("('G1', [name for name, _ in g1]), ", ""),
    "ChatGPT's: larger field, 1 slip left out, 0 slips twice": ("for (name, kind, c), part in places.items():", "for (name, kind, c), part in [(q, places[q]) for f, k, c in PLACES for q in [(f, k, 0 if (f, c) == ('large', 1) else c)]]:"),
    'the same, but the names stay right': ("for (name, kind, c), part in places.items():", "for (name, kind, c), part in [(q, places[(*q[:2], 0)] if (q[0], q[2]) == ('large', 1) else p) for q, p in places.items()]:"),
    'G3a: Loner is never looked at, Avoid twice': ("points, error = one.off([v[rule][:2]", "rule = 'Avoid' if rule == 'Loner' else rule; points, error = one.off([v[rule][:2]"),
    'G1: one good map is enough': ("not all(same for _, same in g1)) +", "not any(same for _, same in g1)) +"),
    'G2: a missing answer passes': ("g2 is not True", "g2 is False"),
    'G3a: limit 5 instead of 4': ("if not x <= LIMIT]", "if not x <= LIMIT + 1]"),
    'G3a: not a number passes': ("if not x <= LIMIT]", "if x > LIMIT]"),
    'G3a: only too many finds count, too few pass': ("a.append((abs(points) / error,", "a.append((points / error,"),
    'G3b: the limit itself passes': ("if not x > LIMIT]", "if not x >= LIMIT]"),
    'G3b: not a number passes': ("if not x > LIMIT]", "if x <= LIMIT]"),
    'G3b: far below the share passes': ("if not x > LIMIT]", "if not abs(x) > LIMIT]"),
    'G3b: scattered maps are taken in': ("elif rule in USE and kind == 'patches':", "elif rule in USE:"),
    'G3: the larger field is left out': ("in places.items():\n        f =", "in [q for q in places.items() if q[0][0] == 'small']:\n        f ="),
    'a failed check is only reported, judging goes on': ("    if why:\n", "    if False:\n"),
    'P10: bar 1 instead of 2 on patches': ("lead('patches', 'Team', 'Plan', 2)", "lead('patches', 'Team', 'Plan', 1)"),
    'P10: judged at 5 slips instead of 1': ("T['large', kind, 1, x] - T['large', kind, 1, y]", "T['large', kind, 5, x] - T['large', kind, 5, y]"),
    'P10: one marks rule behind is enough': ("and all(lead('scattered'", "and any(lead('scattered'"),
    'P10: either half is enough': ("'Plan', 2) and all(", "'Plan', 2) or all("),
    'totals: the last map is left out': ("for f, k, _, c, v in rows:\n        for r in one.RULES:", "for f, k, _, c, v in rows[:-1]:\n        for r in one.RULES:"),
    'totals: cells visited instead of targets found': ("+ v[r][0]\n    return T", "+ v[r][1]\n    return T"),
    'the walks are not compared with the record': ("got == RECORDED and", "got[0] == RECORDED[0] and"),
    'what was done with them is not compared either': (" and stood_on == GROUND", ""),
    'exit 0 whatever came out': ("return 0 if same else 1", "return 0"),
    'the printed status is always good': ("'as recorded' if same else 'NOT the recorded outcome'", "'as recorded'"),
}
# Changes nothing: a lead is a whole number of targets, and the bars are 921.6 and 1,843.2 targets (2% and 4% of 46,080), so no lead ever equals a bar.
SAME = {'P10: a bar is met only if beaten': (">= bar * 46080", "> bar * 46080")}


def load(text):
    m = types.ModuleType('mutant'); m.__file__ = str(FILE); exec(compile(text, str(FILE), 'exec'), m.__dict__); return m


def stored(m):
    number = lambda c: c if c == m.one.LOST else int(c)
    return [(r['field'], r['kind'], int(r['map']), number(r['condition']), {q: (int(r[q + ' found']), int(r[q + ' visited'])) for q in m.one.RULES}) for r in csv.DictReader(open(m.OUT / 'raw.csv'))]


def separately():
    """All 135 comparisons and 162 totals again, straight from raw.csv and in whole numbers up to the last root. No code of run.py is used.
    On both fields a target is worth 20 cells, so 20 x found - visited is the difference in points times a constant, and the constant drops out."""
    head, *lines = (FILE.parents[2] / 'results' / 'swarm_plan_002' / 'raw.csv').read_text().split('\n'); head = head.split(','); sums = {}; total = {}
    for line in filter(None, lines):
        field, kind, _, c, *numbers = line.split(',')
        for i in range(0, len(numbers), 2):
            rule = head[4 + i].removesuffix(' found'); y = 20 * int(numbers[i]) - int(numbers[i + 1]); n, s, q = sums.get((field, kind, c, rule), (0, 0, 0)); sums[field, kind, c, rule] = n + 1, s + y, q + y * y
            total[field, kind, c, rule] = total.get((field, kind, c, rule), 0) + int(numbers[i])
    size = {name: (1 if s > 0 else -1) * sqrt((n - 1) * s * s / (n * q - s * s)) for name, (n, s, q) in sums.items()}
    uses = ('Follow', 'Combine', 'Team')
    return {k: abs(x) for k, x in size.items() if k[3] not in uses}, {k: x for k, x in size.items() if k[3] in uses and k[1] == 'patches'}, total


def main_on(m, rows, g1=None):
    m.study = lambda sabotage=None: (rows, g1 or [(name, True) for name in m.NAMES['G1']], {}); m.one.gate2, sys.argv = (lambda: True), ['run.py']; out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = m.main()
    return code, out.getvalue()


def failed(text, by_hand=separately()):
    """The tests that this version of run.py does not pass."""
    bad = []
    def test(name, ask):
        try:
            good = ask()
        except Exception as error:
            good, name = False, f'{name} ({type(error).__name__})'
        bad.extend([] if good else [name])
    def quiet_selftest():
        with contextlib.redirect_stdout(io.StringIO()):
            return load(text).selftest()
    def same_numbers():
        made = [{(f, k, str(c), r): x for x, (f, k, c, r) in part} for part in m.yardstick(rows)] + [{(f, k, str(c), r): x for (f, k, c, r), x in m.totals(rows).items()}]
        return [len(x) for x in made] == [108, 27, 162] and all(x.keys() == y.keys() and all(abs(x[k] - y[k]) < 1e-9 * max(1, abs(y[k])) for k in y) for x, y in zip(made, by_hand))
    m = load(text); rows = stored(m); good = [(name, True) for name in m.NAMES['G1']]
    large = {r[:4]: r[4] for r in rows}
    one_more = [(*r[:4], {**r[4], 'Plan': (r[4]['Plan'][0] + 1, r[4]['Plan'][1])}) if q == len(rows) - 1 else r for q, r in enumerate(rows)]
    noseless = [(*r[:4], {**r[4], **{a: r[4][b] for a, b in m.NOSELESS.items()}}) for r in rows]
    condition_twice = [(f, k, n, 0, large[f, k, n, 0]) if (f, c) == ('large', 1) else (f, k, n, c, v) for f, k, n, c, v in rows]
    map_twice = [(f, k, n - 1, c, large[f, k, n - 1, c]) if n == m.BASE + 855 else (f, k, n, c, v) for f, k, n, c, v in rows]
    swapped = list(rows); swapped[0], swapped[6] = (*rows[0][:4], rows[6][4]), (*rows[6][:4], rows[0][4]); assert rows[0][3] == rows[6][3] == 0 and rows[0][4] != rows[6][4]
    not_recorded = lambda got: got[0] == 1 and got[1].endswith('\nNOT the recorded outcome\n')
    def with_other(name, wrong):                                             # run.py with one of its functions giving a wrong answer under the right names
        q = load(text); right = getattr(q, name); setattr(q, name, lambda rows: wrong(right(rows))); return main_on(q, rows)
    def other_walks(ab):
        at = {name: x for x, name in ab[1]}; return ab[0], [(at[('large', 'patches', 0, name[3])] if name[:3] == ('large', 'patches', 1) else x, name) for x, name in ab[1]]
    unverified = lambda got: got[0] == 1 and 'VERDICT UNVERIFIED' in got[1] and 'HELD' not in got[1]
    test('self-test', quiet_selftest)
    test('stored walks: as recorded, exit 0', lambda: (lambda c, o: c == 0 and 'VERDICT 10 of 10 as registered' in o and o.endswith('\nas recorded\n'))(*main_on(m, rows)))
    test('135 comparisons and 162 totals as calculated separately', same_numbers)
    test('one target more: not as recorded, exit 1', lambda: not_recorded(main_on(m, one_more)))
    test('two maps swapped: not as recorded, exit 1', lambda: not_recorded(main_on(m, swapped)))
    test('comparisons made on other walks: not as recorded, exit 1', lambda: not_recorded(with_other('yardstick', other_walks)))
    test('a total one target off: not as recorded, exit 1', lambda: not_recorded(with_other('totals', lambda T: {**T, ('large', 'scattered', 1, 'Plan'): T['large', 'scattered', 1, 'Plan'] + 1})))
    test('no noses: unverified', lambda: unverified(main_on(m, noseless)))
    test('one walk differs from pilot.run: unverified', lambda: unverified(main_on(m, rows, [(good[0][0], False)] + good[1:])))
    test('G1 with one map twice: unverified', lambda: unverified(main_on(m, rows, good[:-1] + good[:1])))
    test('1 slip left out, 0 slips twice: unverified', lambda: unverified(main_on(m, condition_twice)))
    test('one map left out, another twice: unverified', lambda: unverified(main_on(m, map_twice)))
    test('no walks at all: unverified', lambda: unverified(main_on(m, [])))
    return bad


if __name__ == '__main__':
    own = failed(TEXT); print('run.py itself:', 'passes all thirteen tests' if not own else f'FAILS {own}'); killed = 0
    for name, (old, new) in MUTANTS.items():
        assert TEXT.count(old) == 1, (name, TEXT.count(old))
        bad = failed(TEXT.replace(old, new)); killed += bool(bad)
        print(f'  {"killed  " if bad else "SURVIVED"} {name:56s} {"; ".join(bad)}')
    print(f'killed {killed} of {len(MUTANTS)}')
    never_equal = all(bar * 46080 % 100 for bar in (2, 4)); lives = all(not failed(TEXT.replace(*pair)) for pair in SAME.values() if TEXT.count(pair[0]) == 1)
    for name in SAME:
        print(f'  changes nothing: {name}. The bars are {2 * 460.8} and {4 * 460.8:.1f} targets, a lead is a whole number: {never_equal and lives}')
    raise SystemExit(0 if not own and killed == len(MUTANTS) and never_equal and lives else 1)
