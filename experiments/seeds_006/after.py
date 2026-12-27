#!/usr/bin/env python3
"""SEEDS-006, looked up after the registered run (EXPLORATORY). Written by Claude (Anthropic, Opus 5.6). SELF-TESTED only.

1. note 088: apart from the one random example log, is every line still there, in the same order, at all ten shifts, numbers aside?
2. note 053: how often does P1 come out as recorded over 100 shifts (1000 to 100000)?
"""
import concurrent.futures as cf
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "experiments", "seeds_001"))
import new_seeds as T  # noqa: E402


def out(job):
    note, n = job
    return T.run(n, os.path.join("scripts", "note%s_reference.py" % note), [], ROOT)[1]


def rest(text):
    return [words for line, words in T.plain(text) if not line.startswith(("|", "looked at"))]


with cf.ThreadPoolExecutor(os.cpu_count() or 1) as ex:
    base, *moved = ex.map(out, [("088", n) for n in [0, 1009, 31337, 271828, 524287, 999983, 40001, 40002, 40003, 40004, 40005]])
    print("note 088: %d lines outside the example log; the same words in the same order at %d of %d shifts" % (len(rest(base)), sum(rest(x) == rest(base) for x in moved), len(moved)))
    gaps = [re.search(r"\|soft\(0\.01\) - hard\| = ([\d.]+)\s+P1 -> (\w+)", x).groups() for x in ex.map(out, [("053", 1000 * i) for i in range(1, 101)])]
size = sorted(float(g) for g, _ in gaps)
print("note 053, 100 shifts: P1 False (as recorded) in %d; |soft(0.01) - hard| min %.4f, median %.4f, max %.4f; bar 0.05" % (
    sum(v == "False" for _, v in gaps), size[0], (size[49] + size[50]) / 2, size[-1]))
