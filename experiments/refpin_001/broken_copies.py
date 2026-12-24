#!/usr/bin/env python3
"""REFPIN-001 P6: broken copies of check_reference_outputs.py, in memory; its self-test must catch each. Exit 0 all caught, 1 any survives."""
import contextlib, io, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = open(os.path.join(ROOT, "scripts", "check_reference_outputs.py"), encoding="utf-8").read()
COPIES = [
    ("numbers are never compared", "    if a == b:\n        return True", "    return True"),
    ("one unit in the last place is allowed again", "abs(da - db) <= share * size",
     "abs(da - db) <= max(Decimal(1).scaleb(min(da.as_tuple().exponent, db.as_tuple().exponent)), share * size)"),
    ("integers get the allowance of note055 too", 'if "." not in a or "." not in b:', "if False:"),
    ("noise is compared", "size < NOISE or ", ""),
    ("noise reaches up to 1e-9", 'NOISE = Decimal("1e-12")', 'NOISE = Decimal("1e-9")'),
    ("one number below the noise is enough", "size = max(", "size = min("),
    ("note055 gets no allowance", "<= share * size", "<= 0"),
    ("note055 gets 10%", 'Decimal("0.02")', 'Decimal("0.1")'),
    ("every script gets the allowance of note055", "LOOSE.get(n, Decimal(0))", 'LOOSE["note055"]'),
    ("text around numbers is ignored", "if not (text_same and all(", "if not (True and all("),
    ("a different number of lines passes", "if len(a) != len(b):", "if False:"),
    ("an empty output passes", "    if not b:\n", "    if False:\n"),
    ("the Python version is compared", 'VERSION.sub("python <version>", t)', "t"),
    ("whatever is glued to the Python version is ignored", "(?:(?:a|b|rc)\\d+)?\\+?(?![\\w.])", "\\S*"),
    ("a missing record passes", '            bad.append((n, f"no record; make one with --write {n[4:]} and read it"))', "            pass"),
    ("a missing output passes", '            bad.append((n, "no output was captured"))', "            pass"),
    ("a crash passes", "elif outputs[n][0] != 0:", "elif False:"),
    ("a difference is not reported", "            if d:\n", "            if False:\n"),
    ("a record without a script passes", "for n in sorted(set(records) - set(scripts))]", "for n in []]"),
    ("no scripts at all passes", "    if not scripts:\n", "    if False:\n"),
]
alive = []
if subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "check_reference_outputs.py"), "--selftest"], stdout=subprocess.DEVNULL).returncode:
    sys.exit("the honest script fails its own self-test, so nothing below would mean anything")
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
