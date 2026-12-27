import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from exam_prompt import extract

CASES = Path(__file__).resolve().parents[1] / "exams" / "cases"


class ExtractTests(unittest.TestCase):
    def test_prompt_only_no_scoring(self):
        out = extract("# T\n\n## Prompt\n\ndo it\n\n## Scoring\n\nsecret\n")
        self.assertEqual(out, "do it")

    def test_every_case_has_prompt_and_scoring(self):
        cases = sorted(CASES.glob("*.md"))
        self.assertGreaterEqual(len(cases), 14)
        for case in cases:
            text = case.read_text(encoding="utf-8")
            self.assertTrue(extract(text), case.name)
            self.assertIn("## Scoring", text, case.name)
            self.assertNotIn("Scoring", extract(text), case.name)


if __name__ == "__main__":
    unittest.main()
