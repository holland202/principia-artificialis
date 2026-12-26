"""SWARM-PLAN-002: could the verdict code be broken without anybody noticing (C-BUILD)? Each mutant is run.py with one place changed.
It is killed if one of six tests fails: the self-test, or main() on the stored walks, whole or damaged. Standard library only, about a minute.

  python experiments/swarm_plan_002/mutants.py      exit 0 only if run.py itself passes and every mutant is killed; kept in results/swarm_plan_002/mutants.txt
"""
import contextlib, csv, io, sys, types
from pathlib import Path

FILE = Path(__file__).resolve().parent / 'run.py'
TEXT = FILE.read_text(encoding='utf-8')
MUTANTS = {
    'counts are not checked': ("if len(x) != COUNTS[q]]", "if False]"),
    'G1: one good map is enough': ("not all(g1)", "not any(g1)"),
    'G2: a missing answer passes': ("g2 is not True", "g2 is False"),
    'G3a: limit 5 instead of 4': ("if not x <= LIMIT]", "if not x <= LIMIT + 1]"),
    'G3a: not a number passes': ("if not x <= LIMIT]", "if x > LIMIT]"),
    'G3a: only too many finds count, too few pass': ("a.append((abs(points) / error, where))", "a.append((points / error, where))"),
    'G3b: the limit itself passes': ("if not x > LIMIT]", "if not x >= LIMIT]"),
    'G3b: not a number passes': ("if not x > LIMIT]", "if x <= LIMIT]"),
    'G3b: far below the share passes': ("if not x > LIMIT]", "if not abs(x) > LIMIT]"),
    'G3b: scattered maps are taken in': ("elif rule in USE and kind == 'patches':", "elif rule in USE:"),
    'G3: the larger field is left out': ("in PANEL.items():\n        for kind in one.KINDS:\n            for c in conditions:", "in list(PANEL.items())[:1]:\n        for kind in one.KINDS:\n            for c in conditions:"),
    'a failed check is only reported, judging goes on': ("    if why:\n", "    if False:\n"),
    'P10: bar 1 instead of 2 on patches': ("lead('patches', 'Team', 'Plan', 2)", "lead('patches', 'Team', 'Plan', 1)"),
    'P10: one marks rule behind is enough': ("and all(lead('scattered'", "and any(lead('scattered'"),
    'P10: either half is enough': ("'Plan', 2) and all(", "'Plan', 2) or all("),
    'exit 0 whatever came out': ("return 0 if got == RECORDED else 1", "return 0"),
    'the digest is not compared': ("got == RECORDED else 'NOT", "got[0] == RECORDED[0] else 'NOT"),
}

# Changes nothing: a lead is a whole number of targets, and the bars are 921.6 and 1,843.2 targets (2% and 4% of 46,080), so no lead ever equals a bar.
SAME = {'P10: a bar is met only if beaten': (">= bar * 46080", "> bar * 46080")}


def load(text):
    m = types.ModuleType('mutant'); m.__file__ = str(FILE); exec(compile(text, str(FILE), 'exec'), m.__dict__); return m


def stored(m):
    number = lambda c: c if c == m.one.LOST else int(c)
    return [(r['field'], r['kind'], int(r['map']), number(r['condition']), {q: (int(r[q + ' found']), int(r[q + ' visited'])) for q in m.one.RULES}) for r in csv.DictReader(open(m.OUT / 'raw.csv'))]


def main_on(m, rows, g1=1024 * [True]):
    m.study, m.one.gate2, sys.argv = (lambda sabotage=None: (rows, g1, {})), (lambda: True), ['run.py']; out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = m.main()
    return code, out.getvalue()


def failed(text):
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
    m = load(text); rows = stored(m)
    one_more = [(f, k, n, c, {**v, 'Plan': (v['Plan'][0] + 1, v['Plan'][1])}) if q == len(rows) - 1 else (f, k, n, c, v) for q, (f, k, n, c, v) in enumerate(rows)]
    noseless = [(f, k, n, c, {**v, **{a: v[b] for a, b in m.NOSELESS.items()}}) for f, k, n, c, v in rows]
    unverified = lambda got: got[0] == 1 and 'VERDICT UNVERIFIED' in got[1] and 'HELD' not in got[1]
    test('self-test', quiet_selftest)
    test('stored walks: as recorded, exit 0', lambda: (lambda c, o: c == 0 and 'VERDICT 10 of 10 as registered' in o and o.endswith('\nas recorded\n'))(*main_on(m, rows)))
    test('stored walks: the numbers of the checks', lambda: [(len(x), f'{f(x)[0]:.2f}') for x, f in zip(m.yardstick(rows), (max, min))] == [(108, '1.95'), (27, '11.92')])
    test('one target more: not the recorded outcome, exit 1', lambda: (lambda c, o: c == 1 and o.endswith('\nNOT the recorded outcome\n'))(*main_on(m, one_more)))
    test('one walk differs from pilot.run: unverified', lambda: unverified(main_on(m, rows, [False] + 1023 * [True])))
    test('no noses: unverified', lambda: unverified(main_on(m, noseless)))
    return bad


if __name__ == '__main__':
    own = failed(TEXT); print('run.py itself:', 'passes all six tests' if not own else f'FAILS {own}'); killed = 0
    for name, (old, new) in MUTANTS.items():
        assert TEXT.count(old) == 1, (name, TEXT.count(old))
        bad = failed(TEXT.replace(old, new)); killed += bool(bad)
        print(f'  {"killed  " if bad else "SURVIVED"} {name:50s} {"; ".join(bad)}')
    print(f'killed {killed} of {len(MUTANTS)}')
    never_equal = all(bar * 46080 % 100 for bar in (2, 4)); lives = all(not failed(TEXT.replace(*pair)) for pair in SAME.values() if TEXT.count(pair[0]) == 1)
    for name in SAME:
        print(f'  changes nothing: {name}. The bars are {2 * 460.8} and {4 * 460.8:.1f} targets, a lead is a whole number: {never_equal and lives}')
    raise SystemExit(0 if not own and killed == len(MUTANTS) and never_equal and lives else 1)
