import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import compare_models


class CompareModelsTests(unittest.TestCase):
    def test_jsonl_groups_and_medians(self):
        cards = compare_models.load(ROOT / "eval/cards.json")
        report = compare_models.compare(
            cards, [ROOT / "examples/evaluation/multimodel-results.jsonl"]
        )
        self.assertEqual(report["records"], 3)
        self.assertEqual(
            [m["model_id"] for m in report["models"]], ["fixture-alpha", "fixture-beta"]
        )
        self.assertEqual(report["models"][0]["records"], 2)
        self.assertEqual(report["models"][0]["cost_usd_median"], 0.1)

    def test_schema_mismatch_is_rejected(self):
        cards = compare_models.load(ROOT / "eval/cards.json")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            value = json.loads(
                (ROOT / "examples/evaluation/failure-sample.json").read_text()
            )
            value["schema_version"] = 99
            path.write_text(json.dumps(value))
            with self.assertRaises(ValueError):
                compare_models.compare(cards, [path])


if __name__ == "__main__":
    unittest.main()
