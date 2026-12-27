"""Open integration controls. ChatGPT (OpenAI GPT-6.2), direction only."""
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import verify as v


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frozen = v.inputs(v.ROOT)
        cls.original = runpy.run_path(str(v.ROOT / v.RUN))
        cls.maps = v.count_maps(cls.original["one"])
        cls.ground, cls.answers = v.accounting(cls.frozen[v.RAW], cls.original)

    def validate(self, **changes):
        # Stand-in process outputs, not evidence of a fresh run.
        args = dict(rc=0, stderr=b"", fresh=self.frozen[v.RAW], stdout=self.frozen[v.LOG],
                    frozen=self.frozen, maps=self.maps, ground=self.ground, answers=self.answers)
        args.update(changes)
        v.validate(**args)

    def test_pin_damage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in v.PINS:
                p = root / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes((v.ROOT / name).read_bytes())
            self.assertEqual(v.inputs(root), self.frozen)
            for name in v.PINS:
                p = root / name
                data = p.read_bytes()
                i = data.index(b"Different maps:") if name == v.LOG else 0
                p.write_bytes(data[:i] + bytes([data[i] ^ 1]) + data[i+1:])
                with self.assertRaisesRegex(ValueError, "pin:"):
                    v.inputs(root)
                p.write_bytes(data)

    def test_complete_stdout(self):
        self.validate()
        log = self.frozen[v.LOG]
        for before, after, reason in (
            (b"small scattered 512", b"small scattered 73", "map counts"),
            (b"P10 HELD", b"P10 HELD\nP11 REFUTED", "printed predictions"),
            (b"P10 HELD", b"P10 REFUTED", "printed predictions"),
            (b"47.28", b"47.29", "full stdout"),
            (b"as recorded", b"NOT the recorded outcome", "full stdout"),
        ):
            changed = log.replace(before, after, 1)
            self.assertNotEqual(changed, log)
            self.assertTrue(v.fingerprints(changed, self.ground))
            with self.assertRaisesRegex(ValueError, reason):
                self.validate(stdout=changed)

    def test_output_channels(self):
        for changes, reason in [
            (dict(rc=1), "child process"), (dict(stderr=b"error"), "child process"),
            (dict(fresh=self.frozen[v.RAW][:-1]), "fresh CSV"),
            (dict(ground="0"*64), "fingerprints"), (dict(stdout=b""), "fingerprints"),
        ]:
            with self.assertRaisesRegex(ValueError, reason):
                self.validate(**changes)

    def test_map_shape_and_identity(self):
        engine = self.original["one"]
        world = engine.Field.world

        def damaged(grid, seed, kind):
            cells = world(grid, seed, kind)
            if grid.n == 60:
                cells.pop()
            return cells

        def duplicate(grid, seed, kind):
            return world(grid, 158246432600 if grid.n == 60 else seed, kind)

        for replacement, reason in [(damaged, "bad map"), (duplicate, "repeated map")]:
            with patch.object(engine.Field, "world", replacement):
                with self.assertRaisesRegex(ValueError, reason):
                    v.count_maps(engine)
        with patch.object(engine.pilot, "world", return_value=set()):
            with self.assertRaisesRegex(ValueError, "pilot map"):
                v.count_maps(engine)

    def test_membership_and_precision(self):
        x = ("small", "patches", 1, "Personal")
        y = ("large", "scattered", 5, "Plan")
        expected = {x: 3.5, y: 1.0}
        v.match(expected, [(y, 1.0), (x, 3.5)], "a")
        for bad in ([], [(x, 3.5)], [(x, 3.5), (y, 1.0), (y, 1.0)],
                    [(x, 3.5), (x, 3.5)], [(x, 3.5), (y, True)],
                    [(x, 3.500001), (y, 1.0)], [(x, float("nan")), (y, 1.0)],
                    [((x[0], x[1], True, x[3]), 3.5), (y, 1.0)]):
            with self.assertRaises(ValueError):
                v.match(expected, bad, "a")

    def test_comparison_wiring(self):
        def check(reason, **functions):
            with self.assertRaisesRegex(ValueError, reason):
                v.accounting(self.frozen[v.RAW], {**self.original, **functions})

        def bad_totals(rows):
            t = self.original["totals"](rows)
            t["large", "patches", 1, "Plan"] += 1
            return t

        check("totals mismatch", totals=bad_totals)
        for index in (0, 1):
            def wrong(rows):
                panels = self.original["yardstick"](rows)
                value, key = panels[index][-1]
                panels[index][-1] = (value + 0.00001, key)
                return panels
            check(("G3a", "G3b")[index] + " mismatch", yardstick=wrong)
        for bad in (dict(self.answers, P11=False), dict(self.answers, P2=1),
                    {q: True for q in self.answers if q != "P10"}):
            check("original predictions", judge=lambda t: bad)
            with patch.object(v.audit, "predictions", return_value=bad):
                check("CSV predictions")

        # A1: even if both authors return a spurious HELD, agreement
        # is not enough. Require the local veto, not a downstream one.
        extra = dict(self.answers, P11=True)
        with patch.object(v.audit, "predictions", return_value=extra):
            check("CSV predictions")
            check("CSV predictions", judge=lambda totals: dict(extra))

    def test_failure_exit(self):
        with patch.object(v.sys, "argv", ["verify.py"]), patch("builtins.print"):
            with patch.object(v, "replay", side_effect=ValueError("damaged")):
                self.assertEqual(v.main(), 1)
            with patch.object(v, "replay") as replay:
                self.assertEqual(v.main(), 0)
                replay.assert_called_once_with(False)


if __name__ == "__main__":
    unittest.main()
