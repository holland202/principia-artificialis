"""SWARM-PLAN-002: run.py changed by a tool at every place it can reach (C-BUILD). Registered in docs/SWARM-PLAN-002_ADDENDUM.md, "How it is tested", 2 and 3.
Every operator of Cosmic Ray that needs no settings is applied at every place where it fits. Each changed copy goes through the tests of test_run.py until
one fails. A copy that passes them all needs a reason in REASONS why its change does not count.

  pip install cosmic-ray==8.9.0
  python experiments/swarm_plan_002/tool_mutants.py            about half an hour on two cores; the output is kept in results/swarm_plan_002/tool_mutants.txt
  python experiments/swarm_plan_002/tool_mutants.py --keep F   the same, and what was tried is kept in file F, so that a stopped run can go on
  python experiments/swarm_plan_002/tool_mutants.py --check    standard library only, at once: does the stored output belong to this run.py, these tests and these reasons?

Exit 0 only if run.py itself passes every test and every copy that survives has a reason.
"""
import hashlib, json, os, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
STORED = HERE.parents[1] / 'results' / 'swarm_plan_002' / 'tool_mutants.txt'
SECONDS, BYTES = 120, 2 ** 30                                                # of computing and of memory for one copy: some would go through 158 billion maps



def made(*pieces):
    """Covers a change if it put exactly one of these pieces into the line."""
    return lambda old, new, function, program: any(new.count(x) == old.count(x) + 1 for x in pieces)


def same_settings(old, new, function, program):
    """The change lies outside of all functions, and every value that is set there comes out the same."""
    from test_run import TEXT, load
    values = lambda m: {k: v if k != 'PANEL' else {q: (f.n, f.k, f.targets, f.patches, f.ticks, *rest) for q, (f, *rest) in v.items()} for k, v in vars(m).items() if k.isupper()}
    return function == '' and values(load(program)) == values(load(TEXT))


#          why a change does not count: which changes this covers, by (line before, line after, function that it stands in, changed program)
REASONS = {
    'Only in selftest(), which the registered run never calls. test_run.py asks the same questions again, without it':
        lambda old, new, function, program: function == 'selftest',
    'All names, limits and other settings come out the same, compared one by one': same_settings,
    'Both sides are one and the same object if they are equal, so "is" and "==" say the same':
        made('c is one.LOST', 'c is L ', "name is 'small'", 'type(x) == float', 'type(answer) != bool'),
    'There are only two fields and two kinds of map, and for both the comparison comes out the same': made("kind <= 'patches'", "name >= 'small'"),
    'The same map numbers: BASE and 600 have no binary digit in common': made('range(BASE | first,', 'range(BASE ^ first,'),
    'The bars of P10 are 921.6 and 1,843.2 targets. A lead is a whole number, so it takes 922 and 1,844 either way': made('bar * 46079', 'bar * 46081', '> bar * 46080'),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def about():
    return ''.join(f'{name} sha256 {sha((HERE / name).read_bytes())}\n' for name in ('run.py', 'test_run.py', 'tool_mutants.py'))


def changes_by(name):
    """(line, operator, changed program) for every place where this operator fits."""
    from cosmic_ray import plugins
    from cosmic_ray.mutating import mutate_code
    from test_run import TEXT
    try:
        operator = plugins.get_operator(name)()
    except TypeError:                                                        # it needs settings
        return None
    out, i = [], 0
    while (new := mutate_code(TEXT, operator, i)) is not None:
        i += 1
        if new != TEXT:
            out.append((next(n for n, (a, b) in enumerate(zip(TEXT.split('\n'), new.split('\n')), 1) if a != b), name.removeprefix('core/'), new))
    return out


def try_it(program):
    """The first test that this copy fails, or None. Every copy gets a process of its own, so that one that never ends or fills the memory only ends itself."""
    import resource
    from test_run import failed
    here, there = os.pipe(); child = os.fork()
    if child == 0:
        try:
            for what, most in ((resource.RLIMIT_CPU, SECONDS), (resource.RLIMIT_AS, BYTES)):
                resource.setrlimit(what, (most, most))
            for stream in (1, 2):
                os.dup2(os.open(os.devnull, os.O_WRONLY), stream)
            bad = failed(program, first=True); os.write(there, json.dumps(bad[0].split(' (')[0] if bad else None).encode())
        finally:
            os._exit(0)
    os.close(there)
    with os.fdopen(here, 'rb') as file:
        answer = file.read()
    os.waitpid(child, 0)
    return json.loads(answer) if answer else 'no test ends within the time and the memory'


def piece(old, new):
    """The part of a line that differs, with a little of what stands around it."""
    a = next((i for i, (x, y) in enumerate(zip(old, new)) if x != y), min(len(old), len(new))); z = 0
    while z < min(len(old), len(new)) - a and old[-1 - z] == new[-1 - z]:
        z += 1
    start = max(0, a - 28)
    return old[start:len(old) - z + 14].strip(), new[start:len(new) - z + 14].strip()


def main():
    if '--check' in sys.argv:
        same = STORED.read_text(encoding='utf-8').startswith(about()); print('the stored output belongs to these files' if same else 'STALE: run.py, its tests or the reasons have changed since the tool ran'); return 0 if same else 1
    from concurrent.futures import ProcessPoolExecutor
    from importlib.metadata import version
    from cosmic_ray import plugins
    from test_run import TEXT, failed, tests
    print(about(), end=''); own = failed(TEXT); print('run.py itself', f'passes all {len(tests(TEXT))} tests' if not own else f'FAILS {own}', flush=True)
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        fit = [x for x in pool.map(changes_by, sorted(plugins.operator_names())) if x is not None]
        every = [x for part in fit for x in part]; different = sorted({new: (line, name, new) for line, name, new in reversed(every)}.values())
        print(f'Cosmic Ray {version("cosmic-ray")}: {len(fit)} operators without settings, {len(every)} changes, {len(different)} different programs', flush=True)
        kept = Path(sys.argv[sys.argv.index('--keep') + 1]) if '--keep' in sys.argv else None; tests_now = sha((HERE / 'test_run.py').read_bytes())
        known = dict(json.loads(line) for line in kept.read_text().splitlines()) if kept and kept.exists() else {}
        key = lambda program: sha((tests_now + program).encode()); open_ones = [new for _, _, new in different if key(new) not in known]
        for n, (new, bad) in enumerate(zip(open_ones, pool.map(try_it, open_ones)), 1):
            known[key(new)] = bad
            if kept:
                with kept.open('a') as file:
                    print(json.dumps([key(new), bad]), file=file)
            if n % 100 == 0:
                print(n, 'of', len(open_ones), 'tried,', sum(known.get(key(x), '') is None for _, _, x in different), 'survived', file=sys.stderr, flush=True)
    by = [known[key(new)] for _, _, new in different]
    print(f'noticed {len(by) - by.count(None)}, by the first test that fails:')
    for name, n in Counter(x for x in by if x).most_common():
        print(f'  {n:5d}  {name}')
    print(f'survived {by.count(None)}'); lines, function, inside = TEXT.split('\n'), '', []
    for line in lines:                                                       # the function that each line belongs to
        function = line.split('(')[0].removeprefix('def ') if line.startswith('def ') else function if line.startswith(' ') or not line else ''; inside.append(function)
    groups = {}
    for (line, name, new), bad in zip(different, by):
        if bad is None:
            old, now = piece(lines[line - 1], new.split('\n')[line - 1])
            groups.setdefault(next((reason for reason, covers in REASONS.items() if covers(lines[line - 1], new.split('\n')[line - 1], inside[line - 1], new)), 'WITHOUT A REASON'), []).append(f'line {line}, {inside[line - 1] or "constants"}: {old}  ->  {now}')
    for reason, found in sorted(groups.items(), key=lambda x: -len(x[1])):
        print(f'\n{len(found)} x {reason}'); print(*[f'  {x}' for x in found], sep='\n')
    left = len(groups.get('WITHOUT A REASON', ())); print(f'\nWithout a reason: {left}')
    return 0 if not own and not left else 1


if __name__ == '__main__':
    sys.exit(main())
