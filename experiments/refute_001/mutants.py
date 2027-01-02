"""REFUTE-001: plants one mistake at a time in the three programs. Every one must be noticed by judge.py --selftest or tests.py.

python mutants.py     exit 1 if one survives, or if the unchanged programs fail
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
MUTANTS = [
    ("judge.py", 'sum(all(s[k][0] == WORD[k] for k in KINDS) for s in sets); c["invalid"]', None),
    ("judge.py", 'c["full"] = sum(all(', 'c["full"] = sum(any('), ("judge.py", 'all(s[w][1][w] > s[k][1][w]', 'all(s[w][1][w] >= s[k][1][w]'), ("judge.py", 'peak(s, "R") for s in sets', 'peak(s, "N") for s in sets'),
    ("judge.py", 'c["right_N"] + c["right_open"]', 'c["right_N"]'), ("judge.py", 'sum(v == WORD["R"] for v, _ in open_)', '0'), ("judge.py", '"R": r, "N": n}; say', '"R": n, "N": r}; say'), ("judge.py", 'return min(best, key=lambda x: (sum(', 'return min(best, key=lambda x: -(sum('),
    ("judge.py", '[say(x) for x in open_]', 'list(open_)'), ("judge.py", 'min(1.0, 2 * sum(', 'min(1.0, sum('), ("judge.py", 'range(k, n + 1)) / 3**n', 'range(k + 1, n + 1)) / 3**n'), ("judge.py", '2 * x["as_is"]["sees"] >= n', '2 * x["as_is"]["sees"] > n'),
    ("judge.py", '2 * x["as_is"]["right_R"] <= x', '2 * x["as_is"]["right_R"] < x'), ("judge.py", '10 * gain(x) >= n', '10 * gain(x) > n'), ("judge.py", 'x["sentence"]["full"] > x["filler"]["full"]', 'x["sentence"]["full"] >= x["filler"]["full"]'), ("judge.py", '20 * lost(x) > n + m', '20 * lost(x) >= n + m - 20'),
    ("judge.py", 'x["thumb"]["full"] >= x["sentence"]["full"]', 'x["thumb"]["full"] > x["sentence"]["full"]'), ("judge.py", '"P2": len(c)', '"P2": NEED'), ("judge.py", 'need = {"P1": NEED', 'need = {"P1": 2'), ("judge.py", '- max(v["sentence"]', '- min(v["sentence"]'),
    ("judge.py", 'if key in got: raise', 'if False: raise'), ("judge.py", 'if set(got) != want: raise', 'if set(got) - want: raise'), ("judge.py", 'if set(got) != want: raise', 'if want - set(got): raise'), ("judge.py", 'if r["verdict"] not in', 'if 0 and r["verdict"] not in'), ("judge.py", '{"S": s["R"], "R": s["N"], "N": s["S"]}', 's'),
    ("judge.py", '(10 * g >= n and', '(10 * g > n and'), ("judge.py", '-20 * l <= n + m, g, l)', '20 * l <= n + m, g, l)'), ("judge.py", 'sum(a[q] == b[q] for q in b)', 'len(b)'), ("judge.py", 'if len(b) != 39 or set(a) != set(b): raise', 'if len(b) != 39: raise'), ("judge.py", 'if len(b) != 39 or set(a) != set(b): raise', 'if set(a) != set(b): raise'), ("judge.py", 'if r["rep"] == 0}', '}'),
    ("ask.py", 'p[k] += math.exp', 'p[k] = math.exp'), ("ask.py", 'WORD[k].startswith(t)', 't.startswith(WORD[k])'), ("ask.py", 'a + EXTRA[arm] + LAST', 'a + LAST'), ("ask.py", 'do not skip any."', 'do not skip REFUTED."'),
    ("sets.py", 'not mine & words(e) and', ''), ("sets.py", 'rest = sorted(set(c) - used,', 'rest = sorted(set(c),'), ("sets.py", 'any(r["revision_type"] != "real" for r in v)', 'False'), ("sets.py", 'if skip & {r["unique_id"] for r in v} or', 'if'), ("sets.py", 'if sha(e) != s["sha256"][k]: raise', 'if False: raise'), ("sets.py", '(seed,) + a', 'a'), ("sets.py", 'return not re.search(', 'return True or re.search('),
][1:]
def passes(folder): return all(subprocess.run([sys.executable, "-B", *c], cwd=folder, capture_output=True).returncode == 0 for c in (("judge.py", "--selftest"), ("tests.py",)))
with tempfile.TemporaryDirectory() as d:
    def copy(name): x = Path(d) / name / "experiments" / "refute_001"; shutil.copytree(HERE, x, ignore=shutil.ignore_patterns("__pycache__")); return x
    if not passes(copy("plain")): print("the unchanged programs fail, so nothing was tried"); sys.exit(1)
    alive = 0
    for i, (f, old, new) in enumerate(MUTANTS):
        x = copy(f"m{i}"); t = (x / f).read_text()
        if t.count(old) < 1: print(f"not in {f}: {old}"); alive += 1; continue
        (x / f).write_text(t.replace(old, new, 1)); seen = not passes(x); alive += not seen; print("noticed " if seen else "SURVIVES", f"{f}: {old[:70]}  ->  {new[:60]}"); shutil.rmtree(x.parents[1])
print(f"{len(MUTANTS) - alive} of {len(MUTANTS)} planted mistakes noticed"); sys.exit(1 if alive else 0)
