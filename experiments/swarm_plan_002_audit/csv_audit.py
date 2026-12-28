"""Second arithmetic check for SWARM-PLAN-002 (registration 96ea620).
ChatGPT (OpenAI GPT-6.2), direction only; see integration registration.
No imports from the experiment. NOT a study verdict: raw.csv omits the
tick-40 counts and cannot establish G1, G2 or distinct world counts.
Only the pinned bytes may be reported as a match. No files are written.
"""
import csv
import hashlib
import io
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

CSV = Path(__file__).resolve().parents[2] / "results/swarm_plan_002/raw.csv"
PIN = "e15f8f6b9360a9390d0d9652a9207eed4ee383606b99e3416c6a694391e712d5"
BASE = 1000 * int("96ea620", 16)
S, L = "small", "large"
A, B = "scattered", "patches"
# field -> (offsets, conditions, targets per world)
DESIGN = {S: (range(512), "0 1 2 5 10 lost".split(), 80),
          L: (range(600, 856), "0 1 5".split(), 180)}
RULES = "Personal Avoid Follow Combine Loner Spread Team Plan Plan+position".split()
MARKS = "Avoid Follow Combine Spread Team".split()
USES = {"Follow", "Combine", "Team"}
HEADER = ["field", "kind", "map", "condition"] + [
    f"{rule} {metric}" for rule in RULES for metric in ("found", "visited")]


def read(data):
    source = csv.reader(io.StringIO(data.decode("ascii"), newline=""), strict=True)
    if next(source, None) != HEADER:
        raise ValueError("header")
    todo = {(f, k, str(BASE + i), c) for f, (ids, conditions, _) in DESIGN.items()
            for k in (A, B) for i in ids for c in conditions}
    groups = defaultdict(list)
    for row in source:
        key = tuple(row[:4])
        if len(row) != len(HEADER) or key not in todo:
            raise ValueError(f"unexpected, repeated or incomplete row {source.line_num}")
        todo.remove(key)
        f, k, _, c = key
        if not all(re.fullmatch(r"0|[1-9][0-9]{0,3}", x) for x in row[4:]):
            raise ValueError(f"non-count on row {source.line_num}")
        targets = DESIGN[f][2]
        for rule, x, y in zip(RULES, row[4::2], row[5::2], strict=True):
            found, visited = int(x), int(y)
            if not (1 <= visited <= 20 * targets and
                    max(0, visited - 19 * targets) <= found <= min(visited, targets)):
                raise ValueError(f"impossible counts on row {source.line_num}")
            groups[f, k, c, rule].append((found, visited))
    if todo:
        raise ValueError(f"{len(todo)} missing rows")
    return groups


def compare(groups):
    totals, z_a, z_b = {}, {}, {}
    for key, pairs in groups.items():
        field, kind, _, rule = key
        n = len(pairs)
        if n != len(DESIGN[field][0]):
            raise ValueError("panel size")
        totals[key] = sum(x for x, y in pairs)
        if rule in USES and kind != B:
            continue
        # Both fields have 20 cells per target. Square the t ratio to
        # compare with 4 exactly; G3b also requires a positive sum.
        d = [20 * x - y for x, y in pairs]
        s = sum(d)
        den = n * sum(v*v for v in d) - s*s
        num = (n - 1) * s*s
        if den <= 0:
            raise ValueError(f"undefined standard error {key}")
        if rule in USES:
            if s <= 0 or num <= 16 * den:
                raise ValueError(f"G3b {key}")
            z_b[key] = math.sqrt(num / den)
        else:
            if num > 16 * den:
                raise ValueError(f"G3a {key}")
            z_a[key] = math.sqrt(num / den)
    if (len(totals), len(z_a), len(z_b)) != (162, 108, 27):
        raise ValueError("coverage")
    return totals, z_a, z_b


def predictions(t):
    def lead(f, k, condition, left, right, points):
        def count(rule):
            return t[f, k, condition, rule]
        gap = count(left) - (max(map(count, MARKS)) if right == "*" else count(right))
        ids, _, targets = DESIGN[f]
        return gap > 0 if points == 0 else 100 * gap >= points * len(ids) * targets

    def one_percent(f):
        return (lead(f, B, "1", "Team", "Plan", 2) and
                lead(f, A, "1", "Plan", "*", 4))

    p5 = t[S, B, "5", "Team"] - t[S, B, "0", "Team"]
    p6 = sum(t[S, k, "0", "Loner"] - t[S, k, "0", "Avoid"] for k in (A, B))
    return {
        "P1": lead(S, A, "0", "Plan", "*", 15) and lead(S, B, "0", "Plan", "*", 2),
        "P2": lead(S, A, "5", "Spread", "Plan", 2) and lead(S, B, "5", "Team", "Plan", 15),
        "P3": one_percent(S),
        "P4": lead(S, A, "5", "Plan+position", "*", 8),
        "P5": 100 * p5 >= 40960,
        "P6": 100 * p6 >= 81920,
        "P7": lead(S, A, "lost", "Plan", "*", 5),
        "P8": lead(S, B, "0", "Follow", "Avoid", 2),
        "P9": all(lead(L, k, "0", "Plan", "*", 0) for k in (A, B))
              and lead(L, A, "5", "Spread", "Plan", 0)
              and lead(L, B, "5", "Team", "Plan", 0),
        "P10": one_percent(L),
    }


def check(data):
    if hashlib.sha256(data).hexdigest() != PIN:
        raise ValueError("not the registered CSV")
    t, ga, gb = compare(read(data))
    high, low = max(ga.values()), min(gb.values())
    answers = predictions(t)
    expected = {f"P{i}" for i in range(1, 11)}
    if answers.keys() != expected or not all(v is True for v in answers.values()):
        raise ValueError("not exactly P1 through P10 held")
    return (f"CSV arithmetic match: 162 totals; G3a max {high:.6f} (108); "
            f"G3b min {low:.6f} (27); P1-P10 all true. G1/G2 NOT CHECKED.")


if __name__ == "__main__":
    try:
        if len(sys.argv) != 1:
            raise ValueError("fixed input only")
        print(check(CSV.read_bytes()))
    except Exception as exc:
        print("UNVERIFIED:", exc)
        sys.exit(1)
