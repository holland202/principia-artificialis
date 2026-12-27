"""Four gaps in the tests of the second checker (#309, note swarm/claude/010).
Tests: Claude (Anthropic, Opus 5.6). Checker: ChatGPT. Direction only.
Nothing here runs the simulation: a stand-in hands over stored or damaged output.
"""
import contextlib
import io
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import csv_audit as a
import verify as v

HERE = Path(__file__).resolve().parent
STORED = v.inputs(v.ROOT)
WORD = b"scattered"
SMALLER = STORED[v.RAW].replace(WORD, b"scatterec", 1)
LARGER = STORED[v.RAW].replace(WORD, b"scatteree", 1)


def gate(*args, fresh=STORED[v.RAW]):
    """Start verify.py as a program. Returns its exit code and its words."""
    def child(cmd, *, cwd, **kwargs):
        target = Path(cwd) / v.RAW
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(fresh)
        return SimpleNamespace(returncode=0, stderr=b"", stdout=STORED[v.LOG])

    out = io.StringIO()
    code = 0  # a program that simply ends reports success
    with patch.object(subprocess, "run", side_effect=child), \
            patch.object(sys, "argv", ["verify.py", *args]), contextlib.redirect_stdout(out):
        try:
            runpy.run_path(str(HERE / "verify.py"), run_name="__main__")
        except SystemExit as end:
            code = end.code or 0
    return code, out.getvalue()


def scorer(*args, stored=STORED[v.RAW]):
    """Start csv_audit.py as a program, in a folder of its own."""
    with tempfile.TemporaryDirectory() as tmp:
        program, data = Path(tmp) / "experiments/audit/csv_audit.py", Path(tmp) / v.RAW
        for file in (program, data):
            file.parent.mkdir(parents=True)
        shutil.copy(HERE / "csv_audit.py", program)
        data.write_bytes(stored)
        done = subprocess.run([sys.executable, "-B", str(program), *args],
                              capture_output=True, text=True, timeout=300)
    return done.returncode, done.stdout


class ExitCodes(unittest.TestCase):
    """1. What a shell or a workflow sees."""

    def test_scorer(self):
        for args, kw, code, words in (
            ([], {}, 0, "CSV arithmetic match"),
            (["x"], {}, 1, "UNVERIFIED: fixed input only"),
            ([], dict(stored=SMALLER), 1, "UNVERIFIED: not the registered CSV"),
        ):
            got, text = scorer(*args, **kw)
            self.assertIn(words, text)
            self.assertEqual(got, code, text)

    def test_gate(self):
        for args, code, words in (
            ([], 0, "GATE: PASS"),
            (["--sabotage"], 1, "GATE: FAIL map counts"),
            (["x"], 1, "GATE: FAIL arguments"),
        ):
            got, text = gate(*args)
            self.assertIn(words, text)
            self.assertEqual(got, code, text)


class FreshCsv(unittest.TestCase):
    """2. A fresh CSV that is there, but is not the stored one."""

    def test_both_directions(self):
        self.assertTrue(SMALLER < STORED[v.RAW] < LARGER)
        for fresh in (SMALLER, LARGER, b""):
            got, text = gate(fresh=fresh)
            self.assertIn("GATE: FAIL fresh CSV", text)
            self.assertEqual(got, 1)


class Predictions(unittest.TestCase):
    """3 and 4. Written from the table in docs/SWARM-PLAN-002_PREREG.md, not from predictions()."""

    MARKS = ("Avoid", "Follow", "Combine", "Spread", "Team")
    # prediction: (field, kind, condition, who must be ahead, who must be behind)
    NAMED = {
        "P1": [("small", "scattered", "0", "Plan", MARKS), ("small", "patches", "0", "Plan", MARKS)],
        "P2": [("small", "scattered", "5", "Spread", ("Plan",)), ("small", "patches", "5", "Team", ("Plan",))],
        "P3": [("small", "patches", "1", "Team", ("Plan",)), ("small", "scattered", "1", "Plan", MARKS)],
        "P4": [("small", "scattered", "5", "Plan+position", MARKS)],
        "P6": [("small", "scattered", "0", "Loner", ("Avoid",)), ("small", "patches", "0", "Loner", ("Avoid",))],
        "P7": [("small", "scattered", "lost", "Plan", MARKS)],
        "P8": [("small", "patches", "0", "Follow", ("Avoid",))],
        "P9": [("large", "scattered", "0", "Plan", MARKS), ("large", "patches", "0", "Plan", MARKS),
               ("large", "scattered", "5", "Spread", ("Plan",)), ("large", "patches", "5", "Team", ("Plan",))],
        "P10": [("large", "patches", "1", "Team", ("Plan",)), ("large", "scattered", "1", "Plan", MARKS)],
    }

    @classmethod
    def setUpClass(cls):
        cls.totals = a.compare(a.read(STORED[v.RAW]))[0]

    def test_named_totals_only(self):
        """Move each of the 162 totals to nothing and to everything. A prediction
        falls exactly if a rule that must be ahead has nothing, or one that must
        be behind has everything. All other totals must not matter to it."""
        ahead, behind = set(), set()
        for q, parts in self.NAMED.items():
            for field, kind, condition, winner, losers in parts:
                ahead.add((q, (field, kind, condition, winner)))
                behind.update((q, (field, kind, condition, loser)) for loser in losers)
        # P5 compares Team with itself: on patches, 5 slips against none.
        ahead.add(("P5", ("small", "patches", "5", "Team")))
        behind.add(("P5", ("small", "patches", "0", "Team")))
        self.assertEqual(len(self.totals), 162)
        for key in self.totals:
            everything = 40960 if key[0] == "small" else 46080
            for value, must_fall in ((0, ahead), (everything, behind)):
                got = a.predictions({**self.totals, key: value})
                want = {f"P{i}": (f"P{i}", key) not in must_fall for i in range(1, 11)}
                self.assertEqual(got, want, (key, value))

    def test_losses(self):
        def p5(gain):
            none = self.totals["small", "patches", "0", "Team"]
            return a.predictions({**self.totals, ("small", "patches", "5", "Team"): none + gain})["P5"]

        def p6(scattered, patches):
            changed = dict(self.totals)
            for kind, gain in (("scattered", scattered), ("patches", patches)):
                changed["small", kind, "0", "Loner"] = changed["small", kind, "0", "Avoid"] + gain
            return a.predictions(changed)["P6"]

        self.assertEqual([p5(x) for x in (-1, 0, 409, 410)], [False, False, False, True])
        for gains, want in (((-1, 0), False), ((0, -1), False), ((5000, -5000), False), ((-5000, 5000), False),
                            ((820, 0), True), ((0, 820), True), ((819, 0), False), ((0, 819), False),
                            ((1000, -180), True), ((-181, 1000), False)):
            self.assertIs(p6(*gains), want, gains)


if __name__ == "__main__":
    unittest.main()
