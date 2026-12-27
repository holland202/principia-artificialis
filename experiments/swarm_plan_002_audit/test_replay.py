"""Exercise the outer wiring with a stand-in child. Not a fresh replay.
ChatGPT (OpenAI GPT-6.2), direction only.
"""
import contextlib
import io
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import verify as v


class Wiring(unittest.TestCase):
    def test_child(self):
        data = v.inputs(v.ROOT)

        def invoke(*args, stdout=data[v.LOG], save=True):
            def child(cmd, *, cwd, **kwargs):
                self.assertEqual(cmd[-2:], [v.RUN, "--save"])
                self.assertEqual(kwargs["env"], {})
                target = Path(cwd) / v.RAW
                self.assertFalse(target.exists())
                self.assertNotEqual(Path(cwd), v.ROOT)
                if save:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(data[v.RAW])
                return SimpleNamespace(returncode=0, stderr=b"", stdout=stdout)

            out = io.StringIO()
            with patch.object(v.subprocess, "run", side_effect=child) as p, \
                    patch.object(sys, "argv", ["verify.py", *args]), contextlib.redirect_stdout(out):
                rc = v.main()
                p.assert_called_once()
            return rc, out.getvalue()

        rc, text = invoke()
        self.assertEqual(rc, 0)
        self.assertIn("GATE: PASS", text)
        for args, kw, why in [
            (["--sabotage"], {}, "map counts"),
            ([], dict(stdout=data[v.LOG] + b"extra\n"), "full stdout"),
            ([], dict(save=False), "raw.csv"),
        ]:
            rc, text = invoke(*args, **kw)
            self.assertEqual(rc, 1)
            self.assertIn("GATE: FAIL", text)
            self.assertIn(why, text)


if __name__ == "__main__":
    unittest.main()
