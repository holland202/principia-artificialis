"""Boundary tests for the ablation. Provenance in the registered study."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import compare as c


class Tests(unittest.TestCase):
    def test_visibility(self):
        p, tables = c.inputs()
        search = tables[0][0]
        events = [dict(role=role, round=r, tile=t, note="", status="proposal")
                  for r, role, t in ((1, "A", (4, 4)), (1, "B", (4, 8)),
                                     (2, "A", (4, 12)), (2, "B", (4, 16)))]
        def seen(arm, sabotage=False):
            f = c.visibility(p.visible, sabotage)
            return [x["ns"] for x in f(events, "A", 4, 3, arm, search)]
        a, b = search[4, 4], search[4, 8]
        self.assertEqual(seen("private"), [a, None])
        self.assertEqual(seen("coordinates"), [a, None, None, None])
        self.assertEqual(seen("shared"), [a, b, None, None])
        self.assertEqual(seen("coordinates", True), seen("shared"))

    def test_collisions(self):
        self.assertEqual(c.metrics([1, 1, 1]*6), (1, 12, 5))
        self.assertEqual(c.metrics([1, 2, 3]*6), (3, 0, 15))
        self.assertEqual(c.metrics(range(18)), (18, 0, 0))
        for n in (0, 17, 19):
            with self.assertRaises(ValueError):
                c.metrics(range(n))

    def test_coverage_hit_and_mechanism_boundaries(self):
        normal = dict(P=3100, C=3200, S=3000, prefix=200, R=0, CH=1, SH=1)
        cells = {key: normal.copy() for key in c.CELLS}
        self.assertEqual(c.verdict(cells), ("HELD",)*4)
        for field, value, expected in (("S", 3200, 0), ("P", 3200, 1),
                                       ("prefix", 199, 2), ("R", 1, 2), ("CH", 0, 3)):
            with self.subTest(field=field):
                altered = cells | {(4, 3): normal | {field: value}}
                outcomes = ["HELD"]*4
                outcomes[expected] = "REFUTED"
                self.assertEqual(c.verdict(altered), tuple(outcomes))

    def test_no_empty_or_partial_scores(self):
        for bad in ({}, {(1, 1): None}):
            for operation in (c.verdict, c.compare, c.serialize):
                with self.assertRaises(ValueError):
                    operation(bad)

    def test_changed_and_missing_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with self.assertRaises(FileNotFoundError):
                c.inputs(folder)
            (folder / "pilot.py").write_text("raise AssertionError('should never run')")
            with self.assertRaisesRegex(ValueError, "input mismatch"):
                c.inputs(folder)

    def test_digest_and_outcome_checked_separately(self):
        pin = (("HELD",)*4, "a"*64)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(c.check_pin(*pin, pin), 0)
            self.assertEqual(c.check_pin(pin[0], "b"*64, pin), 1)
            self.assertEqual(c.check_pin(("REFUTED",)*4, pin[1], pin), 1)


if __name__ == "__main__":
    unittest.main()
