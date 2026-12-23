"""Break guard.py one rule at a time; the tests must notice each. Run from the repository root (needs torch)."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MUTANTS = [
    ("unchanged copy (must pass)", "", ""),
    ("compare all scores, as before", "tuple(float(sc[k]) for k in keys)", "tuple(sorted(map(str, sc.items())))"),
    ("allow equal registered scores", "if fp in seen:", "if False:"),
    ("allow different score names", "elif set(sc) != names_of_first:", "elif False:"),
    ("accept a non-object", "if not isinstance(r, dict):", "if False:"),
    ("accept a repeated name", "if len(d) != len(pairs):", "if False:"),
    ("let deep nesting crash", "(OSError, ValueError, RecursionError)", "(OSError, ValueError)"),
]
bad = 0
for name, a, b in MUTANTS:
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        shutil.copytree(ROOT / "experiments/tiny_engine", t / "experiments/tiny_engine")
        shutil.copytree(ROOT / "results/tiny_engine", t / "results/tiny_engine")
        g = t / "experiments/tiny_engine/guard.py"
        s = g.read_text()
        if a:
            assert s.count(a) == 1, (name, s.count(a))
            g.write_text(s.replace(a, b))
        r = subprocess.run([sys.executable, "test_guard.py"], cwd=g.parent, capture_output=True, text=True,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        last = r.stderr.strip().splitlines()[-1]
        good = (r.returncode == 0) == (not a) and (not a or last.startswith("FAILED"))
        bad += not good
        print(f"{'ok ' if good else 'BAD'} {name}: {last}", flush=True)
sys.exit(1 if bad else 0)
