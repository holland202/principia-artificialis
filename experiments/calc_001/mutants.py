#!/usr/bin/env python3
"""Hand-written mutants of arms.py and score.py (C-BUILD): does a broken check get noticed?

  python mutants.py      exit 0 only if every mutant is noticed; writes only to a temporary folder

arms.py is judged by test_arms.py, score.py by made-up tries whose outcome follows from how they are built.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARMS = [
    ("rounding too generous", "gap < 0.5 * 10 ** -digits - 1e-9", "gap < 10 ** -digits"),
    ("minus counts as plus", "ast.Sub: operator.sub", "ast.Sub: operator.add"),
    ("thousands commas stay", 'r"(?<=\\d),(?=\\d{3}\\b)", ""', 'r"(?<=\\d),(?=\\d{3}\\b)", " "'),
    ("percent signs ignored", 'r"(\\1/100)"', 'r"\\1"'),
    ("unknowns read as units", "        return None\n    s = re.sub(r\"\\([^()\\d]*\\)\"", "        pass\n    s = re.sub(r\"\\([^()\\d]*\\)\""),
    ("a unit after a slash divides", 's = re.sub(r"/\\s*(?=[A-Za-z])", " ", s)', "s = s"),
    ("one right sum is enough", "return all(ok for", "return any(ok for"),
    ("the first answer counts, not the last", "got = said[-1]", "got = said[0]"),
    ("a tie goes to the last", "(n[a], -pool.index(a))", "(n[a], pool.index(a))"),
    ("rejected tries still vote", "(allowed is None or i in allowed)", "True"),
    ("no fallback when all are rejected", "return vote(answers) if allowed is not None else None", "return None"),
    ("two sums in a row are not compared", "abs(worth - b[0]) < 1e-6 * max(1, abs(worth))", "True"),
]
SCORE = [
    ("losses are not counted", "sum(y and not x for x, y in zip(new, old))", "0"),
    ("wins are not counted", "b, c = sum(x and not y for x, y in zip(new, old))", "b, c = 0"),
    ("the test accepts everything", "if p <= 0.025", "if p <= 1"),
    ("the test accepts nothing", "if p <= 0.025", "if p <= 0"),
    ("the margin is ignored", "if high < MARGIN", "if True"),
    ("the calculator is not asked", "vote, calc = [right(q) for q in Q], [right(q, kept(q)) for q in Q]", "vote, calc = [right(q) for q in Q], [right(q) for q in Q]"),
    ("blind deals keep the calculator's choice", "right(q, set(d)) for d in deals", "right(q, kept(q)) for d in deals"),
    ("unfinished tries get an answer", 'if t["finished"] else None', "if True else None"),
]


def noticed_by_tests(folder):
    return subprocess.run([sys.executable, "test_arms.py"], cwd=folder, capture_output=True).returncode == 1


def tries(answers, key, finished=True):
    """One question; an answer 'w' is wrong with a wrong sum, 'W' wrong with a right sum, 'r' right, 'R' right with a wrong sum."""
    text = {"w": "2 + 2 = 5\nThe answer is 5.", "W": "3 + 4 = 7\nThe answer is 7.", "r": f"{key} + 0 = {key}\nThe answer is {key}.",
            "R": f"2 + 2 = 5\nThe answer is {key}.", "u": f"{key} + 0 = {key}\nThe answer is {key}."}
    return {"key": str(key), "tries": [{"tokens": 9, "finished": a != "u", "text": text[a]} for a in answers]}


SETS = {  # (questions, what the output must say)
    "gain": ([tries("wwr", 40 + i) for i in range(30)] + [tries("rrw", 80 + i) for i in range(70)],
             ["won 30, lost 0", ": MORE", "vote                               70.0%", "vote, calculator                   100.0%"]),
    "loss": ([tries("RRW", 40 + i) for i in range(30)] + [tries("rrw", 80 + i) for i in range(70)],
             ["won 0, lost 30", ": NOT MORE"]),
    "same": ([tries("WWr", 40 + i) for i in range(500)] + [tries("rrw", 80 + i) for i in range(500)], ["won 0, lost 0", ": NOT MORE"]),
    "few": ([tries("WWr", 40 + i) for i in range(20)] + [tries("wwr", 80 + i) for i in range(3)], ["won 3, lost 0", ": UNDECIDED"]),
    "unfinished": ([tries("uuW", 40 + i) for i in range(50)], ["right 0, wrong 50, no answer 100", "vote                               0.0%"]),
}


def noticed_by_sets(folder):
    for name, (rows, want) in SETS.items():
        f = folder / f"{name}.jsonl"
        f.write_text("".join(json.dumps({"line": i, **r}) + "\n" for i, r in enumerate(rows)))
        out = subprocess.run([sys.executable, "score.py", str(f)], cwd=folder, capture_output=True, text=True).stdout
        if any(w not in out for w in want):
            return True
        placebo = float(out.split("(placebo)")[1].split("%")[0])
        if name == "gain" and not 70 < placebo < 95:  # blind rejections must do worse than the calculator's
            return True
    return False


def run(file, source, judge):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        for f in ("arms.py", "score.py", "test_arms.py"):
            shutil.copy(HERE / f, d / f)
        (d / file).write_text(source)
        return judge(d)


ok = total = 0
for file, mutants, judge in (("arms.py", ARMS, noticed_by_tests), ("score.py", SCORE, noticed_by_sets)):
    src = (HERE / file).read_text()
    if run(file, src, judge):
        print(f"COULD NOT RUN: the unchanged {file} already fails")
        sys.exit(2)
    for name, a, b in mutants:
        assert src.count(a) == 1, (name, src.count(a))
        hit = run(file, src.replace(a, b), judge)
        ok, total = ok + hit, total + 1
        print(f"{'NOTICED ' if hit else 'SURVIVED'} {file:9s} {name}")
print(f"mutants noticed {ok} of {total}")
sys.exit(0 if ok == total else 1)
