"""The hold of part E: nothing but an approval of exactly these files by Chad Holland opens it. Standard library only, no torch. The approval written here is a
stand-in inside the test and never reaches the folder."""
import datetime
import json
import unittest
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


if __name__ == "__main__": unittest.main()
