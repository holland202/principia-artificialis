#!/usr/bin/env python3
"""SEEDS-008: is a verdict compared with the verdict of the same claim? Registered in docs/SEEDS-008_PREREG.md. The hole was found by ChatGPT.

  python experiments/seeds_008/by_name.py --run 0 1009    runs 40 programs at these shifts and stores the class of each (about two minutes a shift)
  python experiments/seeds_008/by_name.py                 judges what is stored; exit 0 only for the recorded outcome
  python experiments/seeds_008/by_name.py --sabotage      a claim's name loses its number, as before the repair; must exit 1

Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import concurrent.futures as cf
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "experiments", "seeds_001"))
import new_seeds as T  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, "experiments", "seeds_009"))
import dropped_step as D  # noqa: E402  (the tool as it was then; the step is gone since SEEDS-010)

STORE, BEFORE = (os.path.join(ROOT, "results", *p) for p in (("seeds_008", "classes.json"), ("seeds_006", "moved.json")))
SHIFTS = [1009, 31337, 271828, 524287, 999983, 40001, 40002, 40003, 40004, 40005]
RECORDED = "5d6aa3f7ffde16460ba29d0d37840f350e45c84df8fcf2cc726f68fd18540811"


def load(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def measure(shifts):
    todo, got = T.programs([]), load(STORE)
    for n in shifts:
        with cf.ThreadPoolExecutor(os.cpu_count() or 1) as ex:
            runs = list(ex.map(lambda p: T.run(n, p[1], p[2], ROOT), todo))
        for (name, _, _, record), (code, text, stopped, _) in zip(todo, runs):
            kind, show = D.judge(name, record, code, text, stopped)
            got.setdefault(name, {})[str(n)] = {"class": kind, "shown": show, "moved lines": len(T.moved(record, text)) if kind == "WORDS MOVED" else 0}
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
        T.NUMBER = re.compile(r"(?P<name>(?!))|[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")
        T.by_name = lambda text: {}
    new, old = load(STORE), load(BEFORE)

    def then(name, n):
        g = old[name][str(n)]
        return "WORDS MOVED" if g["moved"] and g["known words"] in ("SAME VERDICTS", "NO VERDICT") else g["known words"]

    then_want = {"PASS/FAIL, rows only": "SAME VERDICTS"}  # what SEEDS-008 registered
    cases = [(what, then_want.get(what, want), D.judge("made up", a, 0, b, False)[0]) for what, a, b, want in T.PAIRS[:6]]
    for what, want, got in cases:
        print("%-26s expected %-16s got %s" % (what, want, got))
    zero = sum(g["0"]["class"] == "NOT RANDOM" for g in new.values())
    differ = [(name, n, then(name, n), new[name][str(n)]["class"]) for name in sorted(old) for n in SHIFTS if then(name, n) != new[name][str(n)]["class"]]
    lines = [new["note088"][str(n)]["moved lines"] for n in SHIFTS]
    print("shift 0: NOT RANDOM in %d of %d programs" % (zero, len(new)))
    print("ten shifts: the class of SEEDS-006 in %d of %d cases; others: %s" % (len(old) * len(SHIFTS) - len(differ), len(old) * len(SHIFTS), differ or "none"))
    print("note 088, moved lines at the ten shifts: %s, before: %s" % (lines, [len(old["note088"][str(n)]["moved"]) for n in SHIFTS]))
    held = {"X1": zero == len(new) == 40, "X2": all(want == got for _, want, got in cases), "X3": not differ and len(old) == 40, "X4": max(lines) <= 10}
    print()
    for k, v in held.items():
        print("%s  %s" % (k, "HELD" if v else "REFUTED"))
    print("VERDICT %d of 4 as registered (X5: --sabotage)" % sum(held.values()))
    digest = hashlib.sha256(json.dumps([held, cases, zero, differ, lines]).encode()).hexdigest()
    print("DIGEST %s" % digest)
    return 0 if digest == RECORDED else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
