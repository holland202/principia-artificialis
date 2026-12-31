"""Made-up measurements only. No training or RNG calls."""
import contextlib
import io
import json
import unittest
from unittest.mock import patch
import check_e as c


def panel():
    docs = []
    for arm in c.ARMS:
        rep = arm == "repeat"
        for seed in c.SEEDS:
            rows = []
            for t in range(0, 801, 20):
                signal = 0.5 if rep and t >= 40 else 0
                rows.append(dict(step=t, acc=int(rep), top=[3 if t == 40 else 2 if rep else 2.5]*4,
                                 follow=[[0, 0], [signal, 0]], content=[[0, 0], [signal, 0]]))
            rows[-1].update(gain=int(arm == "shuffled"), fixed_acc=int(arm == "fixed"),
                            blind=dict(acc=0, follow=[0, 0]),
                            borrowed={"layer 2": {"own": 1, "same length": 1, "other length": 0}})
            rows[0]["acc"] = seed / 1000        # no two models give the same trace
            docs.append(dict(arm=arm, seed=seed, rows=rows, gap=0, gap64=0, made=dict(c.SETTINGS, sources=c.sources(), plan="x")))
    return docs


def run(docs, *options):
    out = io.StringIO()
    with patch.object(c, "read", side_effect=docs), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        rc = c.main([*options, *map(str, range(len(docs)))])
    return rc, out.getvalue()


class Check(unittest.TestCase):
    def test_modes(self):
        docs = panel()
        self.assertEqual(run(docs, "--first")[0], 0)
        self.assertEqual(run(docs, "--first")[1].count("HELD"), 8)
        self.assertEqual(run(docs)[0], 4)                                  # never recorded: not a silent success
        self.assertNotIn("E8:", run(docs)[1])
        self.assertEqual(run(docs, "--sabotage"), (1, "SABOTAGE DETECTED — all eight failed\n"))
        with patch.object(c, "RECORDED", dict.fromkeys(c.verdicts(c.collect(docs)), True)):
            self.assertEqual(run(docs)[0], 0)
            self.assertEqual(run(docs, "--first")[0], 4)
            for d in docs[:2]:
                d["rows"][-1]["borrowed"]["layer 2"]["own"] = 0
            rc, output = run(docs)
            self.assertEqual(rc, 1)
            self.assertIn("E4: FAILED", output)

    def test_bad_panel(self):
        docs = panel()
        for bad in [docs[:-1], docs + docs[:1], docs[1:]+docs[1:2],
                    [dict(docs[0], seed=901)]+docs[1:], [dict(docs[0], arm="other")]+docs[1:]]:
            rc, out = run(bad, "--first")
            self.assertEqual(rc, 2)
            self.assertIn("INVALID", out)
            self.assertNotIn("E8:", out)
        with self.assertRaises(ValueError):
            c.verdicts({a: {901: {}} for a in c.ARMS})

    def test_bad_trace(self):
        for change in [lambda d: d.update(gap=0.001), lambda d: d.update(gap=-1),
                       lambda d: d["rows"].pop(), lambda d: d["rows"][1].update(step=40),
                       lambda d: d["rows"][0].update(top=[float("nan")]*4),
                       lambda d: d["rows"][1].update(follow=[[0, 1]]),
                       lambda d: d["rows"][1].update(acc=True),
                       lambda d: d["rows"][-1].pop("gain"),
                       lambda d: d["rows"][-1]["blind"].update(acc=1.2),
                       lambda d: d.update(gap64=1e-6), lambda d: d.pop("gap64"), lambda d: d.pop("made"),
                       lambda d: d["made"].update(lr=1e-3), lambda d: d["made"].update(steps=1600),
                       lambda d: d["made"].update(sources={}), lambda d: d["made"].update(plan="y")]:
            docs = panel()
            change(docs[0])
            self.assertEqual(run(docs, "--first")[0], 2)
        docs = panel()
        docs[1]["rows"] = docs[0]["rows"]                                  # one model handed in twice
        self.assertEqual(run(docs, "--first")[0], 2)
        docs = panel()
        docs[0]["rows"][-1]["follow"][1][0] = 1.0000001                    # rounding is no reason to refuse a model
        self.assertEqual(run(docs, "--first")[0], 0)
        with self.assertRaises(ValueError):
            json.loads('{"seed":1,"seed":2}', object_pairs_hook=c.unique)

    def test_exploration(self):
        docs = [d for d in panel() if d["seed"] <= 28]
        for d in docs:
            d["seed"] += 874
        self.assertEqual(run(docs)[0], 2)
        rc, out = run(docs, "--exploration")
        self.assertEqual(rc, 0)
        self.assertNotIn("E8:", out)
        self.assertEqual(run(docs[:-1], "--exploration")[0], 2)
