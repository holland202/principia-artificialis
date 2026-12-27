#!/usr/bin/env python3
"""SEEDS-001: broken copies of new_seeds.py, each written to a scratch folder; its self-test must catch every one. Exit 0 all caught, 1 any survives."""
import concurrent.futures as cf
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "new_seeds.py"), encoding="utf-8").read()
ROOT_LINE = "ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))"
COPIES = [
    ("default_rng is not moved", "np.random.default_rng = lambda seed=None: rng(shifted(seed, n))", "pass"),
    ("RandomState is not moved", "np.random.RandomState = MovedState", "pass"),
    ("numpy.random.seed is not moved", "np.random.seed = lambda seed=None: seed_np(shifted(seed, n))", "pass"),
    ("random.seed is not moved", "random.seed = lambda a=None, *rest: seed_py(shifted(a, n), *rest)", "pass"),
    ("random.Random is not moved", "random.Random = MovedRandom", "pass"),
    ("a list of numbers is not moved", "[shifted(seed[0], n)] + list(seed[1:])", "list(seed)"),
    ("a text is not moved", 'return "%s/%d" % (seed, n)', "return seed"),
    ("the seed moves by one too many", "return seed.__index__() + n", "return seed.__index__() + n + 1"),
    ("a crash is not noticed", "    if stopped:\n", "    if False:\n"),
    ("a changed verdict is not noticed", 'return "VERDICT CHANGED", "record: %s\\n%sshifted: %s" % (x[:150]', 'return "SAME VERDICTS", "record: %s\\n%sshifted: %s" % (x[:150]'),
    ("every other number counts as a changed verdict", "if [w for _, w in a] == [w for _, w in b]:", "if text == record:"),
    ("the words of notes 064 and 065 are not known", "NOT AS REGISTERED|NOT as registered|AS REGISTERED|as registered|", ""),
    ("NOT AS REGISTERED is read as AS REGISTERED", "NOT AS REGISTERED|NOT as registered|", ""),
    ("the count of verdicts is not read", "|(?<=VERDICT )\\d+ of \\d+", ""),
    ("no verdict counts as the same verdict", 'return "NO VERDICT", ""', 'return "SAME VERDICTS", ""'),
    ("a changed number counts as not random", "if C.compare(record, text, C.LOOSE.get(name, 0)) is None:", "if words(record) == words(text):"),
    ("words that moved are not noticed", "    if lines:\n", "    if False:\n"),
    ("words that moved are noticed only without a known verdict", 'if kind in ("SAME VERDICTS", "NO VERDICT") else []', 'if kind == "NO VERDICT" else []'),
    ("words that moved are noticed only beside a known verdict", 'if kind in ("SAME VERDICTS", "NO VERDICT") else []', 'if kind == "SAME VERDICTS" else []'),
    ("a number that moved counts as a word", '" ".join(NUMBER.sub(slot, line).split())', "line"),
    ("a line that is gone or new is not noticed", 'if kind != "equal":', 'if kind == "replace":'),
    ("lines are not aligned", "in difflib.SequenceMatcher(None, [u for _, u in a], [v for _, v in b], autojunk=False).get_opcodes():", "in [('replace', 0, len(a), 0, len(b))]:"),
    ("a claim's name loses its number", '    if m["name"]:\n        return m["name"]\n', ""),
    ("verdicts are not compared by name", "if claim in b and a[claim] != b[claim]:", "if False:"),
    ("a name on two lines counts as one claim", "if m and names.count(m[0]) == 1}", "if m}"),
    ("rows in another order count as the same", '[tuple(pair) for pair in out]', '[] if sorted(a, key=lambda p: p[1]) == sorted(b, key=lambda p: p[1]) or sorted(u for _, u in a) == sorted(v for _, v in b) else [tuple(pair) for pair in out]'),
    ("a changed verdict is taken back when the rows are the same", 'lines = moved(record, text) if kind in',
     'if kind == "VERDICT CHANGED" and sorted(u for _, u in plain(record)) == sorted(v for _, v in plain(text)): return "SAME VERDICTS", ""\n    lines = moved(record, text) if kind in'),
    ("a count is only read after one space", 'return WORDS.findall(" ".join(line.split()))', "return WORDS.findall(line)"),
    ("nobody asks on which line a verdict stood", 'if kind in ("SAME VERDICTS", "NO VERDICT") and keys(record) != keys(text):', "if False:"),
    ("a slot looks like a printed #", 'SLOT = "\\0"', 'SLOT = "#"'),
    ("a sign always belongs to the number", "(?:(?<![\\w)\\]])[-+])?", "[-+]?"),
    ("no sign belongs to a number", "(?:(?<![\\w)\\]])[-+])?", ""),
    ("a slot is never glued to the letter before it", '"" if before.isalpha() or before == "_" else " "', '" "'),
    ("a slot is never glued to the letter after it", '"" if after.isalpha() or after == "_" else " "', '" "'),
    ("a slot is always glued", '"" if before.isalpha() or before == "_" else " "', '""'),
    ("the tool promises sameness again", 'LABEL = {"SAME VERDICTS": "NO CHANGE SEEN"}', "LABEL = {}"),
]


def caught(source, folder, i):
    path = os.path.join(folder, "copy%d.py" % i)
    with open(path, "w", encoding="utf-8") as f:
        f.write(source.replace(ROOT_LINE, "ROOT = %r" % os.path.dirname(os.path.dirname(HERE))))
    p = subprocess.run([sys.executable, path, "--selftest"], capture_output=True, encoding="utf-8")
    return p.returncode != 0, "SELFTEST" in p.stdout


def main():
    assert SRC.count(ROOT_LINE) == 1
    folder, alive = tempfile.mkdtemp(prefix="seeds_copies_"), []
    if caught(SRC, folder, 0) != (False, True):
        print("the honest tool fails its own self-test, so nothing below would mean anything")
        return 1
    for what, old, _ in COPIES:
        assert SRC.count(old) == 1, what
    with cf.ThreadPoolExecutor(os.cpu_count() or 1) as ex:
        got = list(ex.map(lambda c: caught(SRC.replace(c[1][1], c[1][2]), folder, c[0]), enumerate(COPIES, 1)))
    for (what, _, _), (bad, finished) in zip(COPIES, got):
        good = bad and finished  # a copy that only crashes the self-test is not caught by it
        print("  %s %s" % ("caught  " if good else "SURVIVES", what))
        alive += [] if good else [what]
    print("%d of %d broken copies caught" % (len(COPIES) - len(alive), len(COPIES)))
    return 1 if alive else 0


if __name__ == "__main__":
    sys.exit(main())
