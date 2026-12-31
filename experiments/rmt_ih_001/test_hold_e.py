"""The hold of part E: nothing but an approval of exactly these files by Chad Holland opens it. Standard library only, no torch. The approval written here is a
stand-in inside the test and never reaches the folder."""
import datetime
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import hold_e as H

TODAY = datetime.datetime.now(datetime.timezone.utc).date()


def text(**change):
    return json.dumps({**json.loads(H.draft(str(max(TODAY, H.PLANNED)))), **change}).encode()


class Hold(unittest.TestCase):
    def test_open_only_for_the_real_thing(self):
        with patch.object(H, "PLANNED", min(TODAY, H.PLANNED)):
            good = json.loads(H.draft(str(TODAY)))
            self.assertEqual(len(H.approval(json.dumps(good).encode())), 64)
            for day in ("2026-02-30", "2026-13-01", "2026-99-99", "0000-00-00", "2025-12-31", "9999-12-31", "2026-1-1", "20261231", "2026-W53-4", " 2026-12-31", "2026-12-31 not approved", "", None, 20261231, True, ["2026-12-31"]):
                with self.subTest(day=day), self.assertRaises(ValueError): H.approval(json.dumps({**good, "date": day}).encode())
            for who in ("Chad", "chad holland", "Chad Holland (pending)", "Claude", "ChatGPT", "", None):
                with self.subTest(who=who), self.assertRaises(ValueError): H.approval(json.dumps({**good, "approved_by": who}).encode())

    def test_other_files(self):
        good = json.loads(text())
        for name in H.FILES:
            for value in ("0" * 64, None, H.digest(name).upper()):
                with self.assertRaises(ValueError): H.approval(json.dumps({**good, "files": {**good["files"], name: value}}).encode())
            with self.assertRaises(ValueError): H.approval(json.dumps({**good, "files": {k: v for k, v in good["files"].items() if k != name}}).encode())
        with self.assertRaises(ValueError): H.approval(json.dumps({**good, "files": {**good["files"], "more.py": "0" * 64}}).encode())

    def test_other_shapes(self):
        good = text().decode()
        twice = good[:-1] + ', "approved_by": "Chad Holland"}'
        for raw in (b"", b"{}", b"[]", b"null", b"\xff", b"**Status: APPROVED by Chad Holland on 2026-12-31**", twice.encode(), good.replace('"date"', '"day"').encode(), (good[:-1] + ', "status": "NOT APPROVED"}').encode()):
            with self.subTest(raw=raw[:30]), self.assertRaises(ValueError): H.approval(raw)

    def test_prose_opens_nothing(self):
        """The case ChatGPT found in amendment 1: an approving line, a contradicting one and a date that does not exist. No text is read any more."""
        self.assertNotIn("Status", (H.HERE / "hold_e.py").read_text(encoding="utf8"))
        with patch.object(H, "APPROVAL", H.HERE / "no such file"), self.assertRaises(ValueError): H.approval()


    def test_lock(self):
        """The approval counts only on the main line of the real repository, once, with the files of that commit."""
        def git(root, *words):
            env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
            subprocess.run(["git", "-C", str(root), "-c", "init.defaultBranch=main", *words], env=env, check=True, capture_output=True)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder); here = root / "experiments" / "rmt_ih_001"; here.mkdir(parents=True); (root / "experiments" / "rmt_037").mkdir()
            for name in H.FILES: shutil.copy(H.HERE / name, here / name)
            git(root, "init", "-q"); git(root, "remote", "add", "origin", "https://github.com/holland202/principia-artificialis.git"); git(root, "add", "-A"); git(root, "commit", "-qm", "plan")
            with patch.object(H, "HERE", here), patch.object(H, "APPROVAL", here / "APPROVAL_E.json"), patch.object(H, "PLANNED", min(TODAY, H.PLANNED)):
                def stops(words):
                    with self.assertRaisesRegex(ValueError, words): H.held()
                stops("there is no")
                H.APPROVAL.write_text(H.draft(str(TODAY))); git(root, "checkout", "-qb", "x"); git(root, "add", "-A"); git(root, "commit", "-qm", "approval"); self.assertEqual(len(H.approval()), 64)
                stops("origin/main|unknown revision|ambiguous"); git(root, "update-ref", "refs/remotes/origin/main", "main"); stops("main holds 0 commits")
                git(root, "checkout", "-q", "main"); git(root, "merge", "-q", "--no-ff", "-m", "merge", "x"); git(root, "update-ref", "refs/remotes/origin/main", "main")
                self.assertEqual([len(v) for v in H.held()], [64, 40])
                old = {n: (here / n).read_bytes() for n in ("check_e.py", "../rmt_037/rmt037.py", H.APPROVAL.name)}
                for name in ("check_e.py", "../rmt_037/rmt037.py"):                     # changed program and a fresh approval that nobody merged
                    (here / name).write_bytes(old[name] + b"#"); stops("not the one that was approved"); H.APPROVAL.write_text(H.draft(str(TODAY))); stops("not the file of the lock commit")
                    for n, raw in old.items(): (here / n).write_bytes(raw)
                self.assertTrue(H.held()); git(root, "remote", "set-url", "origin", "https://github.com/somebody/principia-artificialis.git"); stops("not a clone")
                git(root, "remote", "set-url", "origin", "git@github.com:holland202/principia-artificialis.git"); self.assertTrue(H.held())
                H.APPROVAL.write_text(H.APPROVAL.read_text() + " "); git(root, "commit", "-qam", "again"); git(root, "update-ref", "refs/remotes/origin/main", "main"); stops("main holds 2 commits")


if __name__ == "__main__": unittest.main()
