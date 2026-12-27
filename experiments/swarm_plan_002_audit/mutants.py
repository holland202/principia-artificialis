"""Targeted open mutation controls; not an exhaustive sweep.
ChatGPT (OpenAI GPT-6.2), direction only. Compile one fixed edit in memory,
run the selected test, restore the original module. Never edit study files.
"""
from pathlib import Path
import types
import unittest
from unittest.mock import patch

import csv_audit
import verify
import test_bars
import test_csv_audit
import test_verify
import test_replay

# file, substitution, control. A test error is NOT counted as a kill.
CSV = [
    ("100 * gap >=", "100 * gap >", "bars"),
    ("max(map(count, MARKS))", "min(map(count, MARKS))", "bars"),
    ("gap > 0 if", "gap >= 0 if", "bars"),
    ("p5 >= 40960", "p5 >= 40900", "bars"),
    ("p6 >= 81920", "p6 >= 40960", "bars"),
    ('"P10": one_percent(L)', '"P10": one_percent(S)', "bars"),
    ("num <= 16 * den", "num < 16 * den", "gate_boundary"),
    ("num > 16 * den", "num >= 16 * den", "gate_boundary"),
    ("s <= 0 or num", "False or num", "gate_boundary"),
    ("if todo:", "if False:", "coverage"),
    ("min(visited, targets)", "visited", "bad_data"),
    ("if hashlib.sha256(data).hexdigest() != PIN:", "if False:", "order"),
    ("answers.keys() != expected", "not expected.issubset(answers)", "bad_predictions"),
]
GATE = [
    ("sha(data) == pin", "True", "pin_damage"),
    ("len(cells) == targets", "len(cells) <= targets", "map_shape_and_identity"),
    ("len(worlds) == size", "True", "map_shape_and_identity"),
    ("cells == engine.pilot.world(seed, layout)", "True", "map_shape_and_identity"),
    ("rc == 0 and stderr", "stderr", "output_channels"),
    ('and stderr == b""', "", "output_channels"),
    ("fresh == frozen[RAW]", "True", "output_channels"),
    ("require(fingerprints(stdout, ground),", "require(True,", "output_channels"),
    ("stdout == frozen[LOG]", "True", "complete_stdout"),
    ("== [maps]", "!= []", "complete_stdout"),
    ("if re.match(r", 'if not x.startswith("P11") and re.match(r', "complete_stdout"),
    ("value == target,", "True,", "comparison_wiring"),
    ('f"{value:.6f}" == f"{target:.6f}"', "True", "comparison_wiring"),
    ("other.keys() == answers.keys()", "answers.keys() <= other.keys()", "comparison_wiring"),
    ("other[q] is answers[q]", "other[q] == answers[q]", "comparison_wiring"),
    ("set(answers) ==", "set(answers) >=", "comparison_wiring"),
    ("return 1", "return 0", "failure_exit"),
    ("stdout = child.stdout", "stdout = frozen[LOG]", "child"),
]


def run(target, text, test):
    copy = types.ModuleType("changed")
    copy.__file__ = target.__file__
    exec(compile(text, copy.__file__, "exec"), copy.__dict__)
    if test == "bars":
        case, owner, attr = test_bars.Bars("test_all"), test_bars, "a"
    elif target is csv_audit:
        case, owner, attr = test_csv_audit.AuditTests("test_" + test), test_csv_audit, "a"
    elif test == "child":
        case, owner, attr = test_replay.Wiring("test_child"), test_replay, "v"
    else:
        case, owner, attr = test_verify.ReplayTests("test_" + test), test_verify, "v"
    result = unittest.TestResult()
    with patch.object(owner, attr, copy):
        unittest.TestSuite([case]).run(result)
    if result.errors or result.testsRun != 1 or result.skipped:
        raise RuntimeError((test, result.errors))
    return bool(result.failures)


def main():
    killed = 0
    for module, changes in ((csv_audit, CSV), (verify, GATE)):
        text = Path(module.__file__).read_text(encoding="utf8")
        for test in sorted({t for _, _, t in changes}):
            if run(module, text, test):
                raise RuntimeError("clean control failed: " + test)
        for old, new, test in changes:
            if text.count(old) != 1:
                raise RuntimeError(old)
            noticed = run(module, text.replace(old, new), test)
            print("killed" if noticed else "SURVIVED", module.__name__, old, "->", new, test)
            killed += noticed
    n = len(CSV) + len(GATE)
    print(f"killed {killed} of {n}")
    return int(killed != n)


if __name__ == "__main__":
    raise SystemExit(main())
