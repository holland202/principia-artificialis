#!/usr/bin/env python3
"""SEEDS-009: does the tool ever call two texts the same whose claims differ? Registered in docs/SEEDS-009_PREREG.md. The controls are ChatGPT's (seeds/chatgpt/002).

  python experiments/seeds_009/pairs.py               every made-up pair; exit 0 only for the recorded outcome
  python experiments/seeds_009/pairs.py --sabotage    the reorder check of 26 December, morning, is put back; must exit 1
  python experiments/seeds_009/pairs.py --notes       runs notes 043 and 088 at ten shifts, the only programs whose class the repair could change

What a pair should be is known from the table {claim: answer} it was made from, never from the tool.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import collections
import hashlib
import itertools
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "experiments", "seeds_001"))
import new_seeds as T  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dropped_step as D  # noqa: E402  (the tool as it was then; the step is gone since SEEDS-010)

RECORDED = "cf1eb36735d25bc0b55f40b3a460957066d282cb2f0d81d66f45fb9f97a849f7"
SAME = ("SAME VERDICTS", "NOT RANDOM")
COUNTS, BINARY = ["VERDICT %d of 2" % n for n in range(3)], ["PASS", "FAIL"]


def text(table, order, split):
    return "".join("%s%s%s\n" % (name, "\n" if split else " ", table[name]) for name in order)


def tables(names, answers):
    return [dict(zip(names, a)) for a in itertools.product(answers, repeat=len(names))]


def pairs():
    """(family, record, output, do the claims have the same answers?, did rows change places?)"""
    three, two = ["U7", "NC12", "ABC3"], ["U7", "NC12"]
    for a, b in itertools.product(tables(three, BINARY), repeat=2):
        for order in itertools.permutations(three):
            yield "three names, PASS/FAIL, any order", text(a, three, False), text(b, order, False), a == b, list(order) != three
    for what, answers in (("counts", COUNTS), ("PASS/FAIL", BINARY)):
        for split in (False, True):
            for a, b in itertools.product(tables(two, answers), repeat=2):
                for order in (two, two[::-1]):
                    for tail in (False, True):  # two honest rows that change places beside it
                        yield ("two names, %s, %s%s" % (what, "answer on the next line" if split else "on one line", ", other rows move too" if tail else ""),
                               text(a, two, split) + ("B4 PASS\nB6 FAIL\n" if tail else ""), text(b, order, split) + ("B6 FAIL\nB4 PASS\n" if tail else ""),
                               a == b, tail or order != two)


def before(record, output):
    """only_rows() as it was at daf2ac9"""
    a, b, names = T.plain(record), T.plain(output), T.by_name(record)
    apart = [x for (x, u), (_, v) in zip(a, b) if u != v]
    rows = [sorted((u, T.WORDS.findall(x)) for x, u in side) for side in (a, b)]
    return rows[0] == rows[1] and all(T.WORDS.search(x) and T.NAME.search(x) and T.NAME.search(x)[0] in names for x in apart)


def notes():
    for name, path, args, record in T.programs(["043", "088"]):
        kinds = [D.judge(name, record, *T.run(n, path, args, ROOT)[:3])[0] for n in (1009, 31337, 271828, 524287, 999983, 40001, 40002, 40003, 40004, 40005)]
        print("%s: %s" % (name, dict(collections.Counter(kinds))))
    return 0


def main(argv):
    if argv == ["--notes"]:
        return notes()
    if argv not in ([], ["--sabotage"]):
        print(__doc__)
        return 2
    if argv:
        D.only_rows = before
    seen, hidden, asked, first = collections.defaultdict(collections.Counter), 0, collections.Counter(), None
    for family, record, output, equal, moved in pairs():
        kind = D.judge("made up", record, 0, output, False)[0]
        seen[family]["claims equal" if equal else "claims differ", kind] += 1
        if not equal and kind in SAME:
            hidden += 1
            first = first or (record, output)
        if equal and kind not in SAME:
            asked[family] += 1
    for family, counts in seen.items():
        print(family)
        for (truth, kind), n in sorted(counts.items()):
            print("   %-13s %-16s %d" % (truth, kind, n))
    inline = sum(n for family, n in asked.items() if "next line" not in family)
    print("claims differ, but called the same: %d%s" % (hidden, ", first: %r -> %r" % first if first else ""))
    print("claims equal and on one line, but a reader is asked: %d" % inline)
    held = {"Y1": hidden == 0, "Y2": inline == 0}
    print()
    for k, v in held.items():
        print("%s  %s" % (k, "HELD" if v else "REFUTED"))
    digest = hashlib.sha256(repr([(f, sorted(c.items())) for f, c in seen.items()]).encode()).hexdigest()
    print("DIGEST %s" % digest)
    return 0 if digest == RECORDED else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
