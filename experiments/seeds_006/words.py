#!/usr/bin/env python3
"""SEEDS-006: which words move with the random numbers, and did one of them hide a verdict? Registered in docs/SEEDS-006_PREREG.md.

  python experiments/seeds_006/words.py --run        runs 40 programs at 11 shifts (about 20 minutes) and stores every line whose words moved.
                                                     Saved after every shift; a shift that is stored is not run again. --run 0 1009 runs only these
  python experiments/seeds_006/words.py              judges the stored lines; exit 0 only for the recorded outcome
  python experiments/seeds_006/words.py --sabotage   the same with the comparison of words off; must exit 1

U3 rests on reading.json, which a person or a model fills in by reading the stored lines. Written by Claude (Anthropic, Opus 5.6). SELF-TESTED only.
"""
import concurrent.futures as cf
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "experiments", "seeds_001"))
import new_seeds as T  # noqa: E402

OUT = os.path.join(ROOT, "results", "seeds_006")
DUET, NEW = [1009, 31337, 271828, 524287, 999983], [40001, 40002, 40003, 40004, 40005]
KNOWN = ["note039", "note040", "note045", "note048", "note055", "note065", "note067"]
MADE_UP = "import numpy as np\nprint('P1 True')\nprint('P2', 'yes' if np.random.default_rng(5).random() < 0.5 else 'no')\n"
RECORDED = "20269038b6ad7fad84f66e6aa4555f28a9e18fd334409847b0660be6cfd9fadf"  # U6 is REFUTED and kept


def measure(shifts):
    todo, got, store = T.programs([]), {}, os.path.join(OUT, "moved.json")
    if os.path.exists(store):
        with open(store, encoding="utf-8") as f:
            got = json.load(f)
    for n in [n for n in shifts if not all(str(n) in got.get(p[0], {}) for p in todo)]:
        with cf.ThreadPoolExecutor(os.cpu_count() or 1) as ex:
            runs = list(ex.map(lambda p: T.run(n, p[1], p[2], ROOT), todo))
        for (name, _, _, record), (code, text, stopped, _) in zip(todo, runs):
            kind = T.classify(name, record, code, text, stopped)[0]
            lines = T.moved(record, text) if kind != "STOPPED" else []
            got.setdefault(name, {})[str(n)] = {"known words": kind, "exit": code, "moved": lines}
        os.makedirs(OUT, exist_ok=True)
        with open(store, "w", encoding="utf-8") as f:
            json.dump(got, f, indent=1, sort_keys=True, ensure_ascii=False)
        print("shift %d done" % n, file=sys.stderr, flush=True)


def made_up(judge):
    import tempfile
    folder = tempfile.mkdtemp(prefix="seeds_006_")
    path = os.path.join(folder, "p.py")
    with open(path, "w", encoding="utf-8") as f:
        f.write(MADE_UP)
    base = T.run(0, path, [], folder)[1]
    kinds = [judge("made up", base, *T.run(n, path, [], folder)[:3])[0] for n in range(1, 21)]
    return {k: kinds.count(k) for k in sorted(set(kinds))}


def main(argv):
    if argv[:1] == ["--run"]:
        measure([int(n) for n in argv[1:]] or [0] + DUET + NEW)
        if len(argv) > 1:
            return 0
    elif argv not in ([], ["--sabotage"]):
        print(__doc__)
        return 2
    if argv == ["--sabotage"]:
        T.moved = lambda record, text: []
    with open(os.path.join(OUT, "moved.json"), encoding="utf-8") as f:
        got = json.load(f)
    reading = {}
    if os.path.exists(os.path.join(OUT, "reading.json")):
        with open(os.path.join(OUT, "reading.json"), encoding="utf-8") as f:
            reading = json.load(f)

    def kind(name, n):
        g = got[name][str(n)]
        return "WORDS MOVED" if g["moved"] and g["known words"] in ("SAME VERDICTS", "NO VERDICT") else g["known words"]

    def those(what, shifts):
        return {name: k for name in sorted(got) if (k := sum(kind(name, n) == what for n in shifts))}

    zero = {name: kind(name, 0) for name in got}
    words, old, new = those("WORDS MOVED", DUET + NEW), those("VERDICT CHANGED", DUET), those("VERDICT CHANGED", NEW)
    print("programs: %d; NOT RANDOM at shift 0: %d" % (len(got), sum(k == "NOT RANDOM" for k in zero.values())))
    print("WORDS MOVED, shifts of 10: %s" % (words or "none"))
    print("VERDICT CHANGED at Duet's five: %s" % old)
    print("VERDICT CHANGED at the five new: %s" % new)
    print("STOPPED: %s" % (those("STOPPED", DUET + NEW) or "none"))
    for name in words:
        print("%s, hidden verdict: %s" % (name, reading.get(name, {}).get("hidden verdict", "NOT READ")))
    before, now = made_up(T.classify), made_up(T.judge)
    print("made-up program: old tool %s, new tool %s" % (before, now))
    held = {
        "U1": len(got) == 40 and set(zero.values()) == {"NOT RANDOM"},
        "U2": 2 <= len(words) <= 6,
        "U3": None if any(n not in reading for n in words) else not any(reading[n]["hidden verdict"] for n in words),
        "U4": sorted(old) == KNOWN,
        "U5": any(n not in KNOWN for n in new),
        "U6": before == {"SAME VERDICTS": 20} and "WORDS MOVED" in now,  # as registered
    }
    meant = "SAME VERDICTS" in before and "WORDS MOVED" not in before and now.get("WORDS MOVED") == before["SAME VERDICTS"]
    print("what U6 was meant to say (deviation, 2026-12-24): each time the old tool said SAME VERDICTS the new one says WORDS MOVED: %s" % ("yes" if meant else "NO"))
    print()
    for k, v in held.items():
        print("%s  %s" % (k, "NOT JUDGED" if v is None else "HELD" if v else "REFUTED"))
    print("VERDICT %d of 6 as registered (U7: --sabotage)" % sum(v is True for v in held.values()))
    digest = hashlib.sha256(json.dumps([held, meant, zero, words, old, new, before, now], sort_keys=True).encode()).hexdigest()
    print("DIGEST %s" % digest)
    return 0 if digest == RECORDED else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
