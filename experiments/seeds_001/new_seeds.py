#!/usr/bin/env python3
"""SEEDS-001: do the notes' verdicts survive other random numbers? Registered in docs/SEEDS-001_PREREG.md.

  python experiments/seeds_001/new_seeds.py --shift 0                 the control: every program must print its record
  python experiments/seeds_001/new_seeds.py --shift 1234 5678         the same programs with every seed moved by 1234, then by 5678
  python experiments/seeds_001/new_seeds.py --shift 1234 --only 053   one program
  python experiments/seeds_001/new_seeds.py --selftest                made-up programs whose answer is known

Each program runs in a process of its own. Programs that a program starts by itself are not reached.
Exit: 0 ran (with shift 0: every program printed its record) | 1 shift 0 did not reproduce a record, or the self-test failed | 2 wrong usage.
Needs numpy, scipy and matplotlib. Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import argparse
import concurrent.futures as cf
import difflib
import itertools
import os
import re
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
# the longer form comes first: NOT AS REGISTERED holds AS REGISTERED. The last part is the count in "VERDICT 9 of 10" or "VERDICT: 6/6" (SEEDS-003)
WORDS = re.compile(r"\b(NOT AS REGISTERED|NOT as registered|AS REGISTERED|as registered|NOT SUPPORTED|SUPPORTED|HOLDS|FAILS|CONTESTED"
                   r"|True|False|HELD|REFUTED|CONFIRMED|PASS|FAIL|(?<=VERDICT )\d+ of \d+|(?<=VERDICT: )\d+/\d+)\b")
SKIP_LINE = re.compile(r"digest|recorded", re.I)
NAME = re.compile(r"(?<![A-Za-z0-9])[A-Z]{1,3}\d+")  # a claim: P2, NC1, U6 (SEEDS-008)
NUMBER = re.compile(r"(?P<name>(?<![A-Za-z0-9])[A-Z]{1,3}\d+)|(?:(?<![\w)\]])[-+])?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")
SLOT = "\0"  # stands for a number; no program prints it (SEEDS-011)
LIMIT = 600


def shifted(seed, n):
    """The seed moved by n: a whole number, the first of a list, or a text."""
    if seed is None or n == 0 or isinstance(seed, bool):
        return seed
    if isinstance(seed, str):
        return "%s/%d" % (seed, n)
    if isinstance(seed, (list, tuple)):
        return type(seed)([shifted(seed[0], n)] + list(seed[1:])) if seed else seed
    if hasattr(seed, "__index__"):
        return seed.__index__() + n
    return seed


def child(n, path, args):
    """Runs one program with every seed moved by n."""
    import random
    import runpy
    import numpy as np
    rng, state, seed_np, seed_py, Random = np.random.default_rng, np.random.RandomState, np.random.seed, random.seed, random.Random

    class MovedRandom(Random):
        def seed(self, a=None, *rest):  # called by __init__ too, so this one place is enough
            Random.seed(self, shifted(a, n), *rest)

    class MovedState(state):
        def __init__(self, seed=None, *rest):
            state.__init__(self, shifted(seed, n), *rest)

    np.random.default_rng = lambda seed=None: rng(shifted(seed, n))
    np.random.RandomState = MovedState
    np.random.seed = lambda seed=None: seed_np(shifted(seed, n))
    random.seed = lambda a=None, *rest: seed_py(shifted(a, n), *rest)
    random.Random = MovedRandom
    sys.argv = [path] + args
    sys.path[0] = os.path.dirname(os.path.abspath(path))
    runpy.run_path(path, run_name="__main__")


def run(n, path, args, cwd, limit=LIMIT):
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    try:
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--child", str(n), path] + args, cwd=cwd, env=env,
                           capture_output=True, encoding="utf-8", errors="replace", timeout=limit)
        return p.returncode, p.stdout, "Traceback" in p.stderr, p.stderr
    except subprocess.TimeoutExpired:
        return "timeout", "", True, ""


def hits(line):
    """The verdict words on a line. The spaces are made even first, so that a count is read whatever the width of its column."""
    return WORDS.findall(" ".join(line.split()))


def words(text):
    return [(line.strip(), hits(line)) for line in text.splitlines() if not SKIP_LINE.search(line) and hits(line)]


def classify(name, record, code, text, stopped):
    """(class, what to show)"""
    import check_reference_outputs as C
    if stopped:
        return "STOPPED", "exit %s" % code
    if C.compare(record, text, C.LOOSE.get(name, 0)) is None:
        return "NOT RANDOM", ""
    a, b = words(record), words(text)
    if not a and not b:
        return "NO VERDICT", ""
    if [w for _, w in a] == [w for _, w in b]:
        return "SAME VERDICTS", ""
    for (x, u), (y, v) in zip(a, b):
        if u != v:
            return "VERDICT CHANGED", "record: %s\n%sshifted: %s" % (x[:150], " " * 10, y[:150])
    return "VERDICT CHANGED", "%d lines with a verdict in the record, %d now" % (len(a), len(b))


def slot(m):
    """A claim's name stays. A number becomes a slot, glued to a letter that touches it: PASS1 is not PASS 1."""
    if m["name"]:
        return m["name"]
    before, after = m.string[:m.start()][-1:], m.string[m.end():][:1]
    return "%s%s%s" % ("" if before.isalpha() or before == "_" else " ", SLOT, "" if after.isalpha() or after == "_" else " ")


def plain(text):
    """The lines with slots for their numbers: (line, what is left of it)"""
    return [(line.strip(), " ".join(NUMBER.sub(slot, line).split())) for line in text.splitlines() if not SKIP_LINE.search(line)]


def keys(text):
    """Everything that is compared on each line: its text with slots, and its verdict words"""
    return [(rest, hits(line)) for line, rest in plain(text)]


def moved(record, text):
    """Every line whose words differ from the record, as (record, now). No list of words is used (SEEDS-006)."""
    a, b, out = plain(record), plain(text), []
    for kind, i, j, k, m in difflib.SequenceMatcher(None, [u for _, u in a], [v for _, v in b], autojunk=False).get_opcodes():
        if kind != "equal":
            out += itertools.zip_longest([x for x, _ in a[i:j]], [y for y, _ in b[k:m]], fillvalue="(no such line)")
    return [tuple(pair) for pair in out]


def by_name(text):
    """{a claim's name: its verdict words}, for names that stand on exactly one verdict line"""
    found = [(NAME.search(line), w) for line, w in words(text)]
    names = [m[0] for m, _ in found if m]
    return {m[0]: w for m, w in found if m and names.count(m[0]) == 1}


def compared(name, record, code, text, stopped):
    """classify(), and three more questions. SAME VERDICTS and NO VERDICT are only said if keys() are equal, line by line (SEEDS-011).
    Rows that changed places are never called the same: a row can move to a section where it means something else (SEEDS-010)."""
    kind, show = classify(name, record, code, text, stopped)
    if kind == "SAME VERDICTS":
        a, b = by_name(record), by_name(text)
        for claim in a:
            if claim in b and a[claim] != b[claim]:
                return "VERDICT CHANGED", "%s: %s in the record, %s now, on another line" % (claim, " ".join(a[claim]), " ".join(b[claim]))
    lines = moved(record, text) if kind in ("SAME VERDICTS", "NO VERDICT") else []
    if lines:
        return "WORDS MOVED", "record: %s\n%sshifted: %s\n%s%d such line(s). Read them: is one of them a verdict?" % (
            lines[0][0][:150], " " * 10, lines[0][1][:150], " " * 10, len(lines))
    if kind in ("SAME VERDICTS", "NO VERDICT") and keys(record) != keys(text):
        rows = itertools.zip_longest(plain(record), plain(text), keys(record), keys(text), fillvalue=("(no such line)",))
        x, y = next((x, y) for x, y, u, v in rows if u != v)
        return "VERDICT CHANGED", "record: %s\n%sshifted: %s" % (x[0][:150], " " * 10, y[0][:150])
    return kind, show


LABEL = {"SAME VERDICTS": "NO CHANGE SEEN"}


def judge(name, record, code, text, stopped):
    """compared(), in the words that the tool may use. Since 2026-12-27 it does not say SAME VERDICTS any more: five reviews each found a changed
    verdict that passed (fallback registered in SEEDS-011). NO CHANGE SEEN is a filter for a reader and no guarantee."""
    kind, show = compared(name, record, code, text, stopped)
    return LABEL.get(kind, kind), show


def programs(only):
    import check_reference_outputs as C
    records = C.load(os.path.join(ROOT, "results", "reference_outputs"))
    names = [n for n in C.names(ROOT) if n not in C.SKIP and (not only or n[4:] in only)]
    return [(n, os.path.join("scripts", n + "_reference.py"), C.ARGS.get(n, []), records.get(n, "")) for n in names]


def study(shifts, only, jobs):
    todo, table, good, codes = programs(only), {}, True, {}
    if not todo:
        print("no such program")
        return 2
    for n in shifts:
        t = time.time()
        with cf.ThreadPoolExecutor(jobs) as ex:
            got = list(ex.map(lambda p: run(n, p[1], p[2], ROOT), todo))
        print("\n=== shift %d (%d programs, %.0f s)" % (n, len(todo), time.time() - t))
        for (name, _, _, record), (code, text, stopped, err) in zip(todo, got):
            kind, show = judge(name, record, code, text, stopped)
            table.setdefault(name, []).append(kind)
            codes.setdefault(name, []).append(code)
            print("%s  %-15s exit %s%s" % (name, kind, code, "\n          " + show if show else ""))
            good &= n != 0 or kind == "NOT RANDOM"
            if n == 0 and kind != "NOT RANDOM" and err.strip():
                print("          its error output: %s" % " / ".join(err.split("\n")[:3])[:300])
        sys.stdout.flush()
    if 0 in shifts:
        print("\nControl, shift 0: %s" % ("every program printed its record" if good else "NOT every program printed its record. The rest means nothing until that is explained"))
    real = [i for i, n in enumerate(shifts) if n != 0]
    if real:
        moved = [n for n, k in table.items() if any(k[i] != "NOT RANDOM" for i in real)]
        changed = {n: sum(k[i] == "VERDICT CHANGED" for i in real) for n, k in table.items()}
        print("\nOver %d shift(s): %d of %d programs print something else; a verdict changed in %d: %s" % (
            len(real), len(moved), len(table), sum(c > 0 for c in changed.values()),
            ", ".join("%s (%d of %d)" % (n, c, len(real)) for n, c in changed.items() if c) or "none"))
        blind = [n for n, k in table.items() if any(k[i] == "NO VERDICT" for i in real)]
        print("print other numbers and no verdict that this tool can read, read them: %s" % (", ".join(blind) or "none"))
        unsure = [n for n, k in table.items() if any(k[i] == "WORDS MOVED" for i in real)]
        print("words moved that this tool does not know as a verdict, read them: %s" % (", ".join(unsure) or "none"))
        print("NO CHANGE SEEN is a filter for a reader and no guarantee. What it misses stands in docs/SEEDS-011_RESULTS.md")
        if 0 in shifts:
            quiet = [n for n, c in codes.items() if any(c[i] != c[shifts.index(0)] and table[n][i] not in ("VERDICT CHANGED", "STOPPED") for i in real)]
            print("another exit code than at shift 0 although no verdict changed: %s" % (", ".join(quiet) or "none"))
        print("never changed: %s" % " ".join(n[4:] for n in table if n not in moved))
    return 0 if good else 1


MADE_UP = {
    "a coin toss": "import numpy as np\nprint('P1 ->', bool(np.random.default_rng(5).random() < 0.5))\n",
    "a wide margin": "import numpy as np\nx = np.random.default_rng(5).normal(size=1000).mean()\nprint('mean %.6f' % x)\nprint('P1 ->', bool(abs(x) < 1))\n",
    "a coin toss in the words of notes 064 and 065": "import numpy as np\nprint('AS REGISTERED' if np.random.default_rng(5).random() < 0.5 else 'NOT AS REGISTERED', ' P1')\n",
    "a coin toss that only the count shows": "import numpy as np\nprint('VERDICT  %d of 10 as registered' % (9 + int(np.random.default_rng(5).random() < 0.5)))\n",
    "a known verdict that stays and one in unknown words": "import numpy as np\nprint('P1 True')\nprint('P2', 'yes' if np.random.default_rng(5).random() < 0.5 else 'no')\n",
    "only a verdict in unknown words": "import numpy as np\nprint('P2', 'yes' if np.random.default_rng(5).random() < 0.5 else 'no')\n",
    "a line that comes": "import numpy as np\nx = np.random.default_rng(5).random()\nprint('P1 True %.9f' % x)\nif x < 0.5: print('warning')\n",
    "a line that goes": "import numpy as np\nx = np.random.default_rng(5).random()\nprint('P1 True %.9f' % x)\nif x >= 0.5: print('warning')\n",
    "a verdict that stays while a number moves": "import numpy as np\nprint('P1 -> True, %.9f' % np.random.default_rng(5).random())\n",
    "no random numbers": "print('P1 -> True')\n",
    "a crash": "import numpy as np\nr = np.random.default_rng(5)\nprint('P1 -> True')\nif r.bit_generator.state['state']['state'] != 0x%x: raise ValueError('other seed')\n",
    "numpy.random.default_rng": "import numpy as np\nprint('%.9f' % np.random.default_rng(5).random())\n",
    "from numpy.random import default_rng": "from numpy.random import default_rng\nprint('%.9f' % default_rng([5, 3]).random())\n",
    "numpy.random.seed": "import numpy as np\nnp.random.seed(5)\nprint('%.9f' % np.random.rand())\n",
    "numpy.random.RandomState": "import numpy as np\nprint('%.9f' % np.random.RandomState(5).rand())\n",
    "random.seed": "import random\nrandom.seed(5)\nprint('%.9f' % random.random())\n",
    "random.Random": "import random\nprint('%.9f' % random.Random('five').random())\n",
}


# (what, record, output, class). Those with yes/no and PASS/FAIL are ChatGPT's (seeds/chatgpt/001 on #277), open, not blind
PAIRS = [
    ("yes/no, fixed flip", "P1 True\nP2 yes\nP3 no\n", "P1 True\nP2 no\nP3 yes\n", "WORDS MOVED"),
    ("yes/no, names swapped", "P1 True\nP2 yes\nP3 no\n", "P1 True\nP3 yes\nP2 no\n", "WORDS MOVED"),
    ("yes/no, rows only", "P1 True\nP2 yes\nP3 no\n", "P1 True\nP3 no\nP2 yes\n", "WORDS MOVED"),
    ("PASS/FAIL, fixed flip", "P1 True\nP2 PASS\nP3 FAIL\n", "P1 True\nP2 FAIL\nP3 PASS\n", "VERDICT CHANGED"),
    ("PASS/FAIL, names swapped", "P1 True\nP2 PASS\nP3 FAIL\n", "P1 True\nP3 PASS\nP2 FAIL\n", "VERDICT CHANGED"),
    ("PASS/FAIL, rows only", "P1 True\nP2 PASS\nP3 FAIL\n", "P1 True\nP3 FAIL\nP2 PASS\n", "VERDICT CHANGED"),
    ("rows only, and one number moved", "P2 PASS 0.5\nP3 FAIL 0.7\n", "P3 FAIL 0.6\nP2 PASS 0.5\n", "VERDICT CHANGED"),
    ("the name on a line above its verdict", "P2\nPASS\nP3\nFAIL\n", "P3\nPASS\nP2\nFAIL\n", "WORDS MOVED"),
    ("rows moved, and the count changed", "P2 PASS\nP3 FAIL\nVERDICT 1 of 2\n", "P3 FAIL\nP2 PASS\nVERDICT 2 of 2\n", "VERDICT CHANGED"),
    ("headings stay, the counts below them trade places", "U7\nVERDICT 2 of 2\nNC12\nVERDICT 1 of 2\n", "U7\nVERDICT 1 of 2\nNC12\nVERDICT 2 of 2\n", "VERDICT CHANGED"),
    ("the same, and two honest rows move beside it", "U7\nVERDICT 2 of 2\nNC12\nVERDICT 1 of 2\nB4 PASS\nB6 FAIL\n",
     "U7\nVERDICT 1 of 2\nNC12\nVERDICT 2 of 2\nB6 FAIL\nB4 PASS\n", "VERDICT CHANGED"),
    ("rows with the same verdict change places", "U7 PASS\nNC12 PASS\n", "NC12 PASS\nU7 PASS\n", "WORDS MOVED"),
    ("one name on two lines, the words in the same order", "P2 a PASS\nP2 b FAIL\nleft PASS\n", "P2 b PASS\nleft FAIL\nP2 a PASS\n", "WORDS MOVED"),
    ("two names on each row", "T9 P2 PASS\nT9 P3 FAIL\n", "T9 P3 PASS\nT9 P2 FAIL\n", "WORDS MOVED"),
    ("two names on each row, rows only", "P2 P3 PASS\nP4 P5 FAIL\n", "P4 P5 FAIL\nP2 P3 PASS\n", "VERDICT CHANGED"),
    ("a row's name also stands in a heading", "P2 and P3\nP2 PASS\nP3 FAIL\n", "P2 and P3\nP3 FAIL\nP2 PASS\n", "VERDICT CHANGED"),
    ("two rows trade their sections", "TRAINING ONLY\nP101 PASS\nVALIDATION ONLY\nP201 FAIL\n", "TRAINING ONLY\nP201 FAIL\nVALIDATION ONLY\nP101 PASS\n", "VERDICT CHANGED"),
    ("two rows with the same verdict trade their sections", "TRAINING ONLY\nP101 PASS\nVALIDATION ONLY\nP201 PASS\n",
     "TRAINING ONLY\nP201 PASS\nVALIDATION ONLY\nP101 PASS\n", "WORDS MOVED"),
    ("only a number moved", "P2 PASS 0.5\nP3 FAIL 0.7\n", "P2 PASS 0.4\nP3 FAIL 0.6\n", "NO CHANGE SEEN"),
    ("two counts swap, with other spacing", "P1 VERDICT 1 of 2\nP2 VERDICT   0 of 2\n", "P1 VERDICT   0 of 2\nP2 VERDICT 1 of 2\n", "VERDICT CHANGED"),
    ("a count and half a count swap", "P1 VERDICT 1 of 2\nP2 VERDICT 1.5 of 2\n", "P1 VERDICT 1.5 of 2\nP2 VERDICT 1 of 2\n", "VERDICT CHANGED"),
    ("the only count changes, after a tab", "VERDICT\t1 of 2\n", "VERDICT\t0 of 2\n", "VERDICT CHANGED"),
    ("PASS 1 and PASS2 swap", "P1 PASS 1\nP2 PASS2\n", "P1 PASS1\nP2 PASS 2\n", "WORDS MOVED"),
    ("a number that touches the letter after it", "P1 PASS\n3 x\n", "P1 PASS\n4x\n", "WORDS MOVED"),
    ("a # becomes a number", "P1 PASS 0.4\ncell #\n", "P1 PASS 0.5\ncell 7\n", "WORDS MOVED"),
    ("plus becomes minus", "P1 PASS\nrule: x=1+2\n", "P1 PASS\nrule: x=1-2\n", "WORDS MOVED"),
    ("a wider column", "P1 PASS x= 9.5\n", "P1 PASS x=10.5\n", "NO CHANGE SEEN"),
    ("another sign", "P1 PASS x= 0.5\n", "P1 PASS x=-0.5\n", "NO CHANGE SEEN"),
    ("KNOWN MISS: plus and minus trade places after a bar", "x=3\n|x|+2: PASS\n|x|-2: FAIL\n", "x=3\n|x|-2: PASS\n|x|+2: FAIL\n", "NO CHANGE SEEN"),
    ("KNOWN MISS: a claim's name with more than three letters", "TEST1 PASS\nTEST2 FAIL\n", "TEST2 PASS\nTEST1 FAIL\n", "NO CHANGE SEEN"),
    ("rows without a name", "left PASS\nright FAIL\n", "right FAIL\nleft PASS\n", "VERDICT CHANGED"),
    ("one name on two lines", "P2 a PASS\nP2 b FAIL\n", "P2 b FAIL\nP2 a PASS\n", "VERDICT CHANGED"),
    ("rows moved, and an unknown word flipped", "P2 PASS\nP3 FAIL\nP4 yes\n", "P3 FAIL\nP2 PASS\nP4 no\n", "VERDICT CHANGED"),
    ("two names on one line swapped", "P1 True 0.1\nP2 yes, P3 no\n", "P1 True 0.2\nP3 yes, P2 no\n", "WORDS MOVED"),
]


def selftest(shifts=range(1, 21)):
    import numpy as np
    wrong, folder = [], tempfile.mkdtemp(prefix="seeds_")
    for i, (what, source) in enumerate(MADE_UP.items()):
        path = os.path.join(folder, "p%d.py" % i)
        with open(path, "w", encoding="utf-8") as f:
            f.write(source.replace("0x%x", hex(np.random.default_rng(5).bit_generator.state["state"]["state"])))
        plain = subprocess.run([sys.executable, path], capture_output=True, encoding="utf-8")
        zero = run(0, path, [], folder)
        kinds = [judge("made up", plain.stdout, *run(n, path, [], folder)[:3])[0] for n in shifts]
        first = {"a coin toss": "VERDICT CHANGED" in kinds and "NO CHANGE SEEN" not in kinds, "a wide margin": set(kinds) == {"NO CHANGE SEEN"},
                 "a coin toss in the words of notes 064 and 065": "VERDICT CHANGED" in kinds, "a coin toss that only the count shows": "VERDICT CHANGED" in kinds,
                 "a verdict that stays while a number moves": set(kinds) == {"NO CHANGE SEEN"},
                 "a known verdict that stays and one in unknown words": set(kinds) == {"WORDS MOVED", "NOT RANDOM"},
                 "only a verdict in unknown words": set(kinds) == {"WORDS MOVED", "NOT RANDOM"},
                 "a line that comes": set(kinds) == {"WORDS MOVED", "NO CHANGE SEEN"}, "a line that goes": set(kinds) == {"WORDS MOVED", "NO CHANGE SEEN"},
                 "no random numbers": set(kinds) == {"NOT RANDOM"}, "a crash": set(kinds) == {"STOPPED"}}.get(what, set(kinds) == {"NO VERDICT"})
        good = first and zero[:2] == (0, plain.stdout) and plain.returncode == 0
        print("  %s %s: %s" % ("ok   " if good else "WRONG", what, ", ".join("%s %d" % (k, kinds.count(k)) for k in sorted(set(kinds)))))
        wrong += [] if good else [what]
    # a shift of 7 must do exactly what a seed 7 higher does
    pair = [os.path.join(folder, "seed%d.py" % seed) for seed in (5, 12)]
    for path, seed in zip(pair, (5, 12)):
        with open(path, "w", encoding="utf-8") as f:
            f.write("import random\nimport numpy as np\nprint(random.Random(%d).random(), np.random.default_rng([%d, 3]).random())\n" % (seed, seed))
    exact = run(7, pair[0], [], folder)[1] == run(0, pair[1], [], folder)[1] != run(0, pair[0], [], folder)[1]
    print("  %s seed 5 with shift 7 is seed 12" % ("ok   " if exact else "WRONG"))
    wrong += [] if exact else ["the size of the shift"]
    for what, record, output, want in PAIRS:
        got = judge("made up", record, 0, output, False)[0]
        print("  %s %s: %s" % ("ok   " if got == want else "WRONG", what, got))
        wrong += [] if got == want else [what]
    long = "".join("line %s\n" % c for c in "abcdefgh")
    aligned = moved(long, "new\n" + long) == [("(no such line)", "new")]
    print("  %s one added line moves one line" % ("ok   " if aligned else "WRONG"))
    wrong += [] if aligned else ["aligned lines"]
    total = len(MADE_UP) + len(PAIRS) + 2
    print("SELFTEST %s: %d of %d" % ("FAIL" if wrong else "PASS", total - len(wrong), total))
    return 1 if wrong else 0


def main(argv):
    if argv[:1] == ["--child"]:
        child(int(argv[1]), argv[2], argv[3:])
        return 0
    if argv == ["--selftest"]:
        return selftest()
    ap = argparse.ArgumentParser(description="SEEDS-001")
    ap.add_argument("--shift", type=int, nargs="+", required=True)
    ap.add_argument("--only", nargs="+", default=[])
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    a = ap.parse_args(argv)
    if min(a.shift) < 0:
        ap.error("a shift is 0 or more: a seed cannot be negative")
    return study(a.shift, a.only, a.jobs)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
