"""Open controls for the SWARM-PLAN-002 second arithmetic check."""
import unittest
from unittest.mock import patch

import csv_audit as a


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = a.CSV.read_bytes()
        cls.header, *cls.rows = cls.data.splitlines(keepends=True)
        cls.groups = a.read(cls.data)
        cls.t, _, _ = a.compare(cls.groups)

    def test_record(self):
        self.assertEqual(len(self.rows), 7680)
        self.assertIn("P1-P10 all true", a.check(self.data))

    def test_coverage(self):
        r = self.rows
        for rows in ([], r[1:], r[1:] + [r[-1]], r + [r[0]]):
            with self.assertRaises(ValueError):
                a.read(self.header + b"".join(rows))

    def test_bad_data(self):
        for x in (b"-1", b"1.0", b"NaN", b"81", b"", b"True"):
            fields = self.rows[0].split(b",")
            fields[4] = x
            with self.assertRaises(ValueError):
                a.read(self.header + b",".join(fields) + b"".join(self.rows[1:]))

    def test_order(self):
        other = self.header + b"".join(reversed(self.rows))
        self.assertEqual(a.compare(self.groups), a.compare(a.read(other)))
        with self.assertRaisesRegex(ValueError, "registered CSV"):
            a.check(other)

    def test_bad_predictions(self):
        good = a.predictions(self.t)
        for bad in (dict(good, P11=True), dict(good, P11=False), dict(good, P1=1), dict(good, P8=False),
                    {k: v for k, v in good.items() if k != "P10"}):
            with patch.object(a, "predictions", return_value=bad):
                with self.assertRaisesRegex(ValueError, "exactly"):
                    a.check(self.data)

    def test_no_slips(self):
        g = self.groups
        changed = {(f,k,c,r): g[f,k,"lost" if c == "lost" else "0",r]
                   for f,k,c,r in g}
        results = a.predictions(a.compare(changed)[0])
        self.assertEqual({k for k, v in results.items() if not v},
                         {"P2", "P3", "P5", "P9", "P10"})

    def test_no_finds(self):
        g = self.groups
        sub = {"Follow": "Personal", "Combine": "Avoid", "Team": "Spread"}
        changed = {(f,k,c,r): g[f,k,c,sub.get(r, r)] for f,k,c,r in g}
        with self.assertRaisesRegex(ValueError, "G3b"):
            a.compare(changed)

    def test_gate_boundary(self):
        # One nonzero residual out of n gives t=1; n-1 identical
        # residuals of 3 and one of 3+n gives mean=4 and SE=1.
        for rule, gate in (("Plan", "G3a"), ("Team", "G3b")):
            key = ("small", "patches", "0", rule)
            for d in (0, 3, 4, -6):
                pairs = [(40, 800-d)] * 511 + [(40, 800-d-512)]
                panel = {**self.groups, key: pairs}
                if (gate == "G3a" and d in (0, 3)) or (gate == "G3b" and d == 4):
                    try:
                        a.compare(panel)
                    except ValueError as error:
                        self.fail(f"valid boundary rejected: {error}")
                else:
                    with self.assertRaisesRegex(ValueError, gate):
                        a.compare(panel)
            with self.assertRaisesRegex(ValueError, "undefined"):
                a.compare({**self.groups, key: [(40, 800)] * 512})

    def test_strict_p9(self):
        key = ("large", "patches", "5", "Team")
        tie = self.t["large", "patches", "5", "Plan"]
        self.assertFalse(a.predictions({**self.t, key: tie})["P9"])
        self.assertTrue(a.predictions({**self.t, key: tie+1})["P9"])


if __name__ == "__main__":
    unittest.main()
