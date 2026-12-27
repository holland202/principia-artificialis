#!/usr/bin/env python3
"""SEEDS-010: without the step that called moved rows the same, is anything different ever called the same? Registered in docs/SEEDS-010_PREREG.md.

  python experiments/seeds_010/sections.py               exit 0 only for the recorded outcome
  python experiments/seeds_010/sections.py --sabotage    the dropped step is back; must exit 1

The report with three sections follows ChatGPT's description (seeds/chatgpt/003). The truth is the table {(section, claim): answer}, never the tool.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import collections
import hashlib
import itertools
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(ROOT, "experiments", d) for d in ("seeds_001", "seeds_009")]
import dropped_step as D  # noqa: E402
import new_seeds as T  # noqa: E402
import pairs as P  # noqa: E402

RECORDED = "83e12e5f5e00af327fc94f71eb53e1fa24ebfc173c1f592e0b687eeb30a633db"
SECTIONS = ["TRAINING", "VALIDATION", "TRANSFER"]
START = [[("P101", "PASS"), ("P102", "FAIL"), ("P103", "PASS")], [("P201", "FAIL"), ("P202", "PASS"), ("P203", "FAIL")], [("P301", "PASS"), ("P302", "PASS"), ("P303", "FAIL")]]


def report(blocks):
    out = ["Report with three sections", "Each result speaks about the section it stands in", ""]
    for section, rows in zip(SECTIONS, blocks):
        out += ["%s ONLY: the results below apply to %s" % (section, section.lower()), "claim answer"] + ["%s %s" % row for row in rows] + ["end of section", ""]
    return "\n".join(out) + "\n"


def table(blocks):
    return {(section, name): answer for section, rows in zip(SECTIONS, blocks) for name, answer in rows}


def reports():
    """(family, blocks after, did rows only change places within their section?)"""
    for orders in itertools.product(list(itertools.permutations(range(3))), repeat=3):
        if any(o != (0, 1, 2) for o in orders):
            yield "sections, other order within them", [[rows[i] for i in o] for rows, o in zip(START, orders)], True
    cells = [(s, i) for s in range(3) for i in range(3)]
    for (s, i), (t, j) in itertools.combinations(cells, 2):
        new = [list(rows) for rows in START]
        if s != t:
            new[s][i], new[t][j] = START[t][j], START[s][i]
            yield "sections, one row exchanged between two", new, False
        if START[s][i][1] != START[t][j][1]:
            new = [list(rows) for rows in START]
            new[s][i], new[t][j] = (START[s][i][0], START[t][j][1]), (START[t][j][0], START[s][i][1])
            yield "sections, two names trade their answers", new, False
    for s, i in cells:
        new = [list(rows) for rows in START]
        new[s][i] = (START[s][i][0], "FAIL" if START[s][i][1] == "PASS" else "PASS")
        yield "sections, one answer flips", new, False


def everything():
    yield from P.pairs()
    for family, blocks, moved in reports():
        yield family, report(START), report(blocks), table(START) == table(blocks), moved


def main(argv):
    if argv not in ([], ["--sabotage"]):
        print(__doc__)
        return 2
    judge = D.judge if argv else T.compared
    seen, hidden, loose, quiet, orders = collections.defaultdict(collections.Counter), collections.Counter(), 0, 0, 0
    for family, record, output, equal, moved in everything():
        kind = judge("made up", record, 0, output, False)[0]
        seen[family]["equal" if equal else "differ", kind] += 1
        same = kind in P.SAME
        if same and not equal:
            hidden[family] += 1
        if same and ([v for _, v in T.plain(record)] != [v for _, v in T.plain(output)] or T.words(record) and [w for _, w in T.words(record)] != [w for _, w in T.words(output)]):
            loose += 1
        orders += equal and moved
        quiet += same and equal and moved
    for family, counts in seen.items():
        if family.startswith("sections"):
            print("%-42s %s" % (family, ", ".join("claims %s: %s %d" % (*k, n) for k, n in sorted(counts.items()))))
    with open(os.path.join(ROOT, "results", "seeds_008", "classes.json"), encoding="utf-8") as f:
        stored = [g for shifts in json.load(f).values() for n, g in shifts.items() if n != "0"]
    used = sum("rows changed places" in g["shown"] for g in stored)
    print("pairs: %d" % sum(sum(c.values()) for c in seen.values()))
    print("claims differ, but called the same: %d %s" % (sum(hidden.values()), dict(hidden) or ""))
    print("called the same although text or verdict words differ: %d" % loose)
    print("only rows changed places: %d pairs, called the same: %d" % (orders, quiet))
    print("stored cases of the 40 programs: %d, in which the dropped step was used: %d" % (len(stored), used))
    held = {"Z1": not hidden, "Z2": loose == 0, "Z3": quiet == 0, "Z4": len(stored) == 400 and used == 0}
    print()
    for k, v in held.items():
        print("%s  %s" % (k, "HELD" if v else "REFUTED"))
    print("VERDICT %d of 4 as registered (Z5: --sabotage)" % sum(held.values()))
    digest = hashlib.sha256(repr([(f, sorted(c.items())) for f, c in seen.items()] + [loose, orders, quiet, used]).encode()).hexdigest()
    print("DIGEST %s" % digest)
    return 0 if digest == RECORDED else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
