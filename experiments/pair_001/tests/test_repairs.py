"""Independent DEV_ONLY regression checks for the counterexamples in #366."""
import datetime
import unittest
from unittest.mock import patch
from test_pair001 import (harness as H, autorun as A, run_claude as R, rubric,
                          started, sh, two_sides, theirs, step, cut_at, rechained)

class JointAudit(unittest.TestCase):
    def test_orphan_and_collision(self):
        for name in ("unrelated.bin", "002-prompts-002.txt"):
            c = started(["one"])
            box = c.d / "interrupted"
            box.mkdir()
            orphan = box / name
            orphan.write_bytes(b"unrelated")
            prompt = c.d / "prompts/002.txt"
            prompt.write_bytes(H.prompt(c.texts()).encode()[:17])
            with self.assertRaises(H.Refused): c.recover()
            self.assertEqual(orphan.read_bytes(), b"unrelated")
            self.assertEqual(prompt.read_bytes(), H.prompt(["one"]).encode()[:17])

    def test_interrupted_stop(self):
        for part in (None, 0, .01, .05, .2, .9, 1):
            c = started(["one"])
            cut_at(1, part, lambda: c.stop("stop now"))
            c.recover()
            self.assertFalse(c.verify())
            self.assertTrue(c.export()["stopped"])
            with self.assertRaises(H.Refused): c.next()

    def test_symlink(self):
        for f in ("raw/001.bin", "prompts/001.txt", "log.jsonl"):
            c = started(["one"])
            path = c.d / f
            dest = c.d.parent / "outside"
            path.rename(dest)
            path.symlink_to(dest)
            self.assertTrue(c.verify())
            with self.assertRaises(H.Refused): c.export()
            with self.assertRaises(H.Refused): c.recover()

    def test_sealed_prefix(self):
        c = started(["one"] * 30)
        old = c.export()
        (c.d / "raw/030.bin").write_bytes(b"damaged")
        self.assertTrue(c.verify())
        self.assertEqual(c.export()["messages"], old["messages"])
        self.assertEqual(c.export()["log_end_sha256"], old["seal of message 20"])
        with self.assertRaises(H.Refused): c.export(30)
        (c.d / "raw/020.bin").write_bytes(b"damaged")
        with self.assertRaises(H.Refused): c.export()

    def test_torn_extension(self):
        c = started(["one"] * 30)
        seal = c.seal(20)
        c.log.write_bytes(b"\n".join(c.lines()[:-1]) + b'\n{"torn":')
        self.assertTrue(c.verify())
        self.assertEqual(c.export()["log_end_sha256"], seal)
        with self.assertRaises(H.Refused): c.export(30)

    def test_sheet(self):
        c = started(["one"] * 30, ai="claude")
        x = {"claude_1": c.export()}
        sheet = dict(role="first", reader="chatgpt", window=20, checkpoints={"claude_1":c.seal(20)},
                     codes={"claude_1":{q:{"answer":"NO"} for q in rubric.QS}})
        self.assertFalse(rubric.check(sheet, x))
        for change in (dict(window=30), dict(checkpoints={}), dict(checkpoints={"claude_1":c.seal(30)})):
            self.assertTrue(rubric.check({**sheet, **change}, x))

    def test_screen_resume_and_next_answer(self):
        d,t,o = two_sides()
        theirs(t,"first message")
        self.assertIn("not uploaded", step(o, b"synthetic user@example.invalid", seen="prior only"))
        self.assertIn("read this first", step(o))
        self.assertNotIn("raw/002.bin", sh(d/"hub.git","ls-tree","-r","--name-only",A.BRANCH))
        self.assertEqual(step(o, seen="synthetic test only"),5)
        self.assertIn("raw/002.bin", sh(d/"hub.git","ls-tree","-r","--name-only",A.BRANCH))

    def test_retained_bytes(self):
        d,t,o = two_sides()
        theirs(t,"first message")
        sh(o,"pull","-q","--ff-only")
        c = H.Chat(o/"runs/mixed_1")
        c.next()
        (c.d/"raw/002.bin").write_bytes(b"test")
        self.assertIn("read this first",step(o))
        self.assertNotIn("interrupted",sh(d/"hub.git","ls-tree","-r","--name-only",A.BRANCH))

    def test_rollback_twice(self):
        d,t,o = two_sides()
        theirs(t,"first message")
        ancestor = sh(t,"rev-parse","HEAD").strip()
        self.assertEqual(step(o),5)
        sh(d/"hub.git","update-ref","refs/heads/"+A.BRANCH,ancestor)
        for _ in range(2):
            self.assertIn("S6",step(o))
            self.assertEqual(sh(d/"hub.git","rev-parse",A.BRANCH).strip(),ancestor)

    def test_deadline(self):
        c = started(["one"],ai="mixed")
        past = (datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(hours=49)).isoformat()
        rechained(c,lambda e: {**e,"utc":past})
        c.next()
        with self.assertRaises(A.Halt): A.deadline(c)
        self.assertTrue(A.stopped(H.Chat(c.d)))

    def test_retry_ceiling(self):
        c = started([],ai="claude")
        for _ in range(R.ROUNDS): c.next()
        with patch.object(R,"call") as call:
            self.assertEqual(R.chat(["fake"],c.d),1)
            call.assert_not_called()
        self.assertTrue(A.stopped(c))

if __name__ == "__main__": unittest.main(verbosity=2)
