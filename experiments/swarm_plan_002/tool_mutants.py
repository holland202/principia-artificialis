"""SWARM-PLAN-002: run.py changed at every place that a tool can reach (C-BUILD). Registered in docs/SWARM-PLAN-002_ADDENDUM.md, "How it is tested", 2 and 3.
Every operator of Cosmic Ray that needs no settings is applied at every place where it fits. own_changes() adds what Cosmic Ray does not do, for example leaving
out a line or taking another name; that goes beyond the registration. Each changed copy goes through the tests of test_run.py until one fails. A copy that
passes them all needs a reason in REASONS why its change does not count.

  pip install cosmic-ray==8.9.0
  python experiments/swarm_plan_002/tool_mutants.py            about half an hour on two cores; the output is kept in results/swarm_plan_002/tool_mutants.txt
  python experiments/swarm_plan_002/tool_mutants.py --keep F   the same, and what was tried is kept in file F, so that a stopped run can go on
  python experiments/swarm_plan_002/tool_mutants.py --check    standard library only, at once: does the stored output belong to this run.py, these tests and these reasons?

Exit 0 only if run.py itself passes every test, every copy that survives has a reason, and the facts behind the reasons hold.
"""
import ast, hashlib, json, os, sys
from collections import Counter
from pathlib import Path
from random import Random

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
    'A rule that does not ignore finds uses them, so the branch above has already sorted this out': made("elif ((kind == 'patches')):"),
    'ground() sorts everything first': made('ground(above, away, T)'),
    'The largest value of G3a and the smallest of G3b occur only once, so the name behind the value never decides': made('max(away)', 'min(above)'),
    'The last walk is one of the larger field with 5 slips, which is not looked at here. A first walk that comes twice falls into the same place, or zip() cuts it off':
        made('walks = {r[:4]: r[4] for r in list(rows)[:-1]}', 'walks = {r[:4]: r[4] for r in (lambda x: x[:-1] + x[:1])(list(rows))}', 'x, v in list(rows)[:-1] if (n, q, x)', 'e, v in list(rows)[:-1] if (n, i, e)',
             'e, v in (lambda x: x[:-1] + x[:1])(list(rows)) if (n, i, e)'),
    'Any word that is no set of numbers will do for a missing walk': made(".get(rule, rule) for rule in PILOT"),
    'A bar of 0 and no bar are both printed as "above 0"': made("'Plan', None, None)"),
    'Only the words of --help': made("'--save', action='store_true')"),
    'Every system but Windows ends its lines this way anyway': made("'raw.csv').write_text(raw)"),
}


def facts():
    """What these reasons take for granted, checked on the stored walks and the settings of run.py."""
    from test_run import RULES, ROWS, TEXT, load
    m = load(TEXT); a, b = ([x for x, _ in part] for part in m.yardstick(ROWS)); field, _, _, c, _ = ROWS[-1]
    return {'the extremes of G3 occur once': (a.count(max(a)), b.count(min(b))) == (1, 1),
            'the last walk is on the larger field, with 5 slips': (field, c) == ('large', 5),
            'zip() gets 512 walks without slips from every other list': all(sum(r[:2] == ('small', kind) and r[3] == 0 for r in ROWS) == 512 for kind in m.one.KINDS),
            'every rule either ignores finds or uses them': sorted(m.IGNORE + m.USE) == sorted(RULES),
            'there are two fields and two kinds of map': {r[:2] for r in ROWS} == {(f, k) for f in ('small', 'large') for k in ('scattered', 'patches')},
            'BASE and 600 have no binary digit in common': m.BASE & 600 == 0,
            'the bars of P10 take 922 and 1,844 targets either way': [{-(-bar * x // 100) for x in (46079, 46080, 46081)} for bar in (2, 4)] == [{922}, {1844}] and all(bar * 46080 % 100 for bar in (2, 4))}


# -------------------------------------------------------------------------------------------- the changes
def changes_by(name):
    """The programs that this operator of Cosmic Ray makes, one for every place where it fits. None if it needs settings."""
    from cosmic_ray import plugins
    from cosmic_ray.mutating import mutate_code
    from test_run import TEXT
    try:
        operator = plugins.get_operator(name)()
    except TypeError:
        return None
    out = []
    while (new := mutate_code(TEXT, operator, len(out))) is not None:
        out.append(new)
    return out


ONE_OF_A_KIND = (('small', 'large'), ('scattered', 'patches'), ('Personal', 'Avoid', 'Follow', 'Combine', 'Loner', 'Spread', 'Team', 'Plan', 'Plan+position'),
                 ('slips', 'finds'), ('G1', 'G2', 'G3a', 'G3b', 'walks'), ('personal', 'avoid', 'follow'))


def own_changes(text):
    """(what was done, program) outside of selftest(): a statement left out; a name, a word or a size replaced by others of its kind; an element, an entry, an argument, a
    condition, a filter or a slice left out; two arguments swapped; a call, a sum or a choice replaced by one of its parts; a condition always or never met; and, as in both
    copies with which ChatGPT got through, one thing twice and another one not at all, so that the number stays right. The rest of the text stays as it is."""
    assert text.isascii(); r, out, start = Random(1), {}, [0]
    for line in text.split('\n'):
        start.append(start[-1] + len(line) + 1)
    of = lambda n: text[start[n.lineno - 1] + n.col_offset:start[n.end_lineno - 1] + n.end_col_offset]
    call = lambda n, args, keywords: f'{of(n.func)}({", ".join([*map(of, args), *(f"{k.arg}={of(k.value)}" for k in keywords)])})'
    without = lambda x, i: [y for j, y in enumerate(x) if j != i]

    def put(what, n, new):
        program = text[:start[n.lineno - 1] + n.col_offset] + new + text[start[n.end_lineno - 1] + n.end_col_offset:]
        try:
            compile(program, '', 'exec', dont_inherit=True); out.setdefault(program, what)
        except SyntaxError:
            pass

    def expressions(n, in_words=False):
        """Everything inside of n but the statements, and whether it is one of the fixed words of an f-string."""
        for c in ast.iter_child_nodes(n):
            if not isinstance(c, (ast.stmt, ast.excepthandler)):
                yield c, isinstance(n, ast.JoinedStr) or in_words; yield from expressions(c, isinstance(n, ast.JoinedStr) or in_words)

    def visit(statements, names):
        for s in statements:
            if isinstance(s, ast.FunctionDef):
                if s.name != 'selftest':
                    visit(s.body, sorted({x.arg for x in ast.walk(s) if isinstance(x, ast.arg)} | {x.id for x in ast.walk(s) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}))
                continue
            if isinstance(s, (ast.Import, ast.ImportFrom)) or isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant):
                continue
            put('statement left out', s, 'pass')
            if isinstance(s, ast.If):
                put('condition always met', s.test, 'True'); put('condition never met', s.test, 'False')
            for part in ('body', 'orelse', 'handlers'):
                for inner in getattr(s, part, []):
                    visit(inner.body if isinstance(inner, ast.excepthandler) else [inner], names)
            loops = ([s.iter] if isinstance(s, ast.For) else []) + [n.iter for n, _ in expressions(s) if isinstance(n, ast.comprehension)]
            for x in loops:
                put('loop without its first', x, f'list({of(x)})[1:]'); put('loop without its last', x, f'list({of(x)})[:-1]')
                put('loop with its first twice, without its last', x, f'(lambda x: x[:-1] + x[:1])(list({of(x)}))')
            for n, fixed in expressions(s):
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in names:
                    others = [x for x in names if x != n.id]
                    for x in r.sample(others, min(4, len(others))):
                        put('another name', n, x)
                elif isinstance(n, ast.Constant) and isinstance(n.value, str) and not fixed:
                    for x in (x for kind in ONE_OF_A_KIND if n.value in kind for x in kind if x != n.value):
                        put('another word', n, repr(x))
                elif isinstance(n, ast.Attribute) and n.attr in ('n', 'k', 'targets', 'patches', 'ticks'):
                    for x in ('n', 'k', 'targets', 'patches', 'ticks'):
                        put('another size', n, f'{of(n.value)}.{x}')
                elif isinstance(n, (ast.Tuple, ast.List)) and isinstance(n.ctx, ast.Load) and len(n.elts) > 1:
                    for i in range(len(n.elts)):
                        rest = ', '.join(map(of, without(n.elts, i))); put('element left out', n, f'[{rest}]' if isinstance(n, ast.List) else f'({rest},)')
                        put('element replaced by its neighbour', n.elts[i], of(n.elts[i - 1]))
                elif isinstance(n, ast.Dict):
                    for i in range(len(n.keys)):
                        put('entry with the value of its neighbour', n.values[i], of(n.values[i - 1]))
                        put('entry left out', n, '{' + ', '.join(f'{of(k)}: {of(v)}' if k else f'**{of(v)}' for k, v in without(list(zip(n.keys, n.values)), i)) + '}')
                elif isinstance(n, ast.Call):
                    for i, x in enumerate(n.args):
                        put('argument left out', n, call(n, without(n.args, i), n.keywords)); put('call replaced by an argument', n, f'({of(x)})')
                        put('argument replaced by its neighbour', x, of(n.args[i - 1]))
                        if i:
                            put('arguments swapped', n, call(n, [*n.args[:i - 1], x, n.args[i - 1], *n.args[i + 1:]], n.keywords))
                    for i in range(len(n.keywords)):
                        put('argument left out', n, call(n, n.args, without(n.keywords, i)))
                elif isinstance(n, ast.BoolOp):
                    for i in range(len(n.values)):
                        put('condition left out', n, '(' + (' and ' if isinstance(n.op, ast.And) else ' or ').join(f'({of(x)})' for x in without(n.values, i)) + ')')
                elif isinstance(n, ast.IfExp):
                    put('one side of a choice', n, f'({of(n.body)})'); put('one side of a choice', n, f'({of(n.orelse)})')
                elif isinstance(n, ast.BinOp):
                    put('one side of a sum', n, f'({of(n.left)})'); put('one side of a sum', n, f'({of(n.right)})')
                elif isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice):
                    put('slice left out', n, of(n.value))
                elif isinstance(n, ast.comprehension):
                    for x in n.ifs:
                        put('filter left out', x, 'True')
    visit(ast.parse(text).body, []); out.pop(text, None); return [(what, program) for program, what in out.items()]


# --------------------------------------------------------------------------------------- trying them out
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


def sha(data):
    return hashlib.sha256(data).hexdigest()


def about():
    return ''.join(f'{name} sha256 {sha((HERE / name).read_bytes())}\n' for name in ('run.py', 'test_run.py', 'tool_mutants.py'))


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
    lines = TEXT.split('\n'); print(about(), end=''); own = failed(TEXT); print('run.py itself', f'passes all {len(tests(TEXT))} tests' if not own else f'FAILS {own}', flush=True)
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        fit = [x for x in pool.map(changes_by, sorted(plugins.operator_names())) if x is not None]; mine = own_changes(TEXT)
        where = lambda new: next(i for i, (a, b) in enumerate(zip([*lines, None], [*new.split('\n'), None])) if a != b)
        different = sorted({new: (where(new), new) for new in [new for part in fit for new in part if new != TEXT] + [new for _, new in mine]}.values())
        print(f'Cosmic Ray {version("cosmic-ray")}: {len(fit)} operators without settings, {sum(new != TEXT for part in fit for new in part)} changes')
        print(f'own_changes(): {len(mine)} changes, {", ".join(f"{what} {n}" for what, n in Counter(what for what, _ in mine).most_common())}'); print(f'{len(different)} different programs', flush=True)
        kept = Path(sys.argv[sys.argv.index('--keep') + 1]) if '--keep' in sys.argv else None; tests_now = sha((HERE / 'test_run.py').read_bytes())
        known = dict(json.loads(line) for line in kept.read_text().splitlines()) if kept and kept.exists() else {}
        key = lambda program: sha((tests_now + program).encode()); open_ones = [new for _, new in different if key(new) not in known]
        for n, (new, bad) in enumerate(zip(open_ones, pool.map(try_it, open_ones)), 1):
            known[key(new)] = bad
            if kept:
                with kept.open('a') as file:
                    print(json.dumps([key(new), bad]), file=file)
            if n % 100 == 0:
                print(n, 'of', len(open_ones), 'tried,', sum(known.get(key(x), '') is None for _, x in different), 'survived', file=sys.stderr, flush=True)
    by = [known[key(new)] for _, new in different]
    print(f'noticed {len(by) - by.count(None)}, by the first test that fails:')
    for name, n in Counter(x for x in by if x).most_common():
        print(f'  {n:5d}  {name}')
    print(f'survived {by.count(None)}'); function, inside = '', []
    for line in lines:                                                       # the function that each line belongs to
        function = line.split('(')[0].removeprefix('def ') if line.startswith('def ') else function if line.startswith(' ') or not line else ''; inside.append(function)
    groups = {}
    for (i, new), bad in zip(different, by):
        if bad is None:
            now = new.split('\n')[i]; why = next((reason for reason, covers in REASONS.items() if covers(lines[i], now, inside[i], new)), 'WITHOUT A REASON')
            groups.setdefault(why, []).append(f'line {i + 1}, {inside[i] or "settings"}: {"  ->  ".join(piece(lines[i], now))}')
    for reason, found in sorted(groups.items(), key=lambda x: -len(x[1])):
        print(f'\n{len(found)} x {reason}'); print(*[f'  {x}' for x in found], sep='\n')
    left, checked = len(groups.get('WITHOUT A REASON', ())), facts(); print('\nWhat the reasons rest on:'); print(*[f'  {true}: {what}' for what, true in checked.items()], sep='\n'); print(f'\nWithout a reason: {left}')
    return 0 if not own and not left and all(checked.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
