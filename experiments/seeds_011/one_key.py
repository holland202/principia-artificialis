#!/usr/bin/env python3
"""SEEDS-011: is every line compared with everything on it, numbers aside? Registered in docs/SEEDS-011_PREREG.md. The faults and the count grid are ChatGPT's (seeds/chatgpt/004).

  python experiments/seeds_011/one_key.py                 the open cases, the count grid, one edit in each line of the 40 records; exit 0 only for the recorded outcome
  python experiments/seeds_011/one_key.py --run 0 1009    runs the 40 programs at these shifts and stores the class of each (about two minutes a shift)
  python experiments/seeds_011/one_key.py --sabotage      spaces and slots as before the repair; must exit 1

The truth about a made-up pair is the numbers it was made from, or the edit that was made, never the tool's own reading.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import collections
import concurrent.futures as cf
import hashlib
import itertools
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "experiments", "seeds_001"))
import new_seeds as T  # noqa: E402  (puts scripts/ on the path)
import check_reference_outputs as C  # noqa: E402

RECORDED = "157c60957a4e17119d4562006ce79d2c3485bc343ff8c30d57f1d28733259d01"
STORE, THEN = (os.path.join(ROOT, "results", d, "classes.json") for d in ("seeds_011", "seeds_008"))
SHIFTS = [1009, 31337, 271828, 524287, 999983, 40001, 40002, 40003, 40004, 40005]
SAME = ("SAME VERDICTS", "NOT RANDOM", "NO VERDICT")
OPEN = [  # (what, record, output, may it be called the same?)
    ("two counts swap, other spacing", "P1 VERDICT 1 of 2\nP2 VERDICT   0 of 2\n", "P1 VERDICT   0 of 2\nP2 VERDICT 1 of 2\n", False),
    ("PASS 1 and PASS2 swap", "P1 PASS 1\nP2 PASS2\n", "P1 PASS1\nP2 PASS 2\n", False),
    ("a # becomes a number", "P1 PASS 0.4\ncell #\n", "P1 PASS 0.5\ncell 7\n", False),
    ("plus becomes minus", "P1 PASS\nrule: x=1+2\n", "P1 PASS\nrule: x=1-2\n", False),
    ("a verdict flips", "P1 PASS\n", "P1 FAIL\n", False),
    ("half a count", "P1 VERDICT 1 of 2\nP2 VERDICT 1.5 of 2\n", "P1 VERDICT 1.5 of 2\nP2 VERDICT 1 of 2\n", False),
    ("only a number", "P1 PASS 0.4\n", "P1 PASS 0.5\n", True),
    ("only a number, wider column", "P1 PASS x= 9.5\n", "P1 PASS x=10.5\n", True),
    ("only a number and its sign", "P1 PASS x= 0.5\n", "P1 PASS x=-0.5\n", True),
]


def judge(a, b):
    return T.compared("made up", a, 0, b, False)[0]


def grid(gaps):
    cases = [(n, "".join("P%d VERDICT%s%d of 2\n" % (i, g, x) for i, (x, g) in enumerate(zip(n, p), 1))) for n in itertools.product(range(3), repeat=2) for p in itertools.product(gaps, repeat=2)]
    pairs = [(a, b) for (x, a), (y, b) in itertools.product(cases, repeat=2) if x != y]
    return len(pairs), sum(judge(a, b) in SAME for a, b in pairs)


def edits(text):
    """One changed letter in each line that is compared: the middle one of its letters that touch no digit."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        spots = [m.start() for m in re.finditer(r"(?<![\d.])[A-Za-z](?![\d.+-])", line)]
        if spots and not T.SKIP_LINE.search(line):
            k = spots[len(spots) // 2]
            new = line[:k] + ("q" if line[k].lower() != "q" else "z") + line[k + 1:]
            if not T.SKIP_LINE.search(new):
                yield "\n".join(lines[:i] + [new] + lines[i + 1:]) + "\n"


def measure(shifts):
    todo, got = T.programs([]), json.load(open(STORE, encoding="utf-8")) if os.path.exists(STORE) else {}
    for n in shifts:
        with cf.ThreadPoolExecutor(os.cpu_count() or 1) as ex:
            runs = list(ex.map(lambda p: T.run(n, p[1], p[2], ROOT), todo))
        for (name, _, _, record), (code, text, stopped, _) in zip(todo, runs):
            kind, show = T.compared(name, record, code, text, stopped)
            got.setdefault(name, {})[str(n)] = {"class": kind, "shown": show}
        with open(STORE, "w", encoding="utf-8") as f:
            json.dump(got, f, indent=1, sort_keys=True, ensure_ascii=False)
        print("shift %d done" % n, file=sys.stderr, flush=True)
    return 0


def main(argv):
    if argv[:1] == ["--run"] and len(argv) > 1:
        return measure([int(n) for n in argv[1:]])
    if argv not in ([], ["--sabotage"]):
        print(__doc__)
        return 2
    if argv:
        old = re.compile(r"(?P<name>(?<![A-Za-z0-9])[A-Z]{1,3}\d+)|[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")
        T.plain = lambda text: [(x.strip(), " ".join(old.sub(lambda m: m["name"] or " # ", x).split())) for x in text.splitlines() if not T.SKIP_LINE.search(x)]
        T.hits = T.WORDS.findall
    wrong = []
    for what, a, b, may in OPEN:
        kind = judge(a, b)
        wrong += [] if (kind in SAME) == may else [what]
        print("%-32s %-13s got %s" % (what, "may be same" if may else "must be seen", kind))
    grids = [grid(g) for g in ([" ", "  "], [" ", "  ", "   ", "\t"])]
    print("count grid, 2 and 4 spacings: pairs with other counts, called the same: %s" % grids)
    records = C.load(os.path.join(ROOT, "results", "reference_outputs"))
    tried, missed = 0, collections.Counter()
    for name, text in sorted(records.items()):
        for new in edits(text):
            tried += 1
            missed[name] += T.compared(name, text, 0, new, False)[0] in SAME
    print("one changed letter in each line of %d records: %d edits, called the same: %d" % (len(records), tried, sum(missed.values())))
    now, then = ({n: {k: g["class"] for k, g in s.items()} for n, s in json.load(open(p, encoding="utf-8")).items()} if os.path.exists(p) else {} for p in (STORE, THEN))
    zero = sum(s.get("0") == "NOT RANDOM" for s in now.values())
    differ = [(n, k, then[n][str(k)], now.get(n, {}).get(str(k))) for n in sorted(then) for k in SHIFTS if then[n][str(k)] != now.get(n, {}).get(str(k))]
    print("shift 0: NOT RANDOM in %d of %d programs" % (zero, len(now)))
    print("ten shifts: the class of SEEDS-008 in %d of %d cases; others: %s" % (len(then) * 10 - len(differ), len(then) * 10, differ if len(differ) < 30 else len(differ)))
    held = {"K1": not wrong, "K2": all(m == 0 for _, m in grids), "K3": tried > 1000 and not sum(missed.values()), "K4": zero == 40 and not differ}
    print()
    for k, v in held.items():
        print("%s  %s" % (k, "HELD" if v else "REFUTED"))
    print("VERDICT %d of 4 as registered (K5: --sabotage)" % sum(held.values()))
    digest = hashlib.sha256(json.dumps([held, wrong, grids, tried, sorted(missed.items()), zero, differ]).encode()).hexdigest()
    print("DIGEST %s" % digest)
    return 0 if digest == RECORDED else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
