#!/usr/bin/env python3
"""check_reference_outputs.py - did any reference script print something else than its record?

CI used to run every scripts/noteNNN_reference.py and look at the exit code only, so a changed result stayed green
(docs/REFPIN-001_RESULTS.md). This compares each output with results/reference_outputs/noteNNN.txt.

  python scripts/check_reference_outputs.py                 run all scripts, compare
  python scripts/check_reference_outputs.py --from DIR      compare DIR/noteNNN.txt, already captured, one file per script
  python scripts/check_reference_outputs.py --write 053     run note053 and replace its record (then read the diff)
  python scripts/check_reference_outputs.py --selftest      planted cases; --sabotage: comparison off, must exit 1

The rule: exit code 0; same number of lines; same text around the numbers; equal numbers. Two numbers below 1e-12 in size are both rounding noise
and count as equal. A script named in LOOSE may differ by more, for the reason given there. "python X.Y.Z" is read as "python <version>".
On a kind of processor nobody has tried, a last digit may differ although nothing is wrong: look, then decide.
A record says that an output has not changed. It does not say that the output is right.
Exit: 0 all match | 1 something differs, is missing or crashed | 2 wrong usage. Stdlib only.
"""
import os
import re
import subprocess
import sys
from decimal import Decimal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGS = {"note060": ["--selftest"], "note061": ["."]}  # the same arguments CI passes
SKIP = {"note058": "it scans live repositories, so its output is not a fixed result"}
LOOSE = {"note055": Decimal("0.02")}  # it trains a network: its losses moved by 0.6% between two processors, its verdicts did not
NOISE = Decimal("1e-12")
VERSION = re.compile(r"\bpython \d+\.\d+\.\d+(?:(?:a|b|rc)\d+)?\+?(?![\w.])", re.I)
NUM = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?(?![\w])(?!\.\d)")


def same_number(a, b, share=Decimal(0)):
    if a == b:
        return True
    if "." not in a or "." not in b:
        return False
    da, db = Decimal(a), Decimal(b)
    size = max(abs(da), abs(db))
    return size < NOISE or abs(da - db) <= share * size


def compare(record, output, share=Decimal(0)):
    """The first difference as text, or None when the output matches."""
    a, b = (VERSION.sub("python <version>", t).splitlines() for t in (record, output))
    if not b:
        return "the output is empty"
    for i, (x, y) in enumerate(zip(a, b), 1):
        text_same = NUM.sub("#", x) == NUM.sub("#", y)
        if not (text_same and all(same_number(p, q, share) for p, q in zip(NUM.findall(x), NUM.findall(y)))):
            return f"line {i}\n    record: {x.strip()[:160]}\n    output: {y.strip()[:160]}"
    if len(a) != len(b):
        return f"{len(a)} lines in the record, {len(b)} in the output"
    return None


def judge(scripts, records, outputs):
    """scripts: names. records: name -> text. outputs: name -> (exit code, text). Returns a list of (name, problem)."""
    bad = []
    for n in sorted(set(scripts) - set(SKIP)):
        if n not in records:
            bad.append((n, f"no record; make one with --write {n[4:]} and read it"))
        elif n not in outputs:
            bad.append((n, "no output was captured"))
        elif outputs[n][0] != 0:
            bad.append((n, f"exit code {outputs[n][0]}"))
        else:
            d = compare(records[n], outputs[n][1], LOOSE.get(n, Decimal(0)))
            if d:
                bad.append((n, d))
    bad += [(n, "a record without a script") for n in sorted(set(records) - set(scripts))]
    if not scripts:
        bad.append(("-", "no reference scripts found"))
    return bad


def names(root):
    return [f[:-len("_reference.py")] for f in sorted(os.listdir(os.path.join(root, "scripts")))
            if re.fullmatch(r"note\d+_reference\.py", f)]


def load(folder):
    if not os.path.isdir(folder):
        return {}
    return {f[:-4]: open(os.path.join(folder, f), encoding="utf-8").read()
            for f in sorted(os.listdir(folder)) if f.endswith(".txt")}


def run(name, root):
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, f"scripts/{name}_reference.py"] + ARGS.get(name, []), cwd=root, env=env,
                       stdout=subprocess.PIPE, encoding="utf-8")
    return p.returncode, p.stdout


GOOD = "note x | python 3.13.18 | n=600\nmse 0.925014 at 9.944986e-04\nP1 -> True\n"
# name, scripts, records, outputs, should it be reported
CASES = [
    ("identical", ["note001"], {"note001": GOOD}, {"note001": (0, GOOD)}, False),
    ("another Python version", ["note001"], {"note001": GOOD}, {"note001": (0, GOOD.replace("3.13.18", "3.11.9"))}, False),
    ("a release candidate of Python", ["note001"], {"note001": GOOD}, {"note001": (0, GOOD.replace("3.13.18", "3.15.0rc2+"))}, False),
    ("a verdict glued to the Python version", ["note001"], {"note001": "python 3.13.18;P1=True\n"}, {"note001": (0, "python 3.13.18;P1=False\n")}, True),
    ("a last digit that moved by one", ["note001"], {"note001": GOOD}, {"note001": (0, GOOD.replace("4986e", "4985e"))}, True),
    ("a version that moved by 0.01", ["note001"], {"note001": "librarian 1.13\n"}, {"note001": (0, "librarian 1.14\n")}, True),
    ("0.05 that became 0.06", ["note001"], {"note001": "p = 0.05\n"}, {"note001": (0, "p = 0.06\n")}, True),
    ("rounding noise", ["note001"], {"note001": "err 3.3e-16\n"}, {"note001": (0, "err 0.0e+00\n")}, False),
    ("small, but not noise", ["note001"], {"note001": "err 3.3e-11\n"}, {"note001": (0, "err 0.0e+00\n")}, True),
    ("a zero that became 0.09", ["note001"], {"note001": "err 0.0e+00\n"}, {"note001": (0, "err 9.0e-02\n")}, True),
    ("1% in note055", ["note055"], {"note055": GOOD}, {"note055": (0, GOOD.replace("0.925014", "0.934"))}, False),
    ("3% in note055", ["note055"], {"note055": GOOD}, {"note055": (0, GOOD.replace("0.925014", "0.953"))}, True),
    ("an integer in note055", ["note055"], {"note055": GOOD}, {"note055": (0, GOOD.replace("600", "601"))}, True),
    ("a verdict word in note055", ["note055"], {"note055": GOOD}, {"note055": (0, GOOD.replace("True", "False"))}, True),
    ("1% in another script", ["note001"], {"note001": GOOD}, {"note001": (0, GOOD.replace("0.925014", "0.934"))}, True),
    ("a changed number", ["note001"], {"note001": GOOD}, {"note001": (0, GOOD.replace("0.925014", "0.925016"))}, True),
    ("a changed verdict word", ["note001"], {"note001": GOOD}, {"note001": (0, GOOD.replace("True", "False"))}, True),
    ("a changed integer", ["note001"], {"note001": GOOD}, {"note001": (0, GOOD.replace("600", "601"))}, True),
    ("a missing last line", ["note001"], {"note001": GOOD}, {"note001": (0, GOOD.replace("P1 -> True\n", ""))}, True),
    ("an added last line", ["note001"], {"note001": GOOD}, {"note001": (0, GOOD + "more\n")}, True),
    ("a script without a record", ["note001", "note002"], {"note001": GOOD}, {"note001": (0, GOOD), "note002": (0, GOOD)}, True),
    ("a record without a script", ["note001"], {"note001": GOOD, "note002": GOOD}, {"note001": (0, GOOD)}, True),
    ("a script that crashed", ["note001"], {"note001": GOOD}, {"note001": (1, GOOD)}, True),
    ("an empty output, empty record", ["note001"], {"note001": ""}, {"note001": (0, "")}, True),
    ("an output that was not captured", ["note001"], {"note001": GOOD}, {}, True),
    ("no scripts at all", [], {}, {}, True),
]


def selftest(judge=judge):
    wrong = [name for name, s, r, o, want in CASES if bool(judge(s, r, o)) != want]
    for name, *_, want in CASES:
        print(f"  {'WRONG' if name in wrong else 'ok   '} {name}: {'must be reported' if want else 'must pass'}")
    print(f"SELFTEST {'FAIL' if wrong else 'PASS'}: {len(CASES) - len(wrong)} of {len(CASES)}")
    return 1 if wrong else 0


def main(argv):
    folder = os.path.join(ROOT, "results", "reference_outputs")
    if argv == ["--selftest"]:
        return selftest()
    if argv == ["--sabotage"]:
        global compare
        compare = lambda record, output, share=0: None
        return selftest()
    if len(argv) >= 2 and argv[0] == "--write":
        os.makedirs(folder, exist_ok=True)
        for num in argv[1:]:
            name = f"note{num}"
            if name in SKIP or name not in names(ROOT):
                print(f"{name}: {SKIP.get(name, 'no such reference script')}")
                return 2
            code, out = run(name, ROOT)
            if code != 0 or not out:
                print(f"{name}: exit code {code}, {len(out)} characters; nothing written")
                return 1
            with open(os.path.join(folder, name + ".txt"), "w", encoding="utf-8", newline="\n") as f:
                f.write(out)
            print(f"{name}: record written")
        return 0
    if len(argv) == 2 and argv[0] == "--from":
        outputs = {n: (0, t) for n, t in load(argv[1]).items()}
    elif not argv:
        outputs = {n: run(n, ROOT) for n in names(ROOT) if n not in SKIP}
    else:
        print(__doc__)
        return 2
    scripts, records = names(ROOT), load(folder)
    bad = judge(scripts, records, outputs)
    for n, why in bad:
        print(f"DIFFERS {n}: {why}")
    for n in sorted(set(SKIP) & set(scripts)):
        print(f"not compared {n}: {SKIP[n]}")
    exact = sum(records.get(n) == outputs[n][1] for n in outputs if n not in SKIP)
    print(f"{len(set(scripts) - set(SKIP)) - len({n for n, _ in bad} & set(scripts))} of {len(set(scripts) - set(SKIP))} "
          f"match their records ({exact} byte for byte)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
