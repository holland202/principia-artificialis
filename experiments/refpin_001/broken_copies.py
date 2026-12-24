#!/usr/bin/env python3
"""REFPIN-001 P6: broken copies of check_reference_outputs.py, in memory; its self-test must catch each. Exit 0 all caught, 1 any survives."""
import contextlib, io, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = open(os.path.join(ROOT, "scripts", "check_reference_outputs.py"), encoding="utf-8").read()
COPIES = [
    ("numbers are never compared", "    if a == b:\n        return True", "    return True"),
    ("integers get the allowance too", 'if "." not in a or "." not in b:\n        return False', 'if "." not in a or "." not in b:\n        return abs(Decimal(a) - Decimal(b)) <= 1'),
    ("no allowance at all", "return abs(da - db) <= unit", "return False"),
    ("ten units allowed", "return abs(da - db) <= unit", "return abs(da - db) <= 10 * unit"),
    ("text around numbers is ignored", "if not (text_same and all(", "if not (True and all("),
    ("a different number of lines passes", "if len(a) != len(b):", "if False:"),
    ("an empty output passes", "    if not b:\n", "    if False:\n"),
    ("the Python version is compared", 'VERSION.sub("python <version>", t)', "t"),
    ("a missing record passes", '            bad.append((n, f"no record; make one with --write {n[4:]} and read it"))', "            pass"),
    ("a missing output passes", '            bad.append((n, "no output was captured"))', "            pass"),
    ("a crash passes", "elif outputs[n][0] != 0:", "elif False:"),
    ("a difference is not reported", "            if d:\n", "            if False:\n"),
    ("a record without a script passes", "for n in sorted(set(records) - set(scripts))]", "for n in []]"),
    ("no scripts at all passes", "    if not scripts:\n", "    if False:\n"),
]
alive = []
for name, old, new in COPIES:
    assert SRC.count(old) == 1, name
    ns = {"__name__": "copy", "__file__": os.path.join(ROOT, "scripts", "check_reference_outputs.py")}
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            exec(compile(SRC.replace(old, new), "copy", "exec"), ns)
            caught = ns["selftest"](ns["judge"]) != 0
        except Exception:
            caught = True
    print(f"  {'caught  ' if caught else 'SURVIVES'} {name}")
    alive += [] if caught else [name]
print(f"{len(COPIES) - len(alive)} of {len(COPIES)} broken copies caught")
sys.exit(1 if alive else 0)
