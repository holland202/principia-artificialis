"""Open, self-authored checks. Brute-force audit uses recorded positions, not Marks."""
import csv
import unittest
from pathlib import Path
from random import Random
from hashlib import sha256

import engine as e
import run as panel

RAW = Path(__file__).resolve().parents[2] / "results" / "swarm_002" / "raw.csv"


def dist(a, b):
    dx = abs(a // 40 - b // 40)
    dy = abs(a % 40 - b % 40)
    return min(dx, 40-dx) + min(dy, 40-dy)


class Panel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with RAW.open(newline="") as f:
            reader = csv.reader(f)
            if tuple(next(reader)) != panel.COLUMNS:
                raise ValueError("bad header")
            cls.rows = [(l, int(s), p, *map(int, tail)) for l, s, p, *tail in reader]

    def test_raw(self):
        panel.validate(self.rows)
        self.assertEqual(sha256(panel.csv_bytes(self.rows)).hexdigest(), panel.RECORDED[1])
        scores = {(l, p): sum(row[3] for row in self.rows if (row[0], row[2]) == (l, p))
                  for l in e.LAYOUTS for p in e.POLICIES}
        delta = [scores[l, "switch"] - scores[l, "avoid"] for l in reversed(e.LAYOUTS)]
        pooled = [sum(scores[l, p] for l in e.LAYOUTS) for p in e.POLICIES]
        delta.append(pooled[-1]-max(pooled[:-1]))
        self.assertEqual(panel.thresholds(delta), panel.RECORDED[0])

    def test_bad_panel(self):
        for bad in (None, [], self.rows[:-1], [self.rows[1]], [None], [self.rows[0][:-1]],
                    [(*self.rows[0][:3], 81, 100, 0, 0, 0)], [(*self.rows[0][:-1], False)]):
            with self.assertRaises(ValueError):
                panel.validate(bad + self.rows[1:] if bad else bad)

    def test_boundary(self):
        self.assertEqual(panel.thresholds([410, -204, 205]), ("HELD",)*3)
        self.assertEqual(panel.thresholds([409, -205, 204]), ("REFUTED",)*3)
        panel.probes(False)
        with self.assertRaisesRegex(ValueError, "switch probe"):
            panel.probes(True)

    def test_every_sample_move(self):
        # Reconstruct all five rules independently of choose, the incremental
        # field and the visit arrays. Same author, not external validation.
        for l in e.LAYOUTS:
            for s in (2000, 2001, 2002):
                world = e.pilot.world(s, l)
                for p in e.POLICIES:
                    frames = []
                    actual = e.run(world, e.draw_table(s), p, frames=frames)
                    expected = next(r[3:] for r in self.rows if r[:3] == (l, s, p))
                    self.assertEqual(actual, expected)
                    rng = Random(10000+s)
                    first = {}
                    for t in range(1, 161):
                        for j in frames[t-1][0]:
                            if j in world:
                                first.setdefault(j, t-1)
                        hot = [j for j, when in first.items() if t-when <= 20]
                        past = [f[0] for f in frames[max(0, t-20):t]]
                        group = set().union(*past)
                        for a, cell in enumerate(past[-1]):
                            x, y = divmod(cell, 40)
                            options = [(x+1)%40*40+y, (x-1)%40*40+y,
                                       x*40+(y+1)%40, x*40+(y-1)%40]
                            own = {f[a] for f in past}
                            options = [j for j in options if j not in own] or options
                            if p in ("avoid", "combine", "switch"):
                                options = [j for j in options if j not in group] or options
                            u = rng.random()
                            plain = options[int(u*len(options))]
                            on = p == "switch" and sum(dist(j, cell)<5 for j in hot) >= 2
                            if on or p in ("follow", "combine"):
                                strength = {j: sum(max(0, 5-dist(j, k)) for k in hot) for j in options}
                                options = [j for j in options if strength[j] == max(strength.values())]
                            result = options[int(u*len(options))]
                            self.assertEqual((frames[t][0][a], frames[t][1] >> a & 1,
                                              frames[t][2] >> a & 1),
                                             (result, on, on and result != plain))
                    self.assertEqual(len(world.intersection(set().union(*(f[0] for f in frames)))), actual[0])


if __name__ == "__main__":
    unittest.main()
