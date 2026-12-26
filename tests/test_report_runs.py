import unittest
from pathlib import Path

from tools import report_runs

ROOT = Path(__file__).resolve().parents[1]


class ReportRunsTests(unittest.TestCase):
    def test_real_wrapper_preserves_provenance_and_unknowns(self):
        cards = report_runs.load(ROOT / "eval/cards.json")
        result = report_runs.report(
            cards, [ROOT / "docs/research/real-blenderbench-runs.json"]
        )
        self.assertEqual(result["records"], 5)
        self.assertEqual(len(result["models"]), 5)
        first = result["models"][0]
        self.assertEqual(first["evidence_levels"], ["C"])
        self.assertIsNone(first["measured_pass_rate"])
        self.assertEqual(first["unknown_checks"], 31)
        self.assertTrue(first["runs"][0]["source_url"].startswith("https://"))
        self.assertTrue(first["runs"][0]["run_url"].startswith("https://"))
        self.assertEqual(first["runs"][0]["tool_calls"], 72)

    def test_boolean_records_keep_measured_rate(self):
        cards = report_runs.load(ROOT / "eval/cards.json")
        result = report_runs.report(
            cards, [ROOT / "examples/evaluation/multimodel-results.jsonl"]
        )
        self.assertEqual(result["records"], 3)
        self.assertEqual(result["models"][0]["measured_checks"], 62)
        self.assertEqual(result["models"][0]["unknown_checks"], 0)


if __name__ == "__main__":
    unittest.main()
