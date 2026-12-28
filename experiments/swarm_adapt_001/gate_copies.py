"""SWARM-ADAPT-001: would the tests notice if one check were gone? Takes out every must(...) of score.py and verify.py, one at a time, moves every bar, and opens the front door.

  python -B gate_copies.py        in this folder; a few minutes. Exit 0 only if every copy is noticed by a failed assertion"""
import ast, os, re, subprocess, sys, tempfile
from multiprocessing.pool import ThreadPool
from pathlib import Path

HERE = Path(__file__).resolve().parent; TEXT = {x: (HERE / x).read_text(encoding='utf-8') for x in ('score.py', 'verify.py')}
DOOR = [('if a == b: continue', 'continue'), ('compare(stored, fresh)\n', 'pass\n'), ('        told(stored)\n', ''), ('return judge(stored)', 'judge(stored); return 0'), ('except (*score.BROKEN, panels.Stop)', 'except score.BROKEN')]
BARS = [('bound(folder, pins)\n    except', 'pass\n    except'), ('pins=PINNED):', 'pins={}):'), ('EOFError, zlib.error, KeyError', 'EOFError, KeyError'), ('sign * mean >= 1', 'sign * mean > 1'), ('sign * mean >= 1', 'sign * mean >= 0'), ('d * d > 9 * se2', 'd * d >= 9 * se2'), ('d * d >= 9 * se2', 'd * d > 9 * se2'), ('d * d >= 9 * se2', 'd * d >= 4 * se2'), ('N * N * (N - 1)', 'N * N * N'), 
        ('min(down, up) >= 3', 'min(down, up) >= 2'), ("[0] >= 1 and over(*gain[x, 'clustered'], 0)", "[0] >= 0 and over(*gain[x, 'clustered'], 0)"), ("[0] >= 1 and over(*gain[x, 'clustered'], 0)", '[0] >= 1'), ("at_most(*gain[x, 'clustered'], 1)", "at_most(*gain[x, 'clustered'], 3)"),
        ("at_least(*gain[x, 'scattered'], -1)", "at_least(*gain[x, 'scattered'], -2)"), ("at_least(*gain[x, 'scattered'], -1)", "at_least(*gain[x, 'clustered'], -1)"), ('Fraction(1, 2); deal', 'Fraction(1, 4); deal'), ('beats >= 3', 'beats >= 2'), ('>= Fraction(1, 5)', '>= Fraction(0)'), ('names[:3]) >= 2', 'names[:3]) >= 1'),
        ('<= Fraction(1, 10)', '<= Fraction(1, 5)'), ('[0] < -1]', '[0] < -9]'), ("for j in range(1, 4)) >= 2", "for j in range(1, 4)) >= 1"), ("v['B-C'] and v['B-D'] and not harm", "v['B-D'] and not harm"), ("v['B-C'] and v['B-D'] and not harm", "v['B-C'] and not harm"),
        ('> 3 * V * (V - 1)', '>= 3 * V * (V - 1)')]
# Not in the list: "down + up >= 6". Three from each side already make six, so without it nothing changes.

def copies(file, changes):
    text = TEXT[file]; starts = [0]
    for x in text.splitlines(keepends=True): starts.append(starts[-1] + len(x.encode()))
    raw = text.encode(); at = lambda line, col: starts[line - 1] + col
    for x in ast.walk(ast.parse(text)):
        if isinstance(x, ast.Call) and isinstance(x.func, ast.Name) and x.func.id == 'must': c = x.args[0]; a, b = at(c.lineno, c.col_offset), at(c.end_lineno, c.end_col_offset); yield file, f'{file} line {x.lineno}: without "{raw[a:b].decode()[:90]}"', (raw[:a] + b'True' + raw[b:]).decode()
    for old, new in changes: assert text.count(old) == 1, old; yield file, f'{file}: {old.strip()}  ->  {new.strip() or "nothing"}'.replace('\n', ' '), text.replace(old, new)

def noticed(job):
    file, name, body = job; box = Path(tempfile.mkdtemp()); (box / 'experiments').mkdir(); (box / 'docs').symlink_to(HERE.parents[1] / 'docs'); (box / 'results').symlink_to(HERE.parents[1] / 'results')
    for x in HERE.parent.iterdir():
        if x != HERE: (box / 'experiments' / x.name).symlink_to(x)
    here = box / 'experiments' / HERE.name; here.mkdir()
    for x in HERE.iterdir():
        if x.is_file(): (here / x.name).write_bytes(x.read_bytes())
    (here / file).write_text(body, encoding='utf-8'); r = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'test_score'], cwd=here, capture_output=True, text=True); return name, r.returncode != 0 and 'FAIL:' in r.stderr, re.findall(r'^(?:FAIL|ERROR): (\w+)', r.stderr, re.M)[:1]

if __name__ == '__main__':
    jobs = [*copies('score.py', BARS), *copies('verify.py', DOOR)]
    with ThreadPool(os.cpu_count()) as pool: got = pool.map(noticed, [('score.py', 'nothing changed', TEXT['score.py']), *jobs], 1)
    assert not got[0][1], 'the unchanged programs fail their tests'
    for name, ok, who in got[1:]: print(f"{'noticed' if ok else 'MISSED '}  {name}{'   by ' + who[0] if who else ''}")
    print(f'noticed {sum(x[1] for x in got[1:])} of {len(jobs)}'); sys.exit(any(not x[1] for x in got[1:]))
