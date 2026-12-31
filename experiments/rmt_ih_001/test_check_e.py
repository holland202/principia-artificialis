"""Made-up measurements only. No training or RNG calls."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import check_e as c
import hold_e

APPROVED, LOCK = "a" * 64, "c" * 40          # stand-ins for the SHA-256 of an approval and for the lock commit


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
                            blind=dict(acc=0, follow=[0, 0]), relabel=dict(acc=0, follow=[0, 0]),
                            borrowed={"layer 2": {"own": 1, "same length": 1, "other length": 0}})
            rows[0]["acc"] = seed / 1000        # no two models give the same trace
            docs.append(dict(arm=arm, seed=seed, rows=rows, gap=0, gap64=0, made=dict(c.SETTINGS, sources=c.sources(), plan=APPROVED, lock=LOCK, torch="t", numpy="n")))
    return docs


def run(docs, *options, first=None):
    """first: the file of the first score. Without one, every call starts with an empty folder of its own."""
    out = io.StringIO()
    with tempfile.TemporaryDirectory() as folder, patch.object(c, "read", side_effect=[(d, f"{i:064x}") for i, d in enumerate(docs)]), \
            patch.object(hold_e, "held", return_value=(APPROVED, LOCK)), patch.object(c, "FIRST", first or Path(folder) / "new" / "FIRST_SCORE.json"), \
            contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        rc = c.main([*options, *map(str, range(len(docs)))])
    return rc, out.getvalue()


class Check(unittest.TestCase):
    def test_modes(self):
        docs = panel()
        self.assertEqual(run(docs)[0], 4)                                  # never recorded: not a silent success
        self.assertNotIn("E8:", run(docs)[1])
        self.assertEqual(run(docs, "--sabotage")[0], 4)                    # the control comes after the first score
        with tempfile.TemporaryDirectory() as folder:
            first = Path(folder) / "a" / "FIRST_SCORE.json"
            rc, output = run(docs, "--first", first=first)
            self.assertEqual((rc, output.count("HELD")), (0, 8))
            kept = first.read_bytes()
            rc, output = run(docs, "--first", first=first)                 # a second first score, with the same traces or with others
            self.assertEqual(rc, 4)
            self.assertNotIn("E8:", output)
            with patch.object(Path, "exists", return_value=False):         # two first scores at the same moment: the file is there although nobody saw it
                rc, output = run(docs, "--first", first=first)
            self.assertEqual((rc, output.count("HELD")), (4, 0))
            self.assertEqual(first.read_bytes(), kept)
            self.assertEqual(run(docs, first=first)[0], 0)
            self.assertEqual(run(docs, "--sabotage", first=first), (1, "SABOTAGE DETECTED — all eight failed\n"))
            self.assertEqual(run(docs[1:] + docs[:1], first=first)[0], 0)  # the order of the files means nothing
            for d in docs[:2]:
                d["rows"][-1]["borrowed"]["layer 2"]["own"] = 0
            rc, output = run(docs, first=first)
            self.assertEqual(rc, 1)
            self.assertIn("E4: FAILED", output)
            record = json.loads(kept)
            self.assertEqual((record["approval"], record["lock"], len(record["traces"]), len(record["verdicts"])), (APPROVED, LOCK, 18, 8))
            for change in (lambda r: r.update(approval="b" * 64), lambda r: r.update(lock="d" * 40), lambda r: r["traces"].pop(), lambda r: r["verdicts"]["E1"].__setitem__(0, False)):
                other = json.loads(kept)
                change(other)
                first.write_text(json.dumps(other))
                self.assertEqual(run(panel(), first=first)[0], 1)
            first.write_text('{"approval": 1, "approval": 2}')
            self.assertEqual(run(panel(), first=first)[0], 2)

    def test_hold(self):
        """No approval, no verdict; a trace needs the approval of this folder, and None is none (ChatGPT's second finding)."""
        out = io.StringIO()
        with patch.object(c, "read", side_effect=[(d, "") for d in panel()]), patch.object(hold_e, "held", side_effect=ValueError("there is no approval")), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            self.assertEqual(c.main(["--first", *map(str, range(18))]), 2)
        self.assertNotIn("E8:", out.getvalue())
        for value in (None, "", "b" * 64):
            docs = panel()
            for d in docs:
                d["made"]["plan"] = value
            self.assertEqual(run(docs, "--first")[0], 2)
            for plan in (None, (value, LOCK), (None, None)):
                if plan != ("b" * 64, LOCK) and plan != ("", LOCK):
                    with self.assertRaises(ValueError):
                        c.collect(docs, plan=plan)
        for value in (None, "", "d" * 40):                                 # the right approval, but another lock
            docs = panel()
            docs[0]["made"]["lock"] = value
            self.assertEqual(run(docs, "--first")[0], 2)

    def test_largest_fall(self):
        """E6 goes by the largest fall (ChatGPT's third finding): an earlier fall that would fit does not count. Equal falls: the earliest one, and its earliest maximum."""
        docs = panel()
        for d in docs:
            if d["arm"] == "repeat":
                for r in d["rows"]:
                    r["top"][2] = {40: 3, 600: 4}.get(r["step"], 2)
        self.assertIn("E6: FAILED (0 of 6)", run(docs, "--first")[1])
        for x, want in (([2, 3, 2, 4, 2], (2, 3)), ([3, 2, 3, 2], (1, 0)), ([2, 3, 3, 2, 3, 2], (1, 1)), ([1, 2, 3], (0, 0)), ([3, 2.5, 4, 3], (1, 2))):
            self.assertEqual(c.fall(x), want)

    def test_apart_without_copying(self):
        """E8 says nothing when the repeat arm did not learn to copy or the fixed arm did not copy by position (ChatGPT's fourth finding)."""
        for arm, change in (("repeat", lambda r: r.update(acc=0, content=[[0, 0], [0, 0]])), ("fixed", lambda r: r.update(fixed_acc=0.5))):
            for models, held in ((1, True), (2, False)):
                docs = panel()
                for d in [d for d in docs if d["arm"] == arm][:models]:
                    change(d["rows"][-1])
                output = run(docs, "--first")[1]
                self.assertEqual("E8: HELD (largest in the repeat arm 2.00, smallest in the fixed arm 2.50)" in output, held)
                self.assertEqual("counts only if E1 and E2 hold" in output, not held)

    def test_avoiding_is_content_too(self):
        """A head that looks away from the copied place answers to content as well (Gemini)."""
        for arm, turned in (("fixed", ("E2: FAILED", "E7: FAILED", "E8: FAILED")), ("shuffled", ("E3: FAILED",))):
            docs = panel()
            for d in [d for d in docs if d["arm"] == arm][:2]:
                d["rows"][-1]["content"] = [[0, 0], [-0.4, 0]]
            output = run(docs, "--first")[1]
            self.assertEqual(output.count("FAILED"), len(turned))
            self.assertTrue(all(t in output for t in turned))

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
                       lambda d: d["rows"][-1].pop("gain"), lambda d: d["rows"][-1].pop("relabel"), lambda d: d["rows"][-1]["relabel"].update(acc=1.2),
                       lambda d: d["rows"][-1]["blind"].update(acc=1.2),
                       lambda d: d.update(gap64=1e-6), lambda d: d.pop("gap64"), lambda d: d.pop("made"),
                       lambda d: d["made"].update(lr=1e-3), lambda d: d["made"].update(steps=1600),
                       lambda d: d["made"].update(sources={}), lambda d: d["made"].update(plan="y"),
                       lambda d: d["made"].update(torch="u"), lambda d: d["made"].pop("numpy")]:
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
            json.loads('{"seed":1,"seed":2}', object_pairs_hook=hold_e.unique)

    def test_exploration(self):
        docs = [d for d in panel() if d["seed"] <= 28]
        for d in docs:
            d["seed"] += 874
        self.assertEqual(run(docs)[0], 2)
        rc, out = run(docs, "--exploration")
        self.assertEqual(rc, 0)
        self.assertNotIn("E8:", out)
        self.assertEqual(run(docs[:-1], "--exploration")[0], 2)
