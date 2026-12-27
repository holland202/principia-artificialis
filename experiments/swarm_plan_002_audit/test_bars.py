"""Open integer boundary checks for each inequality in the frozen registration.
ChatGPT (OpenAI GPT-6.2), direction only. Start at the observed totals and
move just one independent term to each of the two adjacent integer values.
"""
import unittest

import csv_audit as a


class Bars(unittest.TestCase):
    def test_all(self):
        totals = a.compare(a.read(a.CSV.read_bytes()))[0]
        # P, field, kind, condition, winner, opponent, minimum whole-target gap
        # ceil(40960 or 46080 times bar / 100); strict P9 requires one.
        cases = [
            (1, "small", "scattered", "0", "Plan", "*", 6144),
            (1, "small", "patches", "0", "Plan", "*", 820),
            (2, "small", "scattered", "5", "Spread", "Plan", 820),
            (2, "small", "patches", "5", "Team", "Plan", 6144),
            (3, "small", "patches", "1", "Team", "Plan", 820),
            (3, "small", "scattered", "1", "Plan", "*", 1639),
            (4, "small", "scattered", "5", "Plan+position", "*", 3277),
            (7, "small", "scattered", "lost", "Plan", "*", 2048),
            (8, "small", "patches", "0", "Follow", "Avoid", 820),
            (9, "large", "scattered", "0", "Plan", "*", 1),
            (9, "large", "patches", "0", "Plan", "*", 1),
            (9, "large", "scattered", "5", "Spread", "Plan", 1),
            (9, "large", "patches", "5", "Team", "Plan", 1),
            (10, "large", "patches", "1", "Team", "Plan", 922),
            (10, "large", "scattered", "1", "Plan", "*", 1844),
        ]
        marks = ("Team", "Spread", "Avoid", "Combine", "Follow")
        for d, expected in ((0, True), (-1, False)):
            for p, field, kind, c, winner, opponent, gap in cases:
                for rule in marks if opponent == "*" else [opponent]:
                    changed = dict(totals)
                    changed[field, kind, c, rule] = totals[field, kind, c, winner] - gap - d
                    self.assertIs(a.predictions(changed)[f"P{p}"], expected, (p, kind, rule))
            t = dict(totals)
            t["small", "patches", "5", "Team"] = t["small", "patches", "0", "Team"] + 410 + d
            self.assertIs(a.predictions(t)["P5"], expected)
            for k, extra in (("patches", 0), ("scattered", 820 + d)):
                t["small", k, "0", "Loner"] = t["small", k, "0", "Avoid"] + extra
            self.assertIs(a.predictions(t)["P6"], expected)


if __name__ == "__main__":
    unittest.main()
