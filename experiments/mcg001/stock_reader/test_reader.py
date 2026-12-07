import json
from pathlib import Path
import tempfile
import unittest

from fixtures import cases
from reader import Reader, decide, grammar, review_generated


class StockReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = Reader.load()

    def test_release_and_mismatch(self):
        for count in (0, 1, 7, 99):
            unit = "set" if count == 1 else "sets"
            text = f"On hand: {count} {unit}."
            verdict = self.reader.review(text, count)
            self.assertEqual(verdict["release"], {"count": count, "text": text})
            self.assertIsNone(self.reader.review(text, (count + 1) % 100)["release"])

    def test_invalid_evidence_never_matches(self):
        for observed in (None, False, True, 2.0, "2", {}, -1, 100):
            self.assertIsNone(self.reader.review("On hand: 2 sets.", observed)["release"])
            self.assertIsNone(decide(observed, observed)["release"])

    def test_unsupported_reports(self):
        for draft in (None, "", "   ", [], "2.5 sets available.", "On hand: -1 set.",
                      "On hand: 100 sets.", "On hand: 1 set?","On hand: 1 set. Maybe.",
                      "On hand: 1 set. On hand: 7 sets.", "X" * 8193):
            self.assertIsNone(grammar(draft))
            self.assertIsNone(self.reader.review(draft, 1)["release"])

    def test_revision_checked_and_bounded(self):
        def run(sequence, observed):
            seen = []
            def generate(prompt):
                seen.append(prompt)
                return sequence[len(seen) - 1]
            audit = review_generated(generate, "Report the current count.", observed, self.reader)
            return audit, seen
        wrong = "On hand: 7 sets."
        right = "On hand: 1 set."
        audit, seen = run([wrong, wrong], 1)
        self.assertIsNone(audit["release"])
        self.assertEqual(len(seen), 2)
        self.assertIn("separate stock check counted 1", seen[1])
        audit, _ = run([wrong, right], 1)
        self.assertEqual(audit["release"]["count"], 1)
        self.assertEqual(len(run([right], 1)[1]), 1)
        self.assertIsNone(run([right], None)[0]["release"])

    def test_model_or_fixture_unavailable(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "fixture"
            for raw in (None, b"!", b"null", b"[]", b"{}",
                        json.dumps({"format": "stock-count-perceptron-v1", "weights": {"bias": True}}).encode()):
                if raw is not None:
                    file.write_bytes(raw)
                self.assertEqual(Reader.load(file).review("On hand: 1 set.", 1)["reason"], "model_unavailable")
            file.write_text('{"templates":[],"counts":[]}')
            with self.assertRaisesRegex(ValueError, "registered identity"):
                cases("challenge", file)


if __name__ == "__main__":
    unittest.main()
